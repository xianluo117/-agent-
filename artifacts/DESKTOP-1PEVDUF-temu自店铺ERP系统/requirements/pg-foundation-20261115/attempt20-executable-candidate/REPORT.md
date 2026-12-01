# attempt20-executable-candidate — 可执行修订，尚待独审及根实读；未获C执行授权

任务 pg-channel-20261116；需求 pg-foundation-20261115；空间 D:\Code\temuproductanlay-pg-foundation-20261115；分支 req/pg-foundation-20261115；session-5a6fa776-c573-43c6-8dae-463872d35d4f。

用户交接：独审c41 turn3对attempt19双禁creation-disabled静态版STATIC_ACCEPT无blocker，review仍收尾。本轮不读取/改写其正在收尾的review目录，不与其并写；旧结论不等于本可执行版验收。仅在新attempt20目录写入。技能目录已匹配：浏览器、ACL诊断、antd模态框均不适用；workspace及已查祖先未发现AGENTS。没有新增选型/research/websearch。

## 实施范围
移除main apply和run(useradd/groupadd)双硬禁，保留LEAD-REVIEWED-EXACT-BUNDLE显式审批token及--channel-config-reviewed门。token只是已审批声明，不产生授权。root effective UID/GID0、可信祖先/禁止非0 setgid继承、每个新inode0:0和创建账户前完整filesystem校验、exact account-tool allowlist、receipt/collision/check/rollback均保留。run仅执行四种固定argv，不提供任意shell；内部Python函数不是抵御有权修改脚本的root的安全边界。

useradd仍为 --system --uid49371 --gid pgb_a15_5a6fa776，固定账户、home/shell/comment、password!，no-create-home/no-user-group/no-log-init，无任何-K/--key、无-F/--add-subids-for-system、无全局默认修改。A已观察的installed man支持system不自动创建home且无-F不分配subids；不把highUID warning字符串或mock当成真实执行证明。既有spwd缺失即拒绝及sshd/PAM门保留；locked ! 可能拒绝pubkey，不保证登录。

脚本/publickey/wrapper同处scripts/，HERE查找不变。wrapper和PUBLICkey.pub与attempt16逐字节相同；public fingerprint沿用已验证SHA256:o6WOIZEOEZmDiV30GLvHbTTA0ESdX3U6x8nrSAqgFgo。不访问私钥/agent，不重新验key。receipt仍为原revision3 schema和内容，不扩大归属或自动收养旧state。

## mail精确白名单与算法
仅两叶路径：
- /var/mail/pgb_a15_5a6fa776
- /var/spool/mail/pgb_a15_5a6fa776

必要父元数据严格限定 /、/var、/var/spool、/var/mail、/var/spool/mail。只有lstat和readlink（读取链接元数据，非mail内容）；不调用exists/lexists掩盖异常，不resolve未知链接，不遍历目录，不读取/哈希/复制mail，不删除mail。

真实父目录必须root-owned且无group/other写位；这是严格failclosed规则，若实际mail父为常见group-writable/sticky模式也拒绝，不自动chmod或放宽。符号链接自身必须root-owned且仅支持下列精确映射：/var/spool/mail -> /var/mail或../mail；反向 /var/mail -> /var/spool/mail或spool/mail。只能一个alias，另一端必须已lstat确认是真实可信目录；双alias/循环/链/其他拼法或未知target均拒绝，且不跟随未知target。祖先任何其他symlink也拒绝。两端都是真实目录可以分别检查；相同父dev/inode去重，防止标准alias重复观察。前后保留逻辑映射和父dev/inode/mode/uid/gid/target绑定，排除不相关mtime/目录大小变动。

叶路径仅FileNotFoundError视为候选缺失，随后再次核验全部父身份和mapping一致；父缺失不是mail不存在，PermissionError/ENOTDIR等其他OSError一律拒绝。任何已存在叶inode（含空文件、目录、悬空symlink）均拒绝，保留它。两个逻辑路径是同一可信父inode时只查一次canonical精确叶路径。检查不解决恶意并发root竞态；根需确保短事务窗口内无其他账户/路径变更，和原脚本假设一致。

mail前检在任何channel filesystem/account写入前，甚至完整state的apply no-op前执行；只读flock/umask和纯build可以先行。check/rollback不增加mail扫描：仅apply引入此精确观察。useradd在useradd_with_mail_postcheck中执行，finally无论成功、工具错误/启动错误或中断均尝试后检。新增任何mailspool或mapping/父权限漂移/元数据读取失败均作为意外结果停止，交根处理，不自动删除/清理/重试。

若useradd成功但后检失败，后检错误是主失败，返回非0；若useradd已有主异常，保留原异常，输出固定SECONDARY MAIL_POSTCHECK_FAILED标记，绝不让后检甚至stderr写失败掩盖主失败。不打印mail内容或未知路径。groupadd或更早步骤失败时没有useradd，不声称执行了useradd后检；原部分state仍按receipt人工复核处理。

## 诊断与回滚边界
原bounded run诊断保持：256-byte块、最多4096-byte内存前缀、固定安全类别+工具名/exit/truncated，不输出原始stderr/完整argv/credential，未知内容redacted。总等待时间未设kill超时，避免新增中断账户工具语义；本机测试Popen全mock，不触发已拒spawn边界。

原rollback只核对自身精确receipt和已知tree/账户/group，无生产目录扩展。active专用UID进程则拒绝，不kill；不userdel-r、不递归rm、不读/删mail。若mail后检发现意外产物，停止交根，不自行rollback或更改mail；根需要另行批准精确处理。原A已确认rollback exit0、user/group49371 absent、tree gone、stage retained：本轮仅沿用交接，不访问C验证。保留原stage，未来新stage路径需根批准。

## 将来执行门槛（本轮未执行）
1. 本可执行版先独审；根实读脚本、完整manifest和测试范围，另行批准精确C执行窗口/新root-owned非project stage。当前只获本地实现授权，不含upload/check/apply/rollback授权。
2. 核验三sibling部署文件精确SHA256/bytes，账户/UID/GID49371无冲突；mail父/alias不兼容则拒绝，不修改全局defaults/父权限。
3. 原effective sshd/PAM channel-only前检需批准实际binary/config及B source/Match信息；不sudo、不共享root、不Akeycopy、不转发、不安装、不reload/stop服务。
4. C仍指定94.249.174.107:2243/kvm17711；B连接前须独立核验raw ED25519 host public key SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0，禁止autoaccept。/www/wwwroot/temuproductanlay不在本轮读写范围。
5. 根批准后才可在approved stage考虑以下命令，本报告不是执行指令：
```
/usr/bin/python3 -I provision.py check
/usr/bin/python3 -I provision.py apply --approved LEAD-REVIEWED-EXACT-BUNDLE --channel-config-reviewed
/usr/bin/python3 -I provision.py check
# 另行批准且精确state匹配时才可rollback；不删除mail
/usr/bin/python3 -I provision.py rollback --approved LEAD-REVIEWED-EXACT-BUNDLE
```

未来apply影响仍为新增专用root-owned channel tree/home/.ssh0755、authorized_keys0644、wrapper0755、receipt0600，加系统账户/group/shadow及正常审计/备份记录。mail新增任何对象即失败交根。无业务源码/DB/env/生产读取导出、无project chmod/chown、无install/global修改。wrapper仅identity/probe，不是数据通道；未知数据路径必须后续精确授权。

## 验证、四状态和交付
Python AST及AST提取函数/mock测试，不执行真实Linux工具、provision整体main或C操作。static_unit覆盖exact argv/无-K无-F/pinnedIDs、main审批拒绝与审批后可达（可信父处mock拦截）、creation exact allowlist可达fakePopen、异常redaction/界限等14方法。mail_unit覆盖独立父/正反alias去重、未知mapping无跟随、循环、可信root父、父ENOENT/叶权限异常、任何预存在inode、父漂移、新spool、失败finally观察及主错误优先、成功absence、后检权限失败/mapping漂移、无内容/删除API、main前后检连接等18方法。共32测试方法，subtests不虚增计数。输出UTF8。不是Linux账户/PAM/SSH/mail真实验收；真实system/mailspool行为仍待根批准的控制执行。

四状态：(1) EXECUTABLE_CANDIDATE_PENDING_INDEPENDENT_REVIEW_ROOT_READ；(2) B key用户报loaded，Harness agent blocked/no retry；(3) C无本轮操作/未授权apply；(4) business/runtime NOT_VALIDATED/NOT_ACCEPTED，Q2 stopped。

原50和rev3/attempt16/attempt18/attempt19基线hashbytes逐项验证；本轮完全不写review目录，不对尚在收尾的外部review文件宣称稳定封存。base dd1ca17d55643718161143865fdda061a3645a30；继承fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f，不重建。新manifest仅public-safe报告/scripts/tests/evidence精确路径/hash/bytes，无private/source/db/env；destination root未指定，无mirror传输。所有工作同步完成，无子代理或background job。STOP等待独审及根后续决定，不commit/push/merge/deploy。
