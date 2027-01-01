#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_software_catalog.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Contract tests for the RTD software catalog. No network or real installs.
#:: Value:        Catch regressions in software catalog before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_software_catalog.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Contract tests for the RTD software catalog. No network or real installs.

Run python3 -m unittest discover -s core/tests -p test_software_catalog.py
with Bash, Python 3 and PyYAML as an ordinary user. Test both compiler outputs, consumers without PyYAML, old Bash entry points
and per-platform menu mappings. Native manager calls in execution tests are
substituted before the first request. Installation receipts stay in fixtures.
"""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest

from test_library_loading import LibraryFixture

CORE = Path(__file__).resolve().parents[1]
SOFTWARE = CORE / "software"
MODULE = CORE.parent / "modules/oem-bundle-manager.mod"
READER = runpy.run_path(str(MODULE / "recipe_catalog.py"))


class CatalogBuildTests(unittest.TestCase):
    def setUp(self):
        # Stage a private software catalog.
        self.compiler = runpy.run_path(str(SOFTWARE / "build.py"))

    def test_headless_cli_json_and_no_mutation_for_plans(self):
        # Check headless CLI JSON and no mutation for plans.

        for command, field in ((["list"], "ids"), (["bundles"], "ids"),
                               (["resolve", "archive-reader"], "packages"),
                               (["plan", "gtk3-python"], "packages")):
            with self.subTest(command=command):
                result = subprocess.run([MODULE / "rtd-software", *command, "--json"],
                                        capture_output=True, text=True, check=True)
                payload = json.loads(result.stdout)
                self.assertFalse(payload["changed"])
                self.assertIn(field, payload)

        error = subprocess.run([MODULE / "rtd-software", "resolve", "$(id)", "--json"],
                               capture_output=True, text=True)
        self.assertNotEqual(error.returncode, 0)
        self.assertTrue(json.loads(error.stdout)["failed"])

    def test_release_outputs_are_exact_and_readable_without_yaml(self):
        # Check release outputs are exact and readable without YAML.

        for path, content in self.compiler["build"]().items():
            self.assertEqual(path.read_bytes(), content.encode(), "Run core/software/build.py")

        result = subprocess.run(["python3", "-ISB", MODULE / "recipe_catalog.py",
                                 CORE / "_rtd_recipies.info", "apt"], text=True, capture_output=True, check=True)
        self.assertIn("native:qemu-system-x86|", result.stdout)

    def test_reject_ambiguous_malformed_or_executable_data(self):
        # Reject ambiguous, malformed or executable catalog entries.
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "software"
            shutil.copytree(SOFTWARE, folder)
            recipe = folder / "recipes.yaml"
            original = recipe.read_text()

            for before, after in (
                ("version: 1", "version: 1\nversion: 1"),
                ("default: true", "default: 'yes'"),
                ("flatpak:com.brave.Browser", "flatpak:$(id)"),
                ("          extra: true", "          execute: true"),
                ("handler: true", "handler: false"),
                ("default: true", "default: !!python/object/apply:os.system ['false']"),
            ):
                with self.subTest(after=after):
                    self.assertIn(before, original)
                    recipe.write_text(original.replace(before, after, 1))
                    with self.assertRaises((ValueError, self.compiler["yaml"].YAMLError)):
                        self.compiler["build"](folder)

    def test_yaml_drives_both_consumers_and_detects_stale_sources(self):
        # Check YAML drives both consumers and detects stale sources.
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            folder = root / "software"
            shutil.copytree(SOFTWARE, folder)
            source = folder / "recipes.yaml"
            original = source.read_text()
            source.write_text(original + """
  Lab:_Test:
    default: true
    groups:
    - title: Lab
      category: Testing
      apps:
        native:archive-reader: Read archives
        flatpak:org.example.Optional:
          name: Optional
          extra: true
""")

            for path, content in self.compiler["build"](folder).items():
                path.write_text(content)

            info = root / "_rtd_recipies.info"
            menu = list(READER["catalog"](info, "apt"))
            self.assertIn("native:libarchive-tools|Read archives|Lab:_Test|", menu)
            self.assertIn("flatpak:org.example.Optional|Optional|-|", menu)
            script = info.read_text().split("recipe:_Lab:_Test () {", 1)[1]
            self.assertIn("# DEFAULT=TRUE", script)
            self.assertIn("software::add_native_package archive-reader", script)
            self.assertNotIn("org.example.Optional", script)
            source.write_text(original)
            with self.assertRaisesRegex(ValueError, "changed"):
                list(READER["catalog"](info))


class ResolverTests(LibraryFixture, unittest.TestCase):
    def setUp(self):
        # Prepare a disposable package resolver environment.
        super().setUp()
        shutil.copyfile(CORE / "_rtd_recipies.info", self.core / "_rtd_recipies.info")

    def shell(self, body, *args):
        # Run a catalog lookup and capture its output.
        result = self.run_shell(r'''
source "$LIBRARY" "" >/dev/null || exit 99
sudo() { echo "unexpected sudo" >>"$EVENTS"; return 99; }
security::ensure_admin() { :; }
dependency::os_linux() { :; }
system::log_item() { :; }
write_status() { :; }
write_warning() { echo "$*" >&2; }
write_information() { :; }
write_error() { echo "$*" >&2; }
''' + body, args=args)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertFalse((self.root / "events").exists())
        return result.stdout.splitlines()

    def test_all_bash_and_python_providers_agree(self):
        # Compare the Bash resolver with the Python catalog for every provider.
        data = READER["read_catalog"](CORE / "_rtd_recipies.info")

        for family, distro, version in (("apt", "debian", "13"), ("apt", "ubuntu", "26.04"),
                                        ("dnf", "fedora", "45"), ("suse", "opensuse-tumbleweed", ""),
                                        ("suse", "opensuse-leap", "16.0"), ("suse", "sles", "15")):
            with self.subTest(distro=distro):
                selectors = list(READER["selectors"](family, {"ID": distro, "VERSION_ID": version}, "x86_64"))
                names, expected = [], []

                for cap, spec in data["capabilities"].items():
                    value = next((spec["providers"][s] for s in selectors if s in spec["providers"]), None)
                    if value:
                        names.append(cap)
                        expected.extend(value if isinstance(value, list) else [value])

                actual = self.shell('software::_target() { _rtd_selectors=(' + ' '.join(selectors) +
                                    '); }\nsoftware::resolve_package "$@"', *names)
                self.assertEqual(actual, list(dict.fromkeys(expected)))

    def test_unicode_console_font_is_recognized_without_installing(self):
        # Check unicode console font is recognized without installing.

        for suffix in (".psf", ".psfu", ".psfu.gz"):
            with self.subTest(suffix=suffix):
                sample = self.root / ("ter-v24n" + suffix)
                sample.write_bytes(b"fixture")
                output = self.shell('term::configure_tty_console_font --font "$1" --dry-run', str(sample))
                self.assertIn("font_id=ter-v24n", output)

    def test_downloaded_recipe_defaults_survive_ephemeral_source(self):
        # Check downloaded recipe defaults survive ephemeral source.
        actual = self.shell(r'''
completed_bundles_list="$HOME/empty"
software::list_bundles --zformat-installable | awk '/^true$/{getline; print $1}' >"$HOME/defaults"
available_bundles_list="$HOME/already-removed.info"
software::list_bundles --zformat-installable | awk '/^true$/{getline; print $1}' | cmp - "$HOME/defaults" || exit 1
grep -Fxq 'ADM:_Base_CLI' "$HOME/defaults" || exit 1
wc -l < "$HOME/defaults"
''')
        self.assertGreater(int(actual[0]), 0)

    def test_old_callers_and_offline_command_discovery(self):
        # Check old callers and offline command discovery.
        actual = self.shell(r'''
software::_target() { _rtd_selectors=(dnf default); }
software::determine_package_name_from_cmd glib-compile-resources
system::package_candidates_for_command 7z
software::resolve_package netcat libarchive-tools @virtualization pattern:kvm_server 'python3dist(secretstorage)'
''')
        self.assertEqual(actual, ['glib2-devel', '7zip', 'p7zip', 'p7zip-plugins', 'nmap-ncat',
                                  'bsdtar', '@virtualization', 'pattern:kvm_server', 'python3dist(secretstorage)'])

    def test_probes_use_capability_not_manager_exit_code(self):
        # Check probes use capability not manager exit code.
        self.assertEqual(self.shell(r'''
software::_target() { _rtd_selectors=(apt default); }
software::is_native_package_installed() { return 1; }
software::_probe() { [[ -f "$HOME/$1" ]]; }
software::add_native_package() { echo "requested:$*"; }
software::ensure_capability archive-reader && exit 91
touch "$HOME/command:bsdtar"
software::ensure_capability archive-reader || exit 92
software::plan_install archive-reader gtk3-python gtk3-python
'''), ['requested:libarchive-tools', 'python3-gi', 'gir1.2-gtk-3.0'])

    def test_real_native_batch_with_mock_manager(self):
        # Check real native batch with mock manager.
        actual = self.shell(r'''
software::_target() { _rtd_selectors=(apt default); }
system::distribution_type() { echo debian; }
apt-get() { return 99; }
software::is_native_package_installed() { [[ -e "$HOME/$1" ]]; }
software::is_native_package_available() { return 0; }
sudo() {
    echo "$*"
    shift 3
    for p in "$@"; do touch "$HOME/$p"; done
}
software::check_native_package_dependency gtk3-python archive-reader archive-reader || exit 2
software::check_native_package_dependency gtk3-python archive-reader || exit 3
''')
        self.assertEqual(actual, ["apt-get -y install python3-gi gir1.2-gtk-3.0 libarchive-tools"])

    def test_store_fallback_requires_explicit_choice_and_verification(self):
        # Check store fallback requires explicit choice and verification.
        actual = self.shell(r'''
software::_target() { _rtd_selectors=(dnf default); }
software::_probe() { return 1; }
software::is_native_package_installed() { return 1; }
software::add_native_package() { :; }
software::from_flathub.org() { echo "flatpak:$1"; touch "$HOME/installed"; }
flatpak() { [[ -f $HOME/installed ]]; }
software::ensure_capability extension-manager && exit 1
software::ensure_capability --allow-store extension-manager || exit 2
software::ensure_capability extension-manager
''')
        self.assertEqual(actual, ['flatpak:com.mattjakeman.ExtensionManager'])

    def test_invalid_requests_never_reach_a_manager(self):
        # Check invalid requests never reach a manager.
        self.shell(r'''
for name in --unsafe '$(touch bad)' 'a;b' 'a b' '../bad'; do
    if software::resolve_package "$name" >/dev/null 2>&1; then exit 90; fi
done
[[ ! -e bad ]]
''')

    def test_physical_lookups_and_nonrecursive_aliases(self):
        # Check physical lookups and nonrecursive aliases.
        actual = self.shell(r'''
system::distribution_type() { echo debian; }
software::_target() { _rtd_selectors=(apt default); }
dpkg-query() { echo "$*" >>"$HOME/called"; echo "install ok installed"; }
apt-cache() { echo "$*" >>"$HOME/called"; echo "Candidate: 1"; }
software::is_native_package_installed gtk3-python || exit 1
software::is_native_package_available archive-reader || exit 2
cat "$HOME/called"
''')
        self.assertEqual([line.split()[-1] for line in actual], ["python3-gi", "gir1.2-gtk-3.0", "libarchive-tools"])


if __name__ == "__main__":
    unittest.main()
