#!/usr/bin/env python3
"""Fuzzy-search the desktop file index built by index_desktop.py.

Usage:
  python3 find_files.py "query text" [--db PATH] [--ext docx,xlsx|excel,word]
                      [--after YYYY-MM-DD] [--before YYYY-MM-DD]
                      [--larger-than MB] [--limit 10] [--open N]

Examples:
  python3 find_files.py "quarterly report" --ext excel
  python3 find_files.py "invoice" --after 2026-11-01
  python3 find_files.py "kunden gespraech" --ext ppt --open 1
"""
import argparse
import difflib
import json
import os
import subprocess
import sys

TYPE_ALIASES = {
    "word": {".doc", ".docx"},
    "excel": {".xls", ".xlsx", ".xlsm"},
    "ppt": {".ppt", ".pptx"},
    "powerpoint": {".ppt", ".pptx"},
    "powerbi": {".pbix"},
    "pdf": {".pdf"},
    "image": {".png", ".jpg", ".jpeg", ".gif"},
    "archive": {".zip", ".rar", ".7z"},
}


def fuzzy(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def score_entry(entry, tokens):
    searchable = [entry.get("stem", ""), entry.get("name", ""),
                  entry.get("shortcut_target") or ""]
    content = entry.get("content") or ""
    s = 0.0
    for tok in tokens:
        tok_l = tok.lower()
        if tok_l in searchable[0].lower():
            s += 3.0
        elif any(tok_l in x.lower() for x in searchable[1:]):
            s += 2.0
        else:
            best = max(fuzzy(tok, x) for x in searchable)
            s += max(0.0, (best - 0.6) * 5.0)  # only fuzzy hits above threshold
        if content and tok_l in content.lower():
            s += 1.5
    return s


def parse_ext_filter(spec):
    allowed = set()
    for part in spec.split(","):
        part = part.strip().lower()
        if not part:
            continue
        if part in TYPE_ALIASES:
            allowed |= TYPE_ALIASES[part]
        else:
            allowed.add(part if part.startswith(".") else "." + part)
    return allowed


def pick_target(entry):
    """Prefer a shortcut's real target over the .lnk path itself."""
    return entry.get("shortcut_target") or entry["path"]


def launch_file(path):
    """Open the file with its default Windows application (no-op elsewhere)."""
    if os.name != "nt":
        print("Direct launch is Windows-only.", file=sys.stderr)
        return
    try:
        os.startfile(path)  # noqa: S606
    except OSError as exc:
        print(f"Cannot open {path}: {exc}", file=sys.stderr)


def open_in_explorer(path):
    """Reveal the file in Windows Explorer (no-op elsewhere)."""
    if os.name != "nt":
        print("Reveal-in-folder is Windows-only.", file=sys.stderr)
        return
    subprocess.run(["explorer", "/select,", os.path.normpath(path)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--db", default=os.path.join(
        os.path.expanduser("~"), ".desktop_file_index.json"))
    ap.add_argument("--ext", default="",
                    help="comma separated extensions or type names "
                         "(docx,xlsx or excel,word,powerbi)")
    ap.add_argument("--after", default="", help="modified on/after YYYY-MM-DD")
    ap.add_argument("--before", default="", help="modified before YYYY-MM-DD")
    ap.add_argument("--larger-than", type=float, default=0,
                    help="size in MB")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--open", type=int, default=0, metavar="N",
                    help="reveal the Nth result in Windows Explorer")
    ap.add_argument("--launch", type=int, default=0, metavar="N",
                    help="open the Nth result with its default application")
    args = ap.parse_args()

    if not os.path.exists(args.db):
        print("No index found. Run index_desktop.py first.", file=sys.stderr)
        raise SystemExit(1)

    with open(args.db, encoding="utf-8") as f:
        data = json.load(f)

    allowed = parse_ext_filter(args.ext) if args.ext else set()
    tokens = [t for t in args.query.split() if t]

    results = []
    for e in data["entries"]:
        if allowed and e.get("ext") not in allowed:
            continue
        ts = e.get("mtime_ts") or 0
        if args.after and e.get("mtime", "")[:10] < args.after:
            continue
        if args.before and e.get("mtime", "")[:10] >= args.before:
            continue
        if args.larger_than and (e.get("size") or 0) < args.larger_than * 1024 * 1024:
            continue
        s = score_entry(e, tokens)
        if s > 0:
            results.append((s, e))
    results.sort(key=lambda x: (-x[0], -x[1].get("mtime_ts", 0)))

    for s, e in results[:args.limit]:
        target = e.get("shortcut_target")
        label = e["name"]
        if target:
            label += f"  ->  {target}"
        print(f"[{s:4.1f}] {label}")
        print(f"        path: {e['path']}")
        print(f"        type: {e['ext'] or '?'}  modified: {e['mtime']}  "
              f"size: {e['size']}")
        if e.get("content"):
            print(f"        content: {e['content'][:120]}...")
    if not results:
        print("No match. Try fewer/different keywords, or --refresh the index.")

    if args.launch and results:
        n = min(args.launch, len(results)) - 1
        launch_file(pick_target(results[n][1]))

    if args.open and results:
        n = min(args.open, len(results)) - 1
        open_in_explorer(pick_target(results[n][1]))


if __name__ == "__main__":
    main()
