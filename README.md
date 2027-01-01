<p align="center">
  <img width="180" alt="HoryNotes icon" src="assets/HoryNotes-Icon-512.png" />
</p>

<h1 align="center">Welcome to HoryNotes!</h1>
<br>

<p align="center">
  <a href="https://github.com/horizzon3507/HoryNotes/releases">
    <img src="https://img.shields.io/github/downloads/horizzon3507/HoryNotes/total?style=for-the-badge&color=red"/>
  </a>
  <a href="https://github.com/horizzon3507/HoryNotes/releases/latest">
    <img src="https://img.shields.io/github/downloads/horizzon3507/HoryNotes/latest/total?style=for-the-badge"/>
  </a>
</p>

<p align="center">
  <b>English</b> · <a href="README.pt-BR.md">Português</a> · <a href="README.es.md">Español</a>
</p>

<p align="center">
  Current version: <code>0.6</code>
</p>

HoryNotes is a tiny floating quick note for Linux and Windows. It sits on your desktop as a round `✦` bubble, opens a compact dark editor with one click, and keeps every match note in a local history you can export as `.txt`, `.hn` or a single `.zip`. The same window also holds an Among Us task guide and a playback viewer for `.hn` typing timelines.

It asks the compositor to stay on top, pins itself over fullscreen games on Hyprland, and speaks English, Portuguese and Spanish out of the box.

# 💡 How To Install:

Open a terminal and paste one line. The installer downloads the app, creates a private Python environment, installs the icons and adds a launcher. Run it again to update.

**Linux**
```bash
curl -fsSL https://raw.githubusercontent.com/horizzon3507/HoryNotes/main/install.sh | bash
```

**Windows, PowerShell**
```powershell
irm https://raw.githubusercontent.com/horizzon3507/HoryNotes/main/install.ps1 | iex
```

The Windows installer checks for Python 3 and installs it automatically through `winget` or the official installer when it is missing. It creates shortcuts in the Start Menu and on the Desktop.

| Option | Linux, before the line | Windows, before the line |
| --- | --- | --- |
| Choose the install folder | `HORYNOTES_INSTALL_DIR="$HOME/.local/share/horynotes"` | `$env:HORYNOTES_INSTALL_DIR = "C:\path\HoryNotes"` |
| Pick another branch | `HORYNOTES_BRANCH="main"` | `$env:HORYNOTES_BRANCH = "main"` |

### By hand
- Install Python 3.10 or newer and PyQt6.
- Clone the repository and run the app from the folder.

**Linux**
```bash
./run.sh
```
or directly:
```bash
python3 horyhours_notes.py
```
The app closes cleanly with `Ctrl+C` when started with `./run.sh`.

**Windows**
```bat
run.bat
```
or directly:
```bat
py -3 horyhours_notes.py
```

### Dependencies
If PyQt6 is not installed yet:

**Linux**
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python horyhours_notes.py
```

**Windows**
```bat
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
run.bat
```

`requirements.txt` installs `PyQt6>=6.6` everywhere and adds `python-xlib>=0.33` on Linux.

# ✅ Compatibility

| Platform | Status |
| --- | --- |
| Linux, X11 and XWayland | ✅ Tested. Always on top, drag, resize and the global shortcut work |
| Hyprland | ✅ Tested. Pins the window and raises it over fullscreen games with `hyprctl` |
| Linux, native Wayland | 🟡 Supported with `HORYHOURS_NATIVE_WAYLAND=1`. Keep-on-top and the global shortcut depend on the compositor |
| Windows 10 and 11 | ✅ Tested. PowerShell installer, shortcuts and native `CRLF` exports |
| macOS | ❌ Not supported |

In Wayland sessions with XWayland available, HoryNotes switches to XWayland automatically so keep-on-top, bubble dragging and the global shortcut work. To return to the native Wayland backend:

```bash
HORYHOURS_NATIVE_WAYLAND=1 ./run.sh
```

# 🎮 Features (v0.6):

## <b>🪟 Note and window:</b>
- A round `✦` bubble that drags anywhere on screen and expands into a compact dark editor.
- Click the bubble, press `Enter` or `Space` while it is focused, or use `Ctrl+Shift+Space` to open and close the note.
- The window asks to stay on top and remembers its last position and size.
- On Hyprland it pins itself and raises over fullscreen games, including Among Us, and focuses immediately when the pointer hovers over the bubble or the panel.
- Smooth expand, collapse and view-resize animation. Set `HORYHOURS_REDUCED_MOTION=1` or turn off animations in GNOME to make every transition instant.
- Resize the note by dragging the bottom-right grip or with the arrow keys while the grip has focus.
- `Ctrl+Alt+Shift+H` or three clicks on the `HoryNotes` title toggle the app in and out of the `Alt+Tab` list.

## <b>📝 Writing and archiving:</b>
- The current note is saved locally while you type, without a server, account or telemetry.
- `Done` archives the note as a match, starts a new note and lights the bubble with a green ring while a note is in progress.
- Match history keeps every archived note with no limit. It loads in pages of 40 with `Load more`.
- Export one match as `.txt` or `.hn`, or export every match to a single `.zip` that contains both formats.
- Removing a match asks for confirmation first.
- The built-in `.hn` viewer replays a typing timeline with play/pause, `0.25×` to `16×` speed and a progress bar you can scrub.
- Use `☰ → Open .hn...` to inspect an exported `.hn` file. Files in the old format open as read-only text.
- Dates and exported file names follow the selected language.

## <b>✅ Tasks guide:</b>
- A quick reference for every map: The Skeld, MIRA HQ, Polus, The Airship and The Fungle.
- On The Skeld, switch between task category and room view.
- Task names, rooms, categories and visual-task hints are fully translated in English, Portuguese and Spanish.

## <b>🌍 Languages:</b>
- English, Portuguese and Spanish are first-class: window labels, menus, dialogs, tooltips, accessibility names, task guides and date formats.
- Pick a language in `☰ → Language`. The choice is saved and applies immediately, without restarting.
- On first launch HoryNotes uses the system language when it is English, Portuguese or Spanish, and falls back to English.

## <b>🪟 One menu:</b>
- `☰` holds `Match history`, `Tasks`, `Open .hn...` and the `Language` submenu.
- The menu works with mouse and keyboard: `Tab` reaches the button, `Space` opens it, arrow keys move and `Enter` activates.

## <b>🔒 Privacy:</b>
- Notes, history and settings live only in the local Qt storage (`QSettings`).
- No account, no cloud, no network requests at runtime.

# 🎛️ Controls

| Control | Action |
| --- | --- |
| Click the `✦` bubble | Open the note |
| Drag the `✦` bubble | Move the window |
| `Enter` or `Space` on the focused bubble | Open the note |
| `Done` | Archive the current note and start a new match |
| `☰` | Open history, tasks, `.hn` file and language menu |
| `—` | Collapse back to the bubble |
| `×` | Quit from the notes view |
| `←` | Go back to the notes from history, tasks or the `.hn` viewer |
| `Esc` | Go back to the notes, or collapse the note |
| Bottom-right grip | Resize with the pointer, or with the arrow keys when focused |
| `Ctrl+Shift+Space` | Open or close the note globally on X11/XWayland; on native Wayland and Windows while HoryNotes has focus |
| `Ctrl+Alt+Shift+H` | Toggle the app in the `Alt+Tab` list |
| Triple-click `HoryNotes` | Same `Alt+Tab` toggle without the shortcut |

# 📦 The `.hn` format

`.hn` is a portable UTF-8 text file with no platform dependency. Exports use `LF` line endings on Linux and `CRLF` on Windows.

- `format: "horynotes.hn"`, `version: 3`.
- The document stores a compact timeline of edit operations (`t`, `pos`, `remove`, `insert`), plus `initialText`, `finalText`, `startedAt`, `savedAt` and `duration`.
- The viewer rebuilds the text incrementally during playback and scrubbing.
- Version 2 snapshot files and the old line-based format still open.

# 🎨 Visual identity

The brand lives in [`assets/`](assets/):

| File | Use |
| --- | --- |
| [`HoryNotes-Lockup.svg`](assets/HoryNotes-Lockup.svg) | Mark + `HORY NOTES` wordmark (1244×394) |
| [`HoryNotes-Logo.svg`](assets/HoryNotes-Logo.svg) | Mark only: hexagon + star (356×394) |
| [`HoryNotes-Wordmark.svg`](assets/HoryNotes-Wordmark.svg) | `HORY NOTES` text only (850×326) |
| [`HoryNotes-Icon.svg`](assets/HoryNotes-Icon.svg) | Square icon (434×434) for avatars |
| [`HoryNotes-Icon.ico`](assets/HoryNotes-Icon.ico) | 256×256 icon for Windows shortcuts |
| [`HoryNotes-Identity-Preview.png`](assets/HoryNotes-Identity-Preview.png) | Preview of the four variations |

Hexagon, star and wordmark use khaki `#A99A7A`, in the same visual family as HoryTools. Transparent 2400 px PNG exports accompany the mark, lockup and wordmark; `HoryNotes-Icon-512.png` is the 512 px square version.

To regenerate the assets: `python3 assets/generate-horynotes-logo.py`. The generator reuses the HoryTools logo generator module so the hexagon and `HORY` match HoryTools byte for byte — it expects that folder at `../assets/` relative to `HoryTools/`. The SVGs are committed; the generator is only needed when something changes.

# 🛠️ Development

Run a quick startup check without keeping the window open:

```bash
python3 horyhours_notes.py --smoke-test
```

Useful environment variables:

| Variable | Effect |
| --- | --- |
| `HORYHOURS_REDUCED_MOTION=1` | Skip the expand, collapse and view-resize animations |
| `HORYHOURS_NATIVE_WAYLAND=1` | Keep Qt's native Wayland backend instead of XWayland |

The whole app is a single file, `horyhours_notes.py`. UI strings and the three task-guide catalogs live near the top of that file, in `_UI_STRINGS` and `TASK_TEXT`.

# 📄 License

This project is licensed under the Apache License, Version 2.0. See the [LICENSE](LICENSE) file for details.
