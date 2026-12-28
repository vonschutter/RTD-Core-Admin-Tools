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


class CatalogTests(unittest.TestCase):
    def test_all_recipes_and_direct_store_apps_accounted_for(self):
        text = RECIPES.read_text()
        recipes = set(re.findall(r"^\s*recipe:_(\S+)\s*\(\)", text, re.M))
        members, names, ids = set(), set(), set()
        for line in (MODULE / "catalog.psv").read_text().splitlines():
            if line.startswith("#"):
                continue
            if line.startswith("@"):
                category, title, icon, description = line.split("|")
                self.assertNotIn(title, names)
                names.add(title)
                self.assertTrue(all((category, title, icon, description)))
                continue
            key, label, old, *_ = line.split("|")
            self.assertNotIn(key, ids)
            self.assertTrue(label)
            ids.add(key)
            members.update(old.split())
        self.assertEqual(members - {"-"}, recipes)
        for line in text.splitlines():
            for kind, package in re.findall(r'software::from_(flathub.org|snapcraft.io)\s+"?([.\w+-]+)',
                                            line.split("#")[0]):
                source = "flatpak" if kind == "flathub.org" else "snap"
                if package == "com.github.Eloston.UngoogledChromium":
                    package = "io.github.ungoogled_software.ungoogled_chromium"
                self.assertIn(f"{source}:{package}", ids)

    def test_bundle_individual_search_and_mode_selection(self):
        try:
            ui = runpy.run_path(str(MODULE / "bundle_manager.py"), run_name="bundle_test")
        except (ImportError, ValueError) as error:
            self.skipTest(f"GTK bindings unavailable: {error}")
        bundles = ui["parse_catalog"]([
            "@Media|Playback|sound|Watch videos", "flatpak:org.videolan.VLC|VLC|installed",
            "snap:one|One|missing", "native:two|Two|missing", "snap:unknown|Unknown|unknown",
            "@Work|Notes|note|Write text", "native:notes|Notes|missing",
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


class WorkerTests(unittest.TestCase):
    def setUp(self):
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
        for tool in ("mkdir", "mktemp", "mv", "rm", "flock", "cat", "awk", "sort", "grep", "sed"):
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
        result = subprocess.run(["/bin/bash", "-c", self.prelude + '\nbm::apply "$@"', "test", *args],
                                capture_output=True, text=True, timeout=10, env={**self.env, **env})
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_selected_app_and_full_bundle_reconcile_exact_records(self):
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
        self.apply("install", "native:remmina-plugin-rdp")
        self.assertEqual(self.events.read_text().splitlines(), [
            "add:native:remmina", "add:native:remmina-plugin-rdp"])
        self.apply("remove", "native:remmina-plugin-rdp")
        self.assertEqual(self.state.read_text(), "native:remmina\n")

    def test_selecting_a_flatpak_does_not_add_unselected_flatseal(self):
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
        members = ["native:tilix", "snap:waveterm", "native:dialog", "native:byobu"]
        self.state.write_text("\n".join(members + ["native:unrelated"]) + "\n")
        self.receipts.write_text("ADM:_Advanced_Terminals\nOther_bundle\n")
        self.apply("remove", *members)
        self.assertEqual(self.state.read_text(), "native:unrelated\n")
        self.assertEqual(self.events.read_text().splitlines(), ["remove:" + key for key in members])
        self.assertEqual(self.receipts.read_text(), "Other_bundle\n")

    def test_failed_or_silent_store_never_marks_a_bundle_complete(self):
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
        for bad in ("snap:arbitrary", "native:--help", 'native:$(touch invalid)', "native:btop"):
            self.apply("install", "native:btop", bad, status=2)
        self.apply("remove", "setup:OEM:_Themes_and_Tweaks", status=2)
        self.apply("install", "native:btop", "setup:OEM:_Restricted_Fonts", status=2)
        self.apply("remove", "flatpak:org.videolan.VLC", BROKEN_STORE="flatpak", status=1)
        self.assertEqual(self.events.read_text(), "")
        self.assertEqual(self.receipts.read_text(), "Other_bundle\n")

    def test_single_vendor_requests_never_install_siblings(self):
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
