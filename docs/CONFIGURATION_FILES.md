# RTD-Core-Admin-Tools configuration files

Read the documentation at the top of each JSON file for its purpose, consumers and an example. JSON does not support comments. In command descriptors, Core reserves only the top-level `_documentation` object for explanatory text. All other keys must name public commands.

## Package and bundle data

[packages.yaml](../core/software/packages.yaml) describes how to satisfy a capability on each distribution. [recipes.yaml](../core/software/recipes.yaml) groups those capabilities and applications into selectable bundles. Actions that cannot be represented as package lists belong in [handlers.sh](../core/software/handlers.sh).

From the repository root, run `python3 core/software/build.py` after editing those inputs. Commit the two outputs together:

- [catalog.json](../core/software/catalog.json) supplies groups, capabilities and defaults to the picker and its worker. Its `inputs` and `bash` hashes detect mismatched files.
- [_rtd_recipies.info](../core/_rtd_recipies.info) provides the generated Bash tables and recipe implementations. Its historical spelling is part of the installed interface.

Run `python3 core/software/build.py --check` to validate the pair without installing packages. Do not edit the generated hashes to bypass a mismatch.

## Library configuration

[_branding.info](../core/_branding.info) defines user-facing labels and artwork. [_locations.info](../core/_locations.info) resolves paths and source locations. Both files are sourced Bash, not passive key/value data; review changes as executable code.

## Legacy archive checksums

Each file under [core/sigs](../core/sigs/) is a checksum and an archive filename in the format read by `md5sum -c`. Keep that format intact. These legacy checksums are not publisher signatures and do not authenticate a download.

## Maintenance inventories

[Catalog migration](CATALOG_MIGRATION.tsv) maps the previous catalog to the recipe model. [Repository split inventory](REPOSITORY_SPLIT_INVENTORY.csv) records component ownership, and [library usage](RTD_LIBRARY_USAGE.csv) tracks call sites. Preserve column names and delimiters for downstream readers. These inventories do not override the installer or current runtime definitions.

## Command registration

Each command key in a module descriptor names a command in the same directory. An empty object registers a command without supplying desktop metadata. Graphical entries can specify a display name, argument list and module-relative icon. Keep arguments as separate array elements. Check any companion file (`requires`), runtime capabilities (`needs`) and desktop restriction (`only`) before changing a launcher.

| Descriptor | Registered commands |
| --- | --- |
| [Security-tool.mod/tools.json](../modules/Security-tool.mod/tools.json) | `rtd-security-tool` |
| [macos-kvm.mod/tools.json](../modules/macos-kvm.mod/tools.json) | `rtd-macos-kvm`, `rtd-macos-kvm-gui` |
| [minecraft-server-manager.mod/tools.json](../modules/minecraft-server-manager.mod/tools.json) | `rtd-minecraft-server` |
| [nordvpn-manager.mod/tools.json](../modules/nordvpn-manager.mod/tools.json) | `rtd-nordvpn` |
| [oem-bundle-manager.mod/tools.json](../modules/oem-bundle-manager.mod/tools.json) | `rtd-oem-bundle-manager`, `rtd-software` |
| [oem-system-admin.mod/tools.json](../modules/oem-system-admin.mod/tools.json) | `rtd-7z-all-files-here`, `rtd-7z-encrypt-all-files-here`, `rtd-7z-encrypt-this`, `rtd-7z-this`, `rtd-add-ubuntu-to-landscape-onprem`, `rtd-burniso`, `rtd-clear-zombie`, `rtd-clear_iptables`, `rtd-deb-cleanup`, `rtd-dropbox-on-ecryptfs`, `rtd-get-Windows-product-key`, `rtd-internet-location`, `rtd-join-avi`, `rtd-make-bootable-cd`, `rtd-make-bootable-usb-drive`, `rtd-make-swap`, `rtd-malware-scan`, `rtd-malware-scan-HOME`, `rtd-mv`, `rtd-netuse`, `rtd-oem-old-kernel-remover`, `rtd-on-notify-wait`, `rtd-organize-everything`, `rtd-ppa-checker`, `rtd-restart-sound`, `rtd-ssh-connection-list-local`, `rtd-unrar-all` |
| [oem-system-update.mod/tools.json](../modules/oem-system-update.mod/tools.json) | `rtd-self-update`, `rtd-update-system` |
| [oem-ventoy.mod/tools.json](../modules/oem-ventoy.mod/tools.json) | `rtd-ventoy-usb` |
| [rtd-ai-chat.mod/tools.json](../modules/rtd-ai-chat.mod/tools.json) | `rtd-ai-chat` |
| [rtd-check-sec.mod/tools.json](../modules/rtd-check-sec.mod/tools.json) | `rtd-check-sec` |
| [rtd-vpn-router.mod/tools.json](../modules/rtd-vpn-router.mod/tools.json) | `rtd-start-vpn-router` |
| [setup-whonix.mod/tools.json](../modules/setup-whonix.mod/tools.json) | `rtd-setup-whonix.sh` |
| [simple-support-tool.mod/tools.json](../modules/simple-support-tool.mod/tools.json) | `rtd-simple-support-tool` |
| [system-user-backup.mod/tools.json](../modules/system-user-backup.mod/tools.json) | `rtd-oem-backup-linux-config` |
| [vm-tool.mod/tools.json](../modules/vm-tool.mod/tools.json) | `rtd-vm-tool`, `rtd-vm-tool-gtk` |
