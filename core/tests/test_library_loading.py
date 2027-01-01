#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_library_loading.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Check library startup, non-terminal output and dependency loading.
#:: Value:        Catch regressions in standalone and noninteractive library startup before
#::               deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_library_loading.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Check library startup, non-terminal output and dependency loading.

Run python3 -B -m unittest discover -s core/tests -p test_library_loading.py.
Requires Python 3 and Bash; temporary fixtures avoid network, elevation and
host configuration changes. Unattended verification must not need a terminal.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from test_workflow_routes import shell_function


CORE = Path(__file__).resolve().parents[1]


class LibraryFixture:
    def setUp(self):
        # Stage library dependencies under a temporary root.
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.core = self.root / 'checkout with spaces/core'
        self.core.mkdir(parents=True)
        self.library = self.core / '_rtd_library'
        shutil.copyfile(CORE / '_rtd_library', self.library)
        self.version = re.search(r'_RTD_LIBRARY_SELF_VERSION="([^"]+)"',
                                 self.library.read_text()).group(1)
        (self.core / '_branding.info').write_text('BRANDING="Fixture branding"\n')
        (self.core / '_locations.info').write_text(': "${_TLA:=RTD}"\n')
        (self.core / '_rtd_recipies.info').write_text('recipe:_Fixture() { :; }\n')
        (self.root / 'home').mkdir()
        (self.root / 'log').touch()
        self.env = {
            **os.environ, 'HOME': str(self.root / 'home'), 'TMPDIR': str(self.root),
            'XDG_CACHE_HOME': str(self.root / 'cache'), '_LOGFILE': str(self.root / 'log'),
            '_OEM_DIR': str(self.root / 'installed'), 'LIBRARY': str(self.library),
            'EVENTS': str(self.root / 'events'), 'SUDO_USER': '',
        }

        for name in ('RTDFUNCTIONS', 'RTD_VERSION', '_RTD_LIBRARY_READY',
                     '_branding_info', '_locations_info', '_rtd_recipies_info'):
            self.env.pop(name, None)

    def run_shell(self, script, *, env=None, args=(), cwd=None, timeout=10):
        # Execute Bash with fixture paths and capture both output streams.
        return subprocess.run(
            ['bash', '--noprofile', '--norc', '-c', '''
curl() { echo unexpected-curl >> "$EVENTS"; return 97; }
wget() { echo unexpected-wget >> "$EVENTS"; return 97; }
hostnamectl() { :; }
''' + script, 'loading-test', *args],
            text=True, capture_output=True, timeout=timeout, cwd=cwd or self.root,
            env={**self.env, **(env or {})},
        )


class LibraryLoadingTests(LibraryFixture, unittest.TestCase):
    def test_setup_verification_never_probes_a_missing_terminal(self):
        # Check setup verification never probes a missing terminal.

        for term in ('', 'dumb', 'xterm'):
            with self.subTest(term=term):
                result = self.run_shell('''
tput() { echo unexpected-tput >&2; return 1; }
source "$LIBRARY" "" >/dev/null || exit 99
library::is_ready "" oem::register_all_tools || exit 98
write_host --cyan "Theme Studio"
write_host "Plain text"
''', env={'TERM': term})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, '')
                self.assertEqual([line.strip() for line in result.stdout.splitlines()],
                                 ['Theme Studio', 'Plain text'])

    def test_terminal_widgets_clear_on_both_sides_without_changing_results(self):
        # Check terminal widgets clear on both sides without changing results.

        for name in ('dialog', 'whiptail'):
            widget = self.root / name
            widget.write_text('''#!/bin/bash
echo "widget:$*" >> "$EVENTS"
printf 'selected value' >&2
exit "$STATUS"
''')
            widget.chmod(0o755)

        for backend in ('dialog', 'whiptail --fb', str(self.root / 'dialog') + ' --colors'):

            for status in (0, 1, 255):
                with self.subTest(backend=backend, status=status):
                    result = self.run_shell('''
source "$LIBRARY" "" >/dev/null || exit 99
set -e
dialog::clear_screen() { echo clear >> "$EVENTS"; }
: > "$EVENTS"
dialog::configured --menu "Choose one" 3>&1 1>&2 2>&3
''', env={'PATH': str(self.root) + os.pathsep + os.environ['PATH'],
          'RTD_GUI': backend, 'STATUS': str(status)})
                    self.assertEqual(result.returncode, status, result.stderr)
                    self.assertEqual(result.stdout, 'selected value')
                    self.assertEqual(result.stderr, '')
                    flags = backend.partition(' ')[2]
                    self.assertEqual((self.root / 'events').read_text().splitlines(),
                                     ['clear', 'widget:' + (flags + ' --menu Choose one').lstrip(), 'clear'])

    def test_library_loads_configuration_beside_it_from_an_unrelated_directory(self):
        # Check library loads configuration beside it from an unrelated directory.
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
library::is_ready || exit 98
[[ "$BRANDING" == 'Fixture branding' ]] || exit 99
declare -F recipe:_Fixture
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / 'events').exists())

    def test_current_repository_configuration_loads_without_network_or_system_changes(self):
        # Check current repository configuration loads without network or system changes.

        for name in ('_branding.info', '_locations.info', '_rtd_recipies.info'):
            shutil.copyfile(CORE / name, self.core / name)

        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
library::is_ready || exit 98
declare -F recipe:_Media:_Streaming_Servers
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / 'events').exists())

    def test_explicit_configuration_paths_override_lookup_locations(self):
        # Check explicit configuration paths override lookup locations.
        branding = self.root / 'custom branding.info'
        branding.write_text('BRANDING="Explicit branding"\n')
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
library::is_ready || exit 98
[[ "$BRANDING" == 'Explicit branding' ]]
''', env={'_branding_info': str(branding)})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_full_downloaded_library_initializes_and_help_survives_cleanup(self):
        # Check full downloaded library initializes and help survives cleanup.

        for name in ('_branding.info', '_locations.info', '_rtd_recipies.info'):
            shutil.copyfile(self.core / name, self.root / name)

        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
unset RTDFUNCTIONS RTD_VERSION _RTD_LIBRARY_READY
dependency::find_local() { return 1; }
curl() { cp -- "$LIBRARY" "${@: -1}"; }
dependency::file _rtd_library 2.63 || exit $?
library::is_ready 2.63 library::function_documentation || exit 98
[[ ! -f "$_RTD_LIBRARY_SOURCE" ]] || exit 99
library::function_documentation dependency::file
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Load a local dependency or download a missing one', result.stdout)
        self.assertEqual(list(self.root.glob('_rtd_library.*')), [])

    def test_minimum_version_and_capabilities_are_checked_after_download(self):
        # Check minimum version and capabilities are checked after download.

        for payload in (
            'RTD_VERSION=1.0; RTDFUNCTIONS=1.0; _RTD_LIBRARY_READY=1',
            'RTD_VERSION=9.0; RTDFUNCTIONS=9.0; _RTD_LIBRARY_READY=1; unset -f software::check_native_package_dependency',
        ):
            with self.subTest(payload=payload):
                result = self.run_shell('''
source "$LIBRARY" "" || exit $?
unset _RTD_LIBRARY_READY
dependency::find_local() { return 1; }
curl() { printf '%s\n' "$PAYLOAD" > "${@: -1}"; }
dependency::file _rtd_library 2.0
''', env={'PAYLOAD': payload})
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(list(self.root.glob('_rtd_library.*')), [])

    def test_local_source_failure_is_not_replaced_by_a_download(self):
        # Check local source failure is not replaced by a download.
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
printf 'return 37\n' > broken.info
dependency::file broken.info
''')
        self.assertEqual(result.returncode, 37, result.stderr)
        self.assertFalse((self.root / 'events').exists())

    def test_search_local_preserves_source_status_and_shell_state(self):
        # Check search local preserves source status and shell state.
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
printf 'LOADED_VALUE="value with spaces"\nreturn 37\n' > state.info
dependency::search_local state.info
rc=$?
[[ "$LOADED_VALUE" == 'value with spaces' ]] || exit 99
exit "$rc"
''')
        self.assertEqual(result.returncode, 37, result.stderr)

    def test_invalid_syntax_is_rejected_before_partial_code_runs(self):
        # Check invalid syntax is rejected before partial code runs.
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
printf 'echo EXECUTED > "$EVENTS"\nif then\n' > invalid.info
dependency::file invalid.info
''')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'events').exists())

    def test_failed_configuration_does_not_mark_library_loaded_and_can_be_retried(self):
        # Check failed configuration does not mark library loaded and can be retried.
        (self.core / '_locations.info').write_text('return 37\n')
        result = self.run_shell('''
if source "$LIBRARY" ""; then exit 99; else rc=$?; fi
[[ "$rc" == 37 && -z "${RTDFUNCTIONS:-}" && -z "${_RTD_LIBRARY_READY:-}" ]] || exit 98
printf ':\n' > "${LIBRARY%/*}/_locations.info"
source "$LIBRARY" "" || exit $?
library::is_ready
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / 'events').exists())

    def test_required_configuration_download_failure_prevents_ready_state(self):
        # Check required configuration download failure prevents ready state.
        result = self.run_shell('''
_rtd_recipies_info=missing-rtd-test-recipes.info
if source "$LIBRARY" ""; then exit 99; fi
[[ -z "${RTDFUNCTIONS:-}" && -z "${_RTD_LIBRARY_READY:-}" ]]
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / 'events').read_text().splitlines(), ['unexpected-curl'])
        self.assertEqual(list(self.root.glob('missing-rtd-test-recipes.info.*')), [])

    def test_downloaded_source_status_is_preserved_and_tempfile_removed(self):
        # Check downloaded source status is preserved and tempfile removed.

        for status in (0, 37):
            with self.subTest(status=status):
                result = self.run_shell('''
source "$LIBRARY" "" || exit $?
curl() { printf 'REMOTE_VALUE=loaded\nreturn %s\n' "$REMOTE_STATUS" > "${@: -1}"; }
dependency::file remote.info
rc=$?
[[ "$REMOTE_VALUE" == loaded ]] || exit 99
exit "$rc"
''', env={'REMOTE_STATUS': str(status)})
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertEqual(list(self.root.glob('remote.info.*')), [])

    def test_failed_download_and_failed_mktemp_do_not_source_or_leave_files(self):
        # Check failed download and failed mktemp do not source or leave files.

        for failure in ('download', 'mktemp'):
            with self.subTest(failure=failure):
                result = self.run_shell('''
source "$LIBRARY" "" || exit $?
curl() { printf 'echo EXECUTED >> "$EVENTS"\n' > "${@: -1}"; return 23; }
if [[ "$FAILURE" == mktemp ]]; then mktemp() { return 24; }; fi
dependency::file remote.info
''', env={'FAILURE': failure})
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(list(self.root.glob('remote.info.*')), [])
                self.assertFalse((self.root / 'events').exists())

    def test_library_minimum_version_is_enforced_after_loading(self):
        # Check library minimum version is enforced after loading.
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
dependency::file _rtd_library 999.0
''')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'events').exists())

    def test_ready_library_is_reused_and_missing_capabilities_trigger_reload(self):
        # Check ready library is reused and missing capabilities trigger reload.
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
rm "${LIBRARY%/*}/_rtd_recipies.info"
source "$LIBRARY" "" || exit $?
library::is_ready 2.0 || exit 98
printf 'recipe:_Fixture() { :; }\n' > "${LIBRARY%/*}/_rtd_recipies.info"
unset -f software::check_native_package_dependency
source "$LIBRARY" "" || exit $?
library::is_ready
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / 'events').exists())

    def test_stale_exported_version_does_not_skip_initialization(self):
        # Check stale exported version does not skip initialization.
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
library::is_ready && declare -F recipe:_Fixture
''', env={'RTDFUNCTIONS': self.version, 'RTD_VERSION': self.version, '_RTD_LIBRARY_READY': '1'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('recipe:_Fixture', result.stdout)

    def test_sourcing_preserves_caller_main_and_does_not_dispatch_inherited_arguments(self):
        # Check sourcing preserves caller main and does not dispatch inherited arguments.

        for args in (('--help',), ('--clean',), ('path with spaces', '*', '')):
            with self.subTest(args=args):
                result = self.run_shell('''
main() { printf 'caller:<%s>\n' "$@"; }
_CALLER_SETTING=keep
clear() { echo unexpected-clear >> "$EVENTS"; }
source "$LIBRARY" || exit $?
[[ "$_CALLER_SETTING" == keep ]] || exit 98
main "$@"
''', args=args)
                self.assertEqual(result.returncode, 0, result.stderr)

                for arg in args:
                    self.assertIn(f'caller:<{arg}>', result.stdout)

                self.assertNotIn('Unknown option', result.stdout)
                self.assertFalse((self.root / 'events').exists())

    def test_loading_inside_a_bootstrap_function_retains_global_dependencies(self):
        # Check loading inside a bootstrap function retains global dependencies.
        result = self.run_shell('''
load() { source "$LIBRARY" ""; }
load || exit $?
[[ ${#_OEM_dependencies[@]} == 3 ]] || exit 98
library::is_ready
''')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_all_shipped_module_bootstrap_functions_can_load_the_library(self):
        # Check all shipped module bootstrap functions can load the library.
        modules = CORE.parent / 'modules'
        tested = []

        for path in sorted(modules.rglob('*')):
            if not path.is_file():
                continue
            try:
                source = path.read_text()
            except (OSError, UnicodeError):
                continue
            if '\nrtd::bootstrap_library() {' not in source:
                continue
            with self.subTest(entrypoint=str(path.relative_to(modules))):
                script = self.core.parent / 'modules' / path.parent.name / path.name
                script.parent.mkdir(parents=True, exist_ok=True)
                script.write_text(shell_function(path, 'rtd::bootstrap_library'))
                result = self.run_shell('''
main() { echo CALLER-MAIN; }
source "$BOOTSTRAP"
rtd::bootstrap_library _rtd_library || exit $?
library::is_ready || exit 98
[[ ${#_OEM_dependencies[@]} == 3 ]] || exit 99
main
''', env={'BOOTSTRAP': str(script), 'SCRIPT_DIR': str(script.parent),
          '_script_dir': str(script.parent)})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('CALLER-MAIN', result.stdout)
                self.assertFalse((self.root / 'events').exists())
            tested.append(path)

        expected = {path for path in modules.glob("*/*") if path.is_file()
                    and path.name.startswith("rtd-") and b"Generated from core/rtd-bootstrap-library.sh" in path.read_bytes()}
        self.assertTrue(expected)
        self.assertEqual(set(tested), expected)

    def test_oem_enable_guard_does_not_trust_a_stale_exported_version(self):
        # Check OEM enable guard does not trust a stale exported version.
        block = (CORE / 'rtd-oem-enable-config.sh').read_text().split(
            '# --- Load Core Library ---', 1
        )[1].split('# --- Script Settings & Global Variables for Library ---', 1)[0]
        result = self.run_shell(block + '\nlibrary::is_ready', env={
            'RTDFUNCTIONS': self.version, 'LIBRARY_PATH': str(self.library),
            'FAILLOG_PATH': str(self.root / 'failure.log'),
        })
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_module_loader_rejects_partially_loaded_local_and_remote_libraries(self):
        # Check module loader rejects partially loaded local and remote libraries.
        loader = shell_function(CORE.parent / 'modules/oem-system-update.mod/rtd-update-system',
                                'rtd::bootstrap_library')

        for local in (False, True):
            with self.subTest(local=local):
                module = self.root / 'theme-loader'
                module.mkdir(exist_ok=True)
                file = module / 'fixture-test-library'
                if local:
                    file.write_text('software::check_native_package_dependency() { :; }\nreturn 37\n')
                result = self.run_shell(loader + '''
curl() {
    printf 'software::check_native_package_dependency() { :; }\nreturn 37\n' > "${@: -1}"
}
rtd::bootstrap_library fixture-test-library
''', env={'SCRIPT_DIR': str(module)})
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse((self.root / 'events').exists())

    def test_direct_dispatch_preserves_argument_boundaries(self):
        # Check direct dispatch preserves argument boundaries.
        dispatch = self.library.read_text().split(
            '# If the library is asked to do something, evaluate the parameters...', 1
        )[1]
        script = self.root / 'dispatch'
        script.write_text('library::main() { printf "<%s>\\n" "$@"; }\n' + dispatch)
        result = subprocess.run(['bash', str(script), 'one item', '*', ''],
                                capture_output=True, text=True, timeout=5, cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ['<one item>', '<*>', '<>'])

    def test_explicit_cleanup_preserves_caller_settings_and_allows_reload(self):
        # Check explicit cleanup preserves caller settings and allows reload.
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
_CALLER_SETTING=keep
__APPLICATION_CACHE=keep
configured_dir="$_OEM_DIR"
library::main --clean || exit $?
[[ "$_CALLER_SETTING" == keep && "$__APPLICATION_CACHE" == keep && "$_OEM_DIR" == "$configured_dir" ]] || exit 98
[[ -z "${RTDFUNCTIONS:-}" && -z "${_RTD_LIBRARY_READY:-}" ]] || exit 99
source "$LIBRARY" "" || exit $?
library::is_ready
''')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_selfcheck_checks_library_and_propagates_checker_failure(self):
        # Check selfcheck checks library and propagates checker failure.

        for status in (0, 23):
            with self.subTest(status=status):
                result = self.run_shell('''
source "$LIBRARY" "" || exit $?
dependency::command_exists() { return 0; }
shellcheck() {
    [[ "${@: -1}" == "$LIBRARY" ]] || return 98
    return "$CHECK_STATUS"
}
library::main --selfcheck
''', env={'CHECK_STATUS': str(status)})
                self.assertEqual(result.returncode, status, result.stderr)


if __name__ == '__main__':
    unittest.main()
