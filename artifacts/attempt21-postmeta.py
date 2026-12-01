import os,stat,pwd,grp,json
u=pwd.getpwnam('pgb_a15_5a6fa776');g=grp.getgrnam('pgb_a15_5a6fa776')
print('ACCOUNT',u.pw_name,u.pw_uid,u.pw_gid,u.pw_dir,u.pw_shell)
print('GROUP',g.gr_name,g.gr_gid)
for p in ['/var/lib/pg-channel-a21-stage-20261116-1412','/var/lib/pg-channel-a15-5a6fa776','/var/lib/pg-channel-a15-5a6fa776/.ssh','/var/lib/pg-channel-a15-5a6fa776/.ssh/authorized_keys','/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper','/var/lib/pg-channel-a15-5a6fa776/receipt.json','/var/mail','/var/spool/mail','/var/mail/pgb_a15_5a6fa776','/var/spool/mail/pgb_a15_5a6fa776']:
 try:s=os.lstat(p)
 except FileNotFoundError:print('META',p,'ABSENT')
 else:print('META',p,s.st_uid,s.st_gid,oct(stat.S_IMODE(s.st_mode)),s.st_dev,s.st_ino,os.readlink(p) if stat.S_ISLNK(s.st_mode) else '')
