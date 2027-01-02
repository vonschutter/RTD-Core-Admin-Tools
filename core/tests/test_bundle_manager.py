#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_bundle_manager.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Exercise the bundle model and real Bash dispatcher without changing packages.
#:: Value:        Catch regressions in bundle manager before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_bundle_manager.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Exercise the bundle model and real Bash dispatcher without changing packages."""
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import tempfile
import unittest

from test_oem_themes import library_function
from test_workflow_routes import shell_function

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "modules/oem-bundle-manager.mod"
RECIPES = ROOT / "core/_rtd_recipies.info"


# Fixtures are independent of the installed library: maintainers can paste the
# documented Photography example into a real checkout without breaking tests.
ART = """
recipe:_Media:_Digital_Art_and_Imaging () {
    # TITLE=Painting
    # DEFAULT=FALSE
    software::from_flathub.org org.gimp.GIMP "$@"
    software::from_flathub.org org.kde.krita "$@"
}
"""

PHOTOGRAPHY = """
recipe:_Media:_Photography () {
    # TITLE=Photography
    # CATEGORY=Creative Applications
    # ICON=camera-photo
    # DESCRIPTION=Organize and edit photographs.
    # DEFAULT=FALSE

    software::from_flathub.org org.gimp.GIMP "$1"
    software::from_flathub.org org.darktable.Darktable "$1" # darktable
}
"""


class CatalogTests(unittest.TestCase):
    def test_all_recipes_and_direct_store_apps_accounted_for(self):
        # Compare all recipes and direct store applications against the picker inventory.
        reader = runpy.run_path(str(MODULE / "recipe_catalog.py"))
        text = RECIPES.read_text()
        recipes = set(re.findall(r"^\s*recipe:_(\S+)\s*\(\)", text, re.M))
        members, names, ids = set(), set(), set()

        for line in reader["catalog"](RECIPES):
            if line.startswith("@"):
                category, title, icon, description = line.split("|")
                self.assertNotIn(title, names)
                names.add(title)
                self.assertTrue(all((category, title, icon, description)))
                continue
            key, label, old, *_ = line.split("|")
            self.assertTrue(label)
            ids.add(key)
            members.update(old.split())

        self.assertEqual(members - {"-"}, recipes)

        for line in text.splitlines():

            for kind, package in re.findall(r'software::from_(flathub.org|snapcraft.io)\s+"?([.\w+-]+)',
                                            line.split("#")[0]):
                source = "flatpak" if kind == "flathub.org" else "snap"
                self.assertIn(f"{source}:{package}", ids)

    def test_editing_only_the_recipe_file_changes_the_live_catalog(self):
        # Check editing only the recipe file changes the live catalog.
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            module = root / "modules" / MODULE.name
            module.mkdir(parents=True)

            for name in ("rtd-oem-bundle-manager", "bundle-actions.sh", "recipe_catalog.py"):
                shutil.copy(MODULE / name, module)

            source = root / "core" / RECIPES.name
            source.parent.mkdir()
            source.write_text(ART)
            command = [module / "rtd-oem-bundle-manager", "--catalog"]

            def menu():
                # Collect menu output for the fixture catalog.
                return subprocess.check_output(command, cwd=root, text=True, timeout=60)

            self.assertNotIn("|Photography|", menu())
            with source.open("a") as out:
                out.write(PHOTOGRAPHY)
                out.write("""
recipe:_Special () {
    # TITLE=Single vendor download
    # APP=vendor:test-product | Test product
    touch DO_NOT_RUN
    software::add_native_package internal-dependency
}
""")
            updated = menu()
            self.assertIn("@Creative Applications|Photography|camera-photo|Organize and edit photographs.", updated)
            self.assertIn("flatpak:org.darktable.Darktable|darktable|", updated)
            self.assertIn("vendor:test-product|Test product|", updated)
            self.assertEqual(updated.count("flatpak:org.gimp.GIMP|"), 2)
            self.assertNotIn("internal-dependency", updated)
            self.assertFalse((root / "DO_NOT_RUN").exists())
            source.write_text(source.read_text().replace("TITLE=Photography", "TITLE=New name"))
            self.assertIn("|New name|", menu())

    def test_rejects_dynamic_package_names_without_executing_them(self):
        # Treat computed package names as invalid data, never as shell commands.
        reader = runpy.run_path(str(MODULE / "recipe_catalog.py"))
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / RECIPES.name
            marker = Path(work) / "unexpected"
            path.write_text('recipe:_Unsafe () {\n    software::add_native_package "$(touch ' +
                            str(marker) + ')"\n}\n')
            with self.assertRaisesRegex(ValueError, "literal package"):
                list(reader["catalog"](path))
            self.assertFalse(marker.exists())

    def test_unattended_defaults_follow_metadata_and_preserve_receipts(self):
        # Check unattended defaults follow metadata and preserve receipts.
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / RECIPES.name
            path.write_text('bundle_prefix="recipe:_"\n' + ART + PHOTOGRAPHY.replace("DEFAULT=FALSE", "DEFAULT=TRUE"))
            receipt = Path(work) / "completed"
            receipt.write_text("Media:_Digital_Art_and_Imaging\n")
            script = library_function("software::list_bundles") + """
source "$1"
available_bundles_list="$1"
completed_bundles_list="$2"
software::list_bundles --zformat-installable
"""
            result = subprocess.check_output(["bash", "-c", script, "test", path, receipt], text=True)
            lines = [line.strip() for line in result.splitlines()]
            self.assertEqual(len(lines) % 3, 0)
            selected = {name for flag, name in zip(lines[::3], lines[1::3]) if flag == "true"}
            self.assertEqual(selected, {"Media:_Photography"})
            self.assertIn(": Organize and edit photographs.", lines)
            self.assertNotIn("Media:_Digital_Art_and_Imaging", lines)
            self.assertEqual(receipt.read_text(), "Media:_Digital_Art_and_Imaging\n")

    def test_first_login_apps_preserve_guest_selection(self):
        try:
            command = runpy.run_path(str(MODULE / "bundle_manager.py"), run_name="bundle_test")["first_login_command"]
        except (ImportError, ValueError) as error:
            self.skipTest(f"GTK bindings unavailable: {error}")
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / ".rtd-profile").write_text("vdi")
            (base / ".rtd-components").write_text("core,desktop,templates")
            self.assertFalse(command(base, False, False))
            self.assertEqual(command(base, False, True)[-1], "workstation")
            self.assertEqual(command(base, True, True)[-4:],
                             ["--profile", "vdi", "--components", "core,desktop,templates,themes,workstation"])

    def test_bundle_individual_search_and_mode_selection(self):
        # Check bundle individual search and mode selection.
        try:
            ui = runpy.run_path(str(MODULE / "bundle_manager.py"), run_name="bundle_test")
        except (ImportError, ValueError) as error:
            self.skipTest(f"GTK bindings unavailable: {error}")
        bundles = ui["parse_catalog"]([
            "@Media|Playback|sound|Watch videos", "flatpak:org.videolan.VLC|VLC|installed",
            "snap:one|One|missing", "native:two|Two|missing", "snap:unknown|Unknown|unknown",
            "@Work|Notes|note|Write text", "native:notes|Notes|missing", "native:two|Two|missing",
        ])
        model = ui["Selection"](bundles)
        model.toggle(bundles[0].apps)
        self.assertEqual(model.selected, {"snap:one", "native:two"})
        model.toggle(model.filtered("ONE")[0][1])
        model.toggle(model.filtered("notes")[0][1])
        self.assertEqual([app.name for app in model.plan()], ["Two", "Notes"])
        model.remove = True
        self.assertFalse(model.selected)
        self.assertEqual([app.name for app in model.filtered("org.videolan")[0][1]], ["VLC"])
        model.toggle(bundles[0].apps)
        self.assertEqual(model.selected, {"flatpak:org.videolan.VLC"})
        model.remove = False
        self.assertEqual(model.selected, {"native:two", "native:notes"})


    def test_oem_tab_does_not_discard_or_combine_software_choices(self):
        # Check OEM tab does not discard or combine software choices.
        try:
            ui = runpy.run_path(str(MODULE / "bundle_manager.py"), run_name="bundle_test")
        except (ImportError, ValueError) as error:
            self.skipTest(f"GTK bindings unavailable: {error}")
        bundles = ui["parse_catalog"]([
            "@Desktop|Tools|tools|Tools", "native:widget|Widget|missing",
            "@Setup|OEM configuration|setup|Settings",
            "setup:OEM:_First|One|action", "setup:OEM:_Second|Two|action",
        ])
        model = ui["Selection"](bundles)
        model.toggle(bundles[0].apps)
        self.assertEqual(len(model.filtered("")), 1)
        model.oem = True
        self.assertEqual(model.filtered("")[0][0].name, "OEM configuration")

        for app in bundles[1].apps:
            model.toggle([app])
            self.assertEqual(model.plan(), [app])

        model.oem = False
        self.assertEqual(model.plan(), bundles[0].apps)
        model.remove = True
        self.assertFalse(model.filtered(""))


class WorkerTests(unittest.TestCase):
    def setUp(self):
        # Prepare an isolated catalog and package state.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "installed"
        self.state.touch()
        self.receipts = self.root / "completed-bundles.info"
        self.receipts.write_text("Other_bundle\n")
        self.events = self.root / "events"
        self.events.touch()
        # Even a regression in the worker cannot find the host package managers.

        for tool in ("bash", "python3", "mkdir", "mktemp", "mv", "rm", "flock", "cat", "awk", "sort", "grep", "sed"):
            (self.root / tool).symlink_to(shutil.which(tool))

        self.env = dict(PATH=str(self.root), HOME=str(self.root), STATE=str(self.state),
                        EVENTS=str(self.events), completed_bundles_list=str(self.receipts),
                        _SCRIPT_DIR=str(MODULE))
        self.prelude = r"""
source "$_SCRIPT_DIR/bundle-actions.sh"
apt-get() { echo UNEXPECTED >> "$EVENTS"; return 1; }
write_status() { :; }
write_warning() { :; }
write_information() { :; }
write_error() { echo "$*" >&2; }
bm::inventory() {
    local pkg
    [[ "$1" != "$BROKEN_STORE" ]] || return 1
    while read -r pkg; do
        if [[ $pkg == "$1:"* ]]; then bm_packages[$pkg]=1; fi
    done < "$STATE"
    return 0
}
add() {
    echo "add:$1" >> "$EVENTS"
    [[ $1 != "$FAIL" ]] || return 7
    [[ $1 == "$SILENT" ]] || echo "$1" >> "$STATE"
}
remove() {
    echo "remove:$1" >> "$EVENTS"
    grep -vxF "$1" "$STATE" > "$STATE.tmp" || :
    mv "$STATE.tmp" "$STATE"
}
software::is_native_package_installed() { grep -qxF "native:$1" "$STATE"; }
software::is_native_package_available() { return 0; }
software::add_native_package() { add "native:$1"; }
software::from_flathub.org() { add "flatpak:$1"; }
software::_flatpak_cmd() {
    [[ $* == "--system uninstall --app --noninteractive -y ${!#}" ]] || return 99
    remove "flatpak:${!#}"
}
software::from_snapcraft.io() {
    if [[ $2 == --remove ]]; then remove "snap:$1"; else add "snap:$1"; fi
}
dpkg() { [[ $1 == --remove ]] && remove "native:$2"; }
""" + library_function("software::check_native_package_dependency")

    def apply(self, *args, status=0, **env):
        # Submit the selected fixture operations to the worker.
        result = subprocess.run(["/bin/bash", "-c", self.prelude + '\nbm::apply "$@"', "test", *args],
                                capture_output=True, text=True, timeout=10, env={**self.env, **env})
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_zypper_retries_lock_without_interrupting_a_transaction(self):
        # Check zypper retries lock without interrupting a transaction.
        self.prelude += """
bm::platform() { echo suse; }
sleep() { :; }
busctl() {
    case ${!#} in
        GetTransactionList) echo "$TRANSACTIONS" ;;
        SuggestDaemonQuit) echo idle-release >> "$EVENTS" ;;
    esac
}
zypper() {
    if [[ $2 == --no-refresh ]]; then return 104; fi
    [[ $* == "--non-interactive install -y extension-manager" ]] || return 2
    echo attempt >> "$EVENTS"
    if [[ ! -e "$HOME/retried" ]]; then
        echo yes > "$HOME/retried"
        return "$CODE"
    fi
    add "native:extension-manager"
}
"""

        for transactions, code in (("ao 0", "7"), ("ao 1 /busy", "7"), ("ao 0", "104")):
            self.state.write_text("")
            self.events.write_text("")
            (self.root / "retried").unlink(missing_ok=True)
            self.apply("install", "native:extension-manager", CODE=code, TRANSACTIONS=transactions,
                       status=0 if code == "7" else 1)
            events = self.events.read_text()
            self.assertEqual(events.count("attempt"), 2 if code == "7" else 1)
            self.assertEqual("idle-release" in events, code == "7" and transactions == "ao 0")

    def test_suse_native_aliases_and_extension_verification(self):
        # Check SUSE native aliases and extension verification.
        self.prelude += """
bm::platform() { echo suse; }
zypper() {
    case "${!#}" in
        gtk3-metatheme-arc|gnome-extensions-app) [[ $LEAP ]] || echo "  | ${!#} | OK | package" ;;
    esac
}
bm::indicator_present() { [[ -s "$HOME/indicator" ]]; }
software::add_gnome_extensions() {
    [[ $1 == 615 ]] || return 1
    [[ $SILENT ]] || echo installed > "$HOME/indicator"
}
"""
        self.state.write_text("native:gnome-shell\n")

        for leap in ("", "yes"):
            result = subprocess.run(["bash", "-c", self.prelude + "\nbm::load list"],
                                    env={**self.env, "LEAP": leap}, check=True, text=True, capture_output=True)
            keys = {line.split("|")[0] for line in result.stdout.splitlines()}
            self.assertTrue({"native:unar", "native:extension-manager", "extension:615"} <= keys)
            self.assertFalse({"native:rar", "native:gnome-shell-extension-manager",
                              "native:arc-theme", "native:gnome-shell-extension-appindicator"} & keys)
            self.assertIn("native:gnome-extensions" if leap else "native:gnome-extensions-app", keys)
            self.assertEqual("native:gtk3-metatheme-arc" in keys, not leap)

        self.apply("install", "extension:615", SILENT="yes", status=1)
        self.apply("install", "extension:615")
        self.apply("remove", "extension:615", status=2)

    def test_new_recipe_drives_install_remove_and_custom_worker(self):
        # Check new recipe drives install remove and custom worker.
        module = self.root / "modules" / MODULE.name
        module.mkdir(parents=True)

        for name in ("bundle-actions.sh", "recipe_catalog.py"):
            shutil.copy(MODULE / name, module)

        path = self.root / "core" / RECIPES.name
        path.parent.mkdir()
        path.write_text(ART + PHOTOGRAPHY + """
recipe:_Tools:_Example () {
    # TITLE=Test vendor package
    # APP=vendor:example-app | Example
    [[ $1 == --product && $2 == example-app ]] || return 1
    add native:example-app
}
""")
        self.env["_SCRIPT_DIR"] = str(module)
        self.prelude += '\nsource "$_SCRIPT_DIR/../../core/_rtd_recipies.info"\n'
        gimp, darktable = "flatpak:org.gimp.GIMP", "flatpak:org.darktable.Darktable"
        self.apply("install", gimp, darktable, "vendor:example-app")
        self.assertIn("Media:_Photography", self.receipts.read_text())
        self.assertIn("Tools:_Example", self.receipts.read_text())
        self.assertNotIn("Media:_Digital_Art_and_Imaging", self.receipts.read_text())
        self.assertEqual(self.events.read_text().count("add:" + gimp), 1)
        self.apply("remove", darktable)
        self.assertNotIn("Media:_Photography", self.receipts.read_text())
        self.assertIn(gimp, self.state.read_text())
        self.assertIn("native:example-app", self.state.read_text())

    def test_selected_app_and_full_bundle_reconcile_exact_records(self):
        # Check selected app and full bundle reconcile exact records.
        one, two = "flatpak:org.cryptomator.Cryptomator", "flatpak:com.veracrypt.VeraCrypt"
        self.apply("install", one)
        self.assertEqual(self.state.read_text().splitlines(), [one])
        self.assertNotIn("SEC:_Secure_Storage", self.receipts.read_text())
        self.apply("install", one, two)
        self.assertEqual(self.events.read_text().splitlines(), ["add:" + one, "add:" + two])
        self.assertEqual(self.receipts.read_text().splitlines(), ["Other_bundle", "SEC:_Secure_Storage"])
        self.apply("remove", one)
        self.assertEqual(self.state.read_text().splitlines(), [two])
        self.assertEqual(self.receipts.read_text(), "Other_bundle\n")

    def test_install_dependency_and_remove_only_requested_package(self):
        # Check install dependency and remove only requested package.
        self.apply("install", "native:remmina-plugin-rdp")
        self.assertEqual(self.events.read_text().splitlines(), [
            "add:native:remmina", "add:native:remmina-plugin-rdp"])
        self.apply("remove", "native:remmina-plugin-rdp")
        self.assertEqual(self.state.read_text(), "native:remmina\n")

    def test_two_native_titles_share_one_verified_transaction(self):
        # Check two native titles share one verified transaction.
        self.prelude += """
software::add_native_package() {
    echo "batch:$*" >> "$EVENTS"
    for package in "$@"; do echo "native:$package" >> "$STATE"; done
}
"""
        result = self.apply("install", "native:htop", "native:btop")
        self.assertIn("RTD_OK native:htop", result)
        self.assertIn("RTD_OK native:btop", result)
        self.assertEqual(self.events.read_text().splitlines(), ["batch:htop btop"])

    def test_bundle_plan_uses_stable_id_and_ignores_already_installed(self):
        # Check bundle plan uses stable ID and ignores already installed.
        self.state.write_text("flatpak:org.cryptomator.Cryptomator\n")
        result = subprocess.run(["bash", "-c", self.prelude + "\nbm::plan_bundle SEC:_Secure_Storage"],
                                text=True, capture_output=True, check=True, env=self.env)
        self.assertEqual(result.stdout.strip(), "flatpak:com.veracrypt.VeraCrypt")
        self.assertEqual(self.events.read_text(), "")

    def test_selecting_a_flatpak_does_not_add_unselected_flatseal(self):
        # Check selecting a Flatpak does not add unselected Flatseal.
        self.prelude += "\n" + library_function("software::ensure_flatpak_package_managment")
        self.prelude += library_function("software::from_flathub.org")
        self.prelude += r"""
hash() { [[ $1 == flatpak ]]; }
system::log_item() { :; }
software::refresh_flatpak_desktop_registration() { :; }
software::_flatpak_cmd() {
    case $2 in
        remotes) echo flathub ;;
        info) grep -Fxq "flatpak:$3" "$STATE" ;;
        install) add "flatpak:${!#}" ;;
        *) return 99 ;;
    esac
}
"""
        self.apply("install", "flatpak:org.videolan.VLC")
        self.assertEqual(self.events.read_text(), "add:flatpak:org.videolan.VLC\n")
        self.apply("install", "flatpak:com.github.tchx84.Flatseal")
        self.assertIn("add:flatpak:com.github.tchx84.Flatseal", self.events.read_text())

    def test_removing_full_bundle_does_not_call_install_or_autoremove(self):
        # Check removing full bundle does not call install or autoremove.
        members = ["native:tilix", "snap:waveterm", "native:dialog", "native:byobu"]
        self.state.write_text("\n".join(members + ["native:unrelated"]) + "\n")
        self.receipts.write_text("ADM:_Advanced_Terminals\nOther_bundle\n")
        self.apply("remove", *members)
        self.assertEqual(self.state.read_text(), "native:unrelated\n")
        self.assertEqual(self.events.read_text().splitlines(), ["remove:" + key for key in members])
        self.assertEqual(self.receipts.read_text(), "Other_bundle\n")

    def test_failed_or_silent_store_never_marks_a_bundle_complete(self):
        # Check failed or silent store never marks a bundle complete.
        keys = ["snap:plexmediaserver", "flatpak:org.keepassxc.KeePassXC", "native:btop"]
        output = self.apply("install", *keys, FAIL=keys[1], SILENT=keys[0], status=1)
        self.assertIn("RTD_FAILED " + keys[0], output)
        self.assertIn("RTD_FAILED " + keys[1], output)
        self.assertIn("RTD_OK native:btop", output)
        self.assertEqual(self.receipts.read_text(), "Other_bundle\n")
        self.apply("install", *keys[:2])
        self.assertEqual(self.events.read_text().count("add:native:btop"), 1)
        self.assertIn("Media:_Streaming_Servers", self.receipts.read_text())
        self.apply("remove", keys[0])
        self.assertNotIn("Media:_Streaming_Servers", self.receipts.read_text())

    def test_validation_precedes_changes_and_config_is_never_uninstalled(self):
        # Check validation precedes changes and config is never uninstalled.

        for bad in ("snap:arbitrary", "native:--help", 'native:$(touch invalid)', "native:btop"):
            self.apply("install", "native:btop", bad, status=2)

        self.apply("remove", "setup:OEM:_Themes_and_Tweaks", status=2)
        self.apply("install", "native:btop", "setup:OEM:_Restricted_Fonts", status=2)
        self.apply("remove", "flatpak:org.videolan.VLC", BROKEN_STORE="flatpak", status=1)
        self.assertEqual(self.events.read_text(), "")
        self.assertEqual(self.receipts.read_text(), "Other_bundle\n")

    def test_single_vendor_requests_never_install_siblings(self):
        # Check single vendor requests never install siblings.
        self.prelude += "\n" + "\n".join(shell_function(RECIPES, name) for name in (
            "recipe:_Top_Curated_Games_for_Linux", "recipe:_CLOUD:_MEGA_Cloud_Storage",
            "recipe:_SEC:_Proton_Suite_of_Ecrypted_Services"))
        self.prelude += r"""
system::distribution_type() { echo debian; }
software::vendor_download_and_install() {
    case $1 in
      *ProtonAuthenticator.deb) add native:proton-authenticator ;;
      */megacmd-*.deb) add native:megacmd ;;
      *) echo UNEXPECTED >> "$EVENTS"; return 1 ;;
    esac
}
"""
        self.apply("install", "vendor:steam", "vendor:megacmd", "vendor:proton-authenticator")
        self.assertEqual(self.events.read_text().splitlines(), [
            "add:native:steam", "add:native:megacmd", "add:native:proton-authenticator"])


if __name__ == "__main__":
    unittest.main()
