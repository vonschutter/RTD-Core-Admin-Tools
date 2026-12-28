# RTD Simple Support Tool

[Back to Tool Reference](../../docs/TOOLS.md) | [Back to Modules](../README.md)

![RTD Simple Support Tool](Media_files/header-time.jpg "RTD Simple Support Tool")

## Purpose

`rtd-simple-support-tool` presents common support operations in a terminal-oriented menu, making it practical to inspect or maintain a Linux computer locally or through a remote shell without remembering each individual RTD command.

![Simple Support in Byobu with System selected in the two-pane ncurses menu](Media_files/1-main_menu.png)

## User manual

Open **Help → User manual** or [read the plain-text manual](doc/manual.txt).
In ncurses, the left pane lists sections and the right pane shows the
highlighted topic. **↑/↓** browses, **Enter** or **→** opens a section,
**←** goes back a level, and **C** returns to the chapter list. Scroll the
text with **Page Up/Down** or switch panes with **Tab**. Narrow terminals
display one pane at a time.

Press **/** to search across all sections and **n** or **N** to move
between matches. **Esc** closes the browser. From the main menu, **?** or
**F1** jumps to the highlighted item's instructions without running it.
Classic Dialog offers chapters and a searchable full manual. The text is
bundled with the module and works offline.

Run `rtd-simple-support-tool --manual` without Byobu or administrator
privileges. Redirecting or piping the command prints the original file:

```bash
rtd-simple-support-tool --manual | less
```

For a standalone copy, keep `doc/manual.txt` alongside the launcher.

## Good For

- Initial investigation of a Linux computer during a support session.
- Running common maintenance tasks through a single menu.
- Supporting a remote Debian-family or RPM-family host over SSH.

## Available Tasks

The menu exposes workflows such as:

- Listing and managing local users and groups.
- Listing and managing systemd services.
- Searching, installing, and removing native packages on Zypper and APT systems.
- Displaying system information.
- Updating installed software.
- Creating and deploying virtual machine templates.
- Reporting on or cleaning package repository configuration.
- Showing public system location information.
- Checking whether a proposed password appears in a breach-data service.
- Reviewing local security controls, cached vendor advisories, access logs and configuration changes.
- Managing temporary firewall grants, SSH restrictions, ClamAV scans and scheduled checks.

The exact operations available depend on the installed RTD library and tools on the target system.

## Requirements

- Bash and the RTD `_rtd_library`.
- Byobu for reconnectable sessions. An existing tmux or Screen session is reused.
- Python 3 with the standard `curses` module for the default interface, or
  `dialog` for the classic interface. The security dashboard and its related actions
  use the [Core security worker](../../core/rtd_support_security.py) and Python 3 in
  **both** modes. No Python packages need to be installed with pip.
- Administrator authorization for tasks that change the system.
- Network access for operations that query remote services or download packages.

## Quick Start

```bash
rtd-simple-support-tool
```

To force the Bash and Dialog interface, even when Python is available:

```bash
rtd-simple-support-tool --dialog
```

The tool checks for a usable terminal and [Python renderer](support_menu.py)
before the first menu. If the check fails, it selects Dialog for the whole
session. Both modes use the same Bash actions. A standalone copy of the Bash
script can still run without the Python file.

<details>
<summary>Preview the classic Dialog interface</summary>

![Classic Dialog menu showing the six support categories](Media_files/dialog.png)

</details>

When running a copy directly rather than an installed command:

```bash
bash /path/to/rtd-simple-support-tool
```

## Navigating over SSH

Start as your normal administrative user. Byobu starts before sudo, so after
an SSH disconnect you can sign in as the same user and run `byobu` to reattach.
With Byobu's tmux backend you can also rerun the original command, including
`--dialog` if used. The two modes have separate named sessions.

At 72 columns or wider, the curses interface shows categories on the left and their
actions on the right. Use **↑ / ↓** to move, **← / →** or **Tab** to switch
panes, and **Enter** to open the selected action. **Esc** returns to the
categories; **Q** exits. The launcher remembers the last action you opened.

Narrower terminals show one pane at a time. Use **Space** to toggle checklist
items, **Enter** to accept, and **Esc** to cancel. In reports, scroll with the
arrow keys or **Page Up / Page Down**. Press **Esc** to stop following a live log.
Dialog mode presents the same choices in successive menus with **Back** and **Exit**.
Dialog boxes use the classic 90-column by 20-row layout with 12 list rows,
shrinking to fit smaller terminals.
External full-screen monitors such as Glances keep their own controls.

| Category | Actions |
| --- | --- |
| ⚙ System | System information, performance, logs, and systemd services |
| ♟ Users & groups | Browse and create local users and groups |
| ▦ Software | Search, install and remove packages, update software, manage Ubuntu PPAs, install terminal tools, remove fonts, and upgrade the OS |
| ◇ Security | Security overview, hardening, firewall, SSH, antivirus, advisories, privileges, logs, Fail2Ban, integrity, encryption, schedules, exports, passwords and passphrases |
| ▣ VMs & media | Manage virtual machines and create server or desktop installation media |
| ⓘ Help | Read the user manual, reconnect to Byobu after an SSH interruption or read about the tool |

![Software menu with package search, updates and repository tools](Media_files/4-softw.png)

### Watching software updates

**Software → Update all software** shows live native package, Snap and Flatpak
output. **Choose software updates** runs only the checked channels in one console,
then shows the usual results and reboot check. Answer package questions directly
in the console. Progress redraws replace the current line rather than filling
the screen. When the command exits, the view opens at the latest output. Use
**Page Up** to review earlier messages and **Enter** to return. Classic Dialog
uses the underlying terminal and pauses before returning to the menu.

### Browsing users, groups, and services

Choose **Users & groups → Browse local users** or **Browse local groups** for
accounts on this machine. Choose **System → Manage system services** for loaded
systemd services and installed service files. The list shows runtime state
separately from boot settings.

![Service browser showing runtime and boot states, with alsa-restore.service selected](Media_files/services.png)

Use the arrow keys or **Page Up / Page Down** to scroll. **Home** takes you to
**Filter by name**. In curses, **/** opens the filter directly.
Enter part of a name in any letter case, or clear the filter
to show everything. Press **Enter** on a row to see its full name and choose an
action. The first action shows account details, group members, or service status.
**Back** returns to the list with your filter and selection preserved.

Changes require confirmation. Deleting a user keeps their home directory.

### Security overview

Open **Security → Security overview**. The first screen reports local observations;
it does not refresh repositories, start scans, apply hardening or change rules.
Select a row for its recommendation, then press **Enter** to open the corresponding
tool. Return to the overview to refresh it. The standalone Bash launcher offers to
fetch a temporary, checksum-verified worker if the Core copy is missing. Missing
Python, ClamAV and Fail2Ban packages are offered when needed, not during inventory
of optional controls. Declining a dependency leaves the action unstarted.

- **OK** applies to the specific check only. **INFO** provides context, not a pass.
  **REVIEW** and **ATTENTION** call for investigation; neither proves compromise.
  **UNKNOWN**, **MISSING** and **N/A** distinguish insufficient evidence, missing tools
  and inapplicable checks.
- **Hardening assessment** provides server, desktop, internet-facing and virtualization
  guidance. Desktop and VM profiles check Secure Boot; others emphasize login policy
  or forwarding. **Custom** filters the report to the selected categories. This is
  a review, not an automatic policy rewrite.
- **Security updates and advisories** uses the local APT simulation, DNF security
  advisories (including vendor details), or Zypper security patches. APT shows
  security-labelled candidate origins, not an exhaustive CVE list. Held packages,
  stale caches and missing repositories can hide updates. Standard support dates
  come from local distribution metadata when available. Verify extended support
  separately. Use **Software → Choose software updates** for maintenance.
- **Local privileges**, **Authentication and audit logs**, **Fail2Ban management**
  and **Disk encryption status** show local accounts/groups, SSH events, sessions,
  recent audit entries, jail status and the storage tree. Group membership is not
  the entire sudo policy. SSH counts are log entries, not distinct people or
  attempts. Raw details may contain identifying information.

### Changes during a remote session

Keep a second administrative connection and recovery access available.

1. **Firewall rules and temporary access** shows UFW, firewalld and native nftables
   information. A grant needs one active UFW or firewalld manager, a specific
   source address or CIDR, port, TCP/UDP and a lifetime of 15 or 60 minutes.
   UFW prepends a tagged allowance after arming a persistent systemd expiry job.
   Firewalld uses a runtime timeout in its default zone. Check that the intended
   interface uses that zone. Native nftables is inspection-only. This action never
   enables a firewall, changes default policy or resets other rules.
2. **SSH access policy** can prohibit direct root login, require public keys, or
   limit authentication attempts. Check conditional Match rules and MFA first.
   Each trial writes a separate `00-rtd-support-*.conf` in the OpenSSH server
   drop-in directory. RTD checks syntax and effective global values and reloads
   the active systemd service. **Test a fresh non-root connection and sudo before
   choosing Yes.** No/Esc undoes the change; if disconnected, the three-minute
   systemd timer reverts it. Existing files are never replaced. If an administrator
   edits a trial file, RTD refuses to remove it; inspect it from recovery access.
3. Check **Scheduled security checks → Show scheduled jobs** for pending
   `rtd-security-undo-*` timers. Check the matching service journal if an undo
   fails, then recheck actual rules or SSH settings. No timer can recover a
   host with a stopped service manager or broken configuration.

### Malware, integrity and recurring checks

- **Antivirus and quarantine** offers Downloads, an absolute directory or the root
  filesystem. The default is report-only. Scans stay on one filesystem and skip
  symlinks, virtual filesystems and RTD security storage. Scan separate mounts
  individually. Review the engine/database version; a refresh request to a
  running freshclam service is asynchronous. ClamAV detections are reported
  separately from execution errors. The explicit **move detections** action can
  disrupt applications. **Release for manual review** puts an isolated file in
  private storage, not back into a live application.
- **Configuration integrity** compares content hashes, ownership, permissions and
  symlink targets for selected local account, SSH, sudo, PAM, sysctl and firewall
  configuration. Accept a baseline only on a trusted host. Local baselines are
  not tamper-proof and are not backups.
- **Scheduled security checks** creates daily or weekly systemd timers for a
  report or a report-only scan of `/home`. Each runs a private copy of the worker
  as root and retains the latest result. Remove and recreate the timer to change
  frequency or adopt an updated worker. Removal does not delete reports.
- **Export security report** saves text, HTML or JSON with private permissions in
  `/var/lib/rtd-support-security/reports`. Exports omit usernames, addresses,
  raw logs and rule text. The parent directory also contains security-worker
  history, the approved baseline, job data, quarantine and released files.
  Review reports before sharing. Nothing is uploaded automatically.

## What It Changes

The menu itself is a launcher. Reporting choices are read-only, while update, cleanup, backup, or configuration choices may install packages, modify configuration, or write backup data. Review the selected action before confirming it.

## Related Tools

- [`rtd-update-system`](../oem-system-update.mod/README.md) for direct software updates or today's update report.
- [`rtd-system-hardware-information`](https://github.com/vonschutter/RTD-Desktop-Admin-Tools/blob/main/modules/system-hardware-information.mod/README.md) for a graphical local hardware report.
- [`rtd-oem-backup-linux-config`](../system-user-backup.mod/README.md) for user data backups before rebuilding a machine.
