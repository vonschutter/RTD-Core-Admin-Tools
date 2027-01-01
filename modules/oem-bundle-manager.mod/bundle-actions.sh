#!/usr/bin/env bash
# shellcheck shell=bash
#::                                      A D M I N   T O O L
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:::::::::::::::::::::::::::::::::::// RTD OEM bundle workers //:::::::::::::::::::::::::::::::::::// Linux //:::::::::::
#:: Author(s):    Vonschutter and the RTD team
#:: Version:      2.00
#::
#:: Purpose:       Build the software list and apply only the reviewed package changes.
#:: Value:         Browsing never runs installers. The administrator checks the same
#::                definitions again and verifies the result of each package operation.
#::
#:: Usage:         Sourced by rtd-oem-bundle-manager. Use the launcher, not this file.
#:: Examples:      rtd-oem-bundle-manager --catalog
#::                rtd-oem-bundle-manager --remove-menu
#::
#:: Dependencies:  recipe_catalog.py reads the YAML-generated JSON and verifies the matching Bash file.
#::                _rtd_library installs packages and their required dependencies.
#::                The system package database, Flatpak and Snap report installed titles.
#::                flock prevents two interactive changes from running at once.
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::


#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::                                              ::::::::::::::::::
#::::::::::::::        Inventory and package sources         ::::::::::::::::::
#::::::::::::::                                              ::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

# Package keys include their source. A Snap and a native package can have
# the same name without being the same installation.
declare -a bm_keys
declare -A bm_names bm_recipes bm_state bm_packages bm_unreadable

bm::platform() {
        # Identify the package platform for availability checks.
        if command -v zypper >/dev/null; then
                echo suse
        elif command -v apt-get >/dev/null; then
                echo apt
        elif command -v dnf >/dev/null || command -v yum >/dev/null; then
                echo dnf
        else
                echo unknown
        fi
}

bm::inventory() {
        # Query a whole store once. A missing store has no apps; an unreadable
        # store has unknown state and must not be used for a removal.
        local store=$1
        local output package

        case "$store" in
                native)
                        if [[ $bm_platform == apt ]]; then
                                output=$(dpkg-query -W -f='${Package} ${db:Status-Status}\n') || return 1
                                output=$(awk '$2 == "installed" {print $1}' <<< "$output")
                        else
                                output=$(rpm -qa --qf '%{NAME}\n') || return 1
                        fi
                ;;
                flatpak)
                        command -v flatpak >/dev/null || return 0
                        output=$(timeout 15 flatpak --system list --app --columns=application) || return 1
                ;;
                snap)
                        command -v snap >/dev/null || return 0
                        output=$(LC_ALL=C timeout 15 snap list) || return 1
                        output=$(awk 'NR > 1 {print $1}' <<< "$output")
                ;;
        esac

        while IFS= read -r package; do
                if [[ -n $package ]]; then
                        bm_packages["$store:$package"]=1
                fi
        done <<< "$output"

        return 0
}

bm::prefer_installed() {
        # The first argument is the fallback. Check any available alternatives
        # before proposing a second installation of the same application.
        local fallback=$1
        local candidate
        shift

        for candidate in "$@"; do
                if [[ ${bm_packages[$candidate]:-} ]]; then
                        echo "$candidate"
                        return
                fi
        done

        echo "$fallback"
}

bm::zypper() {
        # GNOME Software may hold the libzypp lock between two selected titles.
        # Retry only exit 7 (lock contention), never kill or interrupt an update.
        local rc attempt tries=4
        local -a kit=(busctl --system --auto-start=no --timeout=3 call org.freedesktop.PackageKit
                /org/freedesktop/PackageKit org.freedesktop.PackageKit)
        [[ ${bm_applying:-} == yes ]] && tries=30

        for ((attempt=1; attempt<=tries; attempt++)); do
                LC_ALL=C zypper --non-interactive "$@" && return 0
                rc=$?
                (( rc == 7 && attempt < tries )) || return "$rc"
                if [[ ${bm_applying:-} == yes ]]; then
                        (( attempt != 1 )) || echo "Waiting for the SUSE package manager…" >&2
                        if [[ $("${kit[@]}" GetTransactionList 2>/dev/null) == "ao 0" ]]; then
                                "${kit[@]}" SuggestDaemonQuit >/dev/null 2>&1 || :
                        fi
                fi
                sleep 2
        done

}

bm::suse_has_package() {
        # Read the local cache without a repository refresh or an elevation prompt.
        [[ ${bm_packages[native:$1]:-} ]] && return 0
        local output
        output=$(bm::zypper --no-refresh search --type package --match-exact "$1" 2>/dev/null) || return 1
        awk -F'|' -v wanted="$1" '{gsub(/^[ ]+|[ ]+$/, "", $2); if ($2 == wanted) found=1} END {exit !found}' <<< "$output"
}

bm::indicator_present() {
        # Probe the installed indicator specified by the catalog.
        local folder=/usr/share/gnome-shell/extensions/appindicatorsupport@rgcjonas.gmail.com
        [[ -s $folder/metadata.json && -s $folder/extension.js ]]
}

bm::package_key() {
        # Translate portable recipe names to the package on this distribution.
        local key=$1

        case "$key" in
                snap:firefox)
                        bm::prefer_installed "$key" snap:firefox native:firefox-esr native:firefox flatpak:org.mozilla.firefox
                        return
                ;;
                flatpak:io.github.ungoogled_software.ungoogled_chromium)
                        bm::prefer_installed "$key" "$key" flatpak:com.github.Eloston.UngoogledChromium
                        return
                ;;
                flatpak:net.mullvad.MullvadBrowser)
                        bm::prefer_installed "$key" native:mullvad-browser
                        return
                ;;
                vendor:steam)
                        bm::prefer_installed "$key" native:steam-launcher native:steam-installer native:steam
                        return
                ;;
        esac

        case "$bm_platform:$key" in
                suse:native:gnome-extensions-app)
                        if bm::suse_has_package gnome-extensions-app; then
                                echo native:gnome-extensions-app
                        else
                                echo native:gnome-extensions
                        fi
                ;;
                suse:native:gnome-shell-extension-appindicator)
                        if bm::suse_has_package gnome-shell-extension-appindicator; then
                                echo "$key"
                        else
                                echo extension:615
                        fi
                ;;
                *) echo "$key" ;;
        esac

}

bm::applies_here() {
        # Check whether a catalog condition matches this host.
        local condition=$1
        local package=$2
        local required

        if [[ $bm_platform == suse ]]; then

                case "$package" in
                        gtk3-metatheme-arc) bm::suse_has_package "$package" || return 1 ;;
                        gnome-shell-extension-appindicator) [[ ${bm_packages[native:gnome-shell]:-} ]] || return 1 ;;
                esac

        fi

        case "$condition" in
                '') return 0 ;;
                has:*)
                        # File-manager integrations stay removable after their host is gone.
                        required=${condition#has:}
                        [[ ${bm_packages[native:$required]:-} || ${bm_packages[native:$package]:-} ]]
                ;;
                *)
                        # Match a whole token in a comma-separated platform list.
                        [[ ,$condition, == *,"$bm_platform",* ]]
                ;;
        esac

}

bm::package_state() {
        # Report whether a native package is installed.
        local key=$1
        local store=${key%%:*}
        local package=${key#*:}

        # Vendor downloads install native packages, not a separate package store.
        if [[ $store == vendor ]]; then
                store=native
        fi

        if [[ $key == extension:615 ]]; then
                if bm::indicator_present; then bm_state[$key]=installed; else bm_state[$key]=missing; fi
        elif [[ $store == setup ]]; then
                bm_state[$key]=action
        elif [[ ${bm_unreadable[$store]:-} ]]; then
                bm_state[$key]=unknown
        elif [[ ${bm_packages[$store:$package]:-} ]]; then
                bm_state[$key]=installed
        else
                bm_state[$key]=missing
        fi
}

#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::                                              ::::::::::::::::::
#::::::::::::::    Read the menu without running recipes     ::::::::::::::::::
#::::::::::::::                                              ::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

bm::load() {
        # Load bundle entries and their installed states.
        local format=$1
        local recipe_file="$_SCRIPT_DIR/../../core/_rtd_recipies.info"
        local catalog store key name owners condition group

        # Read the complete result before showing any rows or accepting a request.
        # A syntax error or an invalid declaration must not produce a partial menu.
        bash -n -- "$recipe_file" || return 1
        bm_platform=$(bm::platform)
        catalog=$(python3 -I -B "$_SCRIPT_DIR/recipe_catalog.py" "$recipe_file" "$bm_platform") || return 1

        bm_names=()
        bm_recipes=()
        bm_keys=()
        bm_state=()
        bm_packages=()
        bm_unreadable=()

        for store in native flatpak snap; do
                if ! bm::inventory "$store" 2>/dev/null; then
                        bm_unreadable[$store]=1
                fi
        done

        # Headers begin with @. Delay printing one until we find a matching app.

        while IFS='|' read -r key name owners condition; do
                if [[ $key == @* ]]; then
                        group="$key|$name|$owners|$condition"
                        continue
                fi
                if ! bm::applies_here "$condition" "${key#*:}"; then
                        continue
                fi
                key=$(bm::package_key "$key")

                # An application can belong to multiple capabilities. Display it on
                # each page, but keep one package state and update every related receipt.
                if [[ ${bm_names[$key]:-} ]]; then
                        bm_recipes[$key]+=" $owners"
                else
                        bm_keys+=("$key")
                        bm_names[$key]=$name
                        bm_recipes[$key]=$owners
                        bm::package_state "$key"
                fi

                if [[ $format == list ]]; then
                        if [[ -n $group ]]; then
                                echo "$group"
                                group=""
                        fi
                        printf '%s|%s|%s\n' "$key" "$name" "${bm_state[$key]}"
                fi
        done <<< "$catalog"

        (( ${#bm_keys[@]} > 0 ))
}

#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::                                              ::::::::::::::::::
#::::::::::::::     Install or remove one selected title     ::::::::::::::::::
#::::::::::::::                                              ::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

bm::plan_bundle() {
        # Map an exact OEM receipt ID to the applicable missing members. Ignore
        # extras, and never broaden a software request into a one-way setup task.
        local recipe=$1 key matched=0
        [[ $recipe =~ ^[[:alnum:]_][[:alnum:]_.:+-]*$ ]] || return 2
        bm::load plan || return 1

        for key in "${bm_keys[@]}"; do
                [[ " ${bm_recipes[$key]} " == *" $recipe "* ]] || continue
                matched=1

                case "${bm_state[$key]}" in
                        missing) echo "$key" ;;
                        action) echo "Review this action separately in OEM setup." >&2; return 2 ;;
                        unknown) echo "Cannot read inventory for $key." >&2; return 1 ;;
                esac

        done

        if (( ! matched )); then echo "Unknown or inapplicable recipe: $recipe" >&2; return 2; fi
}

bm::run_recipe() {
        # Never interpret a command from a label or the UI. Only call a defined
        # recipe from the local library, using its validated recipe ID.
        local function_name="recipe:_$1"
        shift

        if ! declare -F "$function_name" >/dev/null; then
                echo "Missing recipe function: $function_name" >&2
                return 1
        fi
        "$function_name" "$@"
}

bm::install() {
        # Install the selected package or vendor action.
        local key=$1
        local package=${key#*:}

        case "$key" in
                flatpak:*)
                        # Flatseal is a separate choice, not a requirement for every app.
                        RTD_FLATPAK_ADD_FLATSEAL=0 software::from_flathub.org "$package" --system
                ;;
                snap:*)
                        software::from_snapcraft.io "$package" || return 1

                        case "$package" in
                                signal-desktop)
                                        snap set signal-desktop tray-icon=true || echo 'Tray integration unavailable.'
                                ;;
                                protonmail-bridge)
                                        snap connect protonmail-bridge:password-manager-service || echo 'Password service unavailable.'
                                ;;
                        esac

                ;;
                native:*)

                        case "$package" in
                                remmina-plugin-*|remmina-plugins-*) software::check_native_package_dependency remmina || return 1 ;;
                                7zip-rar)         software::check_native_package_dependency 7zip || return 1 ;;
                        esac

                        if [[ $bm_platform == suse ]]; then
                                # One resolver transaction. A separate availability probe can
                                # mistake a transient PackageKit lock for an absent package.
                                bm::zypper install -y "$package"
                        else
                                software::check_native_package_dependency "$package"
                        fi
                ;;
                vendor:*)
                        bm::run_recipe "${bm_recipes[$key]}" --product "$package"
                ;;
                extension:615)
                        # Fixed GNOME extension ID, never a URL or command from the UI.
                        command -v unzip >/dev/null || software::check_native_package_dependency unzip || return 1
                        command -v dbus-send >/dev/null || software::check_native_package_dependency dbus-1-tools || return 1
                        command -v curl >/dev/null || software::check_native_package_dependency curl || return 1
                        software::add_gnome_extensions 615 || bm::indicator_present || return 1
                        echo "Sign out and back in, then enable AppIndicator in GNOME Extensions."
                ;;
                setup:*)
                        system::preserve_graphical_session_environment >/dev/null 2>&1 || true
                        bm::run_recipe "$package"
                ;;
                *) return 2 ;;
        esac

}

bm::remove() {
        # Some historical recipes ignore --remove. Never replay an installer,
        # run global autoremove or request deletion of personal data.
        local package=${1#*:}

        case "$1" in
                flatpak:*)
                        software::_flatpak_cmd --system uninstall --app --noninteractive -y "$package"
                ;;
                snap:*)
                        software::from_snapcraft.io "$package" --remove
                ;;
                native:*|vendor:*)
                        # Both commands refuse to break a reverse dependency.
                        if [[ $bm_platform == apt ]]; then
                                dpkg --remove "$package"
                        else
                                rpm -e "$package"
                        fi
                ;;
                *) return 2 ;;
        esac

}

bm::verify() {
        # Recheck the installed state after a change.
        local requested=$1
        local expected=$2
        local store=${requested%%:*}
        local key backend actual

        if [[ $requested == extension:615 ]]; then
                [[ $expected == installed ]] && bm::indicator_present
                return
        fi
        # A configuration action has an exit status, not a package to query.
        if [[ $store == setup ]]; then
                return 0
        fi
        if [[ $store == vendor ]]; then
                store=native
        fi

        bm_packages=()
        if ! bm::inventory "$store"; then
                echo "Cannot verify $store package state." >&2
                return 1
        fi

        # Refresh the whole store: installing a plug-in can also install its host.

        for key in "${bm_keys[@]}"; do
                backend=${key%%:*}
                if [[ $backend == vendor ]]; then
                        backend=native
                fi
                if [[ $backend == "$store" ]]; then
                        bm::package_state "$key"
                fi
        done

        # The Steam download may have installed a distro-specific launcher.
        if [[ $requested == vendor:steam ]]; then
                actual=$(bm::package_key "$requested")
                if [[ $actual != "$requested" ]]; then
                        bm_state[$requested]=installed
                fi
        fi
        [[ ${bm_state[$requested]} == "$expected" ]]
}

#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::                                              ::::::::::::::::::
#::::::::::::::   Completion records and batch processing    ::::::::::::::::::
#::::::::::::::                                              ::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

bm::save_receipts() {
        # Only update affected records. A partial selection is not a full recipe.
        local file=$completed_bundles_list
        local tmp key recipe
        local -A affected=() complete=()

        for key in "$@"; do

                for recipe in ${bm_recipes[$key]}; do
                        if [[ $recipe != - ]]; then
                                affected[$recipe]=1
                                complete[$recipe]=1
                        fi
                done

        done

        if (( ${#affected[@]} == 0 )); then
                return 0
        fi

        for key in "${bm_keys[@]}"; do
                if [[ ${bm_state[$key]} != installed ]]; then

                        for recipe in ${bm_recipes[$key]}; do
                                complete[$recipe]=0
                        done

                fi
        done

        tmp=$(mktemp "${file}.XXXXXXXX") || return 1
        {
                if [[ -f $file ]]; then

                        while IFS= read -r recipe || [[ -n $recipe ]]; do
                                if [[ -n $recipe && ! ${affected[$recipe]:-} ]]; then
                                        echo "$recipe" || return 1
                                fi
                        done < "$file"

                fi

                for recipe in "${!affected[@]}"; do
                        if [[ ${complete[$recipe]} == 1 ]]; then
                                echo "$recipe" || return 1
                        fi
                done

        } > "$tmp" && mv -fT -- "$tmp" "$file"
}

bm::validate_selection() {
        # Reject unknown or incompatible catalog selections.
        local action=$1
        local key
        local -A seen=()
        shift

        # Validate the entire request before the first change. No arbitrary
        # package names, options or URLs from the GUI are allowed.

        for key in "$@"; do
                if [[ ! $key =~ ^[[:alnum:]_.:+-]+$ ]]; then
                        echo 'Invalid application key.' >&2
                        return 2
                fi
                if [[ -z ${bm_names[$key]:-} || ${seen[$key]:-} ]]; then
                        echo "Unknown or duplicate software selection: $key" >&2
                        return 2
                fi
                if [[ $key == extension:* && $action != install ]]; then
                        echo 'Manage the installed extension in GNOME Extensions.' >&2
                        return 2
                fi
                if [[ $key == setup:* && ( $action != install || $# != 1 ) ]]; then
                        echo 'OEM actions must be applied individually and cannot be reversed.' >&2
                        return 2
                fi
                seen[$key]=1
        done

}

bm::change_one() {
        # Apply one requested installation or removal.
        local action=$1
        local key=$2
        local expected=$3

        if [[ ${bm_state[$key]} == unknown ]]; then
                echo 'Package inventory unavailable. Check the package service and retry.' >&2
                return 1
        fi

        # Isolate installer environment changes and exit statements per title.
        if [[ ${bm_state[$key]} != "$expected" ]]; then
                if [[ $action == install ]]; then
                        (bm::install "$key" </dev/null) || return 1
                else
                        (bm::remove "$key" </dev/null) || return 1
                fi
        fi
        bm::verify "$key" "$expected"
}

bm::install_native_batch() {
        # Only ordinary, validated, missing native titles can share a transaction.
        # Do not combine irreversible setup, removals, store or vendor installers.
        # bm::verify refreshes all native states in one query after the transaction.
        local key package dependency
        local -a keys=() packages=()
        local -A seen=()

        for key in "$@"; do
                [[ $key == native:* && ${bm_state[$key]} == missing ]] || continue
                keys+=("$key")
                package=${key#native:}
                dependency=""

                case "$package" in
                        remmina-plugin-*|remmina-plugins-*) dependency=remmina ;;
                        7zip-rar) dependency=7zip ;;
                esac

                for package in "$dependency" "$package"; do
                        [[ -n $package && ! ${seen[$package]:-} ]] || continue
                        packages+=("$package")
                        seen[$package]=1
                done

        done

        (( ${#keys[@]} > 1 )) || return 0
        echo "RTD_BEGIN ${keys[0]}"
        echo "Installing ${#keys[@]} native titles together"
        # The catalog has already translated these names. Keep the system's
        # package identity for verification, even if a name is also an alias.
        if [[ $bm_platform == suse ]]; then
                bm::zypper install -y "${packages[@]}" || :
        else
                local _rtd_concrete=1
                software::add_native_package "${packages[@]}" || :
        fi
        bm::verify "${keys[0]}" installed || :

        for key in "${keys[@]}"; do
                if [[ ${bm_state[$key]} == installed ]]; then
                        verified[$key]=1
                fi
        done

}

bm::apply() {
        # Process the validated selection and report failures.
        : "${completed_bundles_list:=/etc/rtd/completed-bundles.info}"
        local action=$1
        local key target lock
        local result=0 count=0 bm_applying=yes
        local -a changed=()
        local -A verified=()
        shift
        (( $# > 0 )) || return 2

        case "$action" in
                install) target=installed ;;
                remove)  target=missing ;;
                *) return 2 ;;
        esac

        mkdir -p -- "${completed_bundles_list%/*}" || return 1
        exec {lock}>"${completed_bundles_list}.lock" || return 1
        if ! flock -n "$lock"; then
                echo 'Another bundle operation is running. Please retry later.' >&2
                return 1
        fi

        bm::load apply || return 1
        bm::validate_selection "$action" "$@" || return 2
        export RTD_NONINTERACTIVE=1 DEBIAN_FRONTEND=noninteractive GIT_TERMINAL_PROMPT=0 TERMUITXT=nocolor

        if [[ $action == install ]]; then bm::install_native_batch "$@"; fi

        for key in "$@"; do
                count=$((count + 1))
                echo "RTD_BEGIN $key"
                echo "[$count/$#] $action: ${bm_names[$key]}"

                if [[ ${verified[$key]:-} ]] || bm::change_one "$action" "$key" "$target"; then
                        bm_state[$key]=$target
                        changed+=("$key")
                        echo "RTD_OK $key"
                else
                        echo "Could not verify $action: ${bm_names[$key]}" >&2
                        echo "RTD_FAILED $key" >&2
                        result=1
                fi
        done

        if (( ${#changed[@]} > 0 )); then
                if ! bm::save_receipts "${changed[@]}"; then
                        echo 'Could not update bundle receipts.' >&2
                        return 1
                fi
        fi
        return "$result"
}
