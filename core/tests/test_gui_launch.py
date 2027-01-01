#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_gui_launch.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Check GUI repairs, scope, prompts and launch failures with disposable fake tools.
#:: Value:        Catch regressions in GUI launch before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_gui_launch.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Check GUI repairs, scope, prompts and launch failures with disposable fake tools.

Run python3 -B -m unittest discover -s core/tests -p test_gui_launch.py.
Requires Python 3 and Bash; no administrator access, network or live displays.
The package managers, authentication programs and graphical dialogs are stubs.
"""
import os
from pathlib import Path
import unittest

from test_library_loading import LibraryFixture


class DesktopLaunchTests(LibraryFixture, unittest.TestCase):
    def setUp(self):
        # Prepare the isolated launcher and display environment.
        super().setUp()
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.events = self.root / 'events'
        self.events.touch()
        self.env.update(DISPLAY=':fixture', WAYLAND_DISPLAY='', DEBIAN_FRONTEND='', RTD_NONINTERACTIVE='0',
                        RTD_GUI_SUPERVISED='0', PATH=str(self.bin) + ':/usr/bin:/bin',
                        TEST_BIN=str(self.bin))
        self.program('zenity', 'exit "${ANSWER:-0}"')
        self.program('sudo', 'echo "not allowed" >&2; exit 1')
        self.program('id', 'echo users')
        self.program('pkexec', 'exit 96')
        self.program('flatpak', """
case "$1" in
    remotes) exit 0 ;;
    remote-add) exit 0 ;;
    info) [[ $* == *"${SCOPE:---user}"* && -e "$HOME/installed" ]] ;;
    install) [[ -n ${FAIL:-} ]] || touch "$HOME/installed" ;;
    run) exit 0 ;;
    *) exit 99 ;;
esac
""")
        self.base = '''
source "$LIBRARY" "" >/dev/null || exit 98
system::log_item() { :; }
software::is_native_package_available() { return 1; }
security::desktop_admin() { [[ ${ADMIN:-0} == 1 ]]; }
'''
        self.app = '''
software::desktop_app "Test App" rtd-fixture-app org.example.Test native-test || exit $?
"${RTD_APP_COMMAND[@]}" --open "one replay"
'''

    def program(self, name, body):
        # Write an executable stand-in for a desktop command.
        path = self.bin / name
        path.write_text('#!/bin/bash\nprintf "%s %s\\n" "${0##*/}" "$*" >> "$EVENTS"\n' + body + '\n')
        path.chmod(0o755)
        return path

    def execute(self, script, status=0, **env):
        # Run the launch guard with the requested test environment.
        self.events.write_text('')
        result = self.run_shell(self.base + script, env=env)
        log = self.events.read_text()
        self.assertEqual(result.returncode, status, result.stderr + result.stdout + log)
        return log

    def test_flatpak_menu_refresh_does_not_restart_the_desktop(self):
        # Check Flatpak menu refresh does not restart the desktop.

        for tool in ('systemctl', 'dbus-update-activation-environment', 'xdg-desktop-menu',
                     'kbuildsycoca6', 'update-desktop-database'):
            self.program(tool, 'exit 0')

        code = """
dependency::current_desktop() { echo "$SESSION"; }
kde::_reload_shell() { echo restart >>"$EVENTS"; }
export XDG_DATA_HOME="$HOME/test-data"
software::refresh_flatpak_desktop_registration --menus-only
"""
        log = self.execute(code, SESSION='kde')
        self.assertIn('kbuildsycoca6 --noincremental', log)
        self.assertNotIn('restart', log)
        log = self.execute(code, SESSION='gnome')
        self.assertIn('xdg-desktop-menu forceupdate', log)
        self.assertNotIn('kbuildsycoca', log)
        self.assertEqual(list((self.root / 'home/test-data/applications').iterdir()), [])

    @unittest.skipUnless(os.geteuid(), 'requires an unprivileged user')
    def test_admin_eligibility_does_not_request_a_password(self):
        # Check admin eligibility does not request a password.
        self.base = self.base.split('security::desktop_admin()')[0]
        self.program('id', 'echo "users sudo"')
        self.program('sudo', 'echo "user not allowed"; exit 1')
        self.execute('security::desktop_admin', status=1)
        self.program('sudo', 'echo "a password is required"; exit 1')
        self.execute('security::desktop_admin')
        self.program('id', 'echo "users"')
        self.execute('security::desktop_admin', status=1)
        self.program('sudo', 'echo "(ALL : ALL) ALL"')
        self.assertIn('sudo -n -l', self.execute('security::desktop_admin'))

    def test_existing_native_provider_skips_store_and_admin(self):
        # Check existing native provider skips store and admin.
        self.program('rtd-fixture-app', 'exit 0')
        log = self.execute(self.app)
        self.assertEqual(log.strip(), 'rtd-fixture-app --open one replay')

    def test_user_only_repair_does_not_provision_system_flatpak(self):
        # Check user only repair does not provision system Flatpak.
        log = self.execute(self.app)
        self.assertIn('zenity --question', log)
        self.assertIn('your account only', log)
        self.assertIn('flatpak remote-add --if-not-exists flathub', log)
        self.assertIn('flatpak install --noninteractive -y flathub org.example.Test --user', log)
        self.assertIn('flatpak run --user org.example.Test --open one replay', log)
        self.assertNotIn('sudo ', log)
        self.assertNotIn('pkexec ', log)
        self.assertNotIn('Flatseal', log)
        self.assertNotIn('zenity', self.execute(self.app))

    def test_existing_system_provider_is_used_without_prompting(self):
        # Check existing system provider is used without prompting.
        (self.root / 'home/installed').touch()
        log = self.execute(self.app, SCOPE='--system')
        self.assertIn('flatpak run --system', log)
        self.assertNotIn('zenity', log)

    def test_cancel_does_not_install_or_offer_elevation(self):
        # Check cancel does not install or offer elevation.
        log = self.execute(self.app, status=125, ANSWER='1')
        self.assertIn('zenity --question', log)

        for action in ('install ', 'remote-add', 'pkexec ', 'sudo ', 'flatpak run'):
            self.assertNotIn(action, log)

    def test_install_status_alone_does_not_prove_a_working_app(self):
        # Check install status alone does not prove a working app.
        log = self.execute(self.app, status=1, FAIL='1')
        self.assertIn('zenity --error', log)
        self.assertNotIn('flatpak run', log)

    def test_system_scope_asks_before_elevating(self):
        # Check system scope asks before elevating.
        self.program('pkexec', 'shift; exec "$TEST_BIN/flatpak" "$@"')
        log = self.execute(self.app, ADMIN='1', SCOPE='--system')
        self.assertLess(log.index('zenity --question'), log.index('pkexec '))
        self.assertIn('for all users', log)
        self.assertIn('flatpak install --noninteractive -y flathub org.example.Test --system', log)
        self.assertIn('flatpak run --system', log)

    def test_installer_refuses_non_admin_before_any_package_prompt(self):
        # Check installer refuses non admin before any package prompt.
        tool = self.program('installer', 'exit 0')
        log = self.execute('rtd_ui::launch "$TEST_BIN/installer" admin,gtk3-python', status=1)
        self.assertIn('zenity --error', log)
        self.assertIn('sudo access', log)
        self.assertNotIn('pkexec ', log)
        self.assertNotIn('zenity --question', log)
        self.assertFalse(any(line.startswith("installer ") for line in log.splitlines()))
        self.assertTrue(tool.exists())

    def test_native_repair_then_launch_preserves_arguments(self):
        # Check native repair then launch preserves arguments.
        self.program('pkexec', 'cp "$TEST_BIN/ok" "$TEST_BIN/missing-tool"')
        self.program('ok', 'exit 0')
        self.program('gui', '[[ $# == 2 && $1 == --gui && $2 == "two words" ]]')
        log = self.execute('''
software::plan_install() { echo fixture-package; }
system::distribution_type() { echo debian; }
rtd_ui::launch "$TEST_BIN/gui" missing-tool:fixture-package --gui 'two words'
''', ADMIN='1')
        self.assertLess(log.index('zenity --question'), log.index('pkexec '))
        self.assertLess(log.index('pkexec '), log.index('gui --gui two words'))

    def test_gui_failure_is_visible_once_with_original_exit_status(self):
        # Check GUI failure is visible once with original exit status.
        self.program('gui', 'echo "Failed to read preferences" >&2; exit 17')
        log = self.execute('rtd_ui::launch "$TEST_BIN/gui" -', status=17)
        self.assertEqual(log.count('zenity --error'), 1)
        self.assertIn('Failed to read preferences', log)

    def test_automation_never_opens_dialog_or_password_prompt(self):
        # Check automation never opens dialog or password prompt.

        for flag in ('--auto', '--noninteractive'):
            log = self.execute('''
software::plan_install() { echo fixture-package; }
system::distribution_type() { echo debian; }
rtd_ui::launch /bin/true missing-tool:fixture-package ''' + flag, status=1, ADMIN='1')
            self.assertIn('sudo -n --', log)
            self.assertNotIn('zenity', log)
            self.assertNotIn('pkexec', log)

        log = self.execute(self.app, RTD_NONINTERACTIVE='1')
        self.assertIn('flatpak install', log)
        self.assertNotIn('zenity', log)
