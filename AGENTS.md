# HoryNotes agent guide

HoryNotes is a single-file PyQt6 floating quick note for Linux and Windows. It keeps a round `✦` bubble on the desktop, opens a compact dark editor, archives match notes locally, and includes a task guide for Among Us and a `.hn` typing-timeline viewer.

## Layout

| Path | What it is |
| --- | --- |
| `horyhours_notes.py` | Entire app: UI, `_UI_STRINGS` / `TASK_TEXT` catalogs, `.hn` format, QSS |
| `assets/` | Brand SVGs, PNG/ICO exports and `generate-horynotes-logo.py` |
| `install.sh`, `install.ps1` | Linux and Windows installers |
| `run.sh`, `run.bat` | Development launchers (Linux only / Windows only) |
| `README.md`, `README.en.md`, `README.es.md` | Docs; Portuguese is the default with a language switcher |
| `CHANGELOG.md` | Release notes, Hory versioning |
| `LICENSE` | Apache License 2.0, copyright `horyworks` |

## Run and verify

```bash
./run.sh                                   # Linux launcher (uses .venv when present)
python3 horyhours_notes.py                 # run directly
python3 horyhours_notes.py --smoke-test    # start and quit after ~80 ms
python3 -m py_compile horyhours_notes.py   # syntax check
```

Headless check without touching real user data:

```bash
XDG_CONFIG_HOME=$(mktemp -d) xvfb-run -a -s "-screen 0 1280x900x24" \
  python3 horyhours_notes.py --smoke-test
```

- Dependencies: `PyQt6>=6.6`; Linux also needs `python-xlib>=0.33` (see `requirements.txt`).
- There is no automated test suite. For UI changes, inspect rendered widgets under Xvfb with an isolated `XDG_CONFIG_HOME` and verify keyboard paths, focus indicators, contrast and all three languages.
- Environment switches: `HORYHOURS_REDUCED_MOTION=1` skips animations; `HORYHOURS_NATIVE_WAYLAND=1` keeps Qt's native Wayland backend instead of XWayland.

## Conventions

- Keep the app in one file. The installers copy only `horyhours_notes.py`, `requirements.txt`, `assets/` and `README.md`; a new module needs installer updates.
- i18n is first-class for `en`, `pt` and `es`. Never hardcode interface text: add keys to `_UI_STRINGS` and call `_t(key, ...)`. Task-guide text goes through `_localize_task_text` and `TASK_TEXT`. The language lives in QSettings (`language`), defaults to Portuguese (`pt`), and switches live from `☰ → Language`.
- Keep dates and export names localized through `_format_saved_at`, `_t("export_basename")` and the export strings.
- QSettings uses organization `HoryHours` and app `HoryHours Notes`. Do not rename them; existing notes and history live there.
- Styling is the `APP_STYLE` QSS block. Brand khaki is `#A99A7A`. Keep text at 4.5:1, control borders and focus indicators at 3:1, interactive targets at least 24×24 px, accessible names on icon-only controls, and a keyboard path for every pointer interaction.
- The window is frameless and uses custom drag and resize surfaces. Keep the collapsed window at 52×52; do not let the stacked layout resize the top-level window.
- Motion must stay gated by `_reduced_motion_requested()`.
- README changes must be mirrored in all three language files.
- In Portuguese copy, always use “Boas-vindas”, never the masculine greeting.

## Release

Hory versioning: `MAJOR.MINOR` with no `v` prefix; stable releases have no channel suffix. To cut a release:

1. Bump `APP_VERSION` in `horyhours_notes.py` and the "Current version" line in all three READMEs.
2. Prepend the entry to `CHANGELOG.md` (`## X.Y · DD/MM/YYYY`, a summary sentence ending with “This version was made for Desktop as a stable release on DD/MM/YYYY (X.Y).”, bullets, and `Registered the Desktop application version as \`X.Y\`.`).
3. Commit as `chore(release): prepare X.Y`.
4. Create an annotated tag `X.Y` with message `HoryNotes X.Y`, then push `main` and the tag.
5. Create the GitHub Release `HoryNotes X.Y` using the changelog section as the body and mark it latest.

Docs or scripts-only changes do not bump the version, tag or release.

<!-- antislop:start -->
## antislop

For interface work, read the Antislop core and the matching skill before reviewing or editing:
- Core: `/home/gabriel/.agents/skills/antislop/SKILL.md`
- People / accessibility: `/home/gabriel/.agents/skills/antislop-human/SKILL.md`
- Mobile / responsive layout: `/home/gabriel/.agents/skills/antislop-layoutmobile/SKILL.md`

Resolve the usage mode from the core instructions before starting UI work.
<!-- antislop:end -->
