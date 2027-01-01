#!/usr/bin/env bash
#::                    RTD CUSTOM RECIPE HANDLERS // Linux
#:: Author(s):    Vonschutter and the RTD team
#:: Version:      1.01
#:: Purpose:      Supply reviewed actions that cannot be expressed as package lists.
#:: Value:        One implementation for software menus and automated OEM workflows.
#:: Usage:        Authoring source only. Rebuild and review both generated outputs.
#:: Examples:     python3 core/software/build.py --check
#::               rtd-oem-bundle-manager → OEM setup (authorize system changes)
#:: Dependencies: _rtd_library at runtime; Python and PyYAML for the compiler.
#::               GNOME OEM setup uses Studio under themes/ and prepares shared assets as administrator, then
#::               applies desktop settings without changing the user’s terminal style.
#
# Only put operations that cannot be described as package lists here: vendor
# setup, user-session work, conditional installs and explicit one-way actions.
# build.py copies each function into the standalone Bash compatibility file.
# The identifier must exactly match a handler: true recipe in recipes.yaml.
# Keep outer closing braces in column one, nested braces indented. The GTK
# reader never executes or parses this file. See README.md for the contract.

# ---------- Browser and communication setup: keep existing browsers and handle tray integration.
recipe:_Internet_Browsing_Private () {
        # The full OEM recipe preserves an existing Firefox installation.
        software::from_flathub.org com.brave.Browser "$@"
        if ! command -v firefox >/dev/null; then
                software::from_snapcraft.io firefox "$@"
        fi
        software::from_flathub.org io.github.ungoogled_software.ungoogled_chromium "$@"
        software::from_flathub.org org.torproject.torbrowser-launcher "$@"

        # Prefer the distro-specific Mullvad repository in the full OEM install.
        local distribution_type
        distribution_type=$(system::distribution_type)

        case ${distribution_type} in
                "ubuntu" | "debian" )
                        software::check_native_package_dependency curl
                        curl -fsSLo /usr/share/keyrings/mullvad-keyring.asc https://repository.mullvad.net/deb/mullvad-keyring.asc
                        echo "deb [signed-by=/usr/share/keyrings/mullvad-keyring.asc arch=$( dpkg --print-architecture )] https://repository.mullvad.net/deb/stable $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/mullvad.list
                        tool::up_2_date
                        software::add_native_package mullvad-browser || software::from_flathub.org net.mullvad.MullvadBrowser "$@"
                ;;
                "fedora" | "redhat" )
                        software::check_native_package_dependency dnf-utils
                        dnf config-manager addrepo --from-repofile=https://repository.mullvad.net/rpm/stable/mullvad.repo
                        dnf config-manager --add-repo https://repository.mullvad.net/rpm/stable/mullvad.repo
                        tool::up_2_date
                        software::add_native_package mullvad-browser || software::from_flathub.org net.mullvad.MullvadBrowser "$@"
                ;;
                "suse" )
                        write_warning "NOTE: This wrapper is not verified by, affiliated with, or supported by Mullvad AB."
                        write_warning "NOTE: Installing the flathub version of Mullvad browser."
                        software::from_flathub.org net.mullvad.MullvadBrowser "$@"
                ;;
                * )
                        software::from_flathub.org net.mullvad.MullvadBrowser "$@"
                ;;
        esac

}

recipe:_SEC:_Secure_Communication_Options () {
        # Prepare secure messaging clients and desktop integration.
        software::from_snapcraft.io signal-desktop "$@"
        snap set signal-desktop tray-icon=true

        software::from_flathub.org org.telegram.desktop "$@"
}

# ---------- Archives: distinguish required readers from optional, licensed codecs.
recipe:_ADM:_Compression_Tools () {
        # Install archive tools with optional codecs where available.
        local status=0

        software::from_flathub.org io.github.peazip.PeaZip "$@" || status=1

        if hash dnf &>/dev/null ; then
                write_information "Fedora based software management found, assuming fedora based distribution..."
                # Current Fedora provides 7zip; older releases used p7zip.
                # The shared command dependency resolves the appropriate provider.
                software::add_native_package zip
        elif hash zypper &>/dev/null ; then
                write_information "OpenSUSE based software management found, assuming OpenSUSE based distribution..."
                software::check_native_package_dependency 7zip || status=1
                software::add_native_package zip unar
        elif hash apt &>/dev/null ; then
                write_information "Debian based software management found, assuming Debian based distribution..."
                software::check_native_package_dependency 7zip || status=1
                # Repository-dependent extras use the best-effort installer.
                software::add_native_package zip rar 7zip-rar
        else
                write_error "No supported software management found, assuming unsupported distribution..."
                status=1
        fi

        dependency::command_exists --silent 7z || status=1
        return "$status"
}

# ---------- Cloud integrations: --product selects the one reviewed vendor component.
recipe:_CLOUD:_Dropbox_Cloud_Storage () {
        # Apply the requested Dropbox integration.
        write_status "Installing Dropbox Cloud Storage Sync..."
        if hash apt &>/dev/null; then
                write_warning "The Dropbox Debian package targets Ubuntu."
                software::vendor_download_and_install "https://www.dropbox.com/download?dl=packages/ubuntu/dropbox_2022.12.05_amd64.deb" || return "$?"
                software::check_native_package_dependency nautilus-dropbox
        elif hash dnf &>/dev/null; then
                software::vendor_download_and_install "https://www.dropbox.com/download?dl=packages/fedora/nautilus-dropbox-2022.12.05-1.fedora.x86_64.rpm" || return "$?"
                software::check_native_package_dependency nautilus-dropbox
        elif hash zypper &>/dev/null; then
                write_error "SUSE is not supported by Dropbox. You may try to download and compile it yourself
        at: https://help.dropbox.com/installs/linux-commands"
                return 1
        else
                write_error "No supported Dropbox installer was found."
                return 1
        fi
}

recipe:_CLOUD:_MEGA_Cloud_Storage () {
        # Resolve the selected MEGA product for the host distribution.
        if [[ "${1:-}" == "--remove" ]]; then
                write_information "Removing MEGA nz file crypto sync utility..."
                software::remove_native_software_package megasync
                software::remove_native_software_package megacmd
                software::remove_native_software_package nautilus-megasync
                software::remove_native_software_package thunar-megasync
                software::remove_native_software_package nemo-megasync
                software::remove_native_software_package dolphin-megasync
                return 0
        fi
        write_status "Installing MEGA nz file crypto sync utility..."

        local distro_type
        distro_type=$(system::distribution_type)

        # Each MEGA product has a separate distro-specific download.
        fetch_mega_file() {
                # Build the platform-specific MEGA package URL.
                local product="$1"
                local distro_version TGT URL
                write_status "Looking for download URL for OS Type: [$distro_type] "

                case $distro_type in
                        "ubuntu" | "pop" | "linuxmint" )
                                # Grab the Ubuntu name and version and format it like Mega does their download URL...
                                distro_version=$(. /etc/os-release; printf '%s' "${VERSION_ID:-}")
                                URL="https://mega.nz/linux/repo/xUbuntu_${distro_version}/amd64/${product}-xUbuntu_${distro_version}_amd64.deb"
                                write_information "Downloading ${product} from: ${URL}"
                        ;;
                        "debian" )
                                distro_version=$(. /etc/os-release; printf '%s' "${VERSION_ID%%.*}")
                                URL="https://mega.nz/linux/repo/Debian_${distro_version}/amd64/${product}-Debian_${distro_version}_amd64.deb"
                                write_information "Downloading ${product} from: ${URL}"
                        ;;
                        "suse" | "opensuse" )
                                # MEGA uses the openSUSE release name in its download path.
                                TGT=$(hostnamectl | awk -F ': ' '/Operating System:/ {gsub(/ /, "_", $2); print $2}')
                                URL="https://mega.nz/linux/repo/${TGT}/x86_64/${product}-${TGT}.x86_64.rpm"
                                write_information "Downloading ${product} from: ${URL}"
                        ;;
                        "fedora" | "redhat" )
                                # Grab the Fedora name and version and format it like Mega does their download URL...
                                distro_version=$(. /etc/os-release; printf '%s' "${VERSION_ID%%.*}")
                                TGT="Fedora_${distro_version}"
                                URL="https://mega.nz/linux/repo/${TGT}/x86_64/${product}-${TGT}.x86_64.rpm"
                                write_information "Downloading ${product} from: ${URL}"
                        ;;
                        *)
                                write_error "I am not sure how to find the Mega sync download for $( hostnamectl |grep "Operating") "
                                write_error "Check the supported platforms at:"
                                write_error "https://mega.nz/sync"
                esac

                # Pass only the resolved URL to the shared package installer.
                write_information "🌐 Downloading ${product} from: ${URL}"
                if [[ -n "${URL}" ]] && software::vendor_download_and_install "${URL}"; then
                        write_information "✅ Installed: ${product}"
                else
                        write_error "❌ Failed to install: ${product}"
                        return 1
                fi
        }
        if [[ ${1:-} == --product ]]; then

                case ${2:-} in
                        megasync|megacmd)
                                fetch_mega_file "$2"
                                return
                        ;;
                        nautilus-megasync|thunar-megasync|nemo-megasync|dolphin-megasync)
                                if ! software::is_native_package_installed megasync; then
                                        fetch_mega_file megasync || return 1
                                fi
                                fetch_mega_file "$2"
                                return
                        ;;
                        *) return 2 ;;
                esac

        fi
        fetch_mega_file megasync
        fetch_mega_file megacmd

        if software::is_native_package_installed nautilus ; then fetch_mega_file nautilus-megasync ; fi
        if software::is_native_package_installed thunar ; then fetch_mega_file thunar-megasync ; fi
        if software::is_native_package_installed nemo ; then fetch_mega_file nemo-megasync ; fi
        if software::is_native_package_installed dolphin ; then fetch_mega_file dolphin-megasync ; fi
}

# ---------- Media and gaming: codecs, store setup and optional game downloads.
recipe:_Media:_Video_Editing () {
        # Install the video editing applications and supporting packages.
        software::ensure_restricted_codecs

        software::from_flathub.org com.makemkv.MakeMKV "$@"
        software::from_flathub.org org.kde.subtitlecomposer "$@"
        software::from_snapcraft.io k3b "$@"
        software::from_flathub.org org.blender.Blender "$@"
        software::from_flathub.org org.shotcut.Shotcut "$@"
        software::from_flathub.org org.kde.kdenlive "$@"
        software::from_flathub.org org.bunkus.mkvtoolnix-gui "$@"
        software::from_flathub.org fr.handbrake.ghb "$@"
        software::from_flathub.org com.ozmartians.VidCutter "$@"
        software::from_flathub.org com.obsproject.Studio "$@"
        software::from_flathub.org org.openshot.OpenShot "$@"
        software::from_flathub.org io.github.jliljebl.Flowblade "$@"
}

recipe:_Top_Curated_Games_for_Linux () {
        # The picker can request Steam alone. Only full OEM runs include games.
        if [[ ${1:-} != --steam-only && ${1:-} != --product ]]; then
                software::from_flathub.org "com.play0ad.zeroad" "$@"
                software::from_flathub.org "net.supertuxkart.SuperTuxKart" "$@"
                software::from_flathub.org "com.github.fabiocolacio.marsshooter" "$@"
                software::from_flathub.org "com.mojang.Minecraft" "$@"
                software::from_flathub.org "com.moddb.TotalChaos" "$@"
                software::from_flathub.org "com.viewizard.AstroMenace" "$@"
                software::from_flathub.org "io.github.EndlessSky.endless-sky" "$@"
                software::from_flathub.org "com.albiononline.AlbionOnline" "$@"
                software::from_flathub.org "com.endlessnetwork.aqueducts" "$@"
                software::from_flathub.org "de.billardgl.Billardgl" "$@"
                software::from_flathub.org "ws.openarena.OpenArena" "$@"
        fi

        # Removal must never fall through to either installation path.
        if [[ "${1:-}" == --remove ]]; then
                if software::is_native_package_installed steam; then
                        software::remove_native_software_package steam || return "$?"
                fi
                return 0
        fi
        # The strict helper treats an existing installation as success and verifies new installs.
        if software::check_native_package_dependency steam; then
                return 0
        fi
        local package_url="" distribution
        if command -v rpm &>/dev/null; then
                package_url="https://steamcdn-a.akamaihd.net/client/installer/steam.rpm"
        elif command -v apt &>/dev/null; then
                package_url="https://steamcdn-a.akamaihd.net/client/installer/steam.deb"
        fi
        if [[ -n "$package_url" ]]; then
                software::vendor_download_and_install "$package_url" || return "$?"
        else
                distribution=$(lsb_release -sd 2>/dev/null || echo "this distribution")
                write_error "Unable to find a Steam download for $distribution. See https://store.steampowered.com/about/"
                return 1
        fi
        return 0
}

# ---------- Developer tools and virtualization: system packages, groups and vendor setup.
recipe:_Office:_Developer_Software () {
        # Provision developer packages and optional editor defaults.
        software::add_native_package build-essential git

        software::from_snapcraft.io gitkraken "$@"
        software::from_flathub.org com.visualstudio.code "$@"
        software::from_snapcraft.io nvim "$@"

        # Only the full developer recipe customizes Neovim for new accounts.
        git clone https://github.com/NvChad/NvChad "/home/${SUDO_USER}/.config/nvim" --depth 1
        chown -R "$SUDO_USER" "/home/${SUDO_USER}/.config/nvim"
        mkdir -p /etc/skel/.config
        cp -u -R "/home/${SUDO_USER}/.config/nvim" "/etc/skel/.config/nvim"
}

recipe:_Virtualization:_VirtualBox () {
        # Install distribution-specific VirtualBox support and USB permissions.
        check_dependencies virt-what

        # The distro determines the package names and the source of kernel modules.
        if virt-what ; then
                write_warning "This computer is likely a Virtual Machine ( $(virt-what) ) and using Virtualbox inside a VM is not recommended."
        else
                if hash apt &>/dev/null ; then
                        write_information "--- Installing VirtualBox in Debian based system if available..."
                        # Unlike RPM based systems DEB's are allowed to ask questions in the middle of an install:
                        echo virtualbox virtualbox/module-compilation-allowed boolean true | /usr/bin/debconf-set-selections
                        echo virtualbox virtualbox/delete-old-modules boolean true | /usr/bin/debconf-set-selections

                        for i in virtualbox virtualbox-dkms virtualbox-ext-pack virtualbox-guest-additions-iso
                                do
                                software::check_native_package_dependency "$i"
                        done

                        [[ "$DESKTOP_SESSION" == "plasma" ]] || software::check_native_package_dependency virtualbox-qt

                        # Ensure that the current user can use USB etc...
                        if id -nG "$SUDO_USER" | grep -qw "vboxusers"; then
                                write_information "$SUDO_USER already belongs to vboxusers group"
                        else
                                usermod -G vboxusers -a "$SUDO_USER"
                        fi
                elif hash dnf &>/dev/null; then
                        write_information "Installing VirtualBox in a Red Hat based system if available..."
                        software::check_native_package_dependency VirtualBox
                        if wget -q https://www.virtualbox.org/download/oracle_vbox.asc -O- | rpm --import - ; then
                                write_information "Oracle public key imported successfully..."
                        else
                                write_error "Oracle public key import failed..."
                                return 1
                        fi

                        cat > /etc/yum.repos.d/virtualbox.repo <<-'EOF'
			[VirtualBox]
			name=Fedora $releasever - $basearch - VirtualBox
			baseurl=http://download.virtualbox.org/virtualbox/rpm/fedora/$releasever/$basearch
			enabled=1
			gpgcheck=1
			repo_gpgcheck=1
			gpgkey=https://www.virtualbox.org/download/oracle_vbox.asc
			EOF
                        dnf -y install @development-tools kernel-devel kernel-headers dkms -y
                        dnf -y install VirtualBox
                elif hash zypper &>/dev/null ; then
                        write_information "Installing virtualbox in a SUSE based system..."

                        for i in virtualbox virtualbox-dkms virtualbox-ext-pack virtualbox-guest-additions-iso
                                do
                                software::check_native_package_dependency "$i"
                        done

                        [[ "$DESKTOP_SESSION" == "plasma" ]] || software::check_native_package_dependency virtualbox-qt

                        # Ensure that the current user can use USB etc...
                        if id -nG "$SUDO_USER" | grep -qw "vboxusers"; then
                                write_information "$SUDO_USER already belongs to vboxusers group"
                        else
                                usermod -G vboxusers -a "$SUDO_USER"
                        fi
                else
                        write_error "No supported packaging system detected for special case of installing Virtual Box! "
                fi
        fi
}

recipe:_ADM:_Linux_Subsystem_for_Windows () {
        # Set up the requested Windows compatibility components.
        software::add_native_package wine
        software::add_native_package winetricks
        distribution_type=$(system::distribution_type)

        case ${distribution_type} in
                "ubuntu" | "debian" )
                        dpkg --add-architecture i386 && apt-get update && apt-get -y install wine32:i386 || {
                                write_error "Failed to install 32-bit Wine support. Please check your system. Wine tries to install 32-bit support by default."
                        }
                ;;
        esac

        software::from_snapcraft.io dosbox-x "$@"
        software::from_snapcraft.io acrordrdc "$@"
        software::from_snapcraft.io notepad-plus-plus "$@"
        software::from_snapcraft.io resourcehacker "$@"
        software::from_snapcraft.io multicommander "$@"
}

# ---------- Remote support: platform-specific vendor installers.
recipe:_RDP:_Team_Viewer_Remote_Desktop () {
        # Choose the TeamViewer package for the host distribution.
        write_status  "Installing Teamviewer..."

        # Download either a deb or an rpm depending on what package format this system supports.
        # Team Viewer has a special package for SUSE; thus we check if OS is suse or not as well.
        if hash apt &>/dev/null; then
                software::vendor_download_and_install https://download.teamviewer.com/download/linux/teamviewer_amd64.deb
        elif hash zypper &>/dev/null; then
                software::vendor_download_and_install https://download.teamviewer.com/download/linux/teamviewer-suse.x86_64.rpm
        elif hash dnf &>/dev/null; then
                software::vendor_download_and_install https://download.teamviewer.com/download/linux/teamviewer.x86_64.rpm
        else
                write_error "No supported RPM or DEB package manager found."
        fi
}

recipe:_RDP:_Citrix_App () {
        # Prepare Citrix Workspace with platform-specific prerequisites.
        write_status "Installing Citrix Workspace..."
        if hash apt &>/dev/null; then
                write_warning "Please NOTE that Citrix only supports Ubuntu"
                software::vendor_download_and_install "https://downloads.citrix.com/22439/icaclient_23.11.0.82_amd64.deb?__gda__=exp=1705538522~acl=/*~hmac=6a7fae42307cba95d027460b757da754de67be03b83e91475a1004be65bfbecd"
                # Special requirement for Citrix Workspace on Ubuntu 20.04
                if [[ "$(lsb_release -si)" == "Ubuntu" && "$(lsb_release -sr)" == "20.04" ]]; then
                        apt-get install libunwind-12 libc++-12-dev libc++1-12 libc++abi-12-dev libc++abi1-12 -y
                fi
        elif hash dnf &>/dev/null; then
                write_warning "Please NOTE that Citrix only supports Ubuntu"
                software::vendor_download_and_install "https://downloads.citrix.com/22439/ICAClient-rhel-23.11.0.82-0.x86_64.rpm?__gda__=exp=1705538522~acl=/*~hmac=6a7fae42307cba95d027460b757da754de67be03b83e91475a1004be65bfbecd"
        elif hash zypper &>/dev/null; then
                write_warning "Please NOTE that Citrix only supports Ubuntu"
                software::vendor_download_and_install "https://downloads.citrix.com/22439/ICAClient-suse-23.11.0.82-0.x86_64.rpm?__gda__=exp=1705538522~acl=/*~hmac=6a7fae42307cba95d027460b757da754de67be03b83e91475a1004be65bfbecd"
        else
                write_error "No supported packaging system detected for special case of installing Citrix Workspace! "
        fi
}

# ---------- Privacy tools: preserve product selection and removal semantics.
recipe:_SEC:_Proton_Suite_of_Ecrypted_Services () {
        # Apply the selected Proton product operation.
        local distribution_type fedora_version package
        if [[ "${1:-}" == "--remove" ]]; then

                for package in proton-vpn-gnome-desktop proton-vpn-cli proton-authenticator protonvpn-stable-release; do
                        software::remove_native_software_package "${package}"
                done

                return 0
        fi

        # The interactive manager can request a single vendor product. The
        # unattended recipe continues to install the suite.
        local product=all extension
        if [[ ${1:-} == --product ]]; then
                product=${2:-}

                case "$product" in
                        proton-vpn-cli|proton-vpn-gnome-desktop|proton-authenticator) ;;
                        *) return 2 ;;
                esac

        else
                software::from_snapcraft.io proton-mail
                software::from_snapcraft.io proton-pass
                if software::from_snapcraft.io protonmail-bridge; then
                        snap connect protonmail-bridge:password-manager-service || write_warning "Connect protonmail-bridge:password-manager-service manually before using Bridge."
                fi
        fi
        distribution_type=$(system::distribution_type)

        case $distribution_type in
                ubuntu|debian) extension=deb ;;
                fedora|redhat) extension=rpm ;;
                *)
                        write_warning "Proton native installs are not configured for ${distribution_type}."
                        # A full suite still includes the Snap applications on this platform.
                        [[ $product == all ]]
                        return
                ;;
        esac

        # Authenticator does not need the VPN repository or desktop indicators.
        if [[ $product != proton-authenticator ]]; then
                if ! software::is_native_package_installed protonvpn-stable-release; then
                        if [[ $extension == deb ]]; then
                                software::vendor_download_and_install "https://repo.protonvpn.com/debian/dists/stable/main/binary-all/protonvpn-stable-release_1.0.8_all.deb" || return 1
                                apt-get update || return 1
                        else
                                fedora_version=$(. /etc/os-release; printf '%s' "${VERSION_ID%%.*}")
                                software::vendor_download_and_install "https://repo.protonvpn.com/fedora-${fedora_version}-stable/protonvpn-stable-release/protonvpn-stable-release-1.0.3-1.noarch.rpm" || return 1
                                dnf -y makecache --refresh || return 1
                        fi
                fi
                if [[ $product == all ]]; then
                        software::add_native_package proton-vpn-gnome-desktop proton-vpn-cli
                else
                        software::check_native_package_dependency "$product" || return 1
                fi
                if [[ $product != proton-vpn-cli ]]; then
                        if [[ $extension == deb ]]; then
                                software::add_native_package libayatana-appindicator3-1 gir1.2-ayatanaappindicator3-0.1 gnome-shell-extension-appindicator
                        else
                                software::add_native_package libappindicator-gtk3 gnome-shell-extension-appindicator gnome-extensions-app
                        fi
                fi
        fi

        if [[ $product == all || $product == proton-authenticator ]]; then
                software::vendor_download_and_install "https://proton.me/download/authenticator/linux/ProtonAuthenticator.${extension}"
        fi
}

recipe:_SEC:_VPN_Software () {
        # Do not install other VPN clients when the user chose only Mullvad.
        if [[ ${1:-} != --mullvad-only && ${1:-} != --product ]]; then
                software::add_native_package wireguard
                software::add_native_package openvpn
        fi

        distribution_type=$(system::distribution_type)

        case ${distribution_type} in
                "ubuntu" | "debian" )
                        software::check_native_package_dependency curl || return 1
                        curl -fsSLo /usr/share/keyrings/mullvad-keyring.asc https://repository.mullvad.net/deb/mullvad-keyring.asc || return 1
                        echo "deb [signed-by=/usr/share/keyrings/mullvad-keyring.asc arch=$( dpkg --print-architecture )] https://repository.mullvad.net/deb/stable $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/mullvad.list
                        apt-get update || return 1
                        software::check_native_package_dependency mullvad-vpn
                ;;
                "fedora" | "redhat" )
                        software::check_native_package_dependency curl || return 1
                        dnf config-manager addrepo --from-repofile=https://repository.mullvad.net/rpm/stable/mullvad.repo
                        dnf config-manager --add-repo https://repository.mullvad.net/rpm/stable/mullvad.repo
                        dnf -y makecache --refresh || return 1
                        software::check_native_package_dependency mullvad-vpn
                ;;
                * )
                        write_error "Supported distribution ( ${distribution_type} ) not found: skipping..."
                ;;
        esac

}

# ---------- One-way setup actions: isolated from package installs and removal.
recipe:_OEM:_Themes_and_Tweaks () {
        # Prepare shared assets before applying desktop preferences as the user.
        local RTD_NONINTERACTIVE=1 DEBIAN_FRONTEND=noninteractive GIT_TERMINAL_PROMPT=0
        export RTD_NONINTERACTIVE DEBIAN_FRONTEND GIT_TERMINAL_PROMPT
        write_status "Applying system settings, themes and desktop defaults..."

        connect_snap_theme() {
                # Connect a Snap application to its theme provider.
                local theme=$1 plug
                command -v snap >/dev/null || return 0

                while read -r plug; do
                        sudo -n snap connect "$plug" "$theme:gtk-3-themes"
                done < <(snap connections | awk '/gtk-common-themes:gtk-3-themes/ {print $2}')

        }

        # System-wide work runs as administrator, before any user-session steps.
        recipe:_ADM:_Compression_Tools
        security::enable_firewall --minecraft
        oem::rtd_tools_make_launchers
        oem::check_boot_splash_screen_enable /opt/rtd/preseed.cfg
        oem::check_boot_splash_screen_enable /root/original-ks.cfg
        system::tune_system_power_profile

        # GNOME: install the tools and extensions before applying user settings.
        if ps -e | grep -q "gnome-shell"; then
                write_information "Configuring GNOME..."
                if [[ $(system::distribution_type) == fedora ]]; then
                        software::check_native_package_dependency fedora-workstation-repositories
                fi

                software::add_native_package gnome-tweaks make sassc gettext

                # Prefer packaged versions of the extension managers.
                if command -v zypper >/dev/null; then
                        local extensions_app=gnome-extensions-app
                        if ! software::is_native_package_available "$extensions_app"; then
                                extensions_app=gnome-extensions
                        fi
                        software::add_native_package extension-manager "$extensions_app"
                else
                        software::add_native_package gnome-shell-extension-manager gnome-extensions-app
                fi

                # Install the wanted shell extensions that can be found in the distributions repository
                #   615:    appindicator
                #   517:    caffeine
                #   1319:   gsconnect       8:  Places Status Indicator
                #   6:  application-menu    3628:   ArcMenu
                #   97:     Coverflow Alt-Tab
                #   7:  removable-drive-menu    1852:   GameMode
                # Theme Studio owns the layout extensions. Only add the other OEM choices.
                software::ensure_capability gnome-menu || return 1
                software::add_gnome_extensions 615 517 1319 6 7 1852 97 3628 8
                # Setup already registers the shared icons and backgrounds. Request
                # only the extra GTK packs and fonts here: the legacy automatic path
                # replaces ~/.bashrc as root and configures only GNOME Terminal.
                local themes="${_THEME_DIR}/plus-themes.sh"
                local studio="${_THEME_DIR}/modules/Theme-Studio/rtd-theme-studio"
                if [[ ! -f $themes || ! -x $studio ]]; then
                        oem::deploy_themes || return 1
                        if [[ ! -f $themes || ! -x $studio ]]; then
                                write_error "Missing Theme Studio after preparation. Repair RTD Themes and retry."
                                return 1
                        fi
                fi
                software::ensure_capability seven-zip font-tools || return 1
                bash "$themes" --gtk </dev/null || write_warning "Some optional GTK themes could not be installed."
                bash "$themes" --fonts </dev/null || {
                        write_error "Could not install the shared Nerd Fonts."
                        return 1
                }
                # Register global assets while privileged; the user phase only applies settings.
                oem::register_wallpapers_for_gnome "${_OEM_DIR}/wallpaper" || return 1

                # Theme Studio supplies its own icons. The optional Arc GTK theme
                # belongs in the picker, not in the SUSE first-login requirements.
                if ! command -v zypper >/dev/null; then
                        software::add_native_package arc-theme || write_warning "Optional Arc theme unavailable."
                fi

                # No shell fragments, credentials or user files cross into the skeleton.
                system::run_command_in_gnome_user_session /bin/bash "${_OEM_DIR}/core/_rtd_library" \
                        --oem-desktop gnome </dev/null || return 1
                if [[ -d /opt/${_TLA,,} ]]; then
                        oem::seed_desktop_defaults gnome || return 1
                fi
                connect_snap_theme vimix-themes
        fi

        # KDE Plasma: install assets first, then apply them in the desktop session.
        if ps -e | grep -q "plasmashell"; then
                write_information "Detected KDE UI on this system! Adding OEM customizations..."
                mkdir -p /etc/skel/.config || return 1
                if [[ ! -f ${_THEME_DIR}/plus-themes.sh ]]; then
                        oem::deploy_themes || return 1
                fi
                bash "${_THEME_DIR}/plus-themes.sh" </dev/null || return 1
                software::from_snapcraft.io gtk-theme-breeze "$@"
                connect_snap_theme gtk-theme-breeze

                # No shell fragments, credentials or user files cross into the skeleton.
                system::run_command_in_gnome_user_session /bin/bash "${_OEM_DIR}/core/_rtd_library" \
                        --oem-desktop kde </dev/null || return 1
                if [[ -d /opt/${_TLA,,} ]]; then
                        oem::seed_desktop_defaults kde || return 1
                        mkdir -p /etc/skel/{Documents,Downloads,Pictures,Videos,Music,Desktop,Templates,Public} || return 1
                fi
        fi
}

recipe:_OEM:_Restricted_Fonts () {
        # Provision fonts subject to additional licensing terms.
        recipe:_ADM:_Compression_Tools "$@" || return 1
        dependency::command_exists --silent 7z || return 1
        [[ -f "${_THEME_DIR}/plus-themes.sh" ]] || oem::deploy_themes || return 1
        bash "${_THEME_DIR}/plus-themes.sh" --fonts
}

recipe:_OEM:_Remove_non_western_latin_fonts () {
        # Remove the selected non-Western font packages.
        oem::remove_non_western_latin_fonts
}
