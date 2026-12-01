# Exact original-bundle rollback — verified complete

Root explicitly approved failed dedicated configuration cleanup. Existing stage retained at /var/lib/pg-channel-a15-stage-20261116-1315. No business paths, globalconfig, keys/agent or services modified.

Preconditions independently rechecked: exact user/UID absent; exact group name/GID49371 same empty-members group; no /proc UID49371 processes; original stage3 hashes match. Original provision check verified receipt-owned tree/content/modes/noextras and state partial.

Commands and actual stdout, wholeSSH exit0:
```
rollback_preconditions_verified
state=partial; no remote connectivity or business validation
rolled back dedicated channel only; audit history retained
state=absent; no remote connectivity or business validation
absent pgb_a15_5a6fa776
absent 49371
absent pgb_a15_5a6fa776
absent 49371
dedicated_tree_absent_stage_retained
```

Executed original `/usr/bin/python3 -I provision.py rollback --approved LEAD-REVIEWED-EXACT-BUNDLE` between check/check. Four absent lines correspond passwd name/uid then group name/gid. Verified os.path.lexists dedicated tree false. Expected spwd DeprecationWarning only. No userdel invoked because no dedicated user existed; only taskgroup and owned exacttree removed by reviewed code. Audit history/account utility backups remain; no full account-database restoration claim. Production business untouched.

C currentstate NOT_PROVISIONED_CLEAN_OWNED_RESOURCES_REMOVED; stage remains for audit. B new static repair pending, no new apply approved or attempted. Root should not give interactive channel acceptance commands as usable until new independently reviewed configuration successfully applied.
