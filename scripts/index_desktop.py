#!/usr/bin/env python3
"""Scan desktop folders recursively and build a JSON index for fast search.

Usage:
  python3 index_desktop.py [--desktop PATH ...] [--db PATH] [--content] [--refresh]

- Scans the desktop folder recursively (any depth).
- Resolves .lnk shortcuts to their real targets when possible
  (pywin32 COM on Windows; raw-byte fallback everywhere).
- With --content, extracts text snippets from Office files
  (.docx/.xlsx/.pptx via zip/XML), .txt/.csv/.md (plain read),
  and .pdf (via pypdf if installed) for content search.
- Skips re-scanning if the index is fresh unless --refresh is given.
"""
import argparse
import json
import os
import re
import sys
import time
import zipfile
from datetime import datetime

OFFICE_EXTS = {".docx", ".xlsx", ".pptx"}
TEXT_EXTS = {".txt", ".csv", ".md"}
PDF_EXTS = {".pdf"}
SNIPPET_LIMIT = 600
# Skip content extraction for files larger than 20 MB
CONTENT_MAX_BYTES = 20 * 1024 * 1024

# Default desktop candidates on Windows
DEFAULT_DESKTOPS = [
    r"%USERPROFILE%\Desktop",
    r"%USERPROFILE%\OneDrive\Desktop",
    r"C:\Users\Public\Desktop",
]


def default_db():
    return os.path.join(os.path.expanduser("~"), ".desktop_file_index.json")


def resolve_lnk(path):
    """Best-effort resolution of a Windows .lnk shortcut target.

    Returns target path string, or None.
    """
    # Preferred: pywin32 shell COM (Windows only)
    try:
        import win32com.client  # type: ignore
        shell = win32com.client.Dispatch("WScript.Shell")
        lnk = shell.CreateShortCut(path)
        if lnk.Targetpath:
            return lnk.Targetpath
    except Exception:
        pass
    # Fallback: scan raw bytes for embedded UTF-16 paths (works cross-platform)
    try:
        with open(path, "rb") as f:
            raw = f.read()
        text = raw.decode("utf-16-le", errors="ignore")
        candidates = re.findall(
            r"[A-Za-z]:\\(?:[^\\\x00\r\n]+\\)*[^\\\x00\r\n]+\.[A-Za-z0-9]{1,6}",
            text,
        )
        for c in candidates:
            if "http" in c.lower() or "MSXML" in c:
                continue
            return c
    except Exception:
        pass
    return None


def extract_ooxml_text(path, limit=SNIPPET_LIMIT):
    """Extract a text snippet from an OOXML (Office) file."""
    try:
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist()
                     if n.endswith(("document.xml", "sharedStrings.xml"))]
            if not names:
                return ""
            data = z.read(names[0]).decode("utf-8", errors="ignore")
            parts = re.findall(r">([^<>]{3,})<", data)
            return " ".join(parts)[:limit]
    except Exception:
        return ""


def extract_plain_text(path, limit=SNIPPET_LIMIT):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read(limit * 2)[:limit]
    except Exception:
        return ""


def extract_pdf_text(path, limit=SNIPPET_LIMIT):
    try:
        from pypdf import PdfReader  # type: ignore
        reader = PdfReader(path)
        return "".join((p.extract_text() or "") for p in reader.pages[:3])[:limit]
    except Exception:
        return ""


def extract_text(path, ext):
    if ext in OFFICE_EXTS:
        return extract_ooxml_text(path)
    if ext in TEXT_EXTS:
        return extract_plain_text(path)
    if ext in PDF_EXTS:
        return extract_pdf_text(path)
    return ""


def collect_files(desktop_root):
    for dirpath, dirnames, filenames in os.walk(desktop_root):
        dirnames[:] = [d for d in dirnames
                       if not d.startswith(".") and d not in
                       {"node_modules", "__pycache__"}]
        for name in filenames:
            if name.startswith("."):
                continue
            yield os.path.join(dirpath, name)


def build_entry(path, with_content):
    ext = os.path.splitext(path)[1].lower()
    try:
        st = os.stat(path)
    except OSError:
        return None
    entry = {
        "name": os.path.basename(path),
        "stem": os.path.splitext(os.path.basename(path))[0],
        "ext": ext,
        "path": path,
        "size": st.st_size,
        "mtime": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
        "mtime_ts": int(st.st_mtime),
        "shortcut_target": None,
        "content": "",
    }
    if ext == ".lnk":
        target = resolve_lnk(path)
        entry["shortcut_target"] = target
        if target:
            entry["stem"] = os.path.splitext(os.path.basename(target))[0]
            tgt_ext = os.path.splitext(target)[1].lower()
            entry["ext"] = tgt_ext or ext
    elif with_content and st.st_size <= CONTENT_MAX_BYTES:
        entry["content"] = extract_text(path, ext)
    return entry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--desktop", action="append", default=[],
                    help="Desktop folder to scan (repeatable). On Windows, "
                         "omit to auto-detect standard desktop folders.")
    ap.add_argument("--db", default=default_db())
    ap.add_argument("--content", action="store_true",
                    help="Also extract text snippets for content search")
    ap.add_argument("--refresh", action="store_true",
                    help="Force a full re-scan")
    args = ap.parse_args()

    roots = args.desktop
    if not roots:
        roots = [os.path.expandvars(p) for p in DEFAULT_DESKTOPS
                 if os.path.isdir(os.path.expandvars(p))]
        if not roots:
            roots = [os.path.expanduser("~/Desktop")]

    # Freshness check: skip scan if index exists and roots unchanged
    if os.path.exists(args.db) and not args.refresh:
        try:
            with open(args.db, encoding="utf-8") as f:
                old = json.load(f)
            if old.get("roots") == roots and not old.get("with_content", False):
                print(f"Index is fresh ({len(old['entries'])} files), "
                      f"db={args.db}. Use --refresh to rescan.")
                return
        except Exception:
            pass

    entries = []
    for root in roots:
        if not os.path.isdir(root):
            print(f"WARN: desktop path not found, skipping: {root}",
                  file=sys.stderr)
            continue
        t0 = time.time()
        count = 0
        for path in collect_files(root):
            e = build_entry(path, args.content)
            if e:
                entries.append(e)
                count += 1
        print(f"Scanned {root}: {count} files in {time.time()-t0:.1f}s")

    data = {
        "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "roots": roots,
        "with_content": args.content,
        "entries": entries,
    }
    with open(args.db, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"Indexed {len(entries)} files -> {args.db}")


if __name__ == "__main__":
    main()
