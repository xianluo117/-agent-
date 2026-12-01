import os,stat
p='/var/lib/pg-channel-a21-stage-20261116-1412'
assert os.geteuid()==os.getegid()==0
for x in ('/','/var','/var/lib'):
 s=os.lstat(x);assert stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022
assert not os.path.lexists(p)
os.mkdir(p,0o700)
s=os.lstat(p);assert s.st_uid==s.st_gid==0 and stat.S_IMODE(s.st_mode)==0o700
print('STAGE_CREATED',p)
