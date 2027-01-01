#!/usr/bin/env bash
#::                  RTD OEM ENABLE CONFIG // Linux
#:: Author(s):    SLS and the RTD team
#:: Version:      1.03
#:: Purpose:      Enable an authorized OEM or template handoff after deployment.
#:: Value:        Keep headless greetings separate from graphical first login.
#:: Usage:        Setup invokes this as root. Graphical modes change login policy.
#:: Examples:     bash rtd-oem-enable-config.sh headless oem
#::               bash rtd-oem-enable-config.sh vdi template
#:: Dependencies: Bash 4.4+, installed _rtd_library, sudo and visudo.

# --- Essential Sanity Checks ---
if [[ $EUID -ne 0 ]]; then { echo "💥 This script must be run as root" ; exit 1; } ; fi


# --- Global Configuration Variables (Consider moving to a config file or env vars) ---
# Determine the Three Letter Acronym (TLA) for the organization/project
readonly SCRIPT_NAME=$(basename "$0")
readonly TLA_UPPERCASE="${SCRIPT_NAME:0:3}" # e.g., RTD
readonly TLA_LOWERCASE="${TLA_UPPERCASE,,}"  # e.g., rtd

readonly BASE_DIR="/opt/${TLA_LOWERCASE}"
readonly CORE_DIR="${BASE_DIR}/core"
readonly CONFIG_DIR="${BASE_DIR}/config"
readonly LOG_DIR_PATH="/var/log/${TLA_LOWERCASE}"
readonly TEMPLATE_WORKFLOW_CONFIG="${CONFIG_DIR}/vm-template-workflow.json"
readonly TEMPLATE_AUTOFINALIZE_MARKER="/var/lib/${TLA_LOWERCASE}/template-autofinalize"

readonly LIBRARY_PATH="${CORE_DIR}/_rtd_library"
readonly FAILLOG_PATH="${BASE_DIR}/faillog.log"

# --- Load Core Library ---
if ! declare -F library::is_ready >/dev/null 2>&1 || ! library::is_ready; then
        if [[ ! -f "$LIBRARY_PATH" ]]; then
                echo "💥 CRITICAL ERROR: Required library not found at '${LIBRARY_PATH}'." >&2
                echo "💥 $(date '+%Y-%m-%d %H:%M:%S') CRITICAL ERROR: Library '${LIBRARY_PATH}' not found." >> "$FAILLOG_PATH" 2>/dev/null || true
                exit 1
        fi

        source "$LIBRARY_PATH" || {
                echo "💥 CRITICAL ERROR: Failed to source library '${LIBRARY_PATH}'." >&2
                echo "💥 $(date '+%Y-%m-%d %H:%M:%S') CRITICAL ERROR: Failed to source library '${LIBRARY_PATH}'." >> "$FAILLOG_PATH" 2>/dev/null || true
                exit 1
        }
else
        write_information "📚 _rtd_library is already loaded..."
fi


# --- Script Settings & Global Variables for Library ---
# These might be set by the library, but explicit declaration can be good.
# Re-evaluate if the library already handles these based on TLA.
export _TLA="${TLA_UPPERCASE}" # Library might expect this specific casing
export _LOG_DIR="${LOG_DIR_PATH}" # Ensure library uses this
export _CONFIG_DIR="${CONFIG_DIR}" # Ensure library uses this
export _LOGFILE="${_LOG_DIR}/$(basename "$0" .sh).log" # .sh extension removal
export _OEM_DIR="${BASE_DIR}" 

system::ensure_directory_exists "$_LOG_DIR" || exit 1 # Exit if log dir can't be made
system::ensure_directory_exists "$_CONFIG_DIR" || exit 1
touch "$_LOGFILE" || exit 1

rtd_oem_enable::run "$@"
