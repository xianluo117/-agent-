# README release 短规划

- task=catalog-readme-release；requirement=readme-release-20261117；attempt-01。
- 会话：session-91558aea-4412-42b6-8c4e-e4a575b98ce6；工作目录 D:\Code\xuanping。
- Quick Mode；中文、source-first API/内部工具；面向操作者，技术简洁风格。不等普通计划确认。
- 已实际调用 readme-crafter-skill，read 完整加载 references/repo-integrity.md、style-guide.md（两段）、quality-checklist.md。Windows 使用人工源码扫描替代 bash 扫描脚本。
- 已读旧README、配置模板、service/Temu runtime/schema/迁移/测试及既有验收报告；Git tracked/staged初始均无修改，未跟踪实现与大量保留产物并存。
- 初始 HEAD=4da9df4317fa77438fc0c8fe956da5fffc699830，main；origin=git@github.com:xianluo117/1688xuanpin.git。list_agents仅lead；用户确认本目录唯一writer，不修改其他worktree/项目。

## 实施
1. 补齐剩余源码/依赖和历史证据核验；正常fetch核对上游，业务冲突即报告。
2. 重写README：职责/离线首跑/独立PG FastAPI启动与显式迁移认证/HTTP生图协议/Temu草稿查询/输入桶与生成图床边界/测试限制。新增可提交服务指南，避免链接本机artifacts。排除虚构包、截图、CI与自动生产能力。
3. 必要31项服务单测、catalog离线回归、命令帮助、链接锚点与提交树hard-compare、依赖闭合、diff检查及秘密扫描。旧33项PG及autoexcel双事件证据复用，明确非本轮重测。不执行生产迁移、外部调用、压测。
4. 明确路径逐一暂存已验收源码/迁移/测试/依赖及README/指南；审查staged diff后普通commit/push；ls-remote确认OID等于本地提交。
5. 交付PLAN/REPORT/CHECKS/commands.log与仅上述四文件绝对路径SHA256数组manifest。保留所有排除产物，不删除、不reset/clean/stash/force。

## 排除与保留
.env/凭据、隔离PG、venv/cache、artifacts、reports、临时plan资料、无关参考项目全部不暂存；必要时加精确ignore避免误提交，不删除成果。报告明确：离线测试通过；真实联调未执行（外部供应商），前轮本地正式HTTP/PG实测另列。
