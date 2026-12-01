# README Quality Check Results

任务 imagegen-readme-20261117 / requirement readme-refresh-20261117 / attempt-01。

## Passed

| skill checklist | 结果与证据 |
| --- | --- |
| 3-Second | PASS：开头说明独立 CLI、冻结参考图与结果包；显著声明模型 fake。 |
| Copy-Paste | PASS：CLI/参数来自 __main__.py；既有 Python 3.12.0 实跑两条离线路径。仅将 README 随机临时根替换为本轮独立 artifacts/…/offline-run，便于保留证据；未重建环境。 |
| Solo | PASS：说明 Python/PowerShell/仓库根、无 pip 依赖、独立 state、预期六结果和不覆盖约束。 |
| Scan | PASS：用途→离线首跑→交付→配置→恢复→测试限制→深入阅读。 |
| Accuracy | PASS：逐项对照 CLI、service、contracts、host_adapter、consumer、handoff_tool、fixture 和已提交文档。 |
| Public Surface | PASS：只演示 python -m imagegen_service 与源码 sidecar CLI；无虚构 SDK/import/全局包。 |
| Configuration Parity | PASS：六字段模板完全匹配 CLI set；全局 host 参数成对、stdin token、self-hosted image-host-only、fake fixture 不可直接联网。 |
| Distribution Posture | PASS：source-first，Python 3.12 标准库；不声称发布到包仓库。 |
| Freshness | PASS：HTTP 适配已接线但仅历史离线 mock；模型/R1 未接；72/72 44.747s 明确为历史。 |
| Link / Asset | PASS：程序检查全部 18 个 Markdown 链接；相对文件/目录均在 git 跟踪清单，无 ignored artifacts/reports、本机绝对路径或其他 worktree 链接；无 fragment 链接（锚点检查不适用）。GitHub URL 与 origin 对齐并经 ls-remote 验证仓库。原 README 无视觉资产；新增六节点 Mermaid 手工结构检查，未做浏览器渲染。 |
| Completeness By Type | PASS：CLI 名称、前置环境、真实命令/输出字段、--help、深入链接；明确无 LICENSE，而非编造许可。 |
| Tone | PASS：中文、技术陈述、统一标题与表格，无营销徽章。 |
| Evidence Integrity | PASS：无截图/CI/包发布/上线/真实生成虚构；区分本轮执行、静态证据和历史测试。 |

## Hard-compare matrix

- README vs package/build metadata：requirements.lock 声明 CPython 3.12、第三方依赖 NONE；直接源码运行，无 pip 安装。
- README vs root public exports：项目是 CLI 非 SDK；以 imagegen_service/__main__.py 的 argparse 为命令面，handoff_tool.py 的 freeze/consume 为 sidecar 面。
- README vs sample config：examples/host-config.example.json 六字段、.invalid 占位值、stdin token 与 CLI 精确一致；.gitignore 已忽略 host-config.local.json，不修改配置。
- README vs assets/docs：18 链接检查通过；HANDOFF/STATUS 历史记录不被误标为本轮证据。fixture 与 draft 资产通过真实合同/PNG 验证。

## 真正执行

既有 .venv Python 3.12.0，全部业务验证仅离线；state 在本轮新目录 offline-run/state 与 offline-run/handoff-state。

- imagegen_service --help、worker-once --help：exit 0。
- validate-input fixtures/two-colors：valid=true，exit 0。
- fixture submit → worker-once → status → export → verify-export：均 exit 0，succeeded / jobs=6 / valid=true / authentication=not-provided。
- handoff_tool freeze → submit → worker-once → export → consume：均 exit 0，items=6，reused=false。
- 静态链接/文件跟踪/机器路径/凭据模式/代码围栏检查：最终 exit 0。
- git diff --check、git diff --cached --check：最终 exit 0；完整 staged diff 人工审阅，只含 README.md。

## Issues Found / Fixed

1. 初次中文历史文档路径误写“图库”，read 返回 not found；glob 找到“图床”后完整读取，未修改该文档。
2. 第一轮 PowerShell 日志包装启用 ErrorAction Stop，把 Git LF→CRLF 提示当异常，shell exit 1；改为记录原生退出码，diff --check 实际 exit 0。未改 Git 持久配置。
3. 第一版驱动器路径正则误把 https:// 中 s:/ 与 fake-local:// 中 l:/ 当路径，检查 exit 1；诊断后限制匹配边界，最终 exit 0。不是 README 含机器路径。
4. 若干工具调用携带了不必要的 sandbox_permissions/justification 元数据，与用户要求省略不一致；现场未发生权限拒绝、审批或升级重试。此为执行偏差，如实记录。

## 未执行

- 不重跑全量 unittest；72/72、44.747s 仅引用已有 STATUS/HANDOFF 的历史记录。
- 不连接真实图床、模型、输入桶或 PostgreSQL；不读 token，不安装依赖，不碰既有用户 state。
- 未执行真实图床恢复/上传、断电测试、浏览器 Mermaid 渲染、跨机传包或部署。
- 安全扫描为常见秘密模式与人工检查，不宣称通用秘密检测器。

## Recommendations（后续建议，本轮不实施）

1. 在真正授权的图床联调完成后增加可追溯的验收链接，再更新状态措辞。
2. 可录制脱敏的六任务离线终端 GIF，放在快速开始后，明确标注 fake。
3. 由仓库所有者确定 LICENSE；有实际 CI 后才添加对应徽章。
