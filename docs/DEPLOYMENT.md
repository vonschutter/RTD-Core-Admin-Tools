# Release and installation contract

Use [RTD-Setup](https://github.com/vonschutter/RTD-Setup) for Linux installations. It pins the commits of Core, [Desktop](https://github.com/vonschutter/RTD-Desktop-Admin-Tools) and Themes. Keep every revision reachable and publish the versioned Setup tag referenced by guest templates (currently `rtd-split-v1.3`). Release Core and Desktop before publishing the installer. To issue a new release, set the next guest tag in the library, run the tests, commit all three component repositories, update the installer pins and the Windows splash URL, then tag the tested installer. Coordinate the Workstation installer digest with that tag. Do not move an existing release tag.

## Installed layout

Core owns `/opt/rtd/core`, the shared library, terminal modules, their graphical variants and the local handbook. Desktop augments the same `modules/` tree with separate files. RTD-Themes supplies Theme Manager, Theme Studio and the look-switcher alias at their original `modules/` paths. Its other files, including `packs.json` and the archives, live under `themes/`. Always publish these three component revisions before updating Setup. The engine rejects collisions between components. See [the ownership inventory](REPOSITORY_SPLIT_INVENTORY.csv) for the original migration baseline. Source tests are excluded. The profile lives in `/opt/rtd/.rtd-profile`; `.rtd-install.json` stores revisions, managed hashes and registrations. A single previous tree and registration journal at `/opt/.rtd-previous` support rollback. Keep your own backup before migrating. A pending activation is recovered under the installation lock. Package, account and first-login changes are independent of file rollback.

Each module declares public command filenames in a JSON object in `tools.json` (or a separately named `*tools.json` for a shared directory). An empty object means command only. A GUI record supplies a name, icon, optional companion filename, argument list and optional desktop restriction. Example:

```json
{"rtd-example": {"name": "RTD Example", "icon": "computer", "args": ["--gui"], "requires": "frontend.py"}}
```

All declared commands get links under `/usr/local/bin`. Desktop and VDI also get menu entries in `/usr/share/applications`. Never register helpers by changing their executable bits. To reconcile a split installation, use the installed Core registration helper with `--register`. Do not launch package installers during discovery.

## RTD application category

All graphical commands use the custom category `X-RTD`. The desktop and VDI installers register a single **RTD** menu under the standard XDG applications merge directory with its own directory entry. No second System category is needed. The desktop validator may issue a hint about the lack of a standard main category; the supplied menu handles this category explicitly.

GNOME Shell uses its own per-user folders. A GNOME-only login helper appends the RTD category without replacing existing folders or requiring the full OEM grid layout. To apply it immediately in an existing GNOME session, run `python3 -I /opt/rtd/core/rtd-app-folder.py` as the desktop user after updating. Other desktops use the XDG menu. Headless installations register neither a menu nor a login hook.

## Guest builds

Use `--profile headless --handoff oem` for server login setup, `--profile vdi --handoff template` for the RTD first-login workflow, or `--noninteractive --handoff tools-only` for an externally managed build. The separate Workstation application owns its own guest verification and shutdown. A headless builder can still produce VDI and Windows media. The Windows builder uses the installed installer copy or `RTD_INSTALLER`. Guests need access to the release and package sources. For a controlled mirror configure `GIT_RTD_SRC_URL` and `RTD_SETUP_REF` before rendering, and configure component sources in that release. AutoYaST and Agama stage a first-boot service; inspect `/var/log/rtd/rtd-install-bootstrap.log` if networking fails. Rebuild older images that still assume Setup contains Core.

## Checks

From this checkout run `python3 -B core/sync-module-bootstraps.py --check`, then repeat with `--modules ../RTD-Desktop-Admin-Tools/modules`. Also check `--modules ../RTD-Themes/modules`. Use `python3 -B -m unittest discover -s core/tests`. Check [the migration plan](REPOSITORY_SPLIT_PLAN.md) for the full OS and release qualification matrix.
