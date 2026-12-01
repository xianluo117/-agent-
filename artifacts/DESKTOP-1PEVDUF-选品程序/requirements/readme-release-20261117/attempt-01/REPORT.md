# README 与已验收实现发布报告

- task=catalog-readme-release；requirement=readme-release-20261117；attempt-01。
- 会话ID：session-91558aea-4412-42b6-8c4e-e4a575b98ce6。
- 工作目录：D:\Code\xuanping；仅修改本项目，没有读取A治理路径或修改其他worktree/项目。
- 模式：readme-crafter-skill Quick Mode，中文源码运行README；skill与三份refs真实加载记录见CHECKS。

## 结果：已提交并推送

| 项目 | 值 |
| --- | --- |
| 原 HEAD | `4da9df4317fa77438fc0c8fe956da5fffc699830` |
| 新 HEAD / commit | `ab99a746082e8aecc49f37f3520c8d42ef85751e` |
| remote | `git@github.com:xianluo117/1688xuanpin.git` |
| branch / 目标ref | `main` / `refs/heads/main` |
| commit message | `feat: release catalog HTTP and Temu records with source-first README` |
| commit exit | 0 |
| push | `git push origin main`，exit 0；普通快进 `4da9df4..ab99a74` |
| 推送后核验 | `git ls-remote --exit-code origin refs/heads/main` 返回 `ab99a746082e8aecc49f37f3520c8d42ef85751e`，与本地commit完全相等 |
| 上游整合 | 两次正常fetch成功，初始及提交前均0/0，无冲突、不需要合并 |

没有force/reset/clean/stash/prune/删分支，没有git add .，未删除任何保留成果。

## 提交内容与依赖闭合

共15个明确路径，2278 additions / 123 deletions：

1. README.md：从源码离线首跑、依赖配置、独立FastAPI/PG、迁移与认证、HTTP来源/task/result、Temu生成/查询、输入桶/生成图床、测试与限制。
2. docs/catalog-service.md：可提交的详细运行/迁移/认证/两套HTTP合同说明，显式稳定锚点；避免读者依赖ignored artifacts。
3. .gitignore：只新增本地artifacts/reports及本轮系列隔离PG/venv目录排除规则，文件仍保留。
4. requirements-catalog-service.txt。
5. migrations/versions/0005_catalog_service.py、0006_temu_records.py。
6. selection_pipeline/catalog_service.py、catalog_service_runtime.py、catalog_service_schema.py、temu_schema.py、temu_service.py。
7. test_service_pg_live_harness.py、test_temu_service.py。
8. tools/service_pg_live.py、tools/temu_pg_live.py。

后12项源码/迁移/依赖/测试即前轮已验收未提交实现，逐项SHA256与前轮SOURCE-HASHES完全一致。业务代码未改；随README一起上远端，消除“文档有功能但远端缺实现”。导入闭合检查涉及18个Python文件，已有被依赖模块均已在Git树。pypinyin是既有编号函数的延迟可选依赖，在read-web清单中；不是HTTP服务启动缺失依赖。FastAPI传递依赖starlette已安装并通过pip check。

## 本轮验收

**离线测试通过；真实联调未执行**（真实外部供应商：1688/模型/R2/COS/图床/Temu）。

- 43/43离线单元通过，0 skip：31服务/Temu + 12导入；使用已有选品专用环境，未新安装依赖。
- 4个命令帮助入口成功；README合成JSON预览实际通过，accepted=1/rejected=0，无PG或外部调用。
- README与staged tree hard-compare：26个本地链接及锚点有效，入口/配置/接口与实际源码匹配；15个暂存文件与已读工作文件一致。
- staged diff、git diff --check、秘密模式及凭据赋值扫描通过；文档只有占位配置，工具中明确synthetic测试token不是生产秘密。
- 首次静态依赖审计因可选pypinyin分类失败，现场查源码后最小修正审计并复验通过，未跳过/关闭校验。帮助输出编码按-X utf8复跑解决。
- 详细检查、质量清单、hard-compare矩阵及建议见CHECKS.md；执行与返回结果见commands.log。

### 前轮本地正式HTTP/PG实测（本轮仅核验、复用，非重跑）

- service-pg core-02：正式FastAPI runtime、真实隔离PG、source→task→result→重放→GET，5项步骤通过、数据库结果数1。
- Temu normal-acceptance-02：33/33正常业务检查，正式迁移0006，2生成记录/4快照/1图片结果，任务HTTP/PG已停。
- autoexcel两条实际生成事件：本地正式HTTP入库、GET200、重放200/reused且同record_id；草稿、平台ID=null；无原商品证据则source_product=null。发方内部生成/SQLite过程来自前轮获准报告，不在本轮读取其他项目源码或数据库。
- 初轮cleanup_failed证据未删除，后续新目录重验成功记录保留。上述不等于真实外部供应商联调、真实生图程序跨服务投递或生产部署。

## 剩余 dirty 与保留排除项

推送后tracked working diff和staged diff均为空，main与origin/main同步；**并非整个工作目录完全干净**。以下历史未跟踪项原样保留，未提交：

- plan/B-PC-选品-PG服务与生图结果入库.md
- plan/B-PC-选品程序-产品库导入与并发改造.md
- plan/billion-context-task/
- plan/catalog-20261116-review.md
- plan/catalog-20261116-source-inventory.json

ignored且保留：artifacts/（含本次交付与前轮证据）、reports/、.service-pg-20261117-attempt01/、.service-pg-20261117-attempt01-core-02/、.service-pg-20261117-tmp/、.service-pg-20261117-venv/、.temu-pg-20261117-cross-cross-01/、.temu-pg-20261117-normal-acceptance-01/、.temu-pg-20261117-normal-acceptance-02/、原.venv及cache。运行DB/WAL/SHM不纳入暂存或同步。

仓库历史已跟踪temuautoimage-main.zip，本轮未触碰/重新暂存/删除该参考归档，不将它写为当前运行依赖。没有扫描/读取真实.env内容，没有复制token/密钥/数据库到报告。

## 范围与交付

未部署、未生产迁移、未访问外部供应商、未付费、未扩业务、未压测、未引入Redis。没有新建常驻业务进程；所有本轮后台命令job已收集结果。

交付目录：D:\Code\xuanping\artifacts\readme-release-20261117\attempt-01。

- PLAN.md
- REPORT.md
- CHECKS.md
- commands.log
- SYNC-MANIFEST.json：数组，仅以上四个报告文件的绝对source_path及SHA256，不含源码、env、DB或自身。辅助verify_release.py留在ignored本地目录，不进入同步清单。PowerShell追加日志出现混合编码，原始字节已另存commands.raw-preserved.log保留；交付commands.log按实际工具输出重建为可读UTF-8命令/结果记录，原始副本不进同步清单。

A可按manifest仅scp这四份文件并核对hash；README/源码通过上述Git提交获取。后续建议：获授权后做真实生图跨端投递和桶SDK验证；有真实界面后补脱敏截图；明确许可证及CI后再添加对应链接，不虚构现成资产。
