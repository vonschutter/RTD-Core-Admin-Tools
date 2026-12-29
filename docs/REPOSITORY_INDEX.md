# RTD-Core-Admin-Tools Repository Index

This generated catalog is the routing layer for repository work. Search it first, then open only the listed source files and symbols needed for the task.

Snapshot: commit `f0eadb7` with working-tree changes; 313 indexed paths; 1348 extracted code symbols. `docs/REPOSITORY_INDEX.md` excludes itself from counts.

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
| `core` | 72 | Shared implementation, OEM flows, metadata, signatures, and core media. |
| `docs` | 23 | Getting-started, tool-reference, use-case, and generated repository documentation. |
| `media_files` | 26 | Repository-wide screenshots and branding assets. |
| `modules` | 187 | User-facing tools, compatibility commands, and module-local assets/docs. |

### File kinds

archive: 1, c: 1, csv: 2, documentation: 53, file: 1, image: 121, json: 15, metadata: 2, powershell: 3, python: 44, shell: 57, signature: 9, tsv: 1, yaml: 2, yml: 1

## Core Sources

| Source | Lines | Symbols | Purpose |
| --- | ---: | ---: | --- |
| [`core/_rtd_library`](../core/_rtd_library) | 36763 | 519 | Shared Bash API: platform, package, desktop, security, media, and VM functions. |
| [`core/_rtd_recipies.info`](../core/_rtd_recipies.info) | 1306 | 43 | Generated compatibility API for standalone and OEM Bash callers. |
| [`core/_locations.info`](../core/_locations.info) | 267 | 0 | Locations and upstream defaults. |
| [`core/_branding.info`](../core/_branding.info) | 373 | 0 | Shared product names, paths, URLs, and presentation defaults. |
| [`core/rtd_install.py`](../core/rtd_install.py) | 526 | 16 | Compose component plans, register public entries and recover transactions. |
| [`core/generate-repository-index.py`](../core/generate-repository-index.py) | 327 | 9 | Checkout only: regenerate this index. |
| [`core/sync-module-bootstraps.py`](../core/sync-module-bootstraps.py) | 60 | 3 | Checkout only: synchronize standalone launchers. |
| [`core/software/build.py`](../core/software/build.py) | 268 | 9 | Checkout only: compile and verify the software catalog. |
| [`core/rtd-login-setup.sh`](../core/rtd-login-setup.sh) | 22 | 0 | Install and repair RTD login greetings and local-only X11 startup. |
| [`core/rtd-oem-enable-config.sh`](../core/rtd-oem-enable-config.sh) | 63 | 0 | Register and configure RTD during automated Linux installs. |
| [`core/rtd-oem-linux-config.sh`](../core/rtd-oem-linux-config.sh) | 42 | 0 | Linux OEM workstation/server/VM configuration entry point. |
| [`core/rtd-vm-template-finalize-linux.sh`](../core/rtd-vm-template-finalize-linux.sh) | 283 | 12 | Install default bundles and reseal Linux VM templates. |
| [`core/rtd-oem-windows-setup.ps1`](../core/rtd-oem-windows-setup.ps1) | 2148 | 60 | Windows OEM setup and KVM guest integration. |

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

- `display_gui` — `core/_rtd_library:688`
- `dialog::clear_screen` — `core/_rtd_library:713`
- `dialog::ensure_menu_command` — `core/_rtd_library:755`
- `dialog::run` — `core/_rtd_library:792`
- `dialog` — `core/_rtd_library:803`
- `whiptail` — `core/_rtd_library:838`
- `dialog::configured` — `core/_rtd_library:844`
- `dialog::check_menu_availability` — `core/_rtd_library:859`
- `rtd_ui::backend` — `core/_rtd_library:896`
- `rtd_ui::message` — `core/_rtd_library:945`
- `rtd_ui::text_file` — `core/_rtd_library:992`
- `rtd_ui::yes_no` — `core/_rtd_library:1044`
- `rtd_ui::form` — `core/_rtd_library:1091`
- `rtd_ui::input` — `core/_rtd_library:1186`
- `rtd_ui::menu` — `core/_rtd_library:1238`
- `rtd_ui::checklist` — `core/_rtd_library:1318`
- `dialog::display_cmd_output` — `core/_rtd_library:1395`
- `dialog::copy_file_progress` — `core/_rtd_library:1423`
- `dialog::copy_with_progress` — `core/_rtd_library:1570`
- `dialog::display_notice` — `core/_rtd_library:1610`
- `dialog::display_error` — `core/_rtd_library:1643`
- `dialog::display_summary_message` — `core/_rtd_library:1676`
- `dialog::display_result` — `core/_rtd_library:1721`
- `dialog::prompt_yes_no` — `core/_rtd_library:1760`
- `yad::display_cmd_output` — `core/_rtd_library:1837`
- `yad::display_progressbar_pulsating` — `core/_rtd_library:1889`
- `zenity::display_info` — `core/_rtd_library:1932`
- `yad::display_info` — `core/_rtd_library:1966`
- `zenity::display_url` — `core/_rtd_library:2000`
- `yad::display_url` — `core/_rtd_library:2037`
- `zenity::display_file` — `core/_rtd_library:2075`
- `yad::display_file` — `core/_rtd_library:2111`
- `term::animate_while_command` — `core/_rtd_library:2146`
- `term::configure_tty_console_font` — `core/_rtd_library:2204`
- `term::configure_tty_console_font::usage` — `core/_rtd_library:2254`
- `term::configure_tty_console_font::find_font` — `core/_rtd_library:2328`
- `term::start_animation` — `core/_rtd_library:2479`
- `term::stop_animation` — `core/_rtd_library:2538`
- `term::task_exec_list_output` — `core/_rtd_library:2565`
- `term::err_no_menu_system_found` — `core/_rtd_library:2621`
- `network::check_inet_access` — `core/_rtd_library:2702`
- `network::get_oem_test_ips` — `core/_rtd_library:2770`
- `network::whats_my_ipinfo` — `core/_rtd_library:2785`
- `network::whats_my_external_ip` — `core/_rtd_library:2876`
- `network::rsync_upload` — `core/_rtd_library:2942`
- `network::rsync_download` — `core/_rtd_library:3066`
- `dependency::command_exists` — `core/_rtd_library:3239`
- `sudo` — `core/_rtd_library:3333`
- `system::package_candidates_for_command` — `core/_rtd_library:3374`
- `dependency::current_desktop` — `core/_rtd_library:3413`
- `dependency::desktop` — `core/_rtd_library:3484`
- `desktop::apply_user_tweaks` — `core/_rtd_library:3570`
- `dependency::os_linux` — `core/_rtd_library:3673`
- `dependency::find_local` — `core/_rtd_library:3746`
- `dependency::source_file` — `core/_rtd_library:3786`
- `dependency::search_local` — `core/_rtd_library:3801`
- `dependency::file` — `core/_rtd_library:3810`
- `dialog::build_backtitle` — `core/_rtd_library:3858`
- `dependency::check_hardware_virtualization_support` — `core/_rtd_library:3883`
- `check_hardware_virtualization_support::_log_status` — `core/_rtd_library:3920`
- `check_hardware_virtualization_support::_log_error` — `core/_rtd_library:3928`
- `dependency::check_if_running_in_vm` — `core/_rtd_library:3996`
- `check_if_running_in_vm::_log_status` — `core/_rtd_library:4034`
- `check_if_running_in_vm::_log_error` — `core/_rtd_library:4042`
- `dependency::virtualization` — `core/_rtd_library:4081`
- `dependency::virtualization_log_status` — `core/_rtd_library:4121`
- `dependency::virtualization_log_error` — `core/_rtd_library:4129`
- `dependency::virtualization::_record_failure` — `core/_rtd_library:4142`
- `dependency::virtualization::_unit_exists` — `core/_rtd_library:4150`
- `dependency::virtualization::_enable_unit` — `core/_rtd_library:4154`
- `oem::task::iso::create_workspace` — `core/_rtd_library:4398`
- `oem::task::iso::cleanup_workspace` — `core/_rtd_library:4411`
- `system::prepare_environment_for_iso_creation` — `core/_rtd_library:4425`
- `oem::task::iso::fetch_url` — `core/_rtd_library:4642`
- `oem::task::iso::sanitize_label` — `core/_rtd_library:4667`
- `oem::task::iso::sanitize_volume_id` — `core/_rtd_library:4687`
- `oem::task::iso::format_output_name` — `core/_rtd_library:4709`
- `oem::task::iso::find_cached_iso` — `core/_rtd_library:4735`
- `oem::task::iso::escape_ere` — `core/_rtd_library:4777`
- `oem::task::iso::prepare_keyring` — `core/_rtd_library:4793`
- `oem::task::iso::update_md5sum_entries` — `core/_rtd_library:4844`
- `oem::task::iso::collect_boot_cfg_paths` — `core/_rtd_library:4875`
- `oem::task::iso::inject_preseed_boot_params` — `core/_rtd_library:4922`
- `oem::task::iso::tweak_autoinstall_menu_labels` — `core/_rtd_library:5048`
- `oem::task::iso::inject_initrd` — `core/_rtd_library:5109`
- `oem::task::iso::rebuild_initrd_simple` — `core/_rtd_library:5841`
- `oem::task::iso::force_ubiquity_preseed` — `core/_rtd_library:6114`
- `oem::task::iso::download_url` — `core/_rtd_library:6183`
- `oem::task::iso::resolve_ubuntu_iso` — `core/_rtd_library:6222`
- `oem::task::iso::verify_ubuntu_iso` — `core/_rtd_library:6405`
- `oem::task::iso::resolve_debian_iso` — `core/_rtd_library:6477`
- `oem::task::iso::verify_debian_iso` — `core/_rtd_library:6665`
- `oem::task::iso::resolve_debian_netinst` — `core/_rtd_library:6737`
- `oem::task::iso::extract_iso` — `core/_rtd_library:6754`
- `oem::task::iso::_extract_iso_into_owned_directory` — `core/_rtd_library:6780`
- `oem::task::iso::extract_efi_boot_image` — `core/_rtd_library:6949`
- `oem::task::iso::detect_boot_args` — `core/_rtd_library:7038`
- `oem::task::iso::repack_iso` — `core/_rtd_library:7158`
- `oem::task::iso::post_build_menu` — `core/_rtd_library:7317`
- `oem::task::iso::ensure_grub_splash_fallback` — `core/_rtd_library:7394`
- `oem::task::debian::tweak_boot_cfg` — `core/_rtd_library:7427`
- `oem::task::debian::inject_initrd` — `core/_rtd_library:7465`
- `oem::task::ubuntu::inject_cloud_config` — `core/_rtd_library:7483`
- `oem::task::auto_install_iso_debian` — `core/_rtd_library:7574`
- `oem::task::auto_install_iso_ubuntu` — `core/_rtd_library:7673`
- `oem::task::auto_install_iso_zorin` — `core/_rtd_library:7881`
- `oem::task::auto_install_iso_windows` — `core/_rtd_library:8092`
- `system::download_and_manipulate_iso_debian` — `core/_rtd_library:8302`
- `system::create_iso_image_debian` — `core/_rtd_library:8308`
- `system::detect_session` — `core/_rtd_library:8436`
- `system::laptop_detect` — `core/_rtd_library:8476`
- `system::laptop_detect::_log` — `core/_rtd_library:8546`
- `system::preseed_to_ubuntu_ks_cfg` — `core/_rtd_library:8691`
- `system::make_preseed_cfg` — `core/_rtd_library:8722`
- `system::generate_cloudconfig` — `core/_rtd_library:8831`
- `system::generate_ks_cfg_file` — `core/_rtd_library:9011`
- `system::generate_autoyast_file` — `core/_rtd_library:9189`
- `system::install_missing_commands` — `core/_rtd_library:9298`
- `system::keyboard_set_layout` — `core/_rtd_library:9477`
- `system::check_file_limits` — `core/_rtd_library:9649`
- `system::check_file_limits::spinner` — `core/_rtd_library:9690`
- `system::distribution_type` — `core/_rtd_library:9748`
- `system::check_required_variables` — `core/_rtd_library:9909`
- `system::find_vm_bridge_gemini` — `core/_rtd_library:9975`
- `system::find_vm_bridge` — `core/_rtd_library:9982`
- `system::restart_sound` — `core/_rtd_library:10078`
- `system::remove_old_kernel` — `core/_rtd_library:10112`
- `system::oem_autounlock_disk` — `core/_rtd_library:10175`
- `system::get_Windows_Product_Key` — `core/_rtd_library:10241`
- `system::wait_for_internet_availability` — `core/_rtd_library:10258`
- `system::io_on_notify_wait` — `core/_rtd_library:10352`
- `system::display_spinner` — `core/_rtd_library:10396`
- `_spinner` — `core/_rtd_library:10408`
- `_start_spinner` — `core/_rtd_library:10461`
- `_stop_spinner` — `core/_rtd_library:10469`
- `system::add_or_remove_login_script` — `core/_rtd_library:10484`
- `_create_autostart_file` — `core/_rtd_library:10525`
- `_remove_autostart_file` — `core/_rtd_library:10571`
- `util::validate_heredoc_tabs_only` — `core/_rtd_library:10605`
- `system::update_config` — `core/_rtd_library:10665`
- `system::read_config` — `core/_rtd_library:10710`
- `system::generate_report_disk_space_used_by_directory` — `core/_rtd_library:10743`
- `system::toggle_oem_auto_login` — `core/_rtd_library:10784`
- `__toggle_dm_autologin` — `core/_rtd_library:10836`
- `rtd_login::system_greeting` — `core/_rtd_library:10959`
- `rtd_login::greeting` — `core/_rtd_library:10970`
- `rtd_login::install_motd` — `core/_rtd_library:10979`
- `rtd_login::configure_xhost` — `core/_rtd_library:11044`
- `system::configure_local_xhost` — `core/_rtd_library:11067`
- `system::set_oem_elevated_privilege_gui` — `core/_rtd_library:11084`
- `system::preserve_graphical_session_environment` — `core/_rtd_library:11204`
- `system::toggle_oem_auto_elevated_privilege` — `core/_rtd_library:11289`
- `system::make_system_recovery_partition` — `core/_rtd_library:11406`
- `system::run_command_in_gnome_user_session` — `core/_rtd_library:11472`
- `system::rtd_oem_reseal::_virtualization_context` — `core/_rtd_library:11514`
- `system::rtd_oem_reseal::_install_guest_additions` — `core/_rtd_library:11540`
- `system::rtd_oem_reseal::_prepare_ubuntu_graphical` — `core/_rtd_library:11659`
- `system::rtd_oem_reseal::_prepare_gdm_first_user` — `core/_rtd_library:11730`
- `system::rtd_oem_reseal::_prepare_ubuntu_like` — `core/_rtd_library:11848`
- `system::rtd_oem_reseal::_prepare_debian` — `core/_rtd_library:11862`
- `system::rtd_oem_reseal::_prepare_fedora` — `core/_rtd_library:11913`
- `system::rtd_oem_reseal::_complete_gdm_first_user` — `core/_rtd_library:11948`
- `system::rtd_oem_reseal::_prepare_suse` — `core/_rtd_library:11957`
- `system::rtd_oem_reseal::_finalize_shutdown` — `core/_rtd_library:12049`
- `system::rtd_oem_reseal` — `core/_rtd_library:12109`
- `system::create_swapfile` — `core/_rtd_library:12182`
- `system::create_swapfile::usage_mesage` — `core/_rtd_library:12216`
- `system::tune_system_power_profile` — `core/_rtd_library:12274`
- `system::rtd_oem_find_live_release` — `core/_rtd_library:12332`
- `system::validate_parameters` — `core/_rtd_library:12442`
- `system::optimize_harddrive` — `core/_rtd_library:12484`
- `_set_scheduler` — `core/_rtd_library:12497`
- `system::optimize_startup` — `core/_rtd_library:12565`
- `system::cleanup_and_finish` — `core/_rtd_library:12591`
- `github::clone_repo_user` — `core/_rtd_library:12639`
- `github::list_all_user_repositories` — `core/_rtd_library:12663`
- `oem::rtd_reset_default_environment_config` — `core/_rtd_library:12688`
- `oem::distro_release_upgrade` — `core/_rtd_library:12780`
- `oem::remove_non_western_latin_fonts` — `core/_rtd_library:12930`
- `rtd_oem_enable::run` — `core/_rtd_library:12961`
- `rtd_oem_enable::json_escape` — `core/_rtd_library:13055`
- `rtd_oem_enable::template_workflow_supported` — `core/_rtd_library:13065`
- `rtd_oem_enable::write_template_workflow_config` — `core/_rtd_library:13082`
- `rtd_oem_enable::wisdom_quotes_setup` — `core/_rtd_library:13106`
- `rtd_oem_enable::configure_motd` — `core/_rtd_library:13132`
- `rtd_oem_enable::tty_login_banner` — `core/_rtd_library:13138`
- `oem::complete_setup` — `core/_rtd_library:13166`
- `oem::linux_config` — `core/_rtd_library:13218`
- `oem::first_login_bundle_manager` — `core/_rtd_library:13254`
- `oem::deploy_themes` — `core/_rtd_library:13298`
- `oem::register_all_tools` — `core/_rtd_library:13310`
- `oem::rtd_tools_make_launchers` — `core/_rtd_library:13317`
- `oem::rtd_tools_make_launchers_from_locations` — `core/_rtd_library:13321`
- `oem::create_single_launcher` — `core/_rtd_library:13325`
- `oem::check_boot_splash_screen_enable` — `core/_rtd_library:13330`
- `oem::setup_brand_splash_screen` — `core/_rtd_library:13353`
- `gnome::set_tilix_ui_tweaks_for_user` — `core/_rtd_library:13533`
- `gnome::set_power_configuraton_for_user` — `core/_rtd_library:13689`
- `gnome::set_better_font_smoothing_for_user` — `core/_rtd_library:13719`
- `gnome::set_better_usability_for_user` — `core/_rtd_library:13739`
- `gnome::configure_dash_to_dock` — `core/_rtd_library:13760`
- `gnome::configure_dash_to_panel` — `core/_rtd_library:13796`
- `gnome::configure_nautilus` — `core/_rtd_library:13854`
- `gnome::_merge_folder_ids` — `core/_rtd_library:13875`
- `gnome::_ensure_rtd_folder` — `core/_rtd_library:13896`
- `gnome::register_app_folder` — `core/_rtd_library:13906`
- `gnome::_refresh_folder_icons` — `core/_rtd_library:13945`
- `gnome::_restore_grid` — `core/_rtd_library:13979`
- `desktop::refresh_launchers` — `core/_rtd_library:14003`
- `gnome::organize_overlay_menu` — `core/_rtd_library:14033`
- `gnome::_apply_gtk4_theme` — `core/_rtd_library:14080`
- `gnome::_reset_ui_theme_settings` — `core/_rtd_library:14108`
- `gnome::ensure_window_buttons_visible` — `core/_rtd_library:14135`
- `gnome::_reload_shell_theme` — `core/_rtd_library:14152`
- `gnome::set_ui_common_tweaks_for_user` — `core/_rtd_library:14171`
- `gnome::_apply_terminal_preferences` — `core/_rtd_library:14186`
- `gnome::set_ui_tweaks_for_user` — `core/_rtd_library:14249`
- `gnome::set_basic_extensions_enabled` — `core/_rtd_library:14278`
- `gnome::set_startup_sound` — `core/_rtd_library:14391`
- `desktop::enable_firefox_pip_global` — `core/_rtd_library:14665`
- `gnome::set_ui_tweak_no_media_error` — `core/_rtd_library:14773`
- `gnome::set_ui_mac_tweaks_for_user` — `core/_rtd_library:14803`
- `gnome::set_ui_win10_tweaks_for_user` — `core/_rtd_library:14890`
- `gnome::set_ui_corporate_crisp_tweaks_for_user` — `core/_rtd_library:14976`
- `gnome::set_ui_moca_tweaks_for_user` — `core/_rtd_library:15066`
- `oem::register_wallpapers_for_gnome` — `core/_rtd_library:15133`
- `rtd_oem_turn_on_gui_network_management` — `core/_rtd_library:15189`
- `system::_enable_service` — `core/_rtd_library:15211`
- `system::ensure_directory_exists` — `core/_rtd_library:15264`
- `system::_disable_service` — `core/_rtd_library:15283`
- `system::prepare_ubuntu_desktop_networking` — `core/_rtd_library:15394`
- `system::_turn_on_gui_network_management` — `core/_rtd_library:15464`
- `add_gnome3_favorite_app` — `core/_rtd_library:15579`
- `kde::set_wallpaper` — `core/_rtd_library:15605`
- `kde::_kwriteconfig_cmd` — `core/_rtd_library:15674`
- `kde::_list_desktop_themes` — `core/_rtd_library:15692`
- `kde::_desktop_theme_exists` — `core/_rtd_library:15708`
- `kde::_default_desktop_theme` — `core/_rtd_library:15722`
- `kde::_plasma_version_major` — `core/_rtd_library:15745`
- `kde::_reload_shell` — `core/_rtd_library:15761`
- `kde::set_global_look_and_feel` — `core/_rtd_library:15802`
- `kde::set_font_preferences` — `core/_rtd_library:15844`
- `kde::set_color_scheme` — `core/_rtd_library:15872`
- `kde::set_icon_theme` — `core/_rtd_library:15922`
- `kde::set_cursor_theme` — `core/_rtd_library:15971`
- `kde::set_layout_panel` — `core/_rtd_library:16027`
- `kde::tune_fonts_antialias` — `core/_rtd_library:16073`
- `kde::apply_window_rules` — `core/_rtd_library:16111`
- `kde::set_startup_apps` — `core/_rtd_library:16177`
- `media::_block_ancestry` — `core/_rtd_library:16233`
- `media::_path_ancestry` — `core/_rtd_library:16252`
- `media::validate_disk` — `core/_rtd_library:16277`
- `media::exclude_source_disk` — `core/_rtd_library:16320`
- `media::validate_iso_target` — `core/_rtd_library:16333`
- `media::write_iso` — `core/_rtd_library:16348`
- `create_physical_media_from_iso` — `core/_rtd_library:16374`
- `util::add_iso_to_ventoy` — `core/_rtd_library:16402`
- `util::add_iso_to_ventoy::build_device_list` — `core/_rtd_library:16432`
- `oem::ventoy::resolve_latest_version` — `core/_rtd_library:16536`
- `oem::ventoy::download` — `core/_rtd_library:16592`
- `oem::ventoy::select_usb_device` — `core/_rtd_library:16700`
- `oem::ventoy::select_usb_device::build_list` — `core/_rtd_library:16734`
- `oem::ventoy::wipe_device` — `core/_rtd_library:16837`
- `oem::ventoy::unmount_device_partitions` — `core/_rtd_library:16872`
- `oem::ventoy::refresh_device_partitions` — `core/_rtd_library:16894`
- `oem::ventoy::create_usb` — `core/_rtd_library:16932`
- `oem::ventoy::detect_data_partition` — `core/_rtd_library:17095`
- `oem::ventoy::create_ext4_data_partition` — `core/_rtd_library:17179`
- `oem::ventoy::install_legacy_bios_fallback` — `core/_rtd_library:17223`
- `oem::ventoy::prepare_folders` — `core/_rtd_library:17281`
- `oem::ventoy::classify_iso` — `core/_rtd_library:17313`
- `oem::ventoy::copy_isos` — `core/_rtd_library:17344`
- `oem::ventoy::write_partition_title` — `core/_rtd_library:17494`
- `oem::ventoy::find_rtd_theme_background` — `core/_rtd_library:17533`
- `oem::ventoy::install_rtd_theme_assets` — `core/_rtd_library:17552`
- `oem::ventoy::write_menu_theme` — `core/_rtd_library:17589`
- `oem::ventoy::write_control_config` — `core/_rtd_library:17690`
- `oem::ventoy::brand_media` — `core/_rtd_library:17740`
- `oem::ventoy::setup_usb` — `core/_rtd_library:17767`
- `_rtd_ventoy_cleanup` — `core/_rtd_library:17798`
- `rtd_oem_ubuntu_auto_install_iso_builder` — `core/_rtd_library:17945`
- `system::process_vm_opt_args` — `core/_rtd_library:17951`
- `system::find_download_ubuntu_iso` — `core/_rtd_library:18017`
- `system::create_physical_media_from_ubuntu_iso` — `core/_rtd_library:18065`
- `cleanup` — `core/_rtd_library:18089`
- `log` — `core/_rtd_library:18097`
- `die` — `core/_rtd_library:18101`
- `usage` — `core/_rtd_library:18111`
- `tool::_compress_7z_items` — `core/_rtd_library:18300`
- `tool::_compress_7z_item_should_store` — `core/_rtd_library:18415`
- `tool::_format_elapsed_time` — `core/_rtd_library:18447`
- `tool::_compress_selected_items` — `core/_rtd_library:18476`
- `tool::compress_all_items_here` — `core/_rtd_library:18521`
- `tool::compress_provided_items` — `core/_rtd_library:18586`
- `tool::recompress_all_items_in_folder` — `core/_rtd_library:18630`
- `tool::recompress_provided_items` — `core/_rtd_library:18709`
- `tool::up_2_date` — `core/_rtd_library:18775`
- `tool::test_iso_boot_media` — `core/_rtd_library:18816`
- `ssh::ensure_user_ssh_key` — `core/_rtd_library:18992`
- `ssh::ensure_key_installed_on_remote` — `core/_rtd_library:19058`
- `security::encrypt_disk_with_luks` — `core/_rtd_library:19143`
- `disk::reencrypt_device` — `core/_rtd_library:19272`
- `security::enable_firewall` — `core/_rtd_library:19420`
- `security::check_if_password_pOwned` — `core/_rtd_library:19550`
- `security::scan_for_malware` — `core/_rtd_library:19601`
- `security::change_disk_pass` — `core/_rtd_library:19687`
- `security::harden_ubuntu` — `core/_rtd_library:19711`
- `security::configure_clamav` — `core/_rtd_library:19791`
- `security::configure_fail2ban` — `core/_rtd_library:19880`
- `security::configure_rkhunter` — `core/_rtd_library:19990`
- `security::configure_auditd` — `core/_rtd_library:20069`
- `security::configure_auditd::ensure_audit_rules_dir` — `core/_rtd_library:20104`
- `security::sysctl_hardening` — `core/_rtd_library:20147`
- `security::secure_password_policy` — `core/_rtd_library:20241`
- `security::install_AIDE` — `core/_rtd_library:20294`
- `security::ensure_admin` — `core/_rtd_library:20338`
- `software::package_kit::add_package` — `core/_rtd_library:20575`
- `software::package_kit::remove_package` — `core/_rtd_library:20632`
- `software::list_bundles` — `core/_rtd_library:20659`
- `software::ensure_gnome_software_store_available` — `core/_rtd_library:20748`
- `software::refresh_flatpak_desktop_registration` — `core/_rtd_library:20807`
- `software::ensure_flatpak_package_managment` — `core/_rtd_library:20926`
- `software::enable_extra_repos` — `core/_rtd_library:21026`
- `software::offer_reboot_if_required` — `core/_rtd_library:21092`
- `software::updates_installed_today::native` — `core/_rtd_library:21206`
- `software::updates_installed_today::snap` — `core/_rtd_library:21259`
- `software::updates_installed_today::flatpak` — `core/_rtd_library:21276`
- `software::_flatpak_cmd` — `core/_rtd_library:21296`
- `software::_flatpak_filter_advisories` — `core/_rtd_library:21365`
- `software::update_flatpaks` — `core/_rtd_library:21422`
- `software::flatpak_list_eol_apps` — `core/_rtd_library:21522`
- `software::report_updates_installed_today` — `core/_rtd_library:21555`
- `software::show_updates_installed_today` — `core/_rtd_library:21584`
- `software::_update_native_packages` — `core/_rtd_library:21611`
- `software::_update_apt_packages` — `core/_rtd_library:21650`
- `software::_update_channel` — `core/_rtd_library:21677`
- `software::_update_progress` — `core/_rtd_library:21704`
- `software::stream_updates` — `core/_rtd_library:21722`
- `software::update_system_txt` — `core/_rtd_library:21758`
- `software::update_all_ui` — `core/_rtd_library:21786`
- `software::from_flathub.org` — `core/_rtd_library:21855`
- `software::from_snapcraft.io` — `core/_rtd_library:21984`
- `software::from_snapcraft.io::_cleanup_tmp` — `core/_rtd_library:22035`
- `software::from_snapcraft.io::_install_snap` — `core/_rtd_library:22043`
- `software::add_software_task` — `core/_rtd_library:22145`
- `software::ensure_restricted_codecs` — `core/_rtd_library:22173`
- `software::vendor_download_and_install` — `core/_rtd_library:22208`
- `fetch_file` — `core/_rtd_library:22227`
- `software::_target` — `core/_rtd_library:22308`
- `software::_provider` — `core/_rtd_library:22343`
- `software::resolve_package` — `core/_rtd_library:22374`
- `software::_probe` — `core/_rtd_library:22396`
- `software::_present` — `core/_rtd_library:22436`
- `software::check_capability` — `core/_rtd_library:22461`
- `software::plan_install` — `core/_rtd_library:22475`
- `software::ensure_capability` — `core/_rtd_library:22498`
- `software::_native_test` — `core/_rtd_library:22540`
- `software::_native_batch` — `core/_rtd_library:22555`
- `software::_required_native` — `core/_rtd_library:22579`
- `software::is_native_package_available` — `core/_rtd_library:22603`
- `InstallSoftwareFromRepo` — `core/_rtd_library:22702`
- `display_message` — `core/_rtd_library:22725`
- `software::determine_package_name_from_dnf_command` — `core/_rtd_library:22750`
- `software::determine_package_name_from_cmd` — `core/_rtd_library:22773`
- `software::add_native_package` — `core/_rtd_library:22850`
- `software::native_management_availability_check` — `core/_rtd_library:23046`
- `software::ensure_snap_package_managment` — `core/_rtd_library:23124`
- `software::zypper_add_repo` — `core/_rtd_library:23290`
- `software::is_native_package_installed` — `core/_rtd_library:23350`
- `software::set_install_command` — `core/_rtd_library:23446`
- `software::add_gnome_extensions` — `core/_rtd_library:23512`
- `software::check_native_package_dependency` — `core/_rtd_library:23606`
- `software::rtd_ppa_checker` — `core/_rtd_library:23695`
- `software::remove_native_software_package` — `core/_rtd_library:23756`
- `system::determine_logfile` — `core/_rtd_library:23851`
- `system::log_item` — `core/_rtd_library:23976`
- `software::update_system` — `core/_rtd_library:24009`
- `display_software_installation_choices_gtk` — `core/_rtd_library:24022`
- `software::display_bundle_install_choices_gtk` — `core/_rtd_library:24054`
- `run_bundle_install` — `core/_rtd_library:24162`
- `software::display_bundle_removal_choices_gtk` — `core/_rtd_library:24220`
- `run_bundle_uninstall` — `core/_rtd_library:24294`
- `rtd_server_setup_choices_services` — `core/_rtd_library:24331`
- `rtd_server_setup_choices_productivity` — `core/_rtd_library:24419`
- `oem::setup_choices_server` — `core/_rtd_library:24485`
- `debian::download_iso` — `core/_rtd_library:24515`
- `oem::task::iso::resolve_fedora_iso` — `core/_rtd_library:24613`
- `oem::task::iso::verify_fedora_iso` — `core/_rtd_library:24850`
- `fedora::download_iso` — `core/_rtd_library:24918`
- `oem::task::iso::resolve_opensuse_iso` — `core/_rtd_library:25040`
- `oem::task::iso::verify_opensuse_iso` — `core/_rtd_library:25234`
- `opensuse::download_iso` — `core/_rtd_library:25313`
- `ubuntu::enable_plymouth_theme` — `core/_rtd_library:25412`
- `ubuntu::get_target_version` — `core/_rtd_library:25474`
- `ubuntu::get_latest_release_version` — `core/_rtd_library:25730`
- `ubuntu::download_iso` — `core/_rtd_library:25800`
- `macoskvm::normalize_installer_version` — `core/_rtd_library:25905`
- `macoskvm::normalize_modern_installer_version` — `core/_rtd_library:25937`
- `macoskvm::is_modern_installer_version` — `core/_rtd_library:25965`
- `macoskvm::version_label` — `core/_rtd_library:25979`
- `macoskvm::check_modern_host_requirements` — `core/_rtd_library:26004`
- `macoskvm::ensure_installer_dependencies` — `core/_rtd_library:26052`
- `macoskvm::ensure_vm_dependencies` — `core/_rtd_library:26094`
- `macoskvm::stage_boot_assets` — `core/_rtd_library:26183`
- `macoskvm::ensure_system_disk` — `core/_rtd_library:26374`
- `macoskvm::fetch_modern_installer_image` — `core/_rtd_library:26450`
- `macoskvm::fetch_installer_image` — `core/_rtd_library:26591`
- `macoskvm::define_vm` — `core/_rtd_library:26773`
- `macoskvm::prepare_host` — `core/_rtd_library:27132`
- `kvm::util::validate_vm_name` — `core/_rtd_library:27413`
- `kvm::util::set_vm_name` — `core/_rtd_library:27434`
- `kvm::util::config_label` — `core/_rtd_library:27563`
- `kvm::util::read_common_options` — `core/_rtd_library:27605`
- `kvm::util::read_distro_options` — `core/_rtd_library:27728`
- `kvm::util::read_distro_options::process_all_params` — `core/_rtd_library:27799`
- `kvm::get_vm_config_preferences` — `core/_rtd_library:28119`
- `kvm::get_vm_size_preferences` — `core/_rtd_library:28303`
- `kvm::get_kali_iso` — `core/_rtd_library:28477`
- `mint::get_mint_lmde_iso` — `core/_rtd_library:28577`
- `kvm::get_almalinux_boot_iso` — `core/_rtd_library:28636`
- `kvm::get_fedora_workstation_iso` — `core/_rtd_library:28724`
- `kvm::get_zorin_iso` — `core/_rtd_library:28776`
- `kvm__get_zorin_iso__get_latest_directory` — `core/_rtd_library:28816`
- `kvm__get_zorin_iso__get_highest_version_file` — `core/_rtd_library:28837`
- `kvm__get_zorin_iso__download_file` — `core/_rtd_library:28860`
- `kvm::mount_local_folder_to_guest` — `core/_rtd_library:29046`
- `kvm::create_expanding_vm_hardisk` — `core/_rtd_library:29193`
- `kvm::wait_for_domain_definition` — `core/_rtd_library:29269`
- `kvm::wait_for_domain_start` — `core/_rtd_library:29317`
- `kvm::cleanup_unused_qcow_images` — `core/_rtd_library:29393`
- `kvm::cleanup_virtual_floppy_images` — `core/_rtd_library:29494`
- `kvm::make_vm_now_from_fedora_org` — `core/_rtd_library:29566`
- `kvm::make_vm_now_from_redhat_com` — `core/_rtd_library:29759`
- `kvm::make_vm_now_from_opensuse_org` — `core/_rtd_library:29913`
- `kvm::make_vm_now_from_debian_org` — `core/_rtd_library:30053`
- `kvm::make_vm_now_from_kali_org` — `core/_rtd_library:30241`
- `kvm::make_vm_now_from_zorin` — `core/_rtd_library:30370`
- `kvm::make_vm_now_from_ubuntu_com` — `core/_rtd_library:30574`
- `kvm::make_vm_now_from_microsoft` — `core/_rtd_library:31058`
- `kvm::backup_all_running_vm` — `core/_rtd_library:31342`
- `kvm::backup_all_running_vm::do_vm_backup` — `core/_rtd_library:31367`
- `kvm::template_metadata_dir` — `core/_rtd_library:31459`
- `kvm::template_metadata_safe_name` — `core/_rtd_library:31463`
- `kvm::template_metadata_json_escape` — `core/_rtd_library:31471`
- `kvm::template_metadata_path` — `core/_rtd_library:31481`
- `kvm::template_metadata_write` — `core/_rtd_library:31486`
- `kvm::template_metadata_read_label` — `core/_rtd_library:31533`
- `kvm::clone_template_vm::_build_customize_args` — `core/_rtd_library:31564`
- `kvm::clone_template_vm::_format_name_component` — `core/_rtd_library:31627`
- `kvm::clone_template_vm::_display_template_label` — `core/_rtd_library:31656`
- `kvm::clone_template_vm::_remove_install_media_from_config` — `core/_rtd_library:31682`
- `kvm::clone_template_vm::_clone_from_category` — `core/_rtd_library:31756`
- `kvm::clone_server_template_vm` — `core/_rtd_library:32028`
- `kvm::clone_vdi_template_vm` — `core/_rtd_library:32058`
- `kvm::cicd::_render_extra_vars` — `core/_rtd_library:32088`
- `kvm::cicd::_render_user_data` — `core/_rtd_library:32128`
- `kvm::cicd::_render_meta_data` — `core/_rtd_library:32171`
- `kvm::cicd::_create_nocloud_iso` — `core/_rtd_library:32188`
- `kvm::cicd::configure_vm_with_ansible_pull` — `core/_rtd_library:32220`
- `whonix::init_context` — `core/_rtd_library:32379`
- `whonix::version_ge` — `core/_rtd_library:32424`
- `whonix::current_vm_version` — `core/_rtd_library:32443`
- `whonix::discover_bundle` — `core/_rtd_library:32467`
- `whonix::prepare_workdir` — `core/_rtd_library:32507`
- `whonix::download_with_verify` — `core/_rtd_library:32529`
- `whonix::download_bundle` — `core/_rtd_library:32564`
- `whonix::extract_archive` — `core/_rtd_library:32584`
- `whonix::detect_image_owner` — `core/_rtd_library:32629`
- `whonix::stage_images` — `core/_rtd_library:32654`
- `whonix::ensure_networks_defined` — `core/_rtd_library:32688`
- `whonix::ensure_networks_running` — `core/_rtd_library:32726`
- `whonix::add_extra_workstation` — `core/_rtd_library:32750`
- `whonix::define_vms` — `core/_rtd_library:32780`
- `whonix::maybe_skip_install` — `core/_rtd_library:32849`
- `template::preseed_cfg::early_command` — `core/_rtd_library:32940`
- `template::preseed_cfg::main` — `core/_rtd_library:33015`
- `template::preseed_cfg::auto_disk_layout` — `core/_rtd_library:33238`
- `template::preseed_cfg::expert_recipe` — `core/_rtd_library:33335`
- `template::rtd_guest_install` — `core/_rtd_library:33402`
- `template::preseed_cfg::late_command` — `core/_rtd_library:33415`
- `template::kickstart_cfg` — `core/_rtd_library:33574`
- `template::rtd_me_sh_cmd` — `core/_rtd_library:33805`
- `template::config_menu_cmd` — `core/_rtd_library:33842`
- `template::sysprep_unattend_xml` — `core/_rtd_library:33976`
- `template::autounattend_xml` — `core/_rtd_library:34042`
- `template::suse_bootstrap_stage` — `core/_rtd_library:34418`
- `template::AutoYast_xml` — `core/_rtd_library:34514`
- `template::Agama_json` — `core/_rtd_library:34735`
- `template::cloud_config` — `core/_rtd_library:34979`
- `template::minecraft_server_launcher` — `core/_rtd_library:35465`
- `term::set_colors` — `core/_rtd_library:35543`
- `pause::for_input` — `core/_rtd_library:35735`
- `pause::a_given_time` — `core/_rtd_library:35771`
- `write_host` — `core/_rtd_library:35824`
- `write_error` — `core/_rtd_library:35900`
- `write_warning` — `core/_rtd_library:35931`
- `write_status` — `core/_rtd_library:35963`
- `write_information` — `core/_rtd_library:35995`
- `library::__cache_dir` — `core/_rtd_library:36029`
- `library::__source_signature` — `core/_rtd_library:36042`
- `library::__read_documentation_source` — `core/_rtd_library:36050`
- `library::__desc_cache_file` — `core/_rtd_library:36063`
- `library::__load_desc_cache` — `core/_rtd_library:36072`
- `library::__save_desc_cache` — `core/_rtd_library:36104`
- `library::__build_header_desc_map` — `core/_rtd_library:36129`
- `trim` — `core/_rtd_library:36140`
- `library::__get_function_description` — `core/_rtd_library:36179`
- `library::list_loaded_internal_functions` — `core/_rtd_library:36189`
- `library::function_documentation` — `core/_rtd_library:36225`
- `library::show_devhelp` — `core/_rtd_library:36250`
- `library::show_devhelp_yad` — `core/_rtd_library:36287`
- `_rtd_devhelp_stop_children` — `core/_rtd_library:36293`
- `library::check_status` — `core/_rtd_library:36334`
- `library::is_ready` — `core/_rtd_library:36387`
- `library::apply_rtd_defaults` — `core/_rtd_library:36405`
- `library::envcheck_report` — `core/_rtd_library:36493`
- `library::list_loaded_software_functions` — `core/_rtd_library:36527`
- `library::list_deprecated_functions` — `core/_rtd_library:36592`
- `library::main` — `core/_rtd_library:36623`

### `core/_rtd_recipies.info`

- `recipe:_Internet_Browsing_Private` — `core/_rtd_recipies.info:387`
- `recipe:_Internet_Browsing_Corporate` — `core/_rtd_recipies.info:429`
- `recipe:_SEC:_Secure_Communication_Options` — `core/_rtd_recipies.info:441`
- `recipe:_Office:_Collaboration_and_Communicaiton` — `core/_rtd_recipies.info:451`
- `recipe:_Office:_Standard_Apps` — `core/_rtd_recipies.info:463`
- `recipe:_Office:_AI_Tools` — `core/_rtd_recipies.info:476`
- `recipe:_ADM:_Compression_Tools` — `core/_rtd_recipies.info:488`
- `recipe:_CLOUD:_Dropbox_Cloud_Storage` — `core/_rtd_recipies.info:519`
- `recipe:_CLOUD:_MEGA_Cloud_Storage` — `core/_rtd_recipies.info:541`
- `fetch_mega_file` — `core/_rtd_recipies.info:560`
- `recipe:_Office:_3D_Printing` — `core/_rtd_recipies.info:630`
- `recipe:_Office:_CAD_Software_Options` — `core/_rtd_recipies.info:641`
- `recipe:_Media:_Digital_Art_and_Imaging` — `core/_rtd_recipies.info:654`
- `recipe:_Media:_Streaming_Apps` — `core/_rtd_recipies.info:667`
- `recipe:_Media:_Streaming_Servers` — `core/_rtd_recipies.info:681`
- `recipe:_Media:_Players` — `core/_rtd_recipies.info:687`
- `recipe:_Media:_Audio_Editing_Options` — `core/_rtd_recipies.info:699`
- `recipe:_Media:_Video_Editing` — `core/_rtd_recipies.info:710`
- `recipe:_Top_Curated_Games_for_Linux` — `core/_rtd_recipies.info:730`
- `recipe:_Office:_Developer_Software` — `core/_rtd_recipies.info:776`
- `recipe:_CLOUD:_Management_Options` — `core/_rtd_recipies.info:793`
- `recipe:_Virtualization:_Desktop_Software` — `core/_rtd_recipies.info:811`
- `recipe:_Virtualization:_VirtualBox` — `core/_rtd_recipies.info:821`
- `recipe:_ADM:_Linux_Subsystem_for_Windows` — `core/_rtd_recipies.info:892`
- `recipe:_ADM:_Software_Stores` — `core/_rtd_recipies.info:914`
- `recipe:_ADM:_System_Admin_Tools` — `core/_rtd_recipies.info:926`
- `recipe:_ADM:_Advanced_Terminals` — `core/_rtd_recipies.info:942`
- `recipe:_RDP:_RustDesk_Remote_Desktop` — `core/_rtd_recipies.info:951`
- `recipe:_RDP:_Anydesk_Remote_Desktop` — `core/_rtd_recipies.info:958`
- `recipe:_RDP:_Chrome_Remote_Desktop` — `core/_rtd_recipies.info:964`
- `recipe:_RDP:_Team_Viewer_Remote_Desktop` — `core/_rtd_recipies.info:970`
- `recipe:_RDP:_Citrix_App` — `core/_rtd_recipies.info:988`
- `recipe:_RDP:_Remmina_Remote_Desktop` — `core/_rtd_recipies.info:1010`
- `recipe:_SEC:_Password_Management` — `core/_rtd_recipies.info:1024`
- `recipe:_SEC:_Secure_Storage` — `core/_rtd_recipies.info:1031`
- `recipe:_SEC:_network_security` — `core/_rtd_recipies.info:1041`
- `recipe:_SEC:_Proton_Suite_of_Ecrypted_Services` — `core/_rtd_recipies.info:1052`
- `recipe:_SEC:_VPN_Software` — `core/_rtd_recipies.info:1123`
- `recipe:_OEM:_Themes_and_Tweaks` — `core/_rtd_recipies.info:1155`
- `connect_snap_theme` — `core/_rtd_recipies.info:1163`
- `sudo` — `core/_rtd_recipies.info:1234`
- `recipe:_OEM:_Restricted_Fonts` — `core/_rtd_recipies.info:1293`
- `recipe:_OEM:_Remove_non_western_latin_fonts` — `core/_rtd_recipies.info:1302`

### `core/generate-repository-index.py`

- `git` — `core/generate-repository-index.py:80`
- `repository_paths` — `core/generate-repository-index.py:84`
- `is_text` — `core/generate-repository-index.py:100`
- `read_text` — `core/generate-repository-index.py:107`
- `kind_for` — `core/generate-repository-index.py:114`
- `declarations_for` — `core/generate-repository-index.py:135`
- `entrypoints_for` — `core/generate-repository-index.py:156`
- `markdown_escape` — `core/generate-repository-index.py:163`
- `main` — `core/generate-repository-index.py:167`

### `core/rtd-bootstrap-library.sh`

- `rtd::bootstrap_library` — `core/rtd-bootstrap-library.sh:4`
- `rtd::bootstrap_library::ok` — `core/rtd-bootstrap-library.sh:29`

### `core/rtd-oem-windows-setup.ps1`

- `New-RtdDefaultState` — `core/rtd-oem-windows-setup.ps1:107`
- `ConvertTo-RtdStateHashtable` — `core/rtd-oem-windows-setup.ps1:118`
- `Read-RtdSetupState` — `core/rtd-oem-windows-setup.ps1:139`
- `Save-RtdSetupState` — `core/rtd-oem-windows-setup.ps1:165`
- `Test-RtdStateCompleted` — `core/rtd-oem-windows-setup.ps1:176`
- `Set-RtdStateCompleted` — `core/rtd-oem-windows-setup.ps1:185`
- `Invoke-RtdDefaultOnce` — `core/rtd-oem-windows-setup.ps1:201`
- `Write-RtdLog` — `core/rtd-oem-windows-setup.ps1:238`
- `Write-RtdStep` — `core/rtd-oem-windows-setup.ps1:263`
- `Test-RtdAdmin` — `core/rtd-oem-windows-setup.ps1:279`
- `Start-RtdElevated` — `core/rtd-oem-windows-setup.ps1:287`
- `Get-RtdWindowsIdentity` — `core/rtd-oem-windows-setup.ps1:321`
- `Mount-RtdDefaultUserHive` — `core/rtd-oem-windows-setup.ps1:379`
- `Dismount-RtdDefaultUserHive` — `core/rtd-oem-windows-setup.ps1:406`
- `Initialize-RtdWindowsConfig` — `core/rtd-oem-windows-setup.ps1:426`
- `Set-RtdRegistryValue` — `core/rtd-oem-windows-setup.ps1:473`
- `Remove-RtdRegistryValue` — `core/rtd-oem-windows-setup.ps1:510`
- `Save-RtdWallpaper` — `core/rtd-oem-windows-setup.ps1:537`
- `Set-RtdCurrentUserWallpaper` — `core/rtd-oem-windows-setup.ps1:575`
- `Set-RtdDefaultUserWallpaper` — `core/rtd-oem-windows-setup.ps1:604`
- `Set-RtdWindowsWallpaper` — `core/rtd-oem-windows-setup.ps1:630`
- `Set-RtdServiceStartup` — `core/rtd-oem-windows-setup.ps1:640`
- `Disable-RtdScheduledTask` — `core/rtd-oem-windows-setup.ps1:667`
- `Disable-RtdWindowsTelemetry` — `core/rtd-oem-windows-setup.ps1:690`
- `Disable-RtdWindowsSuggestionsAndAds` — `core/rtd-oem-windows-setup.ps1:730`
- `Disable-RtdWindowsCopilotWidgetsChat` — `core/rtd-oem-windows-setup.ps1:783`
- `Disable-RtdWindowsBackgroundApps` — `core/rtd-oem-windows-setup.ps1:797`
- `Disable-RtdWindowsGaming` — `core/rtd-oem-windows-setup.ps1:811`
- `Disable-RtdWindowsOneDrive` — `core/rtd-oem-windows-setup.ps1:831`
- `Set-RtdWindowsPerformanceUi` — `core/rtd-oem-windows-setup.ps1:858`
- `Set-RtdWindowsCompatibilityBaseline` — `core/rtd-oem-windows-setup.ps1:876`
- `Set-RtdWindowsEdgePolicy` — `core/rtd-oem-windows-setup.ps1:948`
- `Optimize-RtdWindowsServices` — `core/rtd-oem-windows-setup.ps1:965`
- `Remove-RtdAppxPackagePattern` — `core/rtd-oem-windows-setup.ps1:1014`
- `Remove-RtdWindowsBloatApps` — `core/rtd-oem-windows-setup.ps1:1061`
- `Initialize-RtdChocolatey` — `core/rtd-oem-windows-setup.ps1:1120`
- `Install-RtdChocolateyPackage` — `core/rtd-oem-windows-setup.ps1:1163`
- `Get-RtdVirtualizationPlatform` — `core/rtd-oem-windows-setup.ps1:1210`
- `Resolve-RtdSecureDownloadUrl` — `core/rtd-oem-windows-setup.ps1:1246`
- `Get-RtdLatestVirtioGuestTools` — `core/rtd-oem-windows-setup.ps1:1278`
- `Assert-RtdInstallerFile` — `core/rtd-oem-windows-setup.ps1:1338`
- `Save-RtdInstallerDownload` — `core/rtd-oem-windows-setup.ps1:1384`
- `Invoke-RtdMsiInstall` — `core/rtd-oem-windows-setup.ps1:1465`
- `Get-RtdKvmGuestComponentStatus` — `core/rtd-oem-windows-setup.ps1:1493`
- `Start-RtdKvmGuestServices` — `core/rtd-oem-windows-setup.ps1:1504`
- `Install-RtdVirtioGuestTools` — `core/rtd-oem-windows-setup.ps1:1524`
- `Install-RtdVirtualizationGuestTools` — `core/rtd-oem-windows-setup.ps1:1593`
- `Install-RtdShutUp10` — `core/rtd-oem-windows-setup.ps1:1630`
- `Enable-RtdWindowsMediaPlayer` — `core/rtd-oem-windows-setup.ps1:1662`
- `Install-RtdWindowsSoftware` — `core/rtd-oem-windows-setup.ps1:1680`
- `Expand-RtdKmsArchive` — `core/rtd-oem-windows-setup.ps1:1725`
- `Test-RtdPowerShellScriptSyntax` — `core/rtd-oem-windows-setup.ps1:1785`
- `Resolve-RtdDodSecureDefaultsScript` — `core/rtd-oem-windows-setup.ps1:1823`
- `Invoke-RtdDodSecureDefaults` — `core/rtd-oem-windows-setup.ps1:1873`
- `Run-RtdWindowsMinimal` — `core/rtd-oem-windows-setup.ps1:1907`
- `Run-RtdWindowsAggressive` — `core/rtd-oem-windows-setup.ps1:1920`
- `Test-RtdPendingReboot` — `core/rtd-oem-windows-setup.ps1:1927`
- `Test-RtdSysprepRequirements` — `core/rtd-oem-windows-setup.ps1:1952`
- `Invoke-RtdSysprepReseal` — `core/rtd-oem-windows-setup.ps1:1993`
- `Complete-RtdWindowsConfig` — `core/rtd-oem-windows-setup.ps1:2036`

### `core/rtd-vm-template-finalize-linux.sh`

- `rtd_template_finalize::json_escape` — `core/rtd-vm-template-finalize-linux.sh:36`
- `rtd_template_finalize::supported` — `core/rtd-vm-template-finalize-linux.sh:46`
- `rtd_template_finalize::manual_instruction` — `core/rtd-vm-template-finalize-linux.sh:63`
- `rtd_template_finalize::full_software_update` — `core/rtd-vm-template-finalize-linux.sh:77`
- `rtd_template_finalize::run_with_progress_gui` — `core/rtd-vm-template-finalize-linux.sh:89`
- `rtd_template_finalize::run_finalization_tasks` — `core/rtd-vm-template-finalize-linux.sh:107`
- `rtd_template_finalize::configure_post_oobe_bundle_manager` — `core/rtd-vm-template-finalize-linux.sh:150`
- `rtd_template_finalize::configure_post_oobe_sudoers` — `core/rtd-vm-template-finalize-linux.sh:174`
- `rtd_template_finalize::disable_temporary_oem_autologin` — `core/rtd-vm-template-finalize-linux.sh:190`
- `rtd_template_finalize::scrub_oem_autologin` — `core/rtd-vm-template-finalize-linux.sh:198`
- `rtd_template_finalize::write_status` — `core/rtd-vm-template-finalize-linux.sh:246`
- `rtd_template_finalize::main` — `core/rtd-vm-template-finalize-linux.sh:267`

### `core/rtd_install.py`

- `menu_entries` — `core/rtd_install.py:42`
- `require` — `core/rtd_install.py:74`
- `digest` — `core/rtd_install.py:79`
- `write_json` — `core/rtd_install.py:89`
- `inside` — `core/rtd_install.py:99`
- `artwork` — `core/rtd_install.py:106`
- `registry` — `core/rtd_install.py:120`
- `snapshot` — `core/rtd_install.py:192`
- `apply` — `core/rtd_install.py:201`
- `changes` — `core/rtd_install.py:219`
- `tree_digest` — `core/rtd_install.py:262`
- `prepare_components` — `core/rtd_install.py:285`
- `assemble` — `core/rtd_install.py:348`
- `restore` — `core/rtd_install.py:392`
- `deploy` — `core/rtd_install.py:409`
- `main` — `core/rtd_install.py:504`

### `core/software/build.py`

- `require` — `core/software/build.py:38`
- `UniqueLoader` — `core/software/build.py:43`
- `fields` — `core/software/build.py:61`
- `text` — `core/software/build.py:66`
- `load` — `core/software/build.py:72`
- `packages` — `core/software/build.py:81`
- `functions` — `core/software/build.py:124`
- `build` — `core/software/build.py:133`
- `main` — `core/software/build.py:247`

### `core/software/handlers.sh`

- `recipe:_Internet_Browsing_Private` — `core/software/handlers.sh:19`
- `recipe:_SEC:_Secure_Communication_Options` — `core/software/handlers.sh:58`
- `recipe:_ADM:_Compression_Tools` — `core/software/handlers.sh:66`
- `recipe:_CLOUD:_Dropbox_Cloud_Storage` — `core/software/handlers.sh:95`
- `recipe:_CLOUD:_MEGA_Cloud_Storage` — `core/software/handlers.sh:114`
- `fetch_mega_file` — `core/software/handlers.sh:131`
- `recipe:_Media:_Video_Editing` — `core/software/handlers.sh:202`
- `recipe:_Top_Curated_Games_for_Linux` — `core/software/handlers.sh:219`
- `recipe:_Office:_Developer_Software` — `core/software/handlers.sh:263`
- `recipe:_Virtualization:_VirtualBox` — `core/software/handlers.sh:277`
- `recipe:_ADM:_Linux_Subsystem_for_Windows` — `core/software/handlers.sh:345`
- `recipe:_RDP:_Team_Viewer_Remote_Desktop` — `core/software/handlers.sh:365`
- `recipe:_RDP:_Citrix_App` — `core/software/handlers.sh:381`
- `recipe:_SEC:_Proton_Suite_of_Ecrypted_Services` — `core/software/handlers.sh:402`
- `recipe:_SEC:_VPN_Software` — `core/software/handlers.sh:470`
- `recipe:_OEM:_Themes_and_Tweaks` — `core/software/handlers.sh:501`
- `connect_snap_theme` — `core/software/handlers.sh:506`
- `sudo` — `core/software/handlers.sh:577`
- `recipe:_OEM:_Restricted_Fonts` — `core/software/handlers.sh:636`
- `recipe:_OEM:_Remove_non_western_latin_fonts` — `core/software/handlers.sh:643`

### `core/sync-module-bootstraps.py`

- `function_span` — `core/sync-module-bootstraps.py:13`
- `synchronize` — `core/sync-module-bootstraps.py:21`
- `main` — `core/sync-module-bootstraps.py:47`

### `core/tests/test_automated_kde.py`

- `AutomatedKdeTests` — `core/tests/test_automated_kde.py:22`

### `core/tests/test_bundle_manager.py`

- `CatalogTests` — `core/tests/test_bundle_manager.py:44`
- `WorkerTests` — `core/tests/test_bundle_manager.py:185`

### `core/tests/test_cloud_config.py`

- `CloudConfigTests` — `core/tests/test_cloud_config.py:17`

### `core/tests/test_compression_recipe.py`

- `CompressionRecipeTests` — `core/tests/test_compression_recipe.py:10`

### `core/tests/test_debian_oem.py`

- `DebianOemTests` — `core/tests/test_debian_oem.py:13`

### `core/tests/test_fedora_oem.py`

- `FedoraOemTests` — `core/tests/test_fedora_oem.py:12`

### `core/tests/test_install_media_cleanup.py`

- `InstallMediaCleanupTests` — `core/tests/test_install_media_cleanup.py:17`

### `core/tests/test_iso_workspace_safety.py`

- `IsoWorkspaceSafetyTests` — `core/tests/test_iso_workspace_safety.py:14`

### `core/tests/test_library_deprecations.py`

- `LibraryDeprecationTests` — `core/tests/test_library_deprecations.py:8`

### `core/tests/test_library_gtk_native.py`

- `NativeGtkHelpTests` — `core/tests/test_library_gtk_native.py:21`

### `core/tests/test_library_help.py`

- `LibraryHelpTests` — `core/tests/test_library_help.py:13`

### `core/tests/test_library_loading.py`

- `LibraryFixture` — `core/tests/test_library_loading.py:19`
- `LibraryLoadingTests` — `core/tests/test_library_loading.py:57`

### `core/tests/test_library_logging.py`

- `LibraryLoggingTests` — `core/tests/test_library_logging.py:13`

### `core/tests/test_login_setup.py`

- `LoginSetupTests` — `core/tests/test_login_setup.py:18`

### `core/tests/test_media_resources.py`

- `MediaResourceTests` — `core/tests/test_media_resources.py:12`

### `core/tests/test_media_safety.py`

- `MediaSafetyTests` — `core/tests/test_media_safety.py:83`

### `core/tests/test_module_bootstrap.py`

- `ModuleBootstrapTests` — `core/tests/test_module_bootstrap.py:10`

### `core/tests/test_native_package_policy.py`

- `NativePackagePolicyTests` — `core/tests/test_native_package_policy.py:11`

### `core/tests/test_oem_handoff.py`

- `UbuntuOemHandoffTests` — `core/tests/test_oem_handoff.py:16`

### `core/tests/test_oem_themes.py`

- `library_function` — `core/tests/test_oem_themes.py:17`
- `OemThemeTests` — `core/tests/test_oem_themes.py:23`

### `core/tests/test_operation_results.py`

- `OperationResultTests` — `core/tests/test_operation_results.py:12`

### `core/tests/test_shared_workflows.py`

- `SharedWorkflowTests` — `core/tests/test_shared_workflows.py:10`

### `core/tests/test_software_catalog.py`

- `CatalogBuildTests` — `core/tests/test_software_catalog.py:23`
- `ResolverTests` — `core/tests/test_software_catalog.py:103`

### `core/tests/test_split_install.py`

- `git` — `core/tests/test_split_install.py:21`
- `GuestCommandTests` — `core/tests/test_split_install.py:25`
- `AppFolderTests` — `core/tests/test_split_install.py:51`
- `SplitInstallTests` — `core/tests/test_split_install.py:170`

### `core/tests/test_support_manual.py`

- `ManualTests` — `core/tests/test_support_manual.py:15`

### `core/tests/test_support_security.py`

- `SecurityTests` — `core/tests/test_support_security.py:21`

### `core/tests/test_support_ui.py`

- `SupportUI` — `core/tests/test_support_ui.py:17`

### `core/tests/test_suse_bootstrap.py`

- `SuseBootstrapTests` — `core/tests/test_suse_bootstrap.py:13`

### `core/tests/test_update_dialog_native.py`

- `SelfUpdateDialogTests` — `core/tests/test_update_dialog_native.py:22`
- `NativeUpdateDialogTests` — `core/tests/test_update_dialog_native.py:63`

### `core/tests/test_update_results.py`

- `UpdateResultTests` — `core/tests/test_update_results.py:60`

### `core/tests/test_user_guides.py`

- `HandbookTests` — `core/tests/test_user_guides.py:19`

### `core/tests/test_vdi_lifecycle.py`

- `VdiLifecycleTests` — `core/tests/test_vdi_lifecycle.py:23`

### `core/tests/test_workflow_routes.py`

- `shell_function` — `core/tests/test_workflow_routes.py:19`
- `WorkflowRouteTests` — `core/tests/test_workflow_routes.py:27`

### `modules/Security-tool.mod/rtd-security-tool`

- `rtd::bootstrap_library` — `modules/Security-tool.mod/rtd-security-tool:79`
- `rtd::bootstrap_library::ok` — `modules/Security-tool.mod/rtd-security-tool:104`
- `security_menu` — `modules/Security-tool.mod/rtd-security-tool:164`
- `display_help` — `modules/Security-tool.mod/rtd-security-tool:233`
- `main` — `modules/Security-tool.mod/rtd-security-tool:243`

### `modules/macos-kvm.mod/macos-kvm-gtk.py`

- `combo` — `modules/macos-kvm.mod/macos-kvm-gtk.py:94`
- `entry` — `modules/macos-kvm.mod/macos-kvm-gtk.py:102`
- `spin` — `modules/macos-kvm.mod/macos-kvm-gtk.py:108`
- `switch` — `modules/macos-kvm.mod/macos-kvm-gtk.py:115`
- `sanitize_terminal_output` — `modules/macos-kvm.mod/macos-kvm-gtk.py:122`
- `MacOSKvmWindow` — `modules/macos-kvm.mod/macos-kvm-gtk.py:127`
- `main` — `modules/macos-kvm.mod/macos-kvm-gtk.py:498`

### `modules/macos-kvm.mod/rtd-macos-kvm`

- `die` — `modules/macos-kvm.mod/rtd-macos-kvm:42`
- `rtd::bootstrap_library` — `modules/macos-kvm.mod/rtd-macos-kvm:51`
- `rtd::bootstrap_library::ok` — `modules/macos-kvm.mod/rtd-macos-kvm:76`
- `usage` — `modules/macos-kvm.mod/rtd-macos-kvm:131`
- `doctor` — `modules/macos-kvm.mod/rtd-macos-kvm:182`
- `main` — `modules/macos-kvm.mod/rtd-macos-kvm:241`

### `modules/macos-kvm.mod/rtd-macos-kvm-gui`

- `die` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:73`
- `warn` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:79`
- `info` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:84`
- `ensure_graphical_session` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:89`
- `rtd::bootstrap_library` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:107`
- `rtd::bootstrap_library::ok` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:132`
- `gtk_frontend_ready` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:187`
- `install_python_gtk_dependencies` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:194`
- `ensure_python_gtk_frontend` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:217`

### `modules/minecraft-server-manager.mod/rtd-minecraft-server`

- `dialog::clear_screen` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:48`
- `dialog` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:66`
- `check_dependencies` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:83`
- `install_software` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:104`
- `setup_minecraft_root` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:124`
- `run_minecraft_server_manager` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:143`
- `check_java` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:173`
- `find_active_network_interface` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:186`
- `minecraft_update` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:194`
- `announce.py` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:230`
- `start.sh` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:282`
- `update_gamemode` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:310`
- `server.properties` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:375`
- `eula.txt` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:426`
- `filetowrite.txt` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:436`

### `modules/nordvpn-manager.mod/rtd-nordvpn`

- `set_colors` — `modules/nordvpn-manager.mod/rtd-nordvpn:58`
- `dialog::clear_screen` — `modules/nordvpn-manager.mod/rtd-nordvpn:62`
- `run_menu` — `modules/nordvpn-manager.mod/rtd-nordvpn:80`
- `check_menu_availability` — `modules/nordvpn-manager.mod/rtd-nordvpn:99`
- `err_no_menu_system_found` — `modules/nordvpn-manager.mod/rtd-nordvpn:113`
- `install_software` — `modules/nordvpn-manager.mod/rtd-nordvpn:127`
- `err_nordvpn_install` — `modules/nordvpn-manager.mod/rtd-nordvpn:149`
- `err_no_menu_system_available` — `modules/nordvpn-manager.mod/rtd-nordvpn:157`
- `check_if_first_run` — `modules/nordvpn-manager.mod/rtd-nordvpn:167`
- `watch_vpn_connection` — `modules/nordvpn-manager.mod/rtd-nordvpn:181`
- `status_cycle` — `modules/nordvpn-manager.mod/rtd-nordvpn:183`
- `_cleanup` — `modules/nordvpn-manager.mod/rtd-nordvpn:194`
- `select_country_to_tunnel_to` — `modules/nordvpn-manager.mod/rtd-nordvpn:199`
- `run_nordvpn` — `modules/nordvpn-manager.mod/rtd-nordvpn:238`

### `modules/oem-bundle-manager.mod/bundle-actions.sh`

- `bm::platform` — `modules/oem-bundle-manager.mod/bundle-actions.sh:35`
- `bm::inventory` — `modules/oem-bundle-manager.mod/bundle-actions.sh:47`
- `bm::prefer_installed` — `modules/oem-bundle-manager.mod/bundle-actions.sh:81`
- `bm::zypper` — `modules/oem-bundle-manager.mod/bundle-actions.sh:97`
- `bm::suse_has_package` — `modules/oem-bundle-manager.mod/bundle-actions.sh:118`
- `bm::indicator_present` — `modules/oem-bundle-manager.mod/bundle-actions.sh:126`
- `bm::package_key` — `modules/oem-bundle-manager.mod/bundle-actions.sh:131`
- `bm::applies_here` — `modules/oem-bundle-manager.mod/bundle-actions.sh:173`
- `bm::package_state` — `modules/oem-bundle-manager.mod/bundle-actions.sh:198`
- `bm::load` — `modules/oem-bundle-manager.mod/bundle-actions.sh:227`
- `bm::plan_bundle` — `modules/oem-bundle-manager.mod/bundle-actions.sh:291`
- `bm::run_recipe` — `modules/oem-bundle-manager.mod/bundle-actions.sh:309`
- `bm::install` — `modules/oem-bundle-manager.mod/bundle-actions.sh:322`
- `bm::remove` — `modules/oem-bundle-manager.mod/bundle-actions.sh:374`
- `bm::verify` — `modules/oem-bundle-manager.mod/bundle-actions.sh:398`
- `bm::save_receipts` — `modules/oem-bundle-manager.mod/bundle-actions.sh:449`
- `bm::validate_selection` — `modules/oem-bundle-manager.mod/bundle-actions.sh:492`
- `bm::change_one` — `modules/oem-bundle-manager.mod/bundle-actions.sh:521`
- `bm::install_native_batch` — `modules/oem-bundle-manager.mod/bundle-actions.sh:542`
- `bm::apply` — `modules/oem-bundle-manager.mod/bundle-actions.sh:583`

### `modules/oem-bundle-manager.mod/bundle_manager.py`

- `App` — `modules/oem-bundle-manager.mod/bundle_manager.py:28`
- `Bundle` — `modules/oem-bundle-manager.mod/bundle_manager.py:45`
- `parse_catalog` — `modules/oem-bundle-manager.mod/bundle_manager.py:62`
- `Selection` — `modules/oem-bundle-manager.mod/bundle_manager.py:80`
- `box` — `modules/oem-bundle-manager.mod/bundle_manager.py:179`
- `label` — `modules/oem-bundle-manager.mod/bundle_manager.py:186`
- `icon` — `modules/oem-bundle-manager.mod/bundle_manager.py:198`
- `button` — `modules/oem-bundle-manager.mod/bundle_manager.py:209`
- `clear` — `modules/oem-bundle-manager.mod/bundle_manager.py:221`
- `scrollbox` — `modules/oem-bundle-manager.mod/bundle_manager.py:226`
- `Panel` — `modules/oem-bundle-manager.mod/bundle_manager.py:236`
- `Manager` — `modules/oem-bundle-manager.mod/bundle_manager.py:246`

### `modules/oem-bundle-manager.mod/recipe_catalog.py`

- `Group` — `modules/oem-bundle-manager.mod/recipe_catalog.py:29`
- `display_name` — `modules/oem-bundle-manager.mod/recipe_catalog.py:37`
- `literal_apps` — `modules/oem-bundle-manager.mod/recipe_catalog.py:42`
- `declared_app` — `modules/oem-bundle-manager.mod/recipe_catalog.py:59`
- `read_recipe` — `modules/oem-bundle-manager.mod/recipe_catalog.py:73`
- `legacy_catalog` — `modules/oem-bundle-manager.mod/recipe_catalog.py:153`
- `read_catalog` — `modules/oem-bundle-manager.mod/recipe_catalog.py:193`
- `selectors` — `modules/oem-bundle-manager.mod/recipe_catalog.py:205`
- `catalog` — `modules/oem-bundle-manager.mod/recipe_catalog.py:231`

### `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager`

- `rtd::bootstrap_library` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:62`
- `rtd::bootstrap_library::ok` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:87`
- `bm::default_installable_bundles` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:151`
- `bm::install_default_bundles_noninteractive` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:161`
- `bm::help` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:212`
- `bm::gtk_ready` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:225`
- `bm::prepare_gui` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:230`
- `bm::ask` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:248`
- `bm::standalone` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:267`
- `bm::admin_operation` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:297`
- `bm::open_desktop` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:338`
- `bm::main` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:373`

### `modules/oem-system-admin.mod/rtd-7z-all-files-here`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:53`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:134`

### `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:53`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:133`

### `modules/oem-system-admin.mod/rtd-7z-encrypt-this`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:54`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:79`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:134`

### `modules/oem-system-admin.mod/rtd-7z-this`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-this:57`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-this:82`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-this:137`

### `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem:76`

### `modules/oem-system-admin.mod/rtd-burniso`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-burniso:49`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-burniso:74`

### `modules/oem-system-admin.mod/rtd-clear-zombie`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-clear-zombie:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-clear-zombie:76`
- `local_help` — `modules/oem-system-admin.mod/rtd-clear-zombie:134`

### `modules/oem-system-admin.mod/rtd-clear_iptables`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-clear_iptables:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-clear_iptables:76`

### `modules/oem-system-admin.mod/rtd-deb-cleanup`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-deb-cleanup:61`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-deb-cleanup:86`
- `rtd_oem_clean_deb` — `modules/oem-system-admin.mod/rtd-deb-cleanup:146`
- `local_help` — `modules/oem-system-admin.mod/rtd-deb-cleanup:169`
- `conditional_run` — `modules/oem-system-admin.mod/rtd-deb-cleanup:193`

### `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:75`
- `local_help` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:132`

### `modules/oem-system-admin.mod/rtd-get-Windows-product-key`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-get-Windows-product-key:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-get-Windows-product-key:76`

### `modules/oem-system-admin.mod/rtd-internet-location`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-internet-location:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-internet-location:75`
- `local_help` — `modules/oem-system-admin.mod/rtd-internet-location:132`

### `modules/oem-system-admin.mod/rtd-join-avi`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-join-avi:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-join-avi:77`
- `local_help` — `modules/oem-system-admin.mod/rtd-join-avi:134`
- `rtd_join_avis` — `modules/oem-system-admin.mod/rtd-join-avi:174`

### `modules/oem-system-admin.mod/rtd-make-bootable-cd`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:70`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:95`
- `cancelled` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:150`
- `exit_on_error` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:155`
- `expand_user_path` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:160`
- `prompt_yes_no_or_exit` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:176`
- `prompt_input` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:186`
- `directory_has_entries` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:199`
- `require_file` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:205`
- `check_environment` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:212`
- `get_task_information` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:270`
- `warn_deprecated` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:293`

### `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive:76`

### `modules/oem-system-admin.mod/rtd-make-swap`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-swap:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-swap:75`

### `modules/oem-system-admin.mod/rtd-malware-scan`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-malware-scan:53`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-malware-scan:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-malware-scan:137`

### `modules/oem-system-admin.mod/rtd-malware-scan-HOME`

- `log_info` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:68`
- `log_warn` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:76`
- `log_error` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:84`
- `usage` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:92`
- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:119`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:144`
- `prompt_text` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:199`
- `resolve_invoking_user` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:210`
- `parse_args` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:229`
- `ensure_clamav` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:270`
- `run_freshclam` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:282`
- `validate_inputs` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:296`
- `build_scan_opts` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:331`

### `modules/oem-system-admin.mod/rtd-mv`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-mv:57`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-mv:82`
- `file_mover` — `modules/oem-system-admin.mod/rtd-mv:186`
- `build_file_list` — `modules/oem-system-admin.mod/rtd-mv:207`
- `move_file_list` — `modules/oem-system-admin.mod/rtd-mv:219`
- `display_help` — `modules/oem-system-admin.mod/rtd-mv:236`

### `modules/oem-system-admin.mod/rtd-netuse`

- `sanitize_args_for_log` — `modules/oem-system-admin.mod/rtd-netuse:76`
- `require_option_value` — `modules/oem-system-admin.mod/rtd-netuse:104`
- `usage` — `modules/oem-system-admin.mod/rtd-netuse:114`
- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-netuse:141`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-netuse:166`
- `prompt_text` — `modules/oem-system-admin.mod/rtd-netuse:221`
- `prompt_password` — `modules/oem-system-admin.mod/rtd-netuse:236`
- `parse_yes_no` — `modules/oem-system-admin.mod/rtd-netuse:257`
- `prompt_netuse_form` — `modules/oem-system-admin.mod/rtd-netuse:268`
- `parse_args` — `modules/oem-system-admin.mod/rtd-netuse:330`
- `resolve_defaults` — `modules/oem-system-admin.mod/rtd-netuse:371`
- `create_credential_file` — `modules/oem-system-admin.mod/rtd-netuse:395`
- `cleanup_credential_file` — `modules/oem-system-admin.mod/rtd-netuse:410`
- `require_sudo_credentials` — `modules/oem-system-admin.mod/rtd-netuse:415`
- `run_admin_command` — `modules/oem-system-admin.mod/rtd-netuse:433`
- `ensure_mount_dir` — `modules/oem-system-admin.mod/rtd-netuse:441`
- `list_shares` — `modules/oem-system-admin.mod/rtd-netuse:455`
- `mount_share` — `modules/oem-system-admin.mod/rtd-netuse:481`

### `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:55`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:80`
- `main_sh` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:155`

### `modules/oem-system-admin.mod/rtd-on-notify-wait`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-on-notify-wait:67`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-on-notify-wait:92`

### `modules/oem-system-admin.mod/rtd-organize-everything`

- `dialog::clear_screen` — `modules/oem-system-admin.mod/rtd-organize-everything:72`
- `dialog` — `modules/oem-system-admin.mod/rtd-organize-everything:90`

### `modules/oem-system-admin.mod/rtd-ppa-checker`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-ppa-checker:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-ppa-checker:76`

### `modules/oem-system-admin.mod/rtd-restart-sound`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-restart-sound:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-restart-sound:77`

### `modules/oem-system-admin.mod/rtd-ssh-connection-list-local`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:53`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:78`
- `scan_local_net_ssh` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:134`
- `show_local_ssh_list` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:143`
- `get_remote_user` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:172`
- `configure_remote_user` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:185`
- `display_help` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:207`
- `parameter_check` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:224`

### `modules/oem-system-admin.mod/rtd-unrar-all`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-unrar-all:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-unrar-all:76`
- `local_help` — `modules/oem-system-admin.mod/rtd-unrar-all:131`

### `modules/oem-system-update.mod/rtd-self-update`

- `clear_update_screen` — `modules/oem-system-update.mod/rtd-self-update:20`

### `modules/oem-system-update.mod/rtd-update-system`

- `script::help` — `modules/oem-system-update.mod/rtd-update-system:62`
- `script::config_notice` — `modules/oem-system-update.mod/rtd-update-system:119`
- `script::initialize_runtime` — `modules/oem-system-update.mod/rtd-update-system:124`
- `script::show_banner` — `modules/oem-system-update.mod/rtd-update-system:141`
- `main` — `modules/oem-system-update.mod/rtd-update-system:157`
- `rtd::bootstrap_library` — `modules/oem-system-update.mod/rtd-update-system:243`
- `rtd::bootstrap_library::ok` — `modules/oem-system-update.mod/rtd-update-system:268`
- `log_item` — `modules/oem-system-update.mod/rtd-update-system:323`
- `script::offer_remove_abandoned_flatpaks` — `modules/oem-system-update.mod/rtd-update-system:329`
- `update_me` — `modules/oem-system-update.mod/rtd-update-system:431`
- `config_me` — `modules/oem-system-update.mod/rtd-update-system:529`
- `setup_me` — `modules/oem-system-update.mod/rtd-update-system:540`

### `modules/oem-ventoy.mod/rtd-ventoy-usb`

- `rtd::bootstrap_library` — `modules/oem-ventoy.mod/rtd-ventoy-usb:60`
- `rtd::bootstrap_library::ok` — `modules/oem-ventoy.mod/rtd-ventoy-usb:85`
- `usage` — `modules/oem-ventoy.mod/rtd-ventoy-usb:140`
- `trace` — `modules/oem-ventoy.mod/rtd-ventoy-usb:184`
- `require_value` — `modules/oem-ventoy.mod/rtd-ventoy-usb:188`
- `set_default_dest` — `modules/oem-ventoy.mod/rtd-ventoy-usb:199`
- `require_dialog` — `modules/oem-ventoy.mod/rtd-ventoy-usb:211`
- `ui_notice` — `modules/oem-ventoy.mod/rtd-ventoy-usb:223`
- `ui_confirm` — `modules/oem-ventoy.mod/rtd-ventoy-usb:233`
- `normalize_device` — `modules/oem-ventoy.mod/rtd-ventoy-usb:247`
- `device_summary` — `modules/oem-ventoy.mod/rtd-ventoy-usb:260`
- `init_logging` — `modules/oem-ventoy.mod/rtd-ventoy-usb:294`
- `parse_args` — `modules/oem-ventoy.mod/rtd-ventoy-usb:303`
- `graphical_ventoy_frontend` — `modules/oem-ventoy.mod/rtd-ventoy-usb:387`
- `gtk_frontend_ready` — `modules/oem-ventoy.mod/rtd-ventoy-usb:401`
- `install_python_gtk_dependencies` — `modules/oem-ventoy.mod/rtd-ventoy-usb:406`
- `should_launch_gui` — `modules/oem-ventoy.mod/rtd-ventoy-usb:427`
- `launch_gui` — `modules/oem-ventoy.mod/rtd-ventoy-usb:454`
- `ui_select_action` — `modules/oem-ventoy.mod/rtd-ventoy-usb:469`
- `resolve_target_device` — `modules/oem-ventoy.mod/rtd-ventoy-usb:524`
- `build_setup_args` — `modules/oem-ventoy.mod/rtd-ventoy-usb:546`
- `build_confirm_message` — `modules/oem-ventoy.mod/rtd-ventoy-usb:561`
- `run_setup` — `modules/oem-ventoy.mod/rtd-ventoy-usb:595`
- `main` — `modules/oem-ventoy.mod/rtd-ventoy-usb:618`

### `modules/oem-ventoy.mod/ventoy-usb-gtk.py`

- `sanitize` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:61`
- `human_size` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:65`
- `removable_devices` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:78`
- `VentoyWindow` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:118`
- `main` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:583`

### `modules/rtd-ai-chat.mod/chatgpt.sh`

- `usage` — `modules/rtd-ai-chat.mod/chatgpt.sh:45`
- `handle_error` — `modules/rtd-ai-chat.mod/chatgpt.sh:97`
- `list_models` — `modules/rtd-ai-chat.mod/chatgpt.sh:107`
- `request_to_completions` — `modules/rtd-ai-chat.mod/chatgpt.sh:118`
- `request_to_image` — `modules/rtd-ai-chat.mod/chatgpt.sh:135`
- `request_to_chat` — `modules/rtd-ai-chat.mod/chatgpt.sh:150`
- `build_chat_context` — `modules/rtd-ai-chat.mod/chatgpt.sh:173`
- `escape` — `modules/rtd-ai-chat.mod/chatgpt.sh:182`
- `maintain_chat_context` — `modules/rtd-ai-chat.mod/chatgpt.sh:192`
- `build_user_chat_message` — `modules/rtd-ai-chat.mod/chatgpt.sh:210`
- `add_assistant_response_to_chat_message` — `modules/rtd-ai-chat.mod/chatgpt.sh:224`

### `modules/rtd-ai-chat.mod/rtd-ai-chat`

- `rtd::bootstrap_library` — `modules/rtd-ai-chat.mod/rtd-ai-chat:70`
- `rtd::bootstrap_library::ok` — `modules/rtd-ai-chat.mod/rtd-ai-chat:95`
- `rtd_ai_chat::usage` — `modules/rtd-ai-chat.mod/rtd-ai-chat:151`
- `rtd_ai_chat::parse_args` — `modules/rtd-ai-chat.mod/rtd-ai-chat:183`
- `rtd_ai_chat::load_configured_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:220`
- `rtd_ai_chat::save_default_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:231`
- `rtd_ai_chat::has_ollama` — `modules/rtd-ai-chat.mod/rtd-ai-chat:238`
- `rtd_ai_chat::ollama_responds` — `modules/rtd-ai-chat.mod/rtd-ai-chat:242`
- `rtd_ai_chat::install_ollama` — `modules/rtd-ai-chat.mod/rtd-ai-chat:247`
- `rtd_ai_chat::model_is_installed` — `modules/rtd-ai-chat.mod/rtd-ai-chat:273`
- `rtd_ai_chat::ensure_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:282`
- `rtd_ai_chat::resolve_chatgpt_fallback` — `modules/rtd-ai-chat.mod/rtd-ai-chat:289`
- `rtd_ai_chat::run_remote_fallback` — `modules/rtd-ai-chat.mod/rtd-ai-chat:300`
- `rtd_ai_chat::capture_stdin_prompt` — `modules/rtd-ai-chat.mod/rtd-ai-chat:320`
- `rtd_ai_chat::run_local` — `modules/rtd-ai-chat.mod/rtd-ai-chat:328`
- `rtd_ai_chat::main` — `modules/rtd-ai-chat.mod/rtd-ai-chat:357`

### `modules/rtd-check-sec.mod/rtd-check-sec`

- `version` — `modules/rtd-check-sec.mod/rtd-check-sec:110`
- `help` — `modules/rtd-check-sec.mod/rtd-check-sec:116`
- `command_exists` — `modules/rtd-check-sec.mod/rtd-check-sec:138`
- `root_privs` — `modules/rtd-check-sec.mod/rtd-check-sec:143`
- `isNumeric` — `modules/rtd-check-sec.mod/rtd-check-sec:152`
- `isString` — `modules/rtd-check-sec.mod/rtd-check-sec:157`
- `filecheck` — `modules/rtd-check-sec.mod/rtd-check-sec:162`
- `proccheck` — `modules/rtd-check-sec.mod/rtd-check-sec:216`
- `libcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:289`
- `aslrcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:304`
- `nxcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:343`
- `kernelcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:352`
- `FS_libc_check` — `modules/rtd-check-sec.mod/rtd-check-sec:503`
- `FS_binary_check` — `modules/rtd-check-sec.mod/rtd-check-sec:515`
- `FS_comparison` — `modules/rtd-check-sec.mod/rtd-check-sec:529`
- `FS_summary` — `modules/rtd-check-sec.mod/rtd-check-sec:556`

### `modules/rtd-vpn-router.mod/rtd-start-vpn-router`

- `usage` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:97`
- `rtd::bootstrap_library` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:136`
- `rtd::bootstrap_library::ok` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:161`
- `initialize_runtime_user` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:216`
- `initialize_script` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:224`
- `cleanup` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:255`
- `require_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:259`
- `install_software` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:265`
- `ensure_optional_package` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:269`
- `vendor_download_and_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:276`
- `install_systemd_service` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:282`
- `find_active_newtork_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:333`
- `derive_local_network` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:344`
- `find_active_bridge_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:359`
- `wait_for_vpn_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:384`
- `setup_routing_for_vpn` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:399`
- `get_codename` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:455`
- `install_nordvpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:467`
- `ensure_mullvad_repo` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:483`
- `ensure_protonvpn_repo` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:499`
- `install_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:508`
- `detect_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:528`
- `protonvpn_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:549`
- `prompt_vpn_country` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:557`
- `connect_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:584`
- `check_menu_availability` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:623`
- `choose_vpn_to_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:633`
- `run_vpn` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:651`
- `ensure_monitor_tool` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:676`
- `write_monitor_readme` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:700`
- `append_monitor_log` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:720`
- `bandwidth_monitor_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:732`
- `process_monitor_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:742`
- `start_byobu_monitoring` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:750`
- `start_monitoring` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:770`
- `vpn_router_service_is_active` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:793`
- `monitor_existing_service_only` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:798`
- `start_existing_service_monitor` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:805`
- `err_vpn_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:814`
- `err_no_menu_system_available` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:824`
- `err_no_menu_system_found` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:832`
- `main` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:857`

### `modules/setup-whonix.mod/rtd-setup-whonix.sh`

- `die` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:42`
- `init_paths` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:52`
- `set_source_urls` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:59`
- `parse_args` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:67`
- `rtd::bootstrap_library` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:87`
- `rtd::bootstrap_library::ok` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:112`
- `ensure_deps` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:168`
- `add_user_groups` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:185`
- `start_default_net` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:198`
- `sanity_check` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:205`
- `main` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:211`

### `modules/simple-support-tool.mod/rtd-simple-support-tool`

- `rtd::bootstrap_library` — `modules/simple-support-tool.mod/rtd-simple-support-tool:82`
- `rtd::bootstrap_library::ok` — `modules/simple-support-tool.mod/rtd-simple-support-tool:107`
- `rtd_support_widget` — `modules/simple-support-tool.mod/rtd-simple-support-tool:164`
- `rtd_support_dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:170`
- `rtd_support_select_ui` — `modules/simple-support-tool.mod/rtd-simple-support-tool:205`
- `dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:215`
- `dialog::ensure_menu_command` — `modules/simple-support-tool.mod/rtd-simple-support-tool:216`
- `rtd_ui::backend` — `modules/simple-support-tool.mod/rtd-simple-support-tool:217`
- `pause::for_input` — `modules/simple-support-tool.mod/rtd-simple-support-tool:218`
- `dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:228`
- `rtd_support_report` — `modules/simple-support-tool.mod/rtd-simple-support-tool:237`
- `rtd_support_execute` — `modules/simple-support-tool.mod/rtd-simple-support-tool:244`
- `rtd_support_console` — `modules/simple-support-tool.mod/rtd-simple-support-tool:253`
- `rtd_support_updates` — `modules/simple-support-tool.mod/rtd-simple-support-tool:269`
- `rtd_support_follow` — `modules/simple-support-tool.mod/rtd-simple-support-tool:286`
- `display_notice` — `modules/simple-support-tool.mod/rtd-simple-support-tool:319`
- `rtd_support_manual` — `modules/simple-support-tool.mod/rtd-simple-support-tool:331`
- `show_notice_on_fist_run` — `modules/simple-support-tool.mod/rtd-simple-support-tool:376`
- `rtd_setup_choices_cli_workstation` — `modules/simple-support-tool.mod/rtd-simple-support-tool:385`
- `rtd_support_media` — `modules/simple-support-tool.mod/rtd-simple-support-tool:442`
- `rtd::find_vm_tool` — `modules/simple-support-tool.mod/rtd-simple-support-tool:472`
- `show_manage_vm_gui` — `modules/simple-support-tool.mod/rtd-simple-support-tool:503`
- `rtd_support_summary` — `modules/simple-support-tool.mod/rtd-simple-support-tool:538`
- `rtd_support_information` — `modules/simple-support-tool.mod/rtd-simple-support-tool:549`
- `rtd_support_monitor` — `modules/simple-support-tool.mod/rtd-simple-support-tool:584`
- `rtd_support_ppa` — `modules/simple-support-tool.mod/rtd-simple-support-tool:612`
- `rtd_admin_prompt` — `modules/simple-support-tool.mod/rtd-simple-support-tool:631`
- `rtd_admin_run` — `modules/simple-support-tool.mod/rtd-simple-support-tool:640`
- `rtd_admin_select` — `modules/simple-support-tool.mod/rtd-simple-support-tool:650`
- `rtd_admin_rows` — `modules/simple-support-tool.mod/rtd-simple-support-tool:655`
- `rtd_admin_details` — `modules/simple-support-tool.mod/rtd-simple-support-tool:674`
- `rtd_admin_actions` — `modules/simple-support-tool.mod/rtd-simple-support-tool:700`
- `rtd_admin_browse` — `modules/simple-support-tool.mod/rtd-simple-support-tool:723`
- `rtd_admin_services` — `modules/simple-support-tool.mod/rtd-simple-support-tool:776`
- `rtd_admin_packages` — `modules/simple-support-tool.mod/rtd-simple-support-tool:781`
- `rtd_security_confirm` — `modules/simple-support-tool.mod/rtd-simple-support-tool:801`
- `rtd_security_choose` — `modules/simple-support-tool.mod/rtd-simple-support-tool:805`
- `rtd_security_require` — `modules/simple-support-tool.mod/rtd-simple-support-tool:811`
- `rtd_security_view` — `modules/simple-support-tool.mod/rtd-simple-support-tool:823`
- `rtd_security_firewall` — `modules/simple-support-tool.mod/rtd-simple-support-tool:839`
- `rtd_security_ssh` — `modules/simple-support-tool.mod/rtd-simple-support-tool:856`
- `rtd_security_refresh` — `modules/simple-support-tool.mod/rtd-simple-support-tool:878`
- `rtd_security_scanner` — `modules/simple-support-tool.mod/rtd-simple-support-tool:890`
- `rtd_security_av` — `modules/simple-support-tool.mod/rtd-simple-support-tool:903`
- `rtd_security_bans` — `modules/simple-support-tool.mod/rtd-simple-support-tool:941`
- `rtd_security_schedule` — `modules/simple-support-tool.mod/rtd-simple-support-tool:962`
- `rtd_security_overview` — `modules/simple-support-tool.mod/rtd-simple-support-tool:980`
- `rtd_security_standalone` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1012`
- `rtd_support_security` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1028`
- `rtd_security_action` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1047`
- `rtd_support_catalog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1103`
- `rtd_support_dialog_menu` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1157`
- `rtd_support_dispatch` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1193`
- `show_main_menu` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1241`
- `rtd_support_session` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1261`
- `rtd_support_main` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1275`

### `modules/simple-support-tool.mod/rtd_support_security.py`

- `now` — `modules/simple-support-tool.mod/rtd_support_security.py:44`
- `safe` — `modules/simple-support-tool.mod/rtd_support_security.py:48`
- `run` — `modules/simple-support-tool.mod/rtd_support_security.py:52`
- `checked` — `modules/simple-support-tool.mod/rtd_support_security.py:63`
- `private_dir` — `modules/simple-support-tool.mod/rtd_support_security.py:70`
- `save` — `modules/simple-support-tool.mod/rtd_support_security.py:78`
- `record` — `modules/simple-support-tool.mod/rtd_support_security.py:88`
- `firewall` — `modules/simple-support-tool.mod/rtd_support_security.py:93`
- `advisory` — `modules/simple-support-tool.mod/rtd_support_security.py:112`
- `support_date` — `modules/simple-support-tool.mod/rtd_support_security.py:132`
- `ssh_settings` — `modules/simple-support-tool.mod/rtd_support_security.py:148`
- `ssh_events` — `modules/simple-support-tool.mod/rtd_support_security.py:152`
- `signatures` — `modules/simple-support-tool.mod/rtd_support_security.py:158`
- `baseline` — `modules/simple-support-tool.mod/rtd_support_security.py:170`
- `changes` — `modules/simple-support-tool.mod/rtd_support_security.py:192`
- `integrity` — `modules/simple-support-tool.mod/rtd_support_security.py:202`
- `assess` — `modules/simple-support-tool.mod/rtd_support_security.py:207`
- `render` — `modules/simple-support-tool.mod/rtd_support_security.py:334`
- `export` — `modules/simple-support-tool.mod/rtd_support_security.py:348`
- `details` — `modules/simple-support-tool.mod/rtd_support_security.py:364`
- `scan` — `modules/simple-support-tool.mod/rtd_support_security.py:427`
- `release` — `modules/simple-support-tool.mod/rtd_support_security.py:457`
- `jail` — `modules/simple-support-tool.mod/rtd_support_security.py:473`
- `job_paths` — `modules/simple-support-tool.mod/rtd_support_security.py:488`
- `units` — `modules/simple-support-tool.mod/rtd_support_security.py:495`
- `stop_job` — `modules/simple-support-tool.mod/rtd_support_security.py:520`
- `start_job` — `modules/simple-support-tool.mod/rtd_support_security.py:538`
- `schedule` — `modules/simple-support-tool.mod/rtd_support_security.py:564`
- `run_job` — `modules/simple-support-tool.mod/rtd_support_security.py:575`
- `guard` — `modules/simple-support-tool.mod/rtd_support_security.py:602`
- `finish` — `modules/simple-support-tool.mod/rtd_support_security.py:609`
- `grant` — `modules/simple-support-tool.mod/rtd_support_security.py:646`
- `policy_path` — `modules/simple-support-tool.mod/rtd_support_security.py:692`
- `ssh_trial` — `modules/simple-support-tool.mod/rtd_support_security.py:698`
- `main` — `modules/simple-support-tool.mod/rtd_support_security.py:735`

### `modules/simple-support-tool.mod/support_menu.py`

- `clean` — `modules/simple-support-tool.mod/support_menu.py:66`
- `stream_text` — `modules/simple-support-tool.mod/support_menu.py:70`
- `size_console` — `modules/simple-support-tool.mod/support_menu.py:76`
- `fit` — `modules/simple-support-tool.mod/support_menu.py:82`
- `move` — `modules/simple-support-tool.mod/support_menu.py:95`
- `manual_blocks` — `modules/simple-support-tool.mod/support_menu.py:105`
- `ManualSection` — `modules/simple-support-tool.mod/support_menu.py:115`
- `manual_sections` — `modules/simple-support-tool.mod/support_menu.py:134`
- `Terminal` — `modules/simple-support-tool.mod/support_menu.py:151`
- `widget` — `modules/simple-support-tool.mod/support_menu.py:632`
- `main` — `modules/simple-support-tool.mod/support_menu.py:685`

### `modules/system-user-backup.mod/rtd-oem-backup-linux-config`

- `rtd::bootstrap_library` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:84`
- `rtd::bootstrap_library::ok` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:109`
- `log_info` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:168`
- `log_status` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:169`
- `log_warn` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:170`
- `log_error` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:171`
- `ensure_rtd_library` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:177`
- `ensure_commands` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:181`
- `ensure_backup_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:197`
- `ensure_estimate_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:201`
- `ensure_profile_dependency` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:205`
- `install_gui_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:215`
- `fetch_remote_file` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:227`
- `resolve_gtk_frontend` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:243`
- `resolve_gui_backend` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:263`
- `usage` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:286`
- `profile_rows` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:311`
- `list_profiles` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:332`
- `expand_path` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:340`
- `add_existing_source` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:349`
- `add_common_excludes` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:360`
- `prepare_profile_sources` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:374`
- `csv_to_profiles` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:447`
- `estimate_bytes` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:460`
- `json_escape` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:478`
- `write_manifest` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:486`
- `create_backup` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:522`
- `gtk_frontend_ready` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:573`
- `launch_gui` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:578`
- `parse_args` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:592`
- `main` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:616`

### `modules/system-user-backup.mod/user-backup-gtk.py`

- `human_size` — `modules/system-user-backup.mod/user-backup-gtk.py:63`
- `run_text` — `modules/system-user-backup.mod/user-backup-gtk.py:73`
- `BackupWindow` — `modules/system-user-backup.mod/user-backup-gtk.py:82`
- `main` — `modules/system-user-backup.mod/user-backup-gtk.py:449`

### `modules/vm-tool.mod/rtd-vm-tool`

- `rtd::bootstrap_library` — `modules/vm-tool.mod/rtd-vm-tool:139`
- `rtd::bootstrap_library::ok` — `modules/vm-tool.mod/rtd-vm-tool:164`
- `main` — `modules/vm-tool.mod/rtd-vm-tool:231`
- `vmtool::has_graphical_session` — `modules/vm-tool.mod/rtd-vm-tool:320`
- `vmtool::has_graphical_backend` — `modules/vm-tool.mod/rtd-vm-tool:325`
- `vmtool::configure_ui_mode` — `modules/vm-tool.mod/rtd-vm-tool:330`
- `vmtool::launch_gui` — `modules/vm-tool.mod/rtd-vm-tool:376`
- `launch_byobu` — `modules/vm-tool.mod/rtd-vm-tool:396`
- `vmtool::refresh_backtitle` — `modules/vm-tool.mod/rtd-vm-tool:450`
- `vmtool::settings_file` — `modules/vm-tool.mod/rtd-vm-tool:460`
- `vmtool::load_tool_settings` — `modules/vm-tool.mod/rtd-vm-tool:478`
- `vmtool::ubuntu_version_prompt_enabled` — `modules/vm-tool.mod/rtd-vm-tool:494`
- `vmtool::configure_ubuntu_version_prompt` — `modules/vm-tool.mod/rtd-vm-tool:500`
- `display_notice` — `modules/vm-tool.mod/rtd-vm-tool:543`
- `show_notice_on_fist_run` — `modules/vm-tool.mod/rtd-vm-tool:565`
- `vmtool::cleanup_after_action` — `modules/vm-tool.mod/rtd-vm-tool:610`
- `vmtool::run_server_template_action` — `modules/vm-tool.mod/rtd-vm-tool:620`
- `vmtool::run_vdi_template_action` — `modules/vm-tool.mod/rtd-vm-tool:688`
- `vmtool::run_settings_action` — `modules/vm-tool.mod/rtd-vm-tool:839`
- `vmtool::run_maintenance_action` — `modules/vm-tool.mod/rtd-vm-tool:859`
- `vmtool::run_main_action` — `modules/vm-tool.mod/rtd-vm-tool:873`
- `manage_server_vm_templates` — `modules/vm-tool.mod/rtd-vm-tool:920`
- `manage_vdi_vm_templates` — `modules/vm-tool.mod/rtd-vm-tool:953`
- `show_settings_menu` — `modules/vm-tool.mod/rtd-vm-tool:1000`
- `show_maintenance_menu` — `modules/vm-tool.mod/rtd-vm-tool:1030`
- `vmtool::gnome_boxes_target_user` — `modules/vm-tool.mod/rtd-vm-tool:1059`
- `vmtool::gnome_boxes_target_home` — `modules/vm-tool.mod/rtd-vm-tool:1069`
- `vmtool::gnome_boxes_integration_enabled` — `modules/vm-tool.mod/rtd-vm-tool:1082`
- `vmtool::toggle_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1092`
- `vmtool::install_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1101`
- `vmtool::remove_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1195`
- `vmtool::run_cleanup_task` — `modules/vm-tool.mod/rtd-vm-tool:1250`
- `vmtool::run_qcow_cleanup` — `modules/vm-tool.mod/rtd-vm-tool:1318`
- `vmtool::run_floppy_cleanup` — `modules/vm-tool.mod/rtd-vm-tool:1329`
- `show_manage_VM_template_menu` — `modules/vm-tool.mod/rtd-vm-tool:1340`
- `vmtool::map_role_to_server_task` — `modules/vm-tool.mod/rtd-vm-tool:1371`
- `vmtool::ensure_ansible_repo` — `modules/vm-tool.mod/rtd-vm-tool:1389`
- `vmtool::build_server_role_menu` — `modules/vm-tool.mod/rtd-vm-tool:1415`
- `vmtool::prompt_cicd_options` — `modules/vm-tool.mod/rtd-vm-tool:1449`
- `vmtool::post_clone_ansible_pull` — `modules/vm-tool.mod/rtd-vm-tool:1519`
- `vmtool::wait_for_vm_stop` — `modules/vm-tool.mod/rtd-vm-tool:1542`
- `vmtool::start_stop_vm_menu` — `modules/vm-tool.mod/rtd-vm-tool:1561`
- `vmtool::show_main_menu` — `modules/vm-tool.mod/rtd-vm-tool:1655`

### `modules/vm-tool.mod/rtd-vm-tool-gtk`

- `vmtoolgtk::gui_tool` — `modules/vm-tool.mod/rtd-vm-tool-gtk:34`
- `vmtoolgtk::find_tui_script` — `modules/vm-tool.mod/rtd-vm-tool-gtk:48`
- `vmtoolgtk::show_error` — `modules/vm-tool.mod/rtd-vm-tool-gtk:67`
- `vmtoolgtk::show_info` — `modules/vm-tool.mod/rtd-vm-tool-gtk:77`
- `vmtoolgtk::log` — `modules/vm-tool.mod/rtd-vm-tool-gtk:87`
- `vmtoolgtk::with_legacy_nounset` — `modules/vm-tool.mod/rtd-vm-tool-gtk:94`
- `vmtoolgtk::prompt_yes_no` — `modules/vm-tool.mod/rtd-vm-tool-gtk:109`
- `vmtoolgtk::entry` — `modules/vm-tool.mod/rtd-vm-tool-gtk:133`
- `vmtoolgtk::show_about` — `modules/vm-tool.mod/rtd-vm-tool-gtk:155`
- `vmtoolgtk::show_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:172`
- `vmtoolgtk::find_terminal_emulator` — `modules/vm-tool.mod/rtd-vm-tool-gtk:232`
- `vmtoolgtk::terminal_candidates` — `modules/vm-tool.mod/rtd-vm-tool-gtk:243`
- `vmtoolgtk::terminal_is_usable` — `modules/vm-tool.mod/rtd-vm-tool-gtk:260`
- `vmtoolgtk::find_terminal_font` — `modules/vm-tool.mod/rtd-vm-tool-gtk:280`
- `vmtoolgtk::parse_args` — `modules/vm-tool.mod/rtd-vm-tool-gtk:306`
- `vmtoolgtk::launch_terminal_payload` — `modules/vm-tool.mod/rtd-vm-tool-gtk:334`
- `vmtoolgtk::launch_tui_action` — `modules/vm-tool.mod/rtd-vm-tool-gtk:412`
- `vmtoolgtk::start_stop_vm_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:446`
- `vmtoolgtk::select_clone_template` — `modules/vm-tool.mod/rtd-vm-tool-gtk:534`
- `vmtoolgtk::prompt_cicd_options` — `modules/vm-tool.mod/rtd-vm-tool-gtk:595`
- `vmtoolgtk::run_clone_with_progress` — `modules/vm-tool.mod/rtd-vm-tool-gtk:701`
- `vmtoolgtk::clone_server_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:784`
- `vmtoolgtk::clone_vdi_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:797`
- `vmtoolgtk::show_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:809`
- `vmtoolgtk::show_server_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:826`
- `vmtoolgtk::show_vdi_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:854`
- `vmtoolgtk::show_settings_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:896`
- `vmtoolgtk::show_maintenance_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:921`
- `vmtoolgtk::show_main_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:949`
- `vmtoolgtk::main` — `modules/vm-tool.mod/rtd-vm-tool-gtk:990`

### `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1`

- `Get-WinUtilCheckBoxes` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:42`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:47`
- `Get-WinUtilDarkMode` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:94`
- `Get-WinUtilInstallerProcess` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:110`
- `Install-WinUtilChoco` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:128`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:133`
- `Install-WinUtilProgramWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:158`
- `Install-WinUtilWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:186`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:191`
- `Invoke-WinUtilScript` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:254`
- `Invoke-WinUtilTweaks` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:280`
- `Remove-WinUtilAPPX` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:337`
- `Set-WinUtilDNS` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:371`
- `Set-WinUtilRegistry` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:403`
- `Set-WinUtilScheduledTask` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:443`
- `Set-WinUtilService` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:483`
- `Test-WinUtilPackageManager` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:526`
- `Update-WinUtilProgramWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:553`
- `Invoke-WPFButton` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:575`
- `Invoke-WPFControlPanel` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:624`
- `Invoke-WPFDarkMode` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:642`
- `Invoke-WPFFeatureInstall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:675`
- `Invoke-WPFFixesUpdate` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:731`
- `Invoke-WPFFormVariables` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:842`
- `Invoke-WPFImpex` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:879`
- `Invoke-WPFInstall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:916`
- `Invoke-WPFInstallUpgrade` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:968`
- `Invoke-WPFPanelAutologin` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:995`
- `Invoke-WPFPanelDISM` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1005`
- `Invoke-WPFPresets` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1018`
- `Invoke-WPFRunspace` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1049`
- `Invoke-WPFTab` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1122`
- `Invoke-WPFtweaksbutton` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1146`
- `Invoke-WPFUltimatePerformance` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1186`
- `Invoke-WPFundoall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1216`
- `Invoke-WPFUpdatesdefault` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1406`
- `Invoke-WPFUpdatesdisable` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1451`
- `Invoke-WPFUpdatessecurity` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1483`

### `modules/windows.mod/_secure_windows.ps1`

- `Import-GPOs` — `modules/windows.mod/_secure_windows.ps1:161`
- `Set-SecureConfig` — `modules/windows.mod/_secure_windows.ps1:361`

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

- `README.md` — documentation, 105 lines, 7362 bytes

### `core`

- `core/Media_files/rtd-bootstrap-gui-banner.png` — image, 709083 bytes
- `core/Media_files/rtd-folder.svg` — image, 22 lines, 1279 bytes
- `core/README.md` — documentation, 465 lines, 27423 bytes
- `core/_branding.info` — shell, 373 lines, 18376 bytes
- `core/_locations.info` — shell, 267 lines, 17386 bytes
- `core/_rtd_library` — shell, 36763 lines, 1387582 bytes
- `core/_rtd_recipies.info` — shell, 1306 lines, 55605 bytes
- `core/generate-repository-index.py` — python, 327 lines, 13771 bytes
- `core/image/README/1683618476060.png` — image, 80526 bytes
- `core/image/README/1683618508270.png` — image, 63582 bytes
- `core/image/README/1683622846033.png` — image, 166051 bytes
- `core/image/README/1683623896061.png` — image, 134725 bytes
- `core/image/README/1683625615788.png` — image, 110799 bytes
- `core/image/README/term-lib-help.png` — image, 83984 bytes
- `core/image/terminal.ico` — image, 71 lines, 7872 bytes
- `core/rtd-bootstrap-library.sh` — shell, 82 lines, 3646 bytes
- `core/rtd-login-setup.sh` — shell, 22 lines, 1068 bytes
- `core/rtd-oem-enable-config.sh` — shell, 63 lines, 2851 bytes
- `core/rtd-oem-linux-config.sh` — shell, 42 lines, 1740 bytes
- `core/rtd-oem-windows-setup.ps1` — powershell, 2148 lines, 93970 bytes
- `core/rtd-vm-template-finalize-linux.sh` — shell, 283 lines, 11627 bytes
- `core/rtd_install.py` — python, 526 lines, 26145 bytes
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
- `core/software/build.py` — python, 268 lines, 13887 bytes
- `core/software/catalog.json` — json, 2279 lines, 51697 bytes
- `core/software/handlers.sh` — shell, 645 lines, 31724 bytes
- `core/software/packages.yaml` — yaml, 199 lines, 8891 bytes
- `core/software/recipes.yaml` — yaml, 637 lines, 20601 bytes
- `core/sync-module-bootstraps.py` — python, 60 lines, 2205 bytes
- `core/tests/test_automated_kde.py` — python, 253 lines, 11658 bytes
- `core/tests/test_bundle_manager.py` — python, 444 lines, 20788 bytes
- `core/tests/test_cloud_config.py` — python, 104 lines, 4753 bytes
- `core/tests/test_compression_recipe.py` — python, 58 lines, 2710 bytes
- `core/tests/test_debian_oem.py` — python, 89 lines, 4126 bytes
- `core/tests/test_fedora_oem.py` — python, 128 lines, 6640 bytes
- `core/tests/test_install_media_cleanup.py` — python, 102 lines, 4197 bytes
- `core/tests/test_iso_workspace_safety.py` — python, 148 lines, 6694 bytes
- `core/tests/test_library_deprecations.py` — python, 188 lines, 10882 bytes
- `core/tests/test_library_gtk_native.py` — python, 169 lines, 7550 bytes
- `core/tests/test_library_help.py` — python, 334 lines, 14696 bytes
- `core/tests/test_library_loading.py` — python, 387 lines, 17128 bytes
- `core/tests/test_library_logging.py` — python, 102 lines, 4161 bytes
- `core/tests/test_login_setup.py` — python, 124 lines, 5718 bytes
- `core/tests/test_media_resources.py` — python, 311 lines, 15965 bytes
- `core/tests/test_media_safety.py` — python, 151 lines, 8116 bytes
- `core/tests/test_module_bootstrap.py` — python, 184 lines, 9367 bytes
- `core/tests/test_native_package_policy.py` — python, 92 lines, 3857 bytes
- `core/tests/test_oem_handoff.py` — python, 101 lines, 4437 bytes
- `core/tests/test_oem_themes.py` — python, 162 lines, 7058 bytes
- `core/tests/test_operation_results.py` — python, 207 lines, 11417 bytes
- `core/tests/test_shared_workflows.py` — python, 92 lines, 4380 bytes
- `core/tests/test_software_catalog.py` — python, 234 lines, 10982 bytes
- `core/tests/test_split_install.py` — python, 582 lines, 34160 bytes
- `core/tests/test_support_manual.py` — python, 89 lines, 3671 bytes
- `core/tests/test_support_security.py` — python, 288 lines, 14314 bytes
- `core/tests/test_support_ui.py` — python, 292 lines, 12523 bytes
- `core/tests/test_suse_bootstrap.py` — python, 185 lines, 11018 bytes
- `core/tests/test_update_dialog_native.py` — python, 130 lines, 5666 bytes
- `core/tests/test_update_results.py` — python, 269 lines, 15500 bytes
- `core/tests/test_user_guides.py` — python, 49 lines, 2023 bytes
- `core/tests/test_vdi_lifecycle.py` — python, 235 lines, 12216 bytes
- `core/tests/test_workflow_routes.py` — python, 596 lines, 30480 bytes
- `core/tests/zenity_gtk_probe.c` — c, 157 lines, 6649 bytes

### `docs`

- `docs/ARCHITECTURE.md` — documentation, 126 lines, 9314 bytes
- `docs/BACKUP_AND_MEDIA.md` — documentation, 134 lines, 11518 bytes
- `docs/CATALOG_MIGRATION.tsv` — tsv, 497 lines, 22357 bytes
- `docs/DEPLOYMENT.md` — documentation, 70 lines, 10575 bytes
- `docs/DESKTOP.md` — documentation, 3 lines, 685 bytes
- `docs/GETTING_STARTED.md` — documentation, 32 lines, 2247 bytes
- `docs/ICON_DESIGN.md` — documentation, 29 lines, 4146 bytes
- `docs/MAINTENANCE.md` — documentation, 81 lines, 8427 bytes
- `docs/MORE_TOOLS.md` — documentation, 71 lines, 9397 bytes
- `docs/REPOSITORY_SPLIT_INVENTORY.csv` — csv, 338 lines, 21770 bytes
- `docs/REPOSITORY_SPLIT_PLAN.md` — documentation, 163 lines, 39225 bytes
- `docs/RTD_LIBRARY_COMPATIBILITY.md` — documentation, 110 lines, 10465 bytes
- `docs/RTD_LIBRARY_REVIEW.md` — documentation, 766 lines, 79539 bytes
- `docs/RTD_LIBRARY_USAGE.csv` — csv, 419 lines, 95611 bytes
- `docs/TOOLS.md` — documentation, 107 lines, 8914 bytes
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

- `modules/README.md` — documentation, 38 lines, 3169 bytes
- `modules/Security-tool.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/Security-tool.mod/Media_files/Screenshot.png` — image, 61455 bytes
- `modules/Security-tool.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/Security-tool.mod/README.md` — documentation, 61 lines, 2275 bytes
- `modules/Security-tool.mod/rtd-security-tool` — shell, 256 lines, 9110 bytes
- `modules/Security-tool.mod/tools.json` — json, 3 lines, 30 bytes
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
- `modules/macos-kvm.mod/macos-kvm-gtk.py` — python, 507 lines, 20914 bytes
- `modules/macos-kvm.mod/rtd-macos-kvm` — shell, 319 lines, 12261 bytes
- `modules/macos-kvm.mod/rtd-macos-kvm-gui` — shell, 252 lines, 10568 bytes
- `modules/macos-kvm.mod/tools.json` — json, 9 lines, 185 bytes
- `modules/minecraft-server-manager.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/minecraft-server-manager.mod/Media_files/Scr1.png` — image, 273241 bytes
- `modules/minecraft-server-manager.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/minecraft-server-manager.mod/Media_files/header.png` — image, 486099 bytes
- `modules/minecraft-server-manager.mod/Media_files/sys5.ico` — image, 129854 bytes
- `modules/minecraft-server-manager.mod/README.md` — documentation, 29 lines, 1472 bytes
- `modules/minecraft-server-manager.mod/_config.yml` — yml, 1 lines, 29 bytes
- `modules/minecraft-server-manager.mod/rtd-minecraft-server` — shell, 490 lines, 16772 bytes
- `modules/minecraft-server-manager.mod/tools.json` — json, 3 lines, 33 bytes
- `modules/nordvpn-manager.mod/LICENSE.md` — documentation, 662 lines, 34521 bytes
- `modules/nordvpn-manager.mod/Media_files/CMD.png` — image, 87578 bytes
- `modules/nordvpn-manager.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/nordvpn-manager.mod/Media_files/sys3.ico` — image, 83096 bytes
- `modules/nordvpn-manager.mod/README.md` — documentation, 27 lines, 1466 bytes
- `modules/nordvpn-manager.mod/index.md` — documentation, 20 lines, 729 bytes
- `modules/nordvpn-manager.mod/rtd-nordvpn` — shell, 288 lines, 10377 bytes
- `modules/nordvpn-manager.mod/tools.json` — json, 3 lines, 24 bytes
- `modules/oem-bundle-manager.mod/Media_files/rtd-oem-bundle-manager.svg` — image, 51 lines, 2637 bytes
- `modules/oem-bundle-manager.mod/README.md` — documentation, 74 lines, 6822 bytes
- `modules/oem-bundle-manager.mod/bundle-actions.sh` — shell, 634 lines, 22425 bytes
- `modules/oem-bundle-manager.mod/bundle_manager.py` — python, 704 lines, 31915 bytes
- `modules/oem-bundle-manager.mod/image/README/1679592243988.png` — image, 22623 bytes
- `modules/oem-bundle-manager.mod/image/README/install.png` — image, 208666 bytes
- `modules/oem-bundle-manager.mod/image/README/main.png` — image, 207900 bytes
- `modules/oem-bundle-manager.mod/image/README/oem-setup.png` — image, 181796 bytes
- `modules/oem-bundle-manager.mod/image/README/recipe.png` — image, 171519 bytes
- `modules/oem-bundle-manager.mod/image/README/remove.png` — image, 178093 bytes
- `modules/oem-bundle-manager.mod/image/banner.png` — image, 406373 bytes
- `modules/oem-bundle-manager.mod/image/runtime-data.png` — image, 2160521 bytes
- `modules/oem-bundle-manager.mod/image/sideimage.png` — image, 161263 bytes
- `modules/oem-bundle-manager.mod/image/software.ico` — image, 94697 bytes
- `modules/oem-bundle-manager.mod/recipe_catalog.py` — python, 286 lines, 12799 bytes
- `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager` — shell, 403 lines, 16806 bytes
- `modules/oem-bundle-manager.mod/rtd-software` — file, 125 lines, 6070 bytes
- `modules/oem-bundle-manager.mod/tools.json` — json, 9 lines, 202 bytes
- `modules/oem-system-admin.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/oem-system-admin.mod/README.md` — documentation, 45 lines, 2729 bytes
- `modules/oem-system-admin.mod/rtd-7z-all-files-here` — shell, 174 lines, 7936 bytes
- `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here` — shell, 175 lines, 7983 bytes
- `modules/oem-system-admin.mod/rtd-7z-encrypt-this` — shell, 177 lines, 8019 bytes
- `modules/oem-system-admin.mod/rtd-7z-this` — shell, 196 lines, 7950 bytes
- `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem` — shell, 196 lines, 9229 bytes
- `modules/oem-system-admin.mod/rtd-burniso` — shell, 179 lines, 7634 bytes
- `modules/oem-system-admin.mod/rtd-clear-zombie` — shell, 166 lines, 7251 bytes
- `modules/oem-system-admin.mod/rtd-clear_iptables` — shell, 169 lines, 7246 bytes
- `modules/oem-system-admin.mod/rtd-deb-cleanup` — shell, 253 lines, 9687 bytes
- `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs` — shell, 168 lines, 7221 bytes
- `modules/oem-system-admin.mod/rtd-get-Windows-product-key` — shell, 146 lines, 6436 bytes
- `modules/oem-system-admin.mod/rtd-internet-location` — shell, 165 lines, 7373 bytes
- `modules/oem-system-admin.mod/rtd-join-avi` — shell, 179 lines, 7560 bytes
- `modules/oem-system-admin.mod/rtd-make-bootable-cd` — shell, 331 lines, 12982 bytes
- `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive` — shell, 153 lines, 7053 bytes
- `modules/oem-system-admin.mod/rtd-make-swap` — shell, 155 lines, 7045 bytes
- `modules/oem-system-admin.mod/rtd-malware-scan` — shell, 161 lines, 6992 bytes
- `modules/oem-system-admin.mod/rtd-malware-scan-HOME` — shell, 391 lines, 12521 bytes
- `modules/oem-system-admin.mod/rtd-mv` — shell, 264 lines, 10310 bytes
- `modules/oem-system-admin.mod/rtd-netuse` — shell, 615 lines, 19753 bytes
- `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover` — shell, 181 lines, 7863 bytes
- `modules/oem-system-admin.mod/rtd-on-notify-wait` — shell, 178 lines, 8339 bytes
- `modules/oem-system-admin.mod/rtd-organize-everything` — shell, 154 lines, 6271 bytes
- `modules/oem-system-admin.mod/rtd-ppa-checker` — shell, 155 lines, 6882 bytes
- `modules/oem-system-admin.mod/rtd-restart-sound` — shell, 152 lines, 6946 bytes
- `modules/oem-system-admin.mod/rtd-ssh-connection-list-local` — shell, 251 lines, 10011 bytes
- `modules/oem-system-admin.mod/rtd-unrar-all` — shell, 163 lines, 7061 bytes
- `modules/oem-system-admin.mod/tools.json` — json, 29 lines, 784 bytes
- `modules/oem-system-update.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot0.png` — image, 34722 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot1.png` — image, 140870 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot2.png` — image, 80243 bytes
- `modules/oem-system-update.mod/README.md` — documentation, 37 lines, 1682 bytes
- `modules/oem-system-update.mod/rtd-self-update` — shell, 57 lines, 2131 bytes
- `modules/oem-system-update.mod/rtd-update-system` — shell, 589 lines, 20760 bytes
- `modules/oem-system-update.mod/tools.json` — json, 4 lines, 55 bytes
- `modules/oem-ventoy.mod/Media_files/ScrRTDVtGui.png` — image, 86550 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-commercial.png` — image, 94671 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-oem.png` — image, 102002 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-oss.png` — image, 99409 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-tools.png` — image, 95197 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot.png` — image, 91725 bytes
- `modules/oem-ventoy.mod/Media_files/rtd-ventoy-background-1024x768.png` — image, 82532 bytes
- `modules/oem-ventoy.mod/Media_files/rtd-ventoy-usb.svg` — image, 24 lines, 1296 bytes
- `modules/oem-ventoy.mod/README.md` — documentation, 84 lines, 4003 bytes
- `modules/oem-ventoy.mod/USAGE.md` — documentation, 129 lines, 5367 bytes
- `modules/oem-ventoy.mod/rtd-ventoy-usb` — shell, 679 lines, 22955 bytes
- `modules/oem-ventoy.mod/tools.json` — json, 10 lines, 185 bytes
- `modules/oem-ventoy.mod/ventoy-usb-gtk.py` — python, 593 lines, 24687 bytes
- `modules/rtd-ai-chat.mod/README.md` — documentation, 54 lines, 1986 bytes
- `modules/rtd-ai-chat.mod/chatgpt.sh` — shell, 484 lines, 16995 bytes
- `modules/rtd-ai-chat.mod/rtd-ai-chat` — shell, 398 lines, 14839 bytes
- `modules/rtd-ai-chat.mod/tools.json` — json, 3 lines, 24 bytes
- `modules/rtd-check-sec.mod/README.md` — documentation, 45 lines, 1267 bytes
- `modules/rtd-check-sec.mod/rtd-check-sec` — shell, 900 lines, 32353 bytes
- `modules/rtd-check-sec.mod/tools.json` — json, 3 lines, 26 bytes
- `modules/rtd-vpn-router.mod/LICENSE.md` — documentation, 675 lines, 35142 bytes
- `modules/rtd-vpn-router.mod/Media_files/Scr1.png` — image, 271556 bytes
- `modules/rtd-vpn-router.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/rtd-vpn-router.mod/README.md` — documentation, 69 lines, 4055 bytes
- `modules/rtd-vpn-router.mod/rtd-start-vpn-router` — shell, 876 lines, 29097 bytes
- `modules/rtd-vpn-router.mod/tools.json` — json, 3 lines, 33 bytes
- `modules/setup-whonix.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/setup-whonix.mod/Media_files/Screenshot.png` — image, 163443 bytes
- `modules/setup-whonix.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/setup-whonix.mod/README.md` — documentation, 83 lines, 4079 bytes
- `modules/setup-whonix.mod/rtd-setup-whonix.sh` — shell, 236 lines, 9813 bytes
- `modules/setup-whonix.mod/tools.json` — shell, 3 lines, 32 bytes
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
- `modules/simple-support-tool.mod/rtd-simple-support-tool` — shell, 1338 lines, 60155 bytes
- `modules/simple-support-tool.mod/rtd_support_security.py` — python, 784 lines, 37358 bytes
- `modules/simple-support-tool.mod/support_menu.py` — python, 736 lines, 34847 bytes
- `modules/simple-support-tool.mod/tools.json` — json, 3 lines, 36 bytes
- `modules/system-user-backup.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/system-user-backup.mod/Media_files/Screenshot-main.png` — image, 102056 bytes
- `modules/system-user-backup.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/system-user-backup.mod/Media_files/rtd-oem-backup-linux-config.svg` — image, 24 lines, 1386 bytes
- `modules/system-user-backup.mod/Media_files/sys0.ico` — image, 199251 bytes
- `modules/system-user-backup.mod/README.md` — documentation, 145 lines, 5172 bytes
- `modules/system-user-backup.mod/rtd-oem-backup-linux-config` — shell, 636 lines, 24477 bytes
- `modules/system-user-backup.mod/tools.json` — json, 10 lines, 205 bytes
- `modules/system-user-backup.mod/user-backup-gtk.py` — python, 456 lines, 18958 bytes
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
- `modules/vm-tool.mod/rtd-vm-tool` — shell, 1709 lines, 59369 bytes
- `modules/vm-tool.mod/rtd-vm-tool-gtk` — shell, 1064 lines, 34653 bytes
- `modules/vm-tool.mod/tools.json` — json, 11 lines, 191 bytes
- `modules/windows.mod/Media_files/Screenshot-Initial-install.png` — image, 106127 bytes
- `modules/windows.mod/Media_files/Screenshot-tweaks.png` — image, 225307 bytes
- `modules/windows.mod/README.md` — documentation, 80 lines, 3766 bytes
- `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1` — powershell, 3934 lines, 158719 bytes
- `modules/windows.mod/_KMS.zip` — archive, 49411 bytes
- `modules/windows.mod/_secure_windows.ps1` — powershell, 3046 lines, 249472 bytes
