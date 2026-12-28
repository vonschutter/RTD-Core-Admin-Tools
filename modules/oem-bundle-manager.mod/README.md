# RTD Software Bundles

[RTD Core](../../README.md) · [Install or update RTD](https://github.com/vonschutter/RTD-Setup#install)

Choose a task, such as **3D printing**, **Video production** or **Remote support**, then install the entire bundle or just the titles you need. The manager also recognizes software installed outside RTD. It doesn't assume that a previous bundle run installed every app.

Open **RTD → RTD Software Bundles** or run `rtd-oem-bundle-manager` as your desktop user. The GTK window starts full screen. **Esc** returns to a window; **F11** toggles full screen. You can browse without an administrator password.

![The capability list and individual application panel](image/README/main.png)

## Install software

1. Choose **Add software**. Browse on the left or use **Ctrl+F** to search by task, title or package ID. A count such as **1/4** means one of the four titles is installed for the system.
2. Select a capability. **Add bundle** selects all missing titles, not the ones already installed. Click individual rows to add or exclude titles. For example, choose **Web compatibility**, select the bundle, then leave out Edge if you only need Opera and Vivaldi.
3. You can select items from several bundles. When a search narrows the application list, **Add matches** selects only the visible results. **Clear** resets the selection in the current mode.
4. Choose **Review changes**. Check the names and sources, then choose **Install** and authorize the operation. **Back** returns to the picker without applying changes.

![Selecting two applications rather than every browser](image/README/install.png)

RTD's Bash library handles required packages, Flatpak and Snap setup, and vendor installers. Native packages and their dependencies come from your distribution. Store availability, CPU support and licensing can vary by distribution. Flatseal is selectable separately. You do not need to select dependencies like Remmina when installing one of its plug-ins.

## Remove software

Choose **Remove software** to see installed titles. **Remove bundle** selects the installed members of the capability; click a row to keep it. If you only need to remove one application, select that row alone. Review the list and choose **Remove**.

![Selecting installed media players for removal](image/README/remove.png)

**Removal affects all users, including packages installed outside RTD.** Back up application data first. The manager does not run a global autoremove or request Flatpak data deletion. Native removal stops if it would break another package's dependency. Removing a title does not undo configuration changes or remove repositories. Personal Flatpaks are not managed here.

**System setup** offers one-way OEM actions, such as installing fonts and applying workstation settings. These run separately, one at a time, and are not offered as uninstallable applications.

## Progress and recovery

The window shows the current title, overall progress, command output and success count. **Hide** lets work finish without the window. **Retry failed** runs only the items that did not complete. Resolve package locks, connectivity, missing repository or authorization errors first. **Back to bundles** scans again; **Refresh** picks up external changes. If a package service cannot be queried, its applications are unavailable rather than reported as missing.

## Commands and maintenance

| Command option | Behavior |
| --- | --- |
| No options or `--install-menu` | Browse capabilities and add applications. |
| `--remove-menu` or `--installed` | Browse installed software. No removal until confirmed. |
| `--catalog` | Print the applicable bundles, package IDs and system inventory without GTK or elevation. |
| `--noninteractive` or `--install-defaults` | Run the existing default OEM recipes without a display, as used in automated builds. |
| `--about`, `--help` | Desktop overview or terminal usage. |

The supported installation is [RTD Setup](https://github.com/vonschutter/RTD-Setup#install). A standalone launcher can use an installed module or offer to download the current Core checkout. `rtd-oem-bundle-manager-legacy` remains available for the older interface.

The [catalog](catalog.psv) groups titles by capability. Each row has an allowlisted source and package ID, a display name, the previous [recipe](../../core/_rtd_recipies.info) IDs it contributes to, and optionally a platform or file-manager restriction. Use `-` for no prior receipt. [The worker](bundle-actions.sh) checks the selected IDs and verifies package state after each change. It updates affected records in `/etc/rtd/completed-bundles.info` without treating a partial selection as a completed recipe. The [tests](../../core/tests/test_bundle_manager.py) check coverage and use substitute package managers.
