# Where's My File? / Wo ist meine Datei? / 我的文件呢？

**A file search skill for people whose desktop has geological strata.**
**Ein Dateisuch-Werkzeug für Menschen, deren Desktop eine eigene Schichtfolge besitzt.**
**一个为"桌面已形成地质分层"的用户打造的文件搜索技能。**

---

## English (US)

Some people keep a tidy desktop. Others practice *digital stratigraphy*: shortcuts on top, Q3 invoices beneath, and somewhere in the fifth layer down — a file that was renamed `final_v2_NEU(1)` and has not been seen since.

This skill is dedicated to a friend of ours somewhere in Germany. Nobody knows exactly how many files live on his desktop, but the file system now supports an ecosystem, and Microsoft Copilot has been officially employed as the desktop's navigator. We felt that a machine asking another machine to walk through your mess deserved a faster, more dignified solution.

So here it is: **scan once, search in milliseconds.** No tidying required. We don't judge. We index.

## Deutsch

Manche Menschen haben einen ordentlichen Desktop. Andere betreiben *digitale Stratigraphie*: oben die Verknüpfungen, darunter die Rechnungen aus Q3, und in der fünften Schichte — eine Datei namens `final_v2_NEU(1)`, seit Monaten nicht mehr gesehen.

Dieses Werkzeug ist einem Freund von uns irgendwo in Deutschland gewidmet. Niemand weiß genau, wie viele Dateien auf seinem Desktop leben, aber das Dateisystem trägt inzwischen ein eigenes Ökosystem, und Microsoft Copilot wurde offiziell als Navigator des Desktops eingestellt. Wir fanden: Wenn eine Maschine eine andere Maschine bittet, durch Ihr Chaos zu wandern, verdient das eine schnellere und würdevollere Lösung.

Also, hier ist sie: **einmal scannen, in Millisekunden suchen.** Kein Aufräumen nötig. Wir urteilen nicht. Wir indizieren.

## 简体中文

有些人桌面整洁。另一些人则修炼着*数字地层学*：最表层是快捷方式，往下是第三季度的发票，再往下第五层——躺着一份改名为 `final_v2_NEU(1)` 的文件，上一次目击还是上一次。

本技能献给我们在德国的某位朋友。没人知道他桌面上到底住着多少文件，只知道文件系统已经开始自成生态，而 Microsoft Copilot 已被正式聘为该桌面的专属导航员。我们觉得：让一台机器去请另一台机器替你翻垃圾山，这事儿值得一个更快、更体面的方案。

于是有了它：**扫描一次，毫秒级搜索。** 无需整理桌面。我们不评判，我们只建索引。

---

## Features / Funktionen / 功能

| EN | DE | CN |
|---|---|---|
| Recursive desktop scan (all depths, no mercy) | Rekursive Desktop-Suche (jede Tiefe, keine Gnade) | 递归扫描桌面（任意深度，绝不心软） |
| Resolves `.lnk` shortcuts to real targets | Löst `.lnk`-Verknüpfungen zum echten Ziel auf | 解析 `.lnk` 快捷方式的真实目标 |
| Fuzzy search (typo-tolerant, DE/EN/CN keywords) | Unscharfe Suche (toleriert Tippfehler, DE/EN/CN) | 模糊搜索（容错拼写，中德英关键词通吃） |
| Filter by type: word / excel / ppt / powerbi / pdf … | Filter nach Typ: word / excel / ppt / powerbi / pdf … | 按类型过滤：word / excel / ppt / powerbi / pdf… |
| Filter by date & size | Filter nach Datum und Größe | 按日期和大小过滤 |
| Content search inside Office/PDF/text files | Inhaltssuche in Office/PDF/Textdateien | Office/PDF/文本文件内容搜索 |
| `--launch` opens the file with its default app | `--launch` öffnet die Datei mit dem Standardprogramm | `--launch` 用系统默认程序直接打开文件 |
| `--open` jumps to the file in Explorer | `--open` springt zur Datei im Explorer | `--open` 在资源管理器中直接定位文件 |

## Usage / Verwendung / 用法

```bash
# 1. Build the index once / Einmalig den Index erstellen / 建一次索引
python3 scripts/index_desktop.py --refresh

# 2. Search by name + type / Suchen nach Name + Typ / 按名称+类型搜索
python3 scripts/find_files.py "quarterly report" --ext excel

# 3. By date / Nach Datum / 按日期
python3 scripts/find_files.py "invoice" --after 2026-11-01

# 4. By content / Nach Inhalt / 按内容搜索（先重建带内容的索引）
python3 scripts/index_desktop.py --refresh --content
python3 scripts/find_files.py "munich"

# 5. Open the file directly (like double-click) / Datei direkt öffnen (wie Doppelklick) / 直接打开文件（相当于双击）
python3 scripts/find_files.py "kunden gespraech" --launch 1

# 6. Reveal in Explorer / Im Explorer anzeigen / 资源管理器中定位
python3 scripts/find_files.py "kunden gespraech" --open 1
```

> `--launch` and `--open` automatically follow `.lnk` shortcuts and open/reveal the **real target file**, not the shortcut.
> `--launch` 和 `--open` 会自动跟随 `.lnk` 快捷方式，打开/定位的是**真实目标文件**而非快捷方式本身。

## Requirements / Voraussetzungen / 依赖

- Python 3.7+（标准库即可运行）
- Optional: `pywin32`（增强 `.lnk` 解析）、`pypdf`（PDF 内容搜索）

## FAQ / Häufige Fragen / 常见问题

**EN:** Q: Does this tool organize my desktop?
A: Absolutely not. It accepts your desktop as it is — a monument. It simply memorizes every layer so you never have to excavate manually again.

**DE:** F: Räumt dieses Werkzeug meinen Desktop auf?
A: Auf keinen Fall. Es akzeptiert Ihren Desktop, wie er ist — ein Denkmal. Es merkt sich nur jede Schichte, damit Sie nie wieder selbst graben müssen.

**CN:** 问：这个工具会整理我的桌面吗？
答：绝不会。它以最原始的状态接纳你的桌面——视其为纪念碑。它只是记住了每一层，让你从此不必亲手考古。
