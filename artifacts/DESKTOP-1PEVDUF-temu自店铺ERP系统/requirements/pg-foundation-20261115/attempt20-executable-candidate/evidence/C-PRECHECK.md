# C受控执行前检：mail父模式不满足已审脚本，前置停止

根 m01353 授权新stage /var/lib/pg-channel-a20-stage-20261116-1354、一次check/apply/check；本次先完成身份/专属资源/配置/mail精确元数据只读前检。未创建stage、未上传、未执行apply、未修改任何C状态，无需回滚。

原生ssh.exe 使用实际C配置、BatchMode=yes、StrictHostKeyChecking=yes。第一次传输引号导致Python SyntaxError（未运行脚本）；修正为base64 stdin无嵌套双引号后exit0。未重试认证或更改host trust。

实际返回：hostname kvm17711，euid/egid0；/、/var、/var/lib均0:0 0755。新stage不存在；专用channel tree不存在；getpwnam/getpwuid/getgrnam/getgrgid均缺失（name pgb_a15_5a6fa776，ID49371）。

HOST_PUBLIC与既有pin一致：ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAICaP2vMSF817Rm43nbHsSnmSF33+FO+lrz6ACwQ4CLXV root@kvm17711。

ssh.service MainPID3230661；ExecStart /usr/sbin/sshd -D $SSHD_OPTS；EnvironmentFiles /etc/default/ssh optional；FragmentPath /lib/systemd/system/ssh.service；文件SSHD_OPTS为空。配置Include仅/etc/ssh/sshd_config:12 /etc/ssh/sshd_config.d/*.conf，无Match。sshd -T -f默认配置exit0：port2243 usepam/pubkey/password/strictmodes yes，kbdinteractive no，forcecommand/chroot/trustedCA/principals/keycommand none，authorizedkeys .ssh/authorized_keys .ssh/authorized_keys2，authenticationmethods any，permituserenvironment no，无allow/deny过滤。与旧前检必要字段相同；磁盘配置不是daemon已加载证明。

精确mail元数据：
- / root0:0 0755
- /var root0:0 0755
- /var/spool root0:0 0755
- /var/mail uid0 gid8 mode02775，真实目录
- /var/spool/mail uid0 gid0 mode0777，symlink ../mail
- /var/mail/pgb_a15_5a6fa776 ABSENT
- /var/spool/mail/pgb_a15_5a6fa776 ABSENT

已审脚本 mail_snapshot 第106–107行拒绝真实父目录 st_mode & 0o022；02775 & 0022 = 0020，因此将触发 MAIL_PARENT_UNTRUSTED_TYPE_OR_WRITE_MODE。已获得足够前置事实，不为制造预期失败额外创建stage或执行apply。未chmod/chown系统mail父、未读取mail内容、未放宽脚本、未自动rollback。当前实际外部阻塞需根决定后续精确范围。B agent/认证不重试，数据通道仍未建立，生产项目未读取导出。
