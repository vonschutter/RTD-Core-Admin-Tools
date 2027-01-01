#!/usr/bin/env bash
#::                       RTD LOGIN SETUP // Linux
#:: Author(s):    Vonschutter and the RTD team
#:: Version:      1.01
#:: Purpose:      Repair the login greeting or the local X11 startup guard.
#:: Value:        Repair an existing guest without repeating provisioning.
#:: Usage:        Run --user as the affected account; --system requires root.
#:: Examples:     bash rtd-login-setup.sh --user
#::               sudo bash rtd-login-setup.sh --system
#:: Dependencies: Adjacent _rtd_library, Bash 4.4+, awk and GNU coreutils.

source "$(dirname "$(readlink -f -- "${BASH_SOURCE[0]}")")/_rtd_library" "" || return 1 2>/dev/null || exit 1

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
        set -euo pipefail

        case ${1:-} in
                --system) rtd_login::system_greeting "${2:-}" ;;
                --user) rtd_login::configure_xhost "$HOME/.bashrc" repair ;;
                --enable-xhost) rtd_login::configure_xhost "$HOME/.bashrc" enable ;;
                *) echo "Usage: bash rtd-login-setup.sh --user  |  sudo bash rtd-login-setup.sh --system"; exit 2 ;;
        esac

fi
