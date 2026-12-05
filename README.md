# GT-1000 Editor

🇬🇧 English · 🇵🇹 [Português](README.pt.md)

A free, open-source editor for the **BOSS GT-1000 / GT-1000CORE**, built for Linux and also available for Windows. It reads, edits and writes patches over MIDI SysEx, using the address map from the official *MIDI Implementation* document (GT-1000 v4.01 / GT-1000CORE v2.01).

> Independent project. This is not BOSS Tone Studio and is not affiliated with BOSS/Roland. "BOSS" and "GT-1000" are trademarks of their respective owners and are used here only to describe compatibility.

![The editor in demo mode](docs/screenshot.png)

![CTL/EXP](docs/ctl-exp.png)

## Features

**Editor**
- Pedalboard-style screen: effect chain drawn as pedals, LCD with patch number and name, rotary knobs (drag, mouse wheel, arrow keys, double-click to type a value)
- Chain drawn as a signal graph: each **DIV → MIX** splits into two parallel branches (A on top, B below)
- Click a pedal to select it, click it again to switch it on/off; **drag pedals with the mouse to reorder the chain**, including into and between the A/B branches
- Live editing of every block: COMP, DS1/2, AIRD Preamp 1/2, NS, EQ1–4, FX1–4 (all 34 types), Chorus, Delay1–4, Master Delay, Reverb, Pedal FX, Foot Volume, Send/Return, Looper, Speaker Sim, Divider/Mixer, Master
- **USER / PRESET / PEDALBOARD** patch lists; PEDALBOARD mode switches CONTROL MODE and edits the pedalboard directly (GT-1000 only)
- **WRITE / CLEAR** to any user memory (rename before writing)
- **CTL/EXP**: CONTROL FUNCTION, MANUAL FUNCTION, ASSIGN 1–16, PATCH MIDI 1–4, CONTROL LED COLOR
- **System** tab (global settings) and **Advanced** tab (access to any block)

**Librarian**
- Up to 30 livesets × 300 patches, stored locally
- **Import from GT-1000** (all 250 user patches + PEDALBOARD) and **Export to GT-1000**
- Drag to copy, **Alt+drag to move**, drop *on* a patch to overwrite or *between* patches to insert; Shift/Ctrl+click multi-select; Delete key; rename; reorder livesets
- Drag liveset patches onto the GT-1000 list to write them; drag GT-1000 patches into a liveset to back them up
- Double-click a patch to open it in the editor
- Livesets saved as `.gt1000set.json` files

**Menu**
- **ALL DATA BACKUP / RESTORE**: all user patches, PEDALBOARD and system settings in one file

**Other**
- English or Portuguese interface (automatic; EN/PT selector in the footer)
- Patches as `.gt1000.json` or `.syx`
- **Demo mode** with a simulated GT-1000; MIDI monitor

**Not available** (not covered by the public documentation): IR Loader, BOSS TONE EXCHANGE, STOMPBOX menu, and Tone Studio's `.tsl` / `.alb` / `.stx` file formats.

## Installation

Packages are published under [Releases](../../releases), built by GitHub Actions:

| Distribution | File | Install |
|---|---|---|
| Debian, Ubuntu, Mint, Pop!_OS | `.deb` | `sudo apt install ./gt1000-editor-*.deb` |
| Fedora, openSUSE, RHEL | `.rpm` | `sudo dnf install ./gt1000-editor-*.rpm` |
| Arch, Manjaro, EndeavourOS | `.pacman` | `sudo pacman -U gt1000-editor-*.pacman` |
| Arch (native, uses the system `electron`) | `packaging/arch/PKGBUILD` | `make arch` |
| Any distribution | `.AppImage` | `chmod +x *.AppImage && ./gt1000-editor-*.AppImage` |
| Any distribution | `.tar.gz` | extract and run `./gt1000-editor` |
| Windows 10/11 | `…-setup-x64.exe` (or `arm64`) | run the installer |
| Windows 10/11 | `…-portable-x64.exe` | run it directly, no install |
| No install | `gt1000-editor.html` | open in Chromium or Chrome |

Packages are built for x64 and arm64; the `.pacman` and the portable `.exe` are x64 only.

**Windows notes:** install the official *GT-1000 Driver* from the BOSS support page first. The `.exe` is not code-signed, so Windows SmartScreen may show “Windows protected your PC” — click *More info* → *Run anyway*. Close BOSS Tone Studio before connecting: on Windows only one program at a time can use the unit's MIDI port.

## Connecting the unit

1. Connect the GT-1000 over USB and check that Linux sees it as a MIDI device:
   ```sh
   amidi -l     # should list something like "GT-1000 MIDI 1"
   ```
   If nothing shows up, the kernel isn't recognising the GT-1000's USB MIDI interface. As an alternative, use the MIDI IN/OUT jacks with a USB-MIDI interface.
2. Open the editor. The ports are usually detected automatically. Click **Connect**.
3. Edits go to the *temporary* patch. To store them on the unit, use **Write…**.

⚠️ Back up your patches before writing for the first time.

**Troubleshooting**
- *The AppImage won't start on Ubuntu 24.04 or newer* (sandbox error): run it with `./gt1000-editor-*.AppImage --no-sandbox`, or install the `.deb`.
- *No MIDI ports listed*: check with `amidi -l` and `aconnect -l`. Reopen the editor after plugging in the cable.
- *No reply from the unit*: turn on the **MIDI monitor** and look for incoming `←` messages. If the GT-1000's device ID was changed in its MIDI menu, the editor picks it up from the identity reply.

## Building from source

You need Node.js 18 or newer.

```sh
git clone https://github.com/cp1975-byte/gt1000-linux && cd gt1000-linux
make test          # builds dist/gt1000-editor.html and checks the parameter map
make run           # launches the app (Electron)
make deb           # or: make rpm | make pacman | make appimage | make packages (all)
make win           # Windows installer + portable .exe (run on Windows)
make arch          # native Arch package via makepkg
```

Packages end up in `release/`. The `.rpm` needs `rpmbuild` (package `rpm-build` on Fedora, `rpm` on Debian/Ubuntu) and is built from our own spec in `packaging/rpm/`. The `.pacman` needs `bsdtar` (package `libarchive-tools`).

### Publishing a release

Every push to `main` builds all packages and updates the release **v&lt;version&gt;** (the version in `package.json`) automatically. To publish a new version:

```sh
npm version 0.2.0 --no-git-tag-version   # bump the version in package.json
git commit -am "Release 0.2.0" && git push
```

Remember to bump `pkgver` in `packaging/arch/PKGBUILD` too.

## Layout

```
src/app.html            UI and logic (HTML/CSS/JS, no dependencies)
data/gt1000map.json     parameter map (addresses, ranges, labels)
scripts/build-html.mjs  combines both into dist/gt1000-editor.html
electron/main.js        desktop window (grants only MIDI/SysEx permission)
packaging/              .desktop file, Arch PKGBUILD and RPM spec
tools/                  regenerate the map from the official PDF
tests/                  parameter-map checks and end-to-end test (Playwright)
```

### Regenerating the parameter map

The Roland PDF is **not** included in this repository. Download it from the GT-1000 support page and run:

```sh
tools/extract-map.sh GT-1000_GT-1000CORE_MIDI_Imple_eng12_W.pdf   # requires poppler-utils
```

## Status

- Tested against the built-in simulator (`tests/e2e_test.py`). **Not yet tested with real hardware.** Reports with the MIDI monitor turned on are very welcome.
- Tone Studio `.tsl` files can't be opened yet.
- Some parameters (e.g. Assign TARGET) are shown as internal values, because they depend on tables the document defines elsewhere.

## License

[MIT](LICENSE)
