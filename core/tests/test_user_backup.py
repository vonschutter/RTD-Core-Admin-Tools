#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_user_backup.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Exercise the actual User Backup stream and fail-closed paths in a private home.
#:: Value:        Catch regressions in user backup before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_user_backup.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Exercise the actual User Backup stream and fail-closed paths in a private home.

Run python3 -B -m unittest discover -s core/tests -p test_user_backup.py.
Requires Bash, GNU tar, GPG and zstd. No elevation, network or real user files.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

BACKEND = Path(__file__).resolve().parents[2] / "modules/system-user-backup.mod/rtd-oem-backup-linux-config"


class UserBackup(unittest.TestCase):
    def setUp(self):
        # Create disposable backup sources and destinations.
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = self.home = Path(temp.name)
        self.out = home / "backup drive"
        self.out.mkdir()
        (home / "Documents").mkdir()
        (home / "Documents/example").write_text("restore me")
        (home / "gnupg").mkdir(mode=0o700)
        self.env = dict(os.environ, HOME=str(home), GNUPGHOME=str(home / "gnupg"),
                        RTD_NONINTERACTIVE="1", XDG_CONFIG_HOME=str(home / "config"))
        self.env.pop("SUDO_USER", None)

    def invoke(self, *args):
        # Run the backup command with fixture paths.
        return subprocess.run([BACKEND, "--no-gui", "--profiles", "documents", *args],
                              env=self.env, input=b"example-only\n", capture_output=True, timeout=20)

    def test_bad_arguments_and_unknown_profiles(self):
        # Check bad arguments and unknown profiles.

        for args in (("--profiles",), ("--backup", "--destination"),
                     ("--estimate", "--profiles", "documents,unknown")):
            self.assertNotEqual(self.invoke(*args).returncode, 0)

        self.assertEqual(self.invoke("--estimate").stdout.strip(), b"10")

    @unittest.skipUnless(all(shutil.which(x) for x in ("zstd", "gpg", "gpgconf", "tar")), "needs archive tools")
    def test_round_trip_and_failure_cleanup(self):
        # Check round trip and failure cleanup.
        self.addCleanup(subprocess.run, ["gpgconf", "--kill", "gpg-agent"], env=self.env)
        args = ["--backup", "--passphrase-file", "-", "--destination"]
        self.assertNotEqual(self.invoke(*args, self.home / "Documents").returncode, 0)
        result = self.invoke(*args, self.out)
        self.assertEqual(result.returncode, 0, result.stderr)
        archive, = self.out.glob("*.gpg")
        self.assertEqual(archive.stat().st_mode & 0o777, 0o600)
        subprocess.run(["sha256sum", "-c", archive.name + ".sha256"], cwd=self.out, check=True)
        compressed = subprocess.check_output(["gpg", "--batch", "--pinentry-mode", "loopback",
                                              "--passphrase-fd", "0", "--decrypt", archive],
                                             input=b"example-only\n", env=self.env)
        data = subprocess.check_output(["zstd", "-dc"], input=compressed)
        restored = subprocess.check_output(["tar", "-xOf", "-", "--wildcards", "*/Documents/example"], input=data)
        self.assertEqual(restored, b"restore me")
        # A failed reader must not publish the downstream compressor's valid but empty stream.
        bad = self.home / "tar"
        bad.write_text("#!/bin/sh\nexit 1\n")
        bad.chmod(0o700)
        self.env["PATH"] = str(self.home) + ":" + self.env["PATH"]
        # Force a different filename so this tests the reader, not the collision guard.
        self.env["USER"] = "another-user"
        before = {p.name: p.read_bytes() for p in self.out.iterdir()}
        self.assertNotEqual(self.invoke(*args, self.out).returncode, 0)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.out.iterdir()})
