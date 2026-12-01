# 当前规划索引（用户范围已覆盖旧压测计划）
唯一正式规划：D:\Code\imagegen-standalone\B-PC-独立生图-PG服务与24并发.md。文件名保留，24不再是本轮验收目标。
已批准FastAPI/Uvicorn+psycopg3+PG原生版本SQL，无ORM/Redis；用户18:22取消全部5/24屏障、压力及额外故障矩阵。18:24新增中文Web UI，已实际加载design-taste-frontend并实现静态工作台。
PG、API/测试、前端独立writer均已交还写范围；主已串行整合并8项核心回归PASS，当前源码冻结hash见SOURCE-HASHES。独立只读core-reviewer审查进行中，不改源码。
剩余最短路径：取得A/选品本轮合成HTTP地址/既有数字产品及授权配置→真实HTTP task注册→单worker执行→精确catalog.generation-result/1 push→产品GET查关联→保存核心证据→核对冻结hash与审查→白名单报告交付。
禁止自造平行产品库、结果自动建商品、跨库写表。尚未取得配置时，不绕过held/注册门、不把mock注册测例当真实闭环。
19:00核心代码/API/Web可运行，8项PASS；19:30目标真实产品库HTTP闭环；20:00按事实交付，失败不隐瞒。真实模型/图床/桶与吞吐未验。
回滚保留旧CLI/SQLite入口，原文件未改；新schema down拒绝有task时删除；停止仅本轮PG/API/worker，不删已有数据。启动与无秘密配置说明SERVICE.md。
