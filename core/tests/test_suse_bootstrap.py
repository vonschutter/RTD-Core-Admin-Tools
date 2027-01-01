#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_suse_bootstrap.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Exercise AutoYaST and Agama first-boot registration without a network or sudo.
#:: Value:        Catch regressions in SUSE bootstrap before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_suse_bootstrap.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Exercise AutoYaST and Agama first-boot registration without a network or sudo.
Run python3 -m unittest discover -s core/tests -p test_suse_bootstrap.py
with Bash and Python 3; disposable mocks emulate failed downloads and retries.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_oem_themes import library_function


class SuseBootstrapTests(unittest.TestCase):
    def test_installer_stages_bootstrap_for_installed_system_networking(self):
        # Check installer stages bootstrap for installed system networking.
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'autoyast.xml'
            result = subprocess.run(
                ['bash', '-c', library_function('template::rtd_guest_install') + library_function('template::suse_bootstrap_stage') +
                 library_function('template::AutoYast_xml') +
                 '\ntemplate::AutoYast_xml "$_autoyast_filename"'],
                capture_output=True, text=True,
                env={**os.environ, '_autoyast_filename': str(target),
                     'RTD_SETUP_REF': '',
                     '_UserProductSelection': 'Tumbleweed',
                     'GIT_RTD_SRC_URL': 'https://example.invalid/RTD.git'},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            doc = ET.parse(target)
            ns = {'y': 'http://www.suse.com/1.0/yast2ns'}
            self.assertEqual(doc.findtext('y:general/y:mode/y:second_stage', namespaces=ns), 'false')
            self.assertIsNone(doc.find('y:scripts/y:init-scripts', ns))
            script = doc.find('y:scripts/y:chroot-scripts/y:script', ns)
            self.assertIsNotNone(script)
            self.assertEqual(script.findtext('y:chrooted', namespaces=ns), 'true')
            code = script.findtext('y:source', namespaces=ns)
            self.assertIn('https://example.invalid/RTD.git', code)
            self.assertIn('--branch main', code)
            self.assertIn('After=network-online.target nss-lookup.target', code)
            self.assertIn('Requires=rtd-firstboot-bootstrap.service', code)
            self.assertNotIn('\nreboot\n', code)
            self.assertNotIn('zypper in', code)
            self.assertEqual(subprocess.run(['bash', '-n'], input=code, text=True).returncode, 0)
            packages = [item.text for item in doc.findall('y:software/y:packages/y:package', ns)]
            self.assertIn('openssh-server', packages)
            self.assertNotIn('yad', packages)
            self.assertIn('sudo', packages)
            self.assertIn('gzip', packages)
            self.assertIn('yast2-firstboot', packages)
            self.assertIn('xorg-x11-server', packages)

    def test_agama_forwards_installer_and_guest_profile(self):
        # Check agama forwards installer and guest profile.
        # The renderer contains a nested Python heredoc with column-zero
        # braces, so load the actual library instead of slicing one function.
        library = Path(__file__).resolve().parents[1] / "_rtd_library"
        with tempfile.TemporaryDirectory() as directory:

            for role, profile in (("server", "headless"), ("workstation", "vdi")):
                dest = Path(directory) / "agama.json"
                subprocess.run(["bash", "-c",
                    'source "$1" "" && _role=$2 && template::Agama_json "$3"',
                    "render", library, role, dest], check=True, capture_output=True)
                document = json.loads(dest.read_text())
                code = document["scripts"][0]["content"]
                self.assertIn("RTD_BOOTSTRAP_PROFILE=" + profile, code)
                self.assertIn("rtd-me.sh.cmd", code)
                self.assertEqual("login_settings" in document, role != "server")
                subprocess.run(["bash", "-n"], input=code, text=True, check=True)

    def test_server_installs_core_without_desktop_autologin(self):
        # Check server installs core without desktop autologin.
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "autoyast.xml"
            source = library_function("template::rtd_guest_install") + library_function("template::suse_bootstrap_stage") + library_function("template::AutoYast_xml")
            subprocess.run(["bash", "-c", source + '\ntemplate::AutoYast_xml "$_autoyast_filename"'],
                env={**os.environ, "_autoyast_filename": str(target), "_role": "server",
                     "GIT_RTD_SRC_URL": "https://example.invalid/RTD-Setup.git"}, check=True)
            doc = ET.parse(target)
            self.assertEqual(doc.findtext(".//{*}default_target"), "multi-user")
            self.assertIsNone(doc.find(".//{*}autologin_user"))
            self.assertNotIn("xorg-x11-server", [e.text for e in doc.findall(".//{*}package")])
            self.assertIn("RTD_BOOTSTRAP_PROFILE=headless", target.read_text())

    def test_offline_staging_then_clone_failure_retry_and_registration(self):
        # Check offline staging then clone failure retry and registration.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            for path in ('etc/systemd/system', 'bin'):
                (root / path).mkdir(parents=True)

            env = {**os.environ, 'PATH': f'{root}/bin:{os.environ["PATH"]}',
                   'GIT_RTD_SRC_URL': 'https://example.invalid/RTD.git',
                   'MOCK_ROOT': directory, 'CLONE_FAIL': '1'}
            # No installer command may access the network. Record any clone;
            # the mock registration has its own failure mode after cloning.
            mocks = {
                'systemctl': '#!/bin/bash\nprintf "%s\\n" "$*" >>"$MOCK_ROOT/systemctl.log"\n',
                'firewall-offline-cmd': '#!/bin/bash\nexit 0\n',
                'sleep': '#!/bin/bash\nexit 0\n',
                'git': '''#!/bin/bash
echo clone >>"$MOCK_ROOT/git.log"
[[ "$CLONE_FAIL" == 0 ]] || exit 1
target="${@: -1}"
mkdir -p "$target/core"
cat >"$target/rtd-me.sh.cmd" <<'REGISTER'
[[ "$REGISTER_FAIL" == 0 && "$*" == "--auto --components core,desktop,themes --profile vdi --handoff template" ]] || exit 1
touch "$MOCK_ROOT/var/lib/rtd/template-autofinalize"
REGISTER
''',
            }

            for name, contents in mocks.items():
                command = root / 'bin' / name
                command.write_text(contents)
                command.chmod(0o755)

            code = subprocess.check_output(
                ['bash', '-c', library_function('template::rtd_guest_install') + library_function('template::suse_bootstrap_stage') +
                 '\ntemplate::suse_bootstrap_stage'], env=env, text=True)

            for path in ('/usr/local/sbin', '/etc/', '/var/log/rtd', '/var/lib/rtd', '/opt/rtd'):
                code = code.replace(path, directory + path)

            staged = subprocess.run(['bash'], input=code, text=True, env=env)
            self.assertEqual(staged.returncode, 0)
            self.assertFalse((root / 'git.log').exists(), 'staging must work without network')
            bootstrap = root / 'usr/local/sbin/rtd-firstboot-bootstrap'
            complete = root / 'var/lib/rtd/bootstrap-complete'
            failed = subprocess.run(['bash', str(bootstrap)], env=env)
            self.assertNotEqual(failed.returncode, 0)
            self.assertFalse(complete.exists())
            self.assertEqual((root / 'git.log').read_text().count('clone'), 5)
            self.assertFalse(list((root / 'var/lib/rtd').glob('.rtd-bootstrap.*')))
            env.update(CLONE_FAIL='0', REGISTER_FAIL='1')
            self.assertNotEqual(subprocess.run(['bash', str(bootstrap)], env=env).returncode, 0)
            self.assertFalse(complete.exists(), 'clone alone must not count as success')
            env['REGISTER_FAIL'] = '0'
            self.assertEqual(subprocess.run(['bash', str(bootstrap)], env=env).returncode, 0)
            self.assertTrue(complete.exists())
            self.assertEqual((root / 'git.log').read_text().count('clone'), 6,
                             'registration retry must reuse the successful clone')

    def test_reseal_arms_native_unit_and_rejects_missing_prerequisites(self):
        # Check reseal arms native unit and rejects missing prerequisites.

        for packages, unit, user_step in ((0, 'YaST2-Firstboot.service', 'true'),
                                           (1, 'YaST2-Firstboot.service', 'true'),
                                           (0, 'missing', 'true'),
                                           (0, 'YaST2-Firstboot.service', 'false'),
                                           (0, 'YaST2-Firstboot.service', 'missing')):
            with self.subTest(packages=packages, unit=unit, user_step=user_step), tempfile.TemporaryDirectory() as directory:
                marker = Path(directory) / 'YaST2/reconfig_system'
                control = Path(directory) / 'custom-firstboot.xml'
                control.write_text('<productDefines xmlns="http://www.suse.com/1.0/yast2ns">'
                                   f'<module><name>{"other" if user_step == "missing" else "firstboot_user"}</name>'
                                   f'<enabled>{user_step}</enabled></module></productDefines>')
                config = Path(directory) / 'firstboot.conf'
                config.write_text(f'FIRSTBOOT_CONTROL_FILE="{control}"\n')
                function = library_function('system::rtd_oem_reseal::_prepare_suse').replace(
                    '/var/lib/YaST2', str(marker.parent)
                ).replace('/etc/sysconfig/firstboot', str(config)).replace(
                    '/etc/sddm.conf.d', str(Path(directory) / 'sddm.conf.d')).replace(
                    '/etc/systemd/system', str(Path(directory) / 'systemd'))
                result = subprocess.run(['bash', '-c', """
write_status() { :; }
write_error() { echo "$*" >&2; }
command() { [[ "$*" == '-v kwin_wayland' || "$*" == '-v sddm' ]]; }
software::check_native_package_dependency() {
    [[ "$*" == 'yast2-firstboot xorg-x11-server' ]] || return 91
    return "$PACKAGE_RESULT"
}
systemctl() {
    if [[ "$1" == cat ]]; then [[ "$2" == "$UNIT" ]];
    else echo "$*"; fi
}
""" + function + '\nsystem::rtd_oem_reseal::_prepare_suse physical'],
                                        capture_output=True, text=True,
                                        env={**os.environ, 'PACKAGE_RESULT': str(packages),
                                             'UNIT': unit, '_LOGFILE': str(Path(directory) / 'log')})
                success = packages == 0 and unit != 'missing' and user_step == 'true'
                self.assertEqual(result.returncode == 0, success, result.stderr)
                self.assertEqual(marker.exists(), success)
                if success:
                    self.assertIn('enable YaST2-Firstboot.service', (Path(directory) / 'log').read_text())
                    wayland = (Path(directory) / 'sddm.conf.d/90-rtd-wayland.conf').read_text()
                    self.assertIn('DisplayServer=wayland', wayland)
                    self.assertIn('CompositorCommand=kwin_wayland', wayland)
                    self.assertNotIn('[Autologin]', wayland)

                    for manager in ('display-manager.service', 'display-manager-legacy.service'):
                        dropin = (Path(directory) / f'systemd/{manager}.d/90-rtd-wayland.conf').read_text()
                        self.assertIn('Conflicts=getty@tty1.service', dropin)
                        self.assertIn('After=getty@tty1.service', dropin)


if __name__ == '__main__':
    unittest.main()
