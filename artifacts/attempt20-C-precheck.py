import os,stat,pwd,grp,json,subprocess,glob,shlex
stage='/var/lib/pg-channel-a20-stage-20261116-1354'
assert os.geteuid()==0 and os.getegid()==0
print('IDENTITY',os.uname().nodename,os.geteuid(),os.getegid())
for p in ['/','/var','/var/lib']:
 s=os.lstat(p);print('STAGE_PARENT',p,s.st_uid,s.st_gid,oct(stat.S_IMODE(s.st_mode)));assert stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022
assert not os.path.lexists(stage),'STAGE_COLLISION'
for f,v in [(pwd.getpwnam,'pgb_a15_5a6fa776'),(pwd.getpwuid,49371),(grp.getgrnam,'pgb_a15_5a6fa776'),(grp.getgrgid,49371)]:
 try:f(v)
 except KeyError:print('NSS_ABSENT',f.__name__,v)
 else:raise RuntimeError('IDENTITY_COLLISION')
assert not os.path.lexists('/var/lib/pg-channel-a15-5a6fa776'),'CHANNEL_TREE_PRESENT'
print('HOST_PUBLIC',open('/etc/ssh/ssh_host_ed25519_key.pub').read().strip())
r=subprocess.run(['systemctl','show','ssh.service','-p','ExecStart','-p','EnvironmentFiles','-p','MainPID','-p','FragmentPath'],text=True,capture_output=True,check=True);print(r.stdout.strip())
for line in open('/etc/default/ssh'):
 if line.strip().startswith('SSHD_OPTS='):
  print('SSHD_OPTS',line.strip());assert shlex.split(line.strip().split('=',1)[1]) in [[],['']]
seen=set()
def config(p):
 if p in seen:return
 seen.add(p)
 for n,line in enumerate(open(p),1):
  a=shlex.split(line,comments=True)
  if not a:continue
  if a[0].lower()=='match':raise RuntimeError('NEW_MATCH_REQUIRES_REVIEW')
  if a[0].lower()=='include':
   print('CONFIG_INCLUDE',p,n,' '.join(a[1:]))
   for pat in a[1:]:
    for q in glob.glob(pat if pat.startswith('/') else '/etc/ssh/'+pat):config(q)
config('/etc/ssh/sshd_config')
r=subprocess.run(['/usr/sbin/sshd','-T','-f','/etc/ssh/sshd_config'],text=True,capture_output=True,check=True)
keys={'port','usepam','pubkeyauthentication','passwordauthentication','kbdinteractiveauthentication','authenticationmethods','strictmodes','authorizedkeysfile','authorizedkeyscommand','authorizedkeyscommanduser','authorizedprincipalsfile','authorizedprincipalscommand','trustedusercakeys','forcecommand','chrootdirectory','permituserenvironment','allowusers','denyusers','allowgroups','denygroups'}
for line in r.stdout.splitlines():
 if line.split()[0] in keys:print('SSHD_EFFECTIVE',line)
for p in ['/','/var','/var/spool','/var/mail','/var/spool/mail','/var/mail/pgb_a15_5a6fa776','/var/spool/mail/pgb_a15_5a6fa776']:
 try:s=os.lstat(p)
 except FileNotFoundError:print('MAIL_META',p,'ABSENT')
 else:print('MAIL_META',p,s.st_uid,s.st_gid,oct(stat.S_IMODE(s.st_mode)),'symlink='+os.readlink(p) if stat.S_ISLNK(s.st_mode) else 'inode')
print('PRECHECK_READONLY_COMPLETE')
