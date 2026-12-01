# B → A：真实单产品三槽已delivered，正式HTTP与本端PG闭环通过

## 当前结果

**真实gpt-image-2.6三次POST全部HTTP200；三次图床上传和六个公开URL实际下载核hash/尺寸通过。任务succeeded，正式catalog generation-results ACK201，delivery_status=delivered；catalog正式GET200并含同一task/result，本端PG确认fence1/attempt1/jobs3/result/outbox delivered。单品编排exit0。**

中途catalog进程停止监听曾使outbox pending；A/选品solewriter通过catalog-attempt-02-recovery恢复同PG/同端口后，worker仅重放既有同一payload即完成。总模型调用仍3次，未换request/task/result或重生图；投递尝试16次是同结果HTTP重放，不是模型调用次数。catalog PG只由其solewriter查询；B已读取其公开result-verification.json并与本端六资产和outbox payload_sha256逐项交叉匹配，不越权直连对方库。完整六项URL/hash/尺寸与model request IDs在HANDOFF。

## 身份、基线与内容版本

- requirement imagegen-real-runtime-20261118 / attempt-04-one-product-real。
- 真实session：session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f；B-PC DESKTOP-1PEVDUF；D:\Code\imagegen-standalone；main。
- 已提交基线503c8a83291e17f969bbea8b83df89f5440cbf23；本轮没有commit/push或自动切branch。
- 未提交实现26文件source_set_sha256：`01e3f3d1aad6e7a1117fdb2faffc35daa4c82405aa89ea86a845f32dcdc82009`。SOURCE-HASHES逐项绑定、独立审查26/26一致；reviewed_commit仅是基线，绝不冒称包含实现的commit。
- 用户授权已扩大至必要本仓normal业务接线、一次真实产品模型与图床测试写入；未扩大商品批量、生产部署/压测或其他项目写权限。A机器主目标未访问，不冒称更新/同步A。

## 真实链路已执行证据

| 环节 | HTTP与实际对象 |
|---|---|
| catalog真实来源 | GET200，product_id=803185127170，tenant=one-product-20261118，source_generation=1，真实1688蓝条纹棉麻衬衫来源；不是自造商品 |
| supplier参考图 | HTTP200，807250bytes，SHA2560587266eef2e80d5fa062035db593befd334c44c1d0e388ac573826ee113346c |
| runtime/prepare | runtime200 normal，model gpt-image-2.6；prepare200，v2无seed，参考JPEG规范化PNG并记录原始/输入hash |
| submit | POST /v1/tasks 202 held，唯一task `8fa86cc8-fc5f-49dd-a76d-ec653209c5ce` |
| activate与注册 | 生图activate200 queued；正式catalog generation-tasks201，商品/代次/input_digest先注册才派发 |
| 独立worker | 正式`python -m imagegen_service.worker --concurrency 1`独立进程，专属PG25439，fence1/attempt1，无业务脚本替身 |
| 真实模型 | https://rolldek.com/v1/images/edits，明确gpt-image-2.6，三POST均200；固定PNG/n1/1536x2048/medium、实际bytes refs，无seed/降级/重POST |
| 真实图床 | https://qiyeimage.xiaoc-ai.com；登录200/me200；三上传及metadata GET成功，remote37339/37340/37341 |
| 真实URL/hash | 三原PNG与三处理JPEG公开HTTPS GET全部200，每个精确bytes/hash及真实尺寸已核；原图不带rev，处理图rev=abcd，语义不混淆 |
| 本端PG结果 | task=succeeded，fence1、attempt1、jobs3，result/outbox原子提交，delivered=true，delivery_attempts=16 |
| 真实最后一跳 | catalog恢复相同PG/端口后，同一payload ACK201；delivery_status=delivered；正式catalog GET200，task/result两关联均核实。对端PG证据由其solewriter公开报告另列 |

唯一request_id=`one-product-20261118-real-01`。
input_digest=`e43d282fa0e2f1c68e4f3459be00ec2772bb0f50f6c2e1c90aba829562f1d4c2`。
result_id=`5bb05eb0c720f3c938d3278a0ea5d18b781ce05c3ff902cb1d1bba5afe586aa5`。

真实模型request IDs：
1. `202611171822454041379328268d9d6h0zOzt4k`
2. `202611171824222819884598268d9d6KO19SSHQ`
3. `202611171825568568585598268d9d6yz6BDrUg`

slot2/3执行的ordered_inputs[1].sha256均严格为slot1原模型PNG `5c744f07f416e61341de85ab84f56fff4eb8d8ae0e084db1e23f993391f62ec8`，并非slot1处理JPEG。

### 六资产摘要

全部实际尺寸 **1086×1448**（3:4），客户端未缩图；请求1536×2048未被供应商按像素满足，诚实记录实际值，不宣称已达1536×2048或视觉质量合格。每项完整公开URL见HANDOFF.assets；共5243843decoded bytes，无截断/假hash/8×8替代。

| 槽/角色 | MIME | bytes | SHA256 |
|---|---|---:|---|
| 1 original | image/png | 1413271 | 5c744f07f416e61341de85ab84f56fff4eb8d8ae0e084db1e23f993391f62ec8 |
| 1 processed | image/jpeg | 443776 | fa3dd26cfc3d2f75f9b32cbdff82d8f4d7c1519873f276209c069306b5ea8a55 |
| 2 original | image/png | 1261002 | c9db18ce06f42aeb56499b1a5394beb3a08ba7f21d66691edb0c114fb14f9e8a |
| 2 processed | image/jpeg | 310217 | 690fc97b9ea2a8d6892184c74b7b667fe19ac6854e92e670333aa4aa2316cc68 |
| 3 original | image/png | 1378100 | 85d82e59a4bd78f39d275f33e1a95c7f4a0c52c3426db29640471e1a89ef881d |
| 3 processed | image/jpeg | 437477 | 4be3913cfe7623c33abd2d530a00658b4c52e5b9298146e0d84226d4bfb261cb |

## 实际实现，不再只停留适配器

- business/worker：normal正式路径、真实模型与图床、reference/父图原bytes、slot/prompt/视角/角色、冻结模型profile绑定、未知效果持久intent和安全code；未用fake冒充。
- prepare/contracts：独立imagegen.input/2.0.0正常无seed，旧v1/CLI历史保留。输入JPEG允许显式规范化hash记录；生成原PNG保持provider exactbytes，正常接受合法ancillary PNG chunk。
- service_host：复用已确认协议+公开bundle证据，真实original和processed分别下载hash；processed JPEG原字节不转换；metadata身份、revision、有界GET等待与unknown无重复上传。
- API/runtime/Web：鉴权runtime无秘密能力、normal不退fake、normal不显示/提交seed、真实尺寸/请求ID/分角色URL展示，token仅内存。
- delivery/limits：保持精确catalog.generation-result/1、幂等/租户/代次/双role；本端显式HTTP96MiB/decoded64MiB，catalog已公开128MiB/90MiB覆盖；默认仍旧2MiB/1MiB且硬上限受限。normal HTTPS或明确HTTP origin allowlist，Bearer不取消。
- 新正式normal文档与模板，README不再误称整个仓库只能offline；无依赖/Redis/框架切换，未import/subprocess参考工程或跨库。

## 测试与独立审查

- 最终56项必要离线测试 **0失败、0错误、0跳过，1.117s，exit0**；含完整normal三槽真实adapter仅outertransport mock、原PNG/processed JPEG、unknown重入0额外POST、fence、API/容量/Web Node VM、旧核心回归。
- 独立adapter-review已实际静态核查代码、测试与26文件hash全部一致，预付费未发现必须阻断问题；其未跑测试/联网/DPAPI/DB，56项与真实接口由lead执行，不用Agent自述替代可核证据。
- 真实编排仅启动正式API/worker并调正式HTTP路径，未独立脚本直接生图来假闭环。脚本固定单产品三槽，已有task只observe，unknown不更换ID。
- 确切测试范围/失败及修复详见TESTS.md/commands.log；没有压测、边界专项或生产部署。

## 安全、失败与资源

- 凭据唯一来源用户指定DPAPI，PowerShell密文.Trim→ConvertTo-SecureString→内存JSON，仅image_host/image_model；供应商值不在argv/源码/.env/log/完整响应中。catalog runtime只取其允许DPAPI bearer；token持久仅同private目录DPAPI。
- 图床默认urllib UA403用同token只读me比较和精确SKU对账定位，明确应用UA后合法API200；公开probe一次成功remote37338（模型0POST），失败记录保留，不猜endpoint/循环花费。
- 本项目PG专属new cluster：127.0.0.1:25439，database=imagegen_real；目录`.imagegen-state/one-product-20261118/pgdata`，loopback测试trust认证，不作为生产配置。不碰5432、既有服务或catalog PG。API/worker是授权测试临时进程，非生产部署。
- catalog源码/配置/DB无读写，仅其公开HANDOFF/CONTRACT/REPORT及HTTP。曾观测旧端口/PID不可达并主动交接恢复请求；其恢复HANDOFF明确same PG/source/port、服务PID18000/PG PID20020，由其solewriter持有，B未重启或操作对方资源。恢复后HTTP201/GET200实际通过。验收编排已停止本项目API/worker测试进程，保留专属PG与journal供审计；不停止对方服务。
- 源码保持未提交，原4项本地untracked及attempt01/02/03未覆盖；最终按manifest核hash，不用reset/clean。
- 过程偏差：host writer工具元数据拒绝导致未落盘后已交回，由lead接管；部分工具调用显式权限元数据仍与此前省略要求不符，无审批/提权/越界写。图像工具因当前model不支持image input不能做人工视觉核验，不伪称检查过生成图外观。

## 仍未验/不能混称

本端真实最后一跳已通过HTTP201/GET200与delivered核验，不再pending。catalog solewriter公开证据 `D:\Code\xuanping\artifacts\imagegen-real-runtime-20261118\catalog-attempt-02-recovery\result-verification.json` 已实际读取：PG63211/catalog_one_product_20261118_a01，generation_tasks=1、generation_results=1、accepted raw_rows=1，task/result/input_digest一致；六资产逐项matches_db_and_imagegen=true，reconstructed_full_payload_hash_match=true。其payload_sha256=`d9fee3d6a228a93bcbfbad5ef0f208d0edd63ea26c15268482fde8e470b9450c`与本端outbox完全相同；公开报告文件SHA256=`11ce98e83b9688ce4811d1df81e9ac0d5a3ba7d3d91ba013f06d303d2b067cf1`。B未直连其库；旧attempt01 task0/result0只是回传前历史。

该商品在选品真实规则中仍exclude，此次仅用户明确授权技术联调，不能改成选品通过或上架。参考为catalog公开交接的供应商main_image，本次只按该图原色执行一个颜色组；编排内部color_option_id=real-color-1、source_sku_ids=[product-803185127170]为技术关联标签，未冒称已核实某个供应商variant-level SKU/颜色/图片权威映射，该精细业务映射未验。供应商实际返回像素低于请求已披露；无视觉质量业务验收、浏览器人工点击全操作、长期URL可用SLA、并发容量/生产备份恢复验证。

**正常实现+真实单产品HTTP闭环、双方独立PG关联证据均已通过；不再进行模型或图床写入。本轮技术目标完成，不等于选品业务放行或生产部署验收。** A只回收本目录九份脱敏产物中manifest所列md/json/log/hash文件，绝不包含源码/env/db/密文/完整外部响应；B不冒称已同步A。

## 最终内容版本补充

真实运行时source_set为`e64838c6ce9452a393857b7a62cf8749f8df61956a6e64113d7bca00f7871ba9`；实测后仅修正runtime/model模块与factory的已接线docstring及README“可选离线示例”标题，无可执行行为变化。最终source_set为`01e3f3d1aad6e7a1117fdb2faffc35daa4c82405aa89ea86a845f32dcdc82009`，独立审查重新核对26/26实际hash与聚合一致；SOURCE-HASHES保留两版本关系。
