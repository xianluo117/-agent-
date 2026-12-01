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

def useradd_argv():
    # Candidate: system semantics with pinned ID; never --add-subids-for-system.
    return ['/usr/sbin/useradd', '--system', '--uid', str(ID), '--gid', USER,
            '--no-create-home', '--no-user-group', '--no-log-init',
            '--home-dir', str(ROOT), '--shell', SHELL, '--comment', TAG,
            '--password', '!', USER]

def safe_diagnostic(data):
    # Fixed labels only: never relay raw stderr, argv, paths or credential values.
    text = data[:4096].decode('ascii', errors='ignore').lower()
    labels = []
    for needle, label in (
        ('invalid argument', 'INVALID_ARGUMENT'),
        ('invalid configuration', 'INVALID_CONFIGURATION'),
        ('cannot lock', 'ACCOUNT_DATABASE_LOCK_FAILURE'),
        ('already exists', 'IDENTITY_COLLISION'),
        ('permission denied', 'PERMISSION_DENIED'),
        ('sys_uid_max', 'PINNED_UID_OUTSIDE_SYSTEM_AUTO_RANGE'),
        ('subordinate', 'SUBORDINATE_ID_DIAGNOSTIC'),
    ):
        if needle in text: labels.append(label)
    return ','.join(labels) if labels else 'UNCLASSIFIED_STDERR_REDACTED'

def run(argv):
    allowed = [useradd_argv(), ['/usr/sbin/groupadd', '--gid', str(ID), USER],
               ['/usr/sbin/userdel', USER], ['/usr/sbin/groupdel', USER]]
    if argv not in allowed: fail('Account tool invocation not in exact allowlist')
    tool = Path(argv[0]).name
    try:
        # Future Linux only. Isolated local tests replace Popen, never spawn tools.
        # Drain in bounded chunks; retain at most 4096 bytes in memory, never on disk.
        with subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE,
                              env={'PATH': '/usr/sbin:/usr/bin:/sbin:/bin', 'LC_ALL': 'C'}) as proc:
            retained = bytearray()
            truncated = False
            while True:
                chunk = proc.stderr.read(256)
                if not chunk: break
                room = 4096 - len(retained)
                retained.extend(chunk[:room])
                if len(chunk) > room: truncated = True
            code = proc.wait()
    except OSError:
        fail('Account tool ' + tool + ': launch/IO failure; details redacted')
    if code != 0 or retained:
        diagnostic = ('tool=' + tool + ' exit=' + str(code) + ' stderr=' +
                      (safe_diagnostic(retained) if retained else 'EMPTY') +
                      ' truncated=' + str(truncated).lower())
        if code != 0: fail(diagnostic)
        print('NOTICE: ' + diagnostic, file=sys.stderr)

def mail_snapshot():
    """Finite lstat/readlink metadata only; never resolve arbitrary symlink targets."""
    parents = ('/', '/var', '/var/spool', '/var/mail', '/var/spool/mail')
    meta = {}
    mapping = {}
    for name in parents:
        try:
            s = os.lstat(name)
        except OSError:
            fail('MAIL_PARENT_METADATA_UNAVAILABLE')
        if s.st_uid != 0:
            fail('MAIL_PARENT_NOT_ROOT_OWNED')
        target = None
        if name == '/var/spool/mail':
            if not stat.S_ISLNK(s.st_mode):
                fail('MAIL_ALIAS_REQUIRED')
            try:
                target = os.readlink(name)
            except OSError:
                fail('MAIL_ALIAS_METADATA_UNAVAILABLE')
            if target != '../mail':
                fail('MAIL_ALIAS_UNKNOWN')
            mapping[name] = '/var/mail'
        elif stat.S_ISLNK(s.st_mode):
            fail('MAIL_ALIAS_UNKNOWN')
        elif name == '/var/mail' and s.st_mode & 0o022:
            # Exact exception ONLY for this real directory. Never enumerate mail members.
            if not stat.S_ISDIR(s.st_mode) or s.st_gid != 8 or stat.S_IMODE(s.st_mode) != 0o2775:
                fail('MAIL_PARENT_EXCEPTION_MISMATCH')
            try:
                mail_gid = grp.getgrnam('mail').gr_gid
            except (KeyError, OSError):
                fail('MAIL_GROUP_LOOKUP_FAILED')
            if mail_gid != 8:
                fail('MAIL_GROUP_GID_MISMATCH')
        elif not stat.S_ISDIR(s.st_mode) or s.st_mode & 0o022:
            fail('MAIL_PARENT_UNTRUSTED_TYPE_OR_WRITE_MODE')
        meta[name] = (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid, target)
    if len(mapping) > 1:
        fail('MAIL_ALIAS_CYCLE_OR_CHAIN')
    # Alias target was already lstat-verified as a real trusted directory above.
    # Deduplicate by parent inode identity; keep logical-path equivalence in meta.
    absent = []
    seen = set()
    present = False
    for parent in ('/var/mail', '/var/spool/mail'):
        canonical = mapping.get(parent, parent)
        identity = meta[canonical][:2]
        if identity in seen:
            continue
        seen.add(identity)
        path = canonical + '/' + USER
        try:
            os.lstat(path)
        except FileNotFoundError:
            absent.append(identity)
        except OSError:
            fail('MAIL_PATH_METADATA_UNAVAILABLE')
        else:
            # Any inode, including dangling symlink/directory/empty file, is a collision.
            present = True
    # Recheck parent identities/mapping without following new links after observation.
    for name in parents:
        try:
            s = os.lstat(name)
            target = os.readlink(name) if stat.S_ISLNK(s.st_mode) else None
        except OSError:
            fail('MAIL_PARENT_RECHECK_UNAVAILABLE')
        if meta[name] != (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid, target):
            fail('MAIL_PARENT_CHANGED')
    if meta['/var/mail'][2] & 0o022:
        try:
            if grp.getgrnam('mail').gr_gid != 8:
                fail('MAIL_GROUP_GID_MISMATCH')
        except (KeyError, OSError):
            fail('MAIL_GROUP_LOOKUP_FAILED')
    if present:
        fail('MAIL_PATH_PRESENT_ROOT_REVIEW_REQUIRED_NO_AUTODELETE')
    return meta, tuple(sorted(absent))

def useradd_with_mail_postcheck(baseline):
    primary = None
    try:
        run(useradd_argv())
    except BaseException as exc:
        primary = exc
        raise
    finally:
        try:
            if mail_snapshot() != baseline:
                fail('MAIL_MAPPING_CHANGED_AFTER_USERADD')
        except BaseException:
            if primary is None:
                raise
            # Do not mask primary account-tool failure, even if reporting fails.
            try:
                print('SECONDARY: MAIL_POSTCHECK_FAILED_ROOT_REVIEW_REQUIRED_NO_AUTODELETE', file=sys.stderr)
            except BaseException:
                pass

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
    if s.st_mode & stat.S_ISGID and s.st_gid != 0:
        fail('Setgid parent could inherit nonzero GID; no mutation: ' + str(path))

def require_root_ids():
    if os.geteuid() != 0 or os.getegid() != 0:
        fail('Effective UID and GID must both be 0; no mutation permitted')

def creation_parent(path):
    require_root_ids()
    trusted_parent(path)

def require_new_root_inode(s):
    if s.st_uid != 0 or s.st_gid != 0:
        fail('New inode UID/GID is not 0:0; preserve state, no account mutation')

def mkdir_new(path):
    creation_parent(path.parent)
    path.mkdir(mode=0o755)
    s = path.lstat()
    require_new_root_inode(s)
    if not stat.S_ISDIR(s.st_mode): fail('New directory type mismatch')
    # Change mode only after ownership verification, never repair ownership/ancestors.
    os.chmod(path, 0o755)
    entry(path, 0o755)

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
    receipt = {'tag': TAG, 'revision': 3, 'uid': ID, 'gid': ID, 'user': USER,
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

def verify_all_filesystem(files):
    entry(ROOT, 0o755)
    entry(ROOT / '.ssh', 0o755)
    expected = {'receipt.json', 'restricted-wrapper', '.ssh', '.ssh/authorized_keys'}
    seen = set()
    def walk_error(error):
        fail('Cannot verify complete channel filesystem')
    for parent, dirs, names in os.walk(ROOT, followlinks=False, onerror=walk_error):
        for name in dirs + names:
            rel = str((Path(parent) / name).relative_to(ROOT))
            if rel not in expected: fail('Unexpected channel filesystem entry')
            seen.add(rel)
            if rel == '.ssh': entry(ROOT / rel, 0o755)
            else: entry(ROOT / rel, *files[rel])
    if seen != expected: fail('Incomplete channel filesystem; no account mutation')

def write_new(path, mode, data):
    creation_parent(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, 'wb') as f:
        s = os.fstat(f.fileno())
        require_new_root_inode(s)
        if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1: fail('New file type/link mismatch')
        # Exact modes on this newly created inode only, despite umask 077.
        os.fchmod(f.fileno(), mode)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
        require_new_root_inode(os.fstat(f.fileno()))
    entry(path, mode, data)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['check', 'apply', 'rollback'])
    parser.add_argument('--approved')
    parser.add_argument('--channel-config-reviewed', action='store_true',
                        help='Acknowledge separately approved effective sshd/PAM channel review; not an authorization')
    args = parser.parse_args()
    require_root_ids()  # R2: before mkdir/open-create/chmod/account operations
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
    # Before any channel filesystem/account mutation; also gate complete no-op apply.
    mail_baseline = mail_snapshot() if args.mode == 'apply' else None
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
        mkdir_new(ROOT)
        write_new(ROOT / 'receipt.json', *files['receipt.json'])
        mkdir_new(ROOT / '.ssh')
        write_new(ROOT / 'restricted-wrapper', *files['restricted-wrapper'])
        write_new(ROOT / '.ssh/authorized_keys', *files['.ssh/authorized_keys'])
        # Full tree UID/GID/modes/types/content/set verification BEFORE either account tool.
        require_root_ids()
        verify_all_filesystem(files)
        p, g = accounts()
        if p is not None or g is not None: fail('Concurrent account collision; preserve state')
        run(['/usr/sbin/groupadd', '--gid', str(ID), USER])
        require_root_ids()
        verify_all_filesystem(files)
        useradd_with_mail_postcheck(mail_baseline)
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
