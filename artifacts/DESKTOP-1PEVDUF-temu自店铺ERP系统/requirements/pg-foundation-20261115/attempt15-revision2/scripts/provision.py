#!/usr/bin/python3 -I
"""REVIEW ONLY. Run as existing A root after exact lead approval, never via sudo.
Usage: python3 -I provision.py check|apply|rollback --approved LEAD-REVIEWED-EXACT-BUNDLE
Place PUBLICkey.pub and restricted-wrapper.py alongside this file first.
check is read-only; apply/rollback require the approval token (not authorization itself).
Linux prerequisites must already exist; nothing is installed or sshd-configured.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import pwd
import grp
import stat
import subprocess
import sys

USER = 'pgb_a15_5a6fa776'
ID = 49371
ROOT = Path('/var/lib/pg-channel-a15-5a6fa776')
SHELL = str(ROOT / 'restricted-wrapper')
TAG = 'pg-channel-20261116-attempt15-5a6fa776'
HERE = Path(__file__).resolve().parent

def fail(message):
    raise RuntimeError(message)

def run(argv):
    subprocess.run(argv, check=True, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   env={'PATH': '/usr/sbin:/usr/bin:/sbin:/bin', 'LC_ALL': 'C'})

def entry(path, mode, data=None):
    s = path.lstat()
    if s.st_uid != 0 or s.st_gid != 0 or stat.S_IMODE(s.st_mode) != mode:
        fail('Ownership/mode drift: ' + str(path))
    if data is None:
        if not stat.S_ISDIR(s.st_mode): fail('Expected real directory')
    elif not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or path.read_bytes() != data:
        fail('Content/type/link drift: ' + str(path))

def trusted_parent(path):
    s = path.lstat()
    if not stat.S_ISDIR(s.st_mode) or s.st_uid != 0 or s.st_mode & 0o022:
        fail('Untrusted ancestor: ' + str(path))

def lookup(fn, value):
    try: return fn(value)
    except KeyError: return None

def accounts():
    p = lookup(pwd.getpwnam, USER)
    g = lookup(grp.getgrnam, USER)
    pi = lookup(pwd.getpwuid, ID)
    gi = lookup(grp.getgrgid, ID)
    if p is not None:
        if p.pw_uid != ID or p.pw_gid != ID or p.pw_dir != str(ROOT) or p.pw_shell != SHELL or p.pw_gecos != TAG:
            fail('Account collision/drift')
        if pi != p: fail('UID collision')
        memberships = [x.gr_name for x in grp.getgrall() if USER in x.gr_mem]
        if memberships: fail('Supplementary groups forbidden')
        # Read ONLY this dedicated account shadow entry; never print its value.
        import spwd
        s = spwd.getspnam(USER)
        if not s.sp_pwdp.startswith('!'): fail('Password is not locked')
    elif pi is not None: fail('UID collision')
    if g is not None:
        if g.gr_gid != ID or g.gr_mem or gi != g: fail('Group collision/drift')
    elif gi is not None: fail('GID collision')
    return p, g

def build():
    raw = (HERE / 'PUBLICkey.pub').read_bytes()
    fields = raw.decode('ascii').strip().split()
    if len(fields) not in (2, 3) or fields[0] != 'ssh-ed25519' or b'\n' in raw.rstrip(b'\r\n'):
        fail('Exactly one public ED25519 key required')
    wire = base64.b64decode(fields[1], validate=True)
    if len(wire) != 51 or wire[:19] != b'\x00\x00\x00\x0bssh-ed25519\x00\x00\x00\x20':
        fail('Invalid ED25519 wire encoding')
    wrapper = (HERE / 'restricted-wrapper.py').read_bytes()
    if b'\r' in wrapper or not wrapper.startswith(b'#!/usr/bin/python3 -I\n'):
        fail('Wrapper must be LF and isolated Python')
    auth = ('restrict,command="' + SHELL + '",no-agent-forwarding,no-port-forwarding,no-X11-forwarding,no-pty,no-user-rc ssh-ed25519 ' + fields[1] + ' ' + TAG + '\n').encode('ascii')
    files = {'restricted-wrapper': (0o755, wrapper), '.ssh/authorized_keys': (0o644, auth)}
    receipt = {'tag': TAG, 'revision': 2, 'uid': ID, 'gid': ID, 'user': USER,
               'directories': {'.': {'uid': 0, 'gid': 0, 'mode': '0755'},
                               '.ssh': {'uid': 0, 'gid': 0, 'mode': '0755'}},
               'receiptMode': '0600',
               'files': {k: {'sha256': hashlib.sha256(v[1]).hexdigest(),
                             'bytes': len(v[1]), 'mode': format(v[0], '04o'),
                             'uid': 0, 'gid': 0} for k, v in files.items()}}
    files['receipt.json'] = (0o600, (json.dumps(receipt, sort_keys=True) + '\n').encode())
    return files

def inspect(files):
    p, g = accounts()
    if not os.path.lexists(ROOT):
        if p or g: fail('Preexisting account/group without owned receipt; preserve it')
        return 'absent'
    entry(ROOT, 0o755)
    # A receipt is written before any account changes. Without an exact receipt,
    # nothing is adopted, overwritten, removed, or repaired.
    entry(ROOT / 'receipt.json', *files['receipt.json'])
    allowed = {'receipt.json', 'restricted-wrapper', '.ssh', '.ssh/authorized_keys'}
    seen = set()
    for parent, dirs, names in os.walk(ROOT, followlinks=False):
        for name in dirs + names:
            rel = str((Path(parent) / name).relative_to(ROOT))
            if rel not in allowed: fail('Unexpected path: preserve tree')
            seen.add(rel)
            if rel == '.ssh': entry(ROOT / rel, 0o755)
            else: entry(ROOT / rel, *files[rel])
    complete = seen == allowed and p is not None and g is not None
    return 'complete' if complete else 'partial'

def write_new(path, mode, data):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, 'wb') as f:
        # Exact modes on this newly created inode only, despite umask 077.
        os.fchmod(f.fileno(), mode)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['check', 'apply', 'rollback'])
    parser.add_argument('--approved')
    parser.add_argument('--channel-config-reviewed', action='store_true',
                        help='Acknowledge separately approved effective sshd/PAM channel review; not an authorization')
    args = parser.parse_args()
    if os.geteuid() != 0: fail('Existing A root identity required; no sudo')
    if args.mode != 'check' and args.approved != 'LEAD-REVIEWED-EXACT-BUNDLE':
        fail('Lead review gate not acknowledged')
    if args.mode == 'apply' and not args.channel_config_reviewed:
        fail('Effective sshd/PAM channel-only precheck must be reviewed before apply')
    for path in (Path('/'), Path('/var'), Path('/var/lib')): trusted_parent(path)
    for tool in ('/usr/sbin/useradd', '/usr/sbin/groupadd', '/usr/sbin/userdel', '/usr/sbin/groupdel', '/usr/bin/python3'):
        if not os.path.isfile(tool) or not os.access(tool, os.X_OK): fail('Missing existing prerequisite: ' + tool)
    # Serialize cooperating invocations with an advisory lock on existing parent;
    # no lock-file creation, no deletion of a possibly foreign lock.
    import fcntl
    fd = os.open('/var/lib', os.O_RDONLY | os.O_DIRECTORY)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    os.umask(0o077)
    # Python 3.13 removed spwd. Refuse BEFORE mutation; no install or shadow dump fallback.
    try:
        import spwd
    except ImportError:
        fail('Required spwd unavailable (including Python 3.13+); no changes permitted')
    files = build()
    state = inspect(files)
    if args.mode == 'check':
        print('state=' + state + '; no remote connectivity or business validation')
        return
    if args.mode == 'apply':
        if state == 'complete':
            print('already complete; no changes')
            return
        if state == 'partial': fail('Partial transaction: review then rollback; no automatic adoption')
        # No unrelated administrator may mutate this account/UID/tree concurrently.
        # mkdir and O_EXCL guarantee filesystem collisions fail closed.
        ROOT.mkdir(mode=0o755)
        os.chmod(ROOT, 0o755)
        write_new(ROOT / 'receipt.json', *files['receipt.json'])
        (ROOT / '.ssh').mkdir(mode=0o755)
        os.chmod(ROOT / '.ssh', 0o755)
        write_new(ROOT / 'restricted-wrapper', *files['restricted-wrapper'])
        os.chmod(ROOT / 'restricted-wrapper', 0o755)
        write_new(ROOT / '.ssh/authorized_keys', *files['.ssh/authorized_keys'])
        run(['/usr/sbin/groupadd', '--gid', str(ID), USER])
        run(['/usr/sbin/useradd', '--uid', str(ID), '--gid', USER, '--no-create-home',
             '--no-user-group', '--no-log-init', '--home-dir', str(ROOT), '--shell', SHELL,
             '--comment', TAG, '--password', '!', '--key', 'CREATE_MAIL_SPOOL=no',
             '--key', 'SUB_UID_COUNT=0', '--key', 'SUB_GID_COUNT=0', USER])
        if inspect(files) != 'complete': fail('Postcondition failed; preserve state for review')
        print('provisioned; SSH authentication still unverified')
        return
    if state == 'absent':
        print('already absent; no changes')
        return
    # inspect verified ownership, bytes, locked account, groups and no extra paths.
    # Never kill sessions/processes and never use userdel -r / recursive rm.
    p, g = accounts()
    if p:
        # Refuse active processes, without reading command lines or environment.
        for proc in Path('/proc').iterdir():
            if proc.name.isdigit():
                try:
                    if proc.stat().st_uid == ID: fail('Dedicated UID still has processes; rollback refused')
                except FileNotFoundError: pass
        run(['/usr/sbin/userdel', USER])
    if lookup(grp.getgrnam, USER): run(['/usr/sbin/groupdel', USER])
    # Deletion targets are constants under ROOT, individually validated above.
    for rel in ('.ssh/authorized_keys', 'restricted-wrapper'):
        path = ROOT / rel
        if os.path.lexists(path):
            entry(path, *files[rel])
            path.unlink()
    if os.path.lexists(ROOT / '.ssh'): (ROOT / '.ssh').rmdir()
    entry(ROOT / 'receipt.json', *files['receipt.json'])
    (ROOT / 'receipt.json').unlink()
    ROOT.rmdir()
    print('rolled back dedicated channel only; audit history retained')

if __name__ == '__main__':
    try: main()
    except Exception as exc:
        print('REFUSED: ' + str(exc), file=sys.stderr)
        sys.exit(1)
