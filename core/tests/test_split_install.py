"""Isolated Git/installer contract. Run with the three candidate checkouts as siblings."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_oem_themes import library_function

CORE = Path(__file__).resolve().parents[2]
DESKTOP = CORE.parent / "RTD-Desktop-Admin-Tools"
THEMES = CORE.parent / "RTD-Themes"
SETUP = CORE.parent / "RTD-Setup" / "rtd-me.sh.cmd"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()


class GuestCommandTests(unittest.TestCase):
    def test_windows_media_uses_exact_installed_copy(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            installer = folder / "rtd-me.sh.cmd"
            installer.write_bytes(b"fixture launcher\r\n")
            output = folder / "rtd-me-sh.cmd"
            subprocess.run(["bash", "-c", library_function("template::rtd_me_sh_cmd") +
                            'template::rtd_me_sh_cmd --write "$1"', "test", output],
                           env={**os.environ, "_OEM_DIR": work}, check=True)
            self.assertEqual(installer.read_bytes(), output.read_bytes())

    def test_guest_uses_the_installer_not_a_payload_checkout(self):
        for profile in ("headless", "desktop", "vdi"):
            code = subprocess.check_output(
                ["bash", "-c", library_function("template::rtd_guest_install") +
                 '\ntemplate::rtd_guest_install "$1"', "test", profile], text=True)
            subprocess.run(["bash", "-n"], input=code, text=True, check=True)
            self.assertIn("rtd-me.sh.cmd", code)
            self.assertIn("--profile " + profile, code)
            self.assertIn("--handoff " + ("oem" if profile == "headless" else "template"), code)
            self.assertNotIn("/opt/rtd", code)


@unittest.skipUnless(DESKTOP.is_dir() and THEMES.is_dir() and SETUP.exists(), "requires sibling Themes, Desktop and Setup")
class SplitInstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.root = self.work / "private root"
        self.live = self.root / "opt/rtd"
        self.bin = self.root / "usr/local/bin"
        self.apps = self.root / "usr/share/applications"
        self.setup = self.work / "RTD-Setup"
        self.setup.mkdir()
        self.installer = self.setup / SETUP.name
        script = SETUP.read_text()
        # Copy only registered public fixtures and companions. No external
        # repositories, real package managers, mounted disks, or sudo.
        for key, name, source in (
            ("core", CORE.name, CORE), ("desktop", DESKTOP.name, DESKTOP),
            ("themes", THEMES.name, THEMES), ("setup", self.setup.name, None),
        ):
            repo = self.work / name
            repo.mkdir(exist_ok=True)
            if source:
                if key == "core":
                    shutil.copytree(source / "core", repo / "core", ignore=shutil.ignore_patterns("tests"))
                for descriptor in source.glob("modules/*/*tools.json"):
                    directory = repo / descriptor.parent.relative_to(source)
                    directory.mkdir(parents=True, exist_ok=True)
                    shutil.copy(descriptor, directory)
                    for cmd, gui in json.loads(descriptor.read_text()).items():
                        self.assertTrue(os.access(descriptor.parent / cmd, os.X_OK))
                        shutil.copy(descriptor.parent / cmd, directory)
                        if gui.get("requires"):
                            shutil.copy(descriptor.parent / gui["requires"], directory)
                if key == "themes":
                    for path in ("plus-themes.sh", "packs.json", "modules/theme-manager/plus.py",
                                 "modules/Theme-Studio/studio.py"):
                        shutil.copy(source / path, repo / path)
            else:
                self.installer.write_text(script)
            git(repo, "init", "-q", "-b", "main")
            git(repo, "add", ".")
            git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "test fixture")
            if source or key == "themes":
                import re
                script = re.sub(f"^{key}_rev=.*$", f"{key}_rev={git(repo, 'rev-parse', 'HEAD')}",
                                script, flags=re.MULTILINE)

    def install(self, *args, success=True):
        result = subprocess.run(["bash", self.installer, "--source-dir", self.work,
                                 "--root", self.root, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)

    def test_migration_promotion_update_and_rollback(self):
        self.live.mkdir(parents=True)
        (self.live / "custom").write_text("keep")
        self.install()
        self.assertEqual(len(list(self.bin.iterdir())), 45)
        self.assertFalse(self.apps.exists())
        self.assertFalse((self.live / "themes").exists())
        self.assertTrue((self.bin / "rtd-macos-kvm-gui").is_file())
        self.install("--profile", "vdi")
        self.assertEqual(len(list(self.bin.iterdir())), 59)
        self.assertEqual(len(list(self.apps.glob("*.desktop"))), 15)
        self.assertFalse((self.apps / "rtd-simple-support-tool.desktop").exists())
        self.assertIn("--gui", (self.apps / "rtd-vm-tool.desktop").read_text())
        self.assertTrue((self.live / "themes/plus-themes.sh").is_file())
        self.assertTrue((self.live / "themes/packs.json").is_file())
        self.assertFalse((self.live / "themes/modules").exists())
        for name in ("rtd-theme-studio", "rtd-theme-manager", "rtd-desktop-look-switcher"):
            self.assertTrue((self.bin / name).is_file())
        self.assertIn("KDE;", (self.apps / "rtd-theme-manager.desktop").read_text())
        packs = subprocess.check_output([self.bin / "rtd-theme-manager", "--list-packs"], text=True)
        self.assertIn("classic-95", packs)
        self.assertEqual(packs, subprocess.check_output(
            [self.live / "themes/plus-themes.sh", "--list-packs"], text=True))
        self.install("--rollback")
        self.assertFalse((self.bin / "rtd-theme-studio").is_symlink())
        self.assertFalse(list(self.apps.glob("*.desktop")))
        subprocess.run([self.bin / "rtd-self-update", "--autoconfirm"], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env={**os.environ, "RTD_SETUP_URL": str(self.setup),
                            "RTD_SOURCE_DIR": str(self.work), "RTD_TEST_ROOT": str(self.root)})
        self.assertEqual((self.live / ".rtd-profile").read_text().strip(), "headless")
        self.assertEqual((self.live / "custom").read_text(), "keep")

    def test_failure_leaves_previous_files_and_links(self):
        self.install("--profile", "headless")
        previous = (self.live / ".rtd-install.json").read_bytes()
        custom = self.bin / "rtd-theme-studio"
        custom.write_text("not an RTD link")
        self.install("--profile", "desktop", success=False)
        self.assertEqual(custom.read_text(), "not an RTD link")
        custom.unlink()
        (self.work / "RTD-Themes").rename(self.work / "missing")
        self.install("--profile", "desktop", success=False)
        self.assertEqual(previous, (self.live / ".rtd-install.json").read_bytes())
        self.assertTrue((self.bin / "rtd-simple-support-tool").is_file())
        self.assertFalse((self.live / "themes").exists())


if __name__ == "__main__":
    unittest.main()
