# attempt33：最短备份执行方案（仅提案，未执行）

任务 pg-channel-20261116 / pg-foundation-20261115。无C连接、DB打开、导出、停服、安装、权限/服务/应用变更；无SSH/auth/agent重试。当前catalog无匹配技能，无AGENTS。attempt31原REPORT/manifest未修改。

## 已确认范围（用户/metadata证据）
用户确认实际DB：`/www/wwwroot/temuproductanlay/data/database/temu-analytics.sqlite`；图片文件字节排除转移，但DB内图片引用、image_assets/手工库存关系完整保留，不删行、不改字段、不冒充synthetic。非图片imports仅在项目契约证明需要时另批，不扫描整个data/browser/security。

用户收到的preflight：MAIN 2,449,166,336 bytes、dev2049/inode13910656、uid/gid1000、mode0755、mtimeNs1794830803366147902；WAL 41,764,472 bytes/inode13910647；SHM 98,304 bytes/inode13910648；源三项报告总2491029112。database目录inode13910654、fragment4096、freeBytes153287987200、availableBytes140361179136、free/available inodes18868258、quotaUNKNOWN。旧用户候选main为2,448,166,912，已增长999,424；不称live数据稳定或快照一致。

用户“已停写”仍是用户报告，未证明所有writer、WAL和非图片附件写入者均稳定。mtime/metadata不替代writer证明。

## 本轮B卷metadata
B为D: NTFS、Health Healthy；Size `455213514752`，SizeRemaining `390118199296`（PowerShell PSDrive Free同值）；Used `65095315456`。目标父路径 `D:\TemuData` 不存在，目标路径 `D:\TemuData\pg-foundation-20261115` 不存在；未创建、未读取任何新目录。该free空间仅D卷当前卷级证据，不证明未来目录配额、写权限或压缩结果。

## 最小推荐：SQLite Backup API优先
在下一次单独批准后，由用户既有运维入口在C对已确认DB使用经审查的SQLite Online Backup API：源以`mode=ro`连接、query-only/禁扩展、进度/超时；目标为**数据库目录之外的全新独立snapshot文件**，不覆盖既有文件。完成后关闭目标、对目标做完整`integrity_check`和`foreign_key_check`（工作COPY/目标副本，不改源），再逐文件SHA256/bytes和包清单；任一步失败不发布半成品。SQLite工具/API availability未在C臆测或验证。

API快照提供数据库事务一致性，不自动包含外部非图片附件的一致版本，也不证明T0。主库、WAL、SHM的源metadata仍保留作证据；不手删WAL/SHM、不手动checkpoint、不把main单独复制称一致。

## 可选冷拷（更弱，另批）
只有在用户能证明所有DB writer、WAL相关写入及批准的非图片附件写入均停止的窗口，才考虑保留当时main+现存WAL+SHM的冷备；不删除侧文件、不checkpoint。缺少全部writer/WAL证明就选API而非冷拷。冷拷依旧需独立新snapshot、完整校验和hash清单。

## B保留/目标与容量
用户下一次批准并选择目标后，建议B：`D:\TemuData\pg-foundation-20261115\original\<snapshot-id>`（原始只读保管）及`work\<run-id>`（可变COPY），但本轮不创建。C独立snapshot绝对目录另批，不放database目录、不覆盖既有文件。B当前目标不存在，所以还未测目标目录权限；D卷free只是上限证据。

容量按实测分别计算：source snapshot（main+WAL/SHM/API目标）+源临时峰值+传输临时+原件+work COPY；未来PG数据/索引/WAL/staging另列未知G。目标空闲bytes/inodes/quota需在目标确定后再测；不假设压缩率、倍数或可写权限。当前PG大小未知，不能判足够。

## 最少批准动作与交付
|动作|本轮|下一次明确批准|
|---|---|---|
|源固定三文件/目录metadata|已收用户证据|不重复执行|
|源SQLite API snapshot到独立新文件|未执行|用户批准导出+目标+接收方+时间窗|
|目标/原件/work目录创建|未执行|用户批准B目标布局和写入|
|SHA256/bytes/集合清单|未执行|快照成功后执行并保留|
|B原生SFTP/SCP下载与校验|未执行|用户既有运维入口批准；当前wrapper不支持下载/backup|
|COPY只读integrity/FK及关系对账|未执行|另批工作COPY读取；不碰original/生产|

不让A root读业务；Harness Agent permission denied不重试。现有restricted wrapper没有backup/download命令，不能把它当传输工具，也不新增通道。本轮无真实备份、下载、DB验证或生产修改。

## 关系与PG门
DB-only保留所有图片引用和手工关系；图片外置文件不转移可能使恢复缺附件，但不通过删引用解决。未来COPY需核验product/color/cell/SPU/spec、采购/未发货/扣减关系、unknown与unbound、T0不重复扣减。2.45GB真实库不能放宽现有32MiB synthetic gate、改标签或删关系；真实导入需单独schema/streaming/full-closure适配。

状态：source/user metadata已知；writer quiescence、snapshot、目标、容量充分性、备份/下载/恢复均未验证。停止等用户下一次批准，不执行任何上述动作。
