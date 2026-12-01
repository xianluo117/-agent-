# 图床接线交付报告（最终，2026-11-17 16:50 +08:00）

**离线测试通过；真实联调未执行。** 本交付供后续上线测试，不是生产上线授权。

- requirement: `imagegen-standalone-20261117`
- task: `imagegen-host-wiring-20261117` / `attempt-01`
- 主机/工作区：B-PC / DESKTOP-1PEVDUF / `D:\Code\imagegen-standalone`
- 指定主规划文件不存在，按用户简报及工作区既有规划实施。master unborn；无commit/push/merge、无分支搬迁，保留既有未提交成果。初始imagegen_service/contracts/tests与规划副本在本轮preservation；handoff_tool既有副本仍在前轮preservation，不进同步清单。只读原参考工程，不改选品工作区。

## 已交付
1. `SelfHostedImageHost`真实适配器与可注入`UrllibTransport`，不是只交协议核心：multipart上传→GET既有ID严格核对身份→处理图URL下载→PNG内容/字节/像素/最短边验证→SHA256资产化→真实receipt。
2. `self-hosted.receipt/1`分开保存处理图asset与原生成图source_sha256，并绑定执行digest、target、origin/employee/sku/filename/remote ID/revision/变换参数。结果包包含原图、处理图、原参考图、执行描述及无秘密intent/remote sidecar。
3. worker在完整图片receipt核验后才成功；CLI支持显式配置/stdin token；export离线再验；独立`handoff_tool.consume`实际通过子进程CLI验证，主asset取处理图，generated_asset保留原图。模型仍为fake；HTTP替身不替换业务执行逻辑。
4. 默认fake，真实模式必须显式启用。self-hosted强制image_host-only，storage零调用；不新增桶管理/默认双写。
5. POST前持久化独占intent。unknown绝不自动重发；有ID仅GET恢复；无IDfail-closed，提供显式候选ID核验入口。确定性文件名不构成服务端幂等保证。

## 最终验证（本轮实际运行）
| 验证 | 实际结果 | 日志 |
|---|---|---|
| 最终图床专项 `test_host*.py` | **15通过，0失败，0跳过，15.330s，exit 0** | targeted-tests.log |
| 最终全量离线 `unittest discover -s tests -v` | **72通过，0失败，0跳过，34.848s，exit 0** | full-tests.log |
| 独立只读最终hash审查 | **23/23匹配，0不匹配** | REVIEW.md / SOURCE-HASHES.json |

中途只运行imports/新增专项；冻结后全量仅执行一次。最终专项含6-job完整处理图交付、worker/CLI/export/独立消费、storage禁止调用、错ID/employee/sku/filename、损坏PNG、处理中、上传/metadata/下载超时、unknown不重发、GET恢复、重封READY后的hash/source/URL篡改拒绝，以及urllib有界读取/同origin/禁重定向/无重试/异常净化。最终全量包含既有57项及本轮新增15项，不复用历史通过数。

运行环境`python`裸命令不在PATH，前置尝试有CommandNotFound，改用现有`.venv\Scripts\python.exe`后实际运行成功；未诊断PIL/Temp/ACL。PowerShell将unittest正常stderr包装为NativeCommandError文字，日志保留，实际unittest为OK且退出码0；三条SelfHostedError为篡改负例的预期拒绝，不是漏记失败。日志原混合编码已仅做UTF8规范化，未重跑/删减测试结果。

## 审查结论与未完成边界
- 独立审查未发现正常可信本地state下的阻断级接线缺陷；最终源码hash已独立核对。审查员未运行测试，运行事实来自上述日志。
- **真实图床/桶/COS/R2/PG/模型网络调用、真实联调、登录/自动轮询、付费、部署、生产写均未执行。没有读取秘密/env。** 不把fake模型或HTTP替身冒充真实远端验收。
- 只支持既有严格PNG子集；非支持JPEG/WebP/PNG附加chunk等fail-closed，不自动转码。ratio参数绑定但不猜图床裁切/取整语义；网络timeout为socket时限，不是墙钟总时限。
- 原协议没有可信远端checksum/source-hash证明。本地hash能证明下载/导出/消费一致，不能证明服务端未串回另一个有效PNG、图像视觉正确、长期公网可达或远端来源认证。`authentication=not-provided`保持明确。
- 尚无host专属remote_id/remote.json错配、sidecar链接/穿越的新增专项负例（已有通用路径测试，静态代码用safe_path）；不把这些未执行项写成通过。有效PNG串图缺少远端可信证明，不能仅凭本地metadata解决。

## 交付清单
`REPORT.md`、`USAGE.md`、`REVIEW.md`、`targeted-tests.log`、`full-tests.log`、`SOURCE-HASHES.json`、`SYNC-MANIFEST.json`。SYNC仅列可同步的报告/说明/日志/hash（绝对source_path+SHA256），不传源码、env、db或备份；manifest不递归列自身。使用及unknown恢复见USAGE。最终收敛提前于17:00，无隐藏真实联调承诺。
