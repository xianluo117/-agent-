# Installed Debian useradd documentation — approved read-only evidence

C host kvm17711 installed passwd package 1:4.13+dfsg1-1+deb12u2; /usr/share/man/man8/useradd.8.gz read with Python gzip, no account utility executed. Native SSH BatchMode+StrictHostKeyChecking yes, exit0.

- man raw lines205–213: `-K, --key KEY=VALUE` overrides `/etc/login.defs` defaults (UID_MIN, UID_MAX, UMASK, PASS_MAX_DAYS and others).
- 534–536: parameter CREATE_MAIL_SPOOL in `/etc/default/useradd` determines whether mail spool should be created.
- `/etc/login.defs` CREATE_MAIL_SPOOL matches0; `/etc/default/useradd:36` only `# CREATE_MAIL_SPOOL=no` (comment, not active no).
- man307–334: `-r, --system` creates systemaccount, no shadowaging, automatically chosen IDs use SYS_UID_MIN/MAX; no automatic home creation regardless CREATE_HOME; no subuid/subgid updates unless `-F` requested.
- man139–147: `-F, --add-subids-for-system` opts system accounts into subordinate updates.

Inference: original `--key CREATE_MAIL_SPOOL=no` addresses the wrong config namespace; remove it in revised candidate. Original stderr discarded, so no claim this is uniquely proven cause of actual exit3. Zero SUB_* overrides are documented keys; their actual effect/culpability remains unresolved and no production experiment permitted.

Explicit UID49371 with --system compatibility and mailspool behavior require credible implementation evidence or isolated real-tool test, not mocked command assertions. Comments/defaults do not establish no spool. New candidate must retain fixed UID/GID/home/shell/no-create-home/no-user-group/no-log-init/password!, omit -F, omit invalid/unneeded overrides. No global default edits. Current C channel absent after verified rollback; retained stage untouched. Static repair in progress on B.

Additional approved readonly installed `/usr/sbin/useradd` printable marker extraction returned `%s warning: %s's uid %d is greater than SYS_UID_MAX %d`, CREATE_MAIL_SPOOL= and defaults formatting string. This is auxiliary implementation evidence, not compatible-runtime proof, not proof of mailbox suppression. No useradd execution. Root accepted that final repair may list unknown mailbox behavior and monitoring/rollback scope rather than continue indefinite source searches. Root's next recommendation is remove incorrect -K and all subordinate overrides, use --system with pinned UID and existing minimalflags, no -F. No next apply authorized yet.
