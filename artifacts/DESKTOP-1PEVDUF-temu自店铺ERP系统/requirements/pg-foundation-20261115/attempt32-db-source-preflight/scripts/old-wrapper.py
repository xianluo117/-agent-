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
    return value if value in ('identity', 'probe', 'inventory-discovery') else None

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
command = os.environ.get('SSH_ORIGINAL_COMMAND', '')
os.environ.clear()
if command == 'identity':
    print('channel=pg-channel-20261116-attempt15')
    print('uid=49371 gid=49371')
    print('hostname=' + os.uname().nodename)
elif command == 'probe':
    print('channel=pg-channel-20261116-attempt15 protocol=1 identity,probe only')
elif command == 'inventory-discovery':
    sys.exit(emit())
else:
    # Do not echo attacker-controlled arguments or environment.
    sys.exit(126)
