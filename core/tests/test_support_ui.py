#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_support_ui.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Exercise the actual support frontends on a private terminal, without sudo.
#:: Value:        Catch regressions in support ui before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_support_ui.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Exercise the actual support frontends on a private terminal, without sudo."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest

from test_oem_themes import library_function


SUPPORT = Path(__file__).resolve().parents[2] / "modules/simple-support-tool.mod/rtd-simple-support-tool"


@unittest.skipUnless(shutil.which("tmux"), "requires tmux for a private terminal")
class SupportUI(unittest.TestCase):
    def setUp(self):
        # Prepare an isolated terminal session and support data.
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.socket = str(self.directory / "tmux")
        self.addCleanup(self.tmux, "kill-server", check=False)

    def tmux(self, *args, check=True):
        # Control the private terminal multiplexer.
        return subprocess.run(
            ["tmux", "-S", self.socket, "-f", "/dev/null", *args],
            text=True, capture_output=True, check=check, timeout=5,
        ).stdout

    def start(self, body):
        # Start the requested support frontend.
        script = self.directory / "start"
        # The sourced test launcher bypasses the normal library bootstrap.
        renderers = library_function("write_host") + library_function("dialog::configured")
        script.write_text('source "$1"\n' + renderers + body + '\necho "TEST FINISHED"\nread -r\n')
        self.tmux("new-session", "-d", "-x", "80", "-y", "24", "bash", str(script), str(SUPPORT))

    def screen(self, expected, *keys):
        # Capture the current terminal contents.
        if keys:
            self.tmux("send-keys", *keys)
        deadline = time.monotonic() + 5

        while time.monotonic() < deadline:
            view = self.tmux("capture-pane", "-p")
            if expected in view:
                return view
            time.sleep(0.03)

        self.fail(f"Missing {expected!r} in:\n{view}")

    def test_curses_menu_form_and_confirmation_share_bash_worker(self):
        # Check curses menu form and confirmation share Bash worker.
        self.start(r'''
rtd_support_select_ui ""
useradd() { echo "TEST USERADD: $*"; }
show_main_menu
''')
        self.screen("CATEGORIES")
        self.screen("New local user name", "Down", "Right", "Down", "Down", "Enter")
        view = self.screen("Create local user sample", "sample", "Enter")
        self.assertIn("[ No ]", view)
        self.screen("CATEGORIES", "Enter")  # default No
        self.screen("New local user name", "Enter")
        self.screen("Create local user sample", "sample", "Enter")
        self.screen("TEST USERADD: -m -- sample", "Right", "Enter")
        self.screen("CATEGORIES", "Enter")
        self.screen("TEST FINISHED", "q")

    def test_help_browser_previews_one_section_and_scrolls_independently(self):
        # Check help browser previews one section and scrolls independently.
        self.start('rtd_support_select_ui ""\nshow_main_menu')
        self.screen("CATEGORIES")
        view = self.screen("RTD Simple Support manual", "End", "Right", "Enter")
        self.assertIn("Getting started", view)
        self.assertIn("▸ Security", view)
        self.assertIn("│ Pick a section", view)
        view = self.screen("Check the host", "Down")
        self.assertNotIn("Pick a section", view)
        view = self.screen("▾ System", "Right")
        self.assertIn("│ System information", view)
        self.assertIn("│ • System summary", view)
        view = self.screen("│ • File descriptor limits", "PageDown")
        self.assertIn("▸ System information", view)
        self.screen("│ System summary", "Enter")
        view = self.screen("│ Operating system", "Down")
        self.assertIn("Read the OS", view)
        self.assertNotIn("Neofetch", view)
        self.screen("│ System information", "Left")
        self.screen("2 / 7", "c")
        self.screen("Reconnect over SSH", "q")
        self.screen("TEST FINISHED", "q")

    def test_help_search_opens_matching_section_and_survives_resize(self):
        # Check help search opens matching section and survives resize.
        self.start('rtd_support_main --manual')
        self.screen("Getting started")
        self.screen("Find in manual", "/")
        self.screen("No matches:", "missingterm123", "Enter")
        self.screen("Find in manual", "/")
        view = self.screen("· firewall", "firewall", "Enter")
        self.assertIn("▾ Security", view)
        self.assertIn("│ Firewall rules and temporary access", view)
        self.screen("n/N 2/", "n")
        self.screen("n/N 1/", "N")
        self.tmux("resize-window", "-x", "44", "-y", "16")
        view = self.screen("← Index")
        self.assertIn("Firewall rules and temporary access", view)
        self.assertNotIn("│", view)
        self.screen("▾ Security", "Left")
        self.screen("Review the current policy", "Tab")
        self.screen("TEST FINISHED", "Escape")

    def test_context_manual_keeps_current_selection_and_runs_no_action(self):
        # Check context manual keeps current selection and runs no action.
        self.start('rtd_support_select_ui ""\nrtd_support_dispatch() { echo UNEXPECTED; exit 90; }\nshow_main_menu')
        self.screen("CATEGORIES")
        self.screen("Remove unused Ubuntu PPAs", "Down", "Down", "Right", "Down", "Down", "Down", "Down", "Down", "?")
        view = self.screen("/etc/apt/sources.list.d")
        self.assertIn("User manual", view)
        self.assertIn("▾ Software", view)
        self.screen("CATEGORIES", "Escape")
        self.screen("/etc/apt/sources.list.d", "F1")
        self.screen("CATEGORIES", "q")
        self.screen("TEST FINISHED", "q")

    @unittest.skipUnless(shutil.which("dialog"), "requires dialog")
    def test_classic_manual_works_without_python_or_elevation(self):
        # Check classic manual works without Python or elevation.
        self.start('python3() { exit 99; }\nsudo() { exit 99; }\nrtd_support_main --manual --dialog')
        self.screen("Full manual")
        self.screen("Security overview", "Down", "Down", "Down", "Down", "Down", "Enter")
        self.screen("Full manual", "Enter")
        self.screen("TEST FINISHED", "Escape", "Escape")

    def test_streams_and_native_tty_preserve_status_and_echo(self):
        # Check streams and native tty preserve status and echo.
        self.start(r'''
rtd_support_select_ui ""
printf 'XXX\n50\nMidpoint\nXXX\n' | $RTD_GUI --gauge "Progress" 0 0
rtd_support_console "Native tool" bash -c 'read -rs -p "Private input: " answer; echo; echo "Size: ${#answer}"; exit 7'
echo "STATUS $?"
''')
        self.screen("Private input:")
        view = self.screen("Exit 7", "example", "Enter")
        self.assertIn("Size: 7", view)
        self.assertNotIn("example", view)
        self.screen("STATUS 7", "Enter")

    def test_update_all_streams_native_output_and_keeps_prompt_and_result(self):
        # Check update all streams native output and keeps prompt and result.
        # Source a private library in the PTY child. Never invoke a host updater.
        worker = ''.join(library_function(name) for name in (
            'write_information', 'write_error', 'write_warning',
            'software::stream_updates', 'software::_update_channel',
            'software::_update_native_packages', 'software::_update_apt_packages'))
        (self.directory / '_rtd_library').write_text(worker + r'''
security::ensure_admin() { :; }
hash() { [[ $1 == apt || $1 == flatpak ]]; }
system::log_item() { :; }
term::task_exec_list_output() { echo "UNEXPECTED SPINNER"; return 99; }
apt-get() {
    [[ $1 == update && -t 0 ]] || return 92
    seq 1 32
    echo "Get:1 fixture Packages"
    printf 'Reading package lists... 20%%\rReading package lists... 100%%\rReading package lists... Done\n'
    printf 'Terminal size: '; stty size
    printf 'Keep local configuration? [Y/n] '
    read -r answer
    [[ $answer == y ]] && echo "Local configuration kept"
    printf 'Resized: '; stty size
    return 23
}
software::update_flatpaks() { echo 'Flatpak: up to date'; }
''')
        self.start(r'''
rtd_support_select_ui ""
_RTD_LIBRARY_SOURCE="$(dirname "$0")/_rtd_library"
_LOGFILE="$0.updates"
rtd_support_dispatch update_all
echo "UPDATE STATUS $?"
''')
        view = self.screen("Keep local configuration?")
        self.assertIn("Get:1 fixture Packages", view)
        self.assertEqual(view.count("Reading package lists..."), 1)
        self.assertIn("Terminal size: 16 76", view)
        self.tmux("resize-window", "-x", "100", "-y", "26")
        self.screen("─" * 96)  # wait for the wider frame before answering
        view = self.screen("Exit 1", "y", "Enter")
        self.assertIn("Local configuration kept", view)
        self.assertIn("Resized: 18 96", view)
        self.assertIn("Flatpak: up to date", view)
        self.assertIn("finished with errors", view)
        self.assertNotIn("SPINNER", view)
        self.assertNotIn("software::", view)
        self.assertEqual(view.count("Reading package lists..."), 1)
        self.screen("UPDATE STATUS 1", "Enter")
        self.assertIn("Get:1 fixture Packages", (self.directory / "start.updates").read_text())

    @unittest.skipUnless(shutil.which("dialog"), "requires dialog")
    def test_dialog_uses_loaded_update_worker_on_real_terminal(self):
        # Check dialog uses loaded update worker on real terminal.
        self.start(r'''
rtd_support_select_ui --dialog
software::stream_updates() { [[ -t 0 ]] && echo "Channels: $*"; return 7; }
rtd_support_updates native flatpak
echo "UPDATE STATUS $?"
''')
        view = self.screen("Press Enter to continue")
        self.assertIn("Channels: native flatpak", view)
        self.screen("UPDATE STATUS 7", "Enter")

    def test_curses_checklist_and_cancel(self):
        # Check curses checklist and cancel.
        self.start(r'''
rtd_support_select_ui ""
choices=$($RTD_GUI --separate-output --checklist "Pick tools" 0 0 0 one Alpha on two Beta off 3>&1 1>&2 2>&3)
value=$(rtd_admin_select --inputbox "Type here" 0 0)
echo "cancel=$? value=$value choices=${choices//$'\n'/,}"
''')
        self.screen("Pick tools")
        self.screen("Type here", "Down", "Space", "Enter")
        self.screen("cancel=1 value= choices=one,two", "Escape")

    def security_screen(self, mode):
        # Navigate to the security view for inspection.
        self.start(f'rtd_support_select_ui "{mode}"\n' + r'''
python3() {
    if [[ $2 == */rtd_support_security.py ]]; then
        [[ -r $2 && $3 == dashboard ]] || return 92
        printf 'Now\nfirewall\tFixture posture results\tReview fixture rules\n'
    else
        command python3 "$@"
    fi
}
show_main_menu
''')
        self.screen("Users & groups")
        self.screen("Security overview", "Down", "Down", "Down", "Enter")
        self.screen("Fixture posture results", "Enter")
        self.screen("Review fixture rules", "Enter")
        self.screen("Review active rules", "Enter")
        self.screen("Trusted source", "Down", "Enter")
        self.screen("Review active rules", "Escape")

    def test_security_dashboard_and_cancel_in_curses(self):
        # Check security dashboard and cancel in curses.
        self.security_screen("")

    @unittest.skipUnless(shutil.which("dialog"), "requires dialog")
    def test_security_dashboard_and_cancel_in_dialog(self):
        # Check security dashboard and cancel in dialog.
        self.security_screen("--dialog")

    def test_explicit_mode_survives_byobu_launch(self):
        # Check explicit mode survives byobu launch.
        self.start(r'''
unset TMUX STY BYOBU_BACKEND
byobu() { printf 'session: %s\n' "$*"; }
byobu-tmux() { byobu "$@"; }
rtd_support_main --dialog
''')
        view = self.screen("TEST FINISHED").replace("\n", "")
        self.assertIn("new-session -A", view)
        self.assertIn("--in-session --dialog", view)

    def test_compact_browser_keeps_selection_after_details(self):
        # Check compact browser keeps selection after details.
        self.start(r'''
rtd_support_select_ui ""
rtd_admin_rows() { printf 'alice\tUID 1234\nbob\tUID 5678\n'; }
rtd_admin_details() { $RTD_GUI --msgbox "Selected $1: $2" 0 0; }
show_main_menu
''')
        self.screen("CATEGORIES")
        self.tmux("resize-window", "-x", "54", "-y", "16")
        self.screen("Browse local users", "Down", "Right")
        self.screen("Local users (2)", "Enter")
        self.screen("Name contains", "/")
        self.screen("Local users (1)", "BOB", "Enter")
        self.screen("Account details", "Enter")
        self.screen("Selected users: bob", "Enter")
        self.assertIn("bob", self.screen("Local users (1)", "Enter"))

    @unittest.skipUnless(shutil.which("dialog"), "requires dialog")
    def test_classic_menu_routes_to_same_worker_without_python(self):
        # Check classic menu routes to same worker without Python.
        self.start(r'''
python3() { exit 99; }
rtd_support_select_ui --dialog
useradd() { echo "TEST USERADD: $*"; }
show_main_menu
''')
        self.screen("Users & groups")
        self.screen("Browse local users", "Down", "Enter")
        self.screen("New local user name", "Down", "Down", "Enter")
        self.screen("Create local user sample", "sample", "Enter")
        self.screen("TEST USERADD: -m -- sample", "Left", "Enter")

    @unittest.skipUnless(shutil.which("dialog"), "requires dialog")
    def test_dialog_skips_python_and_automatic_fallback(self):
        # Check dialog skips Python and automatic fallback.
        self.start(r'''
python3() { echo probe >> "$0.probes"; return 1; }
rtd_support_select_ui --dialog
echo "manual=$RTD_GUI"
[[ ! -e $0.probes ]] && echo "probe skipped"
rtd_support_select_ui ""
[[ -e $0.probes ]] && echo "fallback=$RTD_GUI"
''')
        view = self.screen("TEST FINISHED")
        self.assertIn("manual=dialog", view)
        self.assertIn("probe skipped", view)
        self.assertIn("fallback=dialog", view)
