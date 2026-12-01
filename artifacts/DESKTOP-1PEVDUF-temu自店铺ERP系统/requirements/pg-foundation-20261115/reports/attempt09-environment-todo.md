# NOT_RUNTIME_ACCEPTED — attempt09 环境待办

本轮仅静态修复和直接 root typecheck；未执行PG、Vitest、Python、符号链接、生成器、旧G1回归。workspace-write有效，审批通道不可用；没有请求扩大权限或改策略。

需要未来独立有效环境与明确授权后执行（本轮不得重试）：
- PostgreSQL initdb restricted token87/3及bootstrap身份错误：专属新PGDATA/空闲loopback实例，全目录回归，含真实COMMIT后release、lost response及重试恰一次。
- Vitest fork spawn EPERM：新增单元及全目录测试源码尚未运行；不得声称通过。
- Python resource_matrix symlink WinError1314：历史16/17不是全通过；保留原负测，不skip、不安装或提升全局权限。
- 当前源码的新same-options offline重试需要验证真实AES-GCM复用、旧密文不变、原attempt追加reconciled、cleanup失败的degraded持久记录。测试源码不等于运行证据。
- unknown→rollback/not-committed的真实断连故障及原attempt完全不可读场景需要补充运行验证。实现遇原started证据不可恢复时安全拒绝自动retry，不伪造对账结论。
- 原transport有改写/替换时，不删除残留；使用新transport路径重试并由授权人员核查旧资源，审计保留resourceDigest和原attempt关联。ORIGINAL_CLEANUP_REQUIRES_OPERATOR_REVIEW不意味着清理已完成。

恢复依赖：保留授权source/review、密钥/actor和原attempt ID；审计存储恢复后才能验证原started并追加对账记录。完全存储不可用时不能承诺即时持久化。没有原证据时拒绝自动恢复，必须独立人工核对数据库事实；不从普通错误推定零库存。

G1历史15失败持续OPEN；生产源、实际业务接入与整体运行验收不在本轮范围。禁止以attempt07历史通过替代当前实现验证。
