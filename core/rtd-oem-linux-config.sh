#!/usr/bin/env bash
#::                   RTD OEM LINUX CONFIG // Linux
#:: Author(s):    Vonschutter, KLS, NB and the RTD team
#:: Version:      2.00
#:: Purpose:      Run interactive OEM setup or finalize a marked template for its owner.
#::               A successful reseal powers off the guest. The next owner's login
#::               consumes the temporary grant and opens Software Bundles.
#:: Value:        Reuse Core provisioning without changing the component selection.
#:: Usage:        Setup or the login service invokes this script. Changes require root.
#:: Examples:     bash rtd-oem-linux-config.sh --help
#::               bash rtd-oem-linux-config.sh --first-login-bundle-manager
#:: Dependencies: Bash 4.4+, _rtd_library, sudo and Software Bundles.

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
        cat <<EOF
Usage:
  $(basename "$0") [--help|-h|--first-login-bundle-manager]

Description:
  Run OEM setup. Only a marked template installs defaults and reseals automatically.
  --run-finalization is the privileged progress worker; --first-login-bundle-manager
  completes factory account cleanup after the new owner has signed in.
EOF
        exit 0
fi


[ "$UID" -eq 0 ] || exec sudo --preserve-env=DISPLAY,DBUS_SESSION_BUS_ADDRESS,XAUTHORITY,XDG_RUNTIME_DIR,XDG_DATA_DIRS,WAYLAND_DISPLAY -H /bin/bash "$0" "$@"
_SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
set -o pipefail
: "${RTD_TEMPLATE_AUTOFINALIZE_MARKER:=/var/lib/rtd/template-autofinalize}"
template_mode=0

if [[ ${1:-} == --run-finalization && ! -f $RTD_TEMPLATE_AUTOFINALIZE_MARKER ]]; then
        echo "No template marker. Refusing to reseal this installation." >&2
        exit 1
fi

if [[ ${1:-} == --run-finalization || ( $# == 0 && -f $RTD_TEMPLATE_AUTOFINALIZE_MARKER ) ]]; then
        template_mode=1
        export RTD_NONINTERACTIVE=1 DEBIAN_FRONTEND=noninteractive GIT_TERMINAL_PROMPT=0
fi

source "${_SCRIPT_DIR}/_rtd_library" "" || exit 1
# Match the account that invoked this login action when removing temporary access.
if [[ -n ${SUDO_USER:-} && ( $template_mode == 1 || ${1:-} == --oem-login ) ]]; then
        _OEM_USER=$SUDO_USER
fi

mkdir -p "$_LOG_DIR" || exit 1
_LOGFILE=$_LOG_DIR/${0##*/}.log
: "${RTD_POST_OOBE_BUNDLE_WRAPPER:=/usr/local/bin/rtd-oobe-bundle-manager-first-login}"
: "${RTD_POST_OOBE_BUNDLE_SUDOERS:=/etc/sudoers.d/90-rtd-oobe-bundle-manager}"

if (( ! template_mode )); then
        : "${RTD_POST_OOBE_BUNDLE_AUTOSTART:=rtd-oobe-bundle-manager.desktop}"
        export zstatus="${1:-}"
        : "${_BACK_TITLE:=RTD OEM Simple System Setup}"
        _requirements="dialog wget curl rsync git"

        if [[ ${1:-} == --oem-login ]]; then
                export RTD_FIRST_LOGIN=1
                oem::guest_software || exit 1
        fi

        if [[ ${1:-} == --first-login-bundle-manager ]]; then
                oem::first_login_bundle_manager
        else
                oem::linux_config "$@"
        fi

        exit $?
fi

# Template preparation is a separate phase from the owner's first login.
# Keep the marker until preparation succeeds so an interrupted build can retry.
: "${RTD_TEMPLATE_STATUS_DIR:=/var/lib/rtd/vm-template}"
: "${RTD_TEMPLATE_STATUS_FILE:=${RTD_TEMPLATE_STATUS_DIR}/status.json}"
: "${RTD_POST_OOBE_BUNDLE_AUTOSTART:=/etc/skel/.config/autostart/rtd-oobe-bundle-manager.desktop}"
: "${RTD_TEMPLATE_PROGRESS_GTK:=${_SCRIPT_DIR}/rtd-bootstrap-progress-gtk.py}"
mkdir -p "$RTD_TEMPLATE_STATUS_DIR" || exit 1
_LOGFILE="$_LOG_DIR/rtd-vm-template-finalize-linux-$(date +%Y-%m-%d).log"
touch "$_LOGFILE" || exit 1

rtd_template_finalize::manual_instruction() {
        # Explain how to finish unsupported systems manually.
        local distro_type message
        distro_type="$(system::distribution_type 2>/dev/null || printf 'unknown')"
        message="RTD automated template finalization is not enabled for this distribution type (${distro_type}). Install desired default bundles manually, run any global configuration needed for future users, then run the appropriate distro reseal/OOBE preparation manually before cloning."

        rtd_template_finalize::write_status "unsupported" "manual-required" "$message"
        printf '%s\n' "$message" | tee -a "${_LOGFILE}" >&2
        if command -v zenity >/dev/null 2>&1 && [[ -n "${DISPLAY:-}" ]]; then
                zenity --warning --title="RTD Template Manual Setup Required" --width=720 --text="$message" 2>/dev/null || true
        elif command -v yad >/dev/null 2>&1 && [[ -n "${DISPLAY:-}" ]]; then
                yad --warning --title="RTD Template Manual Setup Required" --width=720 --text="$message" 2>/dev/null || true
        fi
}

rtd_template_finalize::full_software_update() {
        # Update installed software before sealing the template.
        rtd_template_finalize::write_status "system-update" "running" "Running full system update before default bundle install"
        if declare -F software::update_system_txt >/dev/null 2>&1; then
                software::update_system_txt >>"${_LOGFILE}" 2>&1 || {
                        rtd_template_finalize::write_status "system-update" "warning" "Full system update returned a non-zero status; continuing with bundle installation"
                        return 0
                }
        else
                rtd_template_finalize::write_status "system-update" "skipped" "software::update_system_txt is not available"
        fi
}

rtd_template_finalize::run_with_progress_gui() {
        # Run directly when the display is unavailable. Once GTK starts its
        # worker, propagate its status rather than repeating an attempted reseal.
        if [[ ${RTD_BOOTSTRAP_NO_GUI:-0} == 1 || -z ${DISPLAY:-} || ! -x $RTD_TEMPLATE_PROGRESS_GTK ]] ||
                        ! python3 -I -c 'import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk; exit(not Gtk.init_check()[0])'; then
                rtd_template_finalize::run_finalization_tasks
                return $?
        fi

        RTD_BOOTSTRAP_WINDOW_TITLE="RunTime Data - Template Finalization" \
                RTD_BOOTSTRAP_HERO_TITLE="RTD is finishing this VM template" \
                RTD_BOOTSTRAP_HERO_SUBTITLE="Installing updates, applying the minimum software profile, and preparing OEM first boot." \
                RTD_BOOTSTRAP_MAXIMIZED=1 \
                python3 "${RTD_TEMPLATE_PROGRESS_GTK}" "$0" --run-finalization
}

rtd_template_finalize::run_finalization_tasks() {
        # Install default bundles and prepare the system for its next owner.
        if ! rtd_oem_enable::template_workflow_supported; then
                rtd_template_finalize::manual_instruction
                rm -f "${RTD_TEMPLATE_AUTOFINALIZE_MARKER}" 2>/dev/null || true
                return 1
        fi

        rtd_template_finalize::full_software_update

        rtd_template_finalize::write_status "bundle-install" "running" "Installing the minimum software profile"
        if ! oem::minimum_software >>"${_LOGFILE}" 2>&1; then
                rtd_template_finalize::write_status "bundle-install" "failed" "Minimum software installation failed; see ${_LOGFILE}"
                printf 'Minimum software installation failed; see %s\n' "${_LOGFILE}" >&2
                return 1
        fi

        rtd_template_finalize::write_status "reseal" "running" "Running RTD OEM reseal"
        rtd_template_finalize::configure_post_oobe_bundle_manager || return 1
        rtd_template_finalize::disable_temporary_oem_autologin
        if ! system::rtd_oem_reseal --prepare-only; then
                rtd_template_finalize::write_status "reseal" "failed" "Native first-user preparation failed; template was not shut down and the recovery account remains available"
                printf 'OEM reseal failed; template remains running. See %s\n' "${_LOGFILE}" >&2
                return 1
        fi

        rm -f "${RTD_TEMPLATE_AUTOFINALIZE_MARKER}" || return 1
        rtd_template_finalize::write_status "reseal" "ready" "OEM preparation completed successfully; requesting final template power-off"
        if ! system::rtd_oem_reseal::_finalize_shutdown "$(system::rtd_oem_reseal::_virtualization_context)"; then
                rtd_template_finalize::write_status "poweroff" "failed" "OEM preparation completed, but the final power-off request failed; template remains ready for OEM first boot"
                printf 'OEM preparation completed, but power-off failed. See %s\n' "${_LOGFILE}" >&2
                return 1
        fi
}

rtd_template_finalize::configure_post_oobe_bundle_manager() {
        # Register the bundle manager for first login.
        mkdir -p "${RTD_POST_OOBE_BUNDLE_AUTOSTART%/*}"
        rtd_template_finalize::configure_post_oobe_sudoers || return 1

        cat >"${RTD_POST_OOBE_BUNDLE_WRAPPER}" <<EOF
#!/bin/bash
#:: RTD first login // Linux
#:: Author(s): RTD team
#:: Version: 2.00
#:: Purpose: Apply the owner's wallpaper before the privileged factory handoff.
#:: Value: Keep user preferences out of root's account.
#:: Usage: Run from desktop autostart once. Examples: rtd-oobe-bundle-manager-first-login
#:: Dependencies: Bash, installed Setup, active desktop and temporary sudo rule.
bash "${_OEM_DIR}/rtd-me.sh.cmd" --first-desktop || echo "Could not apply the RTD wallpaper." >&2
exec sudo -n -H /bin/bash "${_OEM_DIR}/rtd-me.sh.cmd" --first-login-bundle-manager
EOF
        chmod 755 "${RTD_POST_OOBE_BUNDLE_WRAPPER}" 2>/dev/null || true

        cat >"${RTD_POST_OOBE_BUNDLE_AUTOSTART}" <<EOF
[Desktop Entry]
Type=Application
Exec=${RTD_POST_OOBE_BUNDLE_WRAPPER}
Terminal=false
Hidden=false
X-GNOME-Autostart-enabled=true
Name=RTD Bundle Manager
Comment=Select optional RTD software bundles on first login
EOF
        chmod 644 "${RTD_POST_OOBE_BUNDLE_AUTOSTART}" 2>/dev/null || true
}

rtd_template_finalize::configure_post_oobe_sudoers() {
        # Limit the first-login privilege grant to the bundle manager entry point.
        local target_script="${_OEM_DIR}/rtd-me.sh.cmd"
        cat >"${RTD_POST_OOBE_BUNDLE_SUDOERS}" <<EOF
Cmnd_Alias RTD_FIRST_LOGIN = /bin/bash ${target_script} --first-login-bundle-manager, /usr/bin/bash ${target_script} --first-login-bundle-manager
Defaults!RTD_FIRST_LOGIN env_keep += "DISPLAY DBUS_SESSION_BUS_ADDRESS XAUTHORITY XDG_RUNTIME_DIR WAYLAND_DISPLAY"
%sudo, %wheel ALL=(root) NOPASSWD: NOSETENV: RTD_FIRST_LOGIN
EOF
        chmod 440 "${RTD_POST_OOBE_BUNDLE_SUDOERS}" 2>/dev/null || true
        if command -v visudo >/dev/null 2>&1 && ! visudo -cf "${RTD_POST_OOBE_BUNDLE_SUDOERS}" >/dev/null 2>&1; then
                rm -f "${RTD_POST_OOBE_BUNDLE_SUDOERS}"
                rtd_template_finalize::write_status "post-oobe-sudoers" "failed" "Failed to validate ${RTD_POST_OOBE_BUNDLE_SUDOERS}"
                return 1
        fi
}

rtd_template_finalize::disable_temporary_oem_autologin() {
        # Disable the temporary OEM login and privilege hooks.
        system::add_or_remove_login_script --remove /etc/xdg/autostart/oem-run.desktop || true
        system::toggle_oem_auto_login --disable || true
        system::toggle_oem_auto_elevated_privilege --disable || true
        system::set_oem_elevated_privilege_gui --disable || true
        rtd_template_finalize::scrub_oem_autologin
}

rtd_template_finalize::scrub_oem_autologin() {
        # Remove residual automatic login settings.
        local file
        local -a autologin_files=(
                /etc/xdg/autostart/oem-run.desktop
                /etc/sddm.conf.d/10-rtd-autologin.conf
                /etc/sddm.conf.d/99-rtd-autologin.conf
                /etc/lightdm/lightdm.conf.d/10-rtd-autologin.conf
                /etc/systemd/system/getty@tty1.service.d/override.conf
        )

        for file in "${autologin_files[@]}"; do
                rm -f "$file" 2>/dev/null || true
        done

        for file in /etc/gdm3/custom.conf /etc/gdm3/daemon.conf /etc/gdm/custom.conf; do
                [[ -f "$file" ]] || continue
                sed -i \
                        -e 's/^[[:space:]]*AutomaticLoginEnable[[:space:]]*=.*/AutomaticLoginEnable=False/' \
                        -e '/^[[:space:]]*AutomaticLogin[[:space:]]*=/d' \
                        "$file" 2>/dev/null || true
        done

        for file in /etc/lightdm/lightdm.conf /etc/lightdm/lightdm.conf.d/*.conf; do
                [[ -f "$file" ]] || continue
                sed -i \
                        -e '/^[[:space:]]*autologin-user[[:space:]]*=/d' \
                        -e '/^[[:space:]]*autologin-user-timeout[[:space:]]*=/d' \
                        "$file" 2>/dev/null || true
        done

        for file in /etc/sddm.conf /etc/sddm.conf.d/*.conf; do
                [[ -f "$file" ]] || continue
                sed -i \
                        -e '/^[[:space:]]*User[[:space:]]*=[[:space:]]*tangarora[[:space:]]*$/d' \
                        -e '/^[[:space:]]*Session[[:space:]]*=.*$/d' \
                        "$file" 2>/dev/null || true
        done

        if [[ -f /etc/sysconfig/displaymanager ]]; then
                sed -i \
                        -e 's/^DISPLAYMANAGER_AUTOLOGIN=.*/DISPLAYMANAGER_AUTOLOGIN=""/' \
                        -e 's/^DISPLAYMANAGER_PASSWORD_LESS_LOGIN=.*/DISPLAYMANAGER_PASSWORD_LESS_LOGIN="no"/' \
                        /etc/sysconfig/displaymanager 2>/dev/null || true
        fi

        systemctl daemon-reload >/dev/null 2>&1 || true
}

rtd_template_finalize::write_status() {
        # Record the outcome and timestamp for the provisioning workflow.
        local phase="${1:-unknown}" result="${2:-running}" detail="${3:-}"
        local pretty_name distro_family timestamp

        pretty_name="$(system::os_pretty_name 2>/dev/null || printf 'Linux')"
        distro_family="$(system::distribution_type 2>/dev/null || printf 'unknown')"
        timestamp="$(date --iso-8601=seconds 2>/dev/null || date)"

        cat >"${RTD_TEMPLATE_STATUS_FILE}" <<EOF
{
  "schema": "rtd.vm-template.guest-status.v1",
  "phase": "$(rtd_oem_enable::json_escape "$phase")",
  "result": "$(rtd_oem_enable::json_escape "$result")",
  "detail": "$(rtd_oem_enable::json_escape "$detail")",
  "os": "$(rtd_oem_enable::json_escape "$pretty_name")",
  "distribution_family": "$(rtd_oem_enable::json_escape "$distro_family")",
  "updated_at": "$(rtd_oem_enable::json_escape "$timestamp")"
}
EOF
}

rtd_template_finalize::main() {
        # The parent and the GTK worker share this same script.
        if [[ "${1:-}" == "--run-finalization" ]]; then
                export RTD_TEMPLATE_FINALIZER_WORKER=1
                rtd_template_finalize::run_finalization_tasks
                return $?
        fi

        rtd_template_finalize::run_with_progress_gui
}

rtd_template_finalize::main "$@"
