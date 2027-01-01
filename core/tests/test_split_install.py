#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_split_install.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Exercise RTD deployments, upgrades, display payloads, registration integrity and
#::               rollback.
#:: Value:        Catch regressions in managed installation and recovery before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_split_install.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Exercise RTD deployments, upgrades, display payloads, registration integrity and rollback.

Run python3 -B -m unittest discover -s core/tests -p test_split_install.py
from Core with Setup, Desktop and Themes as siblings. Requires Git, Bash,
Python 3, Pillow for the offline master fixture and a supported archive reader. The tests build disposable repositories
and installation roots without sudo, package changes or interactive prompts.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest
import zipfile
import xml.etree.ElementTree as ET

from test_oem_themes import library_function

CORE = Path(__file__).resolve().parents[2]
DESKTOP = CORE.parent / "RTD-Desktop-Admin-Tools"
THEMES = CORE.parent / "RTD-Themes"
SETUP = CORE.parent / "RTD-Setup" / "rtd-me.sh.cmd"
tool_commands = runpy.run_path(str(CORE / "core/rtd_install.py"))["tool_commands"]


def git(repo, *args):
    # Run Git inside the isolated component fixture.
    return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()


class DescriptorTests(unittest.TestCase):
    def test_only_documentation_is_reserved(self):
        # Older descriptors have no header; other keys must still reach registry validation.
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "tools.json"
            commands = {"rtd-example": {}, "_typo": {}}
            path.write_text(json.dumps(commands))
            self.assertEqual(tool_commands(path), commands)
            path.write_text(json.dumps({"_documentation": {"purpose": "Example"}, **commands}))
            self.assertEqual(tool_commands(path), commands)
            path.write_text(json.dumps({"_documentation": {"rtd-hidden": {}}}))
            with self.assertRaisesRegex(ValueError, "Invalid documentation"):
                tool_commands(path)

    def test_backup_descriptor_explains_the_public_launcher(self):
        # The backup command is public, but the GTK companion is not a second command.
        path = CORE / "modules/system-user-backup.mod/tools.json"
        notes = json.loads(path.read_text())["_documentation"]
        self.assertIn("rtd_install.py", notes["used_by"])
        self.assertEqual(notes["example"], "rtd-oem-backup-linux-config --gui")
        self.assertEqual(list(tool_commands(path)), ["rtd-oem-backup-linux-config"])


class GuestCommandTests(unittest.TestCase):
    def test_windows_media_uses_exact_installed_copy(self):
        # Check windows media uses exact installed copy.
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
        # Check guest uses the installer not a payload checkout.

        for profile in ("headless", "desktop", "vdi"):
            code = subprocess.check_output(
                ["bash", "-c", library_function("template::rtd_guest_install") +
                 '\nunset RTD_SETUP_REF; template::rtd_guest_install "$1"', "test", profile], text=True)
            subprocess.run(["bash", "-n"], input=code, text=True, check=True)
            self.assertIn("https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/", code)
            components = "core" if profile == "headless" else "core,desktop,themes"
            self.assertIn(f"--auto --components {components} ", code)
            self.assertIn("rtd-me.sh.cmd", code)
            self.assertIn("--profile " + profile, code)
            self.assertIn("--handoff " + ("oem" if profile == "headless" else "template"), code)
            self.assertNotIn("/opt/rtd", code)

    def test_guest_download_fallback_and_failure_cleanup(self):
        # Check guest download fallback and failure cleanup.
        code = subprocess.check_output(["bash", "-c", library_function("template::rtd_guest_install") +
            'unset GIT_RTD_SRC_URL RTD_SETUP_REF; template::rtd_guest_install headless'], text=True)
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            script = folder / "test installer"
            script.write_text('printf "%s" "$*" > "$RESULT"\n')

            for downloader in ("curl", "wget"):
                mock = folder / downloader
                mock.write_text("""#!/bin/bash
while [[ $1 != -o && $1 != -O ]]; do shift; done
echo 'exit 44' > "$2"
[[ ${0##*/} == "$AVAILABLE" ]] || exit 1
cp "$FIXTURE" "$2"
""")
                mock.chmod(0o700)

            tmp = folder / "temporary space"
            tmp.mkdir()
            result = folder / "args"

            for available in ("curl", "wget", "neither"):
                result.unlink(missing_ok=True)
                run = subprocess.run(["bash", "-c", code], env=dict(os.environ,
                    PATH=f"{folder}:{os.environ['PATH']}", TMPDIR=str(tmp), RESULT=str(result),
                    FIXTURE=str(script), AVAILABLE=available))
                self.assertEqual(list(tmp.iterdir()), [])
                if available == "neither":
                    self.assertEqual(run.returncode, 1)
                    self.assertFalse(result.exists())
                else:
                    self.assertEqual(run.returncode, 0)
                    self.assertEqual(result.read_text(), "--auto --components core --profile headless --handoff oem")


@unittest.skipUnless(os.geteuid() and shutil.which("gsettings"), "GNOME settings unavailable")
class AppFolderTests(unittest.TestCase):
    def test_existing_gnome_folders_survive_repeated_logins(self):
        # Check existing GNOME folders survive repeated logins.
        with tempfile.TemporaryDirectory() as work:
            env = dict(os.environ, HOME=work, XDG_CONFIG_HOME=work,
                       XDG_DATA_HOME=work, XDG_CURRENT_DESKTOP="ubuntu:GNOME",
                       GSETTINGS_BACKEND="keyfile")
            grid = "org.gnome.desktop.app-folders"
            folder = grid + ".folder:/org/gnome/desktop/app-folders/folders/RTD/"
            if grid not in subprocess.check_output(["gsettings", "list-schemas"], env=env, text=True).splitlines():
                self.skipTest("GNOME app-folder schemas unavailable")
            def settings(*args):
                # Read the simulated desktop settings.
                return subprocess.check_output(["gsettings", *args], env=env, text=True).strip()

            settings("set", grid, "folder-children", "['personal', 'system-tools', 'OEM']")
            settings("set", folder, "apps", "['custom.desktop']")
            studio = Path(work) / "applications/rtd-theme-studio.desktop"
            studio.parent.mkdir()
            studio.write_text('[Desktop Entry]\nType=Application\nName=RTD Theme Studio\n'
                              'Comment=Create and manage your GNOME appearance\n'
                              'Exec="/opt/rtd/modules/Theme-Studio/rtd-theme-studio"\n'
                              'Icon=preferences-desktop-theme\nTerminal=false\nCategories=Settings;DesktopSettings;\n')
            library = Path(work) / "core/_rtd_library"
            library.parent.mkdir()
            shutil.copy(CORE / "core/_rtd_library", library)
            legacy = Path(work) / "themes/modules/test/rtd-theme-studio.desktop.legacy"
            legacy.parent.mkdir(parents=True)
            legacy.write_text(studio.read_text().replace('/opt/rtd/modules/Theme-Studio/rtd-theme-studio', '@EXEC@'))

            for _ in range(2):
                subprocess.run(["bash", library, "--app-folder"],
                               env=env, check=True)

            self.assertIn("Categories=X-RTD;", studio.read_text())
            self.assertEqual(settings("get", grid, "folder-children"),
                             "['personal', 'system-tools', 'OEM', 'RTD']")
            self.assertEqual(settings("get", folder, "name"), "'RTD'")
            self.assertEqual(settings("get", folder, "categories"), "['X-RTD']")
            self.assertEqual(settings("get", folder, "apps"), "['custom.desktop']")


    def test_refresh_rebuilds_tiles_but_preserves_user_settings(self):
        # Check refresh rebuilds tiles but preserves user settings.
        # Use real GVariants in a private keyfile. Fake only the Shell owner,
        # timer and dconf user-value lookup, never the active desktop bus.
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            env = dict(os.environ, HOME=work, XDG_CONFIG_HOME=work, XDG_DATA_HOME=work,
                       GSETTINGS_BACKEND="keyfile", XDG_CURRENT_DESKTOP="ubuntu:GNOME",
                       WAYLAND_DISPLAY="fixture", SSH_CONNECTION="", SSH_TTY="",
                       DBUS_SESSION_BUS_ADDRESS="unix:path=" + work + "/no-host-bus")
            def settings(*args):
                # Record desktop preferences for verification.
                return subprocess.check_output(["gsettings", *args], env=env, text=True).strip()

            if "org.gnome.shell" not in settings("list-schemas").splitlines():
                self.skipTest("GNOME Shell schemas unavailable")
            grid = "org.gnome.desktop.app-folders"
            rtd = grid + ".folder:/org/gnome/desktop/app-folders/folders/RTD/"
            settings("set", rtd, "excluded-apps", "['rtd-script-menu.desktop']")
            settings("set", rtd, "apps", "['custom.desktop']")
            settings("set", "org.gnome.shell", "favorite-apps", "['other.desktop']")
            # Exercise the actual early CLI, including its EXIT trap.

            for cmd, body in {
                "gdbus": "echo '(true,)'",
                "gsettings": 'export GSETTINGS_BACKEND=keyfile\nexec "$REAL_SETTINGS" "$@"',
                "dconf": 'if [[ $SCENARIO != default ]]; then gsettings get org.gnome.shell app-picker-layout; fi',
                "sleep": """if [[ $1 != 6 ]]; then
    gsettings get org.gnome.desktop.app-folders folder-children > "$HOME/detached"
    gsettings get org.gnome.shell app-picker-layout > "$HOME/pulse"
    case $SCENARIO in
        cancel) kill -TERM "$PPID" ;;
        edit) gsettings set org.gnome.shell app-picker-layout "[{'user.desktop': <{'position': <0>}>}]" ;;
    esac
fi""",
            }.items():
                script = folder / cmd
                script.write_text("#!/bin/bash\n" + body + "\n")
                script.chmod(0o755)

            for scenario, children in (("normal", "['personal', 'RTD', 'office']"), ("default", "['RTD']"),
                                       ("empty", "['RTD', 'personal']"), ("cancel", "['personal', 'RTD']"),
                                       ("edit", "['RTD']")):
                with self.subTest(scenario=scenario):
                    settings("set", grid, "folder-children", children)
                    if scenario == "default":
                        settings("reset", "org.gnome.shell", "app-picker-layout")
                    else:
                        settings("set", "org.gnome.shell", "app-picker-layout",
                                 "[]" if scenario == "empty" else "[{'RTD': <{'position': <4>}>}]")
                    original = settings("get", "org.gnome.shell", "app-picker-layout")
                    result = subprocess.run(["bash", CORE / "core/_rtd_library", "--refresh-desktop"],
                        env=dict(env, GSETTINGS_BACKEND="dconf", PATH=work + ":" + os.environ["PATH"],
                                 REAL_SETTINGS=shutil.which("gsettings"), SCENARIO=scenario),
                        capture_output=True, text=True, timeout=5)
                    self.assertEqual(result.returncode == 0, scenario != "cancel", result.stderr)
                    self.assertNotIn("'RTD'", (folder / "detached").read_text())
                    self.assertNotEqual(original, (folder / "pulse").read_text().strip())
                    self.assertEqual(settings("get", grid, "folder-children"), children)
                    layout = settings("get", "org.gnome.shell", "app-picker-layout")
                    if scenario == "edit":
                        self.assertIn("user.desktop", layout)
                    else:
                        self.assertEqual(layout, original)
                    self.assertEqual(settings("get", "org.gnome.shell", "favorite-apps"), "['other.desktop']")
                    self.assertEqual(settings("get", rtd, "excluded-apps"), "['rtd-script-menu.desktop']")
                    self.assertEqual(settings("get", rtd, "apps"), "['custom.desktop']")

    def test_desktop_refresh_uses_session_tools_without_restarting_shell(self):
        # Check desktop refresh uses session tools without restarting shell.
        with tempfile.TemporaryDirectory() as work:

            for name in ("kbuildsycoca6", "kbuildsycoca5", "xfdesktop", "xdg-desktop-menu"):
                cmd = Path(work) / name
                cmd.write_text('#!/bin/bash\necho "${0##*/} $*"\n')
                cmd.chmod(0o755)

            for desktop, ssh, expected in (("KDE", "", "kbuildsycoca6 --noincremental"),
                                           ("XFCE", "", "xfdesktop --reload"),
                                           ("MATE", "", "xdg-desktop-menu forceupdate --mode user"),
                                           ("KDE", "remote", "")):
                result = subprocess.check_output(["bash", CORE / "core/_rtd_library", "--refresh-desktop"],
                    text=True, env=dict(os.environ, XDG_CURRENT_DESKTOP=desktop, DISPLAY=":test",
                                        SSH_CONNECTION=ssh, SSH_TTY="", PATH=work + ":" + os.environ["PATH"]))
                self.assertEqual(result.strip(), expected)


@unittest.skipUnless(DESKTOP.is_dir() and THEMES.is_dir() and SETUP.exists(), "requires sibling Themes, Desktop and Setup")
class SplitInstallTests(unittest.TestCase):
    def setUp(self):
        # Create isolated repositories and a deployment root.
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
                else:
                    manifest = Path("modules/installer/install.json")
                    if not (source / manifest).is_file():
                        manifest = Path("install.json")
                    (repo / manifest).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(source / manifest, repo / manifest)
                    spec = json.loads((repo / manifest).read_text())
                    if "installer" in spec:
                        script = Path(spec["installer"])
                        (repo / script).parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy(source / script, repo / script)

                for descriptor in source.glob("modules/*/*tools.json"):
                    directory = repo / descriptor.parent.relative_to(source)
                    directory.mkdir(parents=True, exist_ok=True)
                    shutil.copy(descriptor, directory)

                    for cmd, gui in tool_commands(descriptor).items():
                        self.assertTrue(os.access(descriptor.parent / cmd, os.X_OK))
                        shutil.copy(descriptor.parent / cmd, directory)
                        if gui and gui["icon"].startswith("Media_files/"):
                            (directory / "Media_files").mkdir(exist_ok=True)
                            shutil.copy(descriptor.parent / gui["icon"], directory / gui["icon"])
                        if gui.get("requires"):
                            shutil.copy(descriptor.parent / gui["requires"], directory)

                if key == "desktop" and (source / "modules/steam-replays.bash").is_file():
                    shutil.copy(source / "modules/steam-replays.bash", repo / "modules")
                if key == "themes":
                    self.theme_installer = repo / spec["installer"]
                    payloads = repo / "modules/installer/payloads"
                    payloads.mkdir(parents=True, exist_ok=True)
                    (payloads / "unused.7z").write_bytes(b"not runtime data")
                    pictures = {"Red & gold.jpg": b"fixture", "New night.png": b"fixture"}
                    if spec.get("expanded"):
                        # Replace the full-screen library with a tiny local display fixture below.
                        variants = repo / "payload/wallpaper/variants"
                        variants.mkdir(parents=True)
                        (variants / "unused.7z").write_bytes(b"not runtime data")
                    else:
                        (repo / "wallpaper").mkdir()

                        for name, data in pictures.items():
                            (repo / "wallpaper" / name).write_bytes(data)

                    # Include the actual runtime files and excluded maintainer tools,
                    # but not the author's loose sound clips or full asset collection.

                    for path in [*spec["required"], *spec.get("exclude", []),
                                 "modules/Theme-Studio/rtd-theme-studio.desktop.legacy"]:
                        if path.startswith("payload/") and path.endswith(".zip") and path in spec["exclude"]:
                            continue  # Tiny expanded data fixtures below.
                        (repo / path).parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy(source / path, repo / path)

                    module = repo / "modules/Theme-Studio"
                    icon = repo / ("payload/icon/Sample.7z" if spec.get("expanded") else "icon/Sample.7z")
                    icon.parent.mkdir()
                    # A tiny auto-detected archive, not the multi-gigabyte extracted collection.
                    with zipfile.ZipFile(icon, "w") as archive:
                        archive.writestr("Sample/Example/index.theme", "[Icon Theme]\nName=Example\n")
                    packs = json.loads((source / "modules/Theme-Studio/packs.json").read_text())
                    packs["archives"] = {"icon/Sample.7z": hashlib.sha256(icon.read_bytes()).hexdigest()}
                    if spec.get("expanded"):
                        if spec.get("checkout") == "incremental":
                            from PIL import Image
                            originals = repo / "payload/wallpaper/masters/RTD"
                            originals.mkdir(parents=True)
                            images = {}
                            for name in pictures:
                                file = originals / name
                                Image.new("RGB", (320, 240), "blue").save(file)
                                images["RTD/" + name] = {"sha256": hashlib.sha256(file.read_bytes()).hexdigest()}
                            index = dict(version=2, categories={}, rtd=dict(count=len(images)), images=images)
                            (repo / "payload/wallpaper/manifest.json").write_text(json.dumps(index))
                        elif "wallpaper/RTD.zip" not in packs["media"]:
                            archive = variants / "1920x1080/RTD.7z"
                            archive.parent.mkdir()
                            with zipfile.ZipFile(archive, "w") as bundle:

                                for name, data in pictures.items():
                                    bundle.writestr("RTD/" + name, data)

                            hashes = {name: hashlib.sha256(data).hexdigest() for name, data in pictures.items()}
                            record = dict(sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                                          images_sha256=hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest())
                            index = dict(rtd=dict(count=len(pictures), variants={"1920x1080": record}))
                            (repo / "payload/wallpaper/manifest.json").write_text(json.dumps(index))
                        else:
                            # Older checkouts shipped a flat RTD ZIP; omit their optional category gallery.
                            (repo / "payload/wallpaper/manifest.json").unlink()
                            spec["required"].remove("payload/wallpaper/manifest.json")
                            (repo / manifest).write_text(json.dumps(spec))

                        for key, record in packs["media"].items():
                            archive = repo / "payload" / key
                            files = {"RTD": pictures, "Classic": {"classic-dark.svg": b"fixture"},
                                     "Plus98": {"jazz.jpg": b"fixture"}, "Events": {"Logon.ogg": b"fixture"}}
                            entries = files[archive.stem]
                            with zipfile.ZipFile(archive, "w") as bundle:

                                for name, data in entries.items():
                                    item = zipfile.ZipInfo(name)
                                    item.external_attr = 0o100644 << 16
                                    bundle.writestr(item, data)

                            record.update(count=len(entries), sha256=hashlib.sha256(archive.read_bytes()).hexdigest())

                    (module / "packs.json").write_text(json.dumps(packs))

                    for helper in (source / "modules/Theme-Studio").glob("*.py"):
                        shutil.copy(helper, repo / helper.relative_to(source))

            else:
                shutil.copyfile(SETUP, self.installer)
            git(repo, "init", "-q", "-b", "main")
            git(repo, "add", ".")
            git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "test fixture")

    def install(self, *args, success=True):
        # Run a managed deployment against the temporary root.
        result = subprocess.run(["bash", self.installer, "--source-dir", self.work,
                                 "--root", self.root, *args], capture_output=True, text=True,
                                env=dict(os.environ, RTD_WALLPAPER_SIZE="320x240"))
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)

    @unittest.skipUnless(os.geteuid() and shutil.which("gsettings"), "GNOME settings unavailable")
    def test_suse_menu_and_explicit_gnome_launchers(self):
        # Check SUSE menu and explicit GNOME launchers.
        (self.root / "etc").mkdir(parents=True)
        (self.root / "etc/os-release").write_text('ID="opensuse-tumbleweed"\n')
        self.install("--profile", "vdi")

        for entry in self.apps.glob("rtd-*.desktop"):
            category = "Settings;DesktopSettings;" if entry.name == "rtd-theme-studio.desktop" else "System;"
            self.assertIn("Categories=X-RTD;" + category, entry.read_text())

        env = dict(os.environ, HOME=str(self.work), XDG_CONFIG_HOME=str(self.work),
                   XDG_CURRENT_DESKTOP="GNOME", GSETTINGS_BACKEND="keyfile")
        if "org.gnome.desktop.app-folders" not in subprocess.check_output(
                ["gsettings", "list-schemas"], env=env, text=True).splitlines():
            self.skipTest("GNOME app-folder schemas unavailable")
        schema = "org.gnome.desktop.app-folders.folder:/org/gnome/desktop/app-folders/folders/RTD/"
        def settings(*args):
            # Collect the desktop settings produced by installation.
            return subprocess.check_output(["gsettings", args[0], schema, *args[1:]], env=env, text=True)
        settings("set", "excluded-apps", "['rtd-script-menu.desktop']")
        settings("set", "apps", "['my.desktop', 'rtd-oem-bundle-manager-legacy.desktop']")

        for _ in range(2):
            subprocess.run(["bash", self.live / "core/_rtd_library", "--app-folder"], check=True, env=env)

        apps = settings("get", "apps")
        self.assertIn("my.desktop", apps)
        self.assertIn("rtd-theme-studio.desktop", apps)
        self.assertEqual(apps.count("rtd-oem-bundle-manager.desktop"), 1)
        self.assertNotIn("rtd-oem-bundle-manager-legacy.desktop", apps)
        self.assertNotIn("rtd-script-menu.desktop", apps)

    def test_upgrade_retires_old_manager_and_rollback_restores_it(self):
        # Check upgrade retires old manager and rollback restores it.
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
        # Check stale catalog never replaces working install.
        self.install("--profile", "vdi")
        previous = (self.live / ".rtd-install.json").read_bytes()
        repo = self.work / CORE.name
        with (repo / "core/software/recipes.yaml").open("a") as source:
            source.write("# stale\n")
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qam", "stale")
        self.install("--update", success=False)
        self.assertEqual((self.live / ".rtd-install.json").read_bytes(), previous)

    def test_theme_wallpapers_are_owned_and_reversible(self):
        # Check theme wallpapers are owned and reversible.
        self.install("--components", "themes")
        xml = self.root / "usr/share/gnome-background-properties/rtd-themes.xml"
        link = self.root / "usr/share/backgrounds/RTD"
        icons = self.root / "usr/share/icons/Example"
        plasma = self.root / "usr/share/wallpapers/Red & gold.jpg"
        self.assertTrue((icons / "index.theme").is_file())
        self.assertTrue(plasma.samefile(link / plasma.name))
        self.assertTrue(link.samefile(self.live / "themes/wallpaper"))

        for path in ("core/software/build.py", "core/sync-module-bootstraps.py", "core/generate-repository-index.py",
                     "core/rtd-app-folder.py", "themes/modules/installer/install.py", "themes/modules/installer/install.json",
                     "themes/modules/Theme-Studio/dev/rebuild_sources.py", "themes/modules/installer/payloads",
                     "themes/payload/wallpaper/variants", "themes/payload/wallpaper/RTD.zip", "AGENTS.md"):
            self.assertFalse((self.live / path).exists(), path)

        xml.unlink()
        subprocess.run(["python3", "-I", self.live / "core/rtd_install.py", "--root", self.root,
                        "--register"], check=True)
        self.assertTrue(xml.exists())

        for _ in range(2):
            pictures = [Path(item.text) for item in ET.parse(xml).iter("filename")]
            self.assertEqual(len(pictures), 2)
            self.assertTrue(all(path.is_file() for path in pictures))
            self.assertIn(link.resolve() / "Red & gold.jpg", pictures)
            self.install("--update")

        self.install("--components", "core")
        self.assertFalse(xml.exists() or link.is_symlink() or icons.is_symlink() or plasma.is_symlink())
        self.assertFalse((self.live / "theme-assets").exists())
        self.assertFalse((self.live / "themes/assets").exists())
        self.install("--rollback")
        self.assertTrue(xml.is_file() and link.is_dir() and icons.is_dir() and plasma.is_file())
        self.assertEqual(len(ET.parse(xml).getroot()), 2)

    def move_to_legacy_overlay(self):
        # Recreate the directory layout of a pre-migration installation.
        old = self.live / "theme-assets"
        (self.live / "themes/assets").rename(old)
        icon = self.root / "usr/share/icons/Example"
        icon.unlink()
        icon.symlink_to(old / "icons/Example")
        return old

    def test_unmodified_older_managed_assets_migrate_but_local_edits_survive(self):
        # Check unmodified older managed assets migrate but local edits survive.
        self.install("--components", "themes")
        receipt = self.live / ".rtd-install.json"
        previous = json.loads(receipt.read_text())
        # Reproduce an older overlay from before packaged sounds existed.
        assets = self.move_to_legacy_overlay()
        metadata = assets / "receipt.json"
        legacy = json.loads(metadata.read_text())
        if legacy.pop("sounds", None):
            shutil.rmtree(assets / "sounds")
            metadata.write_text(json.dumps(legacy))
        previous.pop("trees")
        previous.pop("registrations")
        receipt.write_text(json.dumps(previous))
        self.install("--update")
        self.assertFalse(assets.exists())
        assets = self.live / "themes/assets"
        self.assertTrue((self.root / "usr/share/icons/Example").samefile(assets / "icons/Example"))
        sound_receipt = json.loads((assets / "receipt.json").read_text()).get("sounds")
        if sound_receipt:
            clips = list((assets / "sounds").rglob("*.ogg"))
            self.assertEqual(len(clips), sound_receipt["clips"])
            self.assertTrue(clips)
            data = clips[0].read_bytes()
            clips[0].write_bytes(b"personal sound")
            self.install("--update", success=False)
            self.assertEqual(clips[0].read_bytes(), b"personal sound")
            clips[0].write_bytes(data)
        icon = assets / "icons/Example/index.theme"
        icon.write_text("custom")
        self.install("--update", success=False)
        self.assertEqual(icon.read_text(), "custom")
        self.install("--repair")
        self.assertIn("[Icon Theme]", icon.read_text())
        self.install("--rollback")
        self.assertEqual(icon.read_text(), "custom")

    def test_component_failure_is_pre_activation_and_does_not_change_selection(self):
        # Check component failure is pre activation and does not change selection.
        self.install("--components", "desktop")
        receipt = self.live / ".rtd-install.json"
        previous = receipt.read_bytes()
        themes = self.work / THEMES.name
        self.theme_installer.write_text("raise SystemExit(19)\n")
        git(themes, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qam", "broken installer")
        self.install("--profile", "vdi", success=False)
        self.assertEqual(receipt.read_bytes(), previous)
        self.assertFalse((self.live / "theme-assets").exists())
        self.assertFalse((self.live / "themes/assets").exists())
        self.assertFalse(list(self.live.parent.glob(".rtd-build-*")))

    def test_duplicate_manifests_do_not_replace_a_working_installation(self):
        # Check duplicate manifests do not replace a working installation.
        self.install("--components", "desktop")
        before = (self.live / ".rtd-install.json").read_bytes()
        desktop = self.work / DESKTOP.name
        extra = desktop / "modules/installer/install.json"
        extra.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(desktop / "install.json", extra)
        git(desktop, "add", ".")
        git(desktop, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "ambiguous manifest")
        self.install("--update", success=False)
        self.assertEqual((self.live / ".rtd-install.json").read_bytes(), before)

    def test_desktop_manifest_owns_validation_without_an_imperative_installer(self):
        # Check desktop manifest owns validation without an imperative installer.
        desktop = self.work / DESKTOP.name
        manifest = desktop / "install.json"
        spec = json.loads(manifest.read_text())
        spec["required"].append("missing-desktop-resource")
        manifest.write_text(json.dumps(spec))
        git(desktop, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qam", "missing desktop resource")
        self.install("--components", "desktop", success=False)
        self.assertFalse(self.live.exists())

    def test_unrelated_gnome_catalog_is_never_replaced(self):
        # Check unrelated GNOME catalog is never replaced.
        xml = self.root / "usr/share/gnome-background-properties/rtd-themes.xml"
        xml.parent.mkdir(parents=True)
        xml.write_text("<wallpapers/>")
        self.install("--components", "themes", success=False)
        self.assertEqual(xml.read_text(), "<wallpapers/>")
        self.assertFalse(self.live.exists())

    def test_pre_receipt_theme_overlay_is_adopted_once_and_rollback_restores_xml(self):
        # Check pre receipt theme overlay is adopted once and rollback restores XML.
        self.install("--components", "themes")
        rel = "usr/share/gnome-background-properties/rtd-themes.xml"
        xml = self.root / rel
        # A previous standalone overlay registered its own files. All the
        # pictures were already registered by OEM, leaving an empty catalog.
        xml.with_name("oem-backgrounds.xml").write_bytes(xml.read_bytes())
        original = (b'<?xml version="1.0" encoding="UTF-8"?>\n'
                    b'<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">\n'
                    b'<!-- RTD Themes -->\n<wallpapers />\n')
        receipt = self.live / ".rtd-install.json"
        prior = json.loads(receipt.read_text())
        self.move_to_legacy_overlay()
        prior.pop("trees")
        external = prior.pop("registrations")
        prior["entries"] = [p for p in prior["entries"] if p not in external]
        receipt.write_text(json.dumps(prior))
        old_receipt = receipt.read_bytes()

        edited = original + b'<!-- local customization -->\n'
        xml.write_bytes(edited)
        self.install("--update", success=False)
        self.assertEqual(xml.read_bytes(), edited)
        self.assertEqual(receipt.read_bytes(), old_receipt)

        xml.write_bytes(original)
        self.install("--update")
        current = json.loads(receipt.read_text())
        self.assertEqual(current["registrations"][rel], ["file", xml.read_text()])
        self.assertIn("X-RTD-Managed=true", xml.read_text())
        self.assertEqual(len(ET.parse(xml).getroot()), 0)
        self.assertEqual(len(ET.parse(xml.with_name("oem-backgrounds.xml")).getroot()), 2)
        self.install("--rollback")
        self.assertEqual(xml.read_bytes(), original)
        self.assertEqual(receipt.read_bytes(), old_receipt)
        self.install("--update")
        self.install("--update")
        xml.write_bytes(original)
        self.install("--update", success=False)
        self.assertEqual(xml.read_bytes(), original)

    def test_busy_deployment_reports_contention_without_touching_the_receipt(self):
        # Check busy deployment reports contention without touching the receipt.
        self.install("--components", "core")
        receipt = self.live / ".rtd-install.json"
        previous = receipt.read_bytes()
        with (self.root / "var/lib/rtd/deploy.lock").open("a") as holder:
            fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)

            for operation in ("--register", "--rollback"):
                result = subprocess.run(["python3", "-I", self.live / "core/rtd_install.py",
                                         "--root", self.root, operation],
                                        text=True, capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 75, result.stderr)
                self.assertIn("is running", result.stderr)
                self.assertNotIn("Errno 11", result.stderr)
                self.assertEqual(receipt.read_bytes(), previous)

        self.install("--update")

    def test_public_update_retries_only_the_failed_download_and_keeps_selection(self):
        # Check public update retries only the failed download and keeps selection.
        self.install("--components", "desktop")
        tools = self.work / "bin"
        tools.mkdir()
        shim = tools / "git"
        shim.write_text("""#!/bin/bash
set -e
if [[ $* != *https://github.com/* ]]; then exec "$REAL_GIT" "$@"; fi
[[ $GIT_TERMINAL_PROMPT == 0 && -v GIT_ASKPASS && -z $GIT_ASKPASS ]]
[[ $1 == -c && $2 == credential.helper= && $3 == clone ]]
args=("$@")
url=${args[$#-2]}
repo=${url##*/}
echo "$repo" >> "$FIXTURES/attempts"
if [[ $repo != RTD-Core-Admin-Tools.git && ! -e $FIXTURES/$repo.failed ]]; then
    touch "$FIXTURES/$repo.failed"
    mkdir "${!#}"
    exit 128
fi
args[$#-2]="$FIXTURES/${repo%.git}"
exec "$REAL_GIT" "${args[@]}"
""")
        shim.chmod(0o755)
        env = dict(os.environ, PATH=f"{tools}:" + os.environ["PATH"], REAL_GIT=shutil.which("git"),
                   FIXTURES=str(self.work), RTD_TEST_ROOT=str(self.root), GIT_ASKPASS="must-not-run",
                   RTD_SOURCE_DIR="", RTD_SETUP_URL="")
        result = subprocess.run([self.bin / "rtd-self-update", "--autoconfirm"], env=env,
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.work / "attempts").read_text().splitlines(),
                         ["RTD-Setup.git"] * 2 + ["RTD-Core-Admin-Tools.git"] + ["RTD-Desktop-Admin-Tools.git"] * 2)
        self.assertEqual((self.live / ".rtd-components").read_text().strip(), "core,desktop")

    def test_self_update_follows_component_main_without_a_setup_change(self):
        # Check self update follows component main without a setup change.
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
        # Check a main tag cannot replace the main branch.
        self.install()
        previous = (self.live / ".rtd-install.json").read_bytes()
        repo = self.work / CORE.name
        git(repo, "branch", "-m", "other")
        git(repo, "tag", "main")
        self.install("--update", success=False)
        self.assertEqual((self.live / ".rtd-install.json").read_bytes(), previous)

    @unittest.skipIf(os.geteuid() == 0, "XDG links belong to the desktop user")
    def test_templates_update_login_conflicts_and_rollback(self):
        # Check templates update login conflicts and rollback.
        repo = self.work / "RTD-Tempate-Repository"
        doc = repo / "Templates/Business case/Example.ods"
        doc.parent.mkdir(parents=True)
        doc.write_text("version one")
        fake = repo / "Templates/modules/Example/tools.json"
        fake.parent.mkdir(parents=True)
        fake.write_text('{"rtd-fake": {}}')  # Documents must never become commands.
        (repo / "README.md").write_text("not a template")
        git(repo, "init", "-q", "-b", "main")
        git(repo, "add", ".")
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "templates")
        self.install("--components", "desktop")
        self.install("--auto", "--templates")
        self.assertEqual((self.live / ".rtd-components").read_text().strip(), "core,desktop,templates")
        receipt = json.loads((self.live / ".rtd-install.json").read_text())
        self.assertEqual(receipt["components"]["templates"], git(repo, "rev-parse", "main"))
        self.assertIn("templates/Business case/Example.ods", receipt["files"])
        self.assertFalse((self.live / "templates/README.md").exists())
        login = self.root / "etc/xdg/autostart/rtd-templates.desktop"
        self.assertIn("--sync-templates", login.read_text())
        self.assertNotIn("OnlyShowIn=", login.read_text())

        home = self.work / "home with spaces"
        config = home / "my config"
        config.mkdir(parents=True)
        settings = config / "user-dirs.dirs"
        settings.write_text('XDG_TEMPLATES_DIR="$HOME/Mina mallar"\n')
        directory = home / "Mina mallar"
        directory.mkdir()
        (directory / "Private.txt").write_text("unchanged")
        env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(config), XDG_STATE_HOME=str(home / "state"))

        def login_action():
            # Inspect the login action registered by the installer.
            subprocess.run(["bash", self.live / "core/_rtd_library", "--sync-templates"],
                           env=env, check=True, capture_output=True, timeout=10)

        login_action()
        login_action()
        link = directory / "RTD"
        self.assertEqual(link.readlink(), self.live / "templates")
        doc.write_text("version two")
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qam", "new template")
        self.install("--update")
        self.assertEqual((link / "Business case/Example.ods").read_text(), "version two")
        self.install("--rollback")
        self.assertEqual((link / "Business case/Example.ods").read_text(), "version one")
        self.assertEqual((directory / "Private.txt").read_text(), "unchanged")

        settings.write_text('XDG_TEMPLATES_DIR="$HOME/"\n')
        login_action()
        self.assertFalse(link.is_symlink())
        self.assertFalse((home / "RTD").is_symlink())
        settings.write_text(f'XDG_TEMPLATES_DIR="{directory}"\n')
        # A pre-existing link to the same folder is useful but not RTD-owned.
        link.symlink_to(self.live / "templates")
        login_action()
        settings.write_text('XDG_TEMPLATES_DIR="$HOME/"\n')
        login_action()
        self.assertTrue(link.is_symlink())
        link.unlink()
        settings.write_text(f'XDG_TEMPLATES_DIR="{directory}"\n')
        link.mkdir()
        login_action()
        self.assertTrue(link.is_dir() and not link.is_symlink())
        self.assertTrue((directory / "RTD Templates").is_symlink())
        self.install("--components", "desktop")
        self.assertFalse(login.exists())
        login_action()
        self.assertFalse((directory / "RTD Templates").is_symlink())
        self.assertTrue(link.is_dir())
        self.assertEqual((directory / "Private.txt").read_text(), "unchanged")
        unowned = self.live / "templates/Business case/Example.ods"
        unowned.parent.mkdir(parents=True, exist_ok=True)
        unowned.write_text("local copy")
        self.install("--templates", "--repair", success=False)
        self.assertEqual(unowned.read_text(), "local copy")

    def test_template_checkout_must_contain_real_documents(self):
        # Check template checkout must contain real documents.
        self.install("--profile", "headless")
        previous = (self.live / ".rtd-install.json").read_bytes()
        repo = self.work / "RTD-Tempate-Repository"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        (repo / "README.md").write_text("no documents yet")
        git(repo, "add", ".")
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "missing payload")
        self.install("--templates", success=False)
        (repo / "Templates").mkdir()
        (repo / "Templates/link").symlink_to("/etc/passwd")
        git(repo, "add", ".")
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "redirected file")
        self.install("--templates", success=False)
        self.assertEqual(previous, (self.live / ".rtd-install.json").read_bytes())

    def test_tweaks_registration_tracks_selection_and_rollback(self):
        # Check tweaks registration tracks selection and rollback.
        login = self.root / "etc/xdg/autostart/rtd-oem-tweaks.desktop"
        self.install("--components", "tweaks")
        self.assertIn("--oem-tweaks", login.read_text())
        self.assertEqual((self.live / ".rtd-components").read_text().strip(), "core,desktop,tweaks")
        self.install("--update")
        self.assertTrue(login.exists())
        self.install("--components", "desktop")
        self.assertFalse(login.exists())
        self.install("--rollback")
        self.assertTrue(login.exists())

    def test_partial_desktops_survive_update_repair_and_rollback(self):
        # Check partial desktops survive update repair and rollback.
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

    def test_generated_assets_cannot_overlap_tracked_sources(self):
        # Check generated assets cannot overlap tracked sources.
        themes = self.work / THEMES.name
        extra = themes / "assets/icons/conflict"
        extra.parent.mkdir(parents=True)
        extra.write_text("must not be deployed")
        git(themes, "add", ".")
        git(themes, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "overlapping assets")
        self.install("--components", "themes", success=False)
        self.assertFalse(self.live.exists())

    def test_partial_install_still_validates_selected_payload(self):
        # Check partial install still validates selected payload.
        self.install("--profile", "headless")
        previous = (self.live / ".rtd-install.json").read_bytes()
        themes = self.work / THEMES.name
        git(themes, "rm", "modules/Theme-Studio/catalog.json")
        git(themes, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "incomplete theme fixture")
        self.install("--components", "themes", success=False)
        self.assertEqual((self.live / ".rtd-install.json").read_bytes(), previous)
        self.assertEqual((self.live / ".rtd-components").read_text().strip(), "core")

    def test_module_icons_are_unique_reversible_and_receipted(self):
        # Check module icons are unique reversible and receipted.
        self.install("--profile", "desktop")
        receipt = json.loads((self.live / ".rtd-install.json").read_text())
        icons = set()

        for desktop in self.apps.glob("*.desktop"):
            command = desktop.stem
            target = (self.bin / command).resolve().parent / "Media_files" / (command + ".svg")
            lines = desktop.read_text().splitlines()
            self.assertEqual([line for line in lines if line.startswith("Icon=")], ["Icon=" + str(target)])
            self.assertTrue(any(line.startswith("StartupWMClass=") for line in lines))
            self.assertEqual(ET.parse(target).getroot().get("viewBox"), "0 0 128 128")
            digest = hashlib.sha256(target.read_bytes()).hexdigest()
            self.assertEqual(digest, receipt["files"][str(target.relative_to(self.live))])
            self.assertNotIn(digest, icons)
            icons.add(digest)

        self.assertEqual(len(icons), 13)
        folder = self.root / "usr/share/desktop-directories/rtd.directory"
        folder_icon = self.live / "core/Media_files/rtd-folder.svg"
        self.assertIn(f"Icon={folder_icon}", folder.read_text().splitlines())
        self.assertTrue(folder_icon.is_file())
        desktop_icon = self.live / "modules/rtd-oem-tweaks.mod/Media_files/rtd-oem-tweaks.svg"
        original = desktop_icon.read_bytes()
        self.install("--components", "themes")
        self.assertFalse(desktop_icon.exists())
        self.install("--rollback")
        self.assertEqual(desktop_icon.read_bytes(), original)
        desktop_icon.write_bytes(original + b" ")
        result = subprocess.run(["python3", "-I", self.live / "core/rtd_install.py", "--root", self.root,
                                 "--register"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("changed RTD icon", result.stderr)

    def test_invalid_module_artwork_never_activates(self):
        # Check invalid module artwork never activates.
        self.install("--profile", "headless")
        before = (self.live / ".rtd-install.json").read_bytes()
        repo = self.work / DESKTOP.name
        module = repo / "modules/rtd-oem-tweaks.mod"
        descriptor = module / "tools.json"
        data = json.loads(descriptor.read_text())
        gui = data["rtd-oem-tweaks"]
        icon = module / gui["icon"]

        for invalid in ("missing", "malformed", "outside"):
            with self.subTest(invalid=invalid):
                if invalid == "missing":
                    icon.unlink()
                elif invalid == "malformed":
                    icon.write_text("<svg")
                else:
                    gui["icon"] = "../../core/Media_files/rtd-folder.svg"
                    descriptor.write_text(json.dumps(data))
                git(repo, "add", "-A")
                git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                    "commit", "-qm", invalid)
                self.install("--components", "desktop", success=False)
                self.assertEqual((self.live / ".rtd-install.json").read_bytes(), before)
                self.assertFalse(self.apps.exists())

    def test_migration_promotion_update_and_rollback(self):
        # Check migration promotion update and rollback.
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

        for entry in self.apps.glob("*.desktop"):
            if entry.name != "rtd-theme-studio.desktop":  # Has its own standalone bootstrap.
                self.assertIn('core/_rtd_library" --launch-gui ', entry.read_text(), entry.name)

        self.assertTrue((self.live / "themes/plus-themes.sh").is_file())
        studio = self.live / "themes/modules/Theme-Studio"
        self.assertTrue((studio / "packs.json").is_file())
        self.assertFalse((self.live / "modules/Theme-Studio").exists())
        self.assertEqual((self.bin / "rtd-theme-studio").readlink(), studio / "rtd-theme-studio")
        self.assertTrue((self.bin / "rtd-theme-studio").is_file())
        self.assertIn("GNOME;", (self.apps / "rtd-theme-studio.desktop").read_text())
        menu = self.root / "etc/xdg/menus/applications-merged/rtd.menu"
        folder = self.root / "usr/share/desktop-directories/rtd.directory"
        login = self.root / "etc/xdg/autostart/rtd-app-folder.desktop"
        self.assertEqual(ET.parse(menu).findtext("Menu/Include/Category"), "X-RTD")
        self.assertIn("Name=RTD", folder.read_text())
        self.assertIn("OnlyShowIn=GNOME;", login.read_text())
        self.assertIn('core/_rtd_library" --app-folder', login.read_text())

        for entry in self.apps.glob("*.desktop"):
            category = "Settings;DesktopSettings;" if entry.name == "rtd-theme-studio.desktop" else ""
            self.assertEqual([line for line in entry.read_text().splitlines()
                              if line.startswith("Categories=")], ["Categories=X-RTD;" + category])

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
        # Check failure leaves previous files and links.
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
