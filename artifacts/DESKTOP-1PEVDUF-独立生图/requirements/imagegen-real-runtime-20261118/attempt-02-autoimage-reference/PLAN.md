# Autoimage参考核查后的增量实现规划（未实施）

requirement `imagegen-real-runtime-20261118`；task `imagegen-real-runtime`；attempt `attempt-02-autoimage-reference`。
B-PC / DESKTOP-1PEVDUF；writer lead；session `session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f`。
主工作区 `D:\Code\imagegen-standalone`；main/HEAD `503c8a83291e17f969bbea8b83df89f5440cbf23`。
只读参考根 `D:\Code\temuautoimage-main\temuautoimage-main`（下文 REF）。本轮不改业务、配置、依赖、DB、服务、Git或参考工程；只写本attempt四份交付物，不覆盖attempt-01。

## 1. 对上一轮结论的明确修订

- **撤销“D1需要用户重新提供模型接口资料”的前提**：指定autoimage源码已经有两条可实现的精确模型协议、默认model/base URL、认证、参考图编码和响应解析。上一轮未核查此参考目录，不能让用户重复提供。
- D1不再是开发阻塞项，也不重新选SDK/供应商技术栈。采用参考工程已有 `legacy`、`gemini` 两个明确provider映射，保留selector。默认顺序沿用源项目 `image_provider=legacy`；不是支持任意OpenAI-compatible合同。
- D5已解决：legacy固定 `1536x2048/PNG/medium/n=1`，Gemini固定 `3:4/1K/IMAGE`，两者参考图真实编码与返回格式明确。**未解决的只剩本项目要求seed与这两条wire均不传seed的合同语义，以及多格式结果如何纳入本项目严格PNG合同**，不是缺key。
- 本轮只是参考核查和增量计划；attempt-01静态/探针成功不等于真实生图实现，本轮同样没有实施/真实供应商实测。
- 维持已确认的 FastAPI/PG/worker/urllib、现有self-hosted图床、独立PG仅HTTP、无Redis。参考工程使用httpx不构成换本项目transport理由。

## 2. 可复用模型合同（精确源码，非万能推测）

所有路径以 REF 为根，行号基于本次读取且有hash的文件。

### 2.1 legacy JSON images/edits

- `product_studio/app/config.py:53,55,57`：静态源码默认base为私网HTTP网关/v1，model=`gpt-image-2.5`，provider=`legacy`；只是代码默认值，**未读取真实配置，不证明当前账号/模型可用、也不证明它是官方OpenAI服务**。新程序不固化参考私网地址；由用户服务端配置base/model。
- `app/generation.py:31-39 request_fields(config,prompt)`：JSON字段且值为 `model=config['image_model']`、`prompt`、`n=1`、`output_format='png'`、`size='1536x2048'`、`quality='medium'`；**无seed**。
- `generate_result:42-68`：generation_enabled必须True；逐个references读实际bytes，inspect_image识别MIME，顺序append到 `images` 数组，每项 `{'image_url':'data:<mime>;base64,<actual bytes>'}`。支持MIME映射PNG/JPEG/WebP/GIF。不是multipart，也不是远程URL直接转发，更不是hash-only。
- `:68-83`：POST `image_base_url.rstrip('/') + '/images/edits'`，header `Authorization: Bearer <注入值>`，JSON body；300秒总请求/15秒connect，禁环境代理和redirect，流式响应上限2×MAX_BYTES（参考MAX_BYTES=40MiB）。新urllib实现保持有界读取，不照搬80MiB为本项目默认。
- `:84-104`：网络异常/202/5xx/408及异常单图响应为unknown；只有明确非2xx部分错误分类为GenerationError。2xx JSON `data`必须长度1；读 `data[0].b64_json` / `data[0].url`（可同时存在），可留顶层id/request_id与item.id/provider_result_id。不能把HTTP202视为已有可轮询job。
- `generation_result.py:23-38 acquire_content`：image优先，其次base64(validate=True)，最后source_url下载；base64+URL时base64优先；校验实际格式/MIME和40MiB字节上限。

脱敏wire骨架（字段来自源码，`<...>`不是可用凭据/图片）：

```text
POST <configured image_base_url>/images/edits
Authorization: Bearer <separately injected image_api_key>
JSON {
 model:<configured image_model>, prompt:<frozen actual prompt>, n:1,
 output_format:"png", size:"1536x2048", quality:"medium",
 images:[{image_url:"data:image/png;base64,<ordered actual image bytes>"}, ...]
}
2xx JSON {data:[{b64_json:<base64>?,url:<image URL>?,id:<optional ID>}],id:<optional ID>}
```

### 2.2 Gemini generateContent

- `config.py:58-59`：静态默认base=`https://rolldek.com/v1beta`、model=`gemini-3-pro-image-preview`。这是代理/部署地址的源码默认，不能推断已直连Google官方或现行供应商能力；新程序仍可配置用户自有base/model。
- `app/gemini.py:26-43 request_body`：parts第一个是text prompt，之后按references顺序读真实bytes→inspect MIME→`inlineData.mimeType/data`。本实现仅PNG/JPEG/WebP，最多14张(`:79-82`)。
- `:37-43`：`contents=[{role:'user',parts:[...]}]`；`generationConfig.responseModalities=['IMAGE']`；**源码确切字段是 `generationConfig.responseFormat.image.aspectRatio='3:4'`、`imageSize='1K'`**，不能凭其他Gemini版本文档擅改成imageConfig。无seed，无n/quality字段。
- `generate_result:75-95`：POST `gemini_base_url.rstrip('/')+'/models/'+gemini_model+':generateContent'`，header `x-goog-api-key:<注入值>`；300/15秒、禁代理/redirect、有界读响应。
- `parse_result:46-64`：candidates恰好一个，从`candidates[0].content.parts`提取inlineData且恰好一张；mimeType支持PNG/JPEG/WebP，记录可选responseId；其余异常unknown。
- `:67-72,107-113`：解码/获取失败unknown，不自动重新生成；没有该模型异步job的submit/query/cancel实现。

```text
POST <configured gemini_base_url>/models/<configured gemini_model>:generateContent
x-goog-api-key: <separately injected gemini_api_key>
JSON {
 contents:[{role:"user",parts:[{text:<prompt>},
   {inlineData:{mimeType:"image/png",data:<ordered actual bytes base64>}}, ...]}],
 generationConfig:{responseModalities:["IMAGE"],
   responseFormat:{image:{aspectRatio:"3:4",imageSize:"1K"}}}
}
2xx JSON {candidates:[{content:{parts:[{inlineData:{mimeType:<supported MIME>,data:<base64>}}]}}],responseId:<optional ID>}
```

两份wire都以本地源码为依据；不是对供应商现行文档/可达性/收费/视觉质量的背书。后续对照源码mock可以立即开发，不需要真实key。

## 3. 参考图、prompt、下载和不应照搬的行为

### 3.1 三槽真实图片/提示词

- `app/generation_worker.py:65-98 process_generated`从参考/R2恢复到本地文件，交shot_planning.prepare后把references传generate_result。
- 新策略实际最终顺序以 `shot_planning/inputs.py:36-62 _new_strategy_prepare` 为准：spec取入参最后项，slot2/3首图取入参第一项；**重组输出images=[spec,first]**。不能只看generation_worker:88的insert(0)误判最终wire先父图。
- `inputs.py:50-61`将spec写为唯一服装颜色/外观依据、first仅模特形象参考，slot差异必须保留；`_copy_images:17-33`冻结各图片实际bytes/hash与prompt后返回这些本地路径。
- `shot_planning/view.py:47-53 final_prompt`使用resolved模板+拍摄instruction；`inputs.py:55-61`再追加粗版型、图片顺序/角色和限制。
- 本项目现有input可选model_reference，参考新策略slot1只spec：**不擅自删除本项目已冻结可选模特图**。其多图wire可承载；仍按本项目现有refs顺序。参考silhouette是粗版型字符串，本项目silhouette是front/side/back/detail，不能复制其粗版型白名单取代本项目枚举。接线时用本项目枚举的视角说明进入prompt并记录execution，沿用本项目已确认语义。

### 3.2 生成后获取不是模型异步轮询

- `generation_result.py:9-20`只描述来源；`generation_worker.py:98-110`先record_result/finish attempt，再acquire_content，已有URL则可只恢复下载，禁止重新生成。此持久化理念可借鉴，不能import其SQLite/DB。
- `source_download.py:21-37,40-52,91-164`有URL检查/public IP过滤/固定IP连接/有界GET/重定向/timeout；**这只是结果URL GET，不是供应商模型job状态轮询**。
- 不照搬 `source_download.py:103-114`证书失败后verify_tls=False回退；本项目继续正常TLS验证、不自动follow redirect、不转发模型key给结果CDN。
- 不照搬 `generation_fallback.py:50-61`unknown主接口转备用的策略。沿用PG dispatch后unknown不重POST、不换模型以免重复收费。也不移植参考无限图床poll或自动登录。

## 4. 图床与限额补充结论

- `publication/self_hosted.py:45-77 _upload`继续证实原有multipart upload字段；`:80-86 _processed_url`仍只构造 `/api/public/images/{employee}/{sku}/{filename_stem}/processed?rev={revision}`；`:89-106 upload`等待pending/processing、GET `/api/images/{id}`直到成功。
- 本轮窄范围publication/*.py（排除r2.py）定向检索无original_url或/original路由证据；`original_filename`只是命名元数据，**不代表原图公开下载路由**。不能宣称原图URL已经解决；不凭空发明/original。
- `app/media.py:14,62-75`参考图/结果上限40MiB、四千万像素，支持JPEG/PNG/WebP/GIF，含可选尺寸/比例校验。两个模型wrapper响应读80MiB。它们不是本项目选品 `catalog.generation-result/1` 已确认的decoded1MiB/HTTP2MiB上限，不能据此擅改对端合同。
- legacy要求1536×2048（约314万像素，在本项目四百万像素内），但不能据像素数保证六/十二份PNG总字节≤1MiB。Gemini 1K为源码参数标签，不臆测供应商实际像素。
- 因此attempt-01 D2（original URL语义）、D3（回传限额）仍未解决，维持原两方案/建议，**不重复索要整个图床合同或再选供应商**。不默认输出写R2/COS。

## 5. 剩余确有必要的业务决定

### N1 seed与固定参数（D5缩小，不是模型接口资料缺失）

源码两条请求均不传seed，不能擅自给供应商添加字段或假称已应用。

- A：为正常服务引入明确版本化参数/profile合同，允许不请求seed；旧offline v1 seed语义保持。UI显示当前adapter不支持seed且不提交；执行记录有效参数、尺寸与不支持seed。优点真实且可用；缺点需要小范围schema/prepare/UI兼容更新。
- B：保留旧v1必填seed为“仅冻结但未应用”，经业务明确批准后在UI/result标记requested/applied分离、seed_applied=false。优点改动较小；缺点字段容易误导，不能声称重现性。
- 推荐A；未决定前可完成wire/bytes/返回/worker配置框架，不将key缺失当阻塞。若坚持“seed必须实际影响供应商”则当前参考不能证明支持，不能杜撰。

### N2 多格式输出（D5的格式部分）

- A：legacy先支持本项目严格PNG，其他格式明确不成功；Gemini parser实现已证实多MIME分支，但不符合当前输出合同的结果明确报格式不支持。优点最小且不静默改字节；缺点Gemini可能返回JPEG/WebP而不能完成业务。
- B：使用现有Pillow明确把JPEG/WebP/不兼容PNG规范化为本项目PNG；保留provider原始hash/MIME与规范化hash/变换标识，用户下载“原生成”究竟指provider原字节还是规范化图要清楚。优点两协议更实用；缺点增加结果字段/语义。
- 推荐先A完成legacy正常链、同时实现Gemini协议；如要求Gemini所有已识别格式均可正常交付，则采用B并明确版本，不新增依赖。无权将output_format=png视为永不需要验证。

D4地址策略维持attempt-01：正常默认HTTPS；如果必须用参考私网明文HTTP模型网关，则需显式server-side origin allowlist与风险说明，保留认证和校验，不固化参考地址。不重开urllib/PG技术选型。

## 6. 最小实施范围与步骤（待授权；唯一writer B）

1. 新 `imagegen_service/runtime_config.py`：显式normal/offline，`legacy/gemini` selector，用户base/model、非秘密profile版本/摘要、独立认证注入、timeout/下载origin/大小限制。normal不得fallback到fake；不读取REF配置，不将key入manifest/UI/log。
2. 新 `imagegen_service/model_adapter.py`（必要时provider子模块）：用既定urllib注入transport，精确复刻上述两条JSON wire；函数输入为prompt+有序已核hash bytes；legacy解析b64/url、Gemini解析inlineData；返回provider/request-id/MIME/bytes/来源描述；不自动重POST/切备用。配置model名可自定义但协议不可任意透传。
3. 增量 `business.py/worker.py/api.py`：真实runtime装配→prepare冻结真实profile/host→提交不再fake-only→execute按refs取得实际bytes和同色generated父图→prompt追加已有slot语义/角色→provider→图床→result/outbox。N1选A时单列版本化input schema/validator/API/Web变更；不改变旧CLI已冻结历史摘要。
4. 新 `service_host.py`优先复用现有self_hosted协议/urllib，非运行参考app；有界GET处理pending/processing，POST后下载processed并分离hash；D2解决后再准确构建双role URL，不能假绿。
5. `delivery.py`仅按已确认/新批准限额与地址例外修改；维持精确v1、task/result双token、outbox同对象重放；D3未决定不得假称任意高清结果可回传。PG最小保守unknown不提供自动断点续做；不移植参考SQLite，不加Redis。
6. `web/index.html/app.js`显示实际provider/profile、固定有效尺寸/参数、seed能力、runtime和返回结果，移除正常模式固定offline文字；README/SERVICE/TESTING明确已实现协议、mock验收和真实供应商未实测三个层次。实施时才加载相应README/前端skill。
7. 新 `tests/test_model_adapter.py`、`test_real_runtime.py`、`test_runtime_config.py`及既有test_pg_business定向回归。mock最外层HTTP transport/opener，**不得mock generate/execute/publish为成功**。normal模式走worker装配和真实业务适配器，合成>8×8及非identity图，断言真实wire bytes/顺序、prompt、model、返回下载、不同原图processed hash和精确回传；无DB默认编排测试可用FakeStore但不宣称双PG事务实测。

默认不改依赖、pg_store/migrations、旧SQLite CLI；若需持久化provider URL以跨进程只恢复GET，另行批准PG effect journal，不把参考数据库或文件作为新服务运行依赖。代码不能import/subprocess REF目录；开发参考可移植协议思想/纯逻辑并独立维护。

分支/回滚沿用attempt-01：建议获准后复核并创建feat/imagegen-real-runtime-20261118，当前不切分支、不commit；回滚锚点503c8a8，保留已有untracked与PG历史，不reset/clean、不重新派发unknown。

## 7. 本轮验证范围与后续完成口径

本轮只静态源码读取、AST提取/断言、hash与Git只读核查；没有import/执行参考模块，没有调用任何外部HTTP、没有suite/真实联调。静态断言已核实legacy字段集合/两协议无seed、Gemini具体嵌套字段；不能以静态通过宣称bytes链已实现。

后续离线验收：normal下实际adapter+worker业务代码，只mock外部HTTP；需要实际验证legacy dataURL或Gemini inlineData包含正确字节，不以loopback私有协议替代。不跑压测/边界专项；无真实凭据不阻塞。真实供应商可用性、计费、图像质量、URL现实可达、跨机双服务PG联调均单独列“未执行”，不混入实现完成。

供A回收：本attempt的PLAN/REPORT/commands及仅三项manifest；不访问A盘或冒称同步。此文件只增量修订attempt-01 D1/D5及参考证据，不重写其全部历史。
