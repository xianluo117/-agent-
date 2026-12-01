# 下一切片只读环境盘点 / attempt-plan-01

host=DESKTOP-1PEVDUF；project=temu自店铺ERP系统；requirement=pg-foundation-20261115；task=pgexec-20261115-next。
当前worktree=D:/Code/temuproductanlay-pg-foundation-20261115，branch=req/pg-foundation-20261115。
HEAD=dd1ca17d55643718161143865fdda061a3645a30，仅基线；冻结14文件diff=b1faf3f0b4c58aa5a49d1dd22baa95e9f9778a9986f3accc2643ca2e552282c7。审查快照没有写入或覆盖；round3 PASS仅阶段（reports/review-round3.md:5-7、78-99），G1继续OPEN。

## 实际命令证据
1. `Get-Command python,python3,py -ErrorAction SilentlyContinue`：可发现py.exe=C:/Windows/py.exe；未发现python/python3可执行命令。`Test-Path C:/Users/ED/AppData/Local/Programs/Python/Python312/python.exe`=True。
2. `& 'C:/Users/ED/AppData/Local/Programs/Python/Python312/python.exe' --version` → Python 3.12.0；`-c "import sqlite3,sys; print(sys.executable); print('sqlite='+sqlite3.sqlite_version)"` → 同路径、sqlite=3.42.0。
3. `py -0p` → `-V:3.12 * C:/Users/ED/AppData/Local/Programs/Python/Python312/python.exe`。以上组合pwsh命令exit0；没有安装环境或读取生产DB。
4. `node artifacts/requirements/pg-foundation-20261115/probes/next-slice-freeze.mjs` → exit0，14路径独立集合相等、各字节hash相等、重建diff与冻结值相同，HEAD/branch正确。只读Git与文件hash，不执行应用模块；末次再次运行同命令核验。
5. `& 'C:/Users/ED/AppData/Local/Programs/Python/Python312/python.exe' artifacts/requirements/pg-foundation-20261115/probes/next-slice-sqlite-ro.py` → exit0。脚本拒绝任何既有fixture路径，不接收任意源库参数，仅首次创建本任务probes/next-slice-uri-fixture.sqlite；先建极小合成表后关闭写连接，再只读测试，保留不删除。

## SQLite probe实测值
- `sqlite3.connect(fixture.as_uri()+'?mode=ro',uri=True)`：读取结果 `["9223372036854775807", "001 中文", "0"]`，主键/数量CAST TEXT保持精确。
- mode=ro UPDATE及CREATE TABLE均抛 `attempt to write a readonly database`。
- 设置query_only=ON并读回1；CREATE TEMP TABLE同样readonly错误。
- 不存在路径mode=ro报 `unable to open database file`，断言文件未创建。
- 独立`:memory:`连接query_only=ON后INSERT亦被拒绝。
- 合成文件前后SHA256相等：d5203c0b17c939afd5037673a372d5bb6d2f2ec94afb8ed5df3f5c5ec844d258。
probe源码行号：next-slice-sqlite-ro.py:8-18独占路径/合成写入；20-40只读/查询保护；41-49缺文件与hash；50-60内存验证（按工具read可复核）。无已有数据库被打开、修改；没有PG连接、服务启动或已通过测试重跑。

## 结论与限制
可采用已安装Python标准sqlite3做下一合成迁移的独立只读提取器，不需要安装Node/VS。mode=ro/query_only是连接保护，不是任意SQL沙箱或生产一致性证明；本probe未验证WAL活库、特殊路径字符、多版本schema或实际库存数据，均列入下一切片测试。不能据此关闭better-sqlite3原生驱动G1；本轮未重跑旧15失败、未安装/修改依赖、未执行typecheck/PG基础测试。
源码证据与字段映射详见plans/next-slice-plan.md；规划引用原项目正式273行文件，其已知SHA256=bd542598c31e5d6ce9c5b126be40e3b7d8e197097328f5c2a464b1f14d62f277，本轮完整重读。所有业务判断来自源码而非现场数据。

## 本轮写入边界
仅新建plans/next-slice-plan.md、reports/next-slice-environment.md、status-next-slice.json及必要probes（两个独立诊断脚本、极小合成fixture、hash白名单）。没有写实现源码/原报告/原manifest、没有新worktree、commit/push/merge/deploy、没有新goal或后台job。Python probe不是迁移适配器实现，下一切片代码须lead另行批准。允许镜像仅白名单文件，不含.sqlite，即便它是合成库。
