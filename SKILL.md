---
name: wheres-my-file
description: Quickly find files on a heavily cluttered Windows desktop. Use when the user cannot locate a file on their Desktop and says things like "find the file on my desktop", "我桌面上有个文件找不到", "帮我找桌面上的XX报告/表格/PPT", "find the Q4 spreadsheet somewhere on my desktop", or wants to search desktop files by name, type (Word/Excel/PPT/PowerBI), modification date, or content. Also use when the user complains their desktop is too messy to browse manually.
---

# Where's My File?

Search a cluttered desktop in milliseconds: build a local index once, then fuzzy-search it by name, type, date, or content.

## Workflow

1. **Build or refresh the index.** Run the indexer:

   ```bash
   python3 scripts/index_desktop.py --refresh
   ```

   - On Windows, omit `--desktop` to auto-scan `%USERPROFILE%\Desktop`, `%USERPROFILE%\OneDrive\Desktop`, and `C:\Users\Public\Desktop`.
   - Pass `--desktop "C:\path"` to scan a custom folder (repeatable).
   - Pass `--content` when the user described the file's *content* rather than its name, or on first build if content search is likely ("那份提到 Munich 的报告"). Slower — Office/PDF/text files get parsed.
   - The index is cached at `~/.desktop_file_index.json`. Skip the scan if the script reports the index is fresh; use `--refresh` only when files were recently added/renamed or content search is newly needed.

2. **Search.** Run the finder with the user's keywords:

   ```bash
   python3 scripts/find_files.py "quarterly report" --ext excel
   python3 scripts/find_files.py "invoice" --after 2026-11-01
   python3 scripts/find_files.py "kunden gespraech" --launch 1
   ```

   - Extract the most distinctive keywords from the user's description (project names, quarters, people names); German/English/Chinese keywords all work as plain substrings or fuzzy matches.
   - `--ext` accepts extensions (`docx,xlsx`) or type names (`word`, `excel`, `ppt`, `powerpoint`, `powerbi`, `pdf`, `image`, `archive`).
   - Date filters: `--after` / `--before` (YYYY-MM-DD); size filter: `--larger-than MB`.
   - `--launch N` opens the Nth result with its default application (double-click behavior); `--open N` reveals it in Windows Explorer. Both follow a `.lnk` shortcut to its real target automatically.
   - When the user says "打开/ open it / mach das mal auf", rerun the search with `--launch 1` (or the matching result number). For "在文件夹里显示 / show in folder / wo liegt das", use `--open 1`.

3. **Interpret results.**
   - Present top matches as: file name → real path → modified time.
   - If nothing matches: retry with fewer/different keywords; then re-index with `--refresh` and try again; if the user described the file's *content*, re-index with `--content` and search again.
   - Suggest `--open 1` so the user can jump straight to the file.

## Notes

- Requires Python 3.7+, no third-party packages. `pywin32` improves `.lnk` resolution on Windows; `pypdf` enables PDF content search — both optional (graceful fallbacks built in).
- The scripts work for any directory, not just the desktop — pass it via `--desktop`.
- Windows-specific caveats (OneDrive placeholders, non-ASCII filenames, network drives): see [references/windows-notes.md](references/windows-notes.md) when results look incomplete or wrong.
