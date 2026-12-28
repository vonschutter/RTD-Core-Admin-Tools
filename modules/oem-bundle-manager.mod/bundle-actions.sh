# shellcheck shell=bash
# Data-only catalog. Only a key recomputed from this installation's catalog
# may reach a package manager. In particular, never eval recipe text.
declare -A bm_names bm_recipes bm_state bm_packages bm_unreadable
declare -a bm_keys

bm::inventory() {
    local store=$1 output pkg
    # Read each system store once for the picker. A broken store is not empty.
    case $store in
        native)
            if [[ $bm_platform == apt ]] && command -v dpkg-query >/dev/null; then
                output=$(dpkg-query -W -f='${Package} ${db:Status-Status}\n') || return 1
                output=$(awk '$2=="installed" {print $1}' <<< "$output")
            elif command -v rpm >/dev/null; then
                output=$(rpm -qa --qf '%{NAME}\n') || return 1
            else
                return 1
            fi ;;
        flatpak)
            command -v flatpak >/dev/null || return 0
            output=$(timeout 15 flatpak --system list --app --columns=application) || return 1 ;;
        snap)
            command -v snap >/dev/null || return 0
            output=$(LC_ALL=C timeout 15 snap list) || return 1
            output=$(awk 'NR>1 {print $1}' <<< "$output") ;;
    esac
    while IFS= read -r pkg; do
        [[ -n $pkg ]] && bm_packages["$store:$pkg"]=1
    done <<< "$output"
    return 0
}

bm::resolve_key() {
    # Prefer the source already on this system. Never install a second copy
    # of a browser just because a distribution uses a different package.
    local key=$1 candidate
    shift
    for candidate in "$@"; do
        if [[ ${bm_packages[$candidate]:-} ]]; then printf '%s' "$candidate"; return; fi
    done
    printf '%s' "$key"
}

bm::load() {
    local format=$1 key title recipes condition source group package
    bm_names=(); bm_recipes=(); bm_keys=(); bm_state=(); bm_packages=(); bm_unreadable=()
    if command -v zypper >/dev/null; then bm_platform=suse
    elif command -v apt-get >/dev/null; then bm_platform=apt
    elif command -v dnf >/dev/null || command -v yum >/dev/null; then bm_platform=dnf
    else bm_platform=unknown; fi
    for source in native flatpak snap; do
        if ! bm::inventory "$source" 2>/dev/null; then bm_unreadable[$source]=1; fi
    done
    while IFS='|' read -r key title recipes condition; do
        case $key in
            ''|'#'*) continue ;;
            @*) group="$key|$title|$recipes|$condition"; continue ;;
        esac
        case $condition in
            '') ;;
            has:*) [[ ${bm_packages[native:${condition#has:}]:-} || ${bm_packages[native:${key#*:}]:-} ]] || continue ;;
            *) [[ ,$condition, == *,"$bm_platform",* ]] || continue ;;
        esac
        case $key in
            snap:firefox)
                key=$(bm::resolve_key "$key" snap:firefox native:firefox-esr native:firefox flatpak:org.mozilla.firefox) ;;
            flatpak:io.github.ungoogled_software.ungoogled_chromium)
                key=$(bm::resolve_key "$key" "$key" flatpak:com.github.Eloston.UngoogledChromium) ;;
            flatpak:net.mullvad.MullvadBrowser)
                key=$(bm::resolve_key "$key" native:mullvad-browser) ;;
            native:netcat)
                case $bm_platform in apt) key=native:netcat-openbsd ;; dnf) key=native:nmap-ncat ;; esac ;;
            native:qemu-kvm)
                if [[ $bm_platform == apt ]]; then key=native:qemu-system-x86; fi ;;
            native:wireguard)
                if [[ $bm_platform != apt ]]; then key=native:wireguard-tools; fi ;;
            vendor:steam)
                key=$(bm::resolve_key "$key" native:steam-launcher native:steam-installer native:steam) ;;
            native:virtualbox)
                if [[ $bm_platform == dnf ]]; then key=native:VirtualBox; fi ;;
        esac
        [[ $key =~ ^(flatpak|snap|native|vendor|setup):[[:alnum:]][[:alnum:]._:+-]*$ && -n $title && ! ${bm_names[$key]:-} ]] ||
            { echo "Invalid or duplicate catalog entry: $key" >&2; return 2; }
        bm_keys+=("$key")
        bm_names[$key]=$title
        bm_recipes[$key]=$recipes
        source=${key%%:*}; package=${key#*:}
        [[ $source != vendor ]] || source=native
        if [[ $source == setup ]]; then bm_state[$key]=action
        elif [[ ${bm_unreadable[$source]:-} ]]; then bm_state[$key]=unknown
        elif [[ ${bm_packages[$source:$package]:-} ]]; then bm_state[$key]=installed
        else bm_state[$key]=missing
        fi
        if [[ $format == list ]]; then
            if [[ -n $group ]]; then printf '%s\n' "$group"; group=; fi
            printf '%s|%s|%s\n' "$key" "$title" "${bm_state[$key]}"
        fi
    done < "$_SCRIPT_DIR/catalog.psv" || return 1
    (( ${#bm_keys[@]} > 0 ))
}

bm::install_vendor() {
    local package=$1
    case $package in
        teamviewer) recipe:_RDP:_Team_Viewer_Remote_Desktop ;;
        icaclient) recipe:_RDP:_Citrix_App ;;
        nautilus-dropbox) recipe:_CLOUD:_Dropbox_Cloud_Storage ;;
        megasync|megacmd|*-megasync)
            if [[ $package == *-megasync ]] && ! software::is_native_package_installed megasync; then
                recipe:_CLOUD:_MEGA_Cloud_Storage --product megasync || return 1
            fi
            recipe:_CLOUD:_MEGA_Cloud_Storage --product "$package" ;;
        steam) recipe:_Top_Curated_Games_for_Linux --steam-only ;;
        mullvad-vpn) recipe:_SEC:_VPN_Software --mullvad-only ;;
        proton-*) recipe:_SEC:_Proton_Suite_of_Ecrypted_Services --product "$package" ;;
        *) return 2 ;;
    esac
}

bm::install() {
    local key=$1 pkg=${1#*:}
    case $key in
        flatpak:*) RTD_FLATPAK_ADD_FLATSEAL=0 software::from_flathub.org "$pkg" --system ;;
        snap:*)
            software::from_snapcraft.io "$pkg" || return 1
            case $pkg in
                signal-desktop) snap set signal-desktop tray-icon=true || echo 'Tray integration unavailable.' ;;
                protonmail-bridge) snap connect protonmail-bridge:password-manager-service || echo 'Password service unavailable.' ;;
            esac ;;
        native:*)
            case $pkg in
                remmina-plugin-*) software::check_native_package_dependency remmina || return 1 ;;
                7zip-rar) software::check_native_package_dependency 7zip || return 1 ;;
            esac
            software::check_native_package_dependency "$pkg" ;;
        vendor:*) bm::install_vendor "$pkg" ;;
        setup:*)
            system::preserve_graphical_session_environment >/dev/null 2>&1 || true
            "recipe:_$pkg" ;;
        *) return 2 ;;
    esac
}

bm::remove() {
    # Several historical recipes ignore --remove. Never replay an installer
    # here, run global autoremove, or delete an application's user data.
    local pkg=${1#*:}
    case $1 in
        flatpak:*) software::_flatpak_cmd --system uninstall --app --noninteractive -y "$pkg" ;;
        snap:*) software::from_snapcraft.io "$pkg" --remove ;;
        native:*|vendor:*)
            # These refuse removal if it would break a reverse dependency.
            if [[ $bm_platform == apt ]]; then dpkg --remove "$pkg"
            else rpm -e "$pkg"; fi ;;
        *) return 2 ;;
    esac
}

bm::verify() {
    local key=$1 expected=$2 store=${1%%:*} package=${1#*:} other backend
    [[ $store != vendor ]] || store=native
    [[ $store != setup ]] || return 0
    bm_packages=()
    bm::inventory "$store" || { echo "Cannot verify $store package state." >&2; return 1; }
    # A plug-in can have pulled in its host application. Count it when
    # reconciling receipts but never add it to the removal request.
    for other in "${bm_keys[@]}"; do
        backend=${other%%:*}
        [[ $backend != vendor ]] || backend=native
        [[ $store == "$backend" && $other != vendor:steam ]] || continue
        if [[ ${bm_packages[$backend:${other#*:}]:-} ]]; then bm_state[$other]=installed
        else bm_state[$other]=missing; fi
    done
    if [[ $key == vendor:steam ]]; then
        package=$(bm::resolve_key native:steam native:steam-launcher native:steam-installer)
        package=${package#*:}
    fi
    if [[ ${bm_packages[$store:$package]:-} ]]; then bm_state[$key]=installed
    else bm_state[$key]=missing; fi
    [[ ${bm_state[$key]} == "$expected" ]]
}

bm::save_receipts() {
    # A capability can split an older recipe or include apps from several.
    # Only update affected records. A partial selection is not a full recipe.
    local file=$completed_bundles_list tmp key recipe
    local -A complete=() affected=()
    for key in "$@"; do
        for recipe in ${bm_recipes[$key]}; do
            [[ $recipe != - ]] || continue
            affected[$recipe]=1; complete[$recipe]=1
        done
    done
    for key in "${bm_keys[@]}"; do
        [[ ${bm_state[$key]} != installed ]] || continue
        for recipe in ${bm_recipes[$key]}; do complete[$recipe]=0; done
    done
    (( ${#affected[@]} )) || return 0
    tmp=$(mktemp "${file}.XXXXXXXX") || return 1
    {
        if [[ -f $file ]]; then
            while IFS= read -r recipe || [[ -n $recipe ]]; do
                [[ -n $recipe && ! ${affected[$recipe]:-} ]] || continue
                printf '%s\n' "$recipe" || return 1
            done < "$file"
        fi
        for recipe in "${!affected[@]}"; do
            if [[ ${complete[$recipe]} == 1 ]]; then printf '%s\n' "$recipe" || return 1; fi
        done
    } > "$tmp" && mv -fT -- "$tmp" "$file"
}

bm::apply() {
    : "${completed_bundles_list:=/etc/rtd/completed-bundles.info}"
    local action=$1 key target rc=0 count=0
    shift
    local -a changed=()
    local -A seen=()
    case $action in install) target=installed ;; remove) target=missing ;; *) return 2 ;; esac
    (( $# )) || return 2
    mkdir -p -- "${completed_bundles_list%/*}" || return 1
    local lock
    exec {lock}>"${completed_bundles_list}.lock" || return 1
    flock -n "$lock" || { echo 'Another bundle operation is running. Please retry later.' >&2; return 1; }
    bm::load apply || return 1
    # Validate the entire request before the first change. No user-supplied
    # package names, commands, URLs or options are forwarded to the library.
    for key in "$@"; do
        [[ $key =~ ^[[:alnum:]_.:+-]+$ && -n ${bm_names[$key]:-} && ! ${seen[$key]:-} ]] ||
            { echo "Unknown or duplicate software selection: $key" >&2; return 2; }
        seen[$key]=1
        if [[ $key == setup:* && ( $action != install || $# != 1 ) ]]; then
            echo 'OEM actions must be applied individually and cannot be reversed.' >&2
            return 2
        fi
    done
    export RTD_NONINTERACTIVE=1 DEBIAN_FRONTEND=noninteractive GIT_TERMINAL_PROMPT=0 TERMUITXT=nocolor
    for key in "$@"; do
        count=$((count + 1))
        printf 'RTD_BEGIN %s\n[%d/%d] %s: %s\n' "$key" "$count" "$#" "$action" "${bm_names[$key]}"
        if [[ ${bm_state[$key]} == unknown ]]; then
            echo 'Package inventory unavailable. Check the package service and retry.' >&2
        elif { [[ ${bm_state[$key]} == "$target" ]] || ( "bm::$action" "$key" </dev/null ); } &&
             bm::verify "$key" "$target"; then
            bm_state[$key]=$target
            changed+=("$key")
            printf 'RTD_OK %s\n' "$key"
            continue
        fi
        printf 'Could not verify %s: %s\nRTD_FAILED %s\n' "$action" "${bm_names[$key]}" "$key" >&2
        rc=1
    done
    if (( ${#changed[@]} )); then
        bm::save_receipts "${changed[@]}" || { echo 'Could not update bundle receipts.' >&2; return 1; }
    fi
    return "$rc"
}
