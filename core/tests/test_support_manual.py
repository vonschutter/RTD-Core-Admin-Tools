#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_support_manual.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Check the offline guide against the actual Simple Support catalog.
#:: Value:        Catch regressions in support manual before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_support_manual.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Check the offline guide against the actual Simple Support catalog."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


MODULE = Path(__file__).resolve().parents[2] / "modules/simple-support-tool.mod"
SUPPORT = MODULE / "rtd-simple-support-tool"
MANUAL = MODULE / "doc/manual.txt"


class ManualTests(unittest.TestCase):
    def test_chapters_and_topics_follow_the_live_catalog(self):
        # Check chapters and topics follow the live catalog.
        items = subprocess.check_output(
            ["bash", "-c", r'''
source "$1"
rtd_support_catalog
printf '%s\0' "${support_items[@]}"
''', "test", SUPPORT], text=True,
        ).split("\0")[:-1]
        headings = ["# RTD Simple Support manual"]

        for tag, label in zip(items[::2], items[1::2]):
            headings.append(("# " if tag.startswith("@") else "## ") + label.split("  ", 1)[1])

        text = MANUAL.read_text()
        self.assertEqual(re.findall(r"^#{1,2} .+$", text, re.M), headings)

        for topic in re.split("^## ", text, flags=re.M)[1:]:
            title, _, body = topic.partition("\n")
            self.assertTrue(body.strip(), title)

        self.assertNotIn("\x1b", text)

    def test_submenu_choices_are_documented(self):
        # Check submenu choices are documented.
        # Capture the menu arguments and cancel before any worker can run.
        choices = subprocess.check_output(
            ["bash", "-c", r'''
source "$1"
exec 4>&1
rtd_admin_select() {
    while (( $# )); do
        case $1 in
            --menu) shift 5; break ;;
            *) shift ;;
        esac
    done
    while (( $# >= 2 )); do printf '%s\n' "$2" >&4; shift 2; done
    return 1
}
rtd_security_require() { return 0; }
rtd_support_information
rtd_support_monitor
for kind in users groups services; do rtd_admin_actions "$kind" fixture; done
apt-get() { return 99; }
apt-cache() { return 99; }
rtd_admin_packages
for kind in server desktop; do rtd_support_media "$kind"; done
for kind in firewall ssh av bans schedule logs integrity hardening; do
    rtd_security_action "$kind"
done
exit 0
''', "test", SUPPORT], text=True, timeout=5,
        ).splitlines()
        # The legacy installation checklist writes directly to /dev/tty.
        source = SUPPORT.read_text()
        checklist = source.split('rtd_setup_choices_cli_workstation ()', 1)[1].split('choices=$(', 1)[0]
        choices += re.findall(r'"([^"]+)" (?:on|off)', checklist)
        self.assertIn("USB devices", choices)
        self.assertIn("Require public keys", choices)
        self.assertIn("Vim text editor", choices)
        headings = set(re.findall(r"^### (.+)$", MANUAL.read_text(), re.M))
        self.assertEqual(set(choices) - headings, set())

    def test_piped_manual_is_exact_text_and_runs_without_privileges(self):
        # Check piped manual is exact text and runs without privileges.
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            command = root / "simple support"
            command.symlink_to(SUPPORT)

            for name in ("sudo", "byobu", "python3", "dialog", "curl", "wget"):
                guard = root / name
                guard.write_text('#!/bin/sh\necho unexpected >> "$HOME/calls"\nexit 99\n')
                guard.chmod(0o755)

            for options in (["--manual"], ["--dialog", "--manual"]):
                result = subprocess.run([command, *options], cwd=root, stdin=subprocess.DEVNULL,
                                        capture_output=True, timeout=5,
                                        env={**os.environ, "HOME": work, "PATH": work + ":/usr/bin:/bin"})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, MANUAL.read_bytes())
                self.assertFalse((root / "calls").exists())
