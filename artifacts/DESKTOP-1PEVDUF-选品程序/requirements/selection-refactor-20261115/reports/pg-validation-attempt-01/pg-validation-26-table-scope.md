# 26种业务表迁移缺口（源码静态盘点，不读数据库）

当前新增 `selection_read.products/generations/batches/batch_memberships/generation_tasks` 是5张查询投影表，不是下列业务表的PG迁移；名字相近也不等价。以下26种显式表均尚无完整PG writer/导入/对账/回退切换实现。源码grep返回27处CREATE TABLE，因为continuous_selection_intents在两种库实例角色重复声明，不能误算成27种或忽略独立实例。

|来源|表|必须保留的迁移义务|
|---|---|---|
|storage.py|batches|批次ID及创建时间|
|storage.py|tasks|旧任务payload/result/checkpoint/状态/尝试次数|
|storage.py|backup_receipts|备份意图/回执/unknown与产物引用|
|storage.py|flow_products|商品身份、当前代、完整来源/摘要/人工字段|
|storage.py|flow_runs|冻结来源/规则、代次、批次关联|
|storage.py|flow_tasks|阶段/成功不可变/检查点/结果/重试与顺序|
|storage.py|flow_events|完整事件历史及任务关联|
|storage.py|flow_outbox|逐ID pending/ack/unknown，不伪造清零|
|storage.py|flow_routes|远端记录路由|
|storage.py|flow_table_creations|远端建表意图/未确认创建|
|storage.py|flow_remote_routes|分片路由及远端关联|
|candidate.py|candidate_tables|候选表创建及unknown|
|candidate.py|candidate_routes|候选路由、软失效/保鲜语义|
|image_delivery.py|image_snapshots|冻结图像快照/来源代次|
|image_delivery.py|image_products|商品图像事实与快照关联|
|image_delivery.py|image_tasks|颜色/槽位/依赖/状态|
|image_executor.py|executor_receipts|付费意图/回执/unknown，不能重放|
|autoexcel/delivery.py|autoexcel_delivery_receipts|冻结body原文/幂等键/operation scope/远端ID|
|continuous_delivery.py|continuous_products|持续交付成员/代次|
|continuous_delivery.py|continuous_batches|批次生命周期|
|continuous_delivery.py|continuous_groups|冻结组与交付关联|
|continuous_delivery.py|continuous_events|持续交付事件历史|
|continuous_delivery.py|continuous_selection_cache|历史选择证据和预算（不能丢弃重算）|
|continuous_delivery.py|continuous_selection_intents|独立/共享实例scope、付费调用意图、预算|
|delivery_runner.py|delivery_runner_colors|颜色映射事实与unknown|
|product_number.py|product_numbers|编号/source_key双唯一、重试稳定，不能重新编号|

仍需适配直连SQLite消费者：batch_preflight、delivery_manifest、image_delivery、delivery_runner、continuous_delivery以及candidate/reassess/runner/guarded_resume。PG领取租约/fencing/代次CAS/精准outbox ack、成功不可变、原body字节hash/编号/unknown、兼容旧入口投影、停写迁移/备份/逐ID对账/增量反向迁移尚未实现。本轮只为查询投影补live验证代码和通用离线逻辑快照核对，不宣称完成上述26表。

离线audit工具要求显式(instance,table)清单，允许同表多实例、显式空表；合成测试覆盖全部26种表的任意状态漂移、冻结body变化、等量不同ID、类型变化。输入导出器完整性、实际实例数量/数据、FK孤儿/DB约束与外部二进制引用仍需后续授权导出及验证；工具不自行读取业务SQLite或生产PG。
