# 本轮隔离验收启动与清理说明

本轮功能已验收并清理，不是生产部署或常驻服务。业务程序仍按根目录SERVICE.md启动；本目录脚本仅是用户授权的跨项目测试编排，不能作为程序运行依赖。

## 已使用资源
| 资源 | 最终run-03记录 | 清理 |
|---|---|---|
| 生图PG | 127.0.0.1:25437，PID11296，原项目private-pg中的新独立数据库 | 已停止 |
| catalog PG | 127.0.0.1:64148，PID14796，run-03/catalog-pg | 已停止 |
| catalog正式API | 127.0.0.1:64153，venv启动器PID2404 | 本轮进程树已停止 |
| 生图API | 127.0.0.1:8787，venv启动器PID17652 | 本轮进程树已停止 |
| 生图worker | 启动器PID17876，concurrency1 | 本轮进程树已停止 |

PID仅为历史证据，**不可照抄kill历史PID**（Windows可复用）。只对本次仍存活的Popen进程句柄所属树停止；PG必须先核对postmaster.pid中的绝对data_directory/port。最终所有上述端口已关闭，DB/日志保留。

## 复跑一条正常链（需明确选择新目录）
在D:\Code\imagegen-standalone，保留attempt-01与本次所有目录；不得重用已有run-02/run-03。

```powershell
$env:FUNCTIONAL_CYCLE_OUTPUT='D:\Code\imagegen-standalone\artifacts\service-pg-20261117\attempt-02-functional-cycle\run-04'
.\.venv\Scripts\python.exe -B -u artifacts/service-pg-20261117/attempt-02-functional-cycle/run_cycle.py
```

编排会：先检查25437是否活着并验证data_directory；未运行才恢复己方原隔离PG；在新目录建立单独catalog PG并选未占用loopback端口；创建两个任务专属数据库；使用既有catalog任务venv和正式迁移/导入/HTTP runtime；启动生图正式API和单worker；执行一条正常链；查询产品和两侧DB；结束仅己方子进程树及自己启动的PG。
已有新目录中的private-config或catalog-pg会拒绝覆盖。若旧PG原本存活，不归本次所有，编排不会停止它。禁止5432/生产凭据/生产库。

## 配置与跨项目边界
- catalog环境只复用 `D:\Code\xuanping\.service-pg-20261117-venv\Scripts\python.exe`；不安装/修改其环境，不写选品项目文件。子进程 `-B` 禁止pycache写入。
- 正式catalog入口：`python -B -m selection_pipeline.catalog_service_runtime --config-env FUNCTIONAL_CATALOG_CONFIG --port <test-port>`。明确环境配置，不读dotenv/凭据文件。
- 合成token随机生成，仅写本次私有配置或进程环境；result_token只给单tenant result:write，管理token product:read/write；报告/日志/argv不含token。
- fixture准备器只在验收时对catalog自己的独立合成库执行正式准备和accepted行导入；生图运行时不import/subprocess选品，业务交互只HTTP。
- runtime观察器只记录真实原delivery._post返回的HTTP状态，不mock注册/结果响应。

## 最小修复及清理保证
首轮错误为己方准备脚本NullPool，已改正式create_number_engine。run-02父进程清理提前导致端口尚活，保留exit1；run-03已修复为仅本轮存活Popen的`taskkill /PID <owned-live-pid> /T /F`，再验证端口关闭，最后pg_ctl按绝对专属目录停止PG。
不删除或移动历史数据，不reset/clean/stash，不commit/push/生产部署。本次最终exit0及清理细节见core-evidence.log。
