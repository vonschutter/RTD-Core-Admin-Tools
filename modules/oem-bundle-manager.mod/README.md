# RTD Software Bundles

[RTD Core](../../README.md) · [Install or update RTD](https://github.com/vonschutter/RTD-Setup#install)

Choose a task, such as **3D printing**, **Video production** or **Remote support**, then install the entire bundle or just the titles you need. The manager also recognizes software installed outside RTD. It doesn't assume that a previous bundle run installed every app.

Open **RTD → RTD Software Bundles** or run `rtd-oem-bundle-manager` as your desktop user. The GTK window starts full screen. **Esc** returns to a window; **F11** toggles full screen. The installer requires a sudo-authorized account. It checks access without asking for a password first. If you lack access, it explains why and exits. On an eligible account, review the plan before authenticating for changes. The read-only `--catalog` command remains available without administrator access.

![The capability list and individual application panel](image/README/main.png)

**Automation:** `--auto` is an alias for `--noninteractive`. Both install OEM defaults, not just the graphical prerequisites. Use an already authorized unattended account; sudo will not ask for a password.

**Base command-line tools** is an OEM default under Administration. Select it independently for monitoring, editing, downloads, remote access and archive handling without a graphical software stack. On a server, preview missing packages with `rtd-software plan-bundle ADM:_Base_CLI` and install just this bundle with `sudo rtd-software install-bundle ADM:_Base_CLI`.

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

## OEM setup

Open **OEM setup** even when a software install is pending or failed. Choose one action, select **Review changes** and check its effects before choosing **Apply**. Selecting another action replaces the first. Returning to **Add software** or **Remove software** restores the pending choices for that tab. These one-way operations are never included in a package batch or offered as uninstallable applications.

![OEM setup with one action selected and the original software choices retained](image/README/oem-setup.png)

**On GNOME**, the desktop and terminal action installs the shared Nerd Fonts, then runs Theme Studio as the signed-in user. It applies the **GNOME Dark** palette, **DroidSansM Nerd Font 10** and the **Titus Rounded** Starship prompt to the default supported terminal, including Ptyxis and GNOME Terminal. It checks the result before marking the action complete. Open a **new terminal window** to load the prompt. The message of the day remains an independent preference in OEM Tweaks.

![Ptyxis after GNOME OEM setup, with the rounded Starship prompt](image/README/oem-terminal.png)

The GNOME bundle no longer replaces your Bash startup file or Starship configuration with a system copy. Theme Studio manages its own section of the Bash or Zsh startup file. Reapplying the action preserves personal lines and earlier backups. On OEM systems, newly created accounts apply their own terminal settings at first GNOME sign-in.

To repair **only** the terminal on an earlier installation, run `rtd-theme-studio oem-terminal on` as the desktop user, without sudo. Check with `rtd-theme-studio oem-terminal status`. Use `rtd-theme-studio oem-terminal off` to undo that preset, not the other OEM settings.

### openSUSE

- Choose **Desktop customization → Extension Manager** for the SUSE package. If the AppIndicator extension is not packaged, RTD installs it from GNOME Extensions. Sign out and back in, then enable it in GNOME Extensions.
- **Arc GTK theme** is optional and appears when the repository provides it. The bundled Arc icons in Theme Studio are separate. **RAR extraction** uses Unarchiver; it does not create proprietary RAR archives.
- If another updater holds the package lock, RTD waits and retries without interrupting active transactions. If it stays busy, finish the other operation and choose **Retry failed**.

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

## Add a bundle by editing one file

Edit [recipes.yaml](../../core/software/recipes.yaml), not the generated Bash file. The [software catalog guide](../../core/software/README.md#add-a-recipe) includes a Photography example, the supported fields and package mappings. Keep the receipt ID unchanged when renaming a display title.

1. In a Core checkout, add the recipe under `recipes:`. Keep `default: false` for optional software.
2. Run `python3 core/software/build.py` followed by `python3 core/software/build.py --check`. Commit both generated files with your changes.
3. Preview the result using `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager --catalog` or open the manager from the checkout. Choose **Refresh** after rebuilding.

![Photography bundle with GIMP detected and darktable selected](image/README/recipe.png)

## Recipes with custom logic

Vendor installers and one-way system changes use [reviewed Bash handlers](../../core/software/handlers.sh). Do not embed executable text in YAML. The [reader](recipe_catalog.py) never sources recipes. The [worker](bundle-actions.sh) checks the selected keys again before installation, verifies packages and updates the affected records in `/etc/rtd/completed-bundles.info`. Old receipts remain valid.

## Scripted use

Use `rtd-software bundles` for recipe IDs, then `rtd-software plan-bundle ID --json` to see missing items. The [CLI reference and Ansible example](../../core/software/README.md) cover installation, capabilities and exit status. The former legacy manager is retired. Existing calls to `rtd-oem-bundle-manager --noninteractive` still use the unattended defaults.
