# B-PC 两程序：服务并发专项审查

需求 service-pg-20261117；用户要求增加B会话并行，最终整合与统一回归。时间目标2026-11-17 20:00，非保证。

## 范围与所有权
- 选品主实现：D:\Code\xuanping，session-91ed58f2-902b-4149-b35b-d6188af87d74，仅主实现及其明确分配子Agent写源码。
- 生图主实现：D:\Code\imagegen-standalone，session-44cb4e06-8d6c-42f7-ad66-a4442b5dff97，同上；turn2续接job pwsh-c4573d8d10b04961。
- 新增选品专项会话：catalog-service-review-20261117 / attempt-01，业务源码只读，唯一可写artifacts/service-pg-review-20261117/attempt-01/报告与自包含非执行探针草稿。
- 新增生图专项会话：imagegen-service-review-20261117 / attempt-01，同类边界。

## 小目标与通过标准
选品检查tenant持久绑定、来源版本与任务幂等、结果内容hash、并发唯一约束/事务、迁移保护；生图检查PG领取/租约fencing/崩溃恢复/unknown副作用/取消、真实5与24屏障测试设计。每项发现给精确行号、源码hash、复现条件与建议，不因源码仍变化声称最终审查通过。

## 整合与回归
只读专项发现交回对应主实现，不并行修改同文件，不混入未经审查的补丁。主实现串行修复后冻结源码hash，统一运行受影响测试、真实隔离PG/API及5/24屏障并发、跨服务产品闭环，随后最终hash审查。失败自动修复复验。不将静态审查、排队24或旧测试当达标。

## 决策与边界
FastAPI；PG持久化；暂不Redis；采用catalog.generation-result/1 HTTP push合同，来源代正整数。离线测试口径，外部模型/图床替身，真实PG/API必须按实记录。未经授权不提交/推送/部署/访问生产或凭据，不安装全局依赖，不读另一个项目源码。新增审查会话不启停主实现资源，不跑有副作用的现有测试。

## 状态
待启动两个独立专项Harness会话；主实现运行。交付REPORT.md、REVIEW.md、SOURCE-HASHES.json及仅报告日志SYNC-MANIFEST.json，A回收hash核验后登记。无写分支合并；此处整合指主实现采纳发现后同一冻结基线回归。若确需独立代码补丁则另建worktree，不在共享目录双writer。
