# PLAN — Productxlex README runtime publish / attempt-01

- session_id: `session-d0e3b035-6d21-4974-aedd-905a188853e2`
- 工作区：`D:\Code\temuproductexcel`；机器：B-PC `DESKTOP-1PEVDUF`。
- 分支：`main`；base_commit：`5078eccaf42c87fa71f1034e5001b108e99b119a`。
- fetch/push remote：`origin` = `git@github.com:xianluo117/temuproductexcel.git`。
- 直接执行已授权的普通 commit/push，不创建 worktree、集成代理，不接触其他仓。

## 现场与范围

开始时 tracked dirty 仅 `README.md`，index 为空，无未跟踪非忽略文件；忽略目录为 artifacts/、node_modules/、server/__pycache__/。README SHA-256 为 `6466586a4af6f2ef666401e23a608955b90837f2e76d29bdc10862c86ef6fd8a`，与前轮 C 验收一致。Team 只有 lead，无 index.lock 或运行中的 Git writer；对现有进程只检查是否引用本仓，未读取其他仓内容或干预服务。提交前再次核对范围与 hash，以检测并发写入。

## 连续执行

1. 读取当前 README、前轮 REPORT/CHECKS 和本仓依赖事实；fetch origin main、ls-remote 确认远端。
2. 复用前轮 build 108 模块、12 相对链接 + 1 锚点、16 环境键证据；重新检查发布相关链接在 Git 中、npm 脚本/环境键和围栏，必要离线快速回归。只替换外部的 mock 原则不变，不伪造内部实现。
3. 仅白名单 `git add -- README.md`。审阅完整 staged diff、README 文件 hash/索引 blob 一致性和新增内容秘密扫描。实现/迁移/锁文件已在 base 时不重复提交。
4. 采用项目已有代理身份，仅必要时用单条 git -c；普通提交并 push origin main，不 force。远端若更新则先保留本地成果正常处理。
5. 用 push exit 0、ls-remote refs/heads/main == HEAD、发布文件在 commit 且 index 空核验。其他原有保留文件不当作失败。
6. 完成 REPORT.md / CHECKS.md / commands.log，最后计算四报告 SHA-256/bytes 写入 SYNC-MANIFEST.json，复核后不再改四报告。A 仅可 scp manifest 中四份脱敏报告，不传源码/env/db。

## 排除与禁区

不暂存真实配置 global-config.json、templates/，不读取 .env/旧临时秘密；排除凭据、DPAPI、数据库/WAL/journal、生成图片、venv/cache/运行数据与无关计划。未知敏感文件保留不打印值。无关用户删除（包括若存在的 temuautoimage-main.zip）不纳入、不恢复。不执行部署、PG 迁移、服务启停、浏览器/导出、真实模型/图床/付费或生图，不 reset/clean/stash/prune/删除/恢复用户文件。

`project-fast-git-sync` 不在可用技能目录，使用原生 Git；已加载 readme-crafter-skill 仅作现有 README 完整性审阅，不重写已验收 README。
历史 external_exports 三项失败、lenient 缺模板导致 0 tests / exit 5 保留记录，本轮不重跑旧广域套件。结论严格限定：离线测试通过；真实联调未执行。
本计划写入时首次 fetch/ls-remote 已返回 base OID、ahead/behind 0/0；后续结果记入报告。 
