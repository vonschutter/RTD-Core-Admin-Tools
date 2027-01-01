# System maintenance and remote support

[Task guide](USE_CASES.md) · [First installation](GETTING_STARTED.md) · [Troubleshooting](TROUBLESHOOTING.md)

## Update system software

**Use this for distribution packages, Flatpaks and snaps.** To update the RTD scripts, use the next section instead.

1. Save open work. On a remote system, start in a persistent session and arrange a maintenance window. Check space with `df -h / /var`. Confirm a recent backup and that no other package manager is running.
2. Run `rtd-update-system --show` and note what has already changed today. This is not a list of pending releases.
3. Run `rtd-update-system` to update configured package sources. Review the administrator prompt and any proposed package changes. Let the active package transaction finish. For terminal-only progress use `rtd-update-system --noui` **instead**, not as a second simultaneous run.
4. Read the result for each channel. A skipped Flatpak or Snap channel is different from a failed native update. Run `rtd-update-system --show` again, then test the program or service you wanted to update.
5. If a restart is requested, check other users and running guests before scheduling it. Afterward verify the system and dependent services. If a channel failed, inspect `/var/log/rtd/rtd-update-system.log` before retrying.

![Example update summary showing the outcome for each package channel](../modules/oem-system-update.mod/Media_files/Screenshot2.png)

**Do not confuse** `rtd-update-system update` (refreshes the updater script) with running `rtd-update-system` to update software, or with a distribution release upgrade.

## Update RTD itself

Run `rtd-self-update` from your administrative account. It fetches Setup and each component for the saved profile from `main`. Quit and reopen running tools, including those in Byobu, to load the updated code. Running over SSH does not downgrade a desktop. Registration is automatic. Use `--autoconfirm` for unattended operation.

If another RTD setup, update or registration holds the installation lock, wait for that run to finish. Check its result before retrying. Exit 75 means the second run could not start its transaction, not that the first run failed. Do not delete the lock files or use `--repair` just to resolve contention.

If an old updater fetched only Setup or the installed installer still lists fixed revisions, follow the [migration instructions](https://github.com/vonschutter/RTD-Setup#upgrading-an-existing-installation) to get the current installer. For a split installation, use `rtd-self-update --rollback` to restore the previous tree and registrations. A rollback does not undo package or account changes. Back up local edits before using `--repair` to replace managed files.

## Support a Linux computer remotely

1. Connect as your normal administrative account, for example `ssh alex@lab.example`. Confirm the host key independently and check `hostname` and `whoami`. Replace the example address with your machine.
2. Run `rtd-simple-support-tool`. It starts the persistent terminal session before requesting administrator access. On narrow screens the two columns become successive menus. Use `rtd-simple-support-tool --dialog` if you prefer the classic renderer.
3. Select **System → System information**. Note the OS and hardware. For a local graphical report, use `rtd-system-hardware-information` from the desktop session.
4. Choose **System → Performance and logs**. Start with **Activity and load** for a busy machine or **Follow system log** while reproducing a problem. Some monitors offer to install missing utilities. Press **Esc** to leave a live log; external monitors use their own exit keys.
5. If your SSH connection drops, reconnect as the same user and run `byobu` to reattach. With the tmux backend you can rerun the same support command and mode. Inspect the active job before launching it again.

![The support menu separates categories on the left from their actions on the right](../modules/simple-support-tool.mod/Media_files/1-main_menu.png)

Use **Tab** or arrow keys to change panes, **Enter** to choose, **Esc** to go back and **Q** to exit the curses menu. In Dialog use **Back** and **Exit**. The session can remember the previous selection; always read the highlighted action.

### Review local security

Start with **Security → Security overview**. Select a row to see its recommendation
and open the related tool. Review cached security updates and the hardening
assessment before making changes. Use **Export security report** for a sanitized
summary rather than sharing authentication logs. Keep a second connection available
when testing SSH restrictions. See the [security workflows and rollback instructions](../modules/simple-support-tool.mod/README.md#security-overview).

### Check hardware from a desktop

1. Run `rtd-system-hardware-information` in the affected computer's graphical session. Review dependency prompts. Start on the overview and confirm the machine and OS.
2. Select the CPU, memory, disk, USB or PCI section that matches the symptom. For a driver question, select a kernel module and use the module information control. A missing sensor reading is not itself proof of a fault.
3. Compare the result with your previous record. Remove hostnames, serial numbers and other identifiers before sharing screenshots.

![Hardware Information with the CPU view selected](images/1680304786891.png)

## Diagnose a service

**Example:** A web application stopped after an update. Use the actual service name on the target; it may be `apache2.service`, `httpd.service` or another unit.

1. Open **System → Manage system services**. Use **/** in curses or **Home → Filter by name** and enter part of the unit name.
2. Read the two state columns separately. **Active** means running now; **enabled** is a boot setting. A one-shot service can legitimately show inactive after successful execution.
3. Press **Enter → Service status**. Read the exit status and recent messages. For more detail, for example, run `journalctl -u httpd.service -b -n 50 --no-pager` for that unit on the current boot.
4. Correct the reported problem before choosing **Start** or **Restart**. Restart interrupts existing users. Do not restart the only service keeping you connected without recovery access.
5. Return to the filtered list and recheck the runtime state. Test the actual application. Use **Enable at boot** only when the service should also start after a reboot. To undo a boot-setting change, restore the previous enable/disable state separately from start/stop.

![Service browser showing runtime state separately from the boot setting](../modules/simple-support-tool.mod/Media_files/services.png)

## Work with users and groups

1. Select **Users & groups → Browse local users**. Filter by login name, press **Enter → Account details**, and check the full name and home directory. Directory-service accounts are not necessarily local accounts.
2. For a new account choose **Create a user**, enter the intended login details and review the confirmation. Check the result using `id alex` with that login name. Use **Change password** from the account menu when required.
3. Use **Browse local groups → Group members** to inspect a group before changing it. For a new group choose **Create a group** and verify with `getent group project`, replacing `project` with the actual name.
4. Before removal, back up data and check file ownership and running sessions. **Delete user (keep home)** does not erase the home directory. Deleting a group does not reassign its files.

## Find or remove a package

1. Open **Software → Search, install or remove packages**. On APT and Zypper systems choose **Search packages**, enter part of the name and inspect the results.
2. Use **Package information** to confirm the exact package. Choose **Install package**, review dependencies and approve the transaction. If this workflow is unavailable on your distribution, use its native package manager.
3. Verify with the application's About dialog or version output. For removal use **Remove package** and read the complete removal set. Cancel if it includes required desktop, network or remote-access components.
4. For a complete role rather than one package, use [Bundle Manager](https://github.com/vonschutter/RTD-Desktop-Admin-Tools/blob/main/docs/DESKTOP.md#configure-a-fresh-linux-workstation). Removing one package is not the same as reversing a configuration bundle.

![Software actions including package management and update choices](../modules/simple-support-tool.mod/Media_files/4-softw.png)

[More support controls](../modules/simple-support-tool.mod/README.md) · [Back to tasks](USE_CASES.md)
