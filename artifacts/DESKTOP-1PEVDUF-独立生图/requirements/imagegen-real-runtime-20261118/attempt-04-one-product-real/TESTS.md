# attempt-04 测试与真实单品证据（持续更新）

基线main 503c8a83291e17f969bbea8b83df89f5440cbf23；源码内容集 `01e3f3d1aad6e7a1117fdb2faffc35daa4c82405aa89ea86a845f32dcdc82009`（26文件，未提交，不冒称实现commit）。

## 离线必要核心

最终定向9模块：test_normal_business、test_service_host、test_normal_api_delivery、test_normal_web、test_model_adapter、test_runtime_config、test_pg_business、test_host_transport、test_contracts。

**56项通过，0失败、0错误、0跳过，1.117s，exit0。** 实际命令输出保留commands.log。此前清空全部环境的同一套件56项无失败但Node检测因PATH被清而skip1；随后Web2项单跑通过，再以只保留工具PATH/PATHEXT/SYSTEMROOT等非秘密环境重跑56全过，旧记录保留未删。

- 实际执行normal prepare/v2→ModelAdapter真实编码→ServiceHost真实multipart/metadata/public下载→result信封；只mock最外层HTTP，不mock业务成功。
- 合成32×48普通PNG含ancillary metadata；slot2/3 decoded参考[1]严格等于slot1原generatedbytes，非processed。
- 原PNG与真实JPEG处理图双URL/双hash/MIME；unknown重入不增加模型或图床POST；fence事前0HTTP。
- 鉴权runtime能力接口、无seed、正常不退fake、profile/host绑定、显式HTTP origin、受限容量、原PNG ancillary字节不变。
- Web Node VM测试normal/offline/冻结重试/credentials竞态/token内存，不等于人工浏览器验收。

没有跑test_pg_api的旧端口库、并发/压测/边界专项或全量discover。离线测试未用真实凭据、DB/网络，真实实测另见下节。

## 已实际执行的真实单品（非mock）

用户明确授权唯一商品 `803185127170`，tenant `one-product-20261118`，source_generation=1。来源为catalog正式HTTP已accepted真实1688衬衫，业务筛选保持exclude，本次仅技术联调，不自动发布选品候选。

| 阶段 | 实际HTTP/证据 |
|---|---|
| 图床公开协议 | OpenAPI200+前端bundle200；original无rev，processed带rev，原图语义有实际源码和下载证据 |
| 图床登录/身份 | POST login200、GET me200；DPAPI内存解密，令牌仅同private目录DPAPI |
| 参考图 | supplier HTTP200，807250bytes，sha256=0587266eef2e80d5fa062035db593befd334c44c1d0e388ac573826ee113346c |
| 正式catalog来源 | GET商品200后冻结来源；不是手工造平行产品 |
| 正式runtime/prepare | runtime200 normal gpt-image-2.6；prepare200，imagegen.input/2.0.0，model_parameters={} |
| submit | 202 held，task_id=8fa86cc8-fc5f-49dd-a76d-ec653209c5ce |
| activate/注册 | activate200 queued，catalog generation-tasks201 |
| 模型 | 正式worker三次legacy POST200，gpt-image-2.6未变更，无自动重发/备用模型；真实请求ID见HANDOFF/jobs |
| 图床三槽 | upload/metadata/public original/processed均成功；每槽原PNG和处理JPEG分别核bytes/hash |
| 本服务PG | 专属127.0.0.1:25439/imagegen_real，task succeeded、fence1、attempt1，完整result和outbox已持久化 |
| 真实URL复核 | 6项公开HTTPS GET200；每项实际解码MIME/尺寸、SHA256及base64内容一致；具体逐项见HANDOFF/assets |
| catalog结果回传 | 中途63236无监听导致pending；对方恢复相同PG/端口后，同payload outbox自动重放收到201，delivery_status=delivered；catalog GET200关联同task/result；本端PG attempts1/delivered=true |

请求固定1536×2048；模型实际返回**1086×1448（3:4）**，本客户端未缩放，逐项记录实际尺寸，不宣称返回达到了请求像素。PNG原图约1.26–1.41MiB，JPEG处理图约0.31–0.44MiB，总decoded约5MiB，双端预算96MiB/64MiB与catalog128MiB/90MiB足够。

result_id=`5bb05eb0c720f3c938d3278a0ea5d18b781ce05c3ff902cb1d1bba5afe586aa5`。
input_digest=`e43d282fa0e2f1c68e4f3459be00ec2772bb0f50f6c2e1c90aba829562f1d4c2`。

## 失败保留与最小修复

1. DPAPI密文带CRLF，首次ConvertTo-SecureString FormatException发生在HTTP前；只Trim密文解决，未输出明文/密文。
2. 独立图床probe首次脚本导入路径失败，发生在请求前；修复sys.path仅本仓。
3. 默认urllib UA下图床请求403；相同token只读me默认UA403/应用UA200，正式list精确SKU查询无记录后有界修复。无登录/上传盲循环。纠正UA后的单探针remote37338，original PNG与processed JPEG都200；该探针model_posts=0，未扩商品模型批量。
4. 中途catalog不可达：生图未越权重启/改对端源码DB，经HANDOFF请求A协调；对方catalog-attempt-02-recovery恢复相同PG/端口，原有outbox同结果重放201成功。PG显示delivery_attempts16、生成attempt1，未重复付费。

## 未验项

已完成delivered/catalog GET结果关联与本端PG证据；对端solewriter公开result-verification.json实际读取并交叉核验：PG63211 tasks1/results1、相同input/task/result、6/6资产与双端匹配、payload摘要与ownoutbox一致。B未越权连接其DB。无生产部署、并发容量、浏览器人工全流程或商品视觉质量业务验收。图像读取工具因当前模型无image input能力未能做视觉检查；不编造图像审美/质量结论。参考商品本身筛选exclude不因此覆盖放行。

## 最终内容版本补充

真实运行时source_set为`e64838c6ce9452a393857b7a62cf8749f8df61956a6e64113d7bca00f7871ba9`；实测后仅修正runtime/model模块与factory的已接线docstring及README“可选离线示例”标题，无可执行行为变化。最终source_set为`01e3f3d1aad6e7a1117fdb2faffc35daa4c82405aa89ea86a845f32dcdc82009`，独立审查重新核对26/26实际hash与聚合一致；SOURCE-HASHES保留两版本关系。
