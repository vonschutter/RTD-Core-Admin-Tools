# RTD application icons

[Tool reference](TOOLS.md) · [Installation contract](DEPLOYMENT.md) · [Architecture](ARCHITECTURE.md)

Each graphical command has a distinct silhouette. Look for the orange package to install software, the green folder to back up an account, or the blue cube to manage VMs. The two game utilities share a maintenance gear; the vehicle identifies the game.

[![RTD family: sixteen icons shown at 128 pixels on a light background and 48 and 24 pixels on dark backgrounds](images/rtd-icons.png)](images/rtd-icons.png)

The sheet is a review image, not an icon source. Setup and Virtualization Workstation have separate installers. The folder artwork is for the XDG menu; GNOME Shell builds its own folder preview from the applications inside it.

## Drawing an icon

- Start from the [Theme Studio palette](https://github.com/vonschutter/RTD-Themes/blob/main/modules/Theme-Studio/Media_files/rtd-theme-studio.svg) and [Software Bundles package](../modules/oem-bundle-manager.mod/Media_files/rtd-oem-bundle-manager.svg) for proportions and detail.
- Use a transparent 128 × 128 SVG with `viewBox="0 0 128 128"`. Leave about 6–12 units around the subject. Favor a recognizable outline over a common square background.
- Use rounded joins, a dark outline in the subject’s hue (usually 4 units), a two- or three-stop gradient lit from above and a restrained highlight. Avoid text, fonts, scripts, external references, encoded bitmaps and fine details needed to identify the app.
- Use a different object as well as a different color. Examples: amber for installation media, green for recovery, blue for virtualization, violet for appearance and cyan for hardware. On a dark background, use a pale inner edge where necessary.
- Check the actual SVG at 128, 48 and 24 pixels on light and dark surfaces. Compare with neighboring icons, especially tools with related functions. Update the contact sheet if the family changes.

## Shipping it

1. Put the SVG beside its owner, at `modules/<module>/Media_files/<command>.svg`. A module with two graphical commands supplies two icons. Use the exact case of `Media_files`.
2. Declare the module-relative path in the existing command descriptor. For example, [VM Tool](../modules/vm-tool.mod/tools.json) uses `"icon": "Media_files/rtd-vm-tool.svg"`. Do not add a separate icon installer, install a system-wide theme or depend on Theme Studio.
3. Core verifies the path, file, SVG root and receipt hash before publishing a final absolute `Icon=` path. Missing or modified tracked artwork fails registration. A component that supplies its own launcher must resolve the same descriptor against its final module location. Headless systems receive no desktop entries.
4. Use the same artwork for the window. GTK frontends add the module artwork directory to the process icon search path and set the icon name without the extension. Match the desktop ID or `StartupWMClass` where supported. Pass YAD its icon path. Zenity versions and terminal emulators may use their own window icon; never replace the system default to work around that.
5. Setup verifies its own artwork for downloaded launches. Workstation owns its own desktop entry and packaging. Neither needs the Core module tree to start.

## Checking a change

Run `python3 -B -m unittest discover -s core/tests -p test_split_install.py` from Core with the other checkouts alongside it. The isolated desktop test checks the launcher filenames, uniqueness, hashes, invalid input, selection changes and rollback. Use [Setup's local deployment test](https://github.com/vonschutter/RTD-Setup/blob/main/docs/GETTING_STARTED.md) with a private root for the full assets. Validate the installed entries with `desktop-file-validate`, then check the application grid, task switcher and dock in a desktop session. Setup [refreshes local menus](DEPLOYMENT.md#refreshing-live-launchers) after successful updates. Check an existing GNOME folder as well as a fresh login: its tiles should show the new artwork without changing the saved grid, favorites or exclusions. An already running application may retain its window icon until reopened.
