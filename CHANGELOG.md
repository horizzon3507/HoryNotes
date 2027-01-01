# Changelog

We follow Hory versioning (**Simple `MAJOR.MINOR`**) and [Keep a Changelog](https://keepachangelog.com/). HoryNotes is a single **Desktop** surface.

<details>
<summary>To see more about versioning, expand this.</summary>

Version strings use **`MAJOR.MINOR`** with **no `v` prefix** (e.g. `1.0`, `0.2-beta`).

- **`0.x`**: not yet fully stable or complete, though minimally usable.
- **`1.0`**: stable and ready for daily use.
- **Silent patches / hotfixes**: bump the third digit only in manifests/builds (`1.0.1` → `1.0.4`) without a changelog entry or announcement; publicly it stays `1.0` until the next announced `MAJOR.MINOR` release rolls everything up.

Here the installable surface is **Desktop** (Python + PyQt6). Other apps swap in their own names the same way — e.g. **CLI**, **GNOME**, **Web** — whatever they actually ship.

| Part | What you install | Example |
| --- | --- | --- |
| **Desktop** | HoryNotes floating quick-note app | `0.2` |

With one surface there is no `m` in the tag and no per-surface sections — just the version notes.

Each release heading is the version and date (`## 0.2 · 31/12/2026`); under it, a short summary ends with a plain sentence like: “This version was made for Desktop as a stable release on 31/12/2026 (0.2).”

### What the pre-release suffix means

| Suffix | In plain words |
| --- | --- |
| **-alpha** | Very early. Expect missing pieces and lots of bugs. |
| **-beta** | Mostly there, but still rough. Fine to try; not the “official” install. |
| **(no suffix)** | Stable — ready for daily use. This is what we put on GitHub Releases and the AUR. |

Stable releases carry no channel suffix; pre-release builds use `-alpha` or `-beta`.

</details>

## 0.6 · 01/01/2027

Three-language interface, one menu for history, tasks and language, and an interface review pass with keyboard and contrast fixes. This version was made for Desktop as a stable release on 01/01/2027 (0.6).

- Added first-class English, Portuguese and Spanish support for the interface, dialogs, tooltips, accessibility names, task guides and date formats. The language is chosen in `☰ → Language`, saved locally, applied without restarting, and defaults to the system language with English as fallback.
- Translated all five task guides (The Skeld, MIRA HQ, Polus, The Airship and The Fungle), including rooms, categories and visual-task hints.
- Merged the separate history and tasks buttons and the `⋯` overflow into a single `☰` menu with Match history, Tasks, Open `.hn...` and Language.
- Applied the interface review: the bubble and the resize handle are keyboard operable (Enter/Space to open, arrow keys to resize), the collapsed window stays 52×52 instead of growing to the stacked layout size, history actions wrap into two rows, and the header adapts at narrow widths.
- Added visible focus indicators for history actions, task view buttons, `.hn` playback controls and the progress slider, plus a high-contrast selected state in menus and map lists.
- Raised control borders, placeholder text and the bubble outline to WCAG AA non-text contrast and replaced the placeholder instruction with a localized example.
- Error dialogs now name a recovery step, the remove confirmation uses verb-plus-object buttons, and the `.hn` time label uses tabular figures.
- Reduced motion now also follows GNOME's animation setting.
- Rewrote the README in English with Portuguese and Spanish translations and a language switcher, and added the Apache 2.0 license.
- Registered the Desktop application version as `0.6`.

## 0.5 · 31/12/2026

Compact `.hn` v3 timeline, faster history, cached Hyprland overlay, restored window position and safer export cancel. This version was made for Desktop as a stable release on 31/12/2026 (0.5).

- Changed `.hn` to version 3 with compact edit operations (`pos`/`remove`/`insert`) instead of full-text snapshots, making files and saves much smaller; the viewer still replays v2 snapshots and legacy files.
- The `.hn` viewer reconstructs text incrementally during playback and scrubbing.
- History now loads lazily in pages of 40 with `Carregar mais`, and is not built at app startup.
- Cached the Hyprland window address and dropped the noisy `activewindow` listener, avoiding redundant `hyprctl` calls.
- Saved the window position as `positionX`/`positionY` plus `QPoint` and flushed it on drag, view resize and close so reopening restores the last position.
- Cancel in export/open dialogs keeps the app open; file dialogs are parented to the main window and closing is ignored while a modal dialog is active.
- Registered the Desktop application version as `0.5`.

## 0.4 · 31/12/2026

Unified `.hn` timeline format with an in-app playback viewer and speed control. This version was made for Desktop as a stable release on 31/12/2026 (0.4).

- Changed the `.hn` format to a unified JSON timeline (`format: "horynotes.hn"`, `version: 2`) storing full text snapshots with timestamps instead of `escreveu`/`apagou` action lines.
- Added the in-window `Ver .hn` viewer with play/pause, speed from `0.25×` to `16×` and a progress slider; it starts on the final text and replays from the beginning on play.
- Added `⋯ → Abrir .hn...` to view external `.hn` files; legacy `.hn` files open as read-only text.
- Registered the Desktop application version as `0.4`.

## 0.3 · 31/12/2026

Tasks and history open inside the same window, immediate pointer-hover focus on Hyprland, and a more robust Windows installer. This version was made for Desktop as a stable release on 31/12/2026 (0.3).

- Moved the tasks and history views into the main HoryNotes window; opening them expands the same panel and the `×` button becomes `←` to return to the notes (`Esc` also goes back).
- Hovering the bubble or the expanded panel now focuses the note immediately, including over a fullscreen game on Hyprland through `hyprctl dispatch focuswindow`.
- Fixed the Windows installer when piped through `irm | iex` by removing the UTF-8 BOM that broke the first line.
- Added Python 3 detection across the `py` launcher, PATH and common install folders, with automatic installation via `winget` or the official Python installer when missing.
- Registered the Desktop application version as `0.3`.

## 0.2 · 31/12/2026

Unlimited match history, `.hn` exports with the real-time typing log, and Windows + Linux support. This version was made for Desktop as a stable release on 31/12/2026 (0.2).

- Removed the match history cap, so every archived note is kept and included in individual and ZIP exports.
- Added a real-time typing log per match: insertions, deletions and replacements are recorded while writing, persisted during the match and archived on completion.
- History can export each match's log as a `.hn` text file, and the all-matches `.zip` now includes both `.txt` and `.hn` files.
- Made `.hn` exports portable across Windows and Linux with native line endings (`CRLF` on Windows, `LF` on Linux).
- Added the Windows launcher `run.bat`, Windows setup instructions and limited `python-xlib` to Linux installs.
- On Hyprland, the note pins itself above fullscreen games through `hyprctl` (`pin` and `alterzorder`) and reasserts the overlay on fullscreen, workspace and focus changes.
- Added `install.sh` for Linux, runnable via `curl`, installing the app, icons and updating the `.desktop` entry.
- Added `install.ps1` for Windows, installing the app, icons, Start Menu and Desktop shortcuts.
- Registered the Desktop application version as `0.2`.

## 0.1.4-beta · 23/10/2026

HoryNotes branding now carries through the floating note and desktop identity. This version was made for Desktop with a beta release channel on 23/10/2026 (0.1.4-beta).

- Added the khaki HoryNotes icon to the application and expanded note header.
- Updated the floating star and application metadata to use the HoryNotes identity.
- Updated history exports and accessible labels to say HoryNotes.
- Kept existing saved notes and settings in their original QSettings location.
- Registered the Desktop application version as `0.1.4-beta`.

## 0.1.3-beta · 23/10/2026

Khaki HoryNotes identity exports, including the standalone wordmark and square icon. This version was made for Desktop with a beta release channel on 23/10/2026 (0.1.3-beta).

- Added standalone SVG and transparent PNG exports for the mark, `HORY NOTES` wordmark, full lockup and 512 px square icon.
- Matched the star fill to the khaki hexagon (`#A99A7A`).
- Updated the identity preview and regeneration script.
- Registered the Desktop application version as `0.1.3-beta`.

## 0.1.2-beta · 17/10/2026

Histórico bem maior, guardando até 1024 partidas arquivadas. This version was made for Desktop with a beta release channel on 17/10/2026 (0.1.2-beta).

- Raised the local match history cap from 124 to 1024 entries (`MAX_HISTORY_ENTRIES`), with the history counter and trimming following the new limit.
- Registered the Desktop application version as `0.1.2-beta`.

## 0.1.1-beta · 11/08/2026

Tarefas mais leves, legíveis e fáceis de consultar durante a partida. This version was made for Desktop with a beta release channel on 11/08/2026 (0.1.1-beta).

- Reworked the tasks dialog into a wider but still compact reference, with the map selector and view switcher sharing one tidy control row.
- Simplified category and room sections: task locations now sit inline with each task, removing the stacked cards that made the list feel cramped.
- Refined surface spacing, radii and hierarchy so category counts, map selection and task names scan more naturally.
- Registered the Desktop application version as `0.1.1-beta`.

## 0.1.0-beta · 11/08/2026

Floating local notes became a compact Among Us match companion. This version was made for Desktop with a beta release channel on 11/08/2026 (0.1.0-beta).

- The draggable `✦` bubble expands into a dark quick-note editor, persists its note, position and size locally, and honors reduced-motion requests.
- `Ctrl+Shift+Space` toggles the note globally on X11/XWayland; native Wayland keeps the focused-window fallback.
- The Skeld reference lists common, short and long tasks in Portuguese, with locations and visual-task markers.
- `Concluído` archives a non-empty match note and starts a fresh one; the local history retains up to 124 matches.
- History supports individual `.txt` exports, an all-matches `.zip` export, and confirmed per-match removal.
- Various other UI polish, drag behaviour, and compositor compatibility tweaks
