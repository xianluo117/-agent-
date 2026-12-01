# README 串行整合计划

- 目标：readme-c-rewrite-20261118 / catalog-readme-c-integration / attempt-02-integration。
- 工作区：`D:\Code\xuanping`；HEAD `6c1d349a6bb2eed50127f5ff3e360db007ad6c8e` 仅 Git 基线，以当前 dirty/untracked 源码为事实。
- 作者：用户最新授权由 B 档案 `newapi/gpt-6.1-sol` 完成最终修订整合；session `session-8dbf344a-70eb-4198-9e97-1da4d6b02fb1`。用户说明此前 C 新整合 turn1/2 均429、零工具，隔离 C 稿由 C 撰写；本成果不称纯 C。
- 已实际加载 readme-crafter-skill 和 repo-integrity、style-guide、quality-checklist 三 refs。模式：Quick Mode；源码运行的内部 Web 应用，主读者为中文用户/部署负责人。

## 顺序

1. 读取原 README、评分 REPORT/REVIEW/STARTUP/SOURCE-HASHES，核对实际入口、依赖、PG配置、0007、页面、初筛桥接及18项源码hash；不以报告替代源码。
2. 按“用途与输入输出 → 三程序HTTP分工 → 安装配置 → PG维护与启动 → 首次成功 → 可选评分 → 边界与文档”重写 README。
3. 完整捕获真实入口 help 和已有标准库 dry-run 输出/退出码，检查相对链接/anchors/代码块语法、diff空白、修改范围及前后hash；生成 REPORT、CHECKS、commands.log 和仅四报告的manifest。

## 保全与省略

只写 README.md 与本目录五项交付物，不改业务/测试/依赖/既有docs、不覆盖隔离稿。不提交/推送/合并/部署，不启停服务/迁移/访问外部HTTP/付费/安装依赖，不读.env或真实凭据。保留既有dirty/untracked和zip删除。省略venv教程、虚构Docker/systemd、原始Excel自动映射、内部验收流水账和未验证上线承诺。读取Git基线/状态及diff检查不属于Git写操作。

## 交付

PLAN.md、REPORT.md、CHECKS.md、commands.log、SYNC-MANIFEST.json。manifest只含前四项报告的绝对路径/hash/bytes/reviewed_commit，不含README源码、环境、数据库或秘密。
安全备注：本轮若干工具操作误附多余sandbox_permissions参数（不是权限拒绝后的重试）；当前已为danger-full-access，工具直接执行、未产生审批提示或提升动作。此为调用参数偏差，不冒称用户批准了提权。
填写时间与最终证据以commands.log和REPORT为准。
上线环境/PG/供应商/浏览器验证不是本轮验收，未执行单列。
建议后续由负责人补真实脱敏页面截图、原始Excel映射样本和授权真实联调记录，本轮不新增这些材料。
