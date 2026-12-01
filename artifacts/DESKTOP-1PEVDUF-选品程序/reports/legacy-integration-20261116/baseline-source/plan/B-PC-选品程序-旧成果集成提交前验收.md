# B-PC 选品程序：旧成果集成提交前验收

- artifact_host: DESKTOP-1PEVDUF；project: xuanping
- requirement_id: selection-refactor-20261115
- task_id: selection-legacy-integration-review-20261116；attempt_id: attempt-02
- session_id: session-aa6aeb38-4376-4996-9fc8-081e995137f1（继续同一替换会话，不恢复其他会话）
- worktree: D:\Code\xuanping-worktrees\selection-refactor-20261115
- branch: refactor/selection-refactor-20261115
- base_HEAD: d1ba56de982677c89e6f663ddb73643f85cfa91b
- 输出目录: reports/legacy-integration-20261116/

## 授权与安全边界

本轮实际生成验收产物并运行现有 .venv 的合成/离线测试，不以历史 510/97.540 或 518/98.855 结果代替。不得提交、合并、推送、部署、在线迁移、访问生产/真实 PG、安装依赖/插件、恢复旧会话、终止进程或申请沙箱扩权。测试用项目现有 tools/run_isolated_tests.py，原始 stdout/stderr 分开保存，记录命令、退出码、开始结束时间、解释器/依赖版本与源码指纹。

项目及祖先未发现 AGENTS.md。当前技能目录 browser/frontend/ACL 均不匹配本轮静态集成与离线测试；dsh-doc 在本会话先前调用返回不可用，不请求插件。旧 writer 的宿主机可见性仍未证实；本轮采用测试前后源码哈希检测漂移，不把它当成 writer 已隔离证明，不触碰现有服务。

## 范围分类

1. include：明确列入候选白名单的 PG/Web/迁移/契约/测试/安全离线工具、.gitignore 和本规划；白名单不是 git add 授权。
2. evidence-only：历史与本次 reports；仅作证据，不能整目录直接提交。
3. exclude：backup 参考工程、.taste-skill 元数据、.venv、缓存、临时文件、数据/凭据/运行产物。
4. pending：涉及 PG 启动、ACL 变更等操作工具，单独审查，不能借本轮合成测试取得运行许可；未识别路径也默认 pending。

生成 tracked/untracked/ignored 逐文件清单（相对路径、字节数、SHA256、用途、所有权、状态）。秘密/数据库/运行时私有文件只记元数据及不哈希原因，不读取其内容。动态证据目录与清单自身采用分阶段快照及独立最终 artifact manifest，避免自引用哈希。

## 执行顺序

- [ ] 记录身份、HEAD、分支、Git 状态、解释器与依赖；保存初始清单。
- [ ] 在当前测试中证明超时参数 bool 校验缺陷；若证明则最小修复并补回归。明确 migrations README 的 0001/head 范围。
- [ ] 冻结白名单、逐文件大小/哈希、当前基线差异和新增文件 diff；不要 stage 或修改共享 Git 元数据。
- [ ] 新运行相关测试与完整隔离回归；原始 stdout/stderr、命令、退出码、摘要落盘；冻结后源码漂移则重新测试。
- [ ] 独立只读审查白名单、diff、hash、测试、秘密边界、依赖、base HEAD 与复现方式，收齐结果。
- [ ] 输出 legacy-integration-acceptance.md 和最终哈希清单。最终不提交，停在可审查产物。

## 验收口径

本轮只可评估当前合成/离线切片的提交前质量。五张查询投影和三个 PG 写切片不是 26 表完整事实迁移。真实 PG SQL/锁/并发/角色拒写、生产身份/真实数据、浏览器/网络验收、部署/切换/旧入口退役均未覆盖。若相关或全量测试失败，保留原始失败证据，最小修复后重跑相关和全量，不覆盖旧证据。

## 实际结果

执行中；最终结果和产物哈希以 reports/legacy-integration-20261116/legacy-integration-acceptance.md 及 artifact-manifest.json 为准。
