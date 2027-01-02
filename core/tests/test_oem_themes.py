#!/usr/bin/env python3
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_oem_themes.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Exercise OEM desktop and terminal setup without changing the host.
#:: Value:        Catch regressions in OEM themes before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_oem_themes.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Exercise OEM desktop and terminal setup without changing the host.

Run python3 -B -m unittest discover -s core/tests -p test_oem_themes.py.
Uses Python 3, Bash and temporary stand-ins for the administrator, desktop
and Theme Studio to verify the generated recipe without sudo or a display.
"""

from __future__ import annotations

import os
import pty
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


CORE = Path(__file__).resolve().parents[1]


def library_function(name: str) -> str:
    # Extract a named function from the shared Bash library.
    return name + "() {" + (CORE / "_rtd_library").read_text().split(
        name + "() {", 1
    )[1].split("\n}\n", 1)[0] + "\n}\n"


class OemThemeTests(unittest.TestCase):
    @unittest.skipIf(os.geteuid() == 0, "wallpaper preferences belong to the desktop account")
    def test_guest_wallpapers_use_the_signed_in_desktop(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / "wallpaper").mkdir()
            for photo in ("Wayland.jpg", "Wayland-dark.jpg"):
                (base / "wallpaper" / photo).touch()
            commands = {
                "ubuntu:GNOME": "gsettings", "X-Cinnamon": "gsettings", "MATE": "gsettings",
                "KDE": "plasma-apply-wallpaperimage", "XFCE": "xfconf-query",
                "LXQt": "pcmanfm-qt", "LXDE": "pcmanfm", "i3": "feh", "sway": "swaymsg",
            }
            stub = '''#!/bin/bash
echo "${0##*/} $*" >> "$EVENTS"
echo picture-uri-dark
echo /a/last-image
'''
            for tool in set(commands.values()):
                (base / tool).write_text(stub)
                (base / tool).chmod(0o755)
            for desktop, tool in commands.items():
                events = base / "events"
                events.write_text("")
                subprocess.run(["bash", "-c", library_function("oem::guest_wallpaper") +
                                "\noem::guest_wallpaper"], check=True, stdout=subprocess.PIPE, env=dict(
                                    os.environ, PATH=directory + ":/usr/bin", _OEM_DIR=directory,
                                    XDG_CURRENT_DESKTOP=desktop, DESKTOP_SESSION="", EVENTS=str(events)))
                log = events.read_text()
                self.assertIn(tool + " ", log)
                self.assertIn("Wayland.jpg", log)
                if "GNOME" in desktop:
                    self.assertIn("Wayland-dark.jpg", log)

    def test_guest_minimum_is_shared_but_extensions_are_gnome_only(self):
        code = library_function("oem::minimum_software") + library_function("oem::guest_software") + r'''
recipe:_ADM:_Base_CLI() { echo base; }
dependency::command_exists() { echo "$*"; }
software::ensure_capability() { echo "$*"; }
software::add_gnome_extensions() { echo "extensions $*"; }
pgrep() { [[ $SESSION == gnome ]]; }
write_warning() { :; }
oem::guest_software
'''
        with tempfile.TemporaryDirectory() as directory:
            code = code.replace('/usr/share/gnome-shell/extensions', directory)
            for session in ('plasma', 'gnome'):
                output = subprocess.check_output(['bash', '-c', code], text=True,
                                                env=dict(os.environ, SESSION=session))
                self.assertIn('base\n--silent vim git 7z zip btop dialog', output)
                if session == 'gnome':
                    self.assertEqual(set(output.split('extensions ')[1].split()), set('6 307 1160 7065 615 517'.split()))
                else:
                    self.assertNotIn('extensions', output)

    def test_wallpaper_replacement_never_prompts_on_a_terminal(self):
        # Check wallpaper replacement never prompts on a terminal.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            wallpapers = root / "wallpapers with spaces"
            wallpapers.mkdir()
            (wallpapers / "test image.jpg").touch()
            destination = root / "registry"
            destination.mkdir()
            registry = destination / "oem-backgrounds.xml"
            registry.write_text("old registry")
            sentinel = root / "oem-backgrounds.xml"
            sentinel.write_text("unrelated working file")
            function = library_function("oem::register_wallpapers_for_gnome").replace(
                '/usr/share/gnome-background-properties', str(destination)
            )
            primary, terminal = pty.openpty()
            try:

                for _ in range(2):
                    registry.chmod(0o444)
                    result = subprocess.run(
                        ["bash", "-c", function + '\noem::register_wallpapers_for_gnome "$1"',
                         "test", str(wallpapers)],
                        stdin=terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                        cwd=root, text=True, timeout=5, check=False,
                        env={**os.environ, "TMPDIR": directory},
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(str(wallpapers / "test image.jpg"), registry.read_text())
                    self.assertEqual(registry.stat().st_mode & 0o777, 0o644)
                    self.assertEqual(sentinel.read_text(), "unrelated working file")
                    self.assertEqual(list(root.glob("rtd-backgrounds.*")), [])

            finally:
                os.close(primary)
                os.close(terminal)

    def test_wallpaper_install_failure_is_reported_and_tempfile_removed(self):
        # Check wallpaper install failure is reported and tempfile removed.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = root / "bin"
            tools.mkdir()
            installer = tools / "install"
            installer.write_text("#!/bin/sh\nexit 23\n")
            installer.chmod(0o755)
            function = library_function("oem::register_wallpapers_for_gnome").replace(
                '/usr/share/gnome-background-properties', str(root / "registry")
            )
            result = subprocess.run(
                ["bash", "-c", function + '\noem::register_wallpapers_for_gnome "$1"',
                 "test", directory],
                env={**os.environ, "TMPDIR": directory, "PATH": f"{tools}:{os.environ['PATH']}"},
                text=True, capture_output=True, timeout=5, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("registered successfully", result.stdout)
            self.assertEqual(list(root.glob("rtd-backgrounds.*")), [])

    @unittest.skipIf(os.geteuid() == 0, "terminal presets require a normal user")
    def test_recipe_keeps_system_installation_out_of_user_phase(self):
        # Check recipe keeps system installation out of user phase.
        recipe = "recipe:_OEM:_Themes_and_Tweaks () {" + (
            CORE / "_rtd_recipies.info"
        ).read_text().split("recipe:_OEM:_Themes_and_Tweaks () {", 1)[1].split("\n}\n", 1)[0] + "\n}\n"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            themes = root / "themes with spaces"
            themes.mkdir()
            (themes / "plus-themes.sh").write_text(
                '#!/bin/bash\n'
                '[[ "$DEBIAN_FRONTEND" == noninteractive && "$GIT_TERMINAL_PROMPT" == 0 ]] || exit 2\n'
                'read -r answer && exit 3\n'
                'printf "themes %s\\n" "$1" >> "$TEST_RECORD"\n'
                '[[ $1 == --gtk || ( $1 == --fonts && $FAIL != fonts ) ]]\n'
            )
            (root / "core").mkdir()
            (root / "core/_rtd_library").write_text(
                '_RTD_LIBRARY_SOURCE=${BASH_SOURCE[0]}\n'
                'gnome::set_ui_common_tweaks_for_user() { echo defaults >> "$TEST_RECORD"; }\n'
                'gsettings() { :; }\n' + library_function('oem::desktop_defaults') +
                '[[ $1 == --oem-desktop ]] && oem::desktop_defaults "$2"\n')
            self.fake_studio(themes)
            script = """
write_status() { :; }
write_information() { :; }
write_error() { echo "$*" >&2; }
recipe:_ADM:_Compression_Tools() { :; }
security::enable_firewall() { :; }
oem::rtd_tools_make_launchers() { :; }
oem::check_boot_splash_screen_enable() { :; }
system::tune_system_power_profile() { :; }
system::distribution_type() { echo debian; }
software::add_native_package() { :; }
software::ensure_capability() { [[ $* == gnome-menu || $* == 'seven-zip font-tools' ]]; }
software::add_gnome_extensions() { :; }
ps() { echo gnome-shell; }
snap() { :; }
oem::register_wallpapers_for_gnome() { echo registry >> "$TEST_RECORD"; }
system::run_command_in_gnome_user_session() {
    cat "$2" > "$TEST_USER_SCRIPT"
    echo user >> "$TEST_RECORD"
    "$@"
}
""" + recipe + "\nrecipe:_OEM:_Themes_and_Tweaks\n"
            record = root / "calls"
            user_script = root / "user.sh"
            steps = ["themes --gtk", "themes --fonts", "registry", "user", "defaults"]

            for fail, count in (("", 5), ("fonts", 2)):
                with self.subTest(fail=fail):
                    record.write_text("")
                    result = subprocess.run(
                        ["bash", "-c", script], text=True, capture_output=True, timeout=5,
                        env={**os.environ, "HOME": directory, "_THEME_DIR": str(themes),
                             "_OEM_DIR": directory, "_TLA": "rtd-test-no-skeleton",
                             "TEST_RECORD": str(record), "TEST_USER_SCRIPT": str(user_script),
                             "FAIL": fail}, check=False,
                    )
                    self.assertEqual(result.returncode, int(bool(fail)), result.stderr)
                    self.assertEqual(record.read_text().splitlines(), steps[:count])

            self.assertNotIn("register_wallpapers", user_script.read_text())
            self.assertNotIn("plus-themes.sh", user_script.read_text())

    def fake_studio(self, root):
        # Provide a Studio command that records calls without changing settings.
        studio = root / "modules/Theme-Studio/rtd-theme-studio"
        studio.parent.mkdir(parents=True)
        studio.write_text('''#!/bin/bash
if [[ $1 == --noninteractive ]]; then shift; fi
[[ $1 == oem-terminal ]] || exit 2
echo "$2" >> "$TEST_RECORD"
[[ $2 != "$FAIL" ]] || exit 1
if [[ $2 == status ]]; then
    if [[ $FAIL == off ]]; then echo off; else echo on; fi
fi
''')
        studio.chmod(0o755)

    def test_setup_gmenu_probe_precedes_dock_and_respects_existing_provider(self):
        # Check setup gmenu probe precedes dock and respects existing provider.
        script = """
software::ensure_capability() { echo "$1"; return "$MISSING"; }
gnome::dock_uuid() { echo ubuntu-dock@ubuntu.com; }
""" + library_function("gnome::prepare_setup") + "gnome::prepare_setup tweaks"

        for missing in (0, 1):
            result = subprocess.run(["bash", "-c", script], text=True, capture_output=True,
                                    env=dict(os.environ, MISSING=str(missing)))
            self.assertEqual(result.returncode, missing)
            self.assertEqual(result.stdout.strip(), "gnome-menu")

    def test_oem_seed_contains_only_the_new_account_action(self):
        # Check OEM seed contains only the new account action.
        with tempfile.TemporaryDirectory() as directory:
            seed = library_function("oem::seed_desktop_defaults").replace("/etc/skel", directory)

            for desktop in ("gnome", "kde"):

                for _ in range(2):
                    subprocess.run(["bash", "-c", seed + 'oem::seed_desktop_defaults "$1"', "test", desktop],
                                   check=True)

                entry = Path(directory) / f".config/autostart/rtd-initial-{desktop}.desktop"
                self.assertIn(f"--first-desktop {desktop}", entry.read_text())
                self.assertNotIn("terminal", entry.read_text())

            self.assertFalse((Path(directory) / ".config/dconf").exists())

    def test_obsolete_terminal_hook_does_not_change_the_prompt(self):
        # Check obsolete terminal hook does not change the prompt.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            login = root / "autostart/rtd-oem-terminal.desktop"
            login.parent.mkdir()
            login.write_text("X-RTD-Managed=true\n")
            command = ["bash", CORE / "_rtd_library", "--first-terminal"]
            subprocess.run(command, env=dict(os.environ, HOME=directory, XDG_CONFIG_HOME=directory), check=True)
            self.assertFalse(login.exists())
            self.assertFalse((root / ".bashrc").exists())

    @unittest.skipUnless(shutil.which("gsettings") and os.geteuid() != 0, "needs desktop settings")
    def test_usability_preserves_the_prompt_and_later_edits(self):
        # Check usability preserves the prompt and later edits.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = dict(os.environ, HOME=directory, XDG_CONFIG_HOME=str(root / 'config'),
                       XDG_DATA_HOME=str(root / 'data'), XDG_STATE_HOME=str(root / 'state'),
                       XDG_CURRENT_DESKTOP="GNOME", GSETTINGS_BACKEND="keyfile", SHELL="/bin/bash",
                       DBUS_SESSION_BUS_ADDRESS="unix:path=/nonexistent")
            def settings(*args):
                # Collect preferences written during the simulated OEM workflow.
                return subprocess.check_output(["gsettings", *args], env=env, text=True).strip()
            if "org.gnome.shell" not in settings("list-schemas").splitlines():
                self.skipTest("GNOME schemas not installed")
            shell = "org.gnome.shell"
            settings("set", shell, "enabled-extensions", "['other@local']")
            dock = root / "data/gnome-shell/extensions/ubuntu-dock@ubuntu.com/metadata.json"
            dock.parent.mkdir(parents=True)
            dock.write_text("{}")
            rc = root / ".bashrc"
            rc.write_text("PS1=original\n")
            cmd = ["bash", CORE / "_rtd_library", "--oem-tweaks"]
            subprocess.run(cmd, env=env, check=True)
            self.assertEqual(settings("get", shell, "enabled-extensions"),
                             "['other@local', 'ubuntu-dock@ubuntu.com']")
            self.assertIn("PS1=original", rc.read_text())
            self.assertNotIn("starship", rc.read_text().lower())
            settings("set", "org.gnome.desktop.calendar", "show-weekdate", "false")
            subprocess.run(cmd, env=env, check=True)
            self.assertEqual(settings("get", "org.gnome.desktop.calendar", "show-weekdate"), "false")
            self.assertEqual(rc.read_text().count(">>> RTD terminal MOTD"), 1)

    def test_config_preserves_literals_and_does_not_log_values(self):
        # Check config preserves literals and does not log values.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "build defaults.inf"
            path.write_text("# personal\nPreference_A=first\nPATH=ignored\n")
            value = "literal/value & | $HOME=not expanded"
            script = (library_function("system::update_config") + library_function("system::read_config") +
                      """
system::log_item() { echo "$*"; }
system::update_config "$1" Preference_A "$2" Preference_Password "$2" || exit 1
system::read_config "$1" Preference_ || exit 2
[[ $Preference_A == "$2" && $Preference_Password == "$2" && $PATH != ignored ]]
""")
            result = subprocess.run(["bash", "-c", script, "test", path, value],
                                    text=True, capture_output=True, check=True)
            self.assertNotIn(value, result.stdout + result.stderr)
            self.assertIn("# personal", path.read_text())
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_user_session_recovers_plasma_authorization_from_user_manager(self):
        # Check user session recovers plasma authorization from user manager.
        script = r'''
id() { echo 500; }
sudo() {
    shift 4
    if [[ "$*" == *'systemctl --user show-environment' ]]; then
        printf '%s\n' 'DISPLAY=:2' 'XAUTHORITY=/run/user/500/xauth_desktop' 'UNSAFE=ignored'
    else
        "$@"
    fi
}
SUDO_USER=builder
XAUTHORITY=/root/wrong-auth
''' + library_function("system::run_command_in_gnome_user_session") + r'''
system::run_command_in_gnome_user_session /bin/bash -c '
[[ "$DISPLAY" == :2 && "$XAUTHORITY" == /run/user/500/xauth_desktop && -z "${UNSAFE:-}" ]]'
'''
        result = subprocess.run(['bash', '-c', script], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_user_session_preserves_arguments_and_returns_sudo_failure(self):
        # Check user session preserves arguments and returns sudo failure.
        script = """
sudo() { printf '%s\\n' "$@"; return 37; }
id() { echo 1000; }
SUDO_USER=builder
""" + library_function("system::run_command_in_gnome_user_session") + """
system::run_command_in_gnome_user_session /bin/bash '/tmp/theme settings.sh'
"""
        result = subprocess.run(["bash", "-c", script], text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 37)
        self.assertIn("-n", result.stdout.splitlines())
        self.assertIn("/tmp/theme settings.sh", result.stdout.splitlines())


if __name__ == "__main__":
    unittest.main()
