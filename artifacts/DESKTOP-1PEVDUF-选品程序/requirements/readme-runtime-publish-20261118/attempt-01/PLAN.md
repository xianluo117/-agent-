# 发布计划

- session_id：session-2da7f73f-7e21-4b8e-aa15-2d8bc3e926d3。
- B-PC：DESKTOP-1PEVDUF；唯一工作区：D:\Code\xuanping。
- 用户已明确授权本仓普通提交、push main；只操作本仓，不创建 worktree/集成 agent。
- branch：main；base_commit：6c1d349a6bb2eed50127f5ff3e360db007ad6c8e。
- origin fetch/push：git@github.com:xianluo117/1688xuanpin.git。
- 进场 staged 为空；tracked dirty、untracked、ignored 已核对，zip 用户删除保留不发布。list_agents 只有 lead，无其他团队 writer；无 index.lock。既有服务/其他会话进程保持不动，不把 node/python 名称当作 writer 证据；用户指定本仓独占，本轮串行编辑并在暂存/提交时再核 hash。
- project-fast-git-sync 不在技能目录，使用原生 Git。仅发布既有 README、评分18文件集合、supplier/runtime/HD 修复及必要测试、样例与文档；必要评分 STARTUP 精确 force-add 单文件，不 force-add artifacts 目录。
- 复用评分 REPORT/REVIEW/SOURCE-HASHES/STARTUP 与 README 前轮报告；先核18项实际字节 hash 与 README 02575f71 基线。fetch/ls-remote 已确认远端 main 等于 base。
- 逐路径白名单暂存；审阅 staged diff、hash、依赖/README 链接与脱敏扫描；只做必要文档闭合，不改业务架构。
- 复跑评分30、独立JS1与supplier限定离线回归；旧120已验收且源码不变时复用，不重跑670/16ERROR广域。禁止真实 PG/部署/启停/外部业务/付费调用，不读取旧临时秘密。
- 普通 commit/push main 后 ls-remote 精确核对本地 HEAD；复核发布路径及 staged 无残留。其他原 dirty 保留不是失败。
- 最终写 REPORT.md、CHECKS.md、commands.log；四报告 SHA256/bytes 冻结后仅写 SYNC-MANIFEST.json 并复核，不再改四报告。A只scp清单报告，不源码/env/db。
- 参数偏差：多次工具调用误附 sandbox_permissions；当前 danger-full-access 下直接执行，无审批提示或授权提升，不将该参数视作用户额外授权。
