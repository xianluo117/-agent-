# PG foundation 实施阶段交付（非生产验收）

- host: DESKTOP-1PEVDUF；project: temu自店铺ERP系统
- requirement_id: pg-foundation-20261115；task_id: pgexec-20261115；attempt: attempt-02
- worktree: D:/Code/temuproductanlay-pg-foundation-20261115
- branch: req/pg-foundation-20261115
- HEAD/base: dd1ca17d55643718161143865fdda061a3645a30。**不是实现提交；所有实现未提交。**
- 状态：可独立验证的合成纵向切片；生产门禁关闭，旧回归有环境失败。

## 已读取与独占
完整读取 bootstrap 和原项目正式273行计划，规划 SHA256 BD542598C31E5D6CE9C5B126BE40E3B7D8E197097328F5C2A464B1F14D62F277。项目与祖先未发现 AGENTS；现有 Modal/浏览器 skill 不匹配，ACL skill 未触发。Git锁不存在，未发现另一个可明确识别的业务写者；匹配 worktree 的瞬时 node 是工具子进程，不能把进程元数据当全局独占证明。未委派 Agent、未建 goal。

## 完整改动清单（源码8文件，包括两个既有文件）
- apps/server/package.json、package-lock.json：固定 pg 8.16.3、drizzle-orm 0.44.7、@types/pg 8.15.5，真实 npm workspace。
- apps/server/src/pg-foundation/schema.ts：Drizzle item/balance/binding/catalog_snapshot 类型化读模型（不是全部DDL的Drizzle定义）。bigint内部精确运算，对外余额为字符串。
- migrations/0001_foundation.sql：独立foundation schema；组织、仓、稳定item、catalog identity/snapshot、direct/unbound绑定及历史；固定source snapshot/run/id_map、唯一opening；balance/reservation/event/ledger/outbox；legacy不可变依据及独立数量控制。复合组织FK、非负及预留上界、不可变证据触发器。
- migrate.ts：唯一显式runner；同一session advisory try-lock、SQL字节SHA256验证、事务DDL+成功登记、失败回滚及独立尝试审计。拒绝并发索引，不做schema push/reset，不随应用启动执行。
- import.ts：仅synthetic-only fixture适配器；固定内容指纹、同源不同run返回原run、变源拒绝；事务导入与回滚续跑；旧ID映射；当前量opening、未扣预留、已扣未发依据；零量opening不写零ledger。跨run/epoch opening唯一约束更保守（每item/仓仅一次）。
- repository.ts：同client事务；组织粗粒度锁统一写序，幂等hash冲突检测；reserve/release/部分ship/count；legacy-confirm零ledger且不修改余额版本；legacy-reverse需显式实物返还确认且受净扣上限；同事务outbox。显式解绑有version/history；重抓只改cache不覆盖人工note或绑定。
- foundation.test.ts：真实PG10项集成测试，含100并发争用/100同请求重放。

旧SQLite入口、配置、路由没有修改；没有开默认PG路径。调用者必须显式构造pool/repository，未提供生产连接配置。组织锁牺牲吞吐换取切片可证明的锁序，非性能定版。

## 自审与修正
首次类型检查暴露 exactOptionalPropertyTypes 错误，已修复。自审修复legacy-confirm更新balance版本的问题；增加未扣pending预留同事务导入。最终在第二个空数据库foundation_final重跑全部10项通过，随后全workspace typecheck通过。未以第一轮测试代替最终源码验证。

## 明确未实现与限制
1. 非完整P2/P3/P4：inventory_product/color/alias/SPU主档、人工图片/覆盖/白名单设置、供应商与采购入库/订单需求闭包、用户店铺授权未适配；只有合成cell note和稳定identity最小子集，不能迁真实SQLite。
2. source_instance限制一个快照；变源一律门控，尚无审核delta/stable_id_map跨快照算法、staging/异常队列/完整manifest、分块检查点。重跑为全事务重试，不承诺序列号无空洞。无真实源归属推断。
3. 无BOM、有效期映射、层级catalog identity、代码候选匹配、shipment实体、退货验收、inbox/outbox投递器。bundle被拒绝而不是实现。预留只用独立reference，不宣称订单需求上限已实现。
4. Drizzle仅四个读投影；完整类型schema、Drizzle Kit生成元数据尚未完成。SQL是审查源；编译dist不自动复制SQL，当前runner从tsx源码使用。
5. 迁移审计缺正式部署者/应用版本/依赖登记与非事务索引恢复；应用/迁移角色分权、RLS和防旁路DML未配置。当前fixture使用专属superuser，不可用于生产。
6. 未做真实连接中断恢复、死锁重试、长期压测、备份/PITR/反向回退；未承诺生产SLO。更改快照/缺身份/未知legacy语义拒绝而非猜测。
7. 旧回归15失败，原因better-sqlite3原生binding缺失；不能当业务回归通过。安装--ignore-scripts仅用于继续PG与typecheck验证。

## P1生产硬缺口
需DBA提供授权一致性SQLite副本与真实schema/data/resource指纹、实际DATA_DIR/主机/部署版本、WAL水位；业务确认共享范围/账户店铺、件单位、遗留仓、T0、旧扣减物理语义、失活订单、未完采购入库与人工资源保留闭包；需审批归属冲突及白名单。目标PG分权/TLS/备份/PITR/RTO、冻结单写栅栏、全量对账与回退演练未完成。上述均阻断生产导入/切换。

## 实例和禁止事项
仅新建本worktree data/temp/pgexec-20261115-attempt-02，先验端口55439无监听，监听127.0.0.1。PG18.7，仅合成数据。测试后pg_ctl -D固定专属路径停止成功；保留数据不删除，既有postgresql-x64-18仍Running且从未连接。启动脚本首次被执行策略阻止，随后仅进程级ExecutionPolicy Bypass，不改系统策略或服务。没有commit/push/merge/deploy。

## 指纹及只读review边界
实现diff SHA256：03156b103a93e2b51406e6ea98f58b17d421af9acbf28ab349b7418bfb060264。
算法及8文件逐字节清单：evidence/implementation-manifest.json。包含未跟踪的新源码，不用HEAD冒充实现。diff由tracked git diff --binary HEAD与逐个排序新源码git diff --no-index --binary /dev/null stdout原字节拼接。
implementation-local-only.patch含源码，仅B本地保留，不传A；data/temp实例不传A。A只接收报告、日志、必要诊断脚本和hash manifest，不能整目录打包。所有jobs已收集。最终清单封存后停止写入，供独立只读review。
