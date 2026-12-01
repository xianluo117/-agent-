# 选品流水线

面向 1688 现有货源的轻量选品工具：在批量上品前筛掉规格不适配、混售等问题商品，再将合格候选交给独立的图片与 Temu 表格交付模块，减少无效上品成本。

项目采用 **Python 异步流水线 + SQLite 本地持久化 + 飞书结果镜像 + 独立 autoexcel 适配模块**。优先选择现货、无需改款即可销售的成熟商品，不以产品改版、向量排重或重投入精品开发为首期目标。

> **边界：基础候选不等于可直接上架。** 当前未做侵权/版权审核；Excel 导出成功不代表 Temu 上传、核价或发布成功，也不保证接受核价后盈利。

## 1. 完整流程

```text
原始数据备份（独立操作）
          ↓
来源导入、冻结关键词规则
          ↓
1688 SKU 采集 → 规格筛选 → 标题标签 → 长裤/短裤分类
          ↓
SQLite 保存结果、阶段证据与同步队列
          ├── 显式同步 → 飞书总库 / 历史表 / 长裤、短裤候选表
          ↓
冻结交付快照 → 动态查询、匹配 Temu 模板
          ↓
标准颜色匹配 → 每色三图 → 图床上传
          ↓
汇总商品属性、颜色、尺码及图片 → autoexcel 处理
          ↓
导出 Excel、完整性校验
          ↓
后续平台上传、平台校验、核价、利润判断与发布（尚未验证完成）
```

- 单商品按阶段依赖执行；不同商品可异步交错，不必等待整批完成一个阶段。
- 备份、导入、执行、同步和交付相互分离，不会因执行筛选而隐式启动全部后续操作。
- 本地数据库保存处理状态与证据，飞书用于查看和管理；后续交付无需人工从飞书搬运数据。
- 基础筛选以文字及 SKU 证据为依据；颜色匹配、生图等独立环节仍会使用图片。

## 2. 当前业务规则

### 规格筛选

- 按真实销售 SKU 及其颜色、尺码选项关联判断，保留原始值与规范值追溯。
- 明确混售不同产品类型的商品整款排除，不把不同类型合成同一链接规格。
- 有效销售规格出现不支持的均码、数字码、组合码、号型等，整款排除；不误排 `2XL/3XL` 或字母码后附带的体重备注。
- 明确加绒变体剔除；常规与加厚同时存在时只保常规，单独加厚可保留。未注明不能冒充已证实无绒。
- **过滤后，各保留颜色的规范尺码集合必须一致，否则整款排除。** 不取交集挽救、不补码、不滑档，不擅自限定为 `S～2XL`。

### 标题标签与裤长分类

- 跨境、大码标签：关键词优先，未确定维度再交模型判断。
- 跨境、外贸、欧美、出口作为跨境证据；大码、胖妹妹、加肥加大作为大码证据。
- 宽松、oversize 本身不代表大码，也不否定明确的大码词。
- 当前分类按标题文字执行，最终只分长裤、短裤；过膝归长裤，未明确短类时兜底长裤。
- 不根据图片完成上述基础业务判断；允许牛仔裙、裤裙混入及一定分类误差。

### 模板与属性

- 动态查询模板，不硬编码业务模板 ID；先检查店铺、模板状态、契约与完整尺码兼容，再进行语义选择。
- 模板未适配只阻断交付，不淘汰基础候选；不裁码、不跨尺码组拼接。
- 仅当模板“面料”允许值确认为 `中弹/微弹/高弹/无弹` 时应用弹性规则：明确证据优先；缺失或无法识别默认无弹，记录 `basis=user_default_not_measured`。
- 默认值不是实测或供应商证实；非法输入保留原值并告警，明确证据冲突阻断，不污染纤维成分等其他字段。
- 季节只复用真实证据，不猜填。

## 3. 目录结构

```text
selection_pipeline/
├── __main__.py          主 CLI 入口
├── cli.py               导入、执行、同步、恢复等命令
├── config.py            环境配置
├── workflow.py          四阶段异步调度
├── stages.py            基础筛选阶段与业务规则
├── storage.py           SQLite 状态、代次、证据及 outbox
├── feishu.py            飞书交互与同步
├── autoexcel/           模板查询、选择与下游交付适配
├── image_delivery.py    独立图片交付状态与快照
├── image_executor.py    图片执行器
├── delivery_manifest.py 交付清单与属性准备
└── delivery_runner.py   交付编排、导出与校验
plan/                    规划材料，部分内容为历史设计
表格/                    本地来源资料
output/                  历史导出、备份回执及资料
.selection_pipeline/     本地数据库、运行回执、交付产物等（不提交）
test_*.py                unittest 回归测试
.env.example             部分配置示例，不含全部配置项
评分标准.md              后期备用草案，未启用自动过滤
```

`temuautoimage-main/` 是只读参考工程，不是主程序入口。输出路径由具体命令或调用者决定，`output/` 不是唯一产物目录。

## 4. 环境准备

当前本机运行环境为 **Python 3.13.14、Windows**。代码使用 Python 3.10+ 语法，但未声明完整的最低版本支持或跨版本测试矩阵，也不代表已完成 Linux 端到端验收。

基础模块主要使用标准库；图片处理及相关测试依赖 **Pillow**。飞书操作还需可用且已授权的 `lark-cli`。项目目前没有统一的 `requirements.txt` 或 `pyproject.toml`。

以下命令在项目根目录执行，Shell 示例使用 Bash；Windows 下为 Git Bash：

```bash
python -m venv .venv
./.venv/Scripts/python.exe -m pip install Pillow
```

后续示例中的 `python` 应指向所需解释器；也可统一替换为 `./.venv/Scripts/python.exe`。Linux 虚拟环境解释器通常为 `./.venv/bin/python`。

创建项目根目录 `.env`，参考 `.env.example` 和下一节补齐所需配置。**不要将 `.env`、API 密钥、图床密码、业务证据和运行数据库提交到仓库。**

## 5. 配置说明

配置在进程启动时读取，不支持运行中热更新。已有进程环境变量优先于 `.env`，包括已设置的空值；修改配置后需重新启动相应进程。

### 采集与模型

| 配置项 | 说明 / 默认值 |
| --- | --- |
| `SKU_API_BASE_URL`、`SKU_API_KEY` | 1688 SKU 服务地址及凭据 |
| `VISION_API_BASE_URL`、`VISION_API_KEY`、`VISION_MODEL` | 模型配置；基础筛选当前主要用于标题文字判断 |
| `PIPELINE_CONCURRENCY` | 阶段默认并发，代码默认 `4` |
| `SKU_CONCURRENCY`、`SPEC_CONCURRENCY`、`TITLE_CONCURRENCY`、`CATEGORY_CONCURRENCY` | 未配置时继承阶段默认并发 |
| `VISION_CONCURRENCY` | 共享模型调用并发，默认 `4` |
| `SKU_SUBMIT_CONCURRENCY` | SKU 提交并发，默认 `1` |
| `HTTP_WORKERS` | HTTP 线程池大小，默认 `32` |
| `SKU_POLL_INTERVAL`、`SKU_MAX_POLLS`、`SKU_TIMEOUT` | 默认轮询间隔 `3` 秒、最多 `200` 次、单请求超时 `30` 秒 |
| `VISION_TIMEOUT` | 默认 `60` 秒 |

并发由环境配置，不提供 `--concurrency` 参数；正整数校验不等于外部服务或机器承载无限。提高本机并发也不等于提高上游采集服务执行并发。

### 飞书

| 配置项 | 说明 / 默认值 |
| --- | --- |
| `LARK_CLI_PATH` | 可显式指定 CLI 路径，否则尝试自动定位 |
| `FEISHU_RAW_BASE_TOKEN`、`FEISHU_RAW_TABLE_ID` | 原始数据位置 |
| `FEISHU_ANALYSIS_BASE_TOKEN` | 分析 Base；未设置时回退原始 Base |
| `FEISHU_ANALYSIS_TABLE_ID`、`FEISHU_HISTORY_TABLE_ID` | 产品结果表、历史表 |
| `FEISHU_KEYWORD_TABLE_ID` | 关键词规则表；部署时显式核对，不依赖代码中的历史 ID |
| `FEISHU_ANALYSIS_SHARDS`、`FEISHU_HISTORY_SHARDS` | 可选分表路由，JSON 数组 |
| `FEISHU_CANDIDATE_MIRROR` | 默认启用候选镜像 |
| `FEISHU_SYNC_BATCH_SIZE`、`FEISHU_SYNC_FLUSH_SECONDS` | 默认每批 `100`、尾批 `60` 秒 |
| `FEISHU_PRODUCT_CAPACITY`、`FEISHU_HISTORY_CAPACITY`、`FEISHU_CANDIDATE_CAPACITY` | 默认每表预算 `2000`，满表分表；`0` 禁止新增 |
| `FEISHU_RECEIPT_MAX_BYTES` | 回执容量预算；代码默认 `1 GiB`，本项目部署约定显式配置为 `107374182400`（100 GiB），保留旧回执 |

容量值是本项目的预算配置，不应据此推断其他账号的平台容量。

### 模板、颜色、图片与图床

| 配置项 | 说明 / 默认值 |
| --- | --- |
| `AUTOEXCEL_BASE_URL` | 下游 API 地址，包含 `/api/v1` |
| `AUTOEXCEL_API_KEY`、`AUTOEXCEL_SHOP_ID` | 下游鉴权与店铺 |
| `AUTOEXCEL_TIMEOUT`、`AUTOEXCEL_CONCURRENCY`、`AUTOEXCEL_GET_RETRIES` | 默认 `15` 秒、`4`、`1` |
| `IMAGEHOST_BASE_URL`、`IMAGEHOST_USERNAME`、`IMAGEHOST_PASSWORD` | 本项目独立维护的图床配置，不依赖下游全局配置 |
| `IMAGE_DELIVERY_PROVIDER` | 生图提供方：`legacy` 或 `gemini` |
| `STUDIO_IMAGE_BASE_URL`、`STUDIO_IMAGE_MODEL`、`STUDIO_IMAGE_API_KEY` | legacy 生图配置 |
| `STUDIO_GEMINI_BASE_URL`、`STUDIO_GEMINI_MODEL`、`STUDIO_GEMINI_API_KEY` | Gemini 生图配置 |
| `STUDIO_COLOR_LLM_BASE_URL`、`STUDIO_COLOR_LLM_MODEL`、`STUDIO_COLOR_LLM_API_KEY` | 颜色模型配置，另有回退至 `VISION_*` 的逻辑 |
| `IMAGE_DELIVERY_GENERATION_ENABLED` | 仅精确值 `true` 启用真实生图 |
| `IMAGE_DELIVERY_GENERATION_CONCURRENCY`、`IMAGE_DELIVERY_UPLOAD_CONCURRENCY` | 代码默认各 `1` |
| `IMAGE_DELIVERY_TIMEOUT` | 默认 `300` 秒 |
| `IMAGE_DELIVERY_MAX_BYTES`、`IMAGE_DELIVERY_MAX_PIXELS` | 默认单图 `26214400` 字节、`40000000` 像素 |
| `IMAGE_DELIVERY_PROMPT_1`、`IMAGE_DELIVERY_PROMPT_23` | 生图提示词文件路径 |

以上是主要配置，不是全部可选项。图片适配器就绪检查还涉及 `IMAGE_DELIVERY_COLOR_ADAPTER`、`IMAGE_DELIVERY_UPLOAD_ADAPTER`、`IMAGE_DELIVERY_GENERATION_ADAPTER`；仅填写适配器名称不代表真实服务已验证可用。

## 6. 常用操作

以下 `BATCH_ID`、`TASK_ID`、`SHOP_ID` 是占位符，请替换为实际值。不要原样粘贴执行整段生产命令。

### 查看帮助与初始化

```bash
python -B -m selection_pipeline --help
python -B -m selection_pipeline check-config
python -B -m selection_pipeline --db ".selection_pipeline/state.sqlite3" init
```

全局 `--db` 位于子命令之前；默认路径相对当前工作目录。`init` 不只是建库，还包含旧任务及中断任务恢复逻辑，运行前应确认没有旧执行器仍在处理。

### 来源导入

文件输入为非空 JSON 对象数组，例如自行准备 `records.json`：

```json
[
  {
    "source_platform": "1688",
    "product_id": "123456789012",
    "title": "示例牛仔长裤标题",
    "main_image": ""
  }
]
```

```bash
python -B -m selection_pipeline flow-import --file "records.json"
# 或从配置的飞书原始表读取，必须显式限定数量
python -B -m selection_pipeline flow-import --feishu --limit 20
```

**文件导入同样会访问飞书读取并冻结关键词规则，并非离线导入。** 文件方式不能使用 `--limit`。商品 ID 与同时提供的链接必须一致；纯数字 1688 ID 可用于构造链接。

来源备份是另一项有远端写入的操作，不会因导入自动完成：

```bash
python -B -m selection_pipeline backup-source --file "source.xlsx" --name "原始选品备份" --mode bitable
```

也支持 `--mode original-file`，仅保真上传原文件，不创建结构化多维表。

### 执行与查看

```bash
python -B -m selection_pipeline flow-run --batch BATCH_ID
python -B -m selection_pipeline flow-status --batch BATCH_ID
python -B -m selection_pipeline flow-results --batch BATCH_ID
python -B -m selection_pipeline flow-evidence --task TASK_ID
```

`flow-run` 不自动恢复、不自动重试、不自动同步。状态命令不访问远端，但打开 SQLite 时可能创建或迁移本地结构；不能将其当作文件系统零写入审计。`flow-evidence` 包含完整业务证据，不应公开粘贴。

### 同步飞书

```bash
# 首次部署时复用或创建结果表；返回 ID 后自行配置，不自动修改 .env
python -B -m selection_pipeline feishu-init

# 指定批次排空待写回队列
python -B -m selection_pipeline flow-sync --batch BATCH_ID --drain

# 或持续同步，Ctrl+C 停止
python -B -m selection_pipeline flow-sync --batch BATCH_ID --watch

# 独立校正候选镜像
python -B -m selection_pipeline candidate-sync --batch BATCH_ID
```

上述命令会写远端。`--drain` 与 `--watch` 不能同时用于 `flow-sync`；`--drain` 必须指定批次。商品先同步总库和候选镜像，成功后再确认本地同步项。候选失效采用软失效，不覆盖人工字段。

### 中断恢复、技术重试与业务重评

```bash
# 必须先确认旧执行器已退出
python -B -m selection_pipeline flow-recover --batch BATCH_ID

# 技术失败：保留检查点，显式重试指定阶段
python -B -m selection_pipeline flow-retry --batch BATCH_ID --stage sku
python -B -m selection_pipeline flow-run --batch BATCH_ID

# 业务规则变化：创建新代次，不覆盖旧成功结果
python -B -m selection_pipeline flow-reassess --batch BATCH_ID --states review failed candidate --run-local
```

`--stage` 可选 `sku/spec/title/category`。`--run-local` 复用有效证据或本地文字兜底，不重新调用采集或模型。旧兼容命令 `enqueue/run/status/retry-failed` 不等同于当前完整四阶段流水线，新操作优先使用 `flow-*`。

## 7. 独立图片与表格交付

先检查各模块帮助，确认状态库、店铺、清单、调色板、提示词及服务配置：

```bash
python -B -m selection_pipeline.image_delivery --help
python -B -m selection_pipeline.delivery_manifest --help
python -B -m selection_pipeline.delivery_runner --help
```

冻结候选到独立交付库（父目录须已存在）：

```bash
python -B -m selection_pipeline.image_delivery --state-db ".selection_pipeline/delivery.sqlite3" freeze --source-db ".selection_pipeline/state.sqlite3" --batch-id BATCH_ID
python -B -m selection_pipeline.delivery_manifest plan --state-db ".selection_pipeline/delivery.sqlite3"
python -B -m selection_pipeline.delivery_runner status --state-db ".selection_pipeline/delivery.sqlite3"
```

- `freeze` 读取选品库、写独立交付库；计划本身不等于真实模板匹配或商品提交成功。
- 模板真实选择需显式启用 `--select-templates --load-env --env-file` 并明确店铺，具体参数以对应帮助为准。
- `delivery_runner` 不带 `--execute` 时只读检查已有交付库；真实执行还需 `--manifest`、`--output-dir`、`--palette` 等参数，可能调用模型、生图、图床和下游服务。
- 每个保留颜色生成三图：第一张参考原颜色图，第二、三张依赖第一张生成图。技术校验不等于商品细节与一致性全部通过人工验收。
- 逻辑交付批最多 `200` 款；按模板、版本、指纹及店铺分组，下游每次提交最多 `100` 款。
- 导出后验证 XLSX ZIP CRC 与必要工作簿结构；任务完成不等于文件已下载交付。
- 历史批次中的合并导出使用过独立脚本，不存在通用根 CLI“合并49款”命令。

不建议直接复制历史批次路径或重跑旧生产清单。先核对冻结成员、执行回执与未知状态，再决定继续执行范围。

## 8. 持久化、恢复与幂等原则

1. SQLite 使用 WAL、外键与原子任务领取；记录来源、阶段、代次、事件、检查点和 outbox。
2. 同一来源平台与商品 ID 定位同一商品，但再次导入会产生新代次，不代表无操作；旧成功证据保留。
3. 成功阶段结果受保护，业务规则变化通过重评新代次留痕，不覆盖旧成功任务。
4. 采集保存远端任务 ID 与幂等键，恢复优先查询原任务，不盲目重新提交。
5. 飞书同步有独立锁，结果先落本地，再显式写远端，可与筛选执行分离运行。
6. 图片、下游提交及回执独立存储；先保存请求意图、冻结请求体和稳定幂等键。
7. **unknown 不等于可安全重试。** 生图、上传或下游提交结果未知时先对账，不换操作名、换成员集合或新建计划绕过保护；POST 不自动重试。
8. 不删除旧回执腾空间，不在日志输出密钥。外部权限、实际费用和破坏性操作应单独确认。

## 9. 测试

在项目根目录，安装 Pillow 后运行离线回归：

```bash
python -B -m unittest discover -s . -p "test_*.py" -v
```

交付相关专项：

```bash
python -B -m unittest test_delivery_manifest test_delivery_runner test_autoexcel test_image_executor -q
```

测试主要使用 fake transport、mock 与临时数据库。测试通过不代表真实外部接口、网络、容量分表或平台上传已通过验收。

## 10. 已验证进度与未完成事项

以下为 **2026-11-11 项目日志记录**，不是实时服务状态，也不是本次 README 编写中新启动的验收结果：

| 项目 | 已记录进度 |
| --- | --- |
| 来源数据 | 8份表，15015来源行，去重13374商品；全量采集筛选尚未完成 |
| 首批200款模板匹配 | 82款匹配成功，另外118款未匹配就绪 |
| 已匹配82款 | 49款已制表，20款颜色未决、13款图片未决 |
| 最新两份合并成品 | 长裤32款/187 SKU，短裤17款/106 SKU，共49款/293 SKU |
| 属性修补后校验 | 本地导出诊断 warnings=0、blockers=0；48款弹性为用户默认，非实测 |
| 交付专项离线回归 | 日志记录111项通过 |
| 最终平台上传、核价、发布 | 尚无完成证据 |

仍需关注：全量端到端吞吐验收、未决颜色与生图任务对账、商品图片一致性验收、真实满表切换验收，以及平台上传和盈利验证。

当前仓库中的规划、运行目录与本机代码不一定全部已提交到远端；分发或部署前应检查 `git status` 和实际依赖，不假设运行目录中的临时脚本已成为稳定公开接口。
