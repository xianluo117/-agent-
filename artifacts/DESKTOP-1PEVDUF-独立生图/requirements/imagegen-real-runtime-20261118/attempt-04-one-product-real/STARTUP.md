# B-PC正常模式启动与复用说明（仅文档交付）

- 机器：B-PC / DESKTOP-1PEVDUF；工作目录：`D:\Code\imagegen-standalone`。
- session：`session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f`。
- 已提交基线：`503c8a83291e17f969bbea8b83df89f5440cbf23`；normal实现仍为未提交工作区内容，不能仅checkout该基线就认为包含本轮功能。
- 最终实现内容集：`01e3f3d1aad6e7a1117fdb2faffc35daa4c82405aa89ea86a845f32dcdc82009`，沿用已有SOURCE-HASHES.json与独立审查记录；本文件不修改其清单。

## 1. 当前状态与本次文档动作

**上轮验收结束时，测试API和worker进程已停止。** 历史Web地址`http://127.0.0.1:18787/`不是当前仍在线服务的承诺。本轮只读文档/源码必要范围、执行两个入口的`--help`并核hash；没有启动/重启服务、连接PG、请求模型/图床/LLM或重跑验收。

本项目专属PG数据和effect journal按上轮证据保留，供复用/审计；本轮没有重新检查它们当前进程存活状态。不能把“目录保留”说成“数据库此刻正在运行”。这是本地源码运行与授权测试记录，**不是生产部署、常驻托管或跨机访问已配置完成**。

## 2. 实际核过的模板与入口

| 路径 | 用途 |
|---|---|
| `D:\Code\imagegen-standalone\examples\service-config.example.json` | 正常服务配置字段模板；仅说明，不会自动加载；包含占位值，不能直接作为可用配置 |
| `D:\Code\imagegen-standalone\docs\NORMAL-RUNTIME.md` | normal协议、无seed、图床原/处理图、容量与unknown规则 |
| `D:\Code\imagegen-standalone\README.md` | 源码启动、PG准备、API/Web使用；其中PowerShell离线示例明确是可选offline，不用于正常生图 |
| `D:\Code\imagegen-standalone\.venv\Scripts\python.exe` | 本机上轮真实验收及本轮help实际使用的解释器 |
| `imagegen_service.api:create_app` / `imagegen_service.worker` | 正式API工厂与独立worker；不是验收替身脚本 |

JSON模板中的对象/数组环境值需通过安全注入转成JSON字符串。程序不自动读取模板、`.env`、DPAPI文件或先前终端环境；不要把真实key/token填进模板、源码、Git或本文。

## 3. 复用同一PG与effect journal

上轮已实际核验的本项目资源：

```text
PG host:          127.0.0.1
PG port:          25439
database / role:  imagegen_real / imagegen_real
IMAGEGEN_DATABASE_URL:
  postgresql://imagegen_real@127.0.0.1:25439/imagegen_real
PG data:          D:\Code\imagegen-standalone\.imagegen-state\one-product-20261118\pgdata
IMAGEGEN_EFFECTS_ROOT:
  D:\Code\imagegen-standalone\.imagegen-state\one-product-20261118\effects
PG binaries:      D:\Program Files\PostgreSQL\18\bin
```

该PG是loopback-only、trust认证的隔离测试实例，不是生产账号安全范本；不要公开其端口，不要改指5432、其他项目库或catalog库。保留上述data目录与effects根，不运行initdb、不重建/清空库、不删除intent或换空journal目录来绕过unknown。PG保留任务/结果/outbox，journal保留每阶段intent、模型原bytes、图床remote ID/回执；必须一起保全。

已完成对象：

```text
tenant_id: one-product-20261118
product_id: 803185127170
source_generation: 1
task_id: 8fa86cc8-fc5f-49dd-a76d-ec653209c5ce
result_id: 5bb05eb0c720f3c938d3278a0ea5d18b781ce05c3ff902cb1d1bba5afe586aa5
```

最后实测状态：succeeded / delivered、生成attempt1、三槽六资产。结果可在API启动后按原tenant和task读取，不需要重新提交、activate或生成。

### 防止启动后意外产生费用的顺序

1. **默认先只启动API，不启动worker。** API启动会执行本服务既有幂等迁移SQL（会写库），但不会自行执行模型；本轮文档交付没有执行此动作。
2. 用户之后若要启动worker，先确认DSN仍指上述专属库，并只读核对所有任务状态和outbox。下面是供用户执行的审计命令，本轮未执行：

   ```powershell
   & 'D:\Program Files\PostgreSQL\18\bin\psql.exe' -h 127.0.0.1 -p 25439 -U imagegen_real -d imagegen_real -v ON_ERROR_STOP=1 `
     -c 'SELECT current_database(),inet_server_port();' `
     -c 'SELECT task_id,status,fence,cancel_requested FROM imagegen_service.tasks ORDER BY created_at;' `
     -c 'SELECT task_id,result_id,delivered_at IS NOT NULL AS delivered FROM imagegen_service.outbox;'
   ```

3. **存在未明确授权的queued/running任务就不要启动worker。** worker启动会自动领取queued任务；`--concurrency 1`只限制并行数，不限制累计付费任务数。`--no-delivery`也不是禁生成/试运行开关，它只关闭结果投递。help中没有“只读worker”或dry-run选项。
4. held不会自行生成，但Web“提交生图任务”会继续activate；仅查旧结果时不要点击提交/重试激活，不POST新任务，不换request/task ID重做已完成对象。
5. unknown先查PG、journal和已知provider/host ID对账，不改状态、不删intent、不盲重POST。若只有pending outbox，worker可能自动重放同一结果到catalog；这不是新模型生成，但仍是实际HTTP写操作，应先确认投递目标与授权。

若PG已停，先由本机资源负责人核对data目录、postmaster记录与端口归属，再恢复**同一个**实例。上轮实际用过的启动形态如下，仅在确认该实例确已停止且25439未被其他进程占用后由用户执行；本轮不执行：

```powershell
& 'D:\Program Files\PostgreSQL\18\bin\pg_ctl.exe' `
  -D 'D:\Code\imagegen-standalone\.imagegen-state\one-product-20261118\pgdata' `
  -l 'D:\Code\imagegen-standalone\.imagegen-state\one-product-20261118\postgres.log' `
  -o '-p 25439 -h 127.0.0.1' -w start
```

不要重复start已运行PG，不碰对方catalog的PG/调度任务。本说明未新增跨会话常驻PG托管方案。

## 4. 非秘密配置名称和已实测取值

API与worker使用各自进程环境，两个终端都需安全注入一致配置；API终端中设置的变量不会自动同步到另一个已打开终端。

| 完整环境变量名 | 本次已核值/说明 |
|---|---|
| `IMAGEGEN_DATABASE_URL` | 上节专属PG locator（本测试无密码）；必须核对目标 |
| `IMAGEGEN_OFFLINE` | `0`；normal缺配置报错，不退fake |
| `IMAGEGEN_MODEL_PROVIDER` | `legacy` |
| `IMAGEGEN_MODEL_BASE_URL` | `https://rolldek.com/v1` |
| `IMAGEGEN_MODEL_NAME` | `gpt-image-2.6`，本次实际模型；不要擅自改名 |
| `IMAGEGEN_MODEL_PROFILE_VERSION` | `real-v1`，和冻结任务一致 |
| `IMAGEGEN_MODEL_TIMEOUT` | 本次`300`秒 |
| `IMAGEGEN_MODEL_MAX_RESPONSE_BYTES` | 本次`67108864`（64MiB）；模板示例为32MiB，并不自动覆盖实测配置 |
| `IMAGEGEN_MODEL_MAX_IMAGE_BYTES` | `16777216`（16MiB） |
| `IMAGEGEN_MODEL_MAX_PIXELS` | `4000000` |
| `IMAGEGEN_MODEL_DOWNLOAD_ORIGINS_JSON` | 本次`["https://rolldek.com"]`；URL-only结果需批准其实际下载origin，不能自动放开CDN |
| `IMAGEGEN_MODEL_ALLOW_HTTP_ORIGINS_JSON` | 默认`[]`；本次模型HTTPS不需明文例外 |
| `IMAGEGEN_HOST_ORIGIN` | `https://qiyeimage.xiaoc-ai.com` |
| `IMAGEGEN_HOST_EMPLOYEE_ID` | 本次`excel`，须与注入token授权身份一致 |
| `IMAGEGEN_HOST_CONFIG_VERSION` | `self-hosted-v1` |
| `IMAGEGEN_HOST_RATIO_WIDTH` / `IMAGEGEN_HOST_RATIO_HEIGHT` | `3` / `4` |
| `IMAGEGEN_HOST_MIN_SHORT_SIDE` | `1024` |
| `IMAGEGEN_HOST_POLL_MAX_SECONDS` | 本次`180` |
| `IMAGEGEN_EFFECTS_ROOT` | 上节原effects绝对路径，不能换空目录绕过历史intent |
| `IMAGEGEN_CONCURRENCY` | 建议`1`，并用命令参数显式固定；不表示只允许一个累计任务 |
| `IMAGEGEN_HTTP_MAX_BYTES` | 本次`100663296`（96MiB） |
| `IMAGEGEN_RESULT_MAX_BYTES` | 本次`67108864`（64MiB累计decoded）；默认仅1MiB，不能忽略 |
| `IMAGEGEN_CATALOG_TIMEOUT` | 本次`90`秒 |
| `IMAGEGEN_CATALOG_ALLOW_HTTP_ORIGINS_JSON` | 本次`["http://127.0.0.1:63236"]`；仅明确批准的catalog origin，Bearer仍必需 |

catalog地址`http://127.0.0.1:63236`及其HTTP128MiB/decoded90MiB预算是上轮恢复后证据，不保证对方此刻仍在线或授权未变；需要投递前由catalog负责人确认当前HANDOFF。只浏览本服务旧结果不要求catalog在线。

### 必须安全注入、本文不列值的字段

- `IMAGEGEN_MODEL_API_KEY`：模型key。
- `IMAGEGEN_HOST_TOKEN`：图床已授权token；employee必须对应。程序不会自动用username/password重新登录，本文不再请求或刷新token；原token是否过期未重新验证。
- `IMAGEGEN_TOKENS_JSON`：API Bearer访问令牌→tenant映射，至少一项；查看本次旧结果时映射tenant须为`one-product-20261118`。
- `IMAGEGEN_CATALOG_CONFIG_JSON`：tenant→`{url, task_token, result_token}`。本次catalog明确允许其单租户bearer用于两个调用槽位；不要擅自假定其他部署也共用token。

上轮测试API访问令牌是编排进程内随机产生，**没有持久化为默认登录口令**，不能从报告或PG恢复。复用旧PG时可以安全生成/注入新的API访问令牌并仍映射到原tenant；这本身不创建任务、不调用模型。供应商key、图床token和API用户令牌不是同一用途，不要混用或在控制台/日志打印。

上轮供应商/图床/catalog凭据只在指定private-tests目录以DPAPI密文保留（含`credentials.dpapi`、`image-host-runtime.dpapi`、`catalog-runtime.dpapi`）；业务服务不会自动加载这些文件。若要复用，由有权限的B端用户通过既有获准方法在内存中解密并注入相应进程；本文不附明文JSON、密钥、自动登录/重跑脚本。本轮没有重新读取这些密文或凭据。密文是用户绑定的，A机器直接复制不能视为可解密/可用方案。

## 5. 正式启动命令（本轮只help核对，没有执行启动）

### 终端1：B本机API/Web

确认复用库与journal、安全注入上节配置后：

```powershell
Set-Location 'D:\Code\imagegen-standalone'
& .\.venv\Scripts\python.exe -B -X utf8 -m uvicorn imagegen_service.api:create_app `
  --factory --host 127.0.0.1 --port 18787 --no-access-log
```

等待API启动/迁移完成，再在**B本机浏览器**打开：

**http://127.0.0.1:18787/**

页面静态资源公开，业务接口须`Authorization: Bearer <用户安全持有的访问令牌>`。在页面填与新注入映射一致的token和tenant；token只在页面内存，不从URL读取、不存localStorage。正常模式读取鉴权`GET /v1/runtime`，显示模型/profile，隐藏seed；当前normal参数严格`{}`。

仅复核旧成果：使用“任务找回”输入上述task_id，查询状态/结果/分角色下载；不要提交新任务。`GET /v1/tasks/{task_id}`和`GET /v1/tasks/{task_id}/result`读取PG既有结果，不需要运行worker或再次付费。

### 终端2：独立worker（仅明确需要且通过队列审计后）

两个终端安全注入相同模型/图床/profile/PG/effects/catalog配置。在确认无未授权queued/running任务、且确实要恢复后续处理/投递或执行另行授权任务时：

```powershell
Set-Location 'D:\Code\imagegen-standalone'
& .\.venv\Scripts\python.exe -B -X utf8 -m imagegen_service.worker `
  --concurrency 1 --lease-seconds 60
```

**单纯查看本次succeeded/delivered结果时，不启动这条worker命令。** 不运行`tests/run_one_product_real.py`或`tests/probe_host_one_product.py`来“打开工作台”：它们是一次性授权验收编排，不是正常启动入口，可能发起真实外部请求；本轮没有运行它们。

## 6. A浏览器与localhost边界

`--host 127.0.0.1`只监听B本机。**A浏览器中的127.0.0.1指A自己，不是B**，因此不能直接用A浏览器打开该地址访问B工作台。上轮验证的是B本机访问，没有验证A→B的浏览器连接。

若用户需要从A访问，必须另行配置并验证受控SSH端口转发或TLS反向代理/访问控制。本文没有已核实的A→B SSH账号、主机可达地址、证书或防火墙规则，故不编造一条声称可直接使用的跨机命令；也不擅自把监听改成0.0.0.0或开放PG/HTTP端口。此项不构成已完成生产部署。

## 7. 停止与保全

1. 若启动过worker，先在其终端按`Ctrl+C`，等待正在执行的调用结束和`worker_stopped`；停止领取后不承诺撤销已经发给供应商的请求。不要把硬杀进程/删intent当作取消或退款。
2. 然后在API终端按`Ctrl+C`，等待Uvicorn关闭。仅启动API浏览旧结果时只需停API。
3. 通常保留本项目PG与effects以便后续查阅，不删除库/数据目录/journal。需要停PG时，先由资源负责人确认精确目录和PID/端口归属、没有API/worker再使用该库，再按原资源记录操作；不要停止catalog或其他项目PG。本次文档没有停止任何服务。
4. 所有这些直接终端启动进程都不是守护服务，不能保证退出终端/SSH/DSH会话后常驻；本项目没有在此次文档中配置计划任务、系统服务或生产反代。

## 8. 本文证据和缺项

依据已读正常配置模板、NORMAL-RUNTIME、原HANDOFF、API lifespan/PG迁移和worker源码，以及本轮实际`python -m imagegen_service.worker --help`、`python -m uvicorn --help`（均exit0）。没有额外测试、服务启动、外部HTTP、DB操作或秘密读取。

未重新验证：PG当前存活、模型/图床/cat凭据时效、catalog当前在线状态、A→B可达、浏览器人工操作或生产安全/常驻部署。原单品实测三模型200、六公开图hash/实际1086×1448、delivered与双方PG证据仍以既有九份产物为准，不用本文改写历史。

本轮只新增本文件和STARTUP-SYNC.json；原PLAN/CONTRACT/HANDOFF/REPORT/TESTS/REVIEW/commands/SOURCE-HASHES/SYNC-MANIFEST九份文件及原实现均保持不变。
