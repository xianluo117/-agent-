# attempt31：冷备执行补充单（文档提案，未执行）

任务 pg-channel-20261116；需求 pg-foundation-20261115；B分支 req/pg-foundation-20261115。
沿用 `../attempt25-backup-runbook/REPORT.md` 和 `checklist.template.md`，不重写旧封存。
当前catalog无匹配技能；workspace及已查祖先无适用AGENTS。c41对attempt30的STATIC_ACCEPT仅限离线观察器，不是数据/备份验收。

## 1. 第一问与当前状态
**请用户先确认：实际正在使用的数据库绝对路径是什么？实际DATA_DIR及需要同时保留的附件根目录有哪些（含项目外引用）？**
- 用户最新报告“远端DB已停止写入”，标为USER_REPORTED；未技术核实，也未证明所有writer、WAL及资源写入均停止。
- 已有discovery用户证据无需重索：候选 `/www/wwwroot/temuproductanlay/data/database/temu-analytics.sqlite` main为2,448,166,912 bytes，不是总备份大小，也不证明active DB。
- images目录inode-size770048不是递归容量；实际DATA_DIR、附件/外部路径和总空间仍待确认。
- 本轮没有C/网络/SSH/agent/auth、DB打开/导出、停服/权限/服务动作；不再做AST或通道升级。

## 2. 冷备成立条件与固定范围
- 用户列明并确认所有写入者与资源写入被保持稳定：应用、worker、定时任务、手工操作等；注明T0、冻结开始/结束与负责人。
- “没人操作页面”或mtime不变不能证明停写；任一writer/资源状态不明则停止，不把顺序复制当一致快照。
- 范围为确认的main及其**当时存在的同名-WAL/-SHM**，保留原配对文件名与稳定状态；任何rollback journal存在也先保留并交确认，不猜测可丢弃。
- 不手动删除WAL/SHM，不主动checkpoint，不因主库可读就只拷main；恢复重放如有需要只在另批可丢弃COPY内进行。
- 逐项批准images、imports及实际引用的labels/tasks/采购附件等；外部引用必须具体路径批准，未知不自动扩展。
- browser profiles/session、security、.env、密钥与令牌默认排除；不得把整个data/project目录打包。DB自身可能含凭据列，完整备份仍须受限保管，不能公开镜像。

## 3. 最短权限/动作矩阵（占位符不是命令；全部未运行）
| 步骤/固定范围 | 性质与批准 | 预期输出 | 失败停止 |
|---|---|---|---|
| 现有 `inventory-discovery` | 已有wrapper仅identity/probe/该metadata操作；无需重试 | 已有用户JSON | 不当作备份/容量API |
| `<已确认MAIN>`及同名`-wal/-shm`精确metadata | 用户批准一次有界只读；不打开DB | 存在/类型/bytes/身份、时间窗口 | 权限、链接、身份漂移或未知路径 |
| `<已批准附件根清单>`有限递归计数/bytes | 单独批准只读；不跟随symlink，时间/entry/输出上限 | 根级文件数、logical/allocated bytes、完整或PARTIAL | 达cap/IO错误不能用部分值预算全量 |
| `<源快照目标>`和`<B接收/工作盘>`空间 | 只读且批准精确文件系统/卷 | free bytes/inodes、quota限制 | 缺测量/配额不足/估算未知 |
| 稳定冷备产物创建 | **源数据导出＋目标写入**，明确用户批准 | 已闭合main+侧文件+附件集和清单 | 变化/半成品/磁盘不足不发布 |
| C→B传输、创建work COPY | **传输＋B本地写入**，批准目的地/接收方 | 双端逐文件hash/bytes/集合一致 | 差异/未知条目/不安全路径 |
| COPY检查/隔离恢复演练 | 另批本地读取/可能的演练写入；不碰original | integrity/FK/关系对账、RTO/RPO | 不修原件、不覆盖生产 |
| 停服、恢复上线、PG导入/切换 | **服务/DB写入动作，分别批准** | 有审批的执行与回滚记录 | 本单不授权执行 |

两条将来可选执行方式：用户批准后，B交互用户用**已审精确allowlist的单次有界读取**；或用户自行用既有运维权限管理一致快照及传输。
现有强制wrapper不支持新读取/备份/传输命令，**不可通过它塞任意shell/stdin脚本**；没有现成命令就先审明确工具范围，不假装可执行。
Harness agent拒绝保持不重试；不新增sudo/grant/chmod、不重建账户/复杂通道事务，**A root不做业务读取**。本单不虚构生产备份目录或停服目标。

## 4. 实测容量预算（每个文件系统/卷分别核算）
定义 D=稳定main+已存在侧文件实测总bytes；R=批准附件完整实测logical bytes；P=打包产物预算；T=打包/传输临时峰值；O=保留原件占用；W=工作COPY；Q=演练COPY；G=未来PG数据+索引+WAL+暂存预算。
- 源侧新增需求：若生成独立snapshot，计D+R；另加同盘P、T及已评估增长/安全余量。若不生成独立副本则不重复计，但必须写明布局与一致性依据。
- B各卷新增峰值：按实际同驻卷项求和 O+W+Q+P/T+G；原始包与解包原件若都保留，两份均计。PG若在另一卷则分开预算。
- free bytes/free inodes及quota在对应源文件系统、目标文件系统、B卷分别实测；statvfs不是配额证明。稀疏文件logical/allocated分开，目标可能不保留稀疏性。
- 不假设压缩比，不用“2倍一定够”；压缩包未知时用明确可解释上界或改用可预测布局。任一量未知即标UNKNOWN，不批准空间足够；不删旧备份腾空间。

## 5. C→B原件、COPY与恢复核对
- 在写入持续冻结的窗口封闭备份产物，保留main/WAL/SHM及附件同一集；记录捕获窗口/T0/范围，不能因mtime单项一致即发布。
- source清单针对**闭合备份产物**逐文件相对路径、SHA256、bytes、集合/数量/总bytes；target对同一产物重算一致。不是拿已继续变化的live文件比较证明快照一致。
- B原件独立只读保管；工作COPY/演练COPY另放，不覆盖/修复原件。现有自动备份轮转不能清理这份迁移原件。
- 仅另批后在工作COPY用SQLite URI `mode=ro`、`query_only=ON`、禁扩展运行完整`integrity_check`及`foreign_key_check`；不import应用、不迁移、不对原件运行。需恢复WAL或遇热journal/无法只读打开时停止，另批在可丢弃COPY恢复；不删侧文件求通过。
- 对账保留原ID、手工商品/颜色/cell/尺码、商品编码别名/SPU/spec关联、主图/备注图、排序/备注/清仓配置；计总行数、有效关联、NULL/孤儿/重复冲突和精确数量。
- 采购关联、在途/未发货、已扣未发等须按真实schema和人工语义一起闭包确认：T0余额已反映的扣减不得导入后再扣；没有证据标UNKNOWN，不把未知误当确认unbound或0。
- 7天日志无法重建T0期初；恢复演练核对资源引用/hash、库关系和数量，定义失败停止点及新写入保留方案，不能覆盖生产“演练”。

## 6. 导入与验收门
真实2.45GB候选超过既有32MiB synthetic closed-family门；禁止改标签、解除门或删人工关联。未来真实schema/streaming/资源限额/full-closure adapter需独立方案与批准。
合成测试、通道mock和静态review不等于真实PG/数据/HTTP/browser/build验收。本轮无导出/恢复/数据库检查/运行时验证，实际路径与scope未确认前不推进。

## 保全
本单生成前后用历史attempt14-manifest复核原50 source hash/bytes一致；attempt25原3个manifest条目hash/bytes一致，未改旧手册/清单。仅本REPORT与tiny public manifest为新产物，无源码/DB/env/凭据镜像；无委派/后台job。STOP等待用户路径与附件范围确认。
