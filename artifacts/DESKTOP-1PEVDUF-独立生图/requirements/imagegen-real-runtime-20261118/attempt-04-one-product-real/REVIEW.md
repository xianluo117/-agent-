# attempt-04 独立只读审查与内容hash

审查者：teammate `adapter-review`，独立于主writer lead。此文件由lead依据其实际会话消息整理，非冒称审查者写文件或执行实测。其他writers均已交回范围，host-bridge未成功写文件，lead接管host实现；normal-business/Web在不重叠范围完成后冻结。

## 绑定版本

reviewed_commit=`503c8a83291e17f969bbea8b83df89f5440cbf23`仅已提交基线；本轮实现未提交，无实现commit。

最终26文件source_set_sha256：
`01e3f3d1aad6e7a1117fdb2faffc35daa4c82405aa89ea86a845f32dcdc82009`

审查者实际read核心变更及新增测试正文，核对SOURCE-HASHES.json所有26份实际文件SHA256 **26/26一致，0 mismatch**，按清单ASCII路径顺序重算compact ASCII JSON聚合hash一致。普通git diff不包含新untracked文件，故不以空diff判断完成。

## 实际核对和结论

“未发现需阻断本轮normal真实单商品流程的必要功能/协议/安全修复项。”

- 模型ordered bytes来自已校验真实payload，slot2/3精确用generated_bytes[parent_id]而非processed/URL/hash占位。
- v2参数严格{}，normal不能降fake/v1；模型/profile/host版本绑定；seed不能透传。
- 持久model/host intent在effect前独占创建；unknown及同task/input/job重入不新增模型POST。worker异常只安全code/类名入日志，PG租约/fence/attempt/result/outbox保持。
- API runtime及任务入口Bearer/tenant隔离，normal能力无secret；显式HTTP origin许可与受限容量保持。
- host真实metadata校验employee/sku/filename/id，pending仅有界GET；original无rev，processed带rev；原图GET与模型原bytes/hash一致，processed按真实PNG/JPEG/WebP bytes/MIME/hash，不静默转换。
- 默认TLS验证/禁redirect，host同origin；public GET无Bearer，CDN不携模型key；repr/日志无key。应用UA用于合法客户端兼容，不替代鉴权。
- 完整normal10项测试正文覆盖三槽、actual父bytes、JPEG双role、unknown重入0额外POST、fence；另ServiceHost3项覆盖缓存复用0网络/unknown不重传/fence。
- host缓存增量逐项source_sha/remote_id/processed hash绑定后复用；未完成只有remote仍仅GET，不引入重上传。
- 真实编排runner仅调用正式prepare→held→activate与独立正式worker，稳定request幂等键和唯一task，一色三槽；脚本不直接调用model生成替代业务。probe独立图床协议model_posts=0。秘密仅stdin/env，正式命令行不含key，任意异常/完整外部响应不落日志。
- Web鉴权runtime/token内存/normal无seed与角色URL重点核对；docs无全量专项。

## 预付费门和已知限制

预付费前独立指出容量必须同步配置、host未落盘前不得放行；随后lead确认本端96MiB/64MiB与catalog128MiB/90MiB、host实际PNG/JPEG证据，补齐真实adapter外层mock全链测试才发唯一任务。

URL-only模型响应跨进程恢复descriptor尚未实现：获取失败会unknown且不重POST，不能宣传自动恢复URL故障。当前真实三次模型返回base64200，无该分支实测。原图/处理图URL可达仅实测本次资源，不代表长期保留SLA。

审查者未联网/读取DPAPI/连接DB/运行项目或测试/写任何文件。56项通过和真实接口/PG结果由lead实际执行并给可核证据；审查者没有独立供应商/PG证明，不把它的静态通过代替真实验收。catalog恢复与delivered最终确认属于lead实际运行证据（现已收到201 ACK、GET200及本端PG delivered），不由静态审查冒称完成。

## 最终内容版本补充

真实运行时source_set为`e64838c6ce9452a393857b7a62cf8749f8df61956a6e64113d7bca00f7871ba9`；实测后仅修正runtime/model模块与factory的已接线docstring及README“可选离线示例”标题，无可执行行为变化。最终source_set为`01e3f3d1aad6e7a1117fdb2faffc35daa4c82405aa89ea86a845f32dcdc82009`，独立审查重新核对26/26实际hash与聚合一致；SOURCE-HASHES保留两版本关系。
