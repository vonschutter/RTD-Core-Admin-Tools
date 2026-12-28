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

## OEM setup

Open **OEM setup** even when a software install is pending or failed. Choose one action, select **Review changes** and check its effects before choosing **Apply**. Selecting another action replaces the first. Returning to **Add software** or **Remove software** restores the pending choices for that tab. These one-way operations are never included in a package batch or offered as uninstallable applications.

![OEM setup with one action selected and the original software choices retained](image/README/oem-setup.png)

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

Edit [core/_rtd_recipies.info](../../core/_rtd_recipies.info) **in the same checkout or installation as the manager**. Keep the existing spelling of the filename. A normal recipe needs a unique Bash function name, a short header and one literal package call per line:

```bash
recipe:_Media:_Photography () {
    # TITLE=Photography
    # CATEGORY=Creative Applications
    # ICON=camera-photo
    # DESCRIPTION=Organize and edit photographs.
    # DEFAULT=FALSE

    software::from_flathub.org org.gimp.GIMP "$@"            # GIMP
    software::from_flathub.org org.darktable.Darktable "$@"  # darktable
}
```

Save the file and press **Refresh**. Search for **Photography** or **darktable**. There is no separate catalog to update or build. If you select GIMP here and under Digital art, it appears only once in the review and runs once. The existing GIMP installation is recognized on both pages.

![Example Photography recipe after pressing Refresh, with GIMP detected and darktable selected](image/README/recipe.png)

From the Core checkout you can check your edit without installing software:

```bash
bash -n core/_rtd_recipies.info
modules/oem-bundle-manager.mod/rtd-oem-bundle-manager --catalog
modules/oem-bundle-manager.mod/rtd-oem-bundle-manager
```

- Keep the opening brace on the function line and the closing brace in column one. The name after `recipe:_` identifies the receipt. Don't rename existing IDs to change their display name; edit `TITLE` instead.
- `CATEGORY` is the sidebar section, `ICON` is a desktop icon name, and `DESCRIPTION` explains what the bundle does. The comment after a package call gives it a friendly name. Omit that comment to use the package name.
- `DEFAULT=TRUE` opts the entire recipe into unattended OEM builds. New recipes should normally use `FALSE`. This does not preselect software in the desktop picker.
- The [reader](recipe_catalog.py) recognizes literal `software::from_flathub.org`, `software::from_snapcraft.io`, `software::add_native_package` and `software::check_native_package_dependency` calls. Use one title per line. It reads text, never runs installers for discovery, and reports malformed definitions with the recipe and line number.
- Unlike a menu refresh, an elevated installation runs trusted Bash code. Only use reviewed recipes. Publish changes through Core for distribution; direct edits to installed managed files are detected during updates.

## Recipes with custom logic

If the function contains branches, loops, download URLs, setup commands or dependencies that should **not** appear in the menu, list all selectable apps in the header using `APP`. The reader then ignores the executable body. For example, a vendor recipe can handle one product without installing its siblings:

```bash
recipe:_Office:_Example () {
    # TITLE=Example office tools
    # CATEGORY=Productivity
    # DESCRIPTION=Install one or both vendor tools.
    # DEFAULT=FALSE
    # APP=vendor:example-editor | Example Editor | apt,dnf
    # APP=vendor:example-viewer | Example Viewer | apt,dnf

    if [[ ${1:-} == --product ]]; then
        # The picker passes one of the declared package names as $2.
        install_example_product "$2"
    else
        # A full OEM run calls the recipe without arguments.
        install_example_product example-editor
        install_example_product example-viewer
    fi
}
```

This example illustrates the interface; supply the actual vendor helper and package IDs. The MEGA and Proton functions in the recipe file are working examples.

| Declaration | Meaning |
| --- | --- |
| `# APP=source:package \| Display name` | Select `native`, `flatpak`, `snap` or `vendor`. Only vendor installs invoke the defining recipe with `--product NAME`. Use the installed native package ID for detection and removal. |
| Optional third field | Restrict the row to platforms such as `apt,dnf` or `suse`, or require an existing file manager with `has:nautilus`. |
| `# ACTION=Apply desktop settings` | A one-way configuration task. The manager runs this recipe separately, never as an uninstall. |
| `# GROUP=Another capability` | Start another menu section inside a historical recipe. Matching titles from multiple recipes share one page. |
| `# EXTRA=source:package \| Display name` | An optional desktop choice that is not required for the OEM receipt. |

The [Bash worker](bundle-actions.sh) reads the definitions again before applying changes, verifies each package and updates affected records in `/etc/rtd/completed-bundles.info`. A partial selection is not recorded as a full recipe. The [tests](../../core/tests/test_bundle_manager.py) cover discovery, shared apps, defaults, custom workers and removal using substitute package managers.
