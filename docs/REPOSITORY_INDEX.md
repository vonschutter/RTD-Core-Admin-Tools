# RTD-Core-Admin-Tools Repository Index

This generated catalog is the routing layer for repository work. Search it first, then open only the listed source files and symbols needed for the task.

Snapshot: commit `df7aa31` with working-tree changes; 295 indexed paths; 1293 extracted code symbols. `docs/REPOSITORY_INDEX.md` excludes itself from counts.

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
3. Define bundles and selectable applications in `core/_rtd_recipies.info`. See [the recipe guide](../modules/oem-bundle-manager.mod/README.md#add-a-bundle-by-editing-one-file). Register commands in each module’s `*tools.json`.
4. Reuse `_branding.info`, shared media, and existing GTK/TUI launch patterns instead of copying constants or assets.
5. Check sibling modules and their README before introducing another frontend or dependency wrapper.

## Repository Shape

| Area | Paths | Role |
| --- | ---: | --- |
| `.gitignore` | 1 | Git ignore policy. |
| `LICENSE` | 1 | Repository license text. |
| `LICENSE.md` | 1 | License documentation. |
| `README.md` | 1 | Primary user documentation and task routing. |
| `core` | 66 | Shared implementation, OEM flows, metadata, signatures, and core media. |
| `docs` | 19 | Getting-started, tool-reference, use-case, and generated repository documentation. |
| `media_files` | 26 | Repository-wide screenshots and branding assets. |
| `modules` | 180 | User-facing tools, compatibility commands, and module-local assets/docs. |

### File kinds

archive: 1, c: 1, csv: 2, documentation: 49, image: 113, json: 14, metadata: 2, powershell: 3, python: 43, shell: 57, signature: 9, yml: 1

## Core Sources

| Source | Lines | Symbols | Purpose |
| --- | ---: | ---: | --- |
| [`core/_rtd_library`](../core/_rtd_library) | 35796 | 487 | Shared Bash API: platform, package, desktop, security, media, and VM functions. |
| [`core/_rtd_recipies.info`](../core/_rtd_recipies.info) | 1271 | 43 | Software bundle recipes consumed by the bundle managers. |
| [`core/_locations.info`](../core/_locations.info) | 267 | 0 | Locations and upstream defaults. |
| [`core/_branding.info`](../core/_branding.info) | 373 | 0 | Shared product names, paths, URLs, and presentation defaults. |
| [`core/rtd-login-setup.sh`](../core/rtd-login-setup.sh) | 121 | 2 | Install and repair RTD login greetings and local-only X11 startup. |
| [`core/rtd-oem-enable-config.sh`](../core/rtd-oem-enable-config.sh) | 291 | 7 | Register and configure RTD during automated Linux installs. |
| [`core/rtd-oem-linux-config.sh`](../core/rtd-oem-linux-config.sh) | 278 | 3 | Linux OEM workstation/server/VM configuration entry point. |
| [`core/rtd-vm-template-finalize-linux.sh`](../core/rtd-vm-template-finalize-linux.sh) | 283 | 12 | Install default bundles and reseal Linux VM templates. |
| [`core/rtd-oem-windows-setup.ps1`](../core/rtd-oem-windows-setup.ps1) | 2148 | 60 | Windows OEM setup and KVM guest integration. |

## Module Map

| Module | Entry points | Purpose |
| --- | --- | --- |
| [Security-tool.mod](../modules/Security-tool.mod/README.md) | `rtd-security-tool` | Interactive security auditing and hardening actions. |
| [macos-kvm.mod](../modules/macos-kvm.mod/README.md) | `rtd-macos-kvm`, `rtd-macos-kvm-gui` | Prepare and define macOS recovery VMs on QEMU/KVM. |
| [minecraft-server-manager.mod](../modules/minecraft-server-manager.mod/README.md) | `rtd-minecraft-server` | Launch and monitor a dedicated Minecraft server. |
| [nordvpn-manager.mod](../modules/nordvpn-manager.mod/README.md) | `rtd-nordvpn` | Dialog wrapper for common NordVPN CLI operations. |
| [oem-bundle-manager.mod](../modules/oem-bundle-manager.mod/README.md) | `rtd-oem-bundle-manager`, `rtd-oem-bundle-manager-legacy` | Install or remove capabilities and individual applications. |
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

- `display_gui` — `core/_rtd_library:669`
- `dialog::clear_screen` — `core/_rtd_library:693`
- `dialog::ensure_menu_command` — `core/_rtd_library:736`
- `dialog::run` — `core/_rtd_library:773`
- `dialog` — `core/_rtd_library:784`
- `whiptail` — `core/_rtd_library:819`
- `dialog::configured` — `core/_rtd_library:825`
- `dialog::check_menu_availability` — `core/_rtd_library:840`
- `rtd_ui::backend` — `core/_rtd_library:877`
- `rtd_ui::message` — `core/_rtd_library:926`
- `rtd_ui::text_file` — `core/_rtd_library:973`
- `rtd_ui::yes_no` — `core/_rtd_library:1025`
- `rtd_ui::form` — `core/_rtd_library:1072`
- `rtd_ui::input` — `core/_rtd_library:1167`
- `rtd_ui::menu` — `core/_rtd_library:1219`
- `rtd_ui::checklist` — `core/_rtd_library:1299`
- `dialog::display_cmd_output` — `core/_rtd_library:1376`
- `dialog::copy_file_progress` — `core/_rtd_library:1404`
- `dialog::copy_with_progress` — `core/_rtd_library:1550`
- `dialog::display_notice` — `core/_rtd_library:1591`
- `dialog::display_error` — `core/_rtd_library:1624`
- `dialog::display_summary_message` — `core/_rtd_library:1657`
- `dialog::display_result` — `core/_rtd_library:1702`
- `dialog::prompt_yes_no` — `core/_rtd_library:1741`
- `yad::display_cmd_output` — `core/_rtd_library:1817`
- `yad::display_progressbar_pulsating` — `core/_rtd_library:1870`
- `zenity::display_info` — `core/_rtd_library:1913`
- `yad::display_info` — `core/_rtd_library:1947`
- `zenity::display_url` — `core/_rtd_library:1981`
- `yad::display_url` — `core/_rtd_library:2018`
- `zenity::display_file` — `core/_rtd_library:2056`
- `yad::display_file` — `core/_rtd_library:2092`
- `term::animate_while_command` — `core/_rtd_library:2127`
- `term::configure_tty_console_font` — `core/_rtd_library:2185`
- `term::configure_tty_console_font::usage` — `core/_rtd_library:2235`
- `term::configure_tty_console_font::find_font` — `core/_rtd_library:2309`
- `term::start_animation` — `core/_rtd_library:2463`
- `term::stop_animation` — `core/_rtd_library:2523`
- `term::task_exec_list_output` — `core/_rtd_library:2550`
- `term::err_no_menu_system_found` — `core/_rtd_library:2606`
- `network::check_inet_access` — `core/_rtd_library:2685`
- `network::get_oem_test_ips` — `core/_rtd_library:2754`
- `network::whats_my_ipinfo` — `core/_rtd_library:2770`
- `network::whats_my_external_ip` — `core/_rtd_library:2859`
- `network::rsync_upload` — `core/_rtd_library:2924`
- `network::rsync_download` — `core/_rtd_library:3050`
- `dependency::command_exists` — `core/_rtd_library:3224`
- `sudo` — `core/_rtd_library:3319`
- `system::package_candidates_for_command` — `core/_rtd_library:3358`
- `dependency::current_desktop` — `core/_rtd_library:3388`
- `dependency::desktop` — `core/_rtd_library:3460`
- `desktop::apply_user_tweaks` — `core/_rtd_library:3546`
- `dependency::os_linux` — `core/_rtd_library:3649`
- `dependency::find_local` — `core/_rtd_library:3721`
- `dependency::source_file` — `core/_rtd_library:3762`
- `dependency::search_local` — `core/_rtd_library:3777`
- `dependency::file` — `core/_rtd_library:3786`
- `dialog::build_backtitle` — `core/_rtd_library:3834`
- `dependency::check_hardware_virtualization_support` — `core/_rtd_library:3858`
- `check_hardware_virtualization_support::_log_status` — `core/_rtd_library:3896`
- `check_hardware_virtualization_support::_log_error` — `core/_rtd_library:3904`
- `dependency::check_if_running_in_vm` — `core/_rtd_library:3972`
- `check_if_running_in_vm::_log_status` — `core/_rtd_library:4010`
- `check_if_running_in_vm::_log_error` — `core/_rtd_library:4018`
- `dependency::virtualization` — `core/_rtd_library:4057`
- `dependency::virtualization_log_status` — `core/_rtd_library:4097`
- `dependency::virtualization_log_error` — `core/_rtd_library:4105`
- `dependency::virtualization::_record_failure` — `core/_rtd_library:4118`
- `dependency::virtualization::_unit_exists` — `core/_rtd_library:4126`
- `dependency::virtualization::_enable_unit` — `core/_rtd_library:4130`
- `oem::task::iso::create_workspace` — `core/_rtd_library:4374`
- `oem::task::iso::cleanup_workspace` — `core/_rtd_library:4387`
- `system::prepare_environment_for_iso_creation` — `core/_rtd_library:4401`
- `oem::task::iso::fetch_url` — `core/_rtd_library:4619`
- `oem::task::iso::sanitize_label` — `core/_rtd_library:4643`
- `oem::task::iso::sanitize_volume_id` — `core/_rtd_library:4663`
- `oem::task::iso::format_output_name` — `core/_rtd_library:4685`
- `oem::task::iso::find_cached_iso` — `core/_rtd_library:4711`
- `oem::task::iso::escape_ere` — `core/_rtd_library:4753`
- `oem::task::iso::prepare_keyring` — `core/_rtd_library:4769`
- `oem::task::iso::update_md5sum_entries` — `core/_rtd_library:4820`
- `oem::task::iso::collect_boot_cfg_paths` — `core/_rtd_library:4851`
- `oem::task::iso::inject_preseed_boot_params` — `core/_rtd_library:4898`
- `oem::task::iso::tweak_autoinstall_menu_labels` — `core/_rtd_library:5024`
- `oem::task::iso::inject_initrd` — `core/_rtd_library:5085`
- `oem::task::iso::rebuild_initrd_simple` — `core/_rtd_library:5817`
- `oem::task::iso::force_ubiquity_preseed` — `core/_rtd_library:6090`
- `oem::task::iso::download_url` — `core/_rtd_library:6159`
- `oem::task::iso::resolve_ubuntu_iso` — `core/_rtd_library:6198`
- `oem::task::iso::verify_ubuntu_iso` — `core/_rtd_library:6381`
- `oem::task::iso::resolve_debian_iso` — `core/_rtd_library:6453`
- `oem::task::iso::verify_debian_iso` — `core/_rtd_library:6641`
- `oem::task::iso::resolve_debian_netinst` — `core/_rtd_library:6713`
- `oem::task::iso::extract_iso` — `core/_rtd_library:6730`
- `oem::task::iso::_extract_iso_into_owned_directory` — `core/_rtd_library:6756`
- `oem::task::iso::extract_efi_boot_image` — `core/_rtd_library:6925`
- `oem::task::iso::detect_boot_args` — `core/_rtd_library:7014`
- `oem::task::iso::repack_iso` — `core/_rtd_library:7134`
- `oem::task::iso::post_build_menu` — `core/_rtd_library:7293`
- `oem::task::iso::ensure_grub_splash_fallback` — `core/_rtd_library:7370`
- `oem::task::debian::tweak_boot_cfg` — `core/_rtd_library:7403`
- `oem::task::debian::inject_initrd` — `core/_rtd_library:7441`
- `oem::task::ubuntu::inject_cloud_config` — `core/_rtd_library:7459`
- `oem::task::auto_install_iso_debian` — `core/_rtd_library:7550`
- `oem::task::auto_install_iso_ubuntu` — `core/_rtd_library:7649`
- `oem::task::auto_install_iso_zorin` — `core/_rtd_library:7857`
- `oem::task::auto_install_iso_windows` — `core/_rtd_library:8068`
- `system::download_and_manipulate_iso_debian` — `core/_rtd_library:8278`
- `system::create_iso_image_debian` — `core/_rtd_library:8284`
- `system::detect_session` — `core/_rtd_library:8412`
- `system::laptop_detect` — `core/_rtd_library:8450`
- `system::laptop_detect::_log` — `core/_rtd_library:8522`
- `system::preseed_to_ubuntu_ks_cfg` — `core/_rtd_library:8666`
- `system::make_preseed_cfg` — `core/_rtd_library:8698`
- `system::generate_cloudconfig` — `core/_rtd_library:8807`
- `system::generate_ks_cfg_file` — `core/_rtd_library:8987`
- `system::generate_autoyast_file` — `core/_rtd_library:9165`
- `system::install_missing_commands` — `core/_rtd_library:9271`
- `system::keyboard_set_layout` — `core/_rtd_library:9453`
- `system::check_file_limits` — `core/_rtd_library:9622`
- `system::check_file_limits::spinner` — `core/_rtd_library:9666`
- `system::distribution_type` — `core/_rtd_library:9724`
- `system::check_required_variables` — `core/_rtd_library:9885`
- `system::find_vm_bridge_gemini` — `core/_rtd_library:9951`
- `system::find_vm_bridge` — `core/_rtd_library:9958`
- `system::restart_sound` — `core/_rtd_library:10053`
- `system::remove_old_kernel` — `core/_rtd_library:10088`
- `system::oem_autounlock_disk` — `core/_rtd_library:10151`
- `system::get_Windows_Product_Key` — `core/_rtd_library:10216`
- `system::wait_for_internet_availability` — `core/_rtd_library:10234`
- `system::io_on_notify_wait` — `core/_rtd_library:10328`
- `system::display_spinner` — `core/_rtd_library:10372`
- `_spinner` — `core/_rtd_library:10384`
- `_start_spinner` — `core/_rtd_library:10437`
- `_stop_spinner` — `core/_rtd_library:10445`
- `system::add_or_remove_login_script` — `core/_rtd_library:10460`
- `_create_autostart_file` — `core/_rtd_library:10501`
- `_remove_autostart_file` — `core/_rtd_library:10547`
- `util::validate_heredoc_tabs_only` — `core/_rtd_library:10580`
- `system::update_config` — `core/_rtd_library:10640`
- `system::read_config` — `core/_rtd_library:10686`
- `system::generate_report_disk_space_used_by_directory` — `core/_rtd_library:10719`
- `system::toggle_oem_auto_login` — `core/_rtd_library:10759`
- `__toggle_dm_autologin` — `core/_rtd_library:10812`
- `system::configure_local_xhost` — `core/_rtd_library:10934`
- `system::set_oem_elevated_privilege_gui` — `core/_rtd_library:10951`
- `system::preserve_graphical_session_environment` — `core/_rtd_library:11072`
- `system::toggle_oem_auto_elevated_privilege` — `core/_rtd_library:11157`
- `system::make_system_recovery_partition` — `core/_rtd_library:11274`
- `system::run_command_in_gnome_user_session` — `core/_rtd_library:11340`
- `system::rtd_oem_reseal::_virtualization_context` — `core/_rtd_library:11382`
- `system::rtd_oem_reseal::_install_guest_additions` — `core/_rtd_library:11408`
- `system::rtd_oem_reseal::_prepare_ubuntu_graphical` — `core/_rtd_library:11527`
- `system::rtd_oem_reseal::_prepare_gdm_first_user` — `core/_rtd_library:11598`
- `system::rtd_oem_reseal::_prepare_ubuntu_like` — `core/_rtd_library:11716`
- `system::rtd_oem_reseal::_prepare_debian` — `core/_rtd_library:11730`
- `system::rtd_oem_reseal::_prepare_fedora` — `core/_rtd_library:11781`
- `system::rtd_oem_reseal::_complete_gdm_first_user` — `core/_rtd_library:11816`
- `system::rtd_oem_reseal::_prepare_suse` — `core/_rtd_library:11825`
- `system::rtd_oem_reseal::_finalize_shutdown` — `core/_rtd_library:11917`
- `system::rtd_oem_reseal` — `core/_rtd_library:11977`
- `system::create_swapfile` — `core/_rtd_library:12047`
- `system::create_swapfile::usage_mesage` — `core/_rtd_library:12084`
- `system::tune_system_power_profile` — `core/_rtd_library:12142`
- `system::rtd_oem_find_live_release` — `core/_rtd_library:12199`
- `system::validate_parameters` — `core/_rtd_library:12310`
- `system::optimize_harddrive` — `core/_rtd_library:12351`
- `_set_scheduler` — `core/_rtd_library:12365`
- `system::optimize_startup` — `core/_rtd_library:12433`
- `system::cleanup_and_finish` — `core/_rtd_library:12459`
- `github::clone_repo_user` — `core/_rtd_library:12505`
- `github::list_all_user_repositories` — `core/_rtd_library:12531`
- `oem::rtd_reset_default_environment_config` — `core/_rtd_library:12555`
- `oem::distro_release_upgrade` — `core/_rtd_library:12647`
- `oem::remove_non_western_latin_fonts` — `core/_rtd_library:12797`
- `oem::deploy_themes` — `core/_rtd_library:12828`
- `oem::register_all_tools` — `core/_rtd_library:12882`
- `oem::rtd_tools_make_launchers` — `core/_rtd_library:12890`
- `oem::rtd_tools_make_launchers_from_locations` — `core/_rtd_library:12894`
- `oem::create_single_launcher` — `core/_rtd_library:12898`
- `oem::check_boot_splash_screen_enable` — `core/_rtd_library:12903`
- `oem::setup_brand_splash_screen` — `core/_rtd_library:12924`
- `gnome::set_tilix_ui_tweaks_for_user` — `core/_rtd_library:13106`
- `gnome::set_power_configuraton_for_user` — `core/_rtd_library:13262`
- `gnome::set_better_font_smoothing_for_user` — `core/_rtd_library:13292`
- `gnome::set_better_usability_for_user` — `core/_rtd_library:13312`
- `gnome::configure_dash_to_dock` — `core/_rtd_library:13333`
- `gnome::configure_dash_to_panel` — `core/_rtd_library:13369`
- `gnome::configure_nautilus` — `core/_rtd_library:13427`
- `gnome::organize_overlay_menu` — `core/_rtd_library:13447`
- `gnome::_apply_gtk4_theme` — `core/_rtd_library:13496`
- `gnome::_reset_ui_theme_settings` — `core/_rtd_library:13524`
- `gnome::ensure_window_buttons_visible` — `core/_rtd_library:13551`
- `gnome::_reload_shell_theme` — `core/_rtd_library:13568`
- `gnome::set_ui_common_tweaks_for_user` — `core/_rtd_library:13587`
- `gnome::_apply_terminal_preferences` — `core/_rtd_library:13602`
- `gnome::set_ui_tweaks_for_user` — `core/_rtd_library:13665`
- `gnome::set_basic_extensions_enabled` — `core/_rtd_library:13694`
- `gnome::set_startup_sound` — `core/_rtd_library:13804`
- `desktop::enable_firefox_pip_global` — `core/_rtd_library:14079`
- `gnome::set_ui_tweak_no_media_error` — `core/_rtd_library:14187`
- `gnome::set_ui_mac_tweaks_for_user` — `core/_rtd_library:14220`
- `gnome::set_ui_win10_tweaks_for_user` — `core/_rtd_library:14307`
- `gnome::set_ui_corporate_crisp_tweaks_for_user` — `core/_rtd_library:14393`
- `gnome::set_ui_moca_tweaks_for_user` — `core/_rtd_library:14483`
- `oem::register_wallpapers_for_gnome` — `core/_rtd_library:14550`
- `rtd_oem_turn_on_gui_network_management` — `core/_rtd_library:14602`
- `system::_enable_service` — `core/_rtd_library:14624`
- `system::ensure_directory_exists` — `core/_rtd_library:14677`
- `system::_disable_service` — `core/_rtd_library:14696`
- `system::prepare_ubuntu_desktop_networking` — `core/_rtd_library:14804`
- `system::_turn_on_gui_network_management` — `core/_rtd_library:14877`
- `add_gnome3_favorite_app` — `core/_rtd_library:14990`
- `kde::set_wallpaper` — `core/_rtd_library:15016`
- `kde::_kwriteconfig_cmd` — `core/_rtd_library:15087`
- `kde::_list_desktop_themes` — `core/_rtd_library:15105`
- `kde::_desktop_theme_exists` — `core/_rtd_library:15121`
- `kde::_default_desktop_theme` — `core/_rtd_library:15135`
- `kde::_plasma_version_major` — `core/_rtd_library:15158`
- `kde::_reload_shell` — `core/_rtd_library:15174`
- `kde::set_global_look_and_feel` — `core/_rtd_library:15215`
- `kde::set_font_preferences` — `core/_rtd_library:15257`
- `kde::set_color_scheme` — `core/_rtd_library:15285`
- `kde::set_icon_theme` — `core/_rtd_library:15335`
- `kde::set_cursor_theme` — `core/_rtd_library:15384`
- `kde::set_layout_panel` — `core/_rtd_library:15440`
- `kde::tune_fonts_antialias` — `core/_rtd_library:15486`
- `kde::apply_window_rules` — `core/_rtd_library:15524`
- `kde::set_startup_apps` — `core/_rtd_library:15590`
- `media::_block_ancestry` — `core/_rtd_library:15645`
- `media::_path_ancestry` — `core/_rtd_library:15665`
- `media::validate_disk` — `core/_rtd_library:15690`
- `media::exclude_source_disk` — `core/_rtd_library:15733`
- `media::validate_iso_target` — `core/_rtd_library:15746`
- `media::write_iso` — `core/_rtd_library:15761`
- `create_physical_media_from_iso` — `core/_rtd_library:15787`
- `util::add_iso_to_ventoy` — `core/_rtd_library:15815`
- `util::add_iso_to_ventoy::build_device_list` — `core/_rtd_library:15846`
- `oem::ventoy::resolve_latest_version` — `core/_rtd_library:15949`
- `oem::ventoy::download` — `core/_rtd_library:16005`
- `oem::ventoy::select_usb_device` — `core/_rtd_library:16113`
- `oem::ventoy::select_usb_device::build_list` — `core/_rtd_library:16147`
- `oem::ventoy::wipe_device` — `core/_rtd_library:16250`
- `oem::ventoy::unmount_device_partitions` — `core/_rtd_library:16285`
- `oem::ventoy::refresh_device_partitions` — `core/_rtd_library:16307`
- `oem::ventoy::create_usb` — `core/_rtd_library:16345`
- `oem::ventoy::detect_data_partition` — `core/_rtd_library:16508`
- `oem::ventoy::create_ext4_data_partition` — `core/_rtd_library:16592`
- `oem::ventoy::install_legacy_bios_fallback` — `core/_rtd_library:16636`
- `oem::ventoy::prepare_folders` — `core/_rtd_library:16694`
- `oem::ventoy::classify_iso` — `core/_rtd_library:16726`
- `oem::ventoy::copy_isos` — `core/_rtd_library:16757`
- `oem::ventoy::write_partition_title` — `core/_rtd_library:16907`
- `oem::ventoy::find_rtd_theme_background` — `core/_rtd_library:16946`
- `oem::ventoy::install_rtd_theme_assets` — `core/_rtd_library:16965`
- `oem::ventoy::write_menu_theme` — `core/_rtd_library:17002`
- `oem::ventoy::write_control_config` — `core/_rtd_library:17103`
- `oem::ventoy::brand_media` — `core/_rtd_library:17153`
- `oem::ventoy::setup_usb` — `core/_rtd_library:17180`
- `_rtd_ventoy_cleanup` — `core/_rtd_library:17211`
- `rtd_oem_ubuntu_auto_install_iso_builder` — `core/_rtd_library:17354`
- `system::process_vm_opt_args` — `core/_rtd_library:17364`
- `system::find_download_ubuntu_iso` — `core/_rtd_library:17430`
- `system::create_physical_media_from_ubuntu_iso` — `core/_rtd_library:17478`
- `cleanup` — `core/_rtd_library:17502`
- `log` — `core/_rtd_library:17510`
- `die` — `core/_rtd_library:17514`
- `usage` — `core/_rtd_library:17524`
- `tool::_compress_7z_items` — `core/_rtd_library:17713`
- `tool::_compress_7z_item_should_store` — `core/_rtd_library:17828`
- `tool::_format_elapsed_time` — `core/_rtd_library:17860`
- `tool::_compress_selected_items` — `core/_rtd_library:17889`
- `tool::compress_all_items_here` — `core/_rtd_library:17934`
- `tool::compress_provided_items` — `core/_rtd_library:17999`
- `tool::recompress_all_items_in_folder` — `core/_rtd_library:18043`
- `tool::recompress_provided_items` — `core/_rtd_library:18122`
- `tool::up_2_date` — `core/_rtd_library:18188`
- `tool::test_iso_boot_media` — `core/_rtd_library:18229`
- `ssh::ensure_user_ssh_key` — `core/_rtd_library:18402`
- `ssh::ensure_key_installed_on_remote` — `core/_rtd_library:18471`
- `security::encrypt_disk_with_luks` — `core/_rtd_library:18555`
- `disk::reencrypt_device` — `core/_rtd_library:18683`
- `security::enable_firewall` — `core/_rtd_library:18831`
- `security::check_if_password_pOwned` — `core/_rtd_library:18962`
- `security::scan_for_malware` — `core/_rtd_library:19014`
- `security::change_disk_pass` — `core/_rtd_library:19098`
- `security::harden_ubuntu` — `core/_rtd_library:19123`
- `security::configure_clamav` — `core/_rtd_library:19203`
- `security::configure_fail2ban` — `core/_rtd_library:19291`
- `security::configure_rkhunter` — `core/_rtd_library:19400`
- `security::configure_auditd` — `core/_rtd_library:19481`
- `security::configure_auditd::ensure_audit_rules_dir` — `core/_rtd_library:19517`
- `security::sysctl_hardening` — `core/_rtd_library:19560`
- `security::secure_password_policy` — `core/_rtd_library:19652`
- `security::install_AIDE` — `core/_rtd_library:19706`
- `security::ensure_admin` — `core/_rtd_library:19751`
- `software::package_kit::add_package` — `core/_rtd_library:19988`
- `software::package_kit::remove_package` — `core/_rtd_library:20045`
- `software::list_bundles` — `core/_rtd_library:20072`
- `software::ensure_gnome_software_store_available` — `core/_rtd_library:20153`
- `software::refresh_flatpak_desktop_registration` — `core/_rtd_library:20212`
- `software::ensure_flatpak_package_managment` — `core/_rtd_library:20331`
- `software::enable_extra_repos` — `core/_rtd_library:20431`
- `software::offer_reboot_if_required` — `core/_rtd_library:20497`
- `software::updates_installed_today::native` — `core/_rtd_library:20611`
- `software::updates_installed_today::snap` — `core/_rtd_library:20664`
- `software::updates_installed_today::flatpak` — `core/_rtd_library:20681`
- `software::_flatpak_cmd` — `core/_rtd_library:20701`
- `software::_flatpak_filter_advisories` — `core/_rtd_library:20770`
- `software::update_flatpaks` — `core/_rtd_library:20827`
- `software::flatpak_list_eol_apps` — `core/_rtd_library:20927`
- `software::report_updates_installed_today` — `core/_rtd_library:20960`
- `software::show_updates_installed_today` — `core/_rtd_library:20989`
- `software::_update_native_packages` — `core/_rtd_library:21016`
- `software::_update_apt_packages` — `core/_rtd_library:21055`
- `software::_update_channel` — `core/_rtd_library:21082`
- `software::_update_progress` — `core/_rtd_library:21109`
- `software::stream_updates` — `core/_rtd_library:21127`
- `software::update_system_txt` — `core/_rtd_library:21163`
- `software::update_all_ui` — `core/_rtd_library:21191`
- `software::from_flathub.org` — `core/_rtd_library:21260`
- `software::from_snapcraft.io` — `core/_rtd_library:21389`
- `software::from_snapcraft.io::_cleanup_tmp` — `core/_rtd_library:21440`
- `software::from_snapcraft.io::_install_snap` — `core/_rtd_library:21448`
- `software::add_software_task` — `core/_rtd_library:21550`
- `software::ensure_restricted_codecs` — `core/_rtd_library:21578`
- `software::vendor_download_and_install` — `core/_rtd_library:21613`
- `fetch_file` — `core/_rtd_library:21633`
- `software::is_native_package_available` — `core/_rtd_library:21704`
- `InstallSoftwareFromRepo` — `core/_rtd_library:21798`
- `display_message` — `core/_rtd_library:21822`
- `software::determine_package_name_from_dnf_command` — `core/_rtd_library:21847`
- `software::determine_package_name_from_cmd` — `core/_rtd_library:21870`
- `software::add_native_package` — `core/_rtd_library:21937`
- `software::native_management_availability_check` — `core/_rtd_library:22101`
- `software::ensure_snap_package_managment` — `core/_rtd_library:22177`
- `software::zypper_add_repo` — `core/_rtd_library:22343`
- `software::is_native_package_installed` — `core/_rtd_library:22403`
- `software::set_install_command` — `core/_rtd_library:22495`
- `software::add_gnome_extensions` — `core/_rtd_library:22562`
- `software::check_native_package_dependency` — `core/_rtd_library:22655`
- `software::rtd_ppa_checker` — `core/_rtd_library:22738`
- `software::remove_native_software_package` — `core/_rtd_library:22798`
- `system::determine_logfile` — `core/_rtd_library:22894`
- `system::log_item` — `core/_rtd_library:23020`
- `software::update_system` — `core/_rtd_library:23052`
- `display_software_installation_choices_gtk` — `core/_rtd_library:23065`
- `software::display_bundle_install_choices_gtk` — `core/_rtd_library:23098`
- `run_bundle_install` — `core/_rtd_library:23206`
- `software::display_bundle_removal_choices_gtk` — `core/_rtd_library:23264`
- `run_bundle_uninstall` — `core/_rtd_library:23339`
- `rtd_server_setup_choices_services` — `core/_rtd_library:23375`
- `rtd_server_setup_choices_productivity` — `core/_rtd_library:23463`
- `oem::setup_choices_server` — `core/_rtd_library:23529`
- `debian::download_iso` — `core/_rtd_library:23559`
- `oem::task::iso::resolve_fedora_iso` — `core/_rtd_library:23657`
- `oem::task::iso::verify_fedora_iso` — `core/_rtd_library:23894`
- `fedora::download_iso` — `core/_rtd_library:23962`
- `oem::task::iso::resolve_opensuse_iso` — `core/_rtd_library:24084`
- `oem::task::iso::verify_opensuse_iso` — `core/_rtd_library:24278`
- `opensuse::download_iso` — `core/_rtd_library:24357`
- `ubuntu::enable_plymouth_theme` — `core/_rtd_library:24456`
- `ubuntu::get_target_version` — `core/_rtd_library:24518`
- `ubuntu::get_latest_release_version` — `core/_rtd_library:24774`
- `ubuntu::download_iso` — `core/_rtd_library:24844`
- `macoskvm::normalize_installer_version` — `core/_rtd_library:24949`
- `macoskvm::normalize_modern_installer_version` — `core/_rtd_library:24981`
- `macoskvm::is_modern_installer_version` — `core/_rtd_library:25009`
- `macoskvm::version_label` — `core/_rtd_library:25023`
- `macoskvm::check_modern_host_requirements` — `core/_rtd_library:25048`
- `macoskvm::ensure_installer_dependencies` — `core/_rtd_library:25096`
- `macoskvm::ensure_vm_dependencies` — `core/_rtd_library:25138`
- `macoskvm::stage_boot_assets` — `core/_rtd_library:25227`
- `macoskvm::ensure_system_disk` — `core/_rtd_library:25418`
- `macoskvm::fetch_modern_installer_image` — `core/_rtd_library:25494`
- `macoskvm::fetch_installer_image` — `core/_rtd_library:25635`
- `macoskvm::define_vm` — `core/_rtd_library:25817`
- `macoskvm::prepare_host` — `core/_rtd_library:26176`
- `kvm::util::validate_vm_name` — `core/_rtd_library:26456`
- `kvm::util::set_vm_name` — `core/_rtd_library:26477`
- `kvm::util::config_label` — `core/_rtd_library:26607`
- `kvm::util::read_common_options` — `core/_rtd_library:26648`
- `kvm::util::read_distro_options` — `core/_rtd_library:26772`
- `kvm::util::read_distro_options::process_all_params` — `core/_rtd_library:26844`
- `kvm::get_vm_config_preferences` — `core/_rtd_library:27163`
- `kvm::get_vm_size_preferences` — `core/_rtd_library:27347`
- `kvm::get_kali_iso` — `core/_rtd_library:27521`
- `mint::get_mint_lmde_iso` — `core/_rtd_library:27620`
- `kvm::get_almalinux_boot_iso` — `core/_rtd_library:27679`
- `kvm::get_fedora_workstation_iso` — `core/_rtd_library:27767`
- `kvm::get_zorin_iso` — `core/_rtd_library:27820`
- `kvm__get_zorin_iso__get_latest_directory` — `core/_rtd_library:27861`
- `kvm__get_zorin_iso__get_highest_version_file` — `core/_rtd_library:27881`
- `kvm__get_zorin_iso__download_file` — `core/_rtd_library:27904`
- `kvm::mount_local_folder_to_guest` — `core/_rtd_library:28089`
- `kvm::create_expanding_vm_hardisk` — `core/_rtd_library:28234`
- `kvm::wait_for_domain_definition` — `core/_rtd_library:28313`
- `kvm::wait_for_domain_start` — `core/_rtd_library:28361`
- `kvm::cleanup_unused_qcow_images` — `core/_rtd_library:28437`
- `kvm::cleanup_virtual_floppy_images` — `core/_rtd_library:28538`
- `kvm::make_vm_now_from_fedora_org` — `core/_rtd_library:28609`
- `kvm::make_vm_now_from_redhat_com` — `core/_rtd_library:28804`
- `kvm::make_vm_now_from_opensuse_org` — `core/_rtd_library:28957`
- `kvm::make_vm_now_from_debian_org` — `core/_rtd_library:29097`
- `kvm::make_vm_now_from_kali_org` — `core/_rtd_library:29283`
- `kvm::make_vm_now_from_zorin` — `core/_rtd_library:29413`
- `kvm::make_vm_now_from_ubuntu_com` — `core/_rtd_library:29618`
- `kvm::make_vm_now_from_microsoft` — `core/_rtd_library:30102`
- `kvm::backup_all_running_vm` — `core/_rtd_library:30386`
- `kvm::backup_all_running_vm::do_vm_backup` — `core/_rtd_library:30411`
- `kvm::template_metadata_dir` — `core/_rtd_library:30503`
- `kvm::template_metadata_safe_name` — `core/_rtd_library:30507`
- `kvm::template_metadata_json_escape` — `core/_rtd_library:30515`
- `kvm::template_metadata_path` — `core/_rtd_library:30525`
- `kvm::template_metadata_write` — `core/_rtd_library:30530`
- `kvm::template_metadata_read_label` — `core/_rtd_library:30577`
- `kvm::clone_template_vm::_build_customize_args` — `core/_rtd_library:30608`
- `kvm::clone_template_vm::_format_name_component` — `core/_rtd_library:30671`
- `kvm::clone_template_vm::_display_template_label` — `core/_rtd_library:30700`
- `kvm::clone_template_vm::_remove_install_media_from_config` — `core/_rtd_library:30726`
- `kvm::clone_template_vm::_clone_from_category` — `core/_rtd_library:30800`
- `kvm::clone_server_template_vm` — `core/_rtd_library:31072`
- `kvm::clone_vdi_template_vm` — `core/_rtd_library:31102`
- `kvm::cicd::_render_extra_vars` — `core/_rtd_library:31132`
- `kvm::cicd::_render_user_data` — `core/_rtd_library:31172`
- `kvm::cicd::_render_meta_data` — `core/_rtd_library:31215`
- `kvm::cicd::_create_nocloud_iso` — `core/_rtd_library:31232`
- `kvm::cicd::configure_vm_with_ansible_pull` — `core/_rtd_library:31264`
- `whonix::init_context` — `core/_rtd_library:31421`
- `whonix::version_ge` — `core/_rtd_library:31468`
- `whonix::current_vm_version` — `core/_rtd_library:31487`
- `whonix::discover_bundle` — `core/_rtd_library:31511`
- `whonix::prepare_workdir` — `core/_rtd_library:31551`
- `whonix::download_with_verify` — `core/_rtd_library:31573`
- `whonix::download_bundle` — `core/_rtd_library:31608`
- `whonix::extract_archive` — `core/_rtd_library:31628`
- `whonix::detect_image_owner` — `core/_rtd_library:31673`
- `whonix::stage_images` — `core/_rtd_library:31698`
- `whonix::ensure_networks_defined` — `core/_rtd_library:31732`
- `whonix::ensure_networks_running` — `core/_rtd_library:31770`
- `whonix::add_extra_workstation` — `core/_rtd_library:31794`
- `whonix::define_vms` — `core/_rtd_library:31824`
- `whonix::maybe_skip_install` — `core/_rtd_library:31893`
- `template::preseed_cfg::early_command` — `core/_rtd_library:31984`
- `template::preseed_cfg::main` — `core/_rtd_library:32059`
- `template::preseed_cfg::auto_disk_layout` — `core/_rtd_library:32282`
- `template::preseed_cfg::expert_recipe` — `core/_rtd_library:32379`
- `template::rtd_guest_install` — `core/_rtd_library:32447`
- `template::preseed_cfg::late_command` — `core/_rtd_library:32459`
- `template::kickstart_cfg` — `core/_rtd_library:32618`
- `template::rtd_me_sh_cmd` — `core/_rtd_library:32849`
- `template::config_menu_cmd` — `core/_rtd_library:32886`
- `template::sysprep_unattend_xml` — `core/_rtd_library:33020`
- `template::autounattend_xml` — `core/_rtd_library:33085`
- `template::suse_bootstrap_stage` — `core/_rtd_library:33462`
- `template::AutoYast_xml` — `core/_rtd_library:33558`
- `template::Agama_json` — `core/_rtd_library:33779`
- `template::cloud_config` — `core/_rtd_library:34023`
- `template::minecraft_server_launcher` — `core/_rtd_library:34509`
- `term::set_colors` — `core/_rtd_library:34587`
- `pause::for_input` — `core/_rtd_library:34778`
- `pause::a_given_time` — `core/_rtd_library:34814`
- `write_host` — `core/_rtd_library:34867`
- `write_error` — `core/_rtd_library:34943`
- `write_warning` — `core/_rtd_library:34974`
- `write_status` — `core/_rtd_library:35006`
- `write_information` — `core/_rtd_library:35038`
- `library::__cache_dir` — `core/_rtd_library:35070`
- `library::__source_signature` — `core/_rtd_library:35086`
- `library::__read_documentation_source` — `core/_rtd_library:35094`
- `library::__desc_cache_file` — `core/_rtd_library:35107`
- `library::__load_desc_cache` — `core/_rtd_library:35116`
- `library::__save_desc_cache` — `core/_rtd_library:35148`
- `library::__build_header_desc_map` — `core/_rtd_library:35173`
- `library::__get_function_description` — `core/_rtd_library:35223`
- `library::list_loaded_internal_functions` — `core/_rtd_library:35233`
- `library::function_documentation` — `core/_rtd_library:35268`
- `library::show_devhelp` — `core/_rtd_library:35294`
- `library::show_devhelp_yad` — `core/_rtd_library:35331`
- `_rtd_devhelp_stop_children` — `core/_rtd_library:35338`
- `library::check_status` — `core/_rtd_library:35378`
- `library::is_ready` — `core/_rtd_library:35430`
- `library::apply_rtd_defaults` — `core/_rtd_library:35449`
- `library::envcheck_report` — `core/_rtd_library:35535`
- `library::list_loaded_software_functions` — `core/_rtd_library:35570`
- `library::list_deprecated_functions` — `core/_rtd_library:35627`
- `library::main` — `core/_rtd_library:35659`

### `core/_rtd_recipies.info`

- `recipe:_Internet_Browsing_Private` — `core/_rtd_recipies.info:83`
- `recipe:_Internet_Browsing_Corporate` — `core/_rtd_recipies.info:134`
- `recipe:_SEC:_Secure_Communication_Options` — `core/_rtd_recipies.info:147`
- `recipe:_Office:_Collaboration_and_Communicaiton` — `core/_rtd_recipies.info:163`
- `recipe:_Office:_Standard_Apps` — `core/_rtd_recipies.info:183`
- `recipe:_Office:_AI_Tools` — `core/_rtd_recipies.info:200`
- `recipe:_ADM:_Compression_Tools` — `core/_rtd_recipies.info:213`
- `recipe:_CLOUD:_Dropbox_Cloud_Storage` — `core/_rtd_recipies.info:253`
- `recipe:_CLOUD:_MEGA_Cloud_Storage` — `core/_rtd_recipies.info:280`
- `fetch_mega_file` — `core/_rtd_recipies.info:308`
- `recipe:_Office:_3D_Printing` — `core/_rtd_recipies.info:384`
- `recipe:_Office:_CAD_Software_Options` — `core/_rtd_recipies.info:396`
- `recipe:_Media:_Digital_Art_and_Imaging` — `core/_rtd_recipies.info:410`
- `recipe:_Media:_Streaming_Apps` — `core/_rtd_recipies.info:431`
- `recipe:_Media:_Streaming_Servers` — `core/_rtd_recipies.info:452`
- `recipe:_Media:_Players` — `core/_rtd_recipies.info:459`
- `recipe:_Media:_Audio_Editing_Options` — `core/_rtd_recipies.info:472`
- `recipe:_Media:_Video_Editing` — `core/_rtd_recipies.info:484`
- `recipe:_Top_Curated_Games_for_Linux` — `core/_rtd_recipies.info:530`
- `recipe:_Office:_Developer_Software` — `core/_rtd_recipies.info:599`
- `recipe:_CLOUD:_Management_Options` — `core/_rtd_recipies.info:627`
- `recipe:_Virtualization:_Desktop_Software` — `core/_rtd_recipies.info:652`
- `recipe:_Virtualization:_VirtualBox` — `core/_rtd_recipies.info:663`
- `recipe:_ADM:_Linux_Subsystem_for_Windows` — `core/_rtd_recipies.info:741`
- `recipe:_ADM:_Software_Stores` — `core/_rtd_recipies.info:781`
- `recipe:_ADM:_System_Admin_Tools` — `core/_rtd_recipies.info:795`
- `recipe:_ADM:_Advanced_Terminals` — `core/_rtd_recipies.info:845`
- `recipe:_RDP:_RustDesk_Remote_Desktop` — `core/_rtd_recipies.info:853`
- `recipe:_RDP:_Anydesk_Remote_Desktop` — `core/_rtd_recipies.info:863`
- `recipe:_RDP:_Chrome_Remote_Desktop` — `core/_rtd_recipies.info:870`
- `recipe:_RDP:_Team_Viewer_Remote_Desktop` — `core/_rtd_recipies.info:877`
- `recipe:_RDP:_Citrix_App` — `core/_rtd_recipies.info:898`
- `recipe:_RDP:_Remmina_Remote_Desktop` — `core/_rtd_recipies.info:923`
- `recipe:_SEC:_Password_Management` — `core/_rtd_recipies.info:945`
- `recipe:_SEC:_Secure_Storage` — `core/_rtd_recipies.info:955`
- `recipe:_SEC:_network_security` — `core/_rtd_recipies.info:966`
- `recipe:_SEC:_Proton_Suite_of_Ecrypted_Services` — `core/_rtd_recipies.info:978`
- `recipe:_SEC:_VPN_Software` — `core/_rtd_recipies.info:1065`
- `recipe:_OEM:_Themes_and_Tweaks` — `core/_rtd_recipies.info:1109`
- `connect_snap_theme` — `core/_rtd_recipies.info:1134`
- `sudo` — `core/_rtd_recipies.info:1193`
- `recipe:_OEM:_Restricted_Fonts` — `core/_rtd_recipies.info:1251`
- `recipe:_OEM:_Remove_non_western_latin_fonts` — `core/_rtd_recipies.info:1263`

### `core/generate-repository-index.py`

- `git` — `core/generate-repository-index.py:71`
- `repository_paths` — `core/generate-repository-index.py:75`
- `is_text` — `core/generate-repository-index.py:91`
- `read_text` — `core/generate-repository-index.py:98`
- `kind_for` — `core/generate-repository-index.py:105`
- `declarations_for` — `core/generate-repository-index.py:126`
- `entrypoints_for` — `core/generate-repository-index.py:147`
- `markdown_escape` — `core/generate-repository-index.py:154`
- `main` — `core/generate-repository-index.py:158`

### `core/rtd-app-folder.py`

- `setting` — `core/rtd-app-folder.py:12`
- `append_value` — `core/rtd-app-folder.py:18`
- `migrate_studio_shortcut` — `core/rtd-app-folder.py:28`
- `main` — `core/rtd-app-folder.py:46`

### `core/rtd-bootstrap-library.sh`

- `rtd::bootstrap_library` — `core/rtd-bootstrap-library.sh:3`
- `rtd::bootstrap_library::ok` — `core/rtd-bootstrap-library.sh:29`

### `core/rtd-login-setup.sh`

- `rtd_login::greeting` — `core/rtd-login-setup.sh:6`
- `rtd_login::configure_xhost` — `core/rtd-login-setup.sh:80`

### `core/rtd-oem-enable-config.sh`

- `main` — `core/rtd-oem-enable-config.sh:80`
- `rtd_oem_enable::json_escape` — `core/rtd-oem-enable-config.sh:171`
- `rtd_oem_enable::template_workflow_supported` — `core/rtd-oem-enable-config.sh:181`
- `rtd_oem_enable::write_template_workflow_config` — `core/rtd-oem-enable-config.sh:198`
- `wisdom_quotes_setup` — `core/rtd-oem-enable-config.sh:221`
- `configure_motd` — `core/rtd-oem-enable-config.sh:249`
- `tty_login_banner` — `core/rtd-oem-enable-config.sh:254`

### `core/rtd-oem-linux-config.sh`

- `complete_setup` — `core/rtd-oem-linux-config.sh:109`
- `oem_linux_config` — `core/rtd-oem-linux-config.sh:158`
- `oem_first_login_bundle_manager` — `core/rtd-oem-linux-config.sh:209`

### `core/rtd-oem-windows-setup.ps1`

- `New-RtdDefaultState` — `core/rtd-oem-windows-setup.ps1:106`
- `ConvertTo-RtdStateHashtable` — `core/rtd-oem-windows-setup.ps1:117`
- `Read-RtdSetupState` — `core/rtd-oem-windows-setup.ps1:138`
- `Save-RtdSetupState` — `core/rtd-oem-windows-setup.ps1:164`
- `Test-RtdStateCompleted` — `core/rtd-oem-windows-setup.ps1:175`
- `Set-RtdStateCompleted` — `core/rtd-oem-windows-setup.ps1:184`
- `Invoke-RtdDefaultOnce` — `core/rtd-oem-windows-setup.ps1:200`
- `Write-RtdLog` — `core/rtd-oem-windows-setup.ps1:238`
- `Write-RtdStep` — `core/rtd-oem-windows-setup.ps1:263`
- `Test-RtdAdmin` — `core/rtd-oem-windows-setup.ps1:279`
- `Start-RtdElevated` — `core/rtd-oem-windows-setup.ps1:287`
- `Get-RtdWindowsIdentity` — `core/rtd-oem-windows-setup.ps1:321`
- `Mount-RtdDefaultUserHive` — `core/rtd-oem-windows-setup.ps1:379`
- `Dismount-RtdDefaultUserHive` — `core/rtd-oem-windows-setup.ps1:405`
- `Initialize-RtdWindowsConfig` — `core/rtd-oem-windows-setup.ps1:426`
- `Set-RtdRegistryValue` — `core/rtd-oem-windows-setup.ps1:473`
- `Remove-RtdRegistryValue` — `core/rtd-oem-windows-setup.ps1:510`
- `Save-RtdWallpaper` — `core/rtd-oem-windows-setup.ps1:537`
- `Set-RtdCurrentUserWallpaper` — `core/rtd-oem-windows-setup.ps1:574`
- `Set-RtdDefaultUserWallpaper` — `core/rtd-oem-windows-setup.ps1:603`
- `Set-RtdWindowsWallpaper` — `core/rtd-oem-windows-setup.ps1:629`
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
- `Get-RtdLatestVirtioGuestTools` — `core/rtd-oem-windows-setup.ps1:1277`
- `Assert-RtdInstallerFile` — `core/rtd-oem-windows-setup.ps1:1337`
- `Save-RtdInstallerDownload` — `core/rtd-oem-windows-setup.ps1:1383`
- `Invoke-RtdMsiInstall` — `core/rtd-oem-windows-setup.ps1:1464`
- `Get-RtdKvmGuestComponentStatus` — `core/rtd-oem-windows-setup.ps1:1492`
- `Start-RtdKvmGuestServices` — `core/rtd-oem-windows-setup.ps1:1503`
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
- `Test-RtdPendingReboot` — `core/rtd-oem-windows-setup.ps1:1926`
- `Test-RtdSysprepRequirements` — `core/rtd-oem-windows-setup.ps1:1951`
- `Invoke-RtdSysprepReseal` — `core/rtd-oem-windows-setup.ps1:1992`
- `Complete-RtdWindowsConfig` — `core/rtd-oem-windows-setup.ps1:2036`

### `core/rtd-vm-template-finalize-linux.sh`

- `rtd_template_finalize::json_escape` — `core/rtd-vm-template-finalize-linux.sh:35`
- `rtd_template_finalize::supported` — `core/rtd-vm-template-finalize-linux.sh:45`
- `rtd_template_finalize::manual_instruction` — `core/rtd-vm-template-finalize-linux.sh:62`
- `rtd_template_finalize::full_software_update` — `core/rtd-vm-template-finalize-linux.sh:76`
- `rtd_template_finalize::run_with_progress_gui` — `core/rtd-vm-template-finalize-linux.sh:88`
- `rtd_template_finalize::run_finalization_tasks` — `core/rtd-vm-template-finalize-linux.sh:106`
- `rtd_template_finalize::configure_post_oobe_bundle_manager` — `core/rtd-vm-template-finalize-linux.sh:149`
- `rtd_template_finalize::configure_post_oobe_sudoers` — `core/rtd-vm-template-finalize-linux.sh:173`
- `rtd_template_finalize::disable_temporary_oem_autologin` — `core/rtd-vm-template-finalize-linux.sh:189`
- `rtd_template_finalize::scrub_oem_autologin` — `core/rtd-vm-template-finalize-linux.sh:197`
- `rtd_template_finalize::write_status` — `core/rtd-vm-template-finalize-linux.sh:245`
- `rtd_template_finalize::main` — `core/rtd-vm-template-finalize-linux.sh:266`

### `core/rtd_install.py`

- `menu_entries` — `core/rtd_install.py:28`
- `require` — `core/rtd_install.py:60`
- `digest` — `core/rtd_install.py:65`
- `write_json` — `core/rtd_install.py:75`
- `inside` — `core/rtd_install.py:85`
- `registry` — `core/rtd_install.py:92`
- `snapshot` — `core/rtd_install.py:127`
- `apply` — `core/rtd_install.py:136`
- `changes` — `core/rtd_install.py:154`
- `assemble` — `core/rtd_install.py:186`
- `restore` — `core/rtd_install.py:248`
- `deploy` — `core/rtd_install.py:265`
- `main` — `core/rtd_install.py:355`

### `core/rtd_support_security.py`

- `now` — `core/rtd_support_security.py:41`
- `safe` — `core/rtd_support_security.py:45`
- `run` — `core/rtd_support_security.py:49`
- `checked` — `core/rtd_support_security.py:60`
- `private_dir` — `core/rtd_support_security.py:67`
- `save` — `core/rtd_support_security.py:75`
- `record` — `core/rtd_support_security.py:85`
- `firewall` — `core/rtd_support_security.py:90`
- `advisory` — `core/rtd_support_security.py:109`
- `support_date` — `core/rtd_support_security.py:129`
- `ssh_settings` — `core/rtd_support_security.py:145`
- `ssh_events` — `core/rtd_support_security.py:149`
- `signatures` — `core/rtd_support_security.py:155`
- `baseline` — `core/rtd_support_security.py:167`
- `changes` — `core/rtd_support_security.py:189`
- `integrity` — `core/rtd_support_security.py:199`
- `assess` — `core/rtd_support_security.py:204`
- `render` — `core/rtd_support_security.py:331`
- `export` — `core/rtd_support_security.py:345`
- `details` — `core/rtd_support_security.py:361`
- `scan` — `core/rtd_support_security.py:424`
- `release` — `core/rtd_support_security.py:454`
- `jail` — `core/rtd_support_security.py:470`
- `job_paths` — `core/rtd_support_security.py:485`
- `units` — `core/rtd_support_security.py:492`
- `stop_job` — `core/rtd_support_security.py:517`
- `start_job` — `core/rtd_support_security.py:535`
- `schedule` — `core/rtd_support_security.py:561`
- `run_job` — `core/rtd_support_security.py:572`
- `guard` — `core/rtd_support_security.py:599`
- `finish` — `core/rtd_support_security.py:606`
- `grant` — `core/rtd_support_security.py:643`
- `policy_path` — `core/rtd_support_security.py:689`
- `ssh_trial` — `core/rtd_support_security.py:695`
- `main` — `core/rtd_support_security.py:732`

### `core/sync-module-bootstraps.py`

- `function_span` — `core/sync-module-bootstraps.py:13`
- `synchronize` — `core/sync-module-bootstraps.py:21`
- `main` — `core/sync-module-bootstraps.py:47`

### `core/tests/test_automated_kde.py`

- `AutomatedKdeTests` — `core/tests/test_automated_kde.py:22`

### `core/tests/test_bundle_manager.py`

- `CatalogTests` — `core/tests/test_bundle_manager.py:44`
- `WorkerTests` — `core/tests/test_bundle_manager.py:161`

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

### `core/tests/test_split_install.py`

- `git` — `core/tests/test_split_install.py:19`
- `GuestCommandTests` — `core/tests/test_split_install.py:23`
- `AppFolderTests` — `core/tests/test_split_install.py:49`
- `SplitInstallTests` — `core/tests/test_split_install.py:82`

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

- `rtd::bootstrap_library` — `modules/Security-tool.mod/rtd-security-tool:77`
- `rtd::bootstrap_library::ok` — `modules/Security-tool.mod/rtd-security-tool:104`
- `security_menu` — `modules/Security-tool.mod/rtd-security-tool:163`
- `display_help` — `modules/Security-tool.mod/rtd-security-tool:232`
- `main` — `modules/Security-tool.mod/rtd-security-tool:242`

### `modules/macos-kvm.mod/macos-kvm-gtk.py`

- `combo` — `modules/macos-kvm.mod/macos-kvm-gtk.py:94`
- `entry` — `modules/macos-kvm.mod/macos-kvm-gtk.py:102`
- `spin` — `modules/macos-kvm.mod/macos-kvm-gtk.py:108`
- `switch` — `modules/macos-kvm.mod/macos-kvm-gtk.py:115`
- `sanitize_terminal_output` — `modules/macos-kvm.mod/macos-kvm-gtk.py:122`
- `MacOSKvmWindow` — `modules/macos-kvm.mod/macos-kvm-gtk.py:127`
- `main` — `modules/macos-kvm.mod/macos-kvm-gtk.py:495`

### `modules/macos-kvm.mod/rtd-macos-kvm`

- `die` — `modules/macos-kvm.mod/rtd-macos-kvm:41`
- `rtd::bootstrap_library` — `modules/macos-kvm.mod/rtd-macos-kvm:50`
- `rtd::bootstrap_library::ok` — `modules/macos-kvm.mod/rtd-macos-kvm:76`
- `usage` — `modules/macos-kvm.mod/rtd-macos-kvm:130`
- `doctor` — `modules/macos-kvm.mod/rtd-macos-kvm:181`
- `main` — `modules/macos-kvm.mod/rtd-macos-kvm:240`

### `modules/macos-kvm.mod/rtd-macos-kvm-gui`

- `die` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:72`
- `warn` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:78`
- `info` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:83`
- `ensure_graphical_session` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:88`
- `rtd::bootstrap_library` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:106`
- `rtd::bootstrap_library::ok` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:132`
- `gtk_frontend_ready` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:186`
- `install_python_gtk_dependencies` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:193`
- `ensure_python_gtk_frontend` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:216`

### `modules/minecraft-server-manager.mod/rtd-minecraft-server`

- `dialog::clear_screen` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:47`
- `dialog` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:65`
- `check_dependencies` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:82`
- `install_software` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:103`
- `setup_minecraft_root` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:123`
- `run_minecraft_server_manager` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:141`
- `check_java` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:171`
- `find_active_network_interface` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:184`
- `minecraft_update` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:192`
- `announce.py` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:228`
- `start.sh` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:280`
- `update_gamemode` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:310`
- `server.properties` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:373`
- `eula.txt` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:425`
- `filetowrite.txt` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:436`

### `modules/nordvpn-manager.mod/rtd-nordvpn`

- `set_colors` — `modules/nordvpn-manager.mod/rtd-nordvpn:58`
- `dialog::clear_screen` — `modules/nordvpn-manager.mod/rtd-nordvpn:61`
- `run_menu` — `modules/nordvpn-manager.mod/rtd-nordvpn:79`
- `check_menu_availability` — `modules/nordvpn-manager.mod/rtd-nordvpn:98`
- `err_no_menu_system_found` — `modules/nordvpn-manager.mod/rtd-nordvpn:112`
- `install_software` — `modules/nordvpn-manager.mod/rtd-nordvpn:126`
- `err_nordvpn_install` — `modules/nordvpn-manager.mod/rtd-nordvpn:147`
- `err_no_menu_system_available` — `modules/nordvpn-manager.mod/rtd-nordvpn:155`
- `check_if_first_run` — `modules/nordvpn-manager.mod/rtd-nordvpn:165`
- `watch_vpn_connection` — `modules/nordvpn-manager.mod/rtd-nordvpn:179`
- `status_cycle` — `modules/nordvpn-manager.mod/rtd-nordvpn:183`
- `_cleanup` — `modules/nordvpn-manager.mod/rtd-nordvpn:192`
- `select_country_to_tunnel_to` — `modules/nordvpn-manager.mod/rtd-nordvpn:197`
- `run_nordvpn` — `modules/nordvpn-manager.mod/rtd-nordvpn:235`

### `modules/oem-bundle-manager.mod/bundle-actions.sh`

- `bm::platform` — `modules/oem-bundle-manager.mod/bundle-actions.sh:34`
- `bm::inventory` — `modules/oem-bundle-manager.mod/bundle-actions.sh:46`
- `bm::prefer_installed` — `modules/oem-bundle-manager.mod/bundle-actions.sh:80`
- `bm::package_key` — `modules/oem-bundle-manager.mod/bundle-actions.sh:96`
- `bm::applies_here` — `modules/oem-bundle-manager.mod/bundle-actions.sh:129`
- `bm::package_state` — `modules/oem-bundle-manager.mod/bundle-actions.sh:148`
- `bm::load` — `modules/oem-bundle-manager.mod/bundle-actions.sh:175`
- `bm::run_recipe` — `modules/oem-bundle-manager.mod/bundle-actions.sh:239`
- `bm::install` — `modules/oem-bundle-manager.mod/bundle-actions.sh:252`
- `bm::remove` — `modules/oem-bundle-manager.mod/bundle-actions.sh:290`
- `bm::verify` — `modules/oem-bundle-manager.mod/bundle-actions.sh:314`
- `bm::save_receipts` — `modules/oem-bundle-manager.mod/bundle-actions.sh:361`
- `bm::validate_selection` — `modules/oem-bundle-manager.mod/bundle-actions.sh:404`
- `bm::change_one` — `modules/oem-bundle-manager.mod/bundle-actions.sh:429`
- `bm::apply` — `modules/oem-bundle-manager.mod/bundle-actions.sh:450`

### `modules/oem-bundle-manager.mod/bundle_manager.py`

- `App` — `modules/oem-bundle-manager.mod/bundle_manager.py:24`
- `Bundle` — `modules/oem-bundle-manager.mod/bundle_manager.py:39`
- `parse_catalog` — `modules/oem-bundle-manager.mod/bundle_manager.py:56`
- `Selection` — `modules/oem-bundle-manager.mod/bundle_manager.py:74`
- `box` — `modules/oem-bundle-manager.mod/bundle_manager.py:164`
- `label` — `modules/oem-bundle-manager.mod/bundle_manager.py:171`
- `icon` — `modules/oem-bundle-manager.mod/bundle_manager.py:183`
- `button` — `modules/oem-bundle-manager.mod/bundle_manager.py:194`
- `clear` — `modules/oem-bundle-manager.mod/bundle_manager.py:206`
- `scrollbox` — `modules/oem-bundle-manager.mod/bundle_manager.py:211`
- `Panel` — `modules/oem-bundle-manager.mod/bundle_manager.py:221`
- `Manager` — `modules/oem-bundle-manager.mod/bundle_manager.py:231`

### `modules/oem-bundle-manager.mod/recipe_catalog.py`

- `Group` — `modules/oem-bundle-manager.mod/recipe_catalog.py:25`
- `display_name` — `modules/oem-bundle-manager.mod/recipe_catalog.py:33`
- `literal_apps` — `modules/oem-bundle-manager.mod/recipe_catalog.py:38`
- `declared_app` — `modules/oem-bundle-manager.mod/recipe_catalog.py:55`
- `read_recipe` — `modules/oem-bundle-manager.mod/recipe_catalog.py:69`
- `catalog` — `modules/oem-bundle-manager.mod/recipe_catalog.py:149`

### `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager`

- `rtd::bootstrap_library` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:60`
- `rtd::bootstrap_library::ok` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:86`
- `bm::default_installable_bundles` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:150`
- `bm::install_default_bundles_noninteractive` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:159`
- `bm::help` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:208`
- `bm::gtk_ready` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:221`
- `bm::prepare_gui` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:226`
- `bm::ask` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:238`
- `bm::admin_operation` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:283`
- `bm::open_desktop` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:324`
- `bm::main` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:360`

### `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy`

- `rtd::bootstrap_library` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:149`
- `rtd::bootstrap_library::ok` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:177`
- `system::ExecStart` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:231`
- `system::ExecStart::help` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:365`
- `system::open_url_in_browser` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:395`
- `main` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:464`

### `modules/oem-system-admin.mod/rtd-7z-all-files-here`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:132`

### `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:132`

### `modules/oem-system-admin.mod/rtd-7z-encrypt-this`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:53`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:79`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:133`

### `modules/oem-system-admin.mod/rtd-7z-this`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-this:56`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-this:82`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-this:136`

### `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem:76`

### `modules/oem-system-admin.mod/rtd-burniso`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-burniso:48`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-burniso:74`

### `modules/oem-system-admin.mod/rtd-clear-zombie`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-clear-zombie:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-clear-zombie:76`
- `local_help` — `modules/oem-system-admin.mod/rtd-clear-zombie:130`

### `modules/oem-system-admin.mod/rtd-clear_iptables`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-clear_iptables:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-clear_iptables:76`

### `modules/oem-system-admin.mod/rtd-deb-cleanup`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-deb-cleanup:60`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-deb-cleanup:86`
- `rtd_oem_clean_deb` — `modules/oem-system-admin.mod/rtd-deb-cleanup:140`
- `local_help` — `modules/oem-system-admin.mod/rtd-deb-cleanup:168`
- `conditional_run` — `modules/oem-system-admin.mod/rtd-deb-cleanup:193`

### `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:49`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:75`
- `local_help` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:129`

### `modules/oem-system-admin.mod/rtd-get-Windows-product-key`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-get-Windows-product-key:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-get-Windows-product-key:76`

### `modules/oem-system-admin.mod/rtd-internet-location`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-internet-location:49`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-internet-location:75`
- `local_help` — `modules/oem-system-admin.mod/rtd-internet-location:129`

### `modules/oem-system-admin.mod/rtd-join-avi`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-join-avi:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-join-avi:77`
- `local_help` — `modules/oem-system-admin.mod/rtd-join-avi:131`
- `rtd_join_avis` — `modules/oem-system-admin.mod/rtd-join-avi:171`

### `modules/oem-system-admin.mod/rtd-make-bootable-cd`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:69`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:95`
- `cancelled` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:149`
- `exit_on_error` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:154`
- `expand_user_path` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:159`
- `prompt_yes_no_or_exit` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:175`
- `prompt_input` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:185`
- `directory_has_entries` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:198`
- `require_file` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:204`
- `check_environment` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:210`
- `get_task_information` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:269`
- `warn_deprecated` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:292`

### `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive:76`

### `modules/oem-system-admin.mod/rtd-make-swap`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-swap:49`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-swap:75`

### `modules/oem-system-admin.mod/rtd-malware-scan`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-malware-scan:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-malware-scan:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-malware-scan:132`

### `modules/oem-system-admin.mod/rtd-malware-scan-HOME`

- `log_info` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:67`
- `log_warn` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:75`
- `log_error` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:83`
- `usage` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:91`
- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:118`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:144`
- `prompt_text` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:198`
- `resolve_invoking_user` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:209`
- `parse_args` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:228`
- `ensure_clamav` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:269`
- `run_freshclam` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:281`
- `validate_inputs` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:295`
- `build_scan_opts` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:330`

### `modules/oem-system-admin.mod/rtd-mv`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-mv:56`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-mv:82`
- `file_mover` — `modules/oem-system-admin.mod/rtd-mv:185`
- `build_file_list` — `modules/oem-system-admin.mod/rtd-mv:205`
- `move_file_list` — `modules/oem-system-admin.mod/rtd-mv:217`
- `display_help` — `modules/oem-system-admin.mod/rtd-mv:234`

### `modules/oem-system-admin.mod/rtd-netuse`

- `sanitize_args_for_log` — `modules/oem-system-admin.mod/rtd-netuse:75`
- `require_option_value` — `modules/oem-system-admin.mod/rtd-netuse:103`
- `usage` — `modules/oem-system-admin.mod/rtd-netuse:113`
- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-netuse:140`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-netuse:166`
- `prompt_text` — `modules/oem-system-admin.mod/rtd-netuse:220`
- `prompt_password` — `modules/oem-system-admin.mod/rtd-netuse:235`
- `parse_yes_no` — `modules/oem-system-admin.mod/rtd-netuse:256`
- `prompt_netuse_form` — `modules/oem-system-admin.mod/rtd-netuse:267`
- `parse_args` — `modules/oem-system-admin.mod/rtd-netuse:329`
- `resolve_defaults` — `modules/oem-system-admin.mod/rtd-netuse:370`
- `create_credential_file` — `modules/oem-system-admin.mod/rtd-netuse:394`
- `cleanup_credential_file` — `modules/oem-system-admin.mod/rtd-netuse:409`
- `require_sudo_credentials` — `modules/oem-system-admin.mod/rtd-netuse:414`
- `run_admin_command` — `modules/oem-system-admin.mod/rtd-netuse:432`
- `ensure_mount_dir` — `modules/oem-system-admin.mod/rtd-netuse:440`
- `list_shares` — `modules/oem-system-admin.mod/rtd-netuse:454`
- `mount_share` — `modules/oem-system-admin.mod/rtd-netuse:480`

### `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:80`
- `main_sh` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:154`

### `modules/oem-system-admin.mod/rtd-on-notify-wait`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-on-notify-wait:66`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-on-notify-wait:92`

### `modules/oem-system-admin.mod/rtd-organize-everything`

- `dialog::clear_screen` — `modules/oem-system-admin.mod/rtd-organize-everything:71`
- `dialog` — `modules/oem-system-admin.mod/rtd-organize-everything:89`

### `modules/oem-system-admin.mod/rtd-ppa-checker`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-ppa-checker:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-ppa-checker:76`

### `modules/oem-system-admin.mod/rtd-restart-sound`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-restart-sound:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-restart-sound:77`

### `modules/oem-system-admin.mod/rtd-ssh-connection-list-local`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:78`
- `scan_local_net_ssh` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:132`
- `show_local_ssh_list` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:141`
- `get_remote_user` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:170`
- `configure_remote_user` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:183`
- `display_help` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:205`
- `parameter_check` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:222`

### `modules/oem-system-admin.mod/rtd-unrar-all`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-unrar-all:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-unrar-all:76`
- `local_help` — `modules/oem-system-admin.mod/rtd-unrar-all:130`

### `modules/oem-system-update.mod/rtd-self-update`

- `clear_update_screen` — `modules/oem-system-update.mod/rtd-self-update:20`

### `modules/oem-system-update.mod/rtd-update-system`

- `script::help` — `modules/oem-system-update.mod/rtd-update-system:62`
- `script::config_notice` — `modules/oem-system-update.mod/rtd-update-system:118`
- `script::initialize_runtime` — `modules/oem-system-update.mod/rtd-update-system:123`
- `script::show_banner` — `modules/oem-system-update.mod/rtd-update-system:140`
- `main` — `modules/oem-system-update.mod/rtd-update-system:155`
- `rtd::bootstrap_library` — `modules/oem-system-update.mod/rtd-update-system:242`
- `rtd::bootstrap_library::ok` — `modules/oem-system-update.mod/rtd-update-system:268`
- `log_item` — `modules/oem-system-update.mod/rtd-update-system:322`
- `script::offer_remove_abandoned_flatpaks` — `modules/oem-system-update.mod/rtd-update-system:328`
- `update_me` — `modules/oem-system-update.mod/rtd-update-system:429`
- `config_me` — `modules/oem-system-update.mod/rtd-update-system:526`
- `setup_me` — `modules/oem-system-update.mod/rtd-update-system:537`

### `modules/oem-ventoy.mod/rtd-ventoy-usb`

- `rtd::bootstrap_library` — `modules/oem-ventoy.mod/rtd-ventoy-usb:59`
- `rtd::bootstrap_library::ok` — `modules/oem-ventoy.mod/rtd-ventoy-usb:85`
- `usage` — `modules/oem-ventoy.mod/rtd-ventoy-usb:139`
- `trace` — `modules/oem-ventoy.mod/rtd-ventoy-usb:183`
- `require_value` — `modules/oem-ventoy.mod/rtd-ventoy-usb:187`
- `set_default_dest` — `modules/oem-ventoy.mod/rtd-ventoy-usb:198`
- `require_dialog` — `modules/oem-ventoy.mod/rtd-ventoy-usb:210`
- `ui_notice` — `modules/oem-ventoy.mod/rtd-ventoy-usb:222`
- `ui_confirm` — `modules/oem-ventoy.mod/rtd-ventoy-usb:232`
- `normalize_device` — `modules/oem-ventoy.mod/rtd-ventoy-usb:246`
- `device_summary` — `modules/oem-ventoy.mod/rtd-ventoy-usb:259`
- `init_logging` — `modules/oem-ventoy.mod/rtd-ventoy-usb:293`
- `parse_args` — `modules/oem-ventoy.mod/rtd-ventoy-usb:302`
- `graphical_ventoy_frontend` — `modules/oem-ventoy.mod/rtd-ventoy-usb:386`
- `gtk_frontend_ready` — `modules/oem-ventoy.mod/rtd-ventoy-usb:400`
- `install_python_gtk_dependencies` — `modules/oem-ventoy.mod/rtd-ventoy-usb:405`
- `should_launch_gui` — `modules/oem-ventoy.mod/rtd-ventoy-usb:426`
- `launch_gui` — `modules/oem-ventoy.mod/rtd-ventoy-usb:453`
- `ui_select_action` — `modules/oem-ventoy.mod/rtd-ventoy-usb:468`
- `resolve_target_device` — `modules/oem-ventoy.mod/rtd-ventoy-usb:523`
- `build_setup_args` — `modules/oem-ventoy.mod/rtd-ventoy-usb:545`
- `build_confirm_message` — `modules/oem-ventoy.mod/rtd-ventoy-usb:560`
- `run_setup` — `modules/oem-ventoy.mod/rtd-ventoy-usb:594`
- `main` — `modules/oem-ventoy.mod/rtd-ventoy-usb:617`

### `modules/oem-ventoy.mod/ventoy-usb-gtk.py`

- `sanitize` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:59`
- `human_size` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:63`
- `removable_devices` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:76`
- `VentoyWindow` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:116`
- `main` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:578`

### `modules/rtd-ai-chat.mod/chatgpt.sh`

- `usage` — `modules/rtd-ai-chat.mod/chatgpt.sh:44`
- `handle_error` — `modules/rtd-ai-chat.mod/chatgpt.sh:97`
- `list_models` — `modules/rtd-ai-chat.mod/chatgpt.sh:107`
- `request_to_completions` — `modules/rtd-ai-chat.mod/chatgpt.sh:118`
- `request_to_image` — `modules/rtd-ai-chat.mod/chatgpt.sh:135`
- `request_to_chat` — `modules/rtd-ai-chat.mod/chatgpt.sh:150`
- `build_chat_context` — `modules/rtd-ai-chat.mod/chatgpt.sh:173`
- `escape` — `modules/rtd-ai-chat.mod/chatgpt.sh:181`
- `maintain_chat_context` — `modules/rtd-ai-chat.mod/chatgpt.sh:192`
- `build_user_chat_message` — `modules/rtd-ai-chat.mod/chatgpt.sh:210`
- `add_assistant_response_to_chat_message` — `modules/rtd-ai-chat.mod/chatgpt.sh:224`

### `modules/rtd-ai-chat.mod/rtd-ai-chat`

- `rtd::bootstrap_library` — `modules/rtd-ai-chat.mod/rtd-ai-chat:67`
- `rtd::bootstrap_library::ok` — `modules/rtd-ai-chat.mod/rtd-ai-chat:95`
- `rtd_ai_chat::usage` — `modules/rtd-ai-chat.mod/rtd-ai-chat:149`
- `rtd_ai_chat::parse_args` — `modules/rtd-ai-chat.mod/rtd-ai-chat:182`
- `rtd_ai_chat::load_configured_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:219`
- `rtd_ai_chat::save_default_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:230`
- `rtd_ai_chat::has_ollama` — `modules/rtd-ai-chat.mod/rtd-ai-chat:237`
- `rtd_ai_chat::ollama_responds` — `modules/rtd-ai-chat.mod/rtd-ai-chat:241`
- `rtd_ai_chat::install_ollama` — `modules/rtd-ai-chat.mod/rtd-ai-chat:246`
- `rtd_ai_chat::model_is_installed` — `modules/rtd-ai-chat.mod/rtd-ai-chat:272`
- `rtd_ai_chat::ensure_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:281`
- `rtd_ai_chat::resolve_chatgpt_fallback` — `modules/rtd-ai-chat.mod/rtd-ai-chat:288`
- `rtd_ai_chat::run_remote_fallback` — `modules/rtd-ai-chat.mod/rtd-ai-chat:299`
- `rtd_ai_chat::capture_stdin_prompt` — `modules/rtd-ai-chat.mod/rtd-ai-chat:319`
- `rtd_ai_chat::run_local` — `modules/rtd-ai-chat.mod/rtd-ai-chat:327`
- `rtd_ai_chat::main` — `modules/rtd-ai-chat.mod/rtd-ai-chat:356`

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
- `FS_comparison` — `modules/rtd-check-sec.mod/rtd-check-sec:528`
- `FS_summary` — `modules/rtd-check-sec.mod/rtd-check-sec:555`

### `modules/rtd-vpn-router.mod/rtd-start-vpn-router`

- `usage` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:96`
- `rtd::bootstrap_library` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:135`
- `rtd::bootstrap_library::ok` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:161`
- `initialize_runtime_user` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:215`
- `initialize_script` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:223`
- `cleanup` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:254`
- `require_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:258`
- `install_software` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:264`
- `ensure_optional_package` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:268`
- `vendor_download_and_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:275`
- `install_systemd_service` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:281`
- `find_active_newtork_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:332`
- `derive_local_network` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:343`
- `find_active_bridge_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:358`
- `wait_for_vpn_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:383`
- `setup_routing_for_vpn` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:398`
- `get_codename` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:454`
- `install_nordvpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:466`
- `ensure_mullvad_repo` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:482`
- `ensure_protonvpn_repo` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:498`
- `install_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:507`
- `detect_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:527`
- `protonvpn_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:548`
- `prompt_vpn_country` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:556`
- `connect_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:583`
- `check_menu_availability` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:622`
- `choose_vpn_to_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:632`
- `run_vpn` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:650`
- `ensure_monitor_tool` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:675`
- `write_monitor_readme` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:699`
- `append_monitor_log` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:719`
- `bandwidth_monitor_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:731`
- `process_monitor_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:741`
- `start_byobu_monitoring` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:749`
- `start_monitoring` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:769`
- `vpn_router_service_is_active` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:792`
- `monitor_existing_service_only` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:797`
- `start_existing_service_monitor` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:804`
- `err_vpn_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:813`
- `err_no_menu_system_available` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:823`
- `err_no_menu_system_found` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:831`
- `main` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:856`

### `modules/setup-whonix.mod/rtd-setup-whonix.sh`

- `die` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:42`
- `init_paths` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:52`
- `set_source_urls` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:58`
- `parse_args` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:67`
- `rtd::bootstrap_library` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:87`
- `rtd::bootstrap_library::ok` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:112`
- `ensure_deps` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:168`
- `add_user_groups` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:185`
- `start_default_net` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:198`
- `sanity_check` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:205`
- `main` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:211`

### `modules/simple-support-tool.mod/rtd-simple-support-tool`

- `rtd::bootstrap_library` — `modules/simple-support-tool.mod/rtd-simple-support-tool:76`
- `rtd::bootstrap_library::ok` — `modules/simple-support-tool.mod/rtd-simple-support-tool:102`
- `rtd_support_widget` — `modules/simple-support-tool.mod/rtd-simple-support-tool:159`
- `rtd_support_dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:165`
- `rtd_support_select_ui` — `modules/simple-support-tool.mod/rtd-simple-support-tool:199`
- `dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:210`
- `dialog::ensure_menu_command` — `modules/simple-support-tool.mod/rtd-simple-support-tool:211`
- `rtd_ui::backend` — `modules/simple-support-tool.mod/rtd-simple-support-tool:212`
- `pause::for_input` — `modules/simple-support-tool.mod/rtd-simple-support-tool:213`
- `dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:223`
- `rtd_support_report` — `modules/simple-support-tool.mod/rtd-simple-support-tool:232`
- `rtd_support_execute` — `modules/simple-support-tool.mod/rtd-simple-support-tool:238`
- `rtd_support_console` — `modules/simple-support-tool.mod/rtd-simple-support-tool:248`
- `rtd_support_updates` — `modules/simple-support-tool.mod/rtd-simple-support-tool:264`
- `rtd_support_follow` — `modules/simple-support-tool.mod/rtd-simple-support-tool:280`
- `display_notice` — `modules/simple-support-tool.mod/rtd-simple-support-tool:310`
- `show_notice_on_fist_run` — `modules/simple-support-tool.mod/rtd-simple-support-tool:370`
- `rtd_setup_choices_cli_workstation` — `modules/simple-support-tool.mod/rtd-simple-support-tool:379`
- `rtd_support_media` — `modules/simple-support-tool.mod/rtd-simple-support-tool:437`
- `rtd::find_vm_tool` — `modules/simple-support-tool.mod/rtd-simple-support-tool:465`
- `show_manage_vm_gui` — `modules/simple-support-tool.mod/rtd-simple-support-tool:496`
- `rtd_support_summary` — `modules/simple-support-tool.mod/rtd-simple-support-tool:531`
- `rtd_support_information` — `modules/simple-support-tool.mod/rtd-simple-support-tool:543`
- `rtd_support_monitor` — `modules/simple-support-tool.mod/rtd-simple-support-tool:578`
- `rtd_support_ppa` — `modules/simple-support-tool.mod/rtd-simple-support-tool:606`
- `rtd_admin_prompt` — `modules/simple-support-tool.mod/rtd-simple-support-tool:626`
- `rtd_admin_run` — `modules/simple-support-tool.mod/rtd-simple-support-tool:634`
- `rtd_admin_select` — `modules/simple-support-tool.mod/rtd-simple-support-tool:645`
- `rtd_admin_rows` — `modules/simple-support-tool.mod/rtd-simple-support-tool:650`
- `rtd_admin_details` — `modules/simple-support-tool.mod/rtd-simple-support-tool:668`
- `rtd_admin_actions` — `modules/simple-support-tool.mod/rtd-simple-support-tool:694`
- `rtd_admin_browse` — `modules/simple-support-tool.mod/rtd-simple-support-tool:717`
- `rtd_admin_services` — `modules/simple-support-tool.mod/rtd-simple-support-tool:770`
- `rtd_admin_packages` — `modules/simple-support-tool.mod/rtd-simple-support-tool:775`
- `rtd_security_confirm` — `modules/simple-support-tool.mod/rtd-simple-support-tool:796`
- `rtd_security_choose` — `modules/simple-support-tool.mod/rtd-simple-support-tool:799`
- `rtd_security_require` — `modules/simple-support-tool.mod/rtd-simple-support-tool:805`
- `rtd_security_view` — `modules/simple-support-tool.mod/rtd-simple-support-tool:817`
- `rtd_security_firewall` — `modules/simple-support-tool.mod/rtd-simple-support-tool:833`
- `rtd_security_ssh` — `modules/simple-support-tool.mod/rtd-simple-support-tool:850`
- `rtd_security_refresh` — `modules/simple-support-tool.mod/rtd-simple-support-tool:872`
- `rtd_security_scanner` — `modules/simple-support-tool.mod/rtd-simple-support-tool:884`
- `rtd_security_av` — `modules/simple-support-tool.mod/rtd-simple-support-tool:897`
- `rtd_security_bans` — `modules/simple-support-tool.mod/rtd-simple-support-tool:935`
- `rtd_security_schedule` — `modules/simple-support-tool.mod/rtd-simple-support-tool:956`
- `rtd_security_overview` — `modules/simple-support-tool.mod/rtd-simple-support-tool:974`
- `rtd_support_security` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1022`
- `rtd_security_action` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1041`
- `rtd_support_catalog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1098`
- `rtd_support_dialog_menu` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1151`
- `rtd_support_dispatch` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1187`
- `show_main_menu` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1235`
- `rtd_support_session` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1256`
- `rtd_support_main` — `modules/simple-support-tool.mod/rtd-simple-support-tool:1269`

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

- `rtd::bootstrap_library` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:83`
- `rtd::bootstrap_library::ok` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:109`
- `log_info` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:167`
- `log_status` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:169`
- `log_warn` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:170`
- `log_error` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:171`
- `ensure_rtd_library` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:176`
- `ensure_commands` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:180`
- `ensure_backup_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:196`
- `ensure_estimate_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:200`
- `ensure_profile_dependency` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:204`
- `install_gui_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:214`
- `fetch_remote_file` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:226`
- `resolve_gtk_frontend` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:242`
- `resolve_gui_backend` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:262`
- `usage` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:285`
- `profile_rows` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:310`
- `list_profiles` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:331`
- `expand_path` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:339`
- `add_existing_source` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:348`
- `add_common_excludes` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:359`
- `prepare_profile_sources` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:373`
- `csv_to_profiles` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:446`
- `estimate_bytes` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:459`
- `json_escape` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:477`
- `write_manifest` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:485`
- `create_backup` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:521`
- `gtk_frontend_ready` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:572`
- `launch_gui` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:577`
- `parse_args` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:591`
- `main` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:615`

### `modules/system-user-backup.mod/user-backup-gtk.py`

- `human_size` — `modules/system-user-backup.mod/user-backup-gtk.py:61`
- `run_text` — `modules/system-user-backup.mod/user-backup-gtk.py:71`
- `BackupWindow` — `modules/system-user-backup.mod/user-backup-gtk.py:80`
- `main` — `modules/system-user-backup.mod/user-backup-gtk.py:444`

### `modules/vm-tool.mod/rtd-vm-tool`

- `rtd::bootstrap_library` — `modules/vm-tool.mod/rtd-vm-tool:138`
- `rtd::bootstrap_library::ok` — `modules/vm-tool.mod/rtd-vm-tool:164`
- `main` — `modules/vm-tool.mod/rtd-vm-tool:230`
- `vmtool::has_graphical_session` — `modules/vm-tool.mod/rtd-vm-tool:317`
- `vmtool::has_graphical_backend` — `modules/vm-tool.mod/rtd-vm-tool:323`
- `vmtool::configure_ui_mode` — `modules/vm-tool.mod/rtd-vm-tool:328`
- `vmtool::launch_gui` — `modules/vm-tool.mod/rtd-vm-tool:374`
- `launch_byobu` — `modules/vm-tool.mod/rtd-vm-tool:394`
- `vmtool::refresh_backtitle` — `modules/vm-tool.mod/rtd-vm-tool:448`
- `vmtool::settings_file` — `modules/vm-tool.mod/rtd-vm-tool:458`
- `vmtool::load_tool_settings` — `modules/vm-tool.mod/rtd-vm-tool:476`
- `vmtool::ubuntu_version_prompt_enabled` — `modules/vm-tool.mod/rtd-vm-tool:492`
- `vmtool::configure_ubuntu_version_prompt` — `modules/vm-tool.mod/rtd-vm-tool:498`
- `display_notice` — `modules/vm-tool.mod/rtd-vm-tool:541`
- `show_notice_on_fist_run` — `modules/vm-tool.mod/rtd-vm-tool:563`
- `vmtool::cleanup_after_action` — `modules/vm-tool.mod/rtd-vm-tool:606`
- `vmtool::run_server_template_action` — `modules/vm-tool.mod/rtd-vm-tool:617`
- `vmtool::run_vdi_template_action` — `modules/vm-tool.mod/rtd-vm-tool:686`
- `vmtool::run_settings_action` — `modules/vm-tool.mod/rtd-vm-tool:837`
- `vmtool::run_maintenance_action` — `modules/vm-tool.mod/rtd-vm-tool:857`
- `vmtool::run_main_action` — `modules/vm-tool.mod/rtd-vm-tool:871`
- `manage_server_vm_templates` — `modules/vm-tool.mod/rtd-vm-tool:918`
- `manage_vdi_vm_templates` — `modules/vm-tool.mod/rtd-vm-tool:951`
- `show_settings_menu` — `modules/vm-tool.mod/rtd-vm-tool:999`
- `show_maintenance_menu` — `modules/vm-tool.mod/rtd-vm-tool:1028`
- `vmtool::gnome_boxes_target_user` — `modules/vm-tool.mod/rtd-vm-tool:1057`
- `vmtool::gnome_boxes_target_home` — `modules/vm-tool.mod/rtd-vm-tool:1067`
- `vmtool::gnome_boxes_integration_enabled` — `modules/vm-tool.mod/rtd-vm-tool:1080`
- `vmtool::toggle_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1090`
- `vmtool::install_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1099`
- `vmtool::remove_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1193`
- `vmtool::run_cleanup_task` — `modules/vm-tool.mod/rtd-vm-tool:1248`
- `vmtool::run_qcow_cleanup` — `modules/vm-tool.mod/rtd-vm-tool:1316`
- `vmtool::run_floppy_cleanup` — `modules/vm-tool.mod/rtd-vm-tool:1327`
- `show_manage_VM_template_menu` — `modules/vm-tool.mod/rtd-vm-tool:1338`
- `vmtool::map_role_to_server_task` — `modules/vm-tool.mod/rtd-vm-tool:1370`
- `vmtool::ensure_ansible_repo` — `modules/vm-tool.mod/rtd-vm-tool:1388`
- `vmtool::build_server_role_menu` — `modules/vm-tool.mod/rtd-vm-tool:1414`
- `vmtool::prompt_cicd_options` — `modules/vm-tool.mod/rtd-vm-tool:1448`
- `vmtool::post_clone_ansible_pull` — `modules/vm-tool.mod/rtd-vm-tool:1518`
- `vmtool::wait_for_vm_stop` — `modules/vm-tool.mod/rtd-vm-tool:1540`
- `vmtool::start_stop_vm_menu` — `modules/vm-tool.mod/rtd-vm-tool:1560`
- `vmtool::show_main_menu` — `modules/vm-tool.mod/rtd-vm-tool:1654`

### `modules/vm-tool.mod/rtd-vm-tool-gtk`

- `vmtoolgtk::gui_tool` — `modules/vm-tool.mod/rtd-vm-tool-gtk:29`
- `vmtoolgtk::find_tui_script` — `modules/vm-tool.mod/rtd-vm-tool-gtk:43`
- `vmtoolgtk::show_error` — `modules/vm-tool.mod/rtd-vm-tool-gtk:62`
- `vmtoolgtk::show_info` — `modules/vm-tool.mod/rtd-vm-tool-gtk:72`
- `vmtoolgtk::log` — `modules/vm-tool.mod/rtd-vm-tool-gtk:82`
- `vmtoolgtk::with_legacy_nounset` — `modules/vm-tool.mod/rtd-vm-tool-gtk:89`
- `vmtoolgtk::prompt_yes_no` — `modules/vm-tool.mod/rtd-vm-tool-gtk:104`
- `vmtoolgtk::entry` — `modules/vm-tool.mod/rtd-vm-tool-gtk:128`
- `vmtoolgtk::show_about` — `modules/vm-tool.mod/rtd-vm-tool-gtk:150`
- `vmtoolgtk::show_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:167`
- `vmtoolgtk::find_terminal_emulator` — `modules/vm-tool.mod/rtd-vm-tool-gtk:227`
- `vmtoolgtk::terminal_candidates` — `modules/vm-tool.mod/rtd-vm-tool-gtk:238`
- `vmtoolgtk::terminal_is_usable` — `modules/vm-tool.mod/rtd-vm-tool-gtk:255`
- `vmtoolgtk::find_terminal_font` — `modules/vm-tool.mod/rtd-vm-tool-gtk:275`
- `vmtoolgtk::parse_args` — `modules/vm-tool.mod/rtd-vm-tool-gtk:301`
- `vmtoolgtk::launch_terminal_payload` — `modules/vm-tool.mod/rtd-vm-tool-gtk:329`
- `vmtoolgtk::launch_tui_action` — `modules/vm-tool.mod/rtd-vm-tool-gtk:407`
- `vmtoolgtk::start_stop_vm_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:441`
- `vmtoolgtk::select_clone_template` — `modules/vm-tool.mod/rtd-vm-tool-gtk:529`
- `vmtoolgtk::prompt_cicd_options` — `modules/vm-tool.mod/rtd-vm-tool-gtk:590`
- `vmtoolgtk::run_clone_with_progress` — `modules/vm-tool.mod/rtd-vm-tool-gtk:696`
- `vmtoolgtk::clone_server_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:779`
- `vmtoolgtk::clone_vdi_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:792`
- `vmtoolgtk::show_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:804`
- `vmtoolgtk::show_server_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:821`
- `vmtoolgtk::show_vdi_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:849`
- `vmtoolgtk::show_settings_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:891`
- `vmtoolgtk::show_maintenance_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:916`
- `vmtoolgtk::show_main_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:944`
- `vmtoolgtk::main` — `modules/vm-tool.mod/rtd-vm-tool-gtk:985`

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
- `Set-SecureConfig` — `modules/windows.mod/_secure_windows.ps1:360`

## Complete Path Catalog

Format: `path` — kind, lines for text files, bytes. This covers every tracked or unignored repository path except this generated index itself.

### `.gitignore`

- `.gitignore` — metadata, 3 lines, 34 bytes

### `LICENSE`

- `LICENSE` — metadata, 674 lines, 35149 bytes

### `LICENSE.md`

- `LICENSE.md` — documentation, 166 lines, 7652 bytes

### `README.md`

- `README.md` — documentation, 80 lines, 6202 bytes

### `core`

- `core/Media_files/rtd-bootstrap-gui-banner.png` — image, 709083 bytes
- `core/README.md` — documentation, 461 lines, 26589 bytes
- `core/_branding.info` — shell, 373 lines, 18376 bytes
- `core/_locations.info` — shell, 267 lines, 17386 bytes
- `core/_rtd_library` — shell, 35796 lines, 1346321 bytes
- `core/_rtd_recipies.info` — shell, 1271 lines, 57365 bytes
- `core/generate-repository-index.py` — python, 317 lines, 13114 bytes
- `core/image/README/1683618476060.png` — image, 80526 bytes
- `core/image/README/1683618508270.png` — image, 63582 bytes
- `core/image/README/1683622846033.png` — image, 166051 bytes
- `core/image/README/1683623896061.png` — image, 134725 bytes
- `core/image/README/1683625615788.png` — image, 110799 bytes
- `core/image/README/term-lib-help.png` — image, 83984 bytes
- `core/image/terminal.ico` — image, 71 lines, 7872 bytes
- `core/rtd-app-folder.py` — python, 60 lines, 2385 bytes
- `core/rtd-bootstrap-library.sh` — shell, 82 lines, 3646 bytes
- `core/rtd-login-setup.sh` — shell, 121 lines, 4989 bytes
- `core/rtd-oem-enable-config.sh` — shell, 291 lines, 11470 bytes
- `core/rtd-oem-linux-config.sh` — shell, 278 lines, 13141 bytes
- `core/rtd-oem-windows-setup.ps1` — powershell, 2148 lines, 93970 bytes
- `core/rtd-vm-template-finalize-linux.sh` — shell, 283 lines, 11627 bytes
- `core/rtd_install.py` — python, 377 lines, 17020 bytes
- `core/rtd_support_security.py` — python, 781 lines, 37125 bytes
- `core/sigs/AudioBookConverter.sig` — signature, 1 lines, 56 bytes
- `core/sigs/RustDesk.sig` — signature, 1 lines, 46 bytes
- `core/sigs/Teamviewer.sig` — signature, 1 lines, 48 bytes
- `core/sigs/Ventoy.sig` — signature, 1 lines, 44 bytes
- `core/sigs/YUMI-2.0.9.4.exe.sig` — signature, 1 lines, 54 bytes
- `core/sigs/YUMI-UEFI-0.0.4.6.exe.sig` — signature, 1 lines, 59 bytes
- `core/sigs/YUMI-exFAT-1.0.1.5.exe.sig` — signature, 1 lines, 60 bytes
- `core/sigs/unetbootin.sig` — signature, 1 lines, 48 bytes
- `core/sigs/winimage.exe.sig` — signature, 1 lines, 50 bytes
- `core/sync-module-bootstraps.py` — python, 60 lines, 2205 bytes
- `core/tests/test_automated_kde.py` — python, 253 lines, 11658 bytes
- `core/tests/test_bundle_manager.py` — python, 342 lines, 16084 bytes
- `core/tests/test_cloud_config.py` — python, 104 lines, 4753 bytes
- `core/tests/test_compression_recipe.py` — python, 58 lines, 2710 bytes
- `core/tests/test_debian_oem.py` — python, 89 lines, 4126 bytes
- `core/tests/test_fedora_oem.py` — python, 128 lines, 6640 bytes
- `core/tests/test_install_media_cleanup.py` — python, 102 lines, 4197 bytes
- `core/tests/test_iso_workspace_safety.py` — python, 148 lines, 6694 bytes
- `core/tests/test_library_deprecations.py` — python, 188 lines, 10913 bytes
- `core/tests/test_library_gtk_native.py` — python, 169 lines, 7550 bytes
- `core/tests/test_library_help.py` — python, 334 lines, 14696 bytes
- `core/tests/test_library_loading.py` — python, 387 lines, 17128 bytes
- `core/tests/test_library_logging.py` — python, 102 lines, 4161 bytes
- `core/tests/test_login_setup.py` — python, 124 lines, 5718 bytes
- `core/tests/test_media_resources.py` — python, 311 lines, 15965 bytes
- `core/tests/test_media_safety.py` — python, 151 lines, 8116 bytes
- `core/tests/test_module_bootstrap.py` — python, 184 lines, 9367 bytes
- `core/tests/test_native_package_policy.py` — python, 92 lines, 3857 bytes
- `core/tests/test_oem_handoff.py` — python, 100 lines, 4296 bytes
- `core/tests/test_oem_themes.py` — python, 162 lines, 7058 bytes
- `core/tests/test_operation_results.py` — python, 207 lines, 11417 bytes
- `core/tests/test_shared_workflows.py` — python, 92 lines, 4380 bytes
- `core/tests/test_split_install.py` — python, 271 lines, 15268 bytes
- `core/tests/test_support_manual.py` — python, 89 lines, 3671 bytes
- `core/tests/test_support_security.py` — python, 288 lines, 14305 bytes
- `core/tests/test_support_ui.py` — python, 292 lines, 12523 bytes
- `core/tests/test_suse_bootstrap.py` — python, 185 lines, 11018 bytes
- `core/tests/test_update_dialog_native.py` — python, 130 lines, 5666 bytes
- `core/tests/test_update_results.py` — python, 269 lines, 15500 bytes
- `core/tests/test_user_guides.py` — python, 49 lines, 2023 bytes
- `core/tests/test_vdi_lifecycle.py` — python, 235 lines, 12216 bytes
- `core/tests/test_workflow_routes.py` — python, 596 lines, 30480 bytes
- `core/tests/zenity_gtk_probe.c` — c, 157 lines, 6649 bytes

### `docs`

- `docs/BACKUP_AND_MEDIA.md` — documentation, 134 lines, 11518 bytes
- `docs/DEPLOYMENT.md` — documentation, 37 lines, 5349 bytes
- `docs/DESKTOP.md` — documentation, 3 lines, 632 bytes
- `docs/GETTING_STARTED.md` — documentation, 32 lines, 2247 bytes
- `docs/MAINTENANCE.md` — documentation, 81 lines, 8427 bytes
- `docs/MORE_TOOLS.md` — documentation, 71 lines, 9397 bytes
- `docs/REPOSITORY_SPLIT_INVENTORY.csv` — csv, 338 lines, 21770 bytes
- `docs/REPOSITORY_SPLIT_PLAN.md` — documentation, 163 lines, 39225 bytes
- `docs/RTD_LIBRARY_COMPATIBILITY.md` — documentation, 97 lines, 7271 bytes
- `docs/RTD_LIBRARY_REVIEW.md` — documentation, 766 lines, 79532 bytes
- `docs/RTD_LIBRARY_USAGE.csv` — csv, 419 lines, 95611 bytes
- `docs/TOOLS.md` — documentation, 105 lines, 8859 bytes
- `docs/TROUBLESHOOTING.md` — documentation, 55 lines, 6293 bytes
- `docs/USE_CASES.md` — documentation, 36 lines, 3847 bytes
- `docs/VIRTUAL_MACHINES.md` — documentation, 67 lines, 8738 bytes
- `docs/images/1680304786891.png` — image, 72880 bytes
- `docs/images/backup.png` — image, 99868 bytes
- `docs/images/iso-actions.png` — image, 23129 bytes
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
- `modules/macos-kvm.mod/Media_files/terminal-rtd-mac-os.png` — image, 154801 bytes
- `modules/macos-kvm.mod/README.md` — documentation, 356 lines, 17412 bytes
- `modules/macos-kvm.mod/THIRD_PARTY.md` — documentation, 36 lines, 1205 bytes
- `modules/macos-kvm.mod/macos-kvm-gtk.py` — python, 504 lines, 20735 bytes
- `modules/macos-kvm.mod/rtd-macos-kvm` — shell, 319 lines, 12261 bytes
- `modules/macos-kvm.mod/rtd-macos-kvm-gui` — shell, 252 lines, 10568 bytes
- `modules/macos-kvm.mod/tools.json` — json, 9 lines, 160 bytes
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
- `modules/oem-bundle-manager.mod/README.md` — documentation, 117 lines, 8969 bytes
- `modules/oem-bundle-manager.mod/bundle-actions.sh` — shell, 500 lines, 16634 bytes
- `modules/oem-bundle-manager.mod/bundle_manager.py` — python, 677 lines, 30673 bytes
- `modules/oem-bundle-manager.mod/image/README/1679592243988.png` — image, 22623 bytes
- `modules/oem-bundle-manager.mod/image/README/install.png` — image, 208666 bytes
- `modules/oem-bundle-manager.mod/image/README/main.png` — image, 207900 bytes
- `modules/oem-bundle-manager.mod/image/README/recipe.png` — image, 171519 bytes
- `modules/oem-bundle-manager.mod/image/README/remove.png` — image, 178093 bytes
- `modules/oem-bundle-manager.mod/image/banner.png` — image, 406373 bytes
- `modules/oem-bundle-manager.mod/image/runtime-data.png` — image, 2160521 bytes
- `modules/oem-bundle-manager.mod/image/sideimage.png` — image, 161263 bytes
- `modules/oem-bundle-manager.mod/image/software.ico` — image, 94697 bytes
- `modules/oem-bundle-manager.mod/recipe_catalog.py` — python, 192 lines, 8050 bytes
- `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager` — shell, 385 lines, 16117 bytes
- `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy` — shell, 550 lines, 19448 bytes
- `modules/oem-bundle-manager.mod/tools.json` — json, 13 lines, 302 bytes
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
- `modules/oem-ventoy.mod/README.md` — documentation, 84 lines, 4003 bytes
- `modules/oem-ventoy.mod/USAGE.md` — documentation, 129 lines, 5367 bytes
- `modules/oem-ventoy.mod/rtd-ventoy-usb` — shell, 679 lines, 22955 bytes
- `modules/oem-ventoy.mod/tools.json` — json, 10 lines, 176 bytes
- `modules/oem-ventoy.mod/ventoy-usb-gtk.py` — python, 588 lines, 24358 bytes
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
- `modules/simple-support-tool.mod/README.md` — documentation, 247 lines, 13357 bytes
- `modules/simple-support-tool.mod/doc/manual.txt` — documentation, 1062 lines, 39799 bytes
- `modules/simple-support-tool.mod/rtd-simple-support-tool` — shell, 1333 lines, 59708 bytes
- `modules/simple-support-tool.mod/support_menu.py` — python, 736 lines, 34847 bytes
- `modules/simple-support-tool.mod/tools.json` — json, 3 lines, 36 bytes
- `modules/system-user-backup.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/system-user-backup.mod/Media_files/Screenshot-main.png` — image, 102056 bytes
- `modules/system-user-backup.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/system-user-backup.mod/Media_files/sys0.ico` — image, 199251 bytes
- `modules/system-user-backup.mod/README.md` — documentation, 145 lines, 5172 bytes
- `modules/system-user-backup.mod/rtd-oem-backup-linux-config` — shell, 636 lines, 24477 bytes
- `modules/system-user-backup.mod/tools.json` — json, 10 lines, 176 bytes
- `modules/system-user-backup.mod/user-backup-gtk.py` — python, 451 lines, 18625 bytes
- `modules/vm-tool.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/vm-tool.mod/Media_files/Screenshot From 2026-05-22 23-02-54.png` — image, 44563 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Fedora_VDI.png` — image, 1794178 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Fedora_VDI_KDE.png` — image, 1395051 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Ubuntu_VDI.png` — image, 1007668 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Windows11_VDI.png` — image, 905506 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_rtd-vm-tool-gtk.png` — image, 65647 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_rtd-vm-tool.png` — image, 52288 bytes
- `modules/vm-tool.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/vm-tool.mod/README.md` — documentation, 85 lines, 3476 bytes
- `modules/vm-tool.mod/rtd-vm-tool` — shell, 1709 lines, 59369 bytes
- `modules/vm-tool.mod/rtd-vm-tool-gtk` — shell, 1060 lines, 34205 bytes
- `modules/vm-tool.mod/tools.json` — json, 11 lines, 172 bytes
- `modules/windows.mod/Media_files/Screenshot-Initial-install.png` — image, 106127 bytes
- `modules/windows.mod/Media_files/Screenshot-tweaks.png` — image, 225307 bytes
- `modules/windows.mod/README.md` — documentation, 80 lines, 3766 bytes
- `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1` — powershell, 3934 lines, 158719 bytes
- `modules/windows.mod/_KMS.zip` — archive, 49411 bytes
- `modules/windows.mod/_secure_windows.ps1` — powershell, 3046 lines, 249472 bytes
