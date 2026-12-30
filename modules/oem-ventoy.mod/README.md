# RTD Ventoy USB Creator 💾🧭

![Ventoy Flow](Media_files/ScrRTDVtGui.png)

Use Ventoy to keep several bootable ISO images on one removable drive. RTD organizes the images and provides a boot menu. Start with **Add or refresh ISOs** for an existing Ventoy drive, **Update Ventoy** to change the bootloader only, or **Create USB** for a blank drive you can erase.

1. Connect the drive, click **Refresh** and select it explicitly. Verify its model, path and capacity.
2. Choose a task. Only settings for that task are enabled. Add ISO folders or leave them empty for standard discovery.
3. Review the command and confirm. Only **Create USB** erases the entire device. Type the exact device path to authorize this step.
4. Keep the drive connected until the activity log reports completion. If a device changes, refresh and review it again.

See the [usage guide and boot menu screenshots](USAGE.md).

## Quick start

### Installation (how to get the RTD Ventoy USB Tool)

Please see "getting started" in the documentation section of this repository for details. To download and run Setup:

```bash
curl -fsSL https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/rtd-me.sh.cmd -o rtd-me.sh.cmd
bash ./rtd-me.sh.cmd
```

The installer may request administrator privileges. Installed Linux tools and their module files are normally placed under `/opt/rtd`.

### Start using the tool

```bash
# Just start the GUI Tool and get on with it
rtd-ventoy-usb
# or specify the device and allow overwrites
rtd-ventoy-usb --device /dev/sdb --overwrite
# add or refresh ISOs without wiping or updating Ventoy
rtd-ventoy-usb --device /dev/sdb --sync-isos --source ~/Downloads
```

## Options

- `--device /dev/sdX` : Explicit target block device.
- `--version 1.0.99`  : Pin a Ventoy version (default: latest).
- `--dest /path`      : Cache/extract Ventoy into a custom directory.
- `--update`          : Update Ventoy in place and refresh `/ventoy` files.
- `--recreate`        : Wipe the USB and recreate the full Ventoy layout.
- `--sync-isos`       : Copy ISOs to an existing Ventoy USB without wiping it.
- `--overwrite`       : Recopy even identical files; changed copies are refreshed by default.
- `--gui`             : Launch the graphical frontend when available.
- `--no-gui`          : Force the terminal/dialog workflow.
- `-h, --help`        : Show help.
- `-V, --script-version` : Print wrapper version.

## Graphical Routing

The creator uses GTK 3’s built-in light Adwaita widgets with RTD colors. This keeps the controls and folder list readable even on a dark or tinted desktop. The setting is local to the creator and does not change your desktop, font selection, text scaling or worker environment. High-contrast themes keep their own colors. Window borders drawn by the desktop still follow the window manager.

- In GNOME or KDE graphical sessions, the launcher routes to the GTK frontend when no CLI arguments are passed.
- Use `--gui` to force the GTK frontend or `--no-gui` to force the terminal/dialog workflow.
- The GTK frontend discovers removable USB devices, runs create/update/sync workflows through the backend, and streams live progress output.
- Existing scripted CLI usage remains unchanged.

## Progress Output

- ISO sync emits stream-friendly progress lines while copying:
  - Human-readable `ISO copy progress: ...` status lines.
  - Machine-readable `RTD_PROGRESS phase=iso-copy ...` lines for the GTK TextView/progress bar.

## Dialog-Driven UX

- Uses `dialog` for notices and confirmation before running the destructive step.
- Falls back to simple terminal prompts if `dialog` is unavailable.

## Safety

- **Create USB erases the drive.** RTD checks for system disks, swap, sources on the target and drive replacement before destructive writes.
- `--sync-isos` is non-destructive and does not recreate or update Ventoy.
- Use a private, root-owned cache (default `/var/lib/rtd/ventoy`). RTD rejects linked output paths and preserves unrelated plugins when updating valid Ventoy JSON.
- Requires tools such as `dialog`, `curl`/`wget`, `tar`, `gzip`; these are checked/installed via the shared RTD library loader.

## File Map

- `rtd-ventoy-usb` — entry point; sources `core/_rtd_library` and calls `oem::ventoy::setup_usb`.
- `ventoy-usb-gtk.py` — internal GTK frontend for GNOME/KDE sessions.
- `Media_files/rtd-ventoy-background-1024x768.png` — branded Ventoy boot background copied to the USB.
