#!/usr/bin/env bash
#:: RTD legacy OEM handoff // Linux
#:: Author(s): RTD team
#:: Version: 2.00
#:: Purpose: Forward old Workstation answer files to the installed Setup.
#:: Value: Previously generated media cannot change their embedded command.
#:: Usage: Legacy guest installers only, as root. New builds use Setup directly.
#:: Examples: bash rtd-oem-enable-config.sh headless oem
#:: Dependencies: Bash and managed RTD Setup. Installs the guest minimum without prompts.
exec /bin/bash /opt/rtd/rtd-me.sh.cmd --prepare-guest "$@"
