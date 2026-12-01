# 单产品真实联调 PLAN

- requirement: imagegen-real-runtime-20261118; task: catalog-one-product-real; attempt: attempt-01
- writer: B-PC DESKTOP-1PEVDUF / D:\Code\xuanping main
- session: session-dfadcb4f-824a-45eb-bec4-634ca0de6efa
- verified base: 6c1d349a6bb2eed50127f5ff3e360db007ad6c8e
- 原有改动保全：删除态 temuautoimage-main.zip，以及未跟踪 plan 文件/目录均不触碰；无自动 Git 操作。

## 实现
1. 先读既有1688协议、认证、LLM及catalog正式入口，使用现有适配器；必要业务桥接进入正式可配置模块。
2. DPAPI仅在PowerShell内存解密；本任务仅使用search/llm。每次仅一个商品，真实调用不盲重试，TLS验证保留。
3. 新建专属隔离PG资源或明确已隔离资源中新库；非5432、不接触旧数据。owner基线+Alembic正式迁移，catalog正式loopback runtime。
4. accepted raw_rows → 正式source → generation task → 生图HTTP结果 → GET/PG摘要核对。尽早更新HANDOFF/CONTRACT，服务保持运行。
5. 必要时有界配置高清结果限额，保留v1、鉴权、幂等、真实字节hash与来源语义。

## 验收
定向离线回归；真实1688/DeepSeek/PG/HTTP分别记录状态；生图未返回不伪造成功。独立只读审查绑定源码和证据hash。交付限定脱敏manifest，不含源码、环境、数据库、凭据、完整API响应。

## 回滚
仅回退本任务新增/修改代码的精确diff，不动原改动；专属服务PID可单独停止，PG专属库/目录保留待清理授权，绝不操作生产5432。交接服务不要提前关闭。测试token仅写私有catalog-runtime.dpapi。

## 初始观察
本会话唯一writer；无其他本session teammate。旧规划仅作历史证据，本轮用户真实接口授权优先。正在核对现有1688协议和隔离PG工具。
