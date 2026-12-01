# CHECKS — 发布限定范围验收

**离线测试通过；真实联调未执行。**

session_id：`session-d0e3b035-6d21-4974-aedd-905a188853e2`  
workspace：`D:\Code\temuproductexcel`  
branch：`main`  
base_commit：`5078eccaf42c87fa71f1034e5001b108e99b119a`  
reviewed_commit：`340342a270dffb2f03393c090dcd5e82615d2455`

| 检查 | 实际方法与结果 |
|---|---|
| 主机与 Git 根 | DESKTOP-1PEVDUF；git rev-parse --show-toplevel 为唯一授权仓 |
| 初始分支/HEAD | main / base_commit，一致 |
| 写入者证据 | list_agents 仅 lead；无 index.lock、无 git.exe writer；1 个 node 进程命令行引用本仓但未识别为 writer。未干预进程；重复状态/hash/index 校验未发现并发改动，非绝对排他锁承诺 |
| 初始 tracked/staged/untracked | tracked dirty 仅 README.md；staged 空；非忽略 untracked 空 |
| 忽略目录 | artifacts/、node_modules/、server/__pycache__/；保留 |
| remote | origin fetch/push 均 git@github.com:xianluo117/temuproductexcel.git |
| fetch/发布前远端 | git fetch origin main exit 0；ls-remote exit 0 为 base；HEAD...origin/main 为 0/0 |
| README 验收 hash | SHA256 6466586a4af6f2ef666401e23a608955b90837f2e76d29bdc10862c86ef6fd8a，9078 bytes，与 C 轮一致 |
| 依赖闭合 | README 引用的本地路径 12/12 存在且 git ls-files --error-unmatch 成功；实现/迁移/测试/环境 loader/根与 MCP 清单锁文件已 tracked，无额外 dirty 功能 |
| 本轮 Markdown 静态检查 | 12/12 相对链接、1/1 标题锚点、代码围栏配对，通过 |
| npm 命令静态比对 | dev/build/start 均存在，README 共 4 次 npm run 引用；安装命令仅审阅未执行 |
| 配置键静态比对 | 16/16 具体键存在于 .env.example / environment.js / scripts/*.js；VITE_ 仅警告前缀，不计为键 |
| README hard-compare | 与 package/build 元数据、配置样例、Git 跟踪的本地文档一致；源码运行型 Web 工作台，非发布 npm 库，公共 exports 比对不适用；沿用 C 轮默认值/运行边界人工审阅证据 |
| npm.cmd run test:fast | exit 0，7 tests / 7 pass / 0 fail / 0 skip，317.898 ms；真实内部 pricing/business 逻辑，无 mock/外部请求 |
| 构建 | 复用 C 轮 npm.cmd run build exit 0，108 模块；本轮代码/依赖未变，未重跑 |
| diff 格式 | git diff --check、git diff --cached --check exit 0 |
| 白名单暂存 | 仅 git add -- README.md；暂存路径精确为 1 个 README.md；未使用 git add . |
| staged 内容/秘密检查 | 完整 staged diff 审阅；新增行 7 类模式扫描 0 命中；未暂存真实配置、env、密钥、DB、二进制或生成数据。仅限定本次新增内容扫描，不声称全仓无秘密 |
| staged blob 一致性 | git rev-parse :README.md 等于 git hash-object --path=README.md README.md |
| commit | 单条 git -c 代理身份；exit 0；340342a270dffb2f03393c090dcd5e82615d2455；父提交为 base |
| 发布文件 | git diff-tree --no-commit-id --name-only -r HEAD 精确为 README.md；1 file / +117 -111 |
| push | 首次 shell stderr 处理错误保留；调整捕获方式后普通 git push origin main native exit 0，Everything up-to-date |
| 远端精确核验 | push 后 git ls-remote --exit-code origin refs/heads/main exit 0，OID=340342a270dffb2f03393c090dcd5e82615d2455，等于 HEAD |
| commit/worktree | HEAD:README.md 与工作 README canonical blob 相等；git diff --exit-code HEAD -- README.md exit 0；SHA256 未变 |
| stage 残留 | git diff --cached --name-only 为空；git status --porcelain=v1 --untracked-files=all 为空，忽略文件仍保留 |
| 后台任务 | pwsh-45afe5da0cf44113、pwsh-10d78d6e37254dba 都完成 exit 0 且已收取结果 |
| 四报告交接 | 最后生成 manifest，只列 PLAN.md / REPORT.md / CHECKS.md / commands.log；逐项核绝对路径、SHA256、bytes、reviewed_commit。哈希后四报告不再编辑；只允许 A scp 报告 |

## 不扩大验收口径

本轮未运行全量 npm test、同步/数据库旧全套、Python 模板生成、真实 API 或浏览器，不启动/停止服务，不部署、不执行 PG 迁移、不生图、不调用付费服务。不使用 mock 替代内部实现。前轮构建结果明确为复用证据，不伪装为本轮执行。

历史问题保留：external_exports 三项旧失败；lenient 缺 `商品上传模版-衬衫-Y1.xlsx` 导致 0 tests / exit 5；C 轮 VITE_ 检查误报、PowerShell npm 策略与 Python PATH 限制。本轮均不据发布声称已修复。真实联调未执行，Temu 接受/上架未验证。Node 24 未另验，实际 Node v26.13.1 / npm 11.20.0。

## 文件安全与范围

未打开旧临时秘密或 .env/真实 global-config 内容，历史 tracked global-config.json/templates 未暂存。无关删除、已有忽略数据与其他仓库不改。不存在为了发布改架构、恢复用户文件、force/reset/clean/stash/prune 等操作。模式扫描不打印敏感值；四报告只记录路径、公开仓地址、哈希和必要命令结果。
