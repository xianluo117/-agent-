# 实施索引（18:22用户纠偏后的交付状态）

以下旧阶段条目保留作为历史，不再代表当前待办：
- 已完成：依赖恢复、正式独立服务启动、source/task/result/query完整正常PG HTTP功能闭环；见core-02/live-result.json。
- 已取消：5/24压测、多实例故障矩阵、新增专项审查；不作为本轮交付门。
- 已交付：CONTRACT.md、STARTUP.md、REPORT/TESTS/REVIEW、SOURCE-HASHES.json与白名单SYNC-MANIFEST.json。
- 实际范围：真实隔离PG18.7及正式runtime HTTP入口；外部图像依赖替身。真实生图服务端到端及模型/桶/图床联调未执行。

## 原阶段索引（历史）
唯一详细规划：plan/B-PC-选品-PG服务与生图结果入库.md（本仓库，不是A路径）。
任务 catalog-service-pg-20261117 / attempt-01。

1. [已核实] main HEAD=4da9df4317fa77438fc0c8fe956da5fffc699830，既有tracked clean，保留untracked。
2. [已核实] FastAPI/SQLAlchemy/psycopg/Alembic为已选栈；catalog仅来源快照，新增最薄显式激活/任务/结果关联，不复制产品字段。
3. [阶段完成] CONTRACT.md推荐合同（待A及生图方协商）；产品接收不可调用旧sidecar CLI。
4. [进行中] catalog_service.py HTTP/事务、catalog_service_schema.py四张关联表、0005_catalog_service.py增量迁移已起草，未声称测试通过。
5. [进行中] 任务环境依赖安装；独立子任务仅负责新隔离PG live harness与其测试。主writer负责服务和迁移，无重叠写路径。
6. [待执行] 真实独立PG、2 HTTP进程、5→24并发以及来源/租户/hash/重放/冲突/事务rollback。
7. [待执行] 独立只读审查、源hash冻结、白名单日志manifest。

迁移决策细化：现有catalog两表是owner-managed，0005只检查baseline后建服务表，不静默接管；新测试库必须显式初始化原有两张快照表后跑Alembic。降级0004保留导入原始记录。生产已有库需owner审核授权后执行，绝不本轮部署。

时间目标沿用18:20方案/19:00核心/19:30冻结/20:00实际交付。所有离线/真实联调执行范围在TESTS和REPORT如实标注。
