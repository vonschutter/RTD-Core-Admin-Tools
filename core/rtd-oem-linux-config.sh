#!/usr/bin/env bash
#::                   RTD OEM LINUX CONFIG // Linux
#:: Author(s):    Vonschutter, KLS, NB and the RTD team
#:: Version:      1.01
#:: Purpose:      Dispatch the authorized OEM, template or first-user workflow.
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
  Run the RTD OEM Linux configuration and software setup workflow.
EOF
        exit 0
fi


[ "$UID" -eq 0 ] || exec sudo --preserve-env=DISPLAY,DBUS_SESSION_BUS_ADDRESS,XAUTHORITY,XDG_RUNTIME_DIR,XDG_DATA_DIRS,WAYLAND_DISPLAY -H /bin/bash "$0" "$@"
_SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
source "${_SCRIPT_DIR}/_rtd_library" "" || exit 1
mkdir -p "$_LOG_DIR" || exit 1
_LOGFILE=$_LOG_DIR/${0##*/}.log
: "${RTD_TEMPLATE_AUTOFINALIZE_MARKER:=/var/lib/rtd/template-autofinalize}"
: "${RTD_POST_OOBE_BUNDLE_AUTOSTART:=rtd-oobe-bundle-manager.desktop}"
: "${RTD_POST_OOBE_BUNDLE_WRAPPER:=/usr/local/bin/rtd-oobe-bundle-manager-first-login}"
: "${RTD_POST_OOBE_BUNDLE_SUDOERS:=/etc/sudoers.d/90-rtd-oobe-bundle-manager}"

export zstatus="${1:-}"
: "${_BACK_TITLE:=RTD OEM Simple System Setup}"
_requirements="dialog wget curl rsync git"

if [[ ${1:-} == --first-login-bundle-manager ]]; then
        oem::first_login_bundle_manager
else
        oem::linux_config "$@"
fi
