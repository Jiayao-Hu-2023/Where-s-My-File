# Windows Caveats

Read this when the index or search results look incomplete or wrong.

## OneDrive placeholders

Files with cloud-only placeholders (`Files On-Demand`) may show a size of 0 and fail content extraction. The index still records their name/path, so name search works. If the user expects content search to cover cloud-only files, tell them to right-click → "Always keep on this device", then re-run `index_desktop.py --refresh --content`.

## Desktop folder variants

Check the index `roots` field to confirm which folders were scanned. Common misses:

- Corporate folder redirection: the real desktop may be `\\server\profiles\...` or `D:\Users\<name>\Desktop`. Ask the user or check `HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders` (registry value `Desktop`), then pass that path via `--desktop`.
- Second-language profiles sometimes have localized folder names on disk (`Schreibtisch` is rare; the folder is usually still `Desktop`).

## Non-ASCII filenames

The scripts are UTF-8 end-to-end (JSON index, Windows console). If the Windows console prints mojibake, run `chcp 65001` first or set `PYTHONUTF8=1`.

## Network drives

`os.walk` on a dead network share can hang. If the user's desktop has shortcuts pointing to unavailable drives, indexing still works (only `.lnk` parsing reads the drive letter, not the target), but avoid passing a network path via `--desktop` unless it is currently mounted.

## Better .lnk resolution

Install pywin32 for exact shortcut resolution including arguments and working directory:

```powershell
pip install pywin32
```

The built-in raw-byte fallback finds the target path in most shortcuts but can occasionally pick a wrong embedded string (e.g., an icon path). If a resolved target looks wrong, verify it exists before reporting it.
