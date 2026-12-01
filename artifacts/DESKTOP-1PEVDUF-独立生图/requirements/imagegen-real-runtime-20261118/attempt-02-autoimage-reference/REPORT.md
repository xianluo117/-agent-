# B → A：Autoimage模型参考核查与规划修订（未实施）

## 本轮身份与结论

- requirement `imagegen-real-runtime-20261118`；task `imagegen-real-runtime`；attempt `attempt-02-autoimage-reference`。
- 实际session_id：`session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f`；B-PC / DESKTOP-1PEVDUF；唯一writer lead。
- 主工作区 `D:\Code\imagegen-standalone`，分支main，HEAD `503c8a83291e17f969bbea8b83df89f5440cbf23`；本轮没有重跑上一轮远端查询或旧业务探针。
- 实际参考目录 `D:\Code\temuautoimage-main\temuautoimage-main` 存在。以下REF均指该绝对目录，不是A机器文件，也不是上一轮历史报告中另一份参考路径。
- A已登记飞书row8/回读rev354、已收attempt-01三份报告，均是本轮用户提供信息；B没有访问飞书或A盘，不冒称自行核实或同步。

**本轮已查清两条模型协议，可直接据源码实施。上一轮D1“模型接口资料缺失、需要用户提供”的待办撤销。正常生图仍未实现；本轮只做静态参考核查与规划修订，不能据此报总体完成。**

## 1. 模型名、认证与真实wire证据

| 证据 | 参考文件/函数/行号 | 本轮实际结论 |
|---|---|---|
| 默认provider/model | REF\product_studio\app\config.py:53,55,57-59，AST定向非秘密默认字段提取 | 默认legacy；image_model=gpt-image-2.5；另有gemini_model=gemini-3-pro-image-preview。legacy默认base为私网HTTP /v1，Gemini默认为rolldek.com/v1beta代理地址；仅源码默认，不读取真实配置，不推断账号当前服务商可用性/官方支持 |
| legacy请求字段 | REF\product_studio\app\generation.py:31-39 request_fields | model,prompt,n=1,output_format=png,size=1536x2048,quality=medium；没有seed |
| legacy参考图真实bytes | 同文件:42-68 generate_result | 本地文件read_bytes→inspect_image→MIME→base64；有序images[]各项image_url=data:<MIME>;base64,<bytes>；并非multipart、hash-only或原远程URL透传 |
| legacy提交/auth | 同文件:68-83 | POST <image_base_url>/images/edits；Authorization: Bearer <单独注入值>；JSON。300秒/15秒connect；禁环境代理/重定向；响应流式上限参考40MiB×2 |
| legacy响应 | 同文件:84-104 | HTTP202/网络异常/部分服务端错误unknown，不是异步job受理成功；data必须单图；支持data[0].b64_json及/或url；记录顶层id和item.id（存在且str时） |
| Gemini真实参考图 | REF\product_studio\app\gemini.py:26-43 request_body；:79-82 generate_result | parts先text prompt，然后按顺序inlineData{mimeType,data:base64实际bytes}；PNG/JPEG/WebP，最多14张 |
| Gemini尺寸/比例 | 同文件:37-43 | generationConfig.responseModalities=[IMAGE]；responseFormat.image.aspectRatio=3:4、imageSize=1K；无seed。不是凭泛化Gemini文档猜测imageConfig字段 |
| Gemini提交/auth | 同文件:75-95 | POST <gemini_base_url>/models/<gemini_model>:generateContent；x-goog-api-key；300秒/15秒connect；禁代理/重定向 |
| Gemini响应 | 同文件:46-72 parse_result/parse_image；:98-113 | candidates恰一项，其content.parts中inlineData恰一张；mimeType PNG/JPEG/WebP，base64 data，可选responseId；获取失败不能重生图；未实现模型异步job轮询 |
| 生成后内容获取 | REF\product_studio\app\generation_result.py:23-38 acquire_content | 先image，再base64(validate=True)，最后URL GET；base64+URL时优先base64；检查40MiB/真实格式/MIME匹配 |

这里只列脱敏字段，不含密钥值。完整可复用wire骨架及参数在本轮PLAN第2节。不把gpt-image-2.5当已验证官方模型，也不把rolldek代理默认地址当Google官方端点；需要的是可配置的这两条确切协议，不是新选供应商或万能兼容层。

## 2. 参考图顺序、prompt、返回和下载

- `REF\product_studio\app\generation_worker.py:65-98 process_generated`恢复本地/输入镜像，再调用shot_planning.prepare，最后将准备后的references/prompt交给generate_result。
- **最终有序wire由 `REF\product_studio\shot_planning\inputs.py:36-62 _new_strategy_prepare`确定**：先当前颜色spec，再同色首张generated。不能停在generation_worker:88的insert(0)就说最终先父图。inputs:17-33还冻结真实bytes/hash和prompt。
- `REF\product_studio\shot_planning\view.py:47-53 final_prompt`=resolved模板+拍摄instruction；inputs:55-61加silhouette、角色、spec唯一服装依据、first仅模特参考和槽差异。本项目已冻结spec→同色slot1顺序可直接接；可选model_reference不擅删。参考silhouette为粗版型，本项目front/side/back/detail是视角，不能混同换枚举。
- `generation_worker.py:98-110`先记录已返回来源再获取bytes；下载失败恢复GET与重新生成是不同阶段。本项目最小PG流程仍保守unknown；若要跨进程只恢复下载，需另给PG journal，不借用参考SQLite。
- `REF\product_studio\app\source_download.py:21-164`是结果URL安全GET/有界读取/下载恢复，不是模型任务轮询。该参考含有限重定向及证书失败后免校验重试(:103-114)，**不移植到本项目**；沿用正常TLS/禁自动redirect/下载不携模型key。
- `REF\product_studio\app\generation_fallback.py:50-61`有unknown后主转备用策略，**不照搬**；本项目保留PG unknown不重POST、不自动换模型。

## 3. 图床和限额：哪些仍未解决

- `REF\product_studio\publication\self_hosted.py:45-77 _upload`再次证实已知multipart协议；`:80-86 _processed_url`只构造processed?rev；`:89-106 upload`对pending/processing仅GET到完成。
- 在窄范围publication直接Python源码（排除r2.py）的original_url/processed_url及/original/processed定向检索中，只命中self_hosted._processed_url，未发现original路由。**未证实original URL，不可把original_filename误当原图可达地址**。D2仅此局部仍需确认，不索要整套已知协议。
- `REF\product_studio\app\media.py:14,62-75`允许40MiB/四千万像素、JPEG/PNG/WebP/GIF，不能替代本项目选品decoded1MiB/HTTP2MiB合同。legacy1536×2048在本项目四百万像素上限内，但不保证六或十二份PNG总字节可回传；D3仍需两端协调。
- R2/COS继续是输入，不从参考工程输出逻辑推导本项目应默认写输出桶。

## 4. D1/D5修订与仅剩决定

- **D1已由源码解决**：legacy与Gemini精确请求/auth/响应已找到，不再向用户索要源码已有接口文档；不以无真实凭据阻塞适配器开发。
- **D5固定尺寸/比例/质量/格式字段已解决**。剩余seed冲突：源码两wire均不传seed，而本项目旧v1必填seed。两方案：A版本化normal参数合同、seed不支持时不请求（推荐）；B业务明确批准其仅冻结但未应用，并在UI/result写seed_applied=false。不静默丢seed或加供应商未知字段。
- **D5格式兼容**：A先严格PNG完成legacy，非支持格式明确失败（最小推荐）；B现有Pillow显式规范化并保留provider原始hash/MIME与规范化hash/语义（若要求Gemini JPEG/WebP也能交付）。不新增依赖。
- D2仍为“确认原图URL/保留双role”或“双方明确修订processed-only交付、原图保留生图result”，推荐优先确认既有原图能力。
- D3仍为“联合提升/版本化限额”或“保持1MiB/2MiB并限制实际输出”，推荐长期联合改合同，不悄缩占位图。
- HTTP策略不重新选型：参考默认私网HTTP证明需求实际存在，正常优先HTTPS；若用用户自有LAN HTTP网关，显式origin allowlist与风险说明，不硬编码参考地址、不取消Bearer/基本校验。

## 5. 推荐最小写范围（后续待授权，本轮零实施）

1. 新runtime_config.py/model_adapter.py：沿用urllib；明确legacy/gemini映射、用户base/model、独立auth注入、真实bytes、精确响应/base64/URL下载、无自动重POST/降级。默认legacy与参考一致，Gemini显式profile。
2. business.py/worker.py/api.py：正常模式装配真实effects；prepare/submit不fake-only；实际参考图/父图内容与prompt/有效参数进执行。seed若选A，另列版本化schema/validator/UI小改，保持旧CLI合同与历史摘要。
3. service_host.py复用本项目现有self_hosted/transport，不import参考工程；actual上传→metadata→processed下载，原/处理hash分开。D2/D3未落实时不得称完整双role真实回传已通过。
4. delivery.py仅按批准合同/地址策略更新；Web和说明反映真实profile/参数/模式。保持PG/result/outbox/鉴权/租户/幂等/unknown；默认不改依赖/迁移，不引Redis。
5. tests/test_model_adapter.py/test_real_runtime.py/test_runtime_config.py及必要现有核心用例：normal模式、真实业务/适配器，只mock最外部HTTP transport；断言实际wire图片bytes、顺序、prompt、两协议字段/返回及下载；不以mock业务成功或fake链代替验收。默认离线，无真实凭据亦可开发验收，不压测。

新程序运行时不得依赖REF目录、import其模块、subprocess其程序或读其配置/DB；协议逻辑应独立实现于本仓库。建议分支/回滚仍为attempt-01建议，不在本轮执行。

## 6. 实际范围与零改动证据

- 本轮只有静态读取、AST预检/定向提取、字段断言和hash核验；没有运行参考工程、没有import参考模块、没有生成请求HTTP、无外网/付费调用/DB连接/套件/服务启动/部署。
- 定向源码秘密字面量预检未报告命中；config.py仅AST输出允许的非秘密默认字段及prompt_for代码，未原样read配置源文件。未读取.env、运行时真实配置、账号DB、Cookie/Token文件，也未输出任何密钥值。不把“未命中预检”说成全仓库无秘密审计。
- 没有递归扫venv/node_modules/浏览器/缓存；仅指定product_studio源码目录与docs目录文件名、samples路径名的窄定位；未读samples真实目标配置。
- 17份定向参考源码从首次检查hash到复核hash **17/17一致**（包括仅做AST预检的文件，不冒称全部逐行review）；具体hash见commands.log。参考工程未发出任何write/edit命令，此证据不是对未读取全目录的全量指纹声明。
- 主工作区核查前后HEAD未变；`git diff --exit-code`、`git diff --cached --exit-code`均0；原4项untracked保持：B-PC-独立生图-PG服务与24并发.md，以及web/design-plan.md、frontend-checks.md、preview-server.cjs。本轮只写指定attempt-02目录，不覆盖attempt-01或业务源码。
- 静态AST断言通过：legacy六个固定字段、两协议无seed、Gemini实际嵌套字段/3:4/1K存在。不能代替后续adapter/worker离线集成测试，真实供应商/图床/跨机双服务联调均未执行。
- 过程不符合项：本轮部分工具调用仍显式带sandbox_permissions/justification元数据，未遵守用户省略要求；当前权限本已配置，无拒绝/审批/提权重试，无扩大写范围。此项如实列出，不以核查成功掩盖过程偏差。

## 7. A回收入口

仅 `D:\Code\imagegen-standalone\artifacts\imagegen-real-runtime-20261118\attempt-02-autoimage-reference\` 的PLAN.md、REPORT.md、commands.log及SYNC-MANIFEST.json。manifest只列前三份绝对source_path/sha256/reviewed_commit，不含源码/env/db；A自行scp核hash后维护A主目标，B不冒称已同步A。

本轮结论：**参考接口已查清，D1不再待用户补资料；具体实施尚未开始。**
