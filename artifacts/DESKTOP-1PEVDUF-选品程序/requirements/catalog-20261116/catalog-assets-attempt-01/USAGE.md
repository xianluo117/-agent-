# 离线显式资产交接使用说明

工作目录：`D:\Code\xuanping-worktrees\catalog-20261117`。无需安装依赖、数据库或凭据。此模块依赖已交付独立CLI的位置；不修改其源码。

## 直接复现本轮业务测试（推荐演示）
```powershell
$p = 'D:\Code\imagegen-standalone\.venv\Scripts\python.exe'
& $p -B -X utf8 -m unittest test_catalog_assets -v
```
真实运行输入冻结/PNG/合同/hash校验、两颜色六任务fake生成/消费及商品来源关联；临时状态/资产在TemporaryDirectory。只有模型、存储、图床外部依赖为fake，不能据此声称真实桶已实现。

## 手工准备显式draft和source
已有示例 `D:\Code\imagegen-standalone\examples\handoff\draft.json` 及旁边资产可只读使用。示例是合成业务身份，绝非真实catalog映射。生产者应自行提供经过确认的同版draft，本文不猜映射。
在一个**新建且独立的本地目录**中创建 `source.json`，UTF-8无BOM：
```json
{"source_type":"fixture","source_record_id":"explicit-fixture-row-1","source_snapshot_sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}
```
这个hash仅是格式正确的合成上游声明，**未验证来源快照字节**。登记与回执中的 `source_snapshot_verification=caller_claim_unverified` 明确这一点；图片sha256则由既有CLI对实际字节计算/验证。不得拿此声明当真实采集证据。

## 冻结任务包
先创建工作目录，例如 `D:\Code\xuanping-worktrees\catalog-20261117\artifacts\catalog-assets-demo-local`（如果已存在，请另选新目录；不要覆盖）。将source.json放入该目录：
```powershell
$p = 'D:\Code\imagegen-standalone\.venv\Scripts\python.exe'
$ig = 'D:\Code\imagegen-standalone'
$work = 'D:\Code\xuanping-worktrees\catalog-20261117\artifacts\catalog-assets-demo-local'
& $p -B -X utf8 -m selection_pipeline.catalog_assets --imagegen-root $ig --python $p freeze "$ig\examples\handoff\draft.json" "$work\source.json" "$work\request" "$work\registry.json"
```
输出既有 `imagegen.input/1.0.0` 包（input.json、READY、图片）及本地provenance登记。相同命令重跑校验幂等；改变source或draft不覆盖旧登记。

## 独立生图离线执行及消费
以下独立CLI命令须在独立程序目录运行，仅state/result写入上面的独立工作目录；使用既有默认fake，不配置真实服务：
```powershell
# 在 D:\Code\imagegen-standalone 中执行；不改源码
$t = & $p -B -X utf8 -m imagegen_service --state "$work\state" submit "$work\request" | ConvertFrom-Json
& $p -B -X utf8 -m imagegen_service --state "$work\state" worker-once --task-id $t.task_id
& $p -B -X utf8 -m imagegen_service --state "$work\state" export $t.task_id "$work\result"
```
回到选品工作目录执行：
```powershell
& $p -B -X utf8 -m selection_pipeline.catalog_assets --imagegen-root $ig --python $p consume "$work\result" "$work\request" "$work\registry.json" "$work\receipt.json"
```
result/input/hash/生成代次/图片/发布回执验证失败时不创建成功关联。回执保留source、product、input_assets、result_package和验证后items。相同成功结果重放幂等，冲突拒绝。

## 边界与恢复
- 这是单用户受信本地文件系统离线桥；hash不是签名、租户授权或业务确认。
- 不自动采集、不查询catalog/PG；不实现R2/COS adapter、下载、HTTP、Web、MCP或向量。
- 仅支持独立合同已有PNG限制，非任意JPEG/WebP支持。
- 包已发布但registry写失败时，留下未登记包供人工对账，不自动认领或删除；换目录重试前先核对原因。
- registry/receipt为create-once文件，尚无崩溃原子发布/断电恢复保证；部分文件可能须人工对账。禁止把文件存在本身当成功，必须命令成功且完整解析、绑定验证。
- 禁止在实际业务库或凭据目录执行。停止使用新增CLI即可回滚；不清理其他人文件。
