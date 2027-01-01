#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  rtd_support_security.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Local security posture and guarded maintenance for RTD Simple Support.
#:: Value:        Separate local reporting from confirmed administrator actions.
#:: Usage:        Use the Security menu for changes or request a read-only dashboard.
#:: Examples:     python3 -I rtd_support_security.py dashboard
#:: Dependencies: Python 3 and the system tools for the selected operation.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Local security posture and guarded maintenance for RTD Simple Support.

Reports use existing local data. Only explicitly selected actions write state.
The same Python 3 standard-library worker runs unattended checks under systemd.
Use rtd-simple-support-tool → Security for interactive checks. For example,
python3 -I rtd_support_security.py dashboard reports local status without
applying changes. Use the menu for privileged actions and confirmation.
"""
import contextlib
from collections import Counter
import csv
import datetime as dt
import fcntl
import hashlib
import html
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import time

STATE = Path('/var/lib/rtd-support-security')
UNITS = Path('/etc/systemd/system')
SSH_POLICY = Path('/etc/ssh/sshd_config.d/00-rtd-support.conf')
BASE_FILES = ('passwd', 'group', 'sudoers', 'ssh/sshd_config', 'login.defs', 'sysctl.conf',
              'pam.d/common-auth', 'pam.d/system-auth', 'ufw/user.rules', 'ufw/user6.rules')
BASE_GLOBS = ('sudoers.d/*', 'ssh/sshd_config.d/*.conf', 'sysctl.d/*.conf', 'firewalld/zones/*.xml')
PROFILES = {
    'desktop': 'Desktop: review remote access; disable unused login services.',
    'server': 'Server: verify remote recovery access before changing SSH or firewall policy.',
    'public': 'Internet-facing: prioritize key-only SSH, a deny-by-default firewall and login monitoring.',
    'vm': 'Virtualization: check guest bridges and forwarding separately; do not disable routing blindly.',
    'custom': 'Custom: compare these observations with your local policy.',
}


def now():
    """Format a timestamp for local security records."""
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')


def safe(text):
    """Clean untrusted text for terminal display."""
    return ''.join(c if c.isprintable() or c in '\n\t' else '?' for c in text)


def run(*args, timeout=12):
    """No shell interpolation, prompts or pagers. Missing evidence is not success."""
    try:
        p = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           errors='replace', timeout=timeout,
                           env={**os.environ, 'LC_ALL': 'C', 'SYSTEMD_COLORS': '0', 'PAGER': 'cat'})
        return p.returncode, safe(p.stdout.strip()), safe(p.stderr.strip())
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 125, '', f'{args[0]}: {type(exc).__name__}'


def checked(*args, timeout=12):
    """Require successful completion of the requested utility."""
    code, out, err = run(*args, timeout=timeout)
    if code:
        raise RuntimeError(err or out or f'{args[0]} failed ({code})')
    return out


def private_dir(path):
    """Prepare a private directory for security state."""
    path.mkdir(mode=0o700, exist_ok=True)
    st = path.lstat()
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.geteuid() or st.st_mode & 0o077:
        raise RuntimeError(f'Expected a private, owned directory: {path}')
    return path


def save(path, text):
    """Publish a local state file with restricted permissions."""
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', encoding='utf-8', delete=False) as out:
        out.write(text)
    try:
        os.replace(out.name, path)
    finally:
        if os.path.exists(out.name):
            os.unlink(out.name)


def record(event):
    """Append a maintenance event to the audit history."""
    with (private_dir(STATE) / 'history.log').open('a') as log:
        log.write(f'{now()}  uid={os.environ.get("SUDO_UID", os.getuid())}  {event}\n')


def firewall():
    """Read the active host firewall configuration."""
    active = []
    info = []

    for binary, args in [('ufw', ['status', 'verbose']), ('firewall-cmd', ['--state'])]:
        if not shutil.which(binary):
            continue
        rc, out, err = run(binary, *args)
        info.append(f'{binary}: {out or err or "no status"}')
        if rc == 0 and (out.startswith('Status: active') or out == 'running'):
            active.append(binary)

    if not active and shutil.which('nft'):
        rc, out, err = run('nft', 'list', 'tables')
        if not rc and out:
            info.append('nftables tables present; this does not establish a filtering policy.')
        elif rc:
            info.append(err)
    return active, '\n'.join(info) or 'No supported firewall manager found.'


def advisory():
    """Vendor cache only. Do not equate an empty/partial cache with a patched host."""
    if shutil.which('apt-get'):
        raw = checked('apt-get', '-s', '-o', 'Debug::NoLocking=1', 'dist-upgrade', timeout=40)
        rows = [line for line in raw.splitlines() if line.startswith('Inst ') and
                re.search(r'[-/]security\b|\bDebian-Security\b|ESM[-:]', line, re.I)]
        label = 'APT simulation: security-labelled candidate origins only; held packages may be absent.'
    elif shutil.which('dnf'):
        raw = checked('dnf', '-q', '--cacheonly', 'updateinfo', 'list', '--security', '--updates', timeout=40)
        rows = [line for line in raw.splitlines() if line.strip()]
        label = 'DNF: available vendor security advisories.'
    elif shutil.which('zypper'):
        raw = checked('zypper', '--non-interactive', '--no-refresh', 'list-patches', '--category', 'security', timeout=40)
        rows = [line for line in raw.splitlines() if '|' in line and 'security' in line.lower()]
        label = 'Zypper: needed security patches.'
    else:
        raise RuntimeError('No APT, DNF or Zypper advisory source available.')
    return rows, label


def support_date(release=Path('/etc/os-release'), catalog=Path('/usr/share/distro-info')):
    """Standard support only: LTS/extended coverage requires separate verification."""
    try:
        info = dict(line.split('=', 1) for line in release.read_text().splitlines() if '=' in line)
        vendor = info.get('ID', '').strip('"')
        if vendor in ('ubuntu', 'debian'):
            series = info.get('VERSION_CODENAME', '').strip('"')
            with (catalog / (vendor + '.csv')).open() as stream:
                date = next(row['eol'] for row in csv.DictReader(stream) if row['series'] == series)
        else:
            date = info.get('SUPPORT_END', '').strip('"')
        return dt.date.fromisoformat(date)
    except (OSError, ValueError, KeyError, StopIteration, csv.Error):
        return None


def ssh_settings():
    """Inspect the effective SSH daemon settings."""
    return dict(line.split(' ', 1) for line in checked('sshd', '-T').splitlines() if ' ' in line)


def ssh_events():
    """Collect recent SSH authentication events."""
    raw = checked('journalctl', '--no-pager', '--since=-24h', '-n', '5000', '-o', 'short-iso',
                  '_COMM=sshd', '+', '_COMM=sshd-session')
    return [line for line in raw.splitlines() if re.search(r'Failed (password|publickey|keyboard-interactive)|Accepted |authentication failure', line)]


def signatures():
    """Report antivirus signature status."""
    files = [Path('/var/lib/clamav') / ('daily.' + ext) for ext in ('cld', 'cvd')]
    try:
        dates = [p.stat().st_mtime for p in files if p.is_file()]
    except OSError:
        return 'UNKNOWN', 'Cannot inspect local signatures.'
    if not dates:
        return 'UNKNOWN', 'No local daily signature date found.'
    age = int((time.time() - max(dates)) / 3600)
    return ('REVIEW' if age > 48 or age < 0 else 'OK'), f'Daily database file age: {age} h'


def baseline(etc=Path('/etc')):
    """Capture file metadata for later comparison."""
    paths = {etc / name for name in BASE_FILES}

    for pattern in BASE_GLOBS:
        paths.update(etc.glob(pattern))

    result = {}

    for path in sorted(paths):
        try:
            st = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(st.st_mode):
            value = 'link:' + os.readlink(path)
        elif stat.S_ISREG(st.st_mode):
            value = hashlib.sha256(path.read_bytes()).hexdigest()
        else:
            continue
        result[str(path)] = [st.st_uid, st.st_gid, stat.S_IMODE(st.st_mode), value]

    if not result:
        raise RuntimeError('No readable baseline files.')
    return result


def changes(old, new):
    """Compare two inventories for additions, removals and changes."""

    for path in sorted(old.keys() | new.keys()):
        if path not in old:
            yield 'Added: ' + path
        elif path not in new:
            yield 'Removed: ' + path
        elif old[path] != new[path]:
            yield 'Changed: ' + path


def integrity():
    """Report differences against the recorded baseline."""
    saved = json.loads((STATE / 'baseline.json').read_text())
    return saved['date'], list(changes(saved['files'], baseline()))


def assess(profile='server'):
    """Only these curated values are exported. No logs, IPs, names, rules or raw command output."""
    findings = []

    def add(key, status, title, detail, advice):
        """Append a finding and its remediation guidance."""
        findings.append(dict(key=key, status=status, title=title, detail=detail, advice=advice))

    active, _ = firewall()
    add('firewall', 'OK' if len(active) == 1 else 'REVIEW' if active else 'UNKNOWN',
        'Firewall', ', '.join(active) or 'No confirmed active UFW/firewalld',
        'Review active rules, including native nftables. A running manager alone does not ensure coverage.')
    if shutil.which('sshd'):
        try:
            config = ssh_settings()
        except RuntimeError:
            config = {}

        for key, title, desired in [('permitrootlogin', 'SSH root login', 'no'),
                                    ('passwordauthentication', 'SSH password login', 'no'),
                                    ('kbdinteractiveauthentication', 'SSH keyboard-interactive', 'no')]:
            value = config.get(key, '')
            status = 'OK' if value == desired else 'REVIEW' if value else 'UNKNOWN'
            if profile == 'public' and key != 'kbdinteractiveauthentication' and value == 'yes':
                status = 'ATTENTION'
            if key == 'kbdinteractiveauthentication' and value == 'yes':
                status = 'INFO'  # May be required by MFA.
            add('ssh', status, title, value if value in ('yes', 'no', 'prohibit-password', 'without-password',
                'forced-commands-only') else 'Check effective policy',
                'Check Match rules and required MFA. Test a separate non-root key login before restricting access.')

    else:
        add('ssh', 'N/A', 'OpenSSH server', 'sshd not installed or not on PATH', 'Verify whether remote login is needed.')
    if profile == 'desktop':
        rc, output, _ = run('systemctl', 'is-active', 'ssh.service', 'sshd.service', 'ssh.socket')
        add('ssh', 'REVIEW' if not rc else 'INFO' if output else 'UNKNOWN', 'Remote login service',
            'Active' if not rc else 'No active unit confirmed', 'Check whether this desktop needs remote logins.')
    if profile == 'vm':
        rc, output, _ = run('sysctl', '-n', 'net.ipv4.ip_forward')
        add('firewall', 'INFO' if not rc else 'UNKNOWN', 'IPv4 forwarding',
            {'1': 'Enabled', '0': 'Disabled'}.get(output, 'Unknown'), 'Check guest network isolation and bridge policy.')
    if profile in ('desktop', 'vm'):
        rc, mode, _ = run('mokutil', '--sb-state')
        enabled = not rc and 'SecureBoot enabled' in mode
        add('hardening', 'OK' if enabled else 'REVIEW' if not rc else 'UNKNOWN', 'Secure Boot',
            'Enabled' if enabled else 'Not confirmed', 'Review firmware and signed boot policy.')
    try:
        rows, _ = advisory()
        add('patches', 'ATTENTION' if rows else 'UNKNOWN', 'Security updates',
            f'{len(rows)} matching cached entries' if rows else 'No matches in local cache',
            'Check cache freshness and vendor support. Review Software → Choose software updates.')
    except RuntimeError:
        add('patches', 'UNKNOWN', 'Security updates', 'Vendor metadata unavailable', 'Check the distribution package manager.')
    end = support_date()
    add('patches', 'UNKNOWN' if end is None else 'REVIEW' if end <= dt.date.today() else 'INFO',
        'Standard support', f'Ends {end}' if end else 'No local end date',
        'Check vendor lifecycle and extended support eligibility; local dates may be outdated.')
    reboot = Path('/run/reboot-required').exists()
    if reboot or shutil.which('apt-get'):
        add('patches', 'REVIEW' if reboot else 'INFO', 'Reboot marker', 'Present' if reboot else 'Not present',
            'Schedule downtime if a reboot is required.')
    if shutil.which('clamscan'):
        status, message = signatures()
    else:
        status, message = 'MISSING', 'ClamAV not installed'
    add('av', status, 'Antivirus', message, 'Check signatures before scanning. Start with a report-only scan.')

    for key, title, units in [
            ('bans', 'Fail2Ban', ['fail2ban.service']), ('logs', 'Auditing', ['auditd.service']),
            ('patches', 'Update automation', ['apt-daily-upgrade.timer', 'dnf-automatic.timer',
                                               'dnf5-automatic.timer', 'yast2-online-update.timer'])]:
        rc, out, _ = run('systemctl', 'is-active', *units)
        running = not rc and 'active' in out.splitlines()
        status = 'OK' if running else 'REVIEW' if 'inactive' in out or 'failed' in out else 'UNKNOWN'
        if key == 'bans' and not shutil.which('fail2ban-client'):
            status = 'MISSING' if profile != 'public' else 'ATTENTION'
        add(key, status, title, 'Active' if running else 'No confirmed active unit',
            'Verify service policy and coverage; an active timer does not prove successful installation.')

    try:
        events = ssh_events()
        failures = sum('Accepted ' not in line for line in events)
        add('logs', 'REVIEW' if failures else 'INFO' if events else 'UNKNOWN', 'SSH failures · 24 h',
            f'{failures} failure log entries' if events else 'No matching journal entries',
            'Review recent login events. Limited to the last 5,000 SSH records; entries are not unique attempts.')
    except RuntimeError:
        add('logs', 'UNKNOWN', 'SSH failures · 24 h', 'Journal unavailable', 'Check log access and retention.')

    for path, label in [('kernel/randomize_va_space', 'Address randomization'),
                        ('kernel/dmesg_restrict', 'Kernel log restrictions'),
                        ('fs/protected_symlinks', 'Symlink protection')]:
        try:
            value = int((Path('/proc/sys') / path).read_text())
            target = 2 if path.endswith('va_space') else 1
            status, detail = ('OK' if value == target else 'REVIEW'), f'{value} (expected {target})'
        except (OSError, ValueError):
            status, detail = 'UNKNOWN', 'Unavailable'
        add('hardening', status, label, detail, 'Review ' + path.replace('/', '.') + ' against local policy.')

    rc, mode, _ = run('getenforce')
    if not rc and mode in ('Enforcing', 'Permissive', 'Disabled'):
        status, detail = ('OK' if mode == 'Enforcing' else 'REVIEW'), 'SELinux: ' + mode
    else:
        rc, _, _ = run('aa-status', '--enabled')
        status, detail = ('INFO', 'AppArmor enabled') if not rc else ('UNKNOWN', 'No confirmed policy')
    add('hardening', status, 'Mandatory access', detail, 'Verify enforcement for relevant applications.')
    rc, disks, _ = run('lsblk', '-nr', '-o', 'TYPE')
    add('disks', 'INFO' if not rc else 'UNKNOWN', 'Encrypted mappings',
        f'{disks.splitlines().count("crypt")} open' if not rc else 'Unavailable',
        'Check the mount tree. Open mappings do not prove all data is encrypted.')
    try:
        accounts = Path('/etc/passwd').read_text().splitlines()
        count = sum(line.split(':')[2] == '0' for line in accounts if line.count(':') >= 6)
        add('accounts', 'OK' if count == 1 else 'ATTENTION', 'Local UID 0 accounts', str(count),
            'Review privileged accounts and sudo policy.')
    except OSError:
        add('accounts', 'UNKNOWN', 'Local accounts', 'Unavailable', 'Check local account data.')
    try:
        _, diff = integrity()
        status, detail = ('REVIEW' if diff else 'OK'), f'{len(diff)} configuration changes'
    except FileNotFoundError:
        status, detail = 'UNKNOWN', 'No saved baseline'
    except (OSError, ValueError, KeyError, RuntimeError):
        status, detail = 'UNKNOWN', 'Baseline unavailable'
    add('integrity', status, 'File integrity', detail, 'Review changes before accepting a new baseline.')
    if profile.startswith('custom:'):
        selected = set(profile.split(':', 1)[1].split(','))
        findings = [row for row in findings if row['key'] in selected]
        if not findings:
            raise ValueError('Select at least one check.')
        profile = 'custom'
    return dict(date=now(), profile=profile, findings=findings)


def render(report, detailed=True):
    """Format the assessment for terminal display."""
    yield 'RTD SECURITY OVERVIEW  ·  ' + report['date']
    yield PROFILES[report['profile']]
    totals = Counter(row['status'] for row in report['findings'])
    yield ' · '.join(f'{key} {count}' for key, count in sorted(totals.items()))
    yield ''

    for row in report['findings']:
        yield '{status:10} {title:26} {detail}'.format(**row)
        if detailed and row['status'] != 'OK':
            yield '  ' + row['advice']

    yield ''
    yield 'Local observations only. UNKNOWN and MISSING do not mean secure or compromised.'


def export(fmt, profile):
    """Write the selected report format."""
    data = assess(profile)
    text = '\n'.join(render(data)) + '\n'
    if fmt == 'json':
        text = json.dumps(data, indent=2) + '\n'
    elif fmt == 'html':
        text = '<!doctype html><meta charset="utf-8"><title>RTD security</title><pre>' + html.escape(text) + '</pre>'
    elif fmt != 'txt':
        raise ValueError('Unsupported report format.')
    directory = private_dir(private_dir(STATE) / 'reports')
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', prefix='security-', suffix='.' + fmt,
                                     dir=directory, delete=False) as out:
        out.write(text)
    print('Private report saved:', out.name)


def details(action):
    """Collect details for one security menu action."""
    if action == 'firewall':
        active, status = firewall()
        print(status)
        if 'firewall-cmd' in active:
            print(checked('firewall-cmd', '--get-active-zones'))
            print(checked('firewall-cmd', '--list-all-zones'))
        if shutil.which('nft'):
            print(checked('nft', 'list', 'ruleset'))
    elif action == 'ssh':
        config = ssh_settings()
        print('Global sshd defaults; conditional Match rules may differ.')

        for name in ('port', 'permitrootlogin', 'authenticationmethods', 'passwordauthentication', 'kbdinteractiveauthentication',
                     'pubkeyauthentication', 'maxauthtries', 'x11forwarding', 'allowtcpforwarding'):
            print(f'{name}: {config.get(name, "unknown")}')

        print('RTD restrictions:', ', '.join(key for key in POLICIES if policy_path(key).exists()) or 'none')
    elif action == 'patches':
        print('Standard support end:', support_date() or 'unknown', '(local lifecycle metadata)')
        rows, label = advisory()
        print(label, 'Cached data only; no refresh or package changes.', sep='\n')
        print('\n'.join(rows) or 'No matching entries. This does not prove the host is up to date.')
        if rows and label.startswith('DNF'):
            print(checked('dnf', '-q', '--cacheonly', 'updateinfo', 'info', '--security', '--updates', timeout=40))
        print('Reboot marker:', 'present' if Path('/run/reboot-required').exists() else 'not found')
        print('Use Software → Choose software updates to review updates.')
    elif action == 'accounts':
        print('Local UID 0 accounts and interactive login shells:')

        for row in Path('/etc/passwd').read_text().splitlines():
            fields = row.split(':')
            if len(fields) == 7 and (fields[2] == '0' or not fields[6].endswith(('/false', '/nologin'))):
                print(safe(f'{fields[0]:20} UID {fields[2]:6} {fields[6]}'))

        print('\nLocal administrative groups (explicit members only; not a full sudo policy):')

        for row in Path('/etc/group').read_text().splitlines():
            group = row.split(':')
            if len(group) == 4 and group[0] in ('sudo', 'wheel', 'adm', 'docker', 'lxd', 'libvirt'):
                print(safe(group[0] + ': ' + (group[3] or 'none')))

    elif action == 'logs':
        print('SSH authentication events in the last 24 h (last 5,000 SSH records):')
        print('\n'.join(ssh_events()) or 'No matching entries; verify journal coverage.')
    elif action == 'integrity':
        if not (STATE / 'baseline.json').exists():
            print('No approved baseline. Save one only on a trusted host.')
        else:
            date, diff = integrity()
            print('Compared with', date)
            print('\n'.join(diff) or 'No changes in tracked files.')
    elif action == 'baseline':
        files = baseline()
        save(private_dir(STATE) / 'baseline.json', json.dumps(dict(date=now(), files=files)))
        record('Accepted configuration baseline')
        print('Saved baseline for', len(files), 'files. No file contents stored.')
    elif action == 'history':
        path = STATE / 'history.log'
        print(path.read_text()[-32768:] if path.exists() else 'No recorded RTD security changes.')
    elif action == 'bans':
        print(checked('fail2ban-client', 'status'))
    elif action == 'disks':
        print('Check the parents of /, /home and swap for crypt mappings or crypto_LUKS.')
        print(checked('lsblk', '-o', 'NAME,TYPE,FSTYPE,SIZE,MOUNTPOINT'))
    else:
        raise ValueError('Unknown report.')


def scan(folder, quarantine=False):
    """Scan a selected directory and quarantine only when requested."""
    target = Path(folder)
    if not target.is_absolute() or not target.is_dir():
        raise ValueError('Select an existing absolute directory.')
    target = target.resolve()
    if target.parts[1:2] in (('proc',), ('sys',), ('dev',), ('run',)):
        raise ValueError('Select a data directory, not a virtual filesystem.')
    if target == STATE or STATE in target.parents:
        raise ValueError('Do not scan the security state or quarantine folder.')
    args = ['clamscan', '--recursive=yes', '--infected', '--stdout', '--cross-fs=no',
            '--follow-dir-symlinks=0', '--follow-file-symlinks=0', '--exclude-dir=^/(proc|sys|dev|run)(/|$)',
            '--exclude-dir=^' + re.escape(str(STATE)) + '(/|$)']
    if quarantine:
        directory = private_dir(private_dir(STATE) / 'quarantine')
        batch = tempfile.mkdtemp(dir=directory, prefix='scan-')
        args.append('--move=' + batch)
        print('Detected files will be moved to', batch, flush=True)
        record('Started quarantine scan: ' + Path(batch).name)
    print('Scanning', safe(str(target)), '· one filesystem, no symbolic links', flush=True)
    with subprocess.Popen([*args, str(target)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors='replace') as proc:

        for line in proc.stdout:
            print(safe(line), end='', flush=True)

        code = proc.wait()
    if code not in (0, 1):
        raise RuntimeError(f'ClamAV scan incomplete (exit {code}). Check signatures and permissions.')
    print('DETECTIONS reported. Review the results.' if code else 'No detections reported.')
    return code


def release(name):
    """Keep suspected files isolated; never restore to a path taken from untrusted scan output."""
    source = STATE / 'quarantine' / name
    if len(Path(name).parts) != 2 or not re.fullmatch(r'scan-[\w-]+', Path(name).parts[0]):
        raise ValueError('Select a batch/file from the quarantine list.')
    private_dir(STATE)
    private_dir(STATE / 'quarantine')
    if source.parent.is_symlink() or not stat.S_ISREG(source.lstat().st_mode) or source.lstat().st_nlink != 1:
        raise ValueError('Expected a quarantined regular file.')
    destination = private_dir(STATE / 'released') / (secrets.token_hex(6) + '-' + source.name)
    os.replace(source, destination)
    destination.chmod(0o600)
    print('Released for manual review at', safe(str(destination)))
    record('Released a quarantined file for review')


def jail(name, address=None):
    """Inspect a Fail2ban jail or act on a selected address."""
    if not re.fullmatch('[a-zA-Z0-9_][a-zA-Z0-9_.-]*', name):
        raise ValueError('Invalid jail name.')
    if address is not None:
        ip = str(ipaddress.ip_address(address))
        checked('fail2ban-client', 'set', name, 'unbanip', ip)
        if ip in checked('fail2ban-client', 'get', name, 'banip').split():
            raise RuntimeError('Address is still banned.')
        record('Unban verified in ' + name)
        print('Address is not banned in', name)
    print(checked('fail2ban-client', 'status', name))


# A persistent timer is armed before a policy change. It runs a private copy
# independent of the Byobu session, package updates and the current checkout.
def job_paths(name):
    """Resolve the files owned by a scheduled check."""
    if not re.fullmatch(r'check|av|undo-[a-f0-9]{16}', name):
        raise ValueError('Invalid job name.')
    prefix = 'rtd-security-' + name
    return (UNITS / (prefix + '.service'), UNITS / (prefix + '.timer'), STATE / (prefix + '.py'))


def units(name, calendar):
    """Render the service and timer for one job."""
    service, timer, worker = job_paths(name)
    retry = 'Restart=on-failure\nRestartSec=10s\n' if name.startswith('undo-') else ''
    return {
        service: f'''[Unit]
Description=RTD security {name}
StartLimitIntervalSec=120
StartLimitBurst=4
[Service]
Type=oneshot
UMask=0077
{retry}ExecStart=/usr/bin/python3 -I {worker} job {name}
''',
        timer: f'''[Unit]
Description=RTD security {name} schedule
[Timer]
OnCalendar={calendar}
Persistent=true
AccuracySec=1s
[Install]
WantedBy=timers.target
''',
    }


def stop_job(name):
    """Disable the timer and remove its configuration."""
    service, timer, worker = job_paths(name)
    receipt = worker.with_suffix('.json')
    if not receipt.is_file():
        raise RuntimeError(f'No managed {name} schedule to remove.')
    meta = json.loads(receipt.read_text())
    expected = units(name, meta['calendar'])

    for path, content in expected.items():
        if path.is_symlink() or (path.exists() and path.read_text() != content):
            raise RuntimeError(f'Refusing to remove a changed unit: {path}')

    if timer.exists():
        checked('systemctl', 'disable', '--now', timer.name, timeout=30)

    for path in (timer, service, worker, receipt):
        if path.exists():
            path.unlink()

    checked('systemctl', 'daemon-reload', timeout=30)


def start_job(name, calendar, **data):
    """Install and enable a recurring check."""
    private_dir(STATE)
    service, timer, worker = job_paths(name)
    receipt = worker.with_suffix('.json')
    if not Path('/usr/bin/python3').is_file():
        raise RuntimeError('Scheduled jobs require /usr/bin/python3.')

    for path in (service, timer, worker, receipt):
        if path.exists() or path.is_symlink():
            raise RuntimeError(f'Already present: {path}. Remove the existing RTD schedule first.')

    for unit in (service, timer):
        if checked('systemctl', 'show', '-p', 'LoadState', '--value', unit.name) != 'not-found':
            raise RuntimeError('Conflicting systemd unit: ' + unit.name)

    save(worker, Path(__file__).read_text())
    save(receipt, json.dumps(dict(calendar=calendar, **data)))
    try:

        for path, content in units(name, calendar).items():
            with path.open('x') as out:
                out.write(content)

        checked('systemctl', 'daemon-reload', timeout=30)
        checked('systemctl', 'enable', '--now', timer.name, timeout=30)
        checked('systemctl', 'is-active', timer.name)
    except Exception:
        stop_job(name)
        raise


def schedule(name, frequency):
    """Translate a frequency selection into a scheduled job."""
    if name not in ('check', 'av') or frequency not in ('daily', 'weekly', 'off'):
        raise ValueError('Invalid schedule.')
    if frequency == 'off':
        stop_job(name)
    else:
        start_job(name, frequency)
    record(f'Schedule {name}: {frequency}')
    print(f'Schedule {name}: {frequency}')


def run_job(name):
    """Execute the check described by the stored job configuration."""
    if name.startswith('undo-'):
        # A concurrent Keep may have cancelled the timer just after it fired.
        if job_paths(name)[2].with_suffix('.json').is_file():
            finish(name, 'undo')
    elif name == 'check':
        report = assess()
        save(private_dir(STATE) / 'latest.json', json.dumps(report, indent=2))
        print('Private assessment saved at', STATE / 'latest.json')
    elif name == 'av':
        with tempfile.NamedTemporaryFile(mode='w', dir=private_dir(STATE), delete=False) as out:
            try:
                print(now(), file=out)
                with contextlib.redirect_stdout(out):
                    code = scan('/home')
            except (OSError, RuntimeError, ValueError) as error:
                print('Incomplete:', error, file=out)
                raise
            finally:
                out.flush()
                os.replace(out.name, STATE / 'latest-scan.log')
        print('Private scan log:', STATE / 'latest-scan.log')
        return code
    else:
        raise ValueError('Unknown job.')


def guard(**data):
    """Arm recovery before a temporary policy change."""
    name = 'undo-' + secrets.token_hex(8)
    expiry = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=data.pop('minutes'))
    start_job(name, expiry.strftime('%Y-%m-%d %H:%M:%S UTC'), **data)
    return name


def finish(name, decision):
    """Confirm or revert a pending change."""
    if not re.fullmatch(r'undo-[a-f0-9]{16}', name) or decision not in ('keep', 'undo'):
        raise ValueError('Invalid rollback request.')
    receipt = job_paths(name)[2].with_suffix('.json')
    if not receipt.exists():
        raise RuntimeError('No pending change. Check current status; automatic rollback may have run.')
    data = json.loads(receipt.read_text())
    expired = (decision == 'keep' and
               dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC') >= data['calendar'])
    if expired:
        decision = 'undo'
    if data['kind'] == 'ssh':
        path = policy_path(data['policy'])
        if path.is_symlink() or (path.exists() and path.read_text() != data['content']):
            raise RuntimeError('SSH policy changed outside RTD. Inspect it manually.')
        if decision == 'undo':
            if path.exists():
                path.unlink()
            checked('sshd', '-t')
            checked('systemctl', 'reload', data['service'])
        elif not path.exists():
            raise RuntimeError('SSH policy no longer present.')
    elif data['kind'] == 'ufw' and decision == 'undo':
        if data['marker'] in checked('ufw', 'show', 'added'):
            checked('ufw', '--force', 'delete', *data['rule'])
            if data['marker'] in checked('ufw', 'show', 'added'):
                raise RuntimeError('UFW grant still present; inspect the marked rule.')
    else:
        raise ValueError('Cannot retain a temporary firewall grant.')
    stop_job(name)
    record(f'{decision} {data["kind"]} {name}')
    if expired:
        print('Confirmation period expired. Change reverted.')
    else:
        print('Change kept.' if decision == 'keep' else 'Change reverted.')


def grant(source, port, proto, minutes):
    """Create a time-limited firewall allowance."""
    if '%' in source:
        raise ValueError('Scoped addresses are not supported.')
    network = ipaddress.ip_network(source, strict=True)
    if not network.prefixlen or proto not in ('tcp', 'udp') or not re.fullmatch('[0-9]{1,5}', port):
        raise ValueError('Provide a specific IP or network, protocol and port.')
    if not 1 <= int(port) <= 65535 or minutes not in ('15', '60'):
        raise ValueError('Port must be 1–65535 and duration 15 or 60 minutes.')
    port = str(int(port))
    address = str(network.network_address) if network.num_addresses == 1 else str(network)
    active, _ = firewall()
    if active == ['firewall-cmd']:
        zone = checked('firewall-cmd', '--get-default-zone')
        rule = (f'rule family="ipv{network.version}" source address="{address}" '
                f'port port="{port}" protocol="{proto}" accept')
        args = ['firewall-cmd', '--zone=' + zone]
        rc, _, _ = run(*args, '--query-rich-rule=' + rule)
        if rc != 1:
            raise RuntimeError('Existing rule or unavailable zone; nothing added.')
        checked(*args, '--add-rich-rule=' + rule, '--timeout=' + minutes + 'm')
        checked(*args, '--query-rich-rule=' + rule)
        print('Runtime rule verified in default zone:', zone)
    elif active == ['ufw']:
        marker = 'rtd-' + secrets.token_hex(8)
        rule = ['allow', 'from', address, 'to', 'any', 'port', port, 'proto', proto, 'comment', marker]
        # prepend uses UFW insert semantics: conflicts are skipped, not replaced.
        name = guard(kind='ufw', minutes=int(minutes), marker=marker, rule=rule)
        try:
            checked('ufw', 'prepend', *rule)
            if marker not in checked('ufw', 'status'):
                raise RuntimeError('Grant not verified. Check for an existing or conflicting rule.')
        except Exception:
            finish(name, 'undo')
            raise
        print('Verified UFW rule:', marker, '· expiry job:', name)
    else:
        raise RuntimeError('Require exactly one active UFW or firewalld manager. No changes made.')
    record(f'Temporary {proto}/{port} grant, {minutes} minutes')
    print(f'Allowed {address} → {port}/{proto} for {minutes} minutes.')


POLICIES = {'root': 'PermitRootLogin no\n',
            'keys': 'AuthenticationMethods publickey\nPasswordAuthentication no\nKbdInteractiveAuthentication no\n',
            'tries': 'MaxAuthTries 4\n'}


def policy_path(policy):
    """Resolve the managed SSH policy location."""
    if policy not in POLICIES:
        raise ValueError('Unknown SSH policy.')
    return SSH_POLICY.with_name(f'{SSH_POLICY.stem}-{policy}.conf')


def ssh_trial(policy):
    """Apply an SSH policy with a recovery window."""
    path = policy_path(policy)
    if path.exists() or path.is_symlink():
        raise RuntimeError(f'Policy already present: {path}. No changes made.')

    for pending in STATE.glob('rtd-security-undo-*.json'):
        if json.loads(pending.read_text())['kind'] == 'ssh':
            raise RuntimeError('Finish the pending SSH trial first.')

    checked('sshd', '-t')
    before = ssh_settings()
    if policy == 'keys' and (before.get('pubkeyauthentication') != 'yes'
                             or before.get('authenticationmethods') not in ('any', 'publickey')):
        raise RuntimeError('Public keys are disabled or an explicit authentication chain is configured. Review MFA.')
    if policy == 'tries' and int(before['maxauthtries']) <= 4:
        raise RuntimeError('MaxAuthTries is already 4 or stricter.')
    service = next((unit for unit in ('ssh.service', 'sshd.service')
                    if run('systemctl', 'is-active', '--quiet', unit)[0] == 0), None)
    if not service or not SSH_POLICY.parent.is_dir():
        raise RuntimeError('An active systemd OpenSSH service with drop-in support is required.')
    content = '# RTD Simple Support\n' + POLICIES[policy]
    name = guard(kind='ssh', minutes=3, policy=policy, content=content, service=service)
    try:
        with path.open('x') as out:
            out.write(content)
        checked('sshd', '-t')
        effective = ssh_settings()

        for line in POLICIES[policy].splitlines():
            key, value = line.lower().split()
            if effective.get(key) != value:
                raise RuntimeError('Drop-in not effective. Inspect Include and Match directives.')

        checked('systemctl', 'reload', service)
        record(f'Started SSH trial {policy} {name}')
    except Exception:
        finish(name, 'undo')
        raise
    print(name)


def main(action, *args):
    """Dispatch the requested maintenance or reporting action."""
    if action == 'overview':
        print('\n'.join(render(assess(), detailed=False)))
    elif action == 'dashboard':
        report = assess()
        print(report['date'])

        for row in report['findings']:
            print('{key}\t{status:10} {title:25} {detail}\t{advice}'.format(**row))

    elif action == 'hardening':
        print('\n'.join(render(assess(args[0]))))
    elif action == 'export':
        export(*args)
    elif action == 'scan':
        return scan(args[0], args[1] == 'quarantine')
    elif action == 'quarantine':
        files = sorted((STATE / 'quarantine').glob('scan-*/*'))
        print('\n'.join(safe(p.parent.name + '/' + p.name) for p in files) or 'Quarantine empty.')
    elif action == 'release':
        release(*args)
    elif action == 'jail':
        jail(*args)
    elif action == 'timers':
        print(checked('systemctl', 'list-timers', '--all', '--no-pager', 'rtd-security-*'))
    elif action == 'latest':
        if not (STATE / 'latest.json').is_file():
            raise RuntimeError('No scheduled assessment yet. Check the timer and service status.')
        print('\n'.join(render(json.loads((STATE / 'latest.json').read_text()))))
    elif action == 'scanlog':
        if not (STATE / 'latest-scan.log').is_file():
            raise RuntimeError('No scheduled scan yet. Check the timer and service status.')
        print(safe((STATE / 'latest-scan.log').read_text()))
    elif action == 'job' and args[0] in ('av', 'check'):
        # A long /home scan must never block a timed SSH/firewall rollback.
        return run_job(args[0])
    elif action in ('grant', 'trial', 'finish', 'schedule', 'job'):
        with (private_dir(STATE) / 'lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            return {'grant': grant, 'trial': ssh_trial, 'finish': finish, 'schedule': schedule,
                    'job': run_job}[action](*args)
    else:
        details(action)


if __name__ == '__main__':
    os.umask(0o077)
    try:
        sys.exit(main(*sys.argv[1:]))
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        print('Security task not completed:', safe(str(error)), file=sys.stderr)
        sys.exit(2)
