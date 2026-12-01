# README release 短规划

- task=imagegen-readme-release；requirement=readme-release-20261117；attempt-01。
- session=session-040ba06e-b3d5-4051-8036-86db36e8c3a2；主机 B-PC / DESKTOP-1PEVDUF；工作目录 D:\Code\imagegen-standalone。
- Quick Mode，中文、源码运行的 Web/API 服务；主要读者为操作者与维护者。无需等待普通计划确认。
- 已实际调用 skill(readme-crafter-skill)，read 完整读取 references/repo-integrity.md、style-guide.md、quality-checklist.md；使用手工扫描适配 Windows，代替 bash 扫描脚本。
- 初查：main HEAD=3d4ebfd7965b80736031e7781c3752b7a7b805e7；origin=git@github.com:xianluo117/getimage.git；fetch 成功，HEAD...origin/main=0/0；tracked/staged 无修改，新增服务实现未跟踪。唯一 worktree，list_agents 仅 lead；进程检查无 Python/Git writer，其他 node 为 harness，用户授权本目录唯一 writer。

## 连续实施
1. 对照 API/business/delivery/PG/worker/前端/迁移/依赖及旧 README，复核前轮32源码hash与正式双服务证据。
2. 重写 README：职责、源码启动与环境认证、迁移、同源服务地址、prepare→submit→activate→worker→HTTP回库、恢复和限制。整理 SERVICE 为可移植配套文档，去除验收机器路径和 ignored 证据依赖。
3. 离线回归，不启动PG、不压测；hard-compare 待提交树的命令、配置、链接、源码依赖；逐路径暂存并审阅 staged diff/秘密扫描。
4. 普通 commit/push main；ls-remote 比较 OID；记录旧新 HEAD、push退出和剩余dirty，生成四报告文件的SHA256 manifest。

## 排除与证据边界
不改选品/autoexcel/A治理文件；不部署、不生产迁移、不付费、不关闭认证。不提交.env、token、私钥、运行数据库、缓存、venv、临时验收编排、截图和设计过程材料。排除但不删除。
复用前轮本地正式双服务HTTP/双PG/三槽6资产 delivered 证据，不冒称本轮重跑。8×8模型与identity图床为替身；真实外部供应商及浏览器点击未验。省略包发布、CI徽章、虚构截图与容量保证。
执行偏差：部分工具调用携带了不必要的 sandbox_permissions=danger-full-access 参数，与用户要求不携带该参数不符；当前原有策略已为danger-full-access，调用均直接执行，没有沙箱拒绝后的升级重试或用户审批提示。记录该偏差，不把它解释为额外授权。
昔日专用测试runner含固定验收输出路径，提交作为历史回归工具保留，不作为README复制运行入口。
