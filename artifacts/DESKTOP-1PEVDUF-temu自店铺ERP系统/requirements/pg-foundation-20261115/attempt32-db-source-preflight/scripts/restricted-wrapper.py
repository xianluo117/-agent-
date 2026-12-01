#!/usr/bin/python3 -I
"""Fixed metadata-only inventory, loaded only by trusted restricted wrapper."""
import errno
import json
import os
import signal
import stat

PROJECT = '/www/wwwroot/temuproductanlay'
# B source config.ts local-default candidates, NOT resolved C DATA_DIR.
CANDIDATES = ('data', 'data/database', 'data/database/temu-analytics.sqlite',
              'data/images', 'data/imports', 'data/backups', 'data/temp',
              'data/zhihou-inbound-labels', 'data/zhihou-inbound-tasks')
MAX_JSON = 16384
TIMEOUT_SECONDS = 5

class DiscoveryError(Exception):
    def __init__(self, code, path, permission=None):
        self.code, self.path, self.permission = code, path, permission

class Deadline(Exception):
    pass

def parse_operation(value):
    return value if value in ('identity', 'probe', 'inventory-discovery', 'db-source-preflight') else None

def components(relative):
    # Fixed membership first: no arbitrary user path or prefix-based containment.
    if relative not in CANDIDATES:
        raise DiscoveryError('NOT_ALLOWLISTED', PROJECT)
    parts = relative.split('/')
    if any(p in ('', '.', '..') or '/' in p or '\\' in p for p in parts):
        raise DiscoveryError('INVALID_COMPONENT', PROJECT)
    return parts

def metadata(path, s):
    kind = ('symlink' if stat.S_ISLNK(s.st_mode) else 'directory' if stat.S_ISDIR(s.st_mode)
            else 'file' if stat.S_ISREG(s.st_mode) else 'other')
    return {'path': path, 'status': 'SYMLINK_NOT_FOLLOWED' if kind == 'symlink' else 'METADATA',
            'type': kind, 'uid': s.st_uid, 'gid': s.st_gid, 'mode': format(stat.S_IMODE(s.st_mode), '04o'),
            'size': s.st_size}

def same_inode(a, b):
    return (a.st_dev, a.st_ino, a.st_mode, a.st_uid, a.st_gid) == (b.st_dev, b.st_ino, b.st_mode, b.st_uid, b.st_gid)

def mapped_error(exc, path, parent):
    if exc.errno == errno.ENOENT: return DiscoveryError('ABSENT', path)
    if exc.errno in (errno.EACCES, errno.EPERM):
        return DiscoveryError('PERMISSION_DENIED', path, 'search on ' + parent + '; metadata access to exact entry')
    if exc.errno in (errno.ELOOP, errno.ENOTDIR): return DiscoveryError('NON_DIRECTORY_OR_SYMLINK', path)
    return DiscoveryError('METADATA_IO_ERROR', path)

def open_dir(parent_fd, name, path, parent_path):
    try:
        before = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        if stat.S_ISLNK(before.st_mode): raise DiscoveryError('SYMLINK_NOT_FOLLOWED', path)
        if not stat.S_ISDIR(before.st_mode): raise DiscoveryError('NOT_DIRECTORY', path)
        fd = os.open(name, os.O_PATH | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=parent_fd)
    except OSError as exc:
        raise mapped_error(exc, path, parent_path) from None
    try:
        after = os.fstat(fd)
        again = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        if not same_inode(before, after) or not same_inode(after, again):
            raise DiscoveryError('RACE_DETECTED', path)
        return fd, after
    except BaseException:
        os.close(fd)
        raise

def inspect_candidate(project_fd, relative):
    parts = components(relative)
    fd = project_fd
    opened = []
    parent_path = PROJECT
    try:
        for name in parts[:-1]:
            path = parent_path + '/' + name
            fd, _ = open_dir(fd, name, path, parent_path)
            opened.append(fd)
            parent_path = path
        path = parent_path + '/' + parts[-1]
        try:
            s = os.stat(parts[-1], dir_fd=fd, follow_symlinks=False)
        except OSError as exc:
            raise mapped_error(exc, path, parent_path) from None
        return metadata(path, s)
    finally:
        for item in reversed(opened): os.close(item)

def discover():
    root_fd = None
    opened = []
    records = []
    try:
        # Linux O_PATH needs search, not directory listing/read permission; no scandir.
        root_fd = os.open('/', os.O_PATH | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        if not stat.S_ISDIR(os.fstat(root_fd).st_mode):
            raise DiscoveryError('NOT_DIRECTORY', '/')
        fd = root_fd
        parent = ''
        for name in ('www', 'wwwroot', 'temuproductanlay'):
            path = parent + '/' + name
            fd, s = open_dir(fd, name, path, parent or '/')
            opened.append(fd)
            parent = path
        records.append(metadata(PROJECT, s))
        for relative in CANDIDATES:
            try:
                records.append(inspect_candidate(fd, relative))
            except DiscoveryError as exc:
                records.append(error_record(exc))
        return {'protocol': 1, 'operation': 'inventory-discovery', 'project': PROJECT,
                'runtimeDataDir': 'UNRESOLVED_NO_ENV_OR_CONTENT_READ',
                'candidateBasis': 'B_SOURCE_LOCAL_DEFAULT_NOT_C_RUNTIME', 'records': records}
    finally:
        for item in reversed(opened): os.close(item)
        if root_fd is not None: os.close(root_fd)

def error_record(exc):
    row = {'path': exc.path, 'status': exc.code}
    if exc.permission: row['requiredPermission'] = exc.permission
    return row

def encode(result):
    encoded = json.dumps(result, ensure_ascii=True, separators=(',', ':')) + '\n'
    if len(encoded.encode('utf-8')) > MAX_JSON:
        raise DiscoveryError('OUTPUT_LIMIT', PROJECT)
    return encoded

def emit():
    def expired(signum, frame): raise Deadline()
    previous = signal.signal(signal.SIGALRM, expired)
    signal.alarm(TIMEOUT_SECONDS)
    code = 0
    try:
        try:
            result = discover()
            if any(r['status'] not in ('METADATA', 'ABSENT') for r in result['records']): code = 2
        except DiscoveryError as exc:
            result = {'protocol': 1, 'operation': 'inventory-discovery', 'error': error_record(exc)}
            code = 2
        except Deadline:
            result = {'protocol': 1, 'operation': 'inventory-discovery', 'error': {'status': 'TIMEOUT'}}
            code = 124
        except (OSError, AttributeError):
            result = {'protocol': 1, 'operation': 'inventory-discovery', 'error': {'status': 'PLATFORM_OR_METADATA_ERROR'}}
            code = 2
        try:
            output = encode(result)
        except DiscoveryError:
            output = '{"protocol":1,"operation":"inventory-discovery","error":{"status":"OUTPUT_LIMIT"}}\n'
            code = 2
    except Deadline:
        output = '{"protocol":1,"operation":"inventory-discovery","error":{"status":"TIMEOUT"}}\n'
        code = 124
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
    print(output, end='')
    return code

"""Restricted shell: identity/probe plus fixed metadata-only discovery; no file contents."""
import os
import sys

SELF = '/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper'
# sshd invokes the configured login shell with -c <forced-command>.
if sys.argv != [SELF, '-c', SELF]:
    sys.exit(126)
if os.getuid() != 49371 or os.getgid() != 49371 or os.getgroups() not in ([], [49371]):
    sys.exit(126)
# Inlined A32 operation; fixed metadata only, no database contents.
_A32_DIR = '/www/wwwroot/temuproductanlay/data/database'
_A32_LEAVES = (('MAIN', 'temu-analytics.sqlite'), ('WAL', 'temu-analytics.sqlite-wal'), ('SHM', 'temu-analytics.sqlite-shm'))
_A32_MAX = 16384

class PreflightError(Exception):
    pass

def _a32_sig(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def _a32_leaf(fd, name):
    try:
        s = os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(s.st_mode):
        raise PreflightError('LEAF_NONREGULAR_OR_SYMLINK')
    if type(s.st_size) is not int or s.st_size < 0:
        raise PreflightError('METADATA_INVALID')
    return s

def _a32_collect(fds):
    for flag in ('O_PATH', 'O_DIRECTORY', 'O_NOFOLLOW', 'O_CLOEXEC'):
        if not hasattr(os, flag): raise PreflightError('PLATFORM_UNSUPPORTED')
    flags = os.O_PATH | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    root_before = os.lstat('/')
    fd = os.open('/', flags)
    fds.append(fd)
    root_fd = fd
    root = os.fstat(fd)
    if not stat.S_ISDIR(root.st_mode) or _a32_sig(root_before) != _a32_sig(root):
        raise PreflightError('ANCESTOR_RACE')
    bindings = []
    for name in ('www', 'wwwroot', 'temuproductanlay', 'data', 'database'):
        before = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if not stat.S_ISDIR(before.st_mode): raise PreflightError('ANCESTOR_NON_DIRECTORY_OR_SYMLINK')
        child = os.open(name, flags, dir_fd=fd)
        fds.append(child)
        current = os.fstat(child)
        again = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if _a32_sig(before) != _a32_sig(current) or _a32_sig(current) != _a32_sig(again):
            raise PreflightError('ANCESTOR_RACE')
        bindings.append((fd, name, child, current))
        fd = child
    before_files = [_a32_leaf(fd, name) for _, name in _A32_LEAVES]
    if before_files[0] is None: raise PreflightError('MAIN_ABSENT')
    # Same anchored database directory FD; never reopen via an absolute pathname.
    directory_before = os.fstat(fd)
    v = os.fstatvfs(fd)
    values = (v.f_frsize, v.f_bfree, v.f_bavail, v.f_ffree, v.f_favail)
    if any(type(x) is not int or x < 0 or x > 2**64-1 for x in values) or v.f_frsize == 0:
        raise PreflightError('STATVFS_INVALID')
    if _a32_sig(directory_before) != _a32_sig(os.fstat(fd)):
        raise PreflightError('DIRECTORY_RACE')
    # Global recheck, including absence transitions, after all three snapshots/statvfs.
    for (_, name), before in zip(_A32_LEAVES, before_files):
        after = _a32_leaf(fd, name)
        if (before is None) != (after is None) or (before is not None and _a32_sig(before) != _a32_sig(after)):
            raise PreflightError('LEAF_RACE')
    for parent, name, child, before in bindings:
        if _a32_sig(before) != _a32_sig(os.fstat(child)) or _a32_sig(before) != _a32_sig(os.stat(name, dir_fd=parent, follow_symlinks=False)):
            raise PreflightError('ANCESTOR_RACE')
    if _a32_sig(root) != _a32_sig(os.fstat(root_fd)) or _a32_sig(root) != _a32_sig(os.lstat('/')):
        raise PreflightError('ANCESTOR_RACE')
    rows = []
    for (role, name), s in zip(_A32_LEAVES, before_files):
        row = {'role': role, 'path': _A32_DIR + '/' + name, 'present': s is not None}
        if s is None: row['status'] = 'ABSENT'
        else: row.update(status='METADATA', type='regular', bytes=str(s.st_size), dev=str(s.st_dev), inode=str(s.st_ino), uid=s.st_uid, gid=s.st_gid, mode=format(stat.S_IMODE(s.st_mode), '04o'), mtimeNs=str(s.st_mtime_ns))
        rows.append(row)
    return {'protocol': 1, 'operation': 'db-source-preflight', 'status': 'OBSERVED_METADATA_ONLY', 'files': rows,
            'totalObservedFileBytes': str(sum(s.st_size for s in before_files if s is not None)),
            'sourceFilesystem': {'directory': _A32_DIR, 'dev': str(directory_before.st_dev), 'inode': str(directory_before.st_ino),
                'fragmentBytes': str(v.f_frsize), 'freeBytes': str(v.f_frsize * v.f_bfree), 'availableBytes': str(v.f_frsize * v.f_bavail),
                'freeInodes': str(v.f_ffree), 'availableInodes': str(v.f_favail), 'quota': 'UNKNOWN'},
            'writerQuiescence': 'UNPROVEN_USER_REPORT_ONLY', 'consistentBackup': 'NOT_PROVEN', 'capacitySufficient': 'NOT_PROVEN'}

def _a32_unknown(code):
    return {'protocol': 1, 'operation': 'db-source-preflight', 'status': 'UNKNOWN', 'error': code}

def _a32_preflight():
    fds = []
    result = _a32_unknown('METADATA_ERROR')
    code = 2
    previous = None
    armed = False
    close_failed = False
    def expired(signum, frame): raise Deadline()
    try:
        previous = signal.signal(signal.SIGALRM, expired)
        armed = True
        signal.alarm(5)
        result = _a32_collect(fds)
        if len((json.dumps(result, separators=(',', ':'), ensure_ascii=True) + '\n').encode('utf-8')) > _A32_MAX:
            raise PreflightError('OUTPUT_LIMIT')
        code = 0
    except Deadline:
        result, code = _a32_unknown('TIMEOUT'), 124
    except PreflightError as exc:
        result, code = _a32_unknown(str(exc)), 2
    except (OSError, AttributeError, ValueError, OverflowError):
        result, code = _a32_unknown('PLATFORM_OR_METADATA_ERROR'), 2
    finally:
        # Disarm before cleanup; attempt EVERY close and do not publish before cleanup.
        if armed:
            try: signal.alarm(0)
            except BaseException: close_failed = True
        for fd in reversed(fds):
            try: os.close(fd)
            except BaseException: close_failed = True
        if armed:
            try: signal.signal(signal.SIGALRM, previous)
            except BaseException: close_failed = True
    if close_failed: result, code = _a32_unknown('CLOSE_FAILED'), 2
    output = json.dumps(result, separators=(',', ':'), ensure_ascii=True) + '\n'
    if len(output.encode('utf-8')) > _A32_MAX:
        output, code = json.dumps(_a32_unknown('OUTPUT_LIMIT'), separators=(',', ':')) + '\n', 2
    print(output, end='')
    return code

command = os.environ.get('SSH_ORIGINAL_COMMAND', '')
os.environ.clear()
if command == 'identity':
    print('channel=pg-channel-20261116-attempt15')
    print('uid=49371 gid=49371')
    print('hostname=' + os.uname().nodename)
elif command == 'db-source-preflight':
    sys.exit(_a32_preflight())
elif command == 'probe':
    print('channel=pg-channel-20261116-attempt15 protocol=1 identity,probe only')
elif command == 'inventory-discovery':
    sys.exit(emit())
else:
    # Do not echo attacker-controlled arguments or environment.
    sys.exit(126)
