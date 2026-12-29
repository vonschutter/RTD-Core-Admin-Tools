"""Isolated Git/installer contract. Run with the three candidate checkouts as siblings."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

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
                 '\nunset RTD_SETUP_REF; template::rtd_guest_install "$1"', "test", profile], text=True)
            subprocess.run(["bash", "-n"], input=code, text=True, check=True)
            self.assertIn("--branch main ", code)
            self.assertIn("rtd-me.sh.cmd", code)
            self.assertIn("--profile " + profile, code)
            self.assertIn("--handoff " + ("oem" if profile == "headless" else "template"), code)
            self.assertNotIn("/opt/rtd", code)


@unittest.skipUnless(os.geteuid() and shutil.which("gsettings"), "GNOME settings unavailable")
class AppFolderTests(unittest.TestCase):
    def test_existing_gnome_folders_survive_repeated_logins(self):
        with tempfile.TemporaryDirectory() as work:
            env = dict(os.environ, HOME=work, XDG_CONFIG_HOME=work,
                       XDG_DATA_HOME=work, XDG_CURRENT_DESKTOP="ubuntu:GNOME",
                       GSETTINGS_BACKEND="keyfile")
            grid = "org.gnome.desktop.app-folders"
            folder = grid + ".folder:/org/gnome/desktop/app-folders/folders/RTD/"
            if grid not in subprocess.check_output(["gsettings", "list-schemas"], env=env, text=True).splitlines():
                self.skipTest("GNOME app-folder schemas unavailable")
            def settings(*args):
                return subprocess.check_output(["gsettings", *args], env=env, text=True).strip()

            settings("set", grid, "folder-children", "['personal', 'system-tools', 'OEM']")
            settings("set", folder, "apps", "['custom.desktop']")
            studio = Path(work) / "applications/rtd-theme-studio.desktop"
            studio.parent.mkdir()
            studio.write_text('[Desktop Entry]\nType=Application\nName=RTD Theme Studio\n'
                              'Comment=Create and manage your GNOME appearance\n'
                              'Exec="/opt/rtd/modules/Theme-Studio/rtd-theme-studio"\n'
                              'Icon=preferences-desktop-theme\nTerminal=false\nCategories=Settings;DesktopSettings;\n')
            for _ in range(2):
                subprocess.run(["python3", "-I", CORE / "core/rtd-app-folder.py"],
                               env=env, check=True)
            self.assertIn("Categories=X-RTD;", studio.read_text())
            self.assertEqual(settings("get", grid, "folder-children"),
                             "['personal', 'system-tools', 'OEM', 'RTD']")
            self.assertEqual(settings("get", folder, "name"), "'RTD'")
            self.assertEqual(settings("get", folder, "categories"), "['X-RTD']")
            self.assertEqual(settings("get", folder, "apps"), "['custom.desktop']")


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
                    pictures = repo / "wallpaper"
                    pictures.mkdir()
                    (pictures / "Red & gold.jpg").write_bytes(b"fixture")
                    (pictures / "New night.png").write_bytes(b"fixture")
                    for path in ("plus-themes.sh", "modules/Theme-Studio/packs.json",
                                 "modules/Theme-Studio/terminal_fonts.json", "modules/Theme-Studio/catalog.json"):
                        shutil.copy(source / path, repo / path)
                    for helper in (source / "modules/Theme-Studio").glob("*.py"):
                        shutil.copy(helper, repo / helper.relative_to(source))
            else:
                shutil.copyfile(SETUP, self.installer)
            git(repo, "init", "-q", "-b", "main")
            git(repo, "add", ".")
            git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "test fixture")

    def install(self, *args, success=True):
        result = subprocess.run(["bash", self.installer, "--source-dir", self.work,
                                 "--root", self.root, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)

    @unittest.skipUnless(os.geteuid() and shutil.which("gsettings"), "GNOME settings unavailable")
    def test_suse_menu_and_explicit_gnome_launchers(self):
        (self.root / "etc").mkdir(parents=True)
        (self.root / "etc/os-release").write_text('ID="opensuse-tumbleweed"\n')
        self.install("--profile", "vdi")
        for entry in self.apps.glob("rtd-*.desktop"):
            self.assertIn("Categories=X-RTD;System;", entry.read_text())
        env = dict(os.environ, HOME=str(self.work), XDG_CONFIG_HOME=str(self.work),
                   XDG_CURRENT_DESKTOP="GNOME", GSETTINGS_BACKEND="keyfile")
        if "org.gnome.desktop.app-folders" not in subprocess.check_output(
                ["gsettings", "list-schemas"], env=env, text=True).splitlines():
            self.skipTest("GNOME app-folder schemas unavailable")
        schema = "org.gnome.desktop.app-folders.folder:/org/gnome/desktop/app-folders/folders/RTD/"
        def settings(*args):
            return subprocess.check_output(["gsettings", args[0], schema, *args[1:]], env=env, text=True)
        settings("set", "excluded-apps", "['rtd-script-menu.desktop']")
        settings("set", "apps", "['my.desktop', 'rtd-oem-bundle-manager-legacy.desktop']")
        for _ in range(2):
            subprocess.run(["python3", "-I", self.live / "core/rtd-app-folder.py"], check=True, env=env)
        apps = settings("get", "apps")
        self.assertIn("my.desktop", apps)
        self.assertIn("rtd-theme-studio.desktop", apps)
        self.assertEqual(apps.count("rtd-oem-bundle-manager.desktop"), 1)
        self.assertNotIn("rtd-oem-bundle-manager-legacy.desktop", apps)
        self.assertNotIn("rtd-script-menu.desktop", apps)

    def test_upgrade_retires_old_manager_and_rollback_restores_it(self):
        repo = self.work / CORE.name
        folder = repo / "modules/oem-bundle-manager.mod"
        descriptor = folder / "tools.json"
        current = descriptor.read_bytes()
        old = "rtd-oem-bundle-manager-legacy"
        (folder / old).write_text("#!/bin/bash\nexit 0\n")
        (folder / old).chmod(0o755)
        descriptor.write_text(json.dumps({**json.loads(current), old: {"name": "Old", "icon": "test"}}))
        git(repo, "add", ".")
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "old")
        self.install("--profile", "vdi")
        launcher = self.apps / (old + ".desktop")
        receipt = self.root / "etc/rtd/completed-bundles.info"
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text("ADM:_Compression_Tools\n")
        self.assertTrue(launcher.exists() and (self.bin / old).is_file())
        descriptor.write_bytes(current)
        (folder / old).unlink()
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qam", "new")
        self.install("--update")
        self.assertFalse(launcher.exists() or (self.bin / old).is_symlink())
        self.assertFalse((self.live / folder.relative_to(repo) / old).exists())
        self.assertTrue((self.bin / "rtd-oem-bundle-manager").is_file())
        self.assertEqual(receipt.read_text(), "ADM:_Compression_Tools\n")
        self.install("--rollback")
        self.assertTrue(launcher.exists() and (self.bin / old).is_file())

    def test_stale_catalog_never_replaces_working_install(self):
        self.install("--profile", "vdi")
        previous = (self.live / ".rtd-install.json").read_bytes()
        repo = self.work / CORE.name
        with (repo / "core/software/recipes.yaml").open("a") as source:
            source.write("# stale\n")
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qam", "stale")
        self.install("--update", success=False)
        self.assertEqual((self.live / ".rtd-install.json").read_bytes(), previous)

    def test_theme_wallpapers_are_owned_and_reversible(self):
        self.install("--components", "themes")
        xml = self.root / "usr/share/gnome-background-properties/rtd-themes.xml"
        link = self.root / "usr/share/backgrounds/RTD"
        self.assertTrue(link.samefile(self.live / "themes/wallpaper"))
        for _ in range(2):
            pictures = [Path(item.text) for item in ET.parse(xml).iter("filename")]
            self.assertEqual(len(pictures), 2)
            self.assertTrue(all(path.is_file() for path in pictures))
            self.assertIn(link.resolve() / "Red & gold.jpg", pictures)
            self.install("--update")
        self.install("--components", "core")
        self.assertFalse(xml.exists() or link.is_symlink())
        self.install("--rollback")
        self.assertTrue(xml.is_file() and link.is_dir())
        self.assertEqual(len(ET.parse(xml).getroot()), 2)

    def test_unrelated_gnome_catalog_is_never_replaced(self):
        xml = self.root / "usr/share/gnome-background-properties/rtd-themes.xml"
        xml.parent.mkdir(parents=True)
        xml.write_text("<wallpapers/>")
        self.install("--components", "themes", success=False)
        self.assertEqual(xml.read_text(), "<wallpapers/>")
        self.assertFalse(self.live.exists())

    def test_self_update_follows_component_main_without_a_setup_change(self):
        self.install("--profile", "vdi")
        previous = (self.live / ".rtd-install.json").read_bytes()
        expected = {}
        for component, source in (("core", CORE), ("desktop", DESKTOP), ("themes", THEMES)):
            repo = self.work / source.name
            git(repo, "branch", "old-default")
            marker = repo / ("new-" + component)
            marker.write_text("updated")
            git(repo, "add", marker.name)
            git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "publish component only")
            expected[component] = git(repo, "rev-parse", "main")
            git(repo, "checkout", "-q", "old-default")
        # A non-main default branch must not dictate the installer either.
        git(self.setup, "checkout", "-qb", "old-default")
        self.installer.write_text("exit 99\n")
        git(self.setup, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qam", "unrelated installer")
        subprocess.run([self.bin / "rtd-self-update", "--autoconfirm"], check=True,
                       capture_output=True, env={**os.environ, "RTD_SETUP_URL": self.setup.as_uri(),
                       "RTD_SOURCE_DIR": str(self.work), "RTD_TEST_ROOT": str(self.root)})
        receipt = json.loads((self.live / ".rtd-install.json").read_text())
        self.assertEqual(receipt["components"], expected)
        self.assertEqual(receipt["profile"], "vdi")
        for marker in ("new-core", "docs/desktop/new-desktop", "themes/new-themes"):
            self.assertEqual((self.live / marker).read_text(), "updated")
        subprocess.run([self.bin / "rtd-self-update", "--rollback", "--autoconfirm"], check=True,
                       capture_output=True, env={**os.environ, "RTD_TEST_ROOT": str(self.root)})
        self.assertEqual((self.live / ".rtd-install.json").read_bytes(), previous)

    def test_a_main_tag_cannot_replace_the_main_branch(self):
        self.install()
        previous = (self.live / ".rtd-install.json").read_bytes()
        repo = self.work / CORE.name
        git(repo, "branch", "-m", "other")
        git(repo, "tag", "main")
        self.install("--update", success=False)
        self.assertEqual((self.live / ".rtd-install.json").read_bytes(), previous)

    def test_partial_desktops_survive_update_repair_and_rollback(self):
        studio = self.bin / "rtd-theme-studio"
        tweaks = self.bin / "rtd-oem-tweaks"
        marker = self.live / ".rtd-components"
        receipt = self.live / ".rtd-install.json"
        self.install("--components", "themes")
        self.assertEqual(marker.read_text().strip(), "core,themes")
        self.assertTrue(studio.is_file())
        self.assertTrue((self.apps / "rtd-theme-studio.desktop").is_file())
        self.assertFalse(tweaks.exists())
        desktop = self.work / DESKTOP.name
        desktop.rename(self.work / "absent")
        self.install("--update")
        self.assertEqual(set(json.loads(receipt.read_text())["components"]), {"core", "themes"})
        (self.work / "absent").rename(desktop)
        previous = receipt.read_bytes()
        self.install("--auto", "--components", "desktop")
        self.assertTrue(tweaks.is_file())
        self.assertFalse(studio.is_symlink())
        self.assertFalse((self.apps / "rtd-theme-studio.desktop").exists())
        self.assertFalse((self.live / "themes/plus-themes.sh").exists())
        self.assertEqual(marker.read_text().strip(), "core,desktop")
        self.install("--rollback")
        self.assertEqual(receipt.read_bytes(), previous)
        self.assertEqual(marker.read_text().strip(), "core,themes")
        self.assertTrue(studio.is_file())
        self.assertFalse(tweaks.is_symlink())
        self.install("--repair")
        self.assertEqual(set(json.loads(receipt.read_text())["components"]), {"core", "themes"})

    def test_partial_install_still_validates_selected_payload(self):
        self.install("--profile", "headless")
        previous = (self.live / ".rtd-install.json").read_bytes()
        themes = self.work / THEMES.name
        git(themes, "rm", "modules/Theme-Studio/catalog.json")
        git(themes, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "incomplete theme fixture")
        self.install("--components", "themes", success=False)
        self.assertEqual((self.live / ".rtd-install.json").read_bytes(), previous)
        self.assertEqual((self.live / ".rtd-components").read_text().strip(), "core")

    def test_migration_promotion_update_and_rollback(self):
        self.live.mkdir(parents=True)
        (self.live / "custom").write_text("keep")
        self.install()
        self.assertEqual(len(list(self.bin.iterdir())), 45)
        self.assertFalse(self.apps.exists())
        self.assertFalse((self.live / "themes").exists())
        self.assertTrue((self.bin / "rtd-macos-kvm-gui").is_file())
        self.install("--profile", "vdi")
        self.assertEqual(len(list(self.bin.iterdir())), 57)
        self.assertEqual(len(list(self.apps.glob("*.desktop"))), 13)
        self.assertFalse((self.apps / "rtd-simple-support-tool.desktop").exists())
        self.assertFalse((self.bin / "rtd-oem-bundle-manager-legacy").is_symlink())
        self.assertTrue((self.bin / "rtd-software").is_file())
        self.assertIn("--gui", (self.apps / "rtd-vm-tool.desktop").read_text())
        self.assertTrue((self.live / "themes/plus-themes.sh").is_file())
        self.assertTrue((self.live / "modules/Theme-Studio/packs.json").is_file())
        self.assertFalse((self.live / "themes/modules").exists())
        self.assertTrue((self.bin / "rtd-theme-studio").is_file())
        self.assertIn("GNOME;", (self.apps / "rtd-theme-studio.desktop").read_text())
        menu = self.root / "etc/xdg/menus/applications-merged/rtd.menu"
        folder = self.root / "usr/share/desktop-directories/rtd.directory"
        login = self.root / "etc/xdg/autostart/rtd-app-folder.desktop"
        self.assertEqual(ET.parse(menu).findtext("Menu/Include/Category"), "X-RTD")
        self.assertIn("Name=RTD", folder.read_text())
        self.assertIn("OnlyShowIn=GNOME;", login.read_text())
        for entry in self.apps.glob("*.desktop"):
            self.assertEqual([line for line in entry.read_text().splitlines()
                              if line.startswith("Categories=")], ["Categories=X-RTD;"])
        looks = subprocess.check_output([self.bin / "rtd-theme-studio", "list", "os"], text=True)
        self.assertIn("classic-light", looks)
        self.assertEqual(looks, subprocess.check_output(
            [self.live / "themes/plus-themes.sh", "--studio", "list", "os"], text=True))
        self.install("--rollback")
        self.assertFalse((self.bin / "rtd-theme-studio").is_symlink())
        self.assertFalse(list(self.apps.glob("*.desktop")))
        self.assertFalse(any(path.exists() for path in (menu, folder, login)))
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
