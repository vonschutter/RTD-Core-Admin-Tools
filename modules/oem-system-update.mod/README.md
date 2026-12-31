# RTD System Update
< [Back](https://github.com/vonschutter/RTD-Setup/blob/main/README.md) |

![RTD Update Screenshot](Media_files/Screenshot2.png?raw=true "Executing the Script")

This module contains two companion scripts:
- `rtd-update-system`: update OS packages (APT/YUM/Zypper/PKCON), snaps, and Flatpaks from one place
- `rtd-self-update`: update or reinitialize the RTD Power Tools installation from GitHub and rebuild launchers/themes

Both tools run independently of the rest of the stack and will elevate with `sudo/pkexec` when required.

## rtd-update-system
```bash
# interactive update of all package channels
rtd-update-system

# show updates installed today without performing an update
rtd-update-system --show

# non-interactive, text-only progress (no dialog/zenity UI)
rtd-update-system --noui

# refresh the updater script from GitHub before running
rtd-update-system update

# verify snaps/flatpak channels are configured
rtd-update-system setup
```
What happens:
- elevates to root if needed, then loads `_rtd_library` helpers
- updates the native package manager, then snaps and Flatpak runtimes if present
- reports counts for updates installed through native, Flatpak, and Snap channels; `--show` prints today's recorded updates without running an update
- logs to `/var/log/rtd/rtd-update-system.log`

## rtd-self-update

See [Update RTD itself](../../docs/MAINTENANCE.md#update-rtd-itself). Use `rtd-self-update` to confirm an update, `--autoconfirm` to skip the prompt, `--repair` to replace modified managed files or `--rollback` to restore the last installation. Setup is staged separately. Public GitHub downloads get up to three attempts without a login prompt. If the download still fails, check network and repository access, then rerun the update. The failed download does not replace the installed tools. Never copy a bare Setup checkout over the installed tools.
