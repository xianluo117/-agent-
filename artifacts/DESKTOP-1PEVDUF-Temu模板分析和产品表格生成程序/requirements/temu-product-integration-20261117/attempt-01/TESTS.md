# TESTS — 实际执行范围

requirement_id=temu-product-integration-20261117 / task_id=autoexcel-temu-20261117 / attempt-01

## 最终通过

| 验证 | 命令/证据 | 结果 |
|---|---|---|
| 真实初始化不依赖接收方 | Node任务测试：installCandidateRoutes + installExternal，独立目录/SQLite，env={}，HTTP状态入口200 | 通过，无真实模型/图床请求 |
| 真实旧工作台Excel及持久补传 | 实际exportHandler + Python，HTTP返回xlsx；未配置；已关闭loopback端口不可达下更新生成；SQLite关闭重开；401；HTTP显式补传与查询 | 通过 |
| 同数据幂等、更新不丢 | 相同生成返回同id；新标题新id；原payload重放200/reused；最终本地复验断言回执/查询record_id相同 | 通过 |
| 异步成功路径与认证 | 实际外部export service/router/worker + Python + 文件保存；成功事务生成pending；下载200；无认证401、别client403 | 通过 |
| 上述最终Node验收总计 | `node --test scripts/verification/temu_sync.test.js`；job pwsh-99c4ac6653294168 | **3/3，exit0** |
| Python合成Excel逐单元格一致 | `temu_generated_rows_test.py`：SPU/颜色/尺码/SKU/库存/固定重量/计算价格、换行规范化 | 通过 |
| 现场真实模板解析与生成 | 同脚本读取现存`欧区衬衫.xlsx`，真实scanner解析后用合成商品生成，最终XML逐列对比 | 通过 |
| 预检/失败不产生生成快照；旧bytes输出兼容 | 同脚本 | 通过 |
| Python总计 | task venv python -X utf8 scripts/verification/temu_generated_rows_test.py；job pwsh-1202d725208d4d66 | **4/4，exit0** |
| SQLite既有回归 | node --test scripts/verification/external_database.test.js | **11/11，exit0** |
| 前端构建 | node node_modules/vite/bin/vite.js build --outDir artifacts/.../runtime/ui-build-final；job pwsh-a65d74e85a244e84 | **108模块，exit0** |
| 最终差异格式 | git diff --check | 无错误 |

构建通过不等于浏览器交互验收。本轮未启动浏览器自动化或声称点击/视觉测试通过。UI另经子Agent只读审阅，Lead修正补传后补刷新与“上次查询”标识。

## 真实两程序HTTP + 选品隔离PG

已执行，不是只用合同替身：

- 我方真实生产业务处理器/导出器挂载在任务专属Express HTTP，独立SQLite。
- 对方由选品Agent启动真实FastAPI接收端与独立任务PG，`http://127.0.0.1:18765`。
- job `pwsh-37a25b021460464a`，设置`TEMU_TEST_RECEIVER_URL`后运行同Node测试，当时2测试均通过/exit0；后来新增真实未配置启动测试，本地最终3/3，不倒推成当时跨端3/3。
- 正常接收两条生成记录；离线生成后恢复显式补传；GET完整JSON深比较；重放200/reused；内容更新两历史均在；draft与平台ID=null。
- 当时测试已深比较GET全部data并检查reused；最终本地测试另补严格record_id断言。真实跨端同record_id由选品Agent独立GET/POST重放复核并写入其获准CONTRACT，不能把后补断言冒充之前已执行。

精确标识：
```
producer_id productxlex-fd4530e3-d728-46e4-b830-2aeb728f6e7d
idempotency_key aae56f96-938a-4c6d-b8ce-f1e059e837cb
record_id 1e314d64-749c-48ea-b2a1-e4bd6ee075d7
idempotency_key fba4a149-ef02-40c4-93cf-df40616f49e4
record_id 661a11df-0317-42be-9d6a-2acd558739ed
```

每条1商品/5行，真实Excel sha256/byte_size保留，source_product=null。对端独立确认2记录/2明细、重复重放无新增；其其他33/33验收仅作为对方报告信息，不计入我方测试数。

我方未读取选品源码/DB；只读其允许的CONTRACT/PLAN。没有启动或停止对方程序。对端已经关闭其任务窗口并报告PID7856、PG PID20096及端口64115全部退出；我方临时HTTP/SQLite也由测试finally关闭。

**未执行**：生产服务器、公网真实外部服务、实际Temu上架、真实商品、桶、模型、收费API、压测、额外边界矩阵。接收服务不可达是我方配置已核不监听的任务loopback端口，不是擅自停止对方服务制造故障。

## 既有回归未通过项（不能隐藏）

选择运行`external_exports.test.js`：
- 已通过5项：毛利率快照；未完成表格流程阻断；自动版本固定/幂等冲突；HTTP空body/非法body认证语义；幂等/版本/租户/快照/下载及中断恢复。
- 失败3项：
  1. 第81行“自动导出最多三轮完整校验”——测试期待create调用预检exporter三轮，实际seen=[]。
  2. 第111行“422不重试；校验期间模板契约变更仍冲突”——Missing expected rejection。
  3. 第232行“校验图片与最新物流…”第243行——改verifyExport后期待false，实际true。
- 为归因，将**未修改HEAD**通过git archive导出到任务runtime/head-baseline，无新worktree、不改工作区；相同三个用例全部同样失败（job pwsh-149bd5c1b02c4b01 exit1）。可据此区分已有测试假设失配，而不是把失败改绿。
- 原全文件运行进入旧并发用例等待create预检回调，当前实现已不调用该回调，停滞；终止仅本任务job pwsh-fb59e6f5daf246f5，状态killed，无正常退出码。随后改按名称运行明确用例，不把中断当通过。
- `lenient_export_test.py`依赖缺失根文件`商品上传模版-衬衫-Y1.xlsx`，setUpClass失败，0 tests/exit5。没有复制其他相似模板假冒缺失文件。另一个真实存在模板已经由新增正确性测试通过。

## 实现过程失败与修正
- 初始PATH没有python，py启动器找到Python3.12；现有pypinyin未安装。创建本任务venv并仅安装既有pypinyin==0.55.0，未改系统Python依赖。
- npm.ps1被Windows执行策略拒绝，外层exit0不能视为安装成功；改调用标准npm.cmd后锁定依赖安装成功。
- Python合成fixture第一次遗漏项目固定字段、第二次声明成分列但缺选项，均3错误/exit1；修正fixture而非放松业务规则，再3/3通过，最终加真实模板用例4/4。
- 新增真实bootstrap测试第一次未注入既有必需apiFetch适配器，Node2通过/1失败，修正为禁止外网的测试适配函数后最终3/3通过。没有改业务初始化绕过要求。
- 审计摘要第一次使用当前PowerShell/.NET不支持的SHA256.HashData，得到null且错误输出，未使用该值；改用SHA256.Create().ComputeHash成功。

## 范围限制
当前每整批生成作为一个事件；接收合同100产品/2MiB，超限不裁剪、不丢本地快照但保持pending，未实现分片/容量保证。正常验收为小批次合成数据，不可扩称压测或无限批量通过。

不记录.env、认证秘密或远端错误正文。所有打印的测试身份/记录ID均合成业务标识，不是认证凭据。公开合成token仅由选品合同授权loopback使用。
