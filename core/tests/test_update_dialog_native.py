#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_update_dialog_native.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Exercise the real terminal update selector without running package commands.
#:: Value:        Catch regressions in update dialog native before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_update_dialog_native.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Exercise the real terminal update selector without running package commands."""
import fcntl
import os
import pty
import select
import shutil
import struct
import subprocess
import tempfile
import termios
import time
import unittest
from pathlib import Path

from test_oem_themes import CORE, library_function


SELF_UPDATE = CORE.parent / 'modules/oem-system-update.mod/rtd-self-update'


@unittest.skipUnless(shutil.which('dialog') and shutil.which('tmux'), 'requires dialog and tmux')
class SelfUpdateDialogTests(unittest.TestCase):
    def test_confirmation_leaves_clean_terminal_before_installer_or_exit(self):
        # Check confirmation leaves clean terminal before installer or exit.
        # linux has no alternate screen: an uncleared widget remains under subsequent output.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            installer = root / 'opt/rtd/rtd-me.sh.cmd'
            installer.parent.mkdir(parents=True)
            installer.write_text('echo "Installer: $1"\n')
            script = root / 'test'
            script.write_text('''export TERM=linux RTD_TEST_ROOT="$1" DIALOGRC=/dev/null DIALOGOPTS=''
echo "Previous terminal output"
bash "$2" --rollback
echo "Finished: $?"
read -r
''')
            def tmux(*args):
                # Control the private terminal used by the update dialog.
                return subprocess.check_output(
                    ['tmux', '-S', root / 'socket', '-f', '/dev/null', *args], text=True, timeout=5)

            def screen(marker):
                # Read the rendered update choices.
                deadline = time.monotonic() + 5

                while time.monotonic() < deadline:
                    view = tmux('capture-pane', '-p')
                    if marker in view:
                        return view
                    time.sleep(.03)

                self.fail(f'Missing {marker!r} in {view!r}')

            for keys, expected in [(('Left', 'Enter'), '↶  Restoring the previous RTD installation\nInstaller: --rollback\nFinished: 0'),
                                   (('Enter',), 'Finished: 0'), (('Escape', 'Escape'), 'Finished: 0')]:
                with self.subTest(keys=keys):
                    tmux('new-session', '-d', '-x', '100', '-y', '30', 'bash', script, root, SELF_UPDATE)
                    try:
                        screen('Apply RTD rollback')
                        tmux('send-keys', *keys)
                        self.assertEqual(screen('Finished:').rstrip(), expected)
                    finally:
                        tmux('kill-server')


@unittest.skipUnless(shutil.which('dialog'), 'The dialog terminal UI is required')
class NativeUpdateDialogTests(unittest.TestCase):
    def test_selected_channels_and_failure_survive_real_dialog_and_quit(self):
        # Check selected channels and failure survive real dialog and quit.
        with tempfile.TemporaryDirectory(prefix='rtd-dialog-check-') as directory:
            root = Path(directory)
            code = ''.join(library_function(name) for name in (
                'dialog::clear_screen', 'dialog::run', 'dialog::configured', 'write_host')) + '''
security::ensure_admin() { :; }
write_warning() { :; }
write_error() { :; }
software::_update_channel() {
    echo "$1" >> "$EVENTS"
    echo updating
    [[ "$1" != native ]]
}
software::report_updates_installed_today() { echo 'History fixture'; }
software::offer_reboot_if_required() { :; }
''' + library_function('software::_update_progress') + library_function('software::update_all_ui') + '''
if software::update_all_ui; then rc=0; else rc=$?; fi
printf '%s' "$rc" > "$RESULT"
exit "$rc"
'''
            master, slave = pty.openpty()
            try:
                fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 45, 140, 0, 0))
                env = {**os.environ, 'TERM': 'xterm', 'DIALOGRC': '/dev/null', 'DIALOGOPTS': '',
                       'RTD_GUI': shutil.which('dialog') + ' --erase-on-exit --colors',
                       '_LOGFILE': str(root / 'log'), 'EVENTS': str(root / 'events'),
                       'RESULT': str(root / 'result')}
                child = subprocess.Popen(['bash', '--noprofile', '--norc', '-c', code],
                                         stdin=slave, stdout=slave, stderr=slave, env=env)
            finally:
                os.close(slave)
            captured = b''
            stage = 0
            deadline = time.monotonic() + 10
            try:

                while child.poll() is None and time.monotonic() < deadline:
                    if not select.select([master], [], [], .1)[0]:
                        continue
                    try:
                        chunk = os.read(master, 65536)
                    except OSError:
                        break
                    captured += chunk
                    if stage == 0 and b'Select what to update:' in captured:
                        os.write(master, b'\r')
                        stage, captured = 1, b''
                    elif stage == 1 and b'History fixture' in captured:
                        self.assertIn(b'finished with errors', captured)
                        os.write(master, b'\r')
                        stage, captured = 2, b''
                    elif stage == 2 and b'Select what to update:' in captured:
                        os.write(master, b'\x1b\x1b')
                        stage = 3

                child.wait(timeout=2)
                self.assertEqual(stage, 3, captured[-3000:])
                self.assertEqual(child.returncode, 1, captured[-3000:])
                self.assertEqual((root / 'events').read_text().splitlines(), ['native', 'snap', 'flatpak'])
                self.assertEqual((root / 'result').read_text(), '1')
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=2)
                os.close(master)


if __name__ == '__main__':
    unittest.main()
