#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_login_setup.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Test login repairs and per-user terminal greetings in disposable homes.
#:: Value:        Catch regressions in login setup before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_login_setup.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Test login repairs and per-user terminal greetings in disposable homes.

Run python3 -B -m unittest discover -s core/tests -p test_login_setup.py.
Requires Bash and Python 3. No administrator access, real login changes or
interactive input. A private pseudo-terminal checks when greetings appear.
"""

import os
from pathlib import Path
import pty
import subprocess
import tempfile
import unittest

from test_oem_themes import library_function


CORE = Path(__file__).resolve().parents[1]
HELPER = CORE / "_rtd_library"
QUOTES = "/opt/rtd/config/kens_quotes.txt"


class LoginSetupTests(unittest.TestCase):
    def setUp(self):
        # Prepare an isolated home and login configuration.
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = dict(os.environ, HOME=temp.name, PATH=f"{temp.name}:/usr/bin:/bin")
        self.env.pop("RTD_GREETING_SHOWN", None)
        self.env.pop("BASH_ENV", None)
        self.quotes = self.root / QUOTES[1:]
        self.quotes.parent.mkdir(parents=True)
        self.quotes.write_text("\nKen says: test\n\n")
        self.motd = self.root / "etc/motd.d"
        self.motd.mkdir(parents=True)

    def install(self, family):
        # Run login setup against the fixture root.
        subprocess.run(["bash", "-c",
            'source "$1"; rtd_login::install_motd "$HOME" "$2" "$3"',
            "fixture", str(HELPER), QUOTES, family],
            env=self.env, check=True, capture_output=True, text=True)
        path = self.root / ("etc/update-motd.d/55-rtd-wisdom" if family == "debian"
                            else "etc/profile.d/55-rtd-wisdom.sh")
        subprocess.run(["sh", "-n", str(path)], check=True)
        return path.read_text().replace(QUOTES, str(self.quotes))

    def interactive(self, code):
        # Start an interactive shell with the test account.
        master, slave = pty.openpty()
        try:
            proc = subprocess.run(["bash", "--norc", "--noprofile", "-ic", code],
                                  env=self.env, stdout=slave, stderr=subprocess.PIPE,
                                  stdin=subprocess.DEVNULL, timeout=5)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            # A sentinel avoids blocking when a silent login is expected.
            os.write(slave, b"END\n")
            return os.read(master, 8192).decode().replace("\r", "").split("END")[0]
        finally:
            os.close(slave)
            os.close(master)

    def terminal_motd(self, action, shell="bash", success=True):
        # Exercise the terminal greeting with fixture preferences.
        env = dict(self.env, SHELL=f"/bin/{shell}", XDG_CONFIG_HOME=str(self.root / "my config"),
                   ZDOTDIR=str(self.root / "zsh"))
        result = subprocess.run(["bash", "-c", 'source "$1" && rtd_login::terminal_motd "$2"',
                                 "test", str(HELPER), action], env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)

    @unittest.skipIf(os.geteuid() == 0, "per-user shell settings")
    def test_terminal_greeting_is_interactive_idempotent_and_reversible(self):
        # Check terminal greeting is interactive idempotent and reversible.
        rc = self.root / ".bashrc"
        original = b'export PS1="custom prompt"'
        rc.write_bytes(original)
        rc.chmod(0o640)
        self.terminal_motd("status", success=False)
        self.terminal_motd("on")
        self.terminal_motd("on")
        self.terminal_motd("status")
        self.assertEqual(rc.read_bytes().count(b">>> RTD terminal MOTD"), 1)
        self.assertEqual(rc.stat().st_mode & 0o777, 0o640)
        self.env["XDG_CONFIG_HOME"] = str(self.root / "my config")
        quotes = self.root / "my config/rtd/kens_quotes.txt"
        self.assertIn("Ken says:", quotes.read_text())
        quotes.write_text("$(echo untrusted)\n")
        body = 'source "$HOME/.bashrc"; source "$HOME/.bashrc"'
        self.assertEqual(self.interactive(body).count("$(echo untrusted)"), 1)
        command = subprocess.run(["bash", "-c", body], env=self.env, capture_output=True)
        self.assertEqual(command.stdout, b"")
        (self.root / ".hushlogin").touch()
        self.assertEqual(self.interactive(body), "")
        with rc.open("ab") as stream:
            stream.write(b"\n# my new setting\n")
        self.terminal_motd("off")
        self.terminal_motd("off")
        self.assertEqual(rc.read_bytes(), original + b"\n# my new setting\n")
        self.assertEqual(quotes.read_text(), "$(echo untrusted)\n")

    @unittest.skipIf(os.geteuid() == 0, "per-user shell settings")
    def test_zsh_greeting_preserves_links_and_hand_edited_sections(self):
        # Check zsh greeting preserves links and hand edited sections.
        folder = self.root / "zsh"
        folder.mkdir()
        target = self.root / "mine"
        target.write_text("# keep")
        rc = folder / ".zshrc"
        rc.symlink_to(target)
        self.terminal_motd("on", "zsh", success=False)
        self.assertEqual(target.read_text(), "# keep")
        rc.unlink()
        self.terminal_motd("on", "zsh")
        self.assertFalse((self.root / ".bashrc").exists())
        modified = rc.read_text().replace("export RTD_GREETING_SHOWN=1", "echo custom")
        rc.write_text(modified)
        self.terminal_motd("off", "zsh", success=False)
        self.assertEqual(rc.read_text(), modified)

    def test_fedora_migrates_generated_files_only_and_is_quiet_for_commands(self):
        # Check Fedora migrates generated files only and is quiet for commands.
        old = self.motd / "55-rtd-wisdom"
        old.write_text('#!/bin/bash\n# Displays a random quote from the specified file.\n\n'
                       f'readonly QuoteFile="{QUOTES}"\n')
        fetch = self.motd / "50-rtd-neofetch"
        fetch.write_text("#!/bin/bash\nneofetch\n")
        banner = self.motd / "10-admin"
        banner.write_text("Welcome\n")
        (self.root / "etc/update-motd.d").mkdir()
        body = self.install("fedora")
        self.assertEqual(body, self.install("fedora"))
        self.assertFalse(old.exists())
        self.assertFalse(fetch.exists())
        self.assertEqual(banner.read_text(), "Welcome\n")
        self.assertFalse((self.root / "etc/motd").exists())
        self.assertEqual(self.interactive(body + body).count("Ken says: test"), 1)
        quiet = subprocess.run(["bash", "-c", body], capture_output=True, env=self.env)
        self.assertEqual((quiet.stdout, quiet.stderr), (b"", b""))
        (self.root / ".hushlogin").touch()
        self.assertEqual(self.interactive(body), "")

    def test_non_rtd_content_and_symlinks_are_untouched(self):
        # Check non RTD content and symlinks are untouched.
        user = self.motd / "55-rtd-wisdom"
        user.write_text("Custom greeting")
        link = self.motd / "50-rtd-neofetch"
        link.symlink_to(user)
        self.install("suse")
        self.assertTrue(link.is_symlink())
        self.assertEqual(user.read_text(), "Custom greeting")

    def test_debian_runs_quote_generator_without_evaluating_data(self):
        # Check Debian runs quote generator without evaluating data.
        (self.root / "etc/update-motd.d").mkdir()
        self.quotes.write_text("\n$(echo untrusted)\n\n")
        body = self.install("debian")
        self.assertTrue(os.access(self.root / "etc/update-motd.d/55-rtd-wisdom", os.X_OK))
        self.assertEqual(subprocess.check_output(["sh", "-c", body], text=True),
                         "$(echo untrusted)\n")
        self.assertFalse((self.root / "etc/profile.d/55-rtd-wisdom.sh").exists())

    def test_xhost_repair_and_new_installs_are_idempotent(self):
        # Check xhost repair and new installs are idempotent.
        rc = self.root / ".bashrc"
        old = "echo kept\nxhost local:root >/dev/null\nxhost local:root\n"
        rc.write_text(old)

        for _ in range(2):
            subprocess.run(["bash", "-c", 'source "$1" ""; rtd_login::configure_xhost "$HOME/.bashrc" repair', "fixture", str(HELPER)], env=self.env,
                           check=True, capture_output=True)

        backups = list(self.root.glob(".bashrc.before-rtd.*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), old)
        original = rc.read_text()
        self.assertEqual(original.count("RTD local X11"), 1)
        self.assertIn("echo kept", original)
        rc.unlink()

        # Mirror the managed installation layout, without changing /opt.
        installer = CORE.parent.parent / "RTD-Setup/rtd-me.sh.cmd"
        if not installer.exists():
            self.skipTest("integration requires RTD-Setup")
        (self.root / "core").symlink_to(CORE)
        (self.root / "rtd-me.sh.cmd").write_bytes(installer.read_bytes())

        for _ in range(2):
            subprocess.run(["bash", "-c", library_function("system::configure_local_xhost")
                            + '\nsystem::configure_local_xhost "$(id -un)"'],
                           env=dict(self.env, _OEM_DIR=str(self.root)), check=True)

        self.assertEqual(rc.read_text().count("RTD local X11"), 1)

        for display, ssh, expected in (("", "", ""), (":0", "remote", ""),
                                       ("localhost:10.0", "remote", ""), (":1", "", "+SI:localuser:root")):
            proc = subprocess.run(["bash", "-c",
                'xhost() { echo "$*" >&2; }; source "$HOME/.bashrc"'],
                env=dict(self.env, DISPLAY=display, SSH_CONNECTION=ssh),
                check=True, capture_output=True, text=True)
            self.assertEqual(proc.stderr.strip(), expected)


if __name__ == "__main__":
    unittest.main()
