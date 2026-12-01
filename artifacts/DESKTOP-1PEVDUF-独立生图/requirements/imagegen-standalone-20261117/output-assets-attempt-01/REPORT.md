# B-PC 输出资产交付 — 阶段报告

requirement_id: imagegen-standalone-20261117  
task_id: imagegen-output-assets-20261117 / attempt-01  
cwd: D:\Code\imagegen-standalone  
阶段记录时间：2026-11-17 15:55 Asia/Shanghai

## 小目标与实际进度
复用现有 CLI/包合同，补参考图消费到图床交付的实际安全缺口，不以既有 fake 演示冒充新功能。

- 已保全源码/合同/测试与说明基线到 preservation-tree，BASELINE-VERIFIED.json 为有效基线。Git master 尚无提交；不提交/推送/合并。未发现 worker.lock 或本项目 Python worker，不能证明系统级独占。
- 已先写本轮规划，并续更项目已有 attempt-05 同目标规划，补原工程确切图床协议证据。原文件正文保留；新增规划路径为项目根 B-PC-独立生图-参考图消费与图床交付.md。
- 已修改 adapters.py/service.py：成功落库前真实验证 fake receipt 的文件/hash、执行身份、图床目标和生成资产关联；reconcile 同样拒绝错关联。错误图床回执保留 unknown，不自动重发。
- 已新增 test_output_assets.py：7项本轮测试通过，耗时2.456秒。涵盖输入缺失/hash错、私有参考图损坏阻止副作用、图床异常/错回执、对账目标错误、幂等、image_host-only 六结果及原来源关联，generation=6/image_host=6，无 storage 调用。
- 原参考 self_hosted.py 已确认 multipart/Bearer 上传及单图 GET 协议；独立子代理正在仅两个新文件范围实现协议核心/mock测试。主代理只改 service/adapters/输出资产测试；无共享文件 writer。

## 阶段与未完成
当前已完成现合同内安全修复及受影响测试；全量回归、协议模块、最终hash独立审查和同步清单待最终收束。本文件为15:55可回收阶段记录，将原位补最终结果。
真实图床尚未接 worker/结果合同；处理后图像下载及hash/变换映射未实现。真实模型/图床/桶/PG联调均未执行，不需要凭据。
选品负责1688采集、参考图/主图资产和商品关联、R2/COS输入存储；本项目不写选品代码、不做桶管理、不新增双写/Web/HTTP服务/MCP/向量。

## 已执行命令和异常
- `git status --short`、`git log -1 --oneline`：后者因无首个提交失败（已查明），不是代码失败。
- `Get-CimInstance Win32_Process`仅筛本项目进程，未读取凭据；文件glob未发现worker.lock。
- 首次基线保存使用 .NET Path.GetRelativePath 在宿主PowerShell不支持而出错，保留该不完整目录/清单，不视作基线；改用绝对路径前缀截取重新完整保存 preservation-tree/BASELINE-VERIFIED.json，原文件未损坏。
- `.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p test_output_assets.py -v`：退出0，7 passed。tests-output-assets.log保存输出，PowerShell将unittest stderr显示为NativeCommandError包装，不是测试失败。

**离线受影响测试通过；真实联调未执行。** 不引用历史42pass1skip作为本轮结果。

## 15:57 最终测试与实施收束（独立审查另附）

### 新增事项而非历史演示
1. `imagegen_service/adapters.py::verify_receipt` + `service.py`：worker和reconcile在成功落库前检查真实本地资产bytes/hash/尺寸、生成执行身份、目标配置、图床receipt及生成资产关联。先前检查主要发生在export，现在错误回执不会先报成功。
2. `imagegen_service/self_hosted.py`：已有自部署图床协议的真实请求/响应核心，构造urllib Request与multipart字节、Bearer、上传POST与单图GET；严格解析HTTP/JSON/metadata，processing/error/timeout不成功，单调用不重试。它不是fake，但**没有网络transport、没有接入worker，也不是完整生产图床adapter**。
3. `tests/test_output_assets.py` 与 `tests/test_self_hosted.py`：新增14项test methods，含多组异常subTests。来源读取、缺失/hash检查、SQLite状态、结果包与关联校验真实运行；仅外部服务替换为fake/mock。

### 原参考协议证据（只读）
- 原参考根：`D:\Code\xuanping-worktrees\selection-refactor-20261115\backup\temuautoimage-main\temuautoimage-main`。
- `product_studio/publication/self_hosted.py:31-37`登录form；`:45-69` Bearer multipart POST `/api/images/upload`，字段files/sku/ratio_width/ratio_height/min_short_side_px，响应results[].success/image；`:95-106` GET `/api/images/{id}`，success/current_revision；`:80-86` processed URL带rev。
- 主参考 `D:\Code\xuanping\selection_pipeline\image_executor.py:417-434`有单结果/filename/id核对；`:472-487`列表对账；`:539-550`处理状态。原客户端不是服务端版本规范，未证明唯一约束/幂等或变换后字节。实现采用原self_hosted的严格success，不擅自扩大completed语义。
- 主参考/原参考未修改，catalog工作区未写入；未读取env/秘密。

### 本轮实跑命令与结果
实际总命令：`.\.venv\Scripts\python.exe -B -X utf8 artifacts\imagegen-output-assets-20261117\attempt-01\run_validation.py`，退出0。
内部准确argv及UTC时间见 TEST-RUNS.json 和各日志首行：
| 范围 | 命令尾部 | 本轮结果 |
|---|---|---|
| 输出资产新增回归 | `-m unittest discover -s tests -p test_output_assets.py -v` | 7通过，退出0 |
| 真实协议核心mock HTTP | `-m unittest discover -s tests -p test_self_hosted.py -v` | 7通过，0.018秒，退出0 |
| 完整单元/集成/fixture/CLI子进程回归 | `-m unittest discover -s tests -v` | **57通过，0失败，0跳过，31.873秒，退出0** |
全量包含上述14项，不能相加为71项。日志里的故意非法输入ValueError是预期拒绝测试，最终OK。全部为本轮fresh执行，未复用历史42pass1skip。

### 阶段与下一步
本轮离线增量开发和回归完成；既有fake端到端仍可校验，image_host-only无storage写入得到新增测试验证。**离线测试通过；真实联调未执行。**
未实现：真实网络transport/auth、上传丢回执唯一查询、处理图下载与hash/变换关系、转换真实receipt、真实图床adapter→worker→结果包闭环、真实模型及真实选品权威商品映射。现有legacy storage/default fixture为兼容保留，未强改旧合同，未新增双写；生图不管理选品R2/COS输入桶。
下一小目标建议复用该原图床协议，明确处理后资产映射后补离线download fixture与真实receipt消费者（仍不联调）。替代方案为另选供应商/SDK，须用户选择，不擅自实施。
源码冻结清单 SOURCE-HASHES.json SHA256：`c1036f4a764814d41c63721dc7bc9f0f65b67d7e0db2fb57f6ac9597b7b70f43`。独立审查已完成，见 REVIEW.md：18/18最终文件hash匹配，当前离线交付范围无阻断缺陷；指出部分receipt分支测试待补及历史成功状态不做迁移审计，已如实保留。preservation-check.log证明18/18基线副本完好，既有源码仅adapters.py/service.py改变，合同/旧测试不变。同步清单仅交付允许的说明/报告/日志与hash说明。

### 操作限制与偏差
无提交/推送/合并/部署/生产写/付费/真实服务调用。保留旧证据和失败基线目录，没有清理用户文件。工具调用元数据仍带sandbox_permissions字段（工具schema呈必填），与用户要求不设置该字段不一致；未实际触发提权审批或拒绝重试，不把这一偏差隐藏。
