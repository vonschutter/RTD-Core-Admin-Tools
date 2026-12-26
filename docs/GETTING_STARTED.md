# Getting started with Core

## Install on Linux

Install via [RTD-Setup](https://github.com/vonschutter/RTD-Setup). Use `--profile headless` for a terminal-only host or `--profile desktop` for desktop applications and Themes. The same Core commands are available in either case. For local builds, check out all repositories next to one another and pass the parent directory to Setup with `--source-dir`.

## Confirm installation

1. Open a new terminal or run `hash -r` in Bash. Check the commands and library:

   ```bash
   command -v rtd-self-update rtd-update-system rtd-simple-support-tool
   test -r /opt/rtd/core/_rtd_library && echo "RTD library found"
   ```

2. Expect paths for each command, usually under `/usr/local/bin` or `/bin`. Type `rtd-` and press **Tab** twice for completion. If a command is absent, [check registration and PATH](TROUBLESHOOTING.md#command-not-found).
3. Run `rtd-simple-support-tool`. Choose **System → System information**. Check the hostname and distribution. Press **Esc** to return and **Q** to exit the curses menu. For the classic interface run `rtd-simple-support-tool --dialog`.
4. Run `rtd-update-system --show` to see today's recorded updates. This is a report, not a request to upgrade the computer. No entries may simply mean nothing was updated today.

![Simple Support with System information selected](../modules/simple-support-tool.mod/Media_files/1-main_menu.png)

## Choose what to do next

- **New desktop:** [Install a bundle, adjust GNOME, save and undo a look](DESKTOP.md).
- **Remote machine:** [Check services, logs, users or a missing package](MAINTENANCE.md).
- **Reinstall:** [Back up, test a restore and prepare a separate USB drive](BACKUP_AND_MEDIA.md).
- **Lab:** [Build a VM template and deploy a copy](VIRTUAL_MACHINES.md).
- **Other tools or platforms:** [File utilities, VPN, security, specialist apps, Windows and macOS](MORE_TOOLS.md).

## Find help offline

Open `/opt/rtd/docs/USE_CASES.md` in a Markdown viewer, or read it with `less /opt/rtd/docs/USE_CASES.md`. The images are local. Keep the adjacent `modules` directory if you copy the documentation. From a checkout use `docs/USE_CASES.md`. For implementation details, see the [core manual](../core/README.md).
