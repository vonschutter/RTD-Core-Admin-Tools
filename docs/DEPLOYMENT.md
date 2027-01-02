# Release and installation contract

Use [RTD-Setup](https://github.com/vonschutter/RTD-Setup) for Linux installations. Push tested changes directly to `main` in the affected RTD repositories. Normal installations, repairs and updates fetch Core, [Desktop](https://github.com/vonschutter/RTD-Desktop-Admin-Tools) and Themes from their respective `main` branches as required by the profile. A component update needs no Setup edit or release tag. Keep cross-repository changes compatible during rollout and publish new dependencies first.

The installer verifies the checked-out branches and records the actual commits in the receipt. Those IDs describe the installed files, not what to fetch next. `--source-dir` also uses committed `main` branches; use Setup's `tests/test-rtd` for uncommitted changes. The `core_rev=main` line in Setup remains a compatibility marker for older self-updaters.

[Architecture diagrams](ARCHITECTURE.md) · [Setup sequence and recovery](https://github.com/vonschutter/RTD-Setup/blob/main/docs/ARCHITECTURE.md)

## Component selection

The Linux picker and `--components` can select Desktop Admin, Theme Studio and Document Templates independently. Each requires Core. Setup passes an explicit list; a missing checkout is never treated as a request to drop a component. Installers that pass only a profile still get Core for headless or Core, Desktop and Themes for desktop and VDI.

The engine writes `.rtd-components` beside `.rtd-profile` in the candidate tree. Setup reads these before checking Python prerequisites, so automatic updates and repairs keep the selection and rollback restores it. A previous installation without this marker uses its profile defaults. Optional Virtualization Workstation has its own installer, receipt and lifecycle outside the Core transaction.

## GNOME prerequisites and defaults

Live desktop and VDI installs with GNOME Shell verify the GMenu 3 typelib, including when Themes is omitted. The `gnome-menu` capability checks an actual import after resolving native packages. Selecting `tweaks` adds Desktop Admin for its extension installer. Core checks Ubuntu Dock and Dash to Dock before trying packages and the GNOME extension service. Without GNOME Shell it does not install a desktop.

The receipt tracks the optional GNOME login action independently of component revisions. It uses `bash /opt/rtd/core/_rtd_library --oem-tweaks` as the account owner, preserves unrelated extensions and records successful completion under `$XDG_STATE_HOME/rtd/gnome-usability-v1`. Re-registration and rollback preserve the selected action. User preferences are not part of system rollback.

The separate Software Bundles OEM action seeds only a one-time desktop-specific login command for future accounts instead of copying dconf databases or personal Plasma files. Review existing machine skeletons separately: upgrades do not delete pre-existing files. Neither path automatically styles a terminal.

### Upgrading older OEM systems

Inspect existing account templates in `/etc/skel` before creating new accounts. Earlier versions could copy a desktop user's entire dconf database, Plasma configuration or local data there. Back up and review the contents before removing anything. The installer cannot distinguish a deliberately customized skeleton from an older automatic copy.

Core no longer logs preference values. Existing logs and unattended media may still contain credentials. Restrict access, rotate exposed credentials and replace the example account, wireless and disk passwords with deployment-specific values before generating images. Existing unattended profiles and their login credentials are not silently changed on update.

## Component installation interface

Setup checks out each selected branch once and invokes [Core](../core/rtd_install.py) with the staging directory, profile, selection and target root. Application components supply exactly one version 1 manifest: `modules/installer/install.json` or the root `install.json`. All source paths are relative to the repository root in either layout. [Desktop](https://github.com/vonschutter/RTD-Desktop-Admin-Tools/blob/main/install.json) needs only data. [Themes](https://github.com/vonschutter/RTD-Themes/blob/main/modules/installer/install.json) also invokes its existing installer.

| Field | Contract |
| --- | --- |
| `prefix`, `mounts` | Default destination relative to the installed tree, with exact file or top-level directory overrides. No absolute paths, parent traversal or overlapping files. |
| `required`, `commands` | Tracked source paths and mandatory registered executable names. Failure prevents activation. |
| `exclude` | Additional source-only paths. Core also excludes tests, agent instructions, development scripts and the staging installer. |
| `installer`, `assets` | Optional tracked Python installer and dedicated `<component>/assets` directory (older `*-assets` directories remain supported). Only trusted, verified checkouts may supply code. |

Core invokes `python3 -I -B INSTALLER --managed LIVE ASSETS PLAN REVISION` under the deployment lock. The installer uses its existing checkout, stages generated files at ASSETS and writes PLAN as JSON mapping root-relative registrations to `["file", text]` or `["link", absolute_target]`. LIVE is the final path, not a writing destination. File entries carry `X-RTD-Managed=true`; links must point inside the installation. Only declared launchers and approved desktop data directories are accepted. A GUI descriptor with `provided: true` requires a component-rendered launcher instead of the default one.

For an older component registration missing from the receipt, the installer may supply `["file", text, previous_sha256]` or `["link", new_target, "link:<previous_absolute_target>"]` after verifying its own prior output. Core accepts this only in approved shared data directories, checks the exact file digest or previous RTD link target again and journals the original for rollback. An existing receipt takes precedence. The new receipt stores only the two-element registration, so the migration cannot authorize a later overwrite.

Only live installs provision system dependencies. A redirected root still needs a working local reader to build the assets. The transaction records file hashes, generated tree digests (including symlink targets), component registrations and the installed Git revisions. Re-registration reuses the saved plan without fetching, extracting or provisioning. A failed stage leaves the live tree untouched; a failed activation restores the journal. Rollback does not remove OS packages, system extensions or personal settings. Back up changed assets before explicit repair.

## Installed layout

Core owns `/opt/rtd/core`, the shared library, terminal modules, their graphical variants and the local handbook. Desktop augments the same `modules/` tree with separate files. RTD-Themes keeps Studio and its pack catalog under `themes/modules/Theme-Studio/`, with generated icons, sounds and their receipt under `themes/assets/`. Core registers tracked descriptors from selected application components’ `<component>/modules/` directories alongside its shared modules. Template files and generated assets cannot publish commands. The engine rejects collisions between components. See [the ownership inventory](REPOSITORY_SPLIT_INVENTORY.csv) for the original migration baseline. Source tests are excluded. The profile lives in `/opt/rtd/.rtd-profile`; `.rtd-install.json` stores revisions, managed hashes and registrations. A single previous tree and registration journal at `/opt/.rtd-previous` support rollback. Keep your own backup before migrating. A pending activation is recovered under the installation lock. Package, account and first-login changes are independent of file rollback.

Each module declares public command filenames in a JSON object in `tools.json` (or a separately named `*tools.json` for a shared directory). The optional top-level `_documentation` object contains only text fields; the installer and source index exclude it from the command list. An empty command object creates a link without generating a menu entry. A GUI record supplies a name, icon, optional companion filename, argument list and optional desktop restriction. Example:

```json
{
  "_documentation": {
    "purpose": "Register the Example command and its desktop shortcut.",
    "used_by": "Core reads this during installation and --register.",
    "how_it_works": "The menu passes --gui to the adjacent rtd-example executable.",
    "example": "rtd-example --gui"
  },
  "rtd-example": {
    "name": "RTD Example",
    "icon": "Media_files/rtd-example.svg",
    "args": ["--gui"],
    "requires": "frontend.py"
  }
}
```

The [application icon](ICON_DESIGN.md) belongs to its module. The registration engine checks the tracked SVG in staging and writes the final installed path, including for redirected roots. Legacy system icon names remain readable during upgrades.

All declared commands get links under `/usr/local/bin`. Desktop and VDI also get menu entries in `/usr/share/applications`. Never register helpers by changing their executable bits. To reconcile a split installation, use the installed Core registration helper with `--register`. Do not launch package installers during discovery.

## Shared document templates

Use `bash rtd-me.sh.cmd --auto --templates` with current Setup to add the collection to the saved selection. The data-only [RTD-Tempate-Repository](https://github.com/vonschutter/RTD-Tempate-Repository) has no installer. Core maps only tracked files below `Templates/` to `/opt/rtd/templates/`, including nested directories. Even script examples are non-executable files. An empty collection, symlink or unmanaged destination collision stops activation. The receipt covers the documents and the XDG autostart entry; rollback restores both.

The login action and Setup invoke `bash /opt/rtd/core/_rtd_library --sync-templates` as the account owner. It links the shared folder as `RTD` or, on a conflict, `RTD Templates` in the user's configured XDG Templates directory. It records only its own link under `$XDG_STATE_HOME/rtd/templates-link` (normally `~/.local/state/rtd/templates-link`). When the directory changes, is disabled or Templates is no longer installed, the next sync removes only the recorded link if it still points at this installation. No privileged home-directory scan is needed.

## Graphical startup and permissions

Core-generated menu entries use the library’s `--launch-gui` route. The optional `needs` list in the module descriptor names startup capabilities, for example `["gtk3-python"]` or `["admin", "dialog-ui"]`. Put `admin` first for a software installer. Host commands may specify a package alias as `command:package`. Component-provided launchers such as Theme Studio handle startup errors in their own standalone entry point.

The guard checks prerequisites before starting the original command, preserves its arguments and reports an error if it fails. It never automatically retries an application that could already have made changes. Applications can use `software::desktop_app` for dependencies that can run as Flatpaks. A user-only installation does not configure system Flathub or install Flatseal. Host libraries and command-line tools require native packages.

The non-prompting sudo check uses listed privileges or conventional administrator groups when policy requires authentication. It is not an authorization grant. System installations still use PolicyKit or sudo. Automatic dependency preparation uses existing authority only and reports failures on stderr.

## GNOME background registration

When Themes is selected, the Themes installer builds `/usr/share/gnome-background-properties/rtd-themes.xml` from verified pictures expanded into `/opt/rtd/themes/wallpaper` and the display-matched `assets/wallpapers` collection. The system link `/usr/share/backgrounds/RTD` points to those same files. The installer also supplies individual Plasma links under `/usr/share/wallpapers` and icon links under `/usr/share/icons`. Core includes these paths in the installation receipt and undo journal. Removing Themes removes the managed registration; rollback restores it. A conflicting local catalog is not silently replaced.

Setup omits `payload/*/variants/` from sparse component downloads. Core excludes those archives from the runtime tree. An installer with `"expanded": true` may place regular, non-executable data beside its plan in `<component>.expanded/`. Core records these files under the component prefix exactly like tracked files. This keeps existing wallpaper paths valid for saved looks, custom slideshows and rollback.

An older OEM catalog may already register some paths. The two registration paths avoid adding duplicates. Themes can therefore legitimately produce an empty catalog. During an upgrade from an older managed overlay, Themes verifies its asset receipt, icon tree and exact historical catalog output before requesting migration. A comment alone is not proof of ownership for an unregistered catalog. System packages and compatible extensions installed as prerequisites are independent of rollback. No extension is enabled and no background is selected by this registration step.

## RTD application category

All graphical commands use the custom category `X-RTD`. The desktop and VDI installers register a single **RTD** menu under the standard XDG applications merge directory with its own directory entry. On SUSE, default launchers additionally declare the standard System category for menus that do not load the merge file. Theme Studio uses Settings and DesktopSettings in both installation modes. The desktop validator may issue a hint about the lack of a standard main category; the supplied menu handles this category explicitly.

GNOME Shell uses its own per-user folders. A GNOME-only login helper adds the RTD category and installed launcher IDs while respecting exclusions, without replacing existing folders or requiring the full OEM grid layout. The login action (`--app-folder`) only reconciles membership. Other desktops use the XDG menu. Headless installations register neither a menu nor the GNOME app-folder hook. The optional Templates login action is independent of the menu.

### Refreshing live launchers

After a successful local install, update, repair or rollback, Setup checks the resulting profile and runs `bash /opt/rtd/core/_rtd_library --refresh-desktop` as the desktop user, never as root. The normal supervisor does this after elevation returns. A direct sudo launch can drop back to the invoking user if the desktop session is available. Remote, headless, test-root and guest handoff operations do not change a running desktop. Older rollback targets can fall back to their login action.

GNOME Shell can keep a tile for the old version of an application even after reading the new launcher. For an existing RTD folder, the library waits six seconds for Shell to process file changes. It briefly detaches the RTD folder from the grid and appends an empty page to trigger a redraw. It restores the original folder list and layout, including an unset layout, on completion or interruption. It checks for intervening edits before restoring. This step requires an active GNOME Shell session, writable settings, GSettings, D-Bus and dconf. It does not change favorites, exclusions or the selected icon theme.

Plasma uses the available KDE 6 or 5 service cache builder. Xfce requests a desktop reload. Other supported menus use `xdg-desktop-menu forceupdate --mode user` as a fallback. Refresh failure is a warning, not a failed installation. No shell is restarted and no cache directory is deleted.

## Guest builds

Use `--profile headless --handoff oem` for server login setup, `--profile vdi --handoff template` for the RTD first-login workflow, or `--noninteractive --handoff tools-only` for an externally managed build. Workstation uses `--handoff workstation` for configured desktop accounts and owns verification, automatic sign-in and shutdown. Linux media request Core on servers or Core and Desktop on graphical guests. All handoffs install Base CLI. The single Linux post-config entry point uses the template marker to distinguish automatic resealing from ordinary setup. The owner’s first login runs Setup for desktop defaults and optional applications, not a second installer embedded in the answer file. A headless builder can still produce VDI and Windows media. The Windows builder uses the installed installer copy or `RTD_INSTALLER`. By default, new Linux guests fetch Setup from `main` and need access to the component and package sources. For a controlled mirror configure `GIT_RTD_SRC_URL` and `RTD_SETUP_REF` before rendering, and configure component sources in the mirrored installer. AutoYaST and Agama stage a first-boot service; inspect `/var/log/rtd/rtd-install-bootstrap.log` if networking fails. Rebuild older images that still assume Setup contains Core.

## Checks

From this checkout run `python3 -B core/sync-module-bootstraps.py --check`, then repeat with `--modules ../RTD-Desktop-Admin-Tools/modules`. Also check `--modules ../RTD-Themes/modules`. Use `python3 -B -m unittest discover -s core/tests`. Check [the migration plan](REPOSITORY_SPLIT_PLAN.md) for the full OS and release qualification matrix.
