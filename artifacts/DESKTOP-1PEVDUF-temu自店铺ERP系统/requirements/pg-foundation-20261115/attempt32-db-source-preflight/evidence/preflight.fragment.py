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
