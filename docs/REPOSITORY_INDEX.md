# RTD-Core-Admin-Tools Repository Index

This generated catalog is the routing layer for repository work. Search it first, then open only the listed source files and symbols needed for the task.

Snapshot: commit `1eb03f9` with working-tree changes; 318 indexed paths; 1372 extracted code symbols. `docs/REPOSITORY_INDEX.md` excludes itself from counts.

Regenerate after structural or symbol changes:

```bash
python3 core/generate-repository-index.py
```

Fast, low-context lookups:

```bash
# Locate declarations without opening source files
rg -n -F '`symbol_name` —' docs/REPOSITORY_INDEX.md
# Find a module or tracked path
rg -n -F 'path_fragment' docs/REPOSITORY_INDEX.md
```

## Reuse Before Adding Code

1. Search the Symbol Index for an existing function before adding a helper.
2. Put cross-module Bash behavior in `core/_rtd_library`; keep UI and command orchestration in modules.
3. Edit `core/software/recipes.yaml` and `packages.yaml`, then run `python3 core/software/build.py`. See [the catalog guide](../core/software/README.md). Register commands in each module’s `*tools.json`.
4. Reuse `_branding.info`, shared media, and existing GTK/TUI launch patterns instead of copying constants or assets.
5. Check sibling modules and their README before introducing another frontend or dependency wrapper.

## Repository Shape

| Area | Paths | Role |
| --- | ---: | --- |
| `.gitignore` | 1 | Git ignore policy. |
| `AGENTS.md` | 1 | RTD architecture and script documentation rules. |
| `LICENSE` | 1 | Repository license text. |
| `LICENSE.md` | 1 | License documentation. |
| `README.md` | 1 | Primary user documentation and task routing. |
| `core` | 75 | Shared implementation, OEM flows, metadata, signatures, and core media. |
| `docs` | 24 | Getting-started, tool-reference, use-case, and generated repository documentation. |
| `media_files` | 26 | Repository-wide screenshots and branding assets. |
| `modules` | 188 | User-facing tools, compatibility commands, and module-local assets/docs. |

### File kinds

archive: 1, c: 1, csv: 2, documentation: 54, file: 1, image: 122, json: 14, metadata: 2, powershell: 3, python: 47, shell: 58, signature: 9, tsv: 1, yaml: 2, yml: 1

## Core Sources

| Source | Lines | Symbols | Purpose |
| --- | ---: | ---: | --- |
| [`core/_rtd_library`](../core/_rtd_library) | 38618 | 537 | Shared Bash API: platform, package, desktop, security, media, and VM functions. |
| [`core/_rtd_recipies.info`](../core/_rtd_recipies.info) | 1357 | 43 | Generated compatibility API for standalone and OEM Bash callers. |
| [`core/_locations.info`](../core/_locations.info) | 259 | 0 | Locations and upstream defaults. |
| [`core/_branding.info`](../core/_branding.info) | 362 | 0 | Shared product names, paths, URLs, and presentation defaults. |
| [`core/rtd_install.py`](../core/rtd_install.py) | 749 | 18 | Compose component plans, register public entries and recover transactions. |
| [`core/generate-repository-index.py`](../core/generate-repository-index.py) | 363 | 9 | Checkout only: regenerate this index. |
| [`core/sync-module-bootstraps.py`](../core/sync-module-bootstraps.py) | 79 | 3 | Checkout only: synchronize standalone launchers. |
| [`core/software/build.py`](../core/software/build.py) | 330 | 9 | Checkout only: compile and verify the software catalog. |
| [`core/rtd-login-setup.sh`](../core/rtd-login-setup.sh) | 24 | 0 | Install and repair RTD login greetings and local-only X11 startup. |
| [`core/rtd-oem-enable-config.sh`](../core/rtd-oem-enable-config.sh) | 63 | 0 | Register and configure RTD during automated Linux installs. |
| [`core/rtd-oem-linux-config.sh`](../core/rtd-oem-linux-config.sh) | 42 | 0 | Linux OEM workstation/server/VM configuration entry point. |
| [`core/rtd-vm-template-finalize-linux.sh`](../core/rtd-vm-template-finalize-linux.sh) | 299 | 12 | Install default bundles and reseal Linux VM templates. |
| [`core/rtd-oem-windows-setup.ps1`](../core/rtd-oem-windows-setup.ps1) | 2245 | 60 | Windows OEM setup and KVM guest integration. |

## Module Map

| Module | Entry points | Purpose |
| --- | --- | --- |
| [Security-tool.mod](../modules/Security-tool.mod/README.md) | `rtd-security-tool` | Interactive security auditing and hardening actions. |
| [macos-kvm.mod](../modules/macos-kvm.mod/README.md) | `rtd-macos-kvm`, `rtd-macos-kvm-gui` | Prepare and define macOS recovery VMs on QEMU/KVM. |
| [minecraft-server-manager.mod](../modules/minecraft-server-manager.mod/README.md) | `rtd-minecraft-server` | Launch and monitor a dedicated Minecraft server. |
| [nordvpn-manager.mod](../modules/nordvpn-manager.mod/README.md) | `rtd-nordvpn` | Dialog wrapper for common NordVPN CLI operations. |
| [oem-bundle-manager.mod](../modules/oem-bundle-manager.mod/README.md) | `rtd-oem-bundle-manager`, `rtd-software` | Install or remove capabilities and individual applications. |
| [oem-system-admin.mod](../modules/oem-system-admin.mod/README.md) | `rtd-7z-all-files-here`, `rtd-7z-encrypt-all-files-here`, `rtd-7z-encrypt-this`, `rtd-7z-this`, `rtd-add-ubuntu-to-landscape-onprem`, `rtd-burniso`, `rtd-clear-zombie`, `rtd-clear_iptables`, `rtd-deb-cleanup`, `rtd-dropbox-on-ecryptfs`, `rtd-get-Windows-product-key`, `rtd-internet-location`, `rtd-join-avi`, `rtd-make-bootable-cd`, `rtd-make-bootable-usb-drive`, `rtd-make-swap`, `rtd-malware-scan`, `rtd-malware-scan-HOME`, `rtd-mv`, `rtd-netuse`, `rtd-oem-old-kernel-remover`, `rtd-on-notify-wait`, `rtd-organize-everything`, `rtd-ppa-checker`, `rtd-restart-sound`, `rtd-ssh-connection-list-local`, `rtd-unrar-all` | Small system-administration and support commands. |
| [oem-system-update.mod](../modules/oem-system-update.mod/README.md) | `rtd-self-update`, `rtd-update-system` | Update the OS and update/reinitialize RTD itself. |
| [oem-ventoy.mod](../modules/oem-ventoy.mod/README.md) | `rtd-ventoy-usb` | Build and maintain branded multi-ISO Ventoy media. |
| [rtd-ai-chat.mod](../modules/rtd-ai-chat.mod/README.md) | `rtd-ai-chat` | Launch local Ollama chat with an OpenAI-client fallback. |
| [rtd-check-sec.mod](../modules/rtd-check-sec.mod/README.md) | `rtd-check-sec` | Inspect exploit-mitigation properties of Linux binaries and processes. |
| [rtd-vpn-router.mod](../modules/rtd-vpn-router.mod/README.md) | `rtd-start-vpn-router` | Configure a fail-closed Linux VPN router. |
| [setup-whonix.mod](../modules/setup-whonix.mod/README.md) | `rtd-setup-whonix.sh` | Discover, verify, and define Whonix KVM guests. |
| [simple-support-tool.mod](../modules/simple-support-tool.mod/README.md) | `rtd-simple-support-tool` | Terminal menu for common local and remote support tasks. |
| [system-user-backup.mod](../modules/system-user-backup.mod/README.md) | `rtd-oem-backup-linux-config` | Create encrypted migration backups through GTK or CLI. |
| [vm-tool.mod](../modules/vm-tool.mod/README.md) | `rtd-vm-tool`, `rtd-vm-tool-gtk` | Create and manage libvirt/KVM VMs through TUI and GTK frontends. |
| [windows.mod](../modules/windows.mod/README.md) | — | Payloads injected into unattended Windows VM installations. |

## Symbol Index

Format: `symbol` — `path:line`. Symbols are grouped by source so searches return a small, relevant slice.

### `core/_rtd_library`

- `display_gui` — `core/_rtd_library:710`
- `dialog::clear_screen` — `core/_rtd_library:735`
- `dialog::ensure_menu_command` — `core/_rtd_library:777`
- `dialog::run` — `core/_rtd_library:814`
- `dialog` — `core/_rtd_library:825`
- `whiptail` — `core/_rtd_library:860`
- `dialog::configured` — `core/_rtd_library:866`
- `dialog::check_menu_availability` — `core/_rtd_library:883`
- `rtd_ui::unattended` — `core/_rtd_library:920`
- `rtd_ui::desktop_prompt` — `core/_rtd_library:936`
- `rtd_ui::failure` — `core/_rtd_library:1003`
- `security::desktop_admin` — `core/_rtd_library:1014`
- `security::desktop_elevate` — `core/_rtd_library:1031`
- `software::desktop_ready` — `core/_rtd_library:1052`
- `rtd_ui::during_repair` — `core/_rtd_library:1068`
- `software::desktop_require` — `core/_rtd_library:1089`
- `rtd_ui::launch` — `core/_rtd_library:1155`
- `software::desktop_app` — `core/_rtd_library:1203`
- `rtd_ui::backend` — `core/_rtd_library:1273`
- `rtd_ui::message` — `core/_rtd_library:1322`
- `rtd_ui::text_file` — `core/_rtd_library:1373`
- `rtd_ui::yes_no` — `core/_rtd_library:1429`
- `rtd_ui::form` — `core/_rtd_library:1480`
- `rtd_ui::input` — `core/_rtd_library:1587`
- `rtd_ui::menu` — `core/_rtd_library:1643`
- `rtd_ui::checklist` — `core/_rtd_library:1735`
- `dialog::display_cmd_output` — `core/_rtd_library:1826`
- `dialog::copy_file_progress` — `core/_rtd_library:1854`
- `dialog::copy_with_progress` — `core/_rtd_library:2002`
- `dialog::display_notice` — `core/_rtd_library:2042`
- `dialog::display_error` — `core/_rtd_library:2075`
- `dialog::display_summary_message` — `core/_rtd_library:2108`
- `dialog::display_result` — `core/_rtd_library:2153`
- `dialog::prompt_yes_no` — `core/_rtd_library:2192`
- `yad::display_cmd_output` — `core/_rtd_library:2272`
- `yad::display_progressbar_pulsating` — `core/_rtd_library:2324`
- `zenity::display_info` — `core/_rtd_library:2367`
- `yad::display_info` — `core/_rtd_library:2401`
- `zenity::display_url` — `core/_rtd_library:2435`
- `yad::display_url` — `core/_rtd_library:2472`
- `zenity::display_file` — `core/_rtd_library:2510`
- `yad::display_file` — `core/_rtd_library:2546`
- `term::animate_while_command` — `core/_rtd_library:2581`
- `term::configure_tty_console_font` — `core/_rtd_library:2639`
- `term::configure_tty_console_font::usage` — `core/_rtd_library:2689`
- `term::configure_tty_console_font::find_font` — `core/_rtd_library:2766`
- `term::start_animation` — `core/_rtd_library:2930`
- `term::stop_animation` — `core/_rtd_library:2993`
- `term::task_exec_list_output` — `core/_rtd_library:3020`
- `term::err_no_menu_system_found` — `core/_rtd_library:3076`
- `network::check_inet_access` — `core/_rtd_library:3161`
- `network::get_oem_test_ips` — `core/_rtd_library:3232`
- `network::whats_my_ipinfo` — `core/_rtd_library:3247`
- `network::whats_my_external_ip` — `core/_rtd_library:3338`
- `network::rsync_upload` — `core/_rtd_library:3404`
- `network::rsync_download` — `core/_rtd_library:3532`
- `dependency::command_exists` — `core/_rtd_library:3709`
- `sudo` — `core/_rtd_library:3807`
- `system::package_candidates_for_command` — `core/_rtd_library:3851`
- `dependency::current_desktop` — `core/_rtd_library:3891`
- `dependency::desktop` — `core/_rtd_library:3968`
- `desktop::apply_user_tweaks` — `core/_rtd_library:4054`
- `dependency::os_linux` — `core/_rtd_library:4163`
- `dependency::find_local` — `core/_rtd_library:4237`
- `dependency::source_file` — `core/_rtd_library:4278`
- `dependency::search_local` — `core/_rtd_library:4293`
- `dependency::file` — `core/_rtd_library:4302`
- `dialog::build_backtitle` — `core/_rtd_library:4350`
- `dependency::check_hardware_virtualization_support` — `core/_rtd_library:4375`
- `check_hardware_virtualization_support::_log_status` — `core/_rtd_library:4412`
- `check_hardware_virtualization_support::_log_error` — `core/_rtd_library:4421`
- `dependency::check_if_running_in_vm` — `core/_rtd_library:4492`
- `check_if_running_in_vm::_log_status` — `core/_rtd_library:4530`
- `check_if_running_in_vm::_log_error` — `core/_rtd_library:4539`
- `dependency::virtualization` — `core/_rtd_library:4579`
- `dependency::virtualization_log_status` — `core/_rtd_library:4619`
- `dependency::virtualization_log_error` — `core/_rtd_library:4628`
- `dependency::virtualization::_record_failure` — `core/_rtd_library:4642`
- `dependency::virtualization::_unit_exists` — `core/_rtd_library:4651`
- `dependency::virtualization::_enable_unit` — `core/_rtd_library:4656`
- `oem::task::iso::create_workspace` — `core/_rtd_library:4922`
- `oem::task::iso::cleanup_workspace` — `core/_rtd_library:4935`
- `system::prepare_environment_for_iso_creation` — `core/_rtd_library:4949`
- `oem::task::iso::fetch_url` — `core/_rtd_library:5170`
- `oem::task::iso::sanitize_label` — `core/_rtd_library:5195`
- `oem::task::iso::sanitize_volume_id` — `core/_rtd_library:5215`
- `oem::task::iso::format_output_name` — `core/_rtd_library:5237`
- `oem::task::iso::find_cached_iso` — `core/_rtd_library:5263`
- `oem::task::iso::escape_ere` — `core/_rtd_library:5306`
- `oem::task::iso::prepare_keyring` — `core/_rtd_library:5322`
- `oem::task::iso::update_md5sum_entries` — `core/_rtd_library:5374`
- `oem::task::iso::collect_boot_cfg_paths` — `core/_rtd_library:5406`
- `oem::task::iso::inject_preseed_boot_params` — `core/_rtd_library:5456`
- `oem::task::iso::tweak_autoinstall_menu_labels` — `core/_rtd_library:5585`
- `oem::task::iso::inject_initrd` — `core/_rtd_library:5650`
- `oem::task::iso::rebuild_initrd_simple` — `core/_rtd_library:6401`
- `oem::task::iso::force_ubiquity_preseed` — `core/_rtd_library:6685`
- `oem::task::iso::download_url` — `core/_rtd_library:6755`
- `oem::task::iso::resolve_ubuntu_iso` — `core/_rtd_library:6794`
- `oem::task::iso::verify_ubuntu_iso` — `core/_rtd_library:6979`
- `oem::task::iso::resolve_debian_iso` — `core/_rtd_library:7051`
- `oem::task::iso::verify_debian_iso` — `core/_rtd_library:7243`
- `oem::task::iso::resolve_debian_netinst` — `core/_rtd_library:7315`
- `oem::task::iso::extract_iso` — `core/_rtd_library:7332`
- `oem::task::iso::_extract_iso_into_owned_directory` — `core/_rtd_library:7358`
- `oem::task::iso::extract_efi_boot_image` — `core/_rtd_library:7529`
- `oem::task::iso::detect_boot_args` — `core/_rtd_library:7618`
- `oem::task::iso::repack_iso` — `core/_rtd_library:7746`
- `oem::task::iso::post_build_menu` — `core/_rtd_library:7909`
- `oem::task::iso::ensure_grub_splash_fallback` — `core/_rtd_library:7987`
- `oem::task::debian::tweak_boot_cfg` — `core/_rtd_library:8020`
- `oem::task::debian::inject_initrd` — `core/_rtd_library:8058`
- `oem::task::ubuntu::inject_cloud_config` — `core/_rtd_library:8076`
- `oem::task::auto_install_iso_debian` — `core/_rtd_library:8170`
- `oem::task::auto_install_iso_ubuntu` — `core/_rtd_library:8269`
- `oem::task::auto_install_iso_zorin` — `core/_rtd_library:8487`
- `oem::task::auto_install_iso_windows` — `core/_rtd_library:8703`
- `system::download_and_manipulate_iso_debian` — `core/_rtd_library:8923`
- `system::create_iso_image_debian` — `core/_rtd_library:8929`
- `system::detect_session` — `core/_rtd_library:9060`
- `system::laptop_detect` — `core/_rtd_library:9100`
- `system::laptop_detect::_log` — `core/_rtd_library:9172`
- `system::preseed_to_ubuntu_ks_cfg` — `core/_rtd_library:9326`
- `system::make_preseed_cfg` — `core/_rtd_library:9357`
- `system::generate_cloudconfig` — `core/_rtd_library:9467`
- `system::generate_ks_cfg_file` — `core/_rtd_library:9649`
- `system::generate_autoyast_file` — `core/_rtd_library:9830`
- `system::install_missing_commands` — `core/_rtd_library:9939`
- `system::keyboard_set_layout` — `core/_rtd_library:10123`
- `system::check_file_limits` — `core/_rtd_library:10297`
- `system::check_file_limits::spinner` — `core/_rtd_library:10338`
- `system::distribution_type` — `core/_rtd_library:10399`
- `system::check_required_variables` — `core/_rtd_library:10565`
- `system::find_vm_bridge_gemini` — `core/_rtd_library:10631`
- `system::find_vm_bridge` — `core/_rtd_library:10638`
- `system::restart_sound` — `core/_rtd_library:10741`
- `system::remove_old_kernel` — `core/_rtd_library:10775`
- `system::oem_autounlock_disk` — `core/_rtd_library:10838`
- `system::get_Windows_Product_Key` — `core/_rtd_library:10904`
- `system::wait_for_internet_availability` — `core/_rtd_library:10921`
- `system::io_on_notify_wait` — `core/_rtd_library:11016`
- `system::display_spinner` — `core/_rtd_library:11064`
- `_spinner` — `core/_rtd_library:11076`
- `_start_spinner` — `core/_rtd_library:11131`
- `_stop_spinner` — `core/_rtd_library:11139`
- `system::add_or_remove_login_script` — `core/_rtd_library:11154`
- `_create_autostart_file` — `core/_rtd_library:11195`
- `_remove_autostart_file` — `core/_rtd_library:11242`
- `util::validate_heredoc_tabs_only` — `core/_rtd_library:11277`
- `system::update_config` — `core/_rtd_library:11338`
- `system::read_config` — `core/_rtd_library:11398`
- `system::generate_report_disk_space_used_by_directory` — `core/_rtd_library:11416`
- `system::toggle_oem_auto_login` — `core/_rtd_library:11459`
- `__toggle_dm_autologin` — `core/_rtd_library:11514`
- `rtd_login::system_greeting` — `core/_rtd_library:11638`
- `rtd_login::greeting` — `core/_rtd_library:11651`
- `rtd_login::terminal_motd` — `core/_rtd_library:11660`
- `rtd_login::install_motd` — `core/_rtd_library:11760`
- `rtd_login::configure_xhost` — `core/_rtd_library:11826`
- `system::configure_local_xhost` — `core/_rtd_library:11849`
- `system::set_oem_elevated_privilege_gui` — `core/_rtd_library:11866`
- `system::preserve_graphical_session_environment` — `core/_rtd_library:11989`
- `system::toggle_oem_auto_elevated_privilege` — `core/_rtd_library:12076`
- `system::make_system_recovery_partition` — `core/_rtd_library:12195`
- `system::run_command_in_gnome_user_session` — `core/_rtd_library:12263`
- `system::rtd_oem_reseal::_virtualization_context` — `core/_rtd_library:12309`
- `system::rtd_oem_reseal::_install_guest_additions` — `core/_rtd_library:12335`
- `system::rtd_oem_reseal::_prepare_ubuntu_graphical` — `core/_rtd_library:12455`
- `system::rtd_oem_reseal::_prepare_gdm_first_user` — `core/_rtd_library:12526`
- `system::rtd_oem_reseal::_prepare_ubuntu_like` — `core/_rtd_library:12644`
- `system::rtd_oem_reseal::_prepare_debian` — `core/_rtd_library:12659`
- `system::rtd_oem_reseal::_prepare_fedora` — `core/_rtd_library:12710`
- `system::rtd_oem_reseal::_complete_gdm_first_user` — `core/_rtd_library:12745`
- `system::rtd_oem_reseal::_prepare_suse` — `core/_rtd_library:12755`
- `system::rtd_oem_reseal::_finalize_shutdown` — `core/_rtd_library:12849`
- `system::rtd_oem_reseal` — `core/_rtd_library:12909`
- `system::create_swapfile` — `core/_rtd_library:12983`
- `system::create_swapfile::usage_mesage` — `core/_rtd_library:13017`
- `system::tune_system_power_profile` — `core/_rtd_library:13076`
- `system::rtd_oem_find_live_release` — `core/_rtd_library:13136`
- `system::validate_parameters` — `core/_rtd_library:13252`
- `system::optimize_harddrive` — `core/_rtd_library:13297`
- `_set_scheduler` — `core/_rtd_library:13310`
- `system::optimize_startup` — `core/_rtd_library:13384`
- `system::cleanup_and_finish` — `core/_rtd_library:13410`
- `github::clone_repo_user` — `core/_rtd_library:13458`
- `github::list_all_user_repositories` — `core/_rtd_library:13482`
- `oem::rtd_reset_default_environment_config` — `core/_rtd_library:13507`
- `oem::distro_release_upgrade` — `core/_rtd_library:13599`
- `oem::remove_non_western_latin_fonts` — `core/_rtd_library:13753`
- `rtd_oem_enable::run` — `core/_rtd_library:13786`
- `rtd_oem_enable::json_escape` — `core/_rtd_library:13880`
- `rtd_oem_enable::template_workflow_supported` — `core/_rtd_library:13891`
- `rtd_oem_enable::write_template_workflow_config` — `core/_rtd_library:13910`
- `rtd_oem_enable::wisdom_quotes_setup` — `core/_rtd_library:13935`
- `rtd_oem_enable::configure_motd` — `core/_rtd_library:13962`
- `rtd_oem_enable::tty_login_banner` — `core/_rtd_library:13969`
- `oem::complete_setup` — `core/_rtd_library:13997`
- `oem::linux_config` — `core/_rtd_library:14051`
- `oem::first_login_bundle_manager` — `core/_rtd_library:14087`
- `oem::desktop_defaults` — `core/_rtd_library:14131`
- `oem::seed_desktop_defaults` — `core/_rtd_library:14161`
- `oem::deploy_themes` — `core/_rtd_library:14197`
- `oem::register_all_tools` — `core/_rtd_library:14213`
- `oem::rtd_tools_make_launchers` — `core/_rtd_library:14220`
- `oem::rtd_tools_make_launchers_from_locations` — `core/_rtd_library:14225`
- `oem::create_single_launcher` — `core/_rtd_library:14230`
- `oem::check_boot_splash_screen_enable` — `core/_rtd_library:14235`
- `oem::setup_brand_splash_screen` — `core/_rtd_library:14258`
- `gnome::set_tilix_ui_tweaks_for_user` — `core/_rtd_library:14445`
- `gnome::set_power_configuraton_for_user` — `core/_rtd_library:14601`
- `gnome::set_better_font_smoothing_for_user` — `core/_rtd_library:14631`
- `gnome::dock_uuid` — `core/_rtd_library:14651`
- `gnome::prepare_setup` — `core/_rtd_library:14665`
- `gnome::enable_selected_extensions` — `core/_rtd_library:14684`
- `gnome::apply_setup_tweaks` — `core/_rtd_library:14706`
- `gnome::set_better_usability_for_user` — `core/_rtd_library:14732`
- `gnome::configure_dash_to_dock` — `core/_rtd_library:14757`
- `gnome::configure_dash_to_panel` — `core/_rtd_library:14793`
- `gnome::configure_nautilus` — `core/_rtd_library:14851`
- `gnome::_merge_folder_ids` — `core/_rtd_library:14872`
- `gnome::_ensure_rtd_folder` — `core/_rtd_library:14895`
- `gnome::register_app_folder` — `core/_rtd_library:14905`
- `gnome::_refresh_folder_icons` — `core/_rtd_library:14956`
- `gnome::_restore_grid` — `core/_rtd_library:14993`
- `desktop::sync_templates` — `core/_rtd_library:15018`
- `desktop::refresh_launchers` — `core/_rtd_library:15120`
- `gnome::organize_overlay_menu` — `core/_rtd_library:15154`
- `gnome::_apply_gtk4_theme` — `core/_rtd_library:15201`
- `gnome::_reset_ui_theme_settings` — `core/_rtd_library:15229`
- `gnome::ensure_window_buttons_visible` — `core/_rtd_library:15256`
- `gnome::_reload_shell_theme` — `core/_rtd_library:15273`
- `gnome::set_ui_common_tweaks_for_user` — `core/_rtd_library:15292`
- `gnome::_apply_terminal_preferences` — `core/_rtd_library:15307`
- `gnome::set_ui_tweaks_for_user` — `core/_rtd_library:15371`
- `gnome::set_basic_extensions_enabled` — `core/_rtd_library:15396`
- `gnome::set_startup_sound` — `core/_rtd_library:15504`
- `desktop::enable_firefox_pip_global` — `core/_rtd_library:15792`
- `gnome::set_ui_tweak_no_media_error` — `core/_rtd_library:15902`
- `gnome::set_ui_mac_tweaks_for_user` — `core/_rtd_library:15934`
- `gnome::set_ui_win10_tweaks_for_user` — `core/_rtd_library:16021`
- `gnome::set_ui_corporate_crisp_tweaks_for_user` — `core/_rtd_library:16108`
- `gnome::set_ui_moca_tweaks_for_user` — `core/_rtd_library:16199`
- `oem::register_wallpapers_for_gnome` — `core/_rtd_library:16266`
- `rtd_oem_turn_on_gui_network_management` — `core/_rtd_library:16323`
- `system::_enable_service` — `core/_rtd_library:16345`
- `system::ensure_directory_exists` — `core/_rtd_library:16398`
- `system::_disable_service` — `core/_rtd_library:16417`
- `system::prepare_ubuntu_desktop_networking` — `core/_rtd_library:16528`
- `system::_turn_on_gui_network_management` — `core/_rtd_library:16602`
- `add_gnome3_favorite_app` — `core/_rtd_library:16718`
- `kde::set_wallpaper` — `core/_rtd_library:16744`
- `kde::_kwriteconfig_cmd` — `core/_rtd_library:16816`
- `kde::_list_desktop_themes` — `core/_rtd_library:16834`
- `kde::_desktop_theme_exists` — `core/_rtd_library:16850`
- `kde::_default_desktop_theme` — `core/_rtd_library:16864`
- `kde::_plasma_version_major` — `core/_rtd_library:16889`
- `kde::_reload_shell` — `core/_rtd_library:16905`
- `kde::set_global_look_and_feel` — `core/_rtd_library:16946`
- `kde::set_font_preferences` — `core/_rtd_library:16995`
- `kde::set_color_scheme` — `core/_rtd_library:17026`
- `kde::set_icon_theme` — `core/_rtd_library:17078`
- `kde::set_cursor_theme` — `core/_rtd_library:17129`
- `kde::set_layout_panel` — `core/_rtd_library:17187`
- `kde::tune_fonts_antialias` — `core/_rtd_library:17235`
- `kde::apply_window_rules` — `core/_rtd_library:17275`
- `kde::set_startup_apps` — `core/_rtd_library:17343`
- `media::_block_ancestry` — `core/_rtd_library:17401`
- `media::_path_ancestry` — `core/_rtd_library:17422`
- `media::validate_disk` — `core/_rtd_library:17449`
- `media::exclude_source_disk` — `core/_rtd_library:17505`
- `media::validate_iso_target` — `core/_rtd_library:17518`
- `media::write_iso` — `core/_rtd_library:17533`
- `create_physical_media_from_iso` — `core/_rtd_library:17561`
- `util::add_iso_to_ventoy` — `core/_rtd_library:17589`
- `util::add_iso_to_ventoy::build_device_list` — `core/_rtd_library:17619`
- `oem::ventoy::resolve_latest_version` — `core/_rtd_library:17730`
- `oem::ventoy::download` — `core/_rtd_library:17786`
- `oem::ventoy::select_usb_device` — `core/_rtd_library:17922`
- `oem::ventoy::select_usb_device::build_list` — `core/_rtd_library:17956`
- `oem::ventoy::wipe_device` — `core/_rtd_library:18066`
- `oem::ventoy::unmount_device_partitions` — `core/_rtd_library:18101`
- `oem::ventoy::refresh_device_partitions` — `core/_rtd_library:18125`
- `oem::ventoy::create_usb` — `core/_rtd_library:18163`
- `oem::ventoy::detect_data_partition` — `core/_rtd_library:18328`
- `oem::ventoy::create_ext4_data_partition` — `core/_rtd_library:18377`
- `oem::ventoy::install_legacy_bios_fallback` — `core/_rtd_library:18421`
- `oem::ventoy::prepare_folders` — `core/_rtd_library:18481`
- `oem::ventoy::classify_iso` — `core/_rtd_library:18513`
- `oem::ventoy::copy_isos` — `core/_rtd_library:18544`
- `oem::ventoy::write_partition_title` — `core/_rtd_library:18707`
- `oem::ventoy::find_rtd_theme_background` — `core/_rtd_library:18746`
- `oem::ventoy::install_rtd_theme_assets` — `core/_rtd_library:18767`
- `oem::ventoy::write_menu_theme` — `core/_rtd_library:18804`
- `oem::ventoy::write_control_config` — `core/_rtd_library:18905`
- `oem::ventoy::brand_media` — `core/_rtd_library:18949`
- `oem::ventoy::setup_usb` — `core/_rtd_library:18976`
- `_rtd_ventoy_cleanup` — `core/_rtd_library:19009`
- `rtd_oem_ubuntu_auto_install_iso_builder` — `core/_rtd_library:19191`
- `system::process_vm_opt_args` — `core/_rtd_library:19197`
- `system::find_download_ubuntu_iso` — `core/_rtd_library:19267`
- `system::create_physical_media_from_ubuntu_iso` — `core/_rtd_library:19315`
- `cleanup` — `core/_rtd_library:19339`
- `log` — `core/_rtd_library:19348`
- `die` — `core/_rtd_library:19353`
- `usage` — `core/_rtd_library:19364`
- `tool::_compress_7z_items` — `core/_rtd_library:19556`
- `tool::_compress_7z_item_should_store` — `core/_rtd_library:19673`
- `tool::_format_elapsed_time` — `core/_rtd_library:19705`
- `tool::_compress_selected_items` — `core/_rtd_library:19734`
- `tool::compress_all_items_here` — `core/_rtd_library:19781`
- `tool::compress_provided_items` — `core/_rtd_library:19848`
- `tool::recompress_all_items_in_folder` — `core/_rtd_library:19894`
- `tool::recompress_provided_items` — `core/_rtd_library:19986`
- `tool::up_2_date` — `core/_rtd_library:20059`
- `tool::test_iso_boot_media` — `core/_rtd_library:20100`
- `ssh::ensure_user_ssh_key` — `core/_rtd_library:20276`
- `ssh::ensure_key_installed_on_remote` — `core/_rtd_library:20344`
- `security::encrypt_disk_with_luks` — `core/_rtd_library:20431`
- `disk::reencrypt_device` — `core/_rtd_library:20562`
- `security::enable_firewall` — `core/_rtd_library:20713`
- `security::check_if_password_pOwned` — `core/_rtd_library:20843`
- `security::scan_for_malware` — `core/_rtd_library:20897`
- `security::change_disk_pass` — `core/_rtd_library:20983`
- `security::harden_ubuntu` — `core/_rtd_library:21007`
- `security::configure_clamav` — `core/_rtd_library:21089`
- `security::configure_fail2ban` — `core/_rtd_library:21178`
- `security::configure_rkhunter` — `core/_rtd_library:21288`
- `security::configure_auditd` — `core/_rtd_library:21368`
- `security::configure_auditd::ensure_audit_rules_dir` — `core/_rtd_library:21403`
- `security::sysctl_hardening` — `core/_rtd_library:21447`
- `security::secure_password_policy` — `core/_rtd_library:21541`
- `security::install_AIDE` — `core/_rtd_library:21594`
- `security::ensure_admin` — `core/_rtd_library:21638`
- `software::package_kit::add_package` — `core/_rtd_library:21881`
- `software::package_kit::remove_package` — `core/_rtd_library:21938`
- `software::list_bundles` — `core/_rtd_library:21965`
- `software::ensure_gnome_software_store_available` — `core/_rtd_library:22065`
- `software::refresh_flatpak_desktop_registration` — `core/_rtd_library:22124`
- `software::ensure_flatpak_package_managment` — `core/_rtd_library:22253`
- `software::enable_extra_repos` — `core/_rtd_library:22359`
- `software::offer_reboot_if_required` — `core/_rtd_library:22426`
- `software::updates_installed_today::native` — `core/_rtd_library:22548`
- `software::updates_installed_today::snap` — `core/_rtd_library:22603`
- `software::updates_installed_today::flatpak` — `core/_rtd_library:22620`
- `software::_flatpak_cmd` — `core/_rtd_library:22640`
- `software::_flatpak_filter_advisories` — `core/_rtd_library:22716`
- `software::update_flatpaks` — `core/_rtd_library:22773`
- `software::flatpak_list_eol_apps` — `core/_rtd_library:22875`
- `software::report_updates_installed_today` — `core/_rtd_library:22910`
- `software::show_updates_installed_today` — `core/_rtd_library:22939`
- `software::_update_native_packages` — `core/_rtd_library:22966`
- `software::_update_apt_packages` — `core/_rtd_library:23005`
- `software::_update_channel` — `core/_rtd_library:23032`
- `software::_update_progress` — `core/_rtd_library:23061`
- `software::stream_updates` — `core/_rtd_library:23081`
- `software::update_system_txt` — `core/_rtd_library:23125`
- `software::update_all_ui` — `core/_rtd_library:23157`
- `software::from_flathub.org` — `core/_rtd_library:23234`
- `software::from_snapcraft.io` — `core/_rtd_library:23371`
- `software::from_snapcraft.io::_cleanup_tmp` — `core/_rtd_library:23422`
- `software::from_snapcraft.io::_install_snap` — `core/_rtd_library:23431`
- `software::add_software_task` — `core/_rtd_library:23537`
- `software::ensure_restricted_codecs` — `core/_rtd_library:23565`
- `software::vendor_download_and_install` — `core/_rtd_library:23602`
- `fetch_file` — `core/_rtd_library:23621`
- `software::_target` — `core/_rtd_library:23706`
- `software::_provider` — `core/_rtd_library:23747`
- `software::resolve_package` — `core/_rtd_library:23780`
- `software::_probe` — `core/_rtd_library:23806`
- `software::_present` — `core/_rtd_library:23856`
- `software::check_capability` — `core/_rtd_library:23887`
- `software::plan_install` — `core/_rtd_library:23903`
- `software::ensure_capability` — `core/_rtd_library:23930`
- `software::_native_test` — `core/_rtd_library:23978`
- `software::_native_batch` — `core/_rtd_library:23995`
- `software::_required_native` — `core/_rtd_library:24024`
- `software::is_native_package_available` — `core/_rtd_library:24052`
- `InstallSoftwareFromRepo` — `core/_rtd_library:24158`
- `display_message` — `core/_rtd_library:24181`
- `software::determine_package_name_from_dnf_command` — `core/_rtd_library:24207`
- `software::determine_package_name_from_cmd` — `core/_rtd_library:24230`
- `software::add_native_package` — `core/_rtd_library:24307`
- `software::native_management_availability_check` — `core/_rtd_library:24514`
- `software::ensure_snap_package_managment` — `core/_rtd_library:24594`
- `software::zypper_add_repo` — `core/_rtd_library:24762`
- `software::is_native_package_installed` — `core/_rtd_library:24822`
- `software::set_install_command` — `core/_rtd_library:24921`
- `software::add_gnome_extensions` — `core/_rtd_library:24987`
- `software::check_native_package_dependency` — `core/_rtd_library:25082`
- `software::rtd_ppa_checker` — `core/_rtd_library:25171`
- `software::remove_native_software_package` — `core/_rtd_library:25235`
- `system::determine_logfile` — `core/_rtd_library:25331`
- `system::log_item` — `core/_rtd_library:25458`
- `software::update_system` — `core/_rtd_library:25493`
- `display_software_installation_choices_gtk` — `core/_rtd_library:25508`
- `software::display_bundle_install_choices_gtk` — `core/_rtd_library:25542`
- `run_bundle_install` — `core/_rtd_library:25652`
- `software::display_bundle_removal_choices_gtk` — `core/_rtd_library:25716`
- `run_bundle_uninstall` — `core/_rtd_library:25794`
- `rtd_server_setup_choices_services` — `core/_rtd_library:25836`
- `rtd_server_setup_choices_productivity` — `core/_rtd_library:25933`
- `oem::setup_choices_server` — `core/_rtd_library:26005`
- `debian::download_iso` — `core/_rtd_library:26039`
- `oem::task::iso::resolve_fedora_iso` — `core/_rtd_library:26139`
- `oem::task::iso::verify_fedora_iso` — `core/_rtd_library:26383`
- `fedora::download_iso` — `core/_rtd_library:26451`
- `oem::task::iso::resolve_opensuse_iso` — `core/_rtd_library:26575`
- `oem::task::iso::verify_opensuse_iso` — `core/_rtd_library:26776`
- `opensuse::download_iso` — `core/_rtd_library:26855`
- `ubuntu::enable_plymouth_theme` — `core/_rtd_library:26956`
- `ubuntu::get_target_version` — `core/_rtd_library:27018`
- `ubuntu::get_latest_release_version` — `core/_rtd_library:27284`
- `ubuntu::download_iso` — `core/_rtd_library:27354`
- `macoskvm::normalize_installer_version` — `core/_rtd_library:27461`
- `macoskvm::normalize_modern_installer_version` — `core/_rtd_library:27494`
- `macoskvm::is_modern_installer_version` — `core/_rtd_library:27523`
- `macoskvm::version_label` — `core/_rtd_library:27537`
- `macoskvm::check_modern_host_requirements` — `core/_rtd_library:27564`
- `macoskvm::ensure_installer_dependencies` — `core/_rtd_library:27613`
- `macoskvm::ensure_vm_dependencies` — `core/_rtd_library:27655`
- `macoskvm::stage_boot_assets` — `core/_rtd_library:27745`
- `macoskvm::ensure_system_disk` — `core/_rtd_library:27942`
- `macoskvm::fetch_modern_installer_image` — `core/_rtd_library:28020`
- `macoskvm::fetch_installer_image` — `core/_rtd_library:28163`
- `macoskvm::define_vm` — `core/_rtd_library:28347`
- `macoskvm::prepare_host` — `core/_rtd_library:28710`
- `kvm::util::validate_vm_name` — `core/_rtd_library:28993`
- `kvm::util::set_vm_name` — `core/_rtd_library:29014`
- `kvm::util::config_label` — `core/_rtd_library:29152`
- `kvm::util::read_common_options` — `core/_rtd_library:29195`
- `kvm::util::read_distro_options` — `core/_rtd_library:29324`
- `kvm::util::read_distro_options::process_all_params` — `core/_rtd_library:29400`
- `kvm::get_vm_config_preferences` — `core/_rtd_library:29749`
- `kvm::get_vm_size_preferences` — `core/_rtd_library:29933`
- `kvm::get_kali_iso` — `core/_rtd_library:30118`
- `mint::get_mint_lmde_iso` — `core/_rtd_library:30218`
- `kvm::get_almalinux_boot_iso` — `core/_rtd_library:30277`
- `kvm::get_fedora_workstation_iso` — `core/_rtd_library:30367`
- `kvm::get_zorin_iso` — `core/_rtd_library:30421`
- `kvm__get_zorin_iso__get_latest_directory` — `core/_rtd_library:30461`
- `kvm__get_zorin_iso__get_highest_version_file` — `core/_rtd_library:30483`
- `kvm__get_zorin_iso__download_file` — `core/_rtd_library:30507`
- `kvm::mount_local_folder_to_guest` — `core/_rtd_library:30698`
- `kvm::create_expanding_vm_hardisk` — `core/_rtd_library:30847`
- `kvm::wait_for_domain_definition` — `core/_rtd_library:30923`
- `kvm::wait_for_domain_start` — `core/_rtd_library:30972`
- `kvm::cleanup_unused_qcow_images` — `core/_rtd_library:31050`
- `kvm::cleanup_virtual_floppy_images` — `core/_rtd_library:31160`
- `kvm::make_vm_now_from_fedora_org` — `core/_rtd_library:31235`
- `kvm::make_vm_now_from_redhat_com` — `core/_rtd_library:31432`
- `kvm::make_vm_now_from_opensuse_org` — `core/_rtd_library:31588`
- `kvm::make_vm_now_from_debian_org` — `core/_rtd_library:31729`
- `kvm::make_vm_now_from_kali_org` — `core/_rtd_library:31920`
- `kvm::make_vm_now_from_zorin` — `core/_rtd_library:32049`
- `kvm::make_vm_now_from_ubuntu_com` — `core/_rtd_library:32257`
- `kvm::make_vm_now_from_microsoft` — `core/_rtd_library:32742`
- `kvm::backup_all_running_vm` — `core/_rtd_library:33032`
- `kvm::backup_all_running_vm::do_vm_backup` — `core/_rtd_library:33057`
- `kvm::template_metadata_dir` — `core/_rtd_library:33151`
- `kvm::template_metadata_safe_name` — `core/_rtd_library:33156`
- `kvm::template_metadata_json_escape` — `core/_rtd_library:33165`
- `kvm::template_metadata_path` — `core/_rtd_library:33176`
- `kvm::template_metadata_write` — `core/_rtd_library:33182`
- `kvm::template_metadata_read_label` — `core/_rtd_library:33232`
- `kvm::clone_template_vm::_build_customize_args` — `core/_rtd_library:33264`
- `kvm::clone_template_vm::_format_name_component` — `core/_rtd_library:33326`
- `kvm::clone_template_vm::_display_template_label` — `core/_rtd_library:33357`
- `kvm::clone_template_vm::_remove_install_media_from_config` — `core/_rtd_library:33383`
- `kvm::clone_template_vm::_clone_from_category` — `core/_rtd_library:33457`
- `kvm::clone_server_template_vm` — `core/_rtd_library:33733`
- `kvm::clone_vdi_template_vm` — `core/_rtd_library:33763`
- `kvm::cicd::_render_extra_vars` — `core/_rtd_library:33793`
- `kvm::cicd::_render_user_data` — `core/_rtd_library:33837`
- `kvm::cicd::_render_meta_data` — `core/_rtd_library:33880`
- `kvm::cicd::_create_nocloud_iso` — `core/_rtd_library:33897`
- `kvm::cicd::configure_vm_with_ansible_pull` — `core/_rtd_library:33929`
- `whonix::init_context` — `core/_rtd_library:34093`
- `whonix::version_ge` — `core/_rtd_library:34138`
- `whonix::current_vm_version` — `core/_rtd_library:34157`
- `whonix::discover_bundle` — `core/_rtd_library:34181`
- `whonix::prepare_workdir` — `core/_rtd_library:34221`
- `whonix::download_with_verify` — `core/_rtd_library:34243`
- `whonix::download_bundle` — `core/_rtd_library:34280`
- `whonix::extract_archive` — `core/_rtd_library:34300`
- `whonix::detect_image_owner` — `core/_rtd_library:34345`
- `whonix::stage_images` — `core/_rtd_library:34370`
- `whonix::ensure_networks_defined` — `core/_rtd_library:34405`
- `whonix::ensure_networks_running` — `core/_rtd_library:34445`
- `whonix::add_extra_workstation` — `core/_rtd_library:34471`
- `whonix::define_vms` — `core/_rtd_library:34501`
- `whonix::maybe_skip_install` — `core/_rtd_library:34573`
- `template::preseed_cfg::early_command` — `core/_rtd_library:34664`
- `template::preseed_cfg::main` — `core/_rtd_library:34739`
- `template::preseed_cfg::auto_disk_layout` — `core/_rtd_library:34963`
- `template::preseed_cfg::expert_recipe` — `core/_rtd_library:35060`
- `template::rtd_guest_install` — `core/_rtd_library:35127`
- `template::preseed_cfg::late_command` — `core/_rtd_library:35163`
- `template::kickstart_cfg` — `core/_rtd_library:35326`
- `template::rtd_me_sh_cmd` — `core/_rtd_library:35561`
- `template::config_menu_cmd` — `core/_rtd_library:35598`
- `template::sysprep_unattend_xml` — `core/_rtd_library:35734`
- `template::autounattend_xml` — `core/_rtd_library:35803`
- `template::suse_bootstrap_stage` — `core/_rtd_library:36185`
- `template::AutoYast_xml` — `core/_rtd_library:36260`
- `template::Agama_json` — `core/_rtd_library:36481`
- `template::cloud_config` — `core/_rtd_library:36725`
- `template::minecraft_server_launcher` — `core/_rtd_library:37219`
- `term::set_colors` — `core/_rtd_library:37298`
- `pause::for_input` — `core/_rtd_library:37490`
- `pause::a_given_time` — `core/_rtd_library:37526`
- `write_host` — `core/_rtd_library:37585`
- `write_error` — `core/_rtd_library:37667`
- `write_warning` — `core/_rtd_library:37698`
- `write_status` — `core/_rtd_library:37730`
- `write_information` — `core/_rtd_library:37762`
- `library::__cache_dir` — `core/_rtd_library:37796`
- `library::__source_signature` — `core/_rtd_library:37809`
- `library::__read_documentation_source` — `core/_rtd_library:37817`
- `library::__desc_cache_file` — `core/_rtd_library:37830`
- `library::__load_desc_cache` — `core/_rtd_library:37839`
- `library::__save_desc_cache` — `core/_rtd_library:37876`
- `library::__build_header_desc_map` — `core/_rtd_library:37904`
- `trim` — `core/_rtd_library:37915`
- `library::__get_function_description` — `core/_rtd_library:37956`
- `library::list_loaded_internal_functions` — `core/_rtd_library:37966`
- `library::function_documentation` — `core/_rtd_library:38014`
- `library::show_devhelp` — `core/_rtd_library:38039`
- `library::show_devhelp_yad` — `core/_rtd_library:38083`
- `_rtd_devhelp_stop_children` — `core/_rtd_library:38089`
- `library::check_status` — `core/_rtd_library:38139`
- `library::is_ready` — `core/_rtd_library:38192`
- `library::apply_rtd_defaults` — `core/_rtd_library:38212`
- `library::envcheck_report` — `core/_rtd_library:38300`
- `library::list_loaded_software_functions` — `core/_rtd_library:38334`
- `library::list_deprecated_functions` — `core/_rtd_library:38422`
- `library::main` — `core/_rtd_library:38455`

### `core/_rtd_recipies.info`

- `recipe:_Internet_Browsing_Private` — `core/_rtd_recipies.info:419`
- `recipe:_Internet_Browsing_Corporate` — `core/_rtd_recipies.info:461`
- `recipe:_SEC:_Secure_Communication_Options` — `core/_rtd_recipies.info:473`
- `recipe:_Office:_Collaboration_and_Communicaiton` — `core/_rtd_recipies.info:484`
- `recipe:_Office:_Standard_Apps` — `core/_rtd_recipies.info:496`
- `recipe:_Office:_AI_Tools` — `core/_rtd_recipies.info:509`
- `recipe:_ADM:_Compression_Tools` — `core/_rtd_recipies.info:521`
- `recipe:_CLOUD:_Dropbox_Cloud_Storage` — `core/_rtd_recipies.info:553`
- `recipe:_CLOUD:_MEGA_Cloud_Storage` — `core/_rtd_recipies.info:576`
- `fetch_mega_file` — `core/_rtd_recipies.info:596`
- `recipe:_Office:_3D_Printing` — `core/_rtd_recipies.info:669`
- `recipe:_Office:_CAD_Software_Options` — `core/_rtd_recipies.info:680`
- `recipe:_Media:_Digital_Art_and_Imaging` — `core/_rtd_recipies.info:693`
- `recipe:_Media:_Streaming_Apps` — `core/_rtd_recipies.info:706`
- `recipe:_Media:_Streaming_Servers` — `core/_rtd_recipies.info:720`
- `recipe:_Media:_Players` — `core/_rtd_recipies.info:726`
- `recipe:_Media:_Audio_Editing_Options` — `core/_rtd_recipies.info:738`
- `recipe:_Media:_Video_Editing` — `core/_rtd_recipies.info:749`
- `recipe:_Top_Curated_Games_for_Linux` — `core/_rtd_recipies.info:770`
- `recipe:_Office:_Developer_Software` — `core/_rtd_recipies.info:816`
- `recipe:_CLOUD:_Management_Options` — `core/_rtd_recipies.info:834`
- `recipe:_Virtualization:_Desktop_Software` — `core/_rtd_recipies.info:852`
- `recipe:_Virtualization:_VirtualBox` — `core/_rtd_recipies.info:862`
- `recipe:_ADM:_Linux_Subsystem_for_Windows` — `core/_rtd_recipies.info:935`
- `recipe:_ADM:_Software_Stores` — `core/_rtd_recipies.info:959`
- `recipe:_ADM:_System_Admin_Tools` — `core/_rtd_recipies.info:971`
- `recipe:_ADM:_Advanced_Terminals` — `core/_rtd_recipies.info:987`
- `recipe:_RDP:_RustDesk_Remote_Desktop` — `core/_rtd_recipies.info:996`
- `recipe:_RDP:_Anydesk_Remote_Desktop` — `core/_rtd_recipies.info:1003`
- `recipe:_RDP:_Chrome_Remote_Desktop` — `core/_rtd_recipies.info:1009`
- `recipe:_RDP:_Team_Viewer_Remote_Desktop` — `core/_rtd_recipies.info:1015`
- `recipe:_RDP:_Citrix_App` — `core/_rtd_recipies.info:1034`
- `recipe:_RDP:_Remmina_Remote_Desktop` — `core/_rtd_recipies.info:1057`
- `recipe:_SEC:_Password_Management` — `core/_rtd_recipies.info:1071`
- `recipe:_SEC:_Secure_Storage` — `core/_rtd_recipies.info:1078`
- `recipe:_SEC:_network_security` — `core/_rtd_recipies.info:1088`
- `recipe:_SEC:_Proton_Suite_of_Ecrypted_Services` — `core/_rtd_recipies.info:1099`
- `recipe:_SEC:_VPN_Software` — `core/_rtd_recipies.info:1176`
- `recipe:_OEM:_Themes_and_Tweaks` — `core/_rtd_recipies.info:1208`
- `connect_snap_theme` — `core/_rtd_recipies.info:1217`
- `recipe:_OEM:_Restricted_Fonts` — `core/_rtd_recipies.info:1323`
- `recipe:_OEM:_Remove_non_western_latin_fonts` — `core/_rtd_recipies.info:1333`
- `recipe:_ADM:_Base_CLI` — `core/_rtd_recipies.info:1340`

### `core/generate-repository-index.py`

- `git` — `core/generate-repository-index.py:93`
- `repository_paths` — `core/generate-repository-index.py:98`
- `is_text` — `core/generate-repository-index.py:115`
- `read_text` — `core/generate-repository-index.py:123`
- `kind_for` — `core/generate-repository-index.py:131`
- `declarations_for` — `core/generate-repository-index.py:153`
- `entrypoints_for` — `core/generate-repository-index.py:177`
- `markdown_escape` — `core/generate-repository-index.py:187`
- `main` — `core/generate-repository-index.py:192`

### `core/rtd-bootstrap-library.sh`

- `rtd::bootstrap_library` — `core/rtd-bootstrap-library.sh:14`
- `rtd::bootstrap_library::ok` — `core/rtd-bootstrap-library.sh:46`

### `core/rtd-oem-windows-setup.ps1`

- `New-RtdDefaultState` — `core/rtd-oem-windows-setup.ps1:119`
- `ConvertTo-RtdStateHashtable` — `core/rtd-oem-windows-setup.ps1:131`
- `Read-RtdSetupState` — `core/rtd-oem-windows-setup.ps1:155`
- `Save-RtdSetupState` — `core/rtd-oem-windows-setup.ps1:182`
- `Test-RtdStateCompleted` — `core/rtd-oem-windows-setup.ps1:194`
- `Set-RtdStateCompleted` — `core/rtd-oem-windows-setup.ps1:204`
- `Invoke-RtdDefaultOnce` — `core/rtd-oem-windows-setup.ps1:221`
- `Write-RtdLog` — `core/rtd-oem-windows-setup.ps1:259`
- `Write-RtdStep` — `core/rtd-oem-windows-setup.ps1:285`
- `Test-RtdAdmin` — `core/rtd-oem-windows-setup.ps1:302`
- `Start-RtdElevated` — `core/rtd-oem-windows-setup.ps1:311`
- `Get-RtdWindowsIdentity` — `core/rtd-oem-windows-setup.ps1:346`
- `Mount-RtdDefaultUserHive` — `core/rtd-oem-windows-setup.ps1:405`
- `Dismount-RtdDefaultUserHive` — `core/rtd-oem-windows-setup.ps1:433`
- `Initialize-RtdWindowsConfig` — `core/rtd-oem-windows-setup.ps1:454`
- `Set-RtdRegistryValue` — `core/rtd-oem-windows-setup.ps1:502`
- `Remove-RtdRegistryValue` — `core/rtd-oem-windows-setup.ps1:541`
- `Save-RtdWallpaper` — `core/rtd-oem-windows-setup.ps1:570`
- `Set-RtdCurrentUserWallpaper` — `core/rtd-oem-windows-setup.ps1:609`
- `Set-RtdDefaultUserWallpaper` — `core/rtd-oem-windows-setup.ps1:639`
- `Set-RtdWindowsWallpaper` — `core/rtd-oem-windows-setup.ps1:666`
- `Set-RtdServiceStartup` — `core/rtd-oem-windows-setup.ps1:677`
- `Disable-RtdScheduledTask` — `core/rtd-oem-windows-setup.ps1:707`
- `Disable-RtdWindowsTelemetry` — `core/rtd-oem-windows-setup.ps1:731`
- `Disable-RtdWindowsSuggestionsAndAds` — `core/rtd-oem-windows-setup.ps1:772`
- `Disable-RtdWindowsCopilotWidgetsChat` — `core/rtd-oem-windows-setup.ps1:826`
- `Disable-RtdWindowsBackgroundApps` — `core/rtd-oem-windows-setup.ps1:841`
- `Disable-RtdWindowsGaming` — `core/rtd-oem-windows-setup.ps1:856`
- `Disable-RtdWindowsOneDrive` — `core/rtd-oem-windows-setup.ps1:877`
- `Set-RtdWindowsPerformanceUi` — `core/rtd-oem-windows-setup.ps1:905`
- `Set-RtdWindowsCompatibilityBaseline` — `core/rtd-oem-windows-setup.ps1:924`
- `Set-RtdWindowsEdgePolicy` — `core/rtd-oem-windows-setup.ps1:999`
- `Optimize-RtdWindowsServices` — `core/rtd-oem-windows-setup.ps1:1017`
- `Remove-RtdAppxPackagePattern` — `core/rtd-oem-windows-setup.ps1:1068`
- `Remove-RtdWindowsBloatApps` — `core/rtd-oem-windows-setup.ps1:1116`
- `Initialize-RtdChocolatey` — `core/rtd-oem-windows-setup.ps1:1176`
- `Install-RtdChocolateyPackage` — `core/rtd-oem-windows-setup.ps1:1220`
- `Get-RtdVirtualizationPlatform` — `core/rtd-oem-windows-setup.ps1:1268`
- `Resolve-RtdSecureDownloadUrl` — `core/rtd-oem-windows-setup.ps1:1306`
- `Get-RtdLatestVirtioGuestTools` — `core/rtd-oem-windows-setup.ps1:1339`
- `Assert-RtdInstallerFile` — `core/rtd-oem-windows-setup.ps1:1402`
- `Save-RtdInstallerDownload` — `core/rtd-oem-windows-setup.ps1:1451`
- `Invoke-RtdMsiInstall` — `core/rtd-oem-windows-setup.ps1:1534`
- `Get-RtdKvmGuestComponentStatus` — `core/rtd-oem-windows-setup.ps1:1563`
- `Start-RtdKvmGuestServices` — `core/rtd-oem-windows-setup.ps1:1575`
- `Install-RtdVirtioGuestTools` — `core/rtd-oem-windows-setup.ps1:1598`
- `Install-RtdVirtualizationGuestTools` — `core/rtd-oem-windows-setup.ps1:1668`
- `Install-RtdShutUp10` — `core/rtd-oem-windows-setup.ps1:1707`
- `Enable-RtdWindowsMediaPlayer` — `core/rtd-oem-windows-setup.ps1:1740`
- `Install-RtdWindowsSoftware` — `core/rtd-oem-windows-setup.ps1:1759`
- `Expand-RtdKmsArchive` — `core/rtd-oem-windows-setup.ps1:1808`
- `Test-RtdPowerShellScriptSyntax` — `core/rtd-oem-windows-setup.ps1:1871`
- `Resolve-RtdDodSecureDefaultsScript` — `core/rtd-oem-windows-setup.ps1:1910`
- `Invoke-RtdDodSecureDefaults` — `core/rtd-oem-windows-setup.ps1:1961`
- `Run-RtdWindowsMinimal` — `core/rtd-oem-windows-setup.ps1:1996`
- `Run-RtdWindowsAggressive` — `core/rtd-oem-windows-setup.ps1:2010`
- `Test-RtdPendingReboot` — `core/rtd-oem-windows-setup.ps1:2018`
- `Test-RtdSysprepRequirements` — `core/rtd-oem-windows-setup.ps1:2044`
- `Invoke-RtdSysprepReseal` — `core/rtd-oem-windows-setup.ps1:2086`
- `Complete-RtdWindowsConfig` — `core/rtd-oem-windows-setup.ps1:2130`

### `core/rtd-vm-template-finalize-linux.sh`

- `rtd_template_finalize::json_escape` — `core/rtd-vm-template-finalize-linux.sh:39`
- `rtd_template_finalize::supported` — `core/rtd-vm-template-finalize-linux.sh:50`
- `rtd_template_finalize::manual_instruction` — `core/rtd-vm-template-finalize-linux.sh:69`
- `rtd_template_finalize::full_software_update` — `core/rtd-vm-template-finalize-linux.sh:84`
- `rtd_template_finalize::run_with_progress_gui` — `core/rtd-vm-template-finalize-linux.sh:97`
- `rtd_template_finalize::run_finalization_tasks` — `core/rtd-vm-template-finalize-linux.sh:116`
- `rtd_template_finalize::configure_post_oobe_bundle_manager` — `core/rtd-vm-template-finalize-linux.sh:160`
- `rtd_template_finalize::configure_post_oobe_sudoers` — `core/rtd-vm-template-finalize-linux.sh:185`
- `rtd_template_finalize::disable_temporary_oem_autologin` — `core/rtd-vm-template-finalize-linux.sh:202`
- `rtd_template_finalize::scrub_oem_autologin` — `core/rtd-vm-template-finalize-linux.sh:211`
- `rtd_template_finalize::write_status` — `core/rtd-vm-template-finalize-linux.sh:260`
- `rtd_template_finalize::main` — `core/rtd-vm-template-finalize-linux.sh:282`

### `core/rtd_install.py`

- `menu_entries` — `core/rtd_install.py:70`
- `require` — `core/rtd_install.py:103`
- `digest` — `core/rtd_install.py:109`
- `write_json` — `core/rtd_install.py:122`
- `inside` — `core/rtd_install.py:133`
- `artwork` — `core/rtd_install.py:141`
- `tool_commands` — `core/rtd_install.py:155`
- `registry` — `core/rtd_install.py:166`
- `snapshot` — `core/rtd_install.py:281`
- `apply` — `core/rtd_install.py:291`
- `changes` — `core/rtd_install.py:311`
- `tree_digest` — `core/rtd_install.py:367`
- `overlap` — `core/rtd_install.py:393`
- `prepare_components` — `core/rtd_install.py:398`
- `assemble` — `core/rtd_install.py:504`
- `restore` — `core/rtd_install.py:565`
- `deploy` — `core/rtd_install.py:583`
- `main` — `core/rtd_install.py:719`

### `core/software/build.py`

- `require` — `core/software/build.py:51`
- `UniqueLoader` — `core/software/build.py:57`
- `fields` — `core/software/build.py:79`
- `text` — `core/software/build.py:85`
- `load` — `core/software/build.py:92`
- `packages` — `core/software/build.py:102`
- `functions` — `core/software/build.py:156`
- `build` — `core/software/build.py:165`
- `main` — `core/software/build.py:306`

### `core/software/handlers.sh`

- `recipe:_Internet_Browsing_Private` — `core/software/handlers.sh:22`
- `recipe:_SEC:_Secure_Communication_Options` — `core/software/handlers.sh:62`
- `recipe:_ADM:_Compression_Tools` — `core/software/handlers.sh:71`
- `recipe:_CLOUD:_Dropbox_Cloud_Storage` — `core/software/handlers.sh:101`
- `recipe:_CLOUD:_MEGA_Cloud_Storage` — `core/software/handlers.sh:121`
- `fetch_mega_file` — `core/software/handlers.sh:139`
- `recipe:_Media:_Video_Editing` — `core/software/handlers.sh:213`
- `recipe:_Top_Curated_Games_for_Linux` — `core/software/handlers.sh:231`
- `recipe:_Office:_Developer_Software` — `core/software/handlers.sh:275`
- `recipe:_Virtualization:_VirtualBox` — `core/software/handlers.sh:290`
- `recipe:_ADM:_Linux_Subsystem_for_Windows` — `core/software/handlers.sh:360`
- `recipe:_RDP:_Team_Viewer_Remote_Desktop` — `core/software/handlers.sh:382`
- `recipe:_RDP:_Citrix_App` — `core/software/handlers.sh:399`
- `recipe:_SEC:_Proton_Suite_of_Ecrypted_Services` — `core/software/handlers.sh:421`
- `recipe:_SEC:_VPN_Software` — `core/software/handlers.sh:495`
- `recipe:_OEM:_Themes_and_Tweaks` — `core/software/handlers.sh:527`
- `connect_snap_theme` — `core/software/handlers.sh:533`
- `recipe:_OEM:_Restricted_Fonts` — `core/software/handlers.sh:639`
- `recipe:_OEM:_Remove_non_western_latin_fonts` — `core/software/handlers.sh:647`

### `core/sync-module-bootstraps.py`

- `function_span` — `core/sync-module-bootstraps.py:25`
- `synchronize` — `core/sync-module-bootstraps.py:34`
- `main` — `core/sync-module-bootstraps.py:63`

### `core/tests/test_automated_kde.py`

- `AutomatedKdeTests` — `core/tests/test_automated_kde.py:34`

### `core/tests/test_bundle_manager.py`

- `CatalogTests` — `core/tests/test_bundle_manager.py:56`
- `WorkerTests` — `core/tests/test_bundle_manager.py:212`

### `core/tests/test_cloud_config.py`

- `CloudConfigTests` — `core/tests/test_cloud_config.py:29`

### `core/tests/test_compression_recipe.py`

- `CompressionRecipeTests` — `core/tests/test_compression_recipe.py:22`

### `core/tests/test_debian_oem.py`

- `DebianOemTests` — `core/tests/test_debian_oem.py:25`

### `core/tests/test_fedora_oem.py`

- `FedoraOemTests` — `core/tests/test_fedora_oem.py:24`

### `core/tests/test_gui_launch.py`

- `DesktopLaunchTests` — `core/tests/test_gui_launch.py:26`

### `core/tests/test_install_media_cleanup.py`

- `InstallMediaCleanupTests` — `core/tests/test_install_media_cleanup.py:29`

### `core/tests/test_iso_workspace_safety.py`

- `IsoWorkspaceSafetyTests` — `core/tests/test_iso_workspace_safety.py:26`

### `core/tests/test_library_deprecations.py`

- `LibraryDeprecationTests` — `core/tests/test_library_deprecations.py:20`

### `core/tests/test_library_gtk_native.py`

- `NativeGtkHelpTests` — `core/tests/test_library_gtk_native.py:33`

### `core/tests/test_library_help.py`

- `LibraryHelpTests` — `core/tests/test_library_help.py:25`

### `core/tests/test_library_loading.py`

- `LibraryFixture` — `core/tests/test_library_loading.py:37`
- `LibraryLoadingTests` — `core/tests/test_library_loading.py:78`

### `core/tests/test_library_logging.py`

- `LibraryLoggingTests` — `core/tests/test_library_logging.py:25`

### `core/tests/test_login_setup.py`

- `LoginSetupTests` — `core/tests/test_login_setup.py:35`

### `core/tests/test_media_resources.py`

- `MediaResourceTests` — `core/tests/test_media_resources.py:29`

### `core/tests/test_media_safety.py`

- `MediaSafetyTests` — `core/tests/test_media_safety.py:95`

### `core/tests/test_module_bootstrap.py`

- `ModuleBootstrapTests` — `core/tests/test_module_bootstrap.py:22`

### `core/tests/test_native_package_policy.py`

- `NativePackagePolicyTests` — `core/tests/test_native_package_policy.py:23`

### `core/tests/test_oem_handoff.py`

- `UbuntuOemHandoffTests` — `core/tests/test_oem_handoff.py:28`

### `core/tests/test_oem_themes.py`

- `library_function` — `core/tests/test_oem_themes.py:35`
- `OemThemeTests` — `core/tests/test_oem_themes.py:42`

### `core/tests/test_operation_results.py`

- `OperationResultTests` — `core/tests/test_operation_results.py:24`

### `core/tests/test_shared_workflows.py`

- `SharedWorkflowTests` — `core/tests/test_shared_workflows.py:22`

### `core/tests/test_software_catalog.py`

- `CatalogBuildTests` — `core/tests/test_software_catalog.py:36`
- `ResolverTests` — `core/tests/test_software_catalog.py:128`

### `core/tests/test_split_install.py`

- `git` — `core/tests/test_split_install.py:43`
- `DescriptorTests` — `core/tests/test_split_install.py:48`
- `GuestCommandTests` — `core/tests/test_split_install.py:71`
- `AppFolderTests` — `core/tests/test_split_install.py:138`
- `SplitInstallTests` — `core/tests/test_split_install.py:268`

### `core/tests/test_support_manual.py`

- `ManualTests` — `core/tests/test_support_manual.py:27`

### `core/tests/test_support_security.py`

- `SecurityTests` — `core/tests/test_support_security.py:33`

### `core/tests/test_support_ui.py`

- `SupportUI` — `core/tests/test_support_ui.py:29`

### `core/tests/test_suse_bootstrap.py`

- `SuseBootstrapTests` — `core/tests/test_suse_bootstrap.py:28`

### `core/tests/test_update_dialog_native.py`

- `SelfUpdateDialogTests` — `core/tests/test_update_dialog_native.py:34`
- `NativeUpdateDialogTests` — `core/tests/test_update_dialog_native.py:80`

### `core/tests/test_update_results.py`

- `UpdateResultTests` — `core/tests/test_update_results.py:72`

### `core/tests/test_user_backup.py`

- `UserBackup` — `core/tests/test_user_backup.py:28`

### `core/tests/test_user_guides.py`

- `HandbookTests` — `core/tests/test_user_guides.py:31`

### `core/tests/test_vdi_lifecycle.py`

- `VdiLifecycleTests` — `core/tests/test_vdi_lifecycle.py:35`

### `core/tests/test_ventoy_appearance.py`

- `VentoyAppearanceTests` — `core/tests/test_ventoy_appearance.py:69`

### `core/tests/test_workflow_routes.py`

- `shell_function` — `core/tests/test_workflow_routes.py:31`
- `WorkflowRouteTests` — `core/tests/test_workflow_routes.py:40`

### `modules/Security-tool.mod/rtd-security-tool`

- `rtd::bootstrap_library` — `modules/Security-tool.mod/rtd-security-tool:85`
- `rtd::bootstrap_library::ok` — `modules/Security-tool.mod/rtd-security-tool:117`
- `security_menu` — `modules/Security-tool.mod/rtd-security-tool:183`
- `display_help` — `modules/Security-tool.mod/rtd-security-tool:256`
- `main` — `modules/Security-tool.mod/rtd-security-tool:267`

### `modules/macos-kvm.mod/macos-kvm-gtk.py`

- `combo` — `modules/macos-kvm.mod/macos-kvm-gtk.py:98`
- `entry` — `modules/macos-kvm.mod/macos-kvm-gtk.py:109`
- `spin` — `modules/macos-kvm.mod/macos-kvm-gtk.py:116`
- `switch` — `modules/macos-kvm.mod/macos-kvm-gtk.py:124`
- `sanitize_terminal_output` — `modules/macos-kvm.mod/macos-kvm-gtk.py:132`
- `MacOSKvmWindow` — `modules/macos-kvm.mod/macos-kvm-gtk.py:138`
- `main` — `modules/macos-kvm.mod/macos-kvm-gtk.py:543`

### `modules/macos-kvm.mod/rtd-macos-kvm`

- `die` — `modules/macos-kvm.mod/rtd-macos-kvm:46`
- `rtd::bootstrap_library` — `modules/macos-kvm.mod/rtd-macos-kvm:56`
- `rtd::bootstrap_library::ok` — `modules/macos-kvm.mod/rtd-macos-kvm:88`
- `usage` — `modules/macos-kvm.mod/rtd-macos-kvm:149`
- `doctor` — `modules/macos-kvm.mod/rtd-macos-kvm:201`
- `main` — `modules/macos-kvm.mod/rtd-macos-kvm:262`

### `modules/macos-kvm.mod/rtd-macos-kvm-gui`

- `die` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:76`
- `warn` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:82`
- `info` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:87`
- `ensure_graphical_session` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:92`
- `rtd::bootstrap_library` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:111`
- `rtd::bootstrap_library::ok` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:143`
- `gtk_frontend_ready` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:204`

### `modules/minecraft-server-manager.mod/rtd-minecraft-server`

- `dialog::clear_screen` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:50`
- `dialog` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:69`
- `check_dependencies` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:87`
- `install_software` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:108`
- `setup_minecraft_root` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:128`
- `run_minecraft_server_manager` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:147`
- `check_java` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:176`
- `find_active_network_interface` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:190`
- `minecraft_update` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:198`
- `announce.py` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:234`
- `start.sh` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:287`
- `update_gamemode` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:315`
- `server.properties` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:380`
- `eula.txt` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:432`
- `filetowrite.txt` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:443`

### `modules/nordvpn-manager.mod/rtd-nordvpn`

- `set_colors` — `modules/nordvpn-manager.mod/rtd-nordvpn:47`
- `dialog::clear_screen` — `modules/nordvpn-manager.mod/rtd-nordvpn:54`
- `run_menu` — `modules/nordvpn-manager.mod/rtd-nordvpn:73`
- `check_menu_availability` — `modules/nordvpn-manager.mod/rtd-nordvpn:93`
- `err_no_menu_system_found` — `modules/nordvpn-manager.mod/rtd-nordvpn:107`
- `install_software` — `modules/nordvpn-manager.mod/rtd-nordvpn:123`
- `err_nordvpn_install` — `modules/nordvpn-manager.mod/rtd-nordvpn:145`
- `err_no_menu_system_available` — `modules/nordvpn-manager.mod/rtd-nordvpn:153`
- `check_if_first_run` — `modules/nordvpn-manager.mod/rtd-nordvpn:163`
- `watch_vpn_connection` — `modules/nordvpn-manager.mod/rtd-nordvpn:177`
- `status_cycle` — `modules/nordvpn-manager.mod/rtd-nordvpn:179`
- `_cleanup` — `modules/nordvpn-manager.mod/rtd-nordvpn:191`
- `select_country_to_tunnel_to` — `modules/nordvpn-manager.mod/rtd-nordvpn:197`
- `run_nordvpn` — `modules/nordvpn-manager.mod/rtd-nordvpn:240`

### `modules/oem-bundle-manager.mod/bundle-actions.sh`

- `bm::platform` — `modules/oem-bundle-manager.mod/bundle-actions.sh:35`
- `bm::inventory` — `modules/oem-bundle-manager.mod/bundle-actions.sh:48`
- `bm::prefer_installed` — `modules/oem-bundle-manager.mod/bundle-actions.sh:83`
- `bm::zypper` — `modules/oem-bundle-manager.mod/bundle-actions.sh:100`
- `bm::suse_has_package` — `modules/oem-bundle-manager.mod/bundle-actions.sh:123`
- `bm::indicator_present` — `modules/oem-bundle-manager.mod/bundle-actions.sh:131`
- `bm::package_key` — `modules/oem-bundle-manager.mod/bundle-actions.sh:137`
- `bm::applies_here` — `modules/oem-bundle-manager.mod/bundle-actions.sh:180`
- `bm::package_state` — `modules/oem-bundle-manager.mod/bundle-actions.sh:210`
- `bm::load` — `modules/oem-bundle-manager.mod/bundle-actions.sh:240`
- `bm::plan_bundle` — `modules/oem-bundle-manager.mod/bundle-actions.sh:306`
- `bm::run_recipe` — `modules/oem-bundle-manager.mod/bundle-actions.sh:328`
- `bm::install` — `modules/oem-bundle-manager.mod/bundle-actions.sh:341`
- `bm::remove` — `modules/oem-bundle-manager.mod/bundle-actions.sh:399`
- `bm::verify` — `modules/oem-bundle-manager.mod/bundle-actions.sh:424`
- `bm::save_receipts` — `modules/oem-bundle-manager.mod/bundle-actions.sh:477`
- `bm::validate_selection` — `modules/oem-bundle-manager.mod/bundle-actions.sh:529`
- `bm::change_one` — `modules/oem-bundle-manager.mod/bundle-actions.sh:561`
- `bm::install_native_batch` — `modules/oem-bundle-manager.mod/bundle-actions.sh:583`
- `bm::apply` — `modules/oem-bundle-manager.mod/bundle-actions.sh:631`

### `modules/oem-bundle-manager.mod/bundle_manager.py`

- `App` — `modules/oem-bundle-manager.mod/bundle_manager.py:40`
- `Bundle` — `modules/oem-bundle-manager.mod/bundle_manager.py:59`
- `parse_catalog` — `modules/oem-bundle-manager.mod/bundle_manager.py:78`
- `Selection` — `modules/oem-bundle-manager.mod/bundle_manager.py:99`
- `box` — `modules/oem-bundle-manager.mod/bundle_manager.py:206`
- `label` — `modules/oem-bundle-manager.mod/bundle_manager.py:214`
- `icon` — `modules/oem-bundle-manager.mod/bundle_manager.py:227`
- `button` — `modules/oem-bundle-manager.mod/bundle_manager.py:239`
- `clear` — `modules/oem-bundle-manager.mod/bundle_manager.py:252`
- `scrollbox` — `modules/oem-bundle-manager.mod/bundle_manager.py:259`
- `Panel` — `modules/oem-bundle-manager.mod/bundle_manager.py:270`
- `Manager` — `modules/oem-bundle-manager.mod/bundle_manager.py:282`

### `modules/oem-bundle-manager.mod/recipe_catalog.py`

- `Group` — `modules/oem-bundle-manager.mod/recipe_catalog.py:41`
- `display_name` — `modules/oem-bundle-manager.mod/recipe_catalog.py:49`
- `literal_apps` — `modules/oem-bundle-manager.mod/recipe_catalog.py:54`
- `declared_app` — `modules/oem-bundle-manager.mod/recipe_catalog.py:73`
- `read_recipe` — `modules/oem-bundle-manager.mod/recipe_catalog.py:88`
- `legacy_catalog` — `modules/oem-bundle-manager.mod/recipe_catalog.py:175`
- `read_catalog` — `modules/oem-bundle-manager.mod/recipe_catalog.py:222`
- `selectors` — `modules/oem-bundle-manager.mod/recipe_catalog.py:236`
- `catalog` — `modules/oem-bundle-manager.mod/recipe_catalog.py:268`

### `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager`

- `rtd::bootstrap_library` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:63`
- `rtd::bootstrap_library::ok` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:95`
- `bm::default_installable_bundles` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:165`
- `bm::install_default_bundles_noninteractive` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:177`
- `bm::help` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:229`
- `bm::gtk_ready` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:243`
- `bm::prepare_gui` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:249`
- `bm::ask` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:267`
- `bm::standalone` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:287`
- `bm::admin_operation` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:317`
- `bm::open_desktop` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:362`
- `bm::main` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:398`

### `modules/oem-system-admin.mod/rtd-7z-all-files-here`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:57`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:89`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:151`

### `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:57`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:89`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:150`

### `modules/oem-system-admin.mod/rtd-7z-encrypt-this`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:58`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:90`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:151`

### `modules/oem-system-admin.mod/rtd-7z-this`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-this:61`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-this:93`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-this:154`

### `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem:55`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem:87`

### `modules/oem-system-admin.mod/rtd-burniso`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-burniso:53`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-burniso:85`

### `modules/oem-system-admin.mod/rtd-clear-zombie`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-clear-zombie:55`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-clear-zombie:87`
- `local_help` — `modules/oem-system-admin.mod/rtd-clear-zombie:151`

### `modules/oem-system-admin.mod/rtd-clear_iptables`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-clear_iptables:55`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-clear_iptables:87`

### `modules/oem-system-admin.mod/rtd-deb-cleanup`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-deb-cleanup:65`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-deb-cleanup:97`
- `rtd_oem_clean_deb` — `modules/oem-system-admin.mod/rtd-deb-cleanup:163`
- `local_help` — `modules/oem-system-admin.mod/rtd-deb-cleanup:186`
- `conditional_run` — `modules/oem-system-admin.mod/rtd-deb-cleanup:211`

### `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:54`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:86`
- `local_help` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:149`

### `modules/oem-system-admin.mod/rtd-get-Windows-product-key`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-get-Windows-product-key:55`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-get-Windows-product-key:87`

### `modules/oem-system-admin.mod/rtd-internet-location`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-internet-location:54`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-internet-location:86`
- `local_help` — `modules/oem-system-admin.mod/rtd-internet-location:149`

### `modules/oem-system-admin.mod/rtd-join-avi`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-join-avi:56`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-join-avi:88`
- `local_help` — `modules/oem-system-admin.mod/rtd-join-avi:151`
- `rtd_join_avis` — `modules/oem-system-admin.mod/rtd-join-avi:192`

### `modules/oem-system-admin.mod/rtd-make-bootable-cd`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:74`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:106`
- `cancelled` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:167`
- `exit_on_error` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:173`
- `expand_user_path` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:179`
- `prompt_yes_no_or_exit` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:197`
- `prompt_input` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:208`
- `directory_has_entries` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:222`
- `require_file` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:229`
- `check_environment` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:237`
- `get_task_information` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:296`
- `warn_deprecated` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:319`

### `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive:55`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive:87`

### `modules/oem-system-admin.mod/rtd-make-swap`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-swap:54`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-swap:86`

### `modules/oem-system-admin.mod/rtd-malware-scan`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-malware-scan:57`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-malware-scan:89`
- `local_help` — `modules/oem-system-admin.mod/rtd-malware-scan:154`

### `modules/oem-system-admin.mod/rtd-malware-scan-HOME`

- `log_info` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:72`
- `log_warn` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:81`
- `log_error` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:90`
- `usage` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:99`
- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:127`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:159`
- `prompt_text` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:220`
- `resolve_invoking_user` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:232`
- `parse_args` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:252`
- `ensure_clamav` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:298`
- `run_freshclam` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:311`
- `validate_inputs` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:326`
- `build_scan_opts` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:362`

### `modules/oem-system-admin.mod/rtd-mv`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-mv:61`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-mv:93`
- `file_mover` — `modules/oem-system-admin.mod/rtd-mv:203`
- `build_file_list` — `modules/oem-system-admin.mod/rtd-mv:227`
- `move_file_list` — `modules/oem-system-admin.mod/rtd-mv:242`
- `display_help` — `modules/oem-system-admin.mod/rtd-mv:261`

### `modules/oem-system-admin.mod/rtd-netuse`

- `sanitize_args_for_log` — `modules/oem-system-admin.mod/rtd-netuse:80`
- `require_option_value` — `modules/oem-system-admin.mod/rtd-netuse:110`
- `usage` — `modules/oem-system-admin.mod/rtd-netuse:121`
- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-netuse:149`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-netuse:181`
- `prompt_text` — `modules/oem-system-admin.mod/rtd-netuse:242`
- `prompt_password` — `modules/oem-system-admin.mod/rtd-netuse:258`
- `parse_yes_no` — `modules/oem-system-admin.mod/rtd-netuse:280`
- `prompt_netuse_form` — `modules/oem-system-admin.mod/rtd-netuse:294`
- `parse_args` — `modules/oem-system-admin.mod/rtd-netuse:357`
- `resolve_defaults` — `modules/oem-system-admin.mod/rtd-netuse:404`
- `create_credential_file` — `modules/oem-system-admin.mod/rtd-netuse:429`
- `cleanup_credential_file` — `modules/oem-system-admin.mod/rtd-netuse:445`
- `require_sudo_credentials` — `modules/oem-system-admin.mod/rtd-netuse:451`
- `run_admin_command` — `modules/oem-system-admin.mod/rtd-netuse:470`
- `ensure_mount_dir` — `modules/oem-system-admin.mod/rtd-netuse:479`
- `list_shares` — `modules/oem-system-admin.mod/rtd-netuse:494`
- `mount_share` — `modules/oem-system-admin.mod/rtd-netuse:523`

### `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:59`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:91`
- `main_sh` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:172`

### `modules/oem-system-admin.mod/rtd-on-notify-wait`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-on-notify-wait:71`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-on-notify-wait:103`

### `modules/oem-system-admin.mod/rtd-organize-everything`

- `dialog::clear_screen` — `modules/oem-system-admin.mod/rtd-organize-everything:76`
- `dialog` — `modules/oem-system-admin.mod/rtd-organize-everything:95`

### `modules/oem-system-admin.mod/rtd-ppa-checker`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-ppa-checker:55`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-ppa-checker:87`

### `modules/oem-system-admin.mod/rtd-restart-sound`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-restart-sound:56`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-restart-sound:88`

### `modules/oem-system-admin.mod/rtd-ssh-connection-list-local`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:59`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:91`
- `scan_local_net_ssh` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:153`
- `show_local_ssh_list` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:163`
- `get_remote_user` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:196`
- `configure_remote_user` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:210`
- `display_help` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:234`
- `parameter_check` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:252`

### `modules/oem-system-admin.mod/rtd-unrar-all`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-unrar-all:55`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-unrar-all:87`
- `local_help` — `modules/oem-system-admin.mod/rtd-unrar-all:148`

### `modules/oem-system-update.mod/rtd-self-update`

- `clear_update_screen` — `modules/oem-system-update.mod/rtd-self-update:33`

### `modules/oem-system-update.mod/rtd-update-system`

- `script::help` — `modules/oem-system-update.mod/rtd-update-system:70`
- `script::config_notice` — `modules/oem-system-update.mod/rtd-update-system:128`
- `script::initialize_runtime` — `modules/oem-system-update.mod/rtd-update-system:134`
- `script::show_banner` — `modules/oem-system-update.mod/rtd-update-system:151`
- `main` — `modules/oem-system-update.mod/rtd-update-system:168`
- `rtd::bootstrap_library` — `modules/oem-system-update.mod/rtd-update-system:259`
- `rtd::bootstrap_library::ok` — `modules/oem-system-update.mod/rtd-update-system:291`
- `log_item` — `modules/oem-system-update.mod/rtd-update-system:352`
- `script::offer_remove_abandoned_flatpaks` — `modules/oem-system-update.mod/rtd-update-system:359`
- `update_me` — `modules/oem-system-update.mod/rtd-update-system:466`
- `config_me` — `modules/oem-system-update.mod/rtd-update-system:565`
- `setup_me` — `modules/oem-system-update.mod/rtd-update-system:577`

### `modules/oem-ventoy.mod/rtd-ventoy-usb`

- `rtd::bootstrap_library` — `modules/oem-ventoy.mod/rtd-ventoy-usb:61`
- `rtd::bootstrap_library::ok` — `modules/oem-ventoy.mod/rtd-ventoy-usb:93`
- `usage` — `modules/oem-ventoy.mod/rtd-ventoy-usb:154`
- `trace` — `modules/oem-ventoy.mod/rtd-ventoy-usb:199`
- `require_value` — `modules/oem-ventoy.mod/rtd-ventoy-usb:204`
- `set_default_dest` — `modules/oem-ventoy.mod/rtd-ventoy-usb:216`
- `require_dialog` — `modules/oem-ventoy.mod/rtd-ventoy-usb:226`
- `ui_notice` — `modules/oem-ventoy.mod/rtd-ventoy-usb:239`
- `ui_confirm` — `modules/oem-ventoy.mod/rtd-ventoy-usb:250`
- `normalize_device` — `modules/oem-ventoy.mod/rtd-ventoy-usb:265`
- `device_summary` — `modules/oem-ventoy.mod/rtd-ventoy-usb:279`
- `init_logging` — `modules/oem-ventoy.mod/rtd-ventoy-usb:314`
- `parse_args` — `modules/oem-ventoy.mod/rtd-ventoy-usb:324`
- `graphical_ventoy_frontend` — `modules/oem-ventoy.mod/rtd-ventoy-usb:412`
- `gtk_frontend_ready` — `modules/oem-ventoy.mod/rtd-ventoy-usb:429`
- `should_launch_gui` — `modules/oem-ventoy.mod/rtd-ventoy-usb:435`
- `launch_gui` — `modules/oem-ventoy.mod/rtd-ventoy-usb:463`
- `ui_select_action` — `modules/oem-ventoy.mod/rtd-ventoy-usb:479`
- `resolve_target_device` — `modules/oem-ventoy.mod/rtd-ventoy-usb:539`
- `build_setup_args` — `modules/oem-ventoy.mod/rtd-ventoy-usb:562`
- `build_confirm_message` — `modules/oem-ventoy.mod/rtd-ventoy-usb:580`
- `run_setup` — `modules/oem-ventoy.mod/rtd-ventoy-usb:617`
- `main` — `modules/oem-ventoy.mod/rtd-ventoy-usb:641`

### `modules/oem-ventoy.mod/ventoy-usb-gtk.py`

- `sanitize` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:68`
- `human_size` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:73`
- `enabled` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:89`
- `disk_sequence` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:94`
- `has_system_mount` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:102`
- `removable_devices` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:109`
- `configure_appearance` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:160`
- `VentoyWindow` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:183`
- `main` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:820`

### `modules/rtd-ai-chat.mod/chatgpt.sh`

- `usage` — `modules/rtd-ai-chat.mod/chatgpt.sh:47`
- `handle_error` — `modules/rtd-ai-chat.mod/chatgpt.sh:100`
- `list_models` — `modules/rtd-ai-chat.mod/chatgpt.sh:111`
- `request_to_completions` — `modules/rtd-ai-chat.mod/chatgpt.sh:123`
- `request_to_image` — `modules/rtd-ai-chat.mod/chatgpt.sh:141`
- `request_to_chat` — `modules/rtd-ai-chat.mod/chatgpt.sh:157`
- `build_chat_context` — `modules/rtd-ai-chat.mod/chatgpt.sh:181`
- `escape` — `modules/rtd-ai-chat.mod/chatgpt.sh:191`
- `maintain_chat_context` — `modules/rtd-ai-chat.mod/chatgpt.sh:202`
- `build_user_chat_message` — `modules/rtd-ai-chat.mod/chatgpt.sh:223`
- `add_assistant_response_to_chat_message` — `modules/rtd-ai-chat.mod/chatgpt.sh:238`

### `modules/rtd-ai-chat.mod/rtd-ai-chat`

- `rtd::bootstrap_library` — `modules/rtd-ai-chat.mod/rtd-ai-chat:72`
- `rtd::bootstrap_library::ok` — `modules/rtd-ai-chat.mod/rtd-ai-chat:104`
- `rtd_ai_chat::usage` — `modules/rtd-ai-chat.mod/rtd-ai-chat:166`
- `rtd_ai_chat::parse_args` — `modules/rtd-ai-chat.mod/rtd-ai-chat:199`
- `rtd_ai_chat::load_configured_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:241`
- `rtd_ai_chat::save_default_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:255`
- `rtd_ai_chat::has_ollama` — `modules/rtd-ai-chat.mod/rtd-ai-chat:263`
- `rtd_ai_chat::ollama_responds` — `modules/rtd-ai-chat.mod/rtd-ai-chat:268`
- `rtd_ai_chat::install_ollama` — `modules/rtd-ai-chat.mod/rtd-ai-chat:274`
- `rtd_ai_chat::model_is_installed` — `modules/rtd-ai-chat.mod/rtd-ai-chat:301`
- `rtd_ai_chat::ensure_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:311`
- `rtd_ai_chat::resolve_chatgpt_fallback` — `modules/rtd-ai-chat.mod/rtd-ai-chat:319`
- `rtd_ai_chat::run_remote_fallback` — `modules/rtd-ai-chat.mod/rtd-ai-chat:333`
- `rtd_ai_chat::capture_stdin_prompt` — `modules/rtd-ai-chat.mod/rtd-ai-chat:354`
- `rtd_ai_chat::run_local` — `modules/rtd-ai-chat.mod/rtd-ai-chat:363`
- `rtd_ai_chat::main` — `modules/rtd-ai-chat.mod/rtd-ai-chat:393`

### `modules/rtd-check-sec.mod/rtd-check-sec`

- `version` — `modules/rtd-check-sec.mod/rtd-check-sec:112`
- `help` — `modules/rtd-check-sec.mod/rtd-check-sec:119`
- `command_exists` — `modules/rtd-check-sec.mod/rtd-check-sec:142`
- `root_privs` — `modules/rtd-check-sec.mod/rtd-check-sec:148`
- `isNumeric` — `modules/rtd-check-sec.mod/rtd-check-sec:158`
- `isString` — `modules/rtd-check-sec.mod/rtd-check-sec:164`
- `filecheck` — `modules/rtd-check-sec.mod/rtd-check-sec:170`
- `proccheck` — `modules/rtd-check-sec.mod/rtd-check-sec:224`
- `libcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:297`
- `aslrcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:314`
- `nxcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:353`
- `kernelcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:363`
- `FS_libc_check` — `modules/rtd-check-sec.mod/rtd-check-sec:515`
- `FS_binary_check` — `modules/rtd-check-sec.mod/rtd-check-sec:528`
- `FS_comparison` — `modules/rtd-check-sec.mod/rtd-check-sec:544`
- `FS_summary` — `modules/rtd-check-sec.mod/rtd-check-sec:575`

### `modules/rtd-vpn-router.mod/rtd-start-vpn-router`

- `usage` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:99`
- `rtd::bootstrap_library` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:139`
- `rtd::bootstrap_library::ok` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:171`
- `initialize_runtime_user` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:232`
- `initialize_script` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:241`
- `cleanup` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:273`
- `require_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:278`
- `install_software` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:285`
- `ensure_optional_package` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:290`
- `vendor_download_and_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:298`
- `install_systemd_service` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:305`
- `find_active_newtork_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:357`
- `derive_local_network` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:369`
- `find_active_bridge_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:385`
- `wait_for_vpn_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:411`
- `setup_routing_for_vpn` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:427`
- `get_codename` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:484`
- `install_nordvpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:497`
- `ensure_mullvad_repo` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:514`
- `ensure_protonvpn_repo` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:531`
- `install_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:541`
- `detect_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:564`
- `protonvpn_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:588`
- `prompt_vpn_country` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:597`
- `connect_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:625`
- `check_menu_availability` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:667`
- `choose_vpn_to_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:678`
- `run_vpn` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:697`
- `ensure_monitor_tool` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:723`
- `write_monitor_readme` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:748`
- `append_monitor_log` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:769`
- `bandwidth_monitor_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:782`
- `process_monitor_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:793`
- `start_byobu_monitoring` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:802`
- `start_monitoring` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:823`
- `vpn_router_service_is_active` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:849`
- `monitor_existing_service_only` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:855`
- `start_existing_service_monitor` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:863`
- `err_vpn_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:873`
- `err_no_menu_system_available` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:884`
- `err_no_menu_system_found` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:893`
- `main` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:921`

### `modules/setup-whonix.mod/rtd-setup-whonix.sh`

- `die` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:46`
- `init_paths` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:57`
- `set_source_urls` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:64`
- `parse_args` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:72`
- `rtd::bootstrap_library` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:97`
- `rtd::bootstrap_library::ok` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:129`
- `ensure_deps` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:191`
- `add_user_groups` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:211`
- `start_default_net` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:227`
- `sanity_check` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:235`
- `main` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:242`

### `modules/simple-support-tool.mod/rtd-simple-support-tool`

- `rtd::bootstrap_library` — `modules/simple-support-tool.mod/rtd-simple-support-tool:85`
- `rtd::bootstrap_library::ok` — `modules/simple-support-tool.mod/rtd-simple-support-tool:117`
- `rtd_support_widget` — `modules/simple-support-tool.mod/rtd-simple-support-tool:180`
- `rtd_support_dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:187`
- `rtd_support_select_ui` — `modules/simple-support-tool.mod/rtd-simple-support-tool:227`
- `dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:238`
- `dialog::ensure_menu_command` — `modules/simple-support-tool.mod/rtd-simple-support-tool:242`
- `rtd_ui::backend` — `modules/simple-support-tool.mod/rtd-simple-support-tool:246`
- `pause::for_input` — `modules/simple-support-tool.mod/rtd-simple-support-tool:250`
- `dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:261`
- `rtd_support_report` — `modules/simple-support-tool.mod/rtd-simple-support-tool:273`
- `rtd_support_execute` — `modules/simple-support-tool.mod/rtd-simple-support-tool:281`
- `rtd_support_console` — `modules/simple-support-tool.mod/rtd-simple-support-tool:291`
- `rtd_support_updates` — `modules/simple-support-tool.mod/rtd-simple-support-tool:308`
- `rtd_support_follow` — `modules/simple-support-tool.mod/rtd-simple-support-tool:326`
- `display_notice` — `modules/simple-support-tool.mod/rtd-simple-support-tool:360`
- `rtd_support_manual` — `modules/simple-support-tool.mod/rtd-simple-support-tool:373`
- `show_notice_on_fist_run` — `modules/simple-support-tool.mod/rtd-simple-support-tool:423`
- `rtd_setup_choices_cli_workstation` — `modules/simple-support-tool.mod/rtd-simple-support-tool:433`
- `rtd_support_media` — `modules/simple-support-tool.mod/rtd-simple-support-tool:496`
- `rtd::find_vm_tool` — `modules/simple-support-tool.mod/rtd-simple-support-tool:531`
- `show_manage_vm_gui` — `modules/simple-support-tool.mod/rtd-simple-support-tool:563`
- `rtd_support_summary` — `modules/simple-support-tool.mod/rtd-simple-support-tool:599`
- `rtd_support_information` — `modules/simple-support-tool.mod/rtd-simple-support-tool:611`
- `rtd_support_monitor` — `modules/simple-support-tool.mod/rtd-simple-support-tool:651`
- `rtd_support_ppa` — `modules/simple-support-tool.mod/rtd-simple-support-tool:684`
- `rtd_admin_prompt` — `modules/simple-support-tool.mod/rtd-simple-support-tool:704`
- `rtd_admin_run` — `modules/simple-support-tool.mod/rtd-simple-support-tool:714`
- `rtd_admin_select` — `modules/simple-support-tool.mod/rtd-simple-support-tool:727`
- `rtd_admin_rows` — `modules/simple-support-tool.mod/rtd-simple-support-tool:733`
- `rtd_admin_details` — `modules/simple-support-tool.mod/rtd-simple-support-tool:755`
- `rtd_admin_actions` — `modules/simple-support-tool.mod/rtd-simple-support-tool:784`
- `rtd_admin_browse` — `modules/simple-support-tool.mod/rtd-simple-support-tool:812`
- `rtd_admin_services` — `modules/simple-support-tool.mod/rtd-simple-support-tool:872`
- `rtd_admin_packages` — `modules/simple-support-tool.mod/rtd-simple-support-tool:878`
- `rtd_security_confirm` — `modules/simple-support-tool.mod/rtd-simple-support-tool:903`
- `rtd_security_choose` — `modules/simple-support-tool.mod/rtd-simple-support-tool:908`
- `rtd_security_require` — `modules/simple-support-tool.mod/rtd-simple-support-tool:915`
- `rtd_security_view` — `modules/simple-support-tool.mod/rtd-simple-support-tool:928`
- `rtd_security_firewall` — `modules/simple-support-tool.mod/rtd-simple-support-tool:945`
- `rtd_security_ssh` — `modules/simple-support-tool.mod/rtd-simple-support-tool:967`
- `rtd_security_refresh` — `modules/simple-support-tool.mod/rtd-simple-support-tool:994`
- `rtd_security_scanner` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1007`
- `rtd_security_av` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1023`
- `rtd_security_bans` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1066`
- `rtd_security_schedule` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1092`
- `rtd_security_overview` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1115`
- `rtd_security_standalone` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1152`
- `rtd_support_security` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1169`
- `rtd_security_action` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1191`
- `rtd_support_catalog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1258`
- `rtd_support_dialog_menu` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1313`
- `rtd_support_dispatch` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1356`
- `show_main_menu` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1409`
- `rtd_support_session` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1432`
- `rtd_support_main` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1447`

### `modules/simple-support-tool.mod/rtd_support_security.py`

- `now` — `modules/simple-support-tool.mod/rtd_support_security.py:56`
- `safe` — `modules/simple-support-tool.mod/rtd_support_security.py:61`
- `run` — `modules/simple-support-tool.mod/rtd_support_security.py:66`
- `checked` — `modules/simple-support-tool.mod/rtd_support_security.py:77`
- `private_dir` — `modules/simple-support-tool.mod/rtd_support_security.py:85`
- `save` — `modules/simple-support-tool.mod/rtd_support_security.py:94`
- `record` — `modules/simple-support-tool.mod/rtd_support_security.py:105`
- `firewall` — `modules/simple-support-tool.mod/rtd_support_security.py:111`
- `advisory` — `modules/simple-support-tool.mod/rtd_support_security.py:133`
- `support_date` — `modules/simple-support-tool.mod/rtd_support_security.py:153`
- `ssh_settings` — `modules/simple-support-tool.mod/rtd_support_security.py:169`
- `ssh_events` — `modules/simple-support-tool.mod/rtd_support_security.py:174`
- `signatures` — `modules/simple-support-tool.mod/rtd_support_security.py:181`
- `baseline` — `modules/simple-support-tool.mod/rtd_support_security.py:194`
- `changes` — `modules/simple-support-tool.mod/rtd_support_security.py:221`
- `integrity` — `modules/simple-support-tool.mod/rtd_support_security.py:233`
- `assess` — `modules/simple-support-tool.mod/rtd_support_security.py:239`
- `render` — `modules/simple-support-tool.mod/rtd_support_security.py:373`
- `export` — `modules/simple-support-tool.mod/rtd_support_security.py:390`
- `details` — `modules/simple-support-tool.mod/rtd_support_security.py:407`
- `scan` — `modules/simple-support-tool.mod/rtd_support_security.py:477`
- `release` — `modules/simple-support-tool.mod/rtd_support_security.py:510`
- `jail` — `modules/simple-support-tool.mod/rtd_support_security.py:526`
- `job_paths` — `modules/simple-support-tool.mod/rtd_support_security.py:542`
- `units` — `modules/simple-support-tool.mod/rtd_support_security.py:550`
- `stop_job` — `modules/simple-support-tool.mod/rtd_support_security.py:576`
- `start_job` — `modules/simple-support-tool.mod/rtd_support_security.py:599`
- `schedule` — `modules/simple-support-tool.mod/rtd_support_security.py:631`
- `run_job` — `modules/simple-support-tool.mod/rtd_support_security.py:643`
- `guard` — `modules/simple-support-tool.mod/rtd_support_security.py:671`
- `finish` — `modules/simple-support-tool.mod/rtd_support_security.py:679`
- `grant` — `modules/simple-support-tool.mod/rtd_support_security.py:717`
- `policy_path` — `modules/simple-support-tool.mod/rtd_support_security.py:764`
- `ssh_trial` — `modules/simple-support-tool.mod/rtd_support_security.py:771`
- `main` — `modules/simple-support-tool.mod/rtd_support_security.py:813`

### `modules/simple-support-tool.mod/support_menu.py`

- `clean` — `modules/simple-support-tool.mod/support_menu.py:78`
- `stream_text` — `modules/simple-support-tool.mod/support_menu.py:83`
- `size_console` — `modules/simple-support-tool.mod/support_menu.py:89`
- `fit` — `modules/simple-support-tool.mod/support_menu.py:96`
- `move` — `modules/simple-support-tool.mod/support_menu.py:111`
- `manual_blocks` — `modules/simple-support-tool.mod/support_menu.py:122`
- `ManualSection` — `modules/simple-support-tool.mod/support_menu.py:133`
- `manual_sections` — `modules/simple-support-tool.mod/support_menu.py:155`
- `Terminal` — `modules/simple-support-tool.mod/support_menu.py:177`
- `widget` — `modules/simple-support-tool.mod/support_menu.py:714`
- `main` — `modules/simple-support-tool.mod/support_menu.py:773`

### `modules/system-user-backup.mod/rtd-oem-backup-linux-config`

- `rtd::bootstrap_library` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:91`
- `rtd::bootstrap_library::ok` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:123`
- `log_info` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:188`
- `log_status` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:192`
- `log_warn` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:196`
- `log_error` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:200`
- `ensure_rtd_library` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:209`
- `ensure_commands` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:214`
- `ensure_backup_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:233`
- `ensure_estimate_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:238`
- `ensure_profile_dependency` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:243`
- `install_gui_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:254`
- `fetch_remote_file` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:260`
- `resolve_gtk_frontend` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:277`
- `resolve_gui_backend` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:300`
- `usage` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:326`
- `profile_rows` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:352`
- `list_profiles` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:374`
- `expand_path` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:383`
- `add_existing_source` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:395`
- `add_common_excludes` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:407`
- `prepare_profile_sources` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:422`
- `csv_to_profiles` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:501`
- `estimate_bytes` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:517`
- `json_escape` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:543`
- `write_manifest` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:552`
- `create_backup` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:593`
- `gtk_frontend_ready` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:670`
- `launch_gui` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:676`
- `parse_args` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:691`
- `main` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:725`

### `modules/system-user-backup.mod/user-backup-gtk.py`

- `human_size` — `modules/system-user-backup.mod/user-backup-gtk.py:67`
- `run_text` — `modules/system-user-backup.mod/user-backup-gtk.py:80`
- `BackupWindow` — `modules/system-user-backup.mod/user-backup-gtk.py:90`
- `main` — `modules/system-user-backup.mod/user-backup-gtk.py:539`

### `modules/vm-tool.mod/rtd-vm-tool`

- `rtd::bootstrap_library` — `modules/vm-tool.mod/rtd-vm-tool:144`
- `rtd::bootstrap_library::ok` — `modules/vm-tool.mod/rtd-vm-tool:176`
- `main` — `modules/vm-tool.mod/rtd-vm-tool:249`
- `vmtool::has_graphical_session` — `modules/vm-tool.mod/rtd-vm-tool:347`
- `vmtool::has_graphical_backend` — `modules/vm-tool.mod/rtd-vm-tool:353`
- `vmtool::configure_ui_mode` — `modules/vm-tool.mod/rtd-vm-tool:359`
- `vmtool::launch_gui` — `modules/vm-tool.mod/rtd-vm-tool:406`
- `launch_byobu` — `modules/vm-tool.mod/rtd-vm-tool:427`
- `vmtool::refresh_backtitle` — `modules/vm-tool.mod/rtd-vm-tool:482`
- `vmtool::settings_file` — `modules/vm-tool.mod/rtd-vm-tool:493`
- `vmtool::load_tool_settings` — `modules/vm-tool.mod/rtd-vm-tool:512`
- `vmtool::ubuntu_version_prompt_enabled` — `modules/vm-tool.mod/rtd-vm-tool:530`
- `vmtool::configure_ubuntu_version_prompt` — `modules/vm-tool.mod/rtd-vm-tool:537`
- `display_notice` — `modules/vm-tool.mod/rtd-vm-tool:581`
- `show_notice_on_fist_run` — `modules/vm-tool.mod/rtd-vm-tool:604`
- `vmtool::cleanup_after_action` — `modules/vm-tool.mod/rtd-vm-tool:650`
- `vmtool::run_server_template_action` — `modules/vm-tool.mod/rtd-vm-tool:661`
- `vmtool::run_vdi_template_action` — `modules/vm-tool.mod/rtd-vm-tool:731`
- `vmtool::run_settings_action` — `modules/vm-tool.mod/rtd-vm-tool:884`
- `vmtool::run_maintenance_action` — `modules/vm-tool.mod/rtd-vm-tool:906`
- `vmtool::run_main_action` — `modules/vm-tool.mod/rtd-vm-tool:923`
- `manage_server_vm_templates` — `modules/vm-tool.mod/rtd-vm-tool:972`
- `manage_vdi_vm_templates` — `modules/vm-tool.mod/rtd-vm-tool:1008`
- `show_settings_menu` — `modules/vm-tool.mod/rtd-vm-tool:1057`
- `show_maintenance_menu` — `modules/vm-tool.mod/rtd-vm-tool:1089`
- `vmtool::gnome_boxes_target_user` — `modules/vm-tool.mod/rtd-vm-tool:1121`
- `vmtool::gnome_boxes_target_home` — `modules/vm-tool.mod/rtd-vm-tool:1132`
- `vmtool::gnome_boxes_integration_enabled` — `modules/vm-tool.mod/rtd-vm-tool:1146`
- `vmtool::toggle_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1157`
- `vmtool::install_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1167`
- `vmtool::remove_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1263`
- `vmtool::run_cleanup_task` — `modules/vm-tool.mod/rtd-vm-tool:1320`
- `vmtool::run_qcow_cleanup` — `modules/vm-tool.mod/rtd-vm-tool:1390`
- `vmtool::run_floppy_cleanup` — `modules/vm-tool.mod/rtd-vm-tool:1402`
- `show_manage_VM_template_menu` — `modules/vm-tool.mod/rtd-vm-tool:1414`
- `vmtool::map_role_to_server_task` — `modules/vm-tool.mod/rtd-vm-tool:1448`
- `vmtool::ensure_ansible_repo` — `modules/vm-tool.mod/rtd-vm-tool:1468`
- `vmtool::build_server_role_menu` — `modules/vm-tool.mod/rtd-vm-tool:1494`
- `vmtool::prompt_cicd_options` — `modules/vm-tool.mod/rtd-vm-tool:1530`
- `vmtool::post_clone_ansible_pull` — `modules/vm-tool.mod/rtd-vm-tool:1603`
- `vmtool::wait_for_vm_stop` — `modules/vm-tool.mod/rtd-vm-tool:1626`
- `vmtool::start_stop_vm_menu` — `modules/vm-tool.mod/rtd-vm-tool:1645`
- `vmtool::show_main_menu` — `modules/vm-tool.mod/rtd-vm-tool:1745`

### `modules/vm-tool.mod/rtd-vm-tool-gtk`

- `vmtoolgtk::gui_tool` — `modules/vm-tool.mod/rtd-vm-tool-gtk:36`
- `vmtoolgtk::find_tui_script` — `modules/vm-tool.mod/rtd-vm-tool-gtk:51`
- `vmtoolgtk::show_error` — `modules/vm-tool.mod/rtd-vm-tool-gtk:72`
- `vmtoolgtk::show_info` — `modules/vm-tool.mod/rtd-vm-tool-gtk:85`
- `vmtoolgtk::log` — `modules/vm-tool.mod/rtd-vm-tool-gtk:98`
- `vmtoolgtk::with_legacy_nounset` — `modules/vm-tool.mod/rtd-vm-tool-gtk:106`
- `vmtoolgtk::prompt_yes_no` — `modules/vm-tool.mod/rtd-vm-tool-gtk:122`
- `vmtoolgtk::entry` — `modules/vm-tool.mod/rtd-vm-tool-gtk:149`
- `vmtoolgtk::show_about` — `modules/vm-tool.mod/rtd-vm-tool-gtk:174`
- `vmtoolgtk::show_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:192`
- `vmtoolgtk::find_terminal_emulator` — `modules/vm-tool.mod/rtd-vm-tool-gtk:254`
- `vmtoolgtk::terminal_candidates` — `modules/vm-tool.mod/rtd-vm-tool-gtk:266`
- `vmtoolgtk::terminal_is_usable` — `modules/vm-tool.mod/rtd-vm-tool-gtk:285`
- `vmtoolgtk::find_terminal_font` — `modules/vm-tool.mod/rtd-vm-tool-gtk:306`
- `vmtoolgtk::parse_args` — `modules/vm-tool.mod/rtd-vm-tool-gtk:335`
- `vmtoolgtk::launch_terminal_payload` — `modules/vm-tool.mod/rtd-vm-tool-gtk:368`
- `vmtoolgtk::launch_tui_action` — `modules/vm-tool.mod/rtd-vm-tool-gtk:448`
- `vmtoolgtk::start_stop_vm_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:483`
- `vmtoolgtk::select_clone_template` — `modules/vm-tool.mod/rtd-vm-tool-gtk:577`
- `vmtoolgtk::prompt_cicd_options` — `modules/vm-tool.mod/rtd-vm-tool-gtk:641`
- `vmtoolgtk::run_clone_with_progress` — `modules/vm-tool.mod/rtd-vm-tool-gtk:752`
- `vmtoolgtk::clone_server_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:841`
- `vmtoolgtk::clone_vdi_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:855`
- `vmtoolgtk::show_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:868`
- `vmtoolgtk::show_server_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:889`
- `vmtoolgtk::show_vdi_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:920`
- `vmtoolgtk::show_settings_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:965`
- `vmtoolgtk::show_maintenance_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:993`
- `vmtoolgtk::show_main_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:1024`
- `vmtoolgtk::main` — `modules/vm-tool.mod/rtd-vm-tool-gtk:1069`

### `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1`

- `Get-WinUtilCheckBoxes` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:54`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:59`
- `Get-WinUtilDarkMode` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:110`
- `Get-WinUtilInstallerProcess` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:126`
- `Install-WinUtilChoco` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:144`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:149`
- `Install-WinUtilProgramWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:174`
- `Install-WinUtilWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:202`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:207`
- `Invoke-WinUtilScript` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:270`
- `Invoke-WinUtilTweaks` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:296`
- `Remove-WinUtilAPPX` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:353`
- `Set-WinUtilDNS` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:387`
- `Set-WinUtilRegistry` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:420`
- `Set-WinUtilScheduledTask` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:460`
- `Set-WinUtilService` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:500`
- `Test-WinUtilPackageManager` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:543`
- `Update-WinUtilProgramWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:570`
- `Invoke-WPFButton` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:592`
- `Invoke-WPFControlPanel` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:642`
- `Invoke-WPFDarkMode` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:661`
- `Invoke-WPFFeatureInstall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:694`
- `Invoke-WPFFixesUpdate` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:750`
- `Invoke-WPFFormVariables` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:861`
- `Invoke-WPFImpex` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:898`
- `Invoke-WPFInstall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:935`
- `Invoke-WPFInstallUpgrade` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:987`
- `Invoke-WPFPanelAutologin` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1014`
- `Invoke-WPFPanelDISM` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1024`
- `Invoke-WPFPresets` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1037`
- `Invoke-WPFRunspace` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1068`
- `Invoke-WPFTab` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1142`
- `Invoke-WPFtweaksbutton` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1166`
- `Invoke-WPFUltimatePerformance` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1206`
- `Invoke-WPFundoall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1236`
- `Invoke-WPFUpdatesdefault` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1426`
- `Invoke-WPFUpdatesdisable` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1472`
- `Invoke-WPFUpdatessecurity` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1505`

### `modules/windows.mod/_secure_windows.ps1`

- `Import-GPOs` — `modules/windows.mod/_secure_windows.ps1:176`
- `Set-SecureConfig` — `modules/windows.mod/_secure_windows.ps1:383`

## Complete Path Catalog

Format: `path` — kind, lines for text files, bytes. This covers every tracked or unignored repository path except this generated index itself.

### `.gitignore`

- `.gitignore` — metadata, 3 lines, 34 bytes

### `AGENTS.md`

- `AGENTS.md` — documentation, 22 lines, 2188 bytes

### `LICENSE`

- `LICENSE` — metadata, 674 lines, 35149 bytes

### `LICENSE.md`

- `LICENSE.md` — documentation, 166 lines, 7652 bytes

### `README.md`

- `README.md` — documentation, 107 lines, 7422 bytes

### `core`

- `core/Media_files/rtd-bootstrap-gui-banner.png` — image, 709083 bytes
- `core/Media_files/rtd-folder.svg` — image, 22 lines, 1279 bytes
- `core/README.md` — documentation, 465 lines, 27423 bytes
- `core/_branding.info` — shell, 362 lines, 18221 bytes
- `core/_locations.info` — shell, 259 lines, 17352 bytes
- `core/_rtd_library` — shell, 38618 lines, 1828758 bytes
- `core/_rtd_recipies.info` — shell, 1357 lines, 64050 bytes
- `core/generate-repository-index.py` — python, 363 lines, 14917 bytes
- `core/image/README/1683618476060.png` — image, 80526 bytes
- `core/image/README/1683618508270.png` — image, 63582 bytes
- `core/image/README/1683622846033.png` — image, 166051 bytes
- `core/image/README/1683623896061.png` — image, 134725 bytes
- `core/image/README/1683625615788.png` — image, 110799 bytes
- `core/image/README/term-lib-help.png` — image, 83984 bytes
- `core/image/terminal.ico` — image, 71 lines, 7872 bytes
- `core/rtd-bootstrap-library.sh` — shell, 105 lines, 5286 bytes
- `core/rtd-login-setup.sh` — shell, 24 lines, 1114 bytes
- `core/rtd-oem-enable-config.sh` — shell, 63 lines, 2970 bytes
- `core/rtd-oem-linux-config.sh` — shell, 42 lines, 1762 bytes
- `core/rtd-oem-windows-setup.ps1` — powershell, 2245 lines, 97929 bytes
- `core/rtd-vm-template-finalize-linux.sh` — shell, 299 lines, 14659 bytes
- `core/rtd_install.py` — python, 749 lines, 36976 bytes
- `core/sigs/AudioBookConverter.sig` — signature, 1 lines, 56 bytes
- `core/sigs/RustDesk.sig` — signature, 1 lines, 46 bytes
- `core/sigs/Teamviewer.sig` — signature, 1 lines, 48 bytes
- `core/sigs/Ventoy.sig` — signature, 1 lines, 44 bytes
- `core/sigs/YUMI-2.0.9.4.exe.sig` — signature, 1 lines, 54 bytes
- `core/sigs/YUMI-UEFI-0.0.4.6.exe.sig` — signature, 1 lines, 59 bytes
- `core/sigs/YUMI-exFAT-1.0.1.5.exe.sig` — signature, 1 lines, 60 bytes
- `core/sigs/unetbootin.sig` — signature, 1 lines, 48 bytes
- `core/sigs/winimage.exe.sig` — signature, 1 lines, 50 bytes
- `core/software/README.md` — documentation, 141 lines, 10866 bytes
- `core/software/build.py` — python, 330 lines, 16686 bytes
- `core/software/catalog.json` — json, 2522 lines, 56817 bytes
- `core/software/handlers.sh` — shell, 650 lines, 35788 bytes
- `core/software/packages.yaml` — yaml, 225 lines, 10076 bytes
- `core/software/recipes.yaml` — yaml, 682 lines, 22322 bytes
- `core/sync-module-bootstraps.py` — python, 79 lines, 3106 bytes
- `core/tests/test_automated_kde.py` — python, 277 lines, 12999 bytes
- `core/tests/test_bundle_manager.py` — python, 494 lines, 22964 bytes
- `core/tests/test_cloud_config.py` — python, 122 lines, 5710 bytes
- `core/tests/test_compression_recipe.py` — python, 73 lines, 3555 bytes
- `core/tests/test_debian_oem.py` — python, 105 lines, 5010 bytes
- `core/tests/test_fedora_oem.py` — python, 147 lines, 7614 bytes
- `core/tests/test_gui_launch.py` — python, 206 lines, 9782 bytes
- `core/tests/test_install_media_cleanup.py` — python, 119 lines, 5161 bytes
- `core/tests/test_iso_workspace_safety.py` — python, 167 lines, 7777 bytes
- `core/tests/test_library_deprecations.py` — python, 222 lines, 12264 bytes
- `core/tests/test_library_gtk_native.py` — python, 197 lines, 8644 bytes
- `core/tests/test_library_help.py` — python, 374 lines, 16743 bytes
- `core/tests/test_library_loading.py` — python, 466 lines, 20848 bytes
- `core/tests/test_library_logging.py` — python, 122 lines, 5246 bytes
- `core/tests/test_login_setup.py` — python, 210 lines, 10061 bytes
- `core/tests/test_media_resources.py` — python, 430 lines, 21311 bytes
- `core/tests/test_media_safety.py` — python, 173 lines, 9115 bytes
- `core/tests/test_module_bootstrap.py` — python, 222 lines, 10994 bytes
- `core/tests/test_native_package_policy.py` — python, 111 lines, 4915 bytes
- `core/tests/test_oem_handoff.py` — python, 122 lines, 5692 bytes
- `core/tests/test_oem_themes.py` — python, 314 lines, 15429 bytes
- `core/tests/test_operation_results.py` — python, 243 lines, 12826 bytes
- `core/tests/test_shared_workflows.py` — python, 114 lines, 5373 bytes
- `core/tests/test_software_catalog.py` — python, 275 lines, 12875 bytes
- `core/tests/test_split_install.py` — python, 1062 lines, 58772 bytes
- `core/tests/test_support_manual.py` — python, 110 lines, 4536 bytes
- `core/tests/test_support_security.py` — python, 331 lines, 16303 bytes
- `core/tests/test_support_ui.py` — python, 326 lines, 14440 bytes
- `core/tests/test_suse_bootstrap.py` — python, 214 lines, 12383 bytes
- `core/tests/test_update_dialog_native.py` — python, 150 lines, 6655 bytes
- `core/tests/test_update_results.py` — python, 320 lines, 17426 bytes
- `core/tests/test_user_backup.py` — python, 83 lines, 4367 bytes
- `core/tests/test_user_guides.py` — python, 67 lines, 2804 bytes
- `core/tests/test_vdi_lifecycle.py` — python, 266 lines, 13412 bytes
- `core/tests/test_ventoy_appearance.py` — python, 89 lines, 4583 bytes
- `core/tests/test_workflow_routes.py` — python, 663 lines, 33177 bytes
- `core/tests/zenity_gtk_probe.c` — c, 185 lines, 7794 bytes

### `docs`

- `docs/ARCHITECTURE.md` — documentation, 126 lines, 9314 bytes
- `docs/BACKUP_AND_MEDIA.md` — documentation, 134 lines, 11518 bytes
- `docs/CATALOG_MIGRATION.tsv` — tsv, 497 lines, 22357 bytes
- `docs/CONFIGURATION_FILES.md` — documentation, 48 lines, 4927 bytes
- `docs/DEPLOYMENT.md` — documentation, 115 lines, 17005 bytes
- `docs/DESKTOP.md` — documentation, 3 lines, 685 bytes
- `docs/GETTING_STARTED.md` — documentation, 32 lines, 2247 bytes
- `docs/ICON_DESIGN.md` — documentation, 29 lines, 4146 bytes
- `docs/MAINTENANCE.md` — documentation, 83 lines, 8733 bytes
- `docs/MORE_TOOLS.md` — documentation, 71 lines, 9397 bytes
- `docs/REPOSITORY_SPLIT_INVENTORY.csv` — csv, 338 lines, 21770 bytes
- `docs/REPOSITORY_SPLIT_PLAN.md` — documentation, 163 lines, 39225 bytes
- `docs/RTD_LIBRARY_COMPATIBILITY.md` — documentation, 110 lines, 10465 bytes
- `docs/RTD_LIBRARY_REVIEW.md` — documentation, 766 lines, 79539 bytes
- `docs/RTD_LIBRARY_USAGE.csv` — csv, 419 lines, 95611 bytes
- `docs/TOOLS.md` — documentation, 107 lines, 8897 bytes
- `docs/TROUBLESHOOTING.md` — documentation, 65 lines, 6911 bytes
- `docs/USE_CASES.md` — documentation, 36 lines, 3847 bytes
- `docs/VIRTUAL_MACHINES.md` — documentation, 67 lines, 8738 bytes
- `docs/images/1680304786891.png` — image, 72880 bytes
- `docs/images/backup.png` — image, 99868 bytes
- `docs/images/iso-actions.png` — image, 23129 bytes
- `docs/images/rtd-icons.png` — image, 218317 bytes
- `docs/images/self-update.png` — image, 26328 bytes

### `media_files`

- `media_files/1682710892026.png` — image, 1274684 bytes
- `media_files/20230508_145523_image.png` — image, 365592 bytes
- `media_files/DebianLogo.png` — image, 38128 bytes
- `media_files/LinuxLogo.png` — image, 132977 bytes
- `media_files/README.md` — documentation, 3 lines, 119 bytes
- `media_files/RedHatLogo.png` — image, 41038 bytes
- `media_files/Scr-13-43-45.png` — image, 75276 bytes
- `media_files/Scr11.png` — image, 106127 bytes
- `media_files/ScrLindesk01.png` — image, 222307 bytes
- `media_files/ScrLindesk02.png` — image, 239549 bytes
- `media_files/ScrRTDTerm.png` — image, 64557 bytes
- `media_files/ScrTermOEMSetup.png` — image, 69286 bytes
- `media_files/ScrTnGCombo.png` — image, 107352 bytes
- `media_files/ScrWinWSL.png` — image, 1245301 bytes
- `media_files/SuseLogo.png` — image, 61599 bytes
- `media_files/UbuntuLogo.png` — image, 58989 bytes
- `media_files/WindowsLogo.png` — image, 155935 bytes
- `media_files/header-time.jpg` — image, 132397 bytes
- `media_files/sys.ico` — image, 2104 bytes
- `media_files/sys0.ico` — image, 199251 bytes
- `media_files/sys1.ico` — image, 34731 bytes
- `media_files/sys2.ico` — image, 122960 bytes
- `media_files/sys3.ico` — image, 83096 bytes
- `media_files/sys4.ico` — image, 20070 bytes
- `media_files/sys5.ico` — image, 129854 bytes
- `media_files/sys7.ico` — image, 87729 bytes

### `modules`

- `modules/README.md` — documentation, 38 lines, 3152 bytes
- `modules/Security-tool.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/Security-tool.mod/Media_files/Screenshot.png` — image, 61455 bytes
- `modules/Security-tool.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/Security-tool.mod/README.md` — documentation, 61 lines, 2275 bytes
- `modules/Security-tool.mod/rtd-security-tool` — shell, 280 lines, 11958 bytes
- `modules/Security-tool.mod/tools.json` — json, 11 lines, 692 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-boot.png` — image, 30502 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-desktop.png` — image, 1615140 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-gui-banner.png` — image, 718598 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-homebrew-app-install.png` — image, 2167341 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-install-progress.png` — image, 581266 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-main-window.png` — image, 402677 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-recovery-utilities.png` — image, 541701 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-sonoma-fetch.png` — image, 199407 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-sonoma-install-progress.png` — image, 303951 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-welcome.png` — image, 307474 bytes
- `modules/macos-kvm.mod/Media_files/rtd-macos-kvm-gui.svg` — image, 32 lines, 1613 bytes
- `modules/macos-kvm.mod/Media_files/terminal-rtd-mac-os.png` — image, 154801 bytes
- `modules/macos-kvm.mod/README.md` — documentation, 356 lines, 17412 bytes
- `modules/macos-kvm.mod/THIRD_PARTY.md` — documentation, 36 lines, 1205 bytes
- `modules/macos-kvm.mod/macos-kvm-gtk.py` — python, 553 lines, 22800 bytes
- `modules/macos-kvm.mod/rtd-macos-kvm` — shell, 344 lines, 15762 bytes
- `modules/macos-kvm.mod/rtd-macos-kvm-gui` — shell, 220 lines, 10697 bytes
- `modules/macos-kvm.mod/tools.json` — json, 21 lines, 1064 bytes
- `modules/minecraft-server-manager.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/minecraft-server-manager.mod/Media_files/Scr1.png` — image, 273241 bytes
- `modules/minecraft-server-manager.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/minecraft-server-manager.mod/Media_files/header.png` — image, 486099 bytes
- `modules/minecraft-server-manager.mod/Media_files/sys5.ico` — image, 129854 bytes
- `modules/minecraft-server-manager.mod/README.md` — documentation, 29 lines, 1472 bytes
- `modules/minecraft-server-manager.mod/_config.yml` — yml, 12 lines, 582 bytes
- `modules/minecraft-server-manager.mod/rtd-minecraft-server` — shell, 501 lines, 18794 bytes
- `modules/minecraft-server-manager.mod/tools.json` — json, 11 lines, 703 bytes
- `modules/nordvpn-manager.mod/LICENSE.md` — documentation, 662 lines, 34521 bytes
- `modules/nordvpn-manager.mod/Media_files/CMD.png` — image, 87578 bytes
- `modules/nordvpn-manager.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/nordvpn-manager.mod/Media_files/sys3.ico` — image, 83096 bytes
- `modules/nordvpn-manager.mod/README.md` — documentation, 27 lines, 1466 bytes
- `modules/nordvpn-manager.mod/index.md` — documentation, 20 lines, 729 bytes
- `modules/nordvpn-manager.mod/rtd-nordvpn` — shell, 290 lines, 12019 bytes
- `modules/nordvpn-manager.mod/tools.json` — json, 11 lines, 707 bytes
- `modules/oem-bundle-manager.mod/Media_files/rtd-oem-bundle-manager.svg` — image, 51 lines, 2637 bytes
- `modules/oem-bundle-manager.mod/README.md` — documentation, 80 lines, 8083 bytes
- `modules/oem-bundle-manager.mod/bundle-actions.sh` — shell, 684 lines, 26785 bytes
- `modules/oem-bundle-manager.mod/bundle_manager.py` — python, 778 lines, 34956 bytes
- `modules/oem-bundle-manager.mod/image/README/1679592243988.png` — image, 22623 bytes
- `modules/oem-bundle-manager.mod/image/README/install.png` — image, 208666 bytes
- `modules/oem-bundle-manager.mod/image/README/main.png` — image, 207900 bytes
- `modules/oem-bundle-manager.mod/image/README/oem-setup.png` — image, 181796 bytes
- `modules/oem-bundle-manager.mod/image/README/oem-terminal.png` — image, 7357 bytes
- `modules/oem-bundle-manager.mod/image/README/recipe.png` — image, 171519 bytes
- `modules/oem-bundle-manager.mod/image/README/remove.png` — image, 178093 bytes
- `modules/oem-bundle-manager.mod/image/banner.png` — image, 406373 bytes
- `modules/oem-bundle-manager.mod/image/runtime-data.png` — image, 2160521 bytes
- `modules/oem-bundle-manager.mod/image/sideimage.png` — image, 161263 bytes
- `modules/oem-bundle-manager.mod/image/software.ico` — image, 94697 bytes
- `modules/oem-bundle-manager.mod/recipe_catalog.py` — python, 328 lines, 13705 bytes
- `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager` — shell, 444 lines, 20385 bytes
- `modules/oem-bundle-manager.mod/rtd-software` — file, 143 lines, 6970 bytes
- `modules/oem-bundle-manager.mod/tools.json` — json, 22 lines, 1153 bytes
- `modules/oem-system-admin.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/oem-system-admin.mod/README.md` — documentation, 45 lines, 2729 bytes
- `modules/oem-system-admin.mod/rtd-7z-all-files-here` — shell, 192 lines, 9243 bytes
- `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here` — shell, 193 lines, 9297 bytes
- `modules/oem-system-admin.mod/rtd-7z-encrypt-this` — shell, 195 lines, 9330 bytes
- `modules/oem-system-admin.mod/rtd-7z-this` — shell, 195 lines, 9227 bytes
- `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem` — shell, 212 lines, 10613 bytes
- `modules/oem-system-admin.mod/rtd-burniso` — shell, 196 lines, 8875 bytes
- `modules/oem-system-admin.mod/rtd-clear-zombie` — shell, 184 lines, 8563 bytes
- `modules/oem-system-admin.mod/rtd-clear_iptables` — shell, 185 lines, 8536 bytes
- `modules/oem-system-admin.mod/rtd-deb-cleanup` — shell, 250 lines, 11764 bytes
- `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs` — shell, 186 lines, 8532 bytes
- `modules/oem-system-admin.mod/rtd-get-Windows-product-key` — shell, 162 lines, 7671 bytes
- `modules/oem-system-admin.mod/rtd-internet-location` — shell, 183 lines, 8668 bytes
- `modules/oem-system-admin.mod/rtd-join-avi` — shell, 198 lines, 9010 bytes
- `modules/oem-system-admin.mod/rtd-make-bootable-cd` — shell, 358 lines, 15680 bytes
- `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive` — shell, 170 lines, 8286 bytes
- `modules/oem-system-admin.mod/rtd-make-swap` — shell, 172 lines, 8249 bytes
- `modules/oem-system-admin.mod/rtd-malware-scan` — shell, 179 lines, 8296 bytes
- `modules/oem-system-admin.mod/rtd-malware-scan-HOME` — shell, 425 lines, 16477 bytes
- `modules/oem-system-admin.mod/rtd-mv` — shell, 289 lines, 12333 bytes
- `modules/oem-system-admin.mod/rtd-netuse` — shell, 660 lines, 25803 bytes
- `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover` — shell, 202 lines, 9498 bytes
- `modules/oem-system-admin.mod/rtd-on-notify-wait` — shell, 195 lines, 9543 bytes
- `modules/oem-system-admin.mod/rtd-organize-everything` — shell, 166 lines, 6780 bytes
- `modules/oem-system-admin.mod/rtd-ppa-checker` — shell, 172 lines, 8090 bytes
- `modules/oem-system-admin.mod/rtd-restart-sound` — shell, 169 lines, 8146 bytes
- `modules/oem-system-admin.mod/rtd-ssh-connection-list-local` — shell, 282 lines, 11732 bytes
- `modules/oem-system-admin.mod/rtd-unrar-all` — shell, 182 lines, 8354 bytes
- `modules/oem-system-admin.mod/tools.json` — shell, 37 lines, 1564 bytes
- `modules/oem-system-update.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot0.png` — image, 34722 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot1.png` — image, 140870 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot2.png` — image, 80243 bytes
- `modules/oem-system-update.mod/README.md` — documentation, 37 lines, 1902 bytes
- `modules/oem-system-update.mod/rtd-self-update` — shell, 96 lines, 4123 bytes
- `modules/oem-system-update.mod/rtd-update-system` — shell, 630 lines, 26966 bytes
- `modules/oem-system-update.mod/tools.json` — json, 12 lines, 795 bytes
- `modules/oem-ventoy.mod/Media_files/ScrRTDVtGui.png` — image, 90350 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-commercial.png` — image, 94671 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-oem.png` — image, 102002 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-oss.png` — image, 99409 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-tools.png` — image, 95197 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot.png` — image, 91725 bytes
- `modules/oem-ventoy.mod/Media_files/rtd-ventoy-background-1024x768.png` — image, 82532 bytes
- `modules/oem-ventoy.mod/Media_files/rtd-ventoy-usb.svg` — image, 24 lines, 1296 bytes
- `modules/oem-ventoy.mod/README.md` — documentation, 83 lines, 4448 bytes
- `modules/oem-ventoy.mod/USAGE.md` — documentation, 129 lines, 5370 bytes
- `modules/oem-ventoy.mod/rtd-ventoy-usb` — shell, 712 lines, 30619 bytes
- `modules/oem-ventoy.mod/tools.json` — json, 22 lines, 1095 bytes
- `modules/oem-ventoy.mod/ventoy-usb-gtk.py` — python, 831 lines, 38076 bytes
- `modules/rtd-ai-chat.mod/README.md` — documentation, 54 lines, 1986 bytes
- `modules/rtd-ai-chat.mod/chatgpt.sh` — shell, 505 lines, 21765 bytes
- `modules/rtd-ai-chat.mod/rtd-ai-chat` — shell, 435 lines, 18825 bytes
- `modules/rtd-ai-chat.mod/tools.json` — json, 11 lines, 723 bytes
- `modules/rtd-check-sec.mod/README.md` — documentation, 45 lines, 1267 bytes
- `modules/rtd-check-sec.mod/rtd-check-sec` — shell, 927 lines, 38980 bytes
- `modules/rtd-check-sec.mod/tools.json` — json, 11 lines, 685 bytes
- `modules/rtd-vpn-router.mod/LICENSE.md` — documentation, 675 lines, 35142 bytes
- `modules/rtd-vpn-router.mod/Media_files/Scr1.png` — image, 271556 bytes
- `modules/rtd-vpn-router.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/rtd-vpn-router.mod/README.md` — documentation, 69 lines, 4055 bytes
- `modules/rtd-vpn-router.mod/rtd-start-vpn-router` — shell, 941 lines, 37591 bytes
- `modules/rtd-vpn-router.mod/tools.json` — json, 11 lines, 713 bytes
- `modules/setup-whonix.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/setup-whonix.mod/Media_files/Screenshot.png` — image, 163443 bytes
- `modules/setup-whonix.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/setup-whonix.mod/README.md` — documentation, 83 lines, 4079 bytes
- `modules/setup-whonix.mod/rtd-setup-whonix.sh` — shell, 268 lines, 12213 bytes
- `modules/setup-whonix.mod/tools.json` — shell, 11 lines, 729 bytes
- `modules/simple-support-tool.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/simple-support-tool.mod/Media_files/0-amalgam.png` — image, 199126 bytes
- `modules/simple-support-tool.mod/Media_files/0-startup.png` — image, 45570 bytes
- `modules/simple-support-tool.mod/Media_files/1-main_menu.png` — image, 67404 bytes
- `modules/simple-support-tool.mod/Media_files/10.png` — image, 11517 bytes
- `modules/simple-support-tool.mod/Media_files/11.png` — image, 62934 bytes
- `modules/simple-support-tool.mod/Media_files/2-notice.png` — image, 62344 bytes
- `modules/simple-support-tool.mod/Media_files/3-info.png` — image, 61683 bytes
- `modules/simple-support-tool.mod/Media_files/4-softw.png` — image, 84789 bytes
- `modules/simple-support-tool.mod/Media_files/5-vm.png` — image, 42647 bytes
- `modules/simple-support-tool.mod/Media_files/5-vm2.png` — image, 38184 bytes
- `modules/simple-support-tool.mod/Media_files/5-vm3.png` — image, 46084 bytes
- `modules/simple-support-tool.mod/Media_files/5-vm4.png` — image, 60047 bytes
- `modules/simple-support-tool.mod/Media_files/6-pass.png` — image, 39516 bytes
- `modules/simple-support-tool.mod/Media_files/7-pass.png` — image, 29476 bytes
- `modules/simple-support-tool.mod/Media_files/8-pass.png` — image, 39804 bytes
- `modules/simple-support-tool.mod/Media_files/9-iso.png` — image, 60747 bytes
- `modules/simple-support-tool.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/simple-support-tool.mod/Media_files/dialog.png` — image, 45740 bytes
- `modules/simple-support-tool.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/simple-support-tool.mod/Media_files/services.png` — image, 102580 bytes
- `modules/simple-support-tool.mod/Media_files/sys2.ico` — image, 122960 bytes
- `modules/simple-support-tool.mod/README.md` — documentation, 247 lines, 13348 bytes
- `modules/simple-support-tool.mod/doc/manual.txt` — documentation, 1062 lines, 39799 bytes
- `modules/simple-support-tool.mod/rtd-simple-support-tool` — shell, 1515 lines, 73064 bytes
- `modules/simple-support-tool.mod/rtd_support_security.py` — python, 865 lines, 39836 bytes
- `modules/simple-support-tool.mod/support_menu.py` — python, 826 lines, 36930 bytes
- `modules/simple-support-tool.mod/tools.json` — json, 11 lines, 748 bytes
- `modules/system-user-backup.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/system-user-backup.mod/Media_files/Screenshot-main.png` — image, 102056 bytes
- `modules/system-user-backup.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/system-user-backup.mod/Media_files/rtd-oem-backup-linux-config.svg` — image, 24 lines, 1386 bytes
- `modules/system-user-backup.mod/Media_files/sys0.ico` — image, 199251 bytes
- `modules/system-user-backup.mod/README.md` — documentation, 145 lines, 5339 bytes
- `modules/system-user-backup.mod/rtd-oem-backup-linux-config` — shell, 753 lines, 33705 bytes
- `modules/system-user-backup.mod/tools.json` — json, 23 lines, 1269 bytes
- `modules/system-user-backup.mod/user-backup-gtk.py` — python, 547 lines, 23311 bytes
- `modules/vm-tool.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/vm-tool.mod/Media_files/Screenshot From 2026-05-22 23-02-54.png` — image, 44563 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Fedora_VDI.png` — image, 1794178 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Fedora_VDI_KDE.png` — image, 1395051 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Ubuntu_VDI.png` — image, 1007668 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Windows11_VDI.png` — image, 905506 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_rtd-vm-tool-gtk.png` — image, 65647 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_rtd-vm-tool.png` — image, 52288 bytes
- `modules/vm-tool.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/vm-tool.mod/Media_files/rtd-vm-tool.svg` — image, 31 lines, 1697 bytes
- `modules/vm-tool.mod/README.md` — documentation, 85 lines, 3476 bytes
- `modules/vm-tool.mod/rtd-vm-tool` — shell, 1801 lines, 80382 bytes
- `modules/vm-tool.mod/rtd-vm-tool-gtk` — shell, 1146 lines, 51421 bytes
- `modules/vm-tool.mod/tools.json` — json, 23 lines, 1121 bytes
- `modules/windows.mod/Media_files/Screenshot-Initial-install.png` — image, 106127 bytes
- `modules/windows.mod/Media_files/Screenshot-tweaks.png` — image, 225307 bytes
- `modules/windows.mod/README.md` — documentation, 80 lines, 3766 bytes
- `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1` — powershell, 3960 lines, 159597 bytes
- `modules/windows.mod/_KMS.zip` — archive, 49411 bytes
- `modules/windows.mod/_secure_windows.ps1` — powershell, 3087 lines, 250271 bytes
