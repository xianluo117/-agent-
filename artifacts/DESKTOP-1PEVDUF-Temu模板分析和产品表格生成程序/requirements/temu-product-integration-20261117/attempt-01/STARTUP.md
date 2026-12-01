# STARTUP — Productxlex Temu生成记录同步

## 运行约束
仍是本项目Node/Express + React + Python + 本地SQLite，不依赖选品进程启动。选品独立FastAPI/PG，仅通过HTTP。未配置同步时照常模板解析/编辑/导出，并保留pending。

本轮实测Node v26.13.1、Python 3.12；项目README推荐Node24和Python>=3.9。未验证所有其他版本。所有命令从`D:\Code\temuproductexcel`执行。

## 依赖与启动
沿用现有package-lock/requirements，不新增技术栈。生产依赖与管理员初始化继续遵循本项目原说明；项目约定执行`npm run`前需管理员确认，本轮没有执行它。

```powershell
# Windows下调用npm.cmd，避免默认npm.ps1执行策略冲突；仅需要时安装
npm.cmd ci --ignore-scripts --no-audit --no-fund
# 后端实际使用的python须在PATH，既有依赖按requirements安装
python -m pip install -r requirements.txt
# 确认本项目原管理员/模板配置后，沿用独立API启动
node server/index.js
```
这些是运维启动说明，本轮未启动默认生产server/index.js、未部署或初始化生产DB。前端使用既有启动器/反代，不能把本轮临时build目录当已部署。

## 新增服务端配置
仅在API服务器进程环境或现有根.env中由运维追加，不覆盖其他项，不提交秘密。本轮未读取/改写任何实际.env。

| 变量 | 含义 |
|---|---|
| `TEMU_SYNC_BASE_URL` | 选品HTTP根地址，可有反代前缀；不要再次附加`/v1/temu/generation-records`。非loopback必须HTTPS。不能含用户名密码/query/hash。 |
| `TEMU_SYNC_TOKEN` | 选品分配的Bearer秘密，须有temu:write；查询验收另须temu:read。不要填浏览器、写日志或提交仓库。 |
| `TEMU_SYNC_TENANT_ID` | 选品配置的字符串租户，与token绑定租户相符；ASCII `[A-Za-z0-9_.:-]{1,128}`。不是本地ownerId。 |
| `TEMU_SYNC_TIMEOUT_MS` | 可选，默认5000ms，限制100–30000ms；只影响同步动作，不阻塞Excel生成。 |

使用现有环境白名单加载，进程环境优先。修改环境后重启API以重新加载。不要通过浏览器全局配置API存这些秘密；新UI根本不提供密钥输入。

本轮`127.0.0.1:18765`及公开合成token只用于已经结束的任务窗口，**不是运行默认值或生产凭据**，窗口已关闭。

## 本地记录与状态
- 仍使用`data/external/workspace.sqlite`。首次打开自动执行增量迁移v4，仅新增Temu相关表，无破坏性变更。
- `temu_sync_identity`持久producer；迁移/恢复时应保留同一SQLite身份及outbox，不能仅复制部分表或重新生成producer后重放旧事件。
- `temu_generations`保存生成内容及pending/synced，`temu_generation_exports`保存导出关联。
- 新成功生成自动尝试一次；远端未配置/离线/401/409/422/无效回执仍pending，不自动删除。
- 既有旧xlsx不会被自动追溯导入；新版生成会产生记录。
- 同内容重复生成可复用事件；内容或版本更新产生新事件，旧历史保留。不可人工改写已有payload或重试换幂等键。
- 第一次发送前绑定tenant；之后改到不同tenant会显示`TENANT_CONFIG_CHANGED`并拒绝误投。需要先恢复正确租户配置，而不是修改旧记录。
- 原有产物保留策略与outbox独立：Excel文件清理不删除生成快照/待同步数据。

## UI补传
本地工作台与外部批次的任务区域有“选品同步状态”：
1. 本地已生成、待同步、已同步计数明确分开。
2. 配置有效后，点击“刷新同步状态”。
3. 选品恢复后点击“补传待同步记录”，再检查已同步计数/接收记录ID。
4. 即使补传请求失败，Excel与已持久记录仍在；再次刷新后重试。

UI计数是上次查询结果，不表示持续实时连接。补传按钮只触发当前批次待同步记录，不能将Excel成功误读为远端成功。

## HTTP补传入口
本地（沿用匿名本地工作台模型）：
- `GET /api/batches/{batchId}/temu-sync`
- `POST /api/batches/{batchId}/temu-sync/retry`

外部Web（沿用原有公共Web权限模型）：
- `GET /api/web/external/batches/{batchId}/temu-sync`
- `POST /api/web/external/batches/{batchId}/temu-sync/retry`

外部认证API（携带本项目原API Key/会话，**不是选品的秘密**）：
- `GET /api/v1/batches/{batchId}/temu-sync`
- `POST /api/v1/batches/{batchId}/temu-sync/retry`

返回`{configured,pendingCount,syncedCount,items}`；items含`id,localStatus,syncStatus,attempts,lastError,createdAt,productCount,receiptId`，不返回地址/token/原payload。外部API按原batch owner授权；本地入口拒绝访问已登记外部batch。

lastError为静态码：`NOT_CONFIGURED`、`TENANT_CONFIG_CHANGED`、`NETWORK_ERROR`、`HTTP_<状态码>`、`INVALID_RECEIPT`。不要依靠远端错误正文排查，因为正文刻意不持久化/不返回以避免泄密。

## 合同与容量
每事件整批products；当前选品v1上限100产品/2MiB。超过上限仍完整保存在本地pending，不静默裁剪，但本轮未自动分片，须协调分批生成/接收端协议扩展后解决。不同内容不能重复使用旧幂等键。
未知真实1688来源版本时source_product=null。模板绑定shopId仅作实际关联，不代表Temu已发布；接收端固定draft与temu_platform_id=null。

## 离线复验
本轮隔离venv位于本项目artifacts下，非生产默认Python：
```powershell
$env:PATH = "$PWD\artifacts\temu-product-integration-20261117\attempt-01\runtime\venv\Scripts;$env:PATH"
python -X utf8 scripts/verification/temu_generated_rows_test.py
node --test scripts/verification/temu_sync.test.js
node --test scripts/verification/external_database.test.js
node node_modules/vite/bin/vite.js build --outDir artifacts/temu-product-integration-20261117/attempt-01/runtime/ui-build-verify
```
Node测试默认启动自己的loopback合同替身，不连接真实远端。只有与选品Agent约定新的隔离窗口后，才设置`TEMU_TEST_RECEIVER_URL`复验跨端；不能用生产地址/真实凭据。测试只启动自身服务，绝不运行选品程序或访问其PG。

保留的`runtime/head-baseline`是未修改HEAD的只读测试归档，不是worktree，也不是部署目录。旧测试3项失败与缺模板项详见TESTS.md，不能声称全套回归通过。
