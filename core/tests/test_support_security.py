#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_support_security.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Private host fixtures: never change the real firewall, SSH, packages or timers.
#:: Value:        Catch regressions in support security before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_support_security.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Private host fixtures: never change the real firewall, SSH, packages or timers."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

CORE = Path(__file__).resolve().parents[1]
SCRIPT = CORE.parent / 'modules/simple-support-tool.mod/rtd-simple-support-tool'
SPEC = importlib.util.spec_from_file_location('security', SCRIPT.parent / 'rtd_support_security.py')
security = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(security)


class SecurityTests(unittest.TestCase):
    def setUp(self):
        # Isolate the worker’s filesystem and command environment.
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = io.StringIO()
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(contextlib.redirect_stdout(self.out))
        self.stack.enter_context(patch.multiple(security, STATE=self.root / 'state', UNITS=self.root,
                                                SSH_POLICY=self.root / '00-test.conf'))
        self.calls = []
        self.failure = None
        self.marker = ''
        self.stack.enter_context(patch.object(security, 'run', self.host))
        self.stack.enter_context(patch.object(security.shutil, 'which', lambda cmd: cmd in ('ufw', 'apt-get', 'sshd')))

    def host(self, *args, **kwargs):
        # Simulate host utilities without modifying security policy.
        self.calls.append(args)
        if args[:2] == self.failure:
            return 1, '', 'test failure'
        if args[:2] == ('systemctl', 'show'):
            return 0, 'not-found', ''
        if args[:2] == ('sshd', '-T'):
            root = 'no' if security.policy_path('root').exists() else 'yes'
            return 0, f'permitrootlogin {root}\npubkeyauthentication yes\nmaxauthtries 6\npasswordauthentication yes', ''
        if args[:2] == ('ufw', 'prepend'):
            self.marker = args[-1]
        if args[:2] == ('ufw', '--force'):
            self.marker = ''
        if args[0] == 'ufw':
            return 0, 'Status: active\n' + self.marker, ''
        if args[0] == 'apt-get':
            return 0, 'Inst other (test)\nInst private-pkg (Debian-Security:12/stable-security)', ''
        if args[0] == 'journalctl':
            return 0, 'Failed password for private_user from 192.0.2.1', ''
        return 0, '', ''

    def test_sanitized_exports_and_read_only_overview(self):
        # Check sanitized exports and read only overview.
        security.main('overview')
        self.assertIn('RTD SECURITY OVERVIEW', self.out.getvalue())
        self.assertFalse(security.STATE.exists())
        self.assertIn('1 matching cached entries', self.out.getvalue())
        self.assertIn('1 failure log entries', self.out.getvalue())

        for fmt in ('json', 'txt', 'html'):
            security.main('export', fmt, 'public')
            file, = (security.STATE / 'reports').glob('*.' + fmt)
            self.assertEqual(file.stat().st_mode & 0o777, 0o600)
            text = file.read_text()

            for sensitive in ('private_user', '192.0.2.1', 'private-pkg'):
                self.assertNotIn(sensitive, text)

            self.assertIn('ATTENTION', text)

        self.assertTrue(all('-s' in c for c in self.calls if c[0] == 'apt-get'))
        self.assertTrue(all(c[1] == 'is-active' for c in self.calls if c[0] == 'systemctl'))

    def test_missing_and_failed_checks_do_not_pass(self):
        # Check missing and failed checks do not pass.
        self.failure = ('apt-get', '-s')
        report = security.assess('custom:patches,av')
        self.assertEqual({row['key'] for row in report['findings']}, {'patches', 'av'})
        self.assertEqual(report['findings'][0]['status'], 'UNKNOWN')
        self.assertIn('MISSING', {row['status'] for row in report['findings']})
        with patch.object(security, 'run', return_value=(0, '', '')):
            report = security.assess()
            self.assertNotEqual(next(row['status'] for row in report['findings'] if row['key'] == 'patches'), 'OK')

    def test_vendor_advisory_commands_use_cache(self):
        # Check vendor advisory commands use cache.

        for manager, flag in [('dnf', '--cacheonly'), ('zypper', '--no-refresh')]:
            with patch.object(security.shutil, 'which', lambda name: name == manager):
                security.advisory()
                self.assertIn(flag, self.calls[-1])

    def test_support_end_uses_only_matching_local_release(self):
        # Check support end uses only matching local release.
        release = self.root / 'os-release'
        release.write_text('ID="debian"\nVERSION_CODENAME=fixture\n')
        self.assertIsNone(security.support_date(release, self.root))
        (self.root / 'debian.csv').write_text('series,eol\nother,2020-01-01\nfixture,2030-01-02\n')
        self.assertEqual(str(security.support_date(release, self.root)), '2030-01-02')

    def test_dashboard_links_to_every_findings_group_without_raw_logs(self):
        # Check dashboard links to every findings group without raw logs.
        security.main('dashboard')
        rows = [line.split('\t') for line in self.out.getvalue().splitlines()[1:]]
        self.assertTrue(all(len(row) == 3 for row in rows))
        self.assertEqual({row[0] for row in rows}, {'firewall', 'ssh', 'patches', 'av', 'bans',
                                                   'logs', 'hardening', 'disks', 'accounts', 'integrity'})
        self.assertNotIn('private_user', self.out.getvalue())

    def test_integrity_checks_content_permissions_added_removed_and_links(self):
        # Check integrity checks content permissions added removed and links.
        path = self.root / 'passwd'
        path.write_text('account information')
        path.chmod(0o644)
        link = self.root / 'group'
        link.symlink_to(path)
        old = security.baseline(self.root)
        self.assertNotIn('account information', json.dumps(old))
        path.chmod(0o600)
        self.assertEqual(list(security.changes(old, security.baseline(self.root))), ['Changed: ' + str(path)])
        link.unlink()
        (self.root / 'sudoers').touch()
        path.write_text('changed')
        diff = list(security.changes(old, security.baseline(self.root)))
        self.assertEqual([line.split(':')[0] for line in diff], ['Removed', 'Changed', 'Added'])

    def test_ssh_trial_arms_before_reload_and_rolls_back_after_disconnect(self):
        # Check SSH trial arms before reload and rolls back after disconnect.
        security.main('trial', 'root')
        token = self.out.getvalue().strip()
        self.assertRegex(token, '^undo-[a-f0-9]{16}$')
        self.assertIn('PermitRootLogin no', security.policy_path('root').read_text())
        timer = security.job_paths(token)[1]
        self.assertIn('Persistent=true', timer.read_text())
        self.assertLess(self.calls.index(('systemctl', 'is-active', timer.name)),
                        self.calls.index(('systemctl', 'reload', 'ssh.service')))
        security.main('job', token)
        self.assertFalse(security.policy_path('root').exists())
        self.assertFalse(timer.exists())
        self.assertEqual(self.calls.count(('systemctl', 'reload', 'ssh.service')), 2)
        with self.assertRaises(RuntimeError):
            security.main('finish', token, 'keep')

    def test_ssh_keep_and_rollback_refuse_overwrite(self):
        # Check SSH keep and rollback refuse overwrite.
        security.ssh_trial('root')
        token = self.out.getvalue().strip()
        security.finish(token, 'keep')
        self.assertTrue(security.policy_path('root').exists())
        self.assertFalse(security.job_paths(token)[1].exists())
        with self.assertRaises(RuntimeError):
            security.ssh_trial('root')
        self.assertIn('PermitRootLogin no', security.policy_path('root').read_text())

    def test_invalid_or_unarmed_ssh_trial_leaves_no_dropin(self):
        # Check invalid or unarmed SSH trial leaves no dropin.
        with self.assertRaises(RuntimeError):
            security.ssh_trial('tries')  # fixture does not honour the drop-in
        self.assertFalse(security.policy_path('tries').exists())
        self.failure = ('systemctl', 'enable')
        with self.assertRaises(RuntimeError):
            security.ssh_trial('root')
        self.assertFalse(security.policy_path('root').exists())
        self.assertFalse(list(self.root.glob('*.timer')))

    def test_ssh_trial_does_not_replace_mfa_or_edited_policy(self):
        # Check SSH trial does not replace mfa or edited policy.
        with patch.object(security, 'ssh_settings', return_value={
                'pubkeyauthentication': 'yes', 'authenticationmethods': 'publickey,keyboard-interactive'}):
            with self.assertRaises(RuntimeError):
                security.ssh_trial('keys')
        security.ssh_trial('root')
        path = security.policy_path('root')
        path.write_text('Administrator settings')
        with self.assertRaises(RuntimeError):
            security.finish(self.out.getvalue().strip(), 'undo')
        self.assertEqual(path.read_text(), 'Administrator settings')

    def test_temporary_ufw_rule_has_specific_undo(self):
        # Check temporary ufw rule has specific undo.
        security.main('grant', '192.0.2.5', '443', 'tcp', '15')
        timer, = self.root.glob('*.timer')
        command = next(c for c in self.calls if c[:2] == ('ufw', 'prepend'))
        self.assertIn('192.0.2.5', command)
        self.assertLess(self.calls.index(('systemctl', 'is-active', timer.name)), self.calls.index(command))
        security.main('job', timer.stem.removeprefix('rtd-security-'))
        self.assertIn(('ufw', '--force', 'delete', *command[2:]), self.calls)
        self.assertFalse(timer.exists())

    def test_firewalld_grant_is_runtime_only_and_scoped(self):
        # Check firewalld grant is runtime only and scoped.
        with patch.object(security, 'firewall', return_value=(['firewall-cmd'], '')), \
             patch.object(security, 'run', side_effect=[(0, 'public', ''), (1, '', ''), (0, '', ''), (0, '', '')]) as run:
            security.grant('2001:db8::1', '53', 'udp', '60')
            added = run.call_args_list[2].args
            self.assertIn('--timeout=60m', added)
            self.assertNotIn('--permanent', added)
            self.assertIn('family="ipv6"', added[2])

    def test_bad_arguments_and_unavailable_rollback_cannot_modify_firewall(self):
        # Check bad arguments and unavailable rollback cannot modify firewall.

        for source, port in [('0.0.0.0/0', '80'), ('bad', '22'), ('192.0.2.1', '0'),
                             ('192.0.2.1', '65536'), ('192.0.2.1', '80;echo')]:
            with self.assertRaises(ValueError):
                security.grant(source, port, 'tcp', '15')

        with self.assertRaises(ValueError):
            security.jail('--help', '192.0.2.1')
        with self.assertRaises(ValueError):
            security.jail('sshd', 'not-an-IP')
        self.assertFalse(self.calls)
        self.failure = ('systemctl', 'enable')
        with self.assertRaises(RuntimeError):
            security.grant('192.0.2.1', '22', 'tcp', '15')
        self.assertFalse(self.marker)

    def test_timer_does_not_replace_unmanaged_or_edited_units(self):
        # Check timer does not replace unmanaged or edited units.
        service, timer, worker = security.job_paths('check')
        service.write_text('administrator')
        with self.assertRaises(RuntimeError):
            security.schedule('check', 'daily')
        self.assertEqual(service.read_text(), 'administrator')
        service.unlink()
        security.schedule('check', 'weekly')
        self.assertIn('OnCalendar=weekly', timer.read_text())
        self.assertEqual(worker.read_bytes(), Path(security.__file__).read_bytes())
        timer.write_text('changed')
        with self.assertRaises(RuntimeError):
            security.schedule('check', 'off')
        self.assertEqual(timer.read_text(), 'changed')

    @unittest.skipUnless(shutil.which('systemd-analyze'), 'requires systemd')
    def test_systemd_accepts_generated_units(self):
        # Check systemd accepts generated units.

        for name, when in [('av', 'daily'), ('check', 'weekly'), ('undo-' + 'a' * 16, '2030-01-01 10:15:00 UTC')]:
            files = security.units(name, when)

            for path, content in files.items():
                path.write_text(content)

            subprocess.run(['systemd-analyze', 'verify', *files], capture_output=True, check=True, timeout=10)

    def test_clamav_detection_is_not_an_error_or_implicit_quarantine(self):
        # Check clamav detection is not an error or implicit quarantine.
        clam = self.root / 'clamscan'
        clam.write_text('#!/bin/bash\nprintf "%s\\n" "$@"\nexit "$CODE"\n')
        clam.chmod(0o755)
        with patch.dict(os.environ, PATH=str(self.root), CODE='1'):
            self.assertEqual(security.scan(str(self.root)), 1)
            self.assertIn('DETECTIONS', self.out.getvalue())
            self.assertNotIn('--move=', self.out.getvalue())
            self.assertFalse(security.STATE.exists())
            os.environ['CODE'] = '2'
            with self.assertRaises(RuntimeError):
                security.scan(str(self.root))
            os.environ['CODE'] = '0'
            self.assertEqual(security.scan(str(self.root), True), 0)
            self.assertIn('--move=', self.out.getvalue())

    def test_bash_cancel_and_package_recovery(self):
        # Check Bash cancel and package recovery.
        result = subprocess.run(['bash', '-c', '''
source "$1"
RTD_SUPPORT_UI="${1%/*}/support_menu.py"
rtd_security_choose() { echo txt; }
rtd_security_confirm() { echo "Confirm:$*" >&2; return 1; }
rtd_security_view() { echo UNEXPECTED; }
rtd_support_dispatch sec_export
rtd_security_confirm() { return 0; }
rtd_support_report() { shift; "$@"; }
software::check_native_package_dependency() {
    echo "$1"
    printf '#!/bin/sh\\nexit 0\\n' > "$2/test-command"
    chmod +x "$2/test-command"
}
PATH="$2:$PATH"
rtd_security_require test-command fixture "$2" && echo RESUMED
''', 'test', SCRIPT, self.root], capture_output=True, text=True, timeout=5)
        self.assertIn('Confirm:Save a private', result.stderr)
        self.assertEqual(result.stdout, 'fixture\nRESUMED\n')

    def test_standalone_worker_must_match_checkout_and_is_disposed(self):
        # Check standalone worker must match checkout and is disposed.

        for variant in ('original', 'modified'):
            with self.subTest(variant=variant):
                result = subprocess.run(['bash', '-c', '''
source "$1"
export TMPDIR="$2"
rtd_security_confirm() { return 0; }
rtd_security_require() { return 0; }
dialog::display_error() { echo refused; }
curl() {
    cp "$SOURCE" "${!#}"
    if [[ $VARIANT == modified ]]; then echo changed >> "${!#}"; fi
}
rtd_security_action() { [[ -s $worker ]] && echo "$1"; }
rtd_security_standalone overview
''', 'test', SCRIPT, self.root], capture_output=True, text=True, timeout=5,
                    env={**os.environ, 'SOURCE': security.__file__, 'VARIANT': variant})
                self.assertEqual(result.stdout.strip(), 'overview' if variant == 'original' else 'refused',
                                 result.stderr)
                self.assertEqual(list(self.root.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
