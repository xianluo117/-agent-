# attempt11-q2-plan — 只读盘点与最小实际查询切片（NOT_RUNTIME_ACCEPTED）

Session session-a9582a73-9242-46a8-8bba-4121b36221c4；cwd D:\Code\temuproductanlay-pg-foundation-20261115；task pgexec-20261115-next。lead提供Q1 review session-28ba4575判PASS_Q1_PURE_LOGIC，非PG/业务接入通过。本轮仅源码阅读/报告，无实现、测试、数据库、权限变更或新Agent。可用browser/ACL技能不匹配；沿用已读项目约定和无AGENTS.md事实，不执行dsh help。

39文件首检匹配attempt10-q1-manifest；full diff封存值8a2ee4faced7e1a4bc50f4eb78cec6746ef2b314a9920d4d45811d0663aac86f。本轮不重跑diff或测试，末检写JSON。以下S=apps/server/src，W=apps/web/src，P=S/pg-foundation，均为本地源码事实，不代表生产schema现场。

## 1. 用户入口→会话→scope：证据链
|层|准确位置|事实与缺口|
|---|---|---|
|页面入口|W/App.tsx:123,253；W/pages/Y2InventoryPage.tsx:492–557|菜单“Y2库存（全员同步）”，页面含编辑/导入/导出/数量操作；标签不是PG共享授权决策。现页面不是纯只读PG页。|
|浏览器API|W/api/client.ts:210–219|列表发/y2-inventory，仅search；详情ID是number。没有PG org/batch/warehouse/cursor参数契约。|
|服务入口|S/index.ts:55–66|/api/auth单独挂载，/api整体requireAuthentication后接apiRouter。不是requireAdministrator或库存专用授权。|
|会话中间件|S/auth/middleware.ts:28–44,47–59|从会话cookie得到auth，未登录401；admin校验是另一个函数，不因requireAuthentication自动生效。|
|用户与店铺来源|S/auth/auth-service.ts:60–83,165–186|session关联users，过期/disabled拒绝；admin列店铺，普通用户通过temu_shop_user_grants且enabled=1获得availableShops。没有此处到PG organization/warehouse的映射。|
|店铺判权工具|S/auth/middleware.ts:62–70|requestedShopId来自query/body并Number转换；isAuthorizedShop以admin或availableShops匹配。它是店铺工具，不是PG共享库存scope解析器，客户端shopId本身不是授权。|
|库存列表实际调用|S/routes/api.ts:373–379；S/inventory/y2-inventory-service.ts:718–727|路由仅传search；service可选user未传时全部放行；若传user则经product_management_records.shop_profile_id和grant查询。现列表链路缺少用户传递，不能直接沿用为PG授权。这里只记录路径，不在本轮修复或声称真实越权事件。|

具体缺失：session.user/availableShops → foundation.organization(text)的稳定映射；共享人工库存的产品/cell可见规则；org下warehouse可见集合；店铺到catalog_identity.shop(text)的身份对应。P/migrations/0001_foundation.sql:2,7–14只给org/warehouse/catalog结构，未给应用用户或shop_profile_id授权桥。P/inventory-import.ts:15的synthetic-global/piece/UTC是合成审核常量，不是业务决定。Q1 factory(P/inventory-query-dto.ts:23–30)只验证来源接口结构和运行时登记，不能替代上述鉴权。

## 2. PG发布/映射/快照事实
- P/migrations/0003_inventory_slice.sql:2–7：batch键(org,id)，source_instance在org内唯一，fingerprint/review_hash，state仅rejected/published；没有独立仓库列。
- 同文件:13–28：product/color/cell ID均text，复合org/batch父链；cell另连bigint item。:34–41 relation含spu_link/color/可空cell、三态和review JSON；不是每cell唯一一条relation。:51–54这些批次/层级表禁止UPDATE/DELETE。
- P/migrations/0001_foundation.sql:31–44：source_snapshot含id/org/source_instance/fingerprint/schema_fingerprint/t0；id_map只从snapshot/source_table/old_id映射item，不可当product/color通用map。:46–60 balance按org/warehouse/item、可变on_hand/reserved/version，opening按warehouse/item唯一。
- P/inventory-import.ts:120–128：先保存batch/raw/provenance，rejected在125返回；只有published才创建source_snapshot和migration_run，且该实现令snapshot.id=batch。:129–148层级/余额/期初及关联写入。这个相等是本导入实现约定，不是所有历史批次DB FK保证。
- P/migrations/0004_inventory_review_repair.sql:38–54提供typed_map到实体复合FK；P/migrations/0005_inventory_evidence_access.sql:28–33提供inventory_manual_fields按org/batch/entity/old_id连raw并脱敏的columns JSON。普通查询不要读取restricted.batch_provenance/attempt_row或原raw；视图可读权限仍需独立最小DB role审查，存在view不等于已授权。
- P/repository.ts:87更新balance并递增version，故batch/source fingerprint不代表当前量不变；同文件:31有FOR UPDATE，现通用transaction不适合直接复用为READ ONLY查询事务。

## 3. 实际字段与Q1差异（必须适配/审核）
|事实|Q1约束/风险|最小处理提案|
|---|---|---|
|0003:13–28主表无name/sort，ID=text|Q1:5–14要求正canonical int64 ID、name/label必有、sort非负int32|不能SELECT主表就组DTO；从manual_fields白名单读取明确字段和storage type。text ID须先校验；历史任意text ID不能直接cast bigint，禁止Number强转。|
|S/database/migrations.ts:850–887颜色sort_order INTEGER NOT NULL无>=0，cell无sort；color_name/size_name非空TEXT|Q1 sort禁止负数/超int32；product无统一name，cell无显式sort|不能伪称完全兼容：建议新审核排序契约支持源合法有符号排序，或明确不兼容时失败；不得clamp/重排掩盖。product/cell按ID排序可提案但需与旧UI顺序确认。|
|manual_fields的值与type保存NULL/空串；Q1 name/label max4096|字段语义/长度未全等同|指定product显示字段（如主货号）与color_name/size_name；NULL/空串保留，禁止COALESCE为0/空串；长度超限拒绝或调整契约经review，不截断。|
|0001:12 identity.id=text，可为sku-a等；0003:34–41多SPU relation可共用cell且颜色级cell=NULL|Q1 identityId是numeric单值，cell唯一association+frozen|真实适配必须扩展关联DTO为集合/颜色级关系，或业务批准受限单关联展示；不能取首条、改id、把未绑定推断unbound。frozen从审核语义明确提取，不仅靠state猜测。|
|balance on_hand/reserved非负bigint，version bigint默认0但DDL无非负check|Q1 quantity/version均非负int64，只有quantity无reserved/available|明确quantity=on_hand还是opening；若当前量需补reserved/available契约；负version必须拒绝，不取abs或默认为0。|
|batch.state只有published/rejected，source snapshot是导入时点|Q1还有missing/unpublished与commit状态|缺行=missing需授权后判断；不虚构unpublished批次。查询见到已提交batch只能说明该记录已提交，不代表所有历史attempt已发布或审计健康。|

## 4. Q2最小实际query adapter提案（未实现）
建议首切“显式授权org+单warehouse+单published batch的导入态只读浏览”，先服务层adapter与合成契约，不替换旧SQLite入口，不加写操作；是否采用冻结导入态由第4问确认。
1. 服务端先根据会话主体和经批准映射产生不可由客户端自报的org、allowedWarehouse、allowedBatch/read-mode；客户端值只是候选，匹配失败拒绝。不得依赖Q1工厂完成权限判断。鉴权每页重新评估，未授权资源与不存在的错误披露规则一并定。
2. pool.connect取得单client；在该client开始REPEATABLE READ READ ONLY事务，设置本地timeout；batch检查、product页、children、余额/期初、DTO准备全部同client。成功COMMIT；失败ROLLBACK保主错，finally release保清理诊断。不调用现带组织写锁的transaction，不把pool.query多次当同快照。
3. 所有org/batch/warehouse/after/limit/id数组用$参数，不动态拼接客户端sort/列名；固定白名单ORDER BY。product先按批准的完整唯一keyset排序取limit+1，next由额外行判断；只给前limit产品抓完整children（org+batch复合键+参数数组），不能对子表LIMIT造成残缺层级。可选筛选search等必须加入游标范围摘要；先不支持未定义筛选。
4. 每个join都固定org/batch，balance/opening额外warehouse；避免多仓或多relation乘积造成数量重复。数值返回::text，不经Number。按明确field/type读取脱敏投影，不SELECT *、不导出review/raw。孤儿/重复/非法数值拒绝；明确空页与批次拒绝状态。
5. Q1:50–65先排序完整内存快照并findIndex要求anchor在集合中。SQL已筛after的页片通常不含anchor，不能直接mapInventory(page,cursor)。需要独立受审page assembler和服务端cursor codec，复用数量/结构规则但不伪造全快照；建议Q2新增模块，必要时经review提取Q1纯schema/codec，游标升级版本并保持Q1原61断言回归。不要为避开anchor而拼假行。
6. Q2游标绑定org/warehouse/batch/read-mode/过滤/排序/limit/权限范围版本及快照策略，不能只用现scope和snapshotId随意拼接。签名密钥来自服务端，不入日志。PG错误与权限错误不泄漏SQL/内部数据。

## 5. 跨请求一致性选择（需明确，不暗自实施）
- 推荐首切若业务接受：冻结导入态，使用不可变批次/层级/期初与同批审核关联，不混入可变balance/binding；snapshotId使用可核实batch+内容/契约版本标识。确认所有选取来源不可变及字段映射后，跨请求keyset可重现。opening量不能标“当前库存”，没有历史version就不能捏造当前version=0。
- 若必须当前量：每请求RR只能保证该页事务一致，后页量可能变化。可明确“逐页当前视图、非全列表冻结”，每页时间/版本语义需DTO调整；不可沿用Q1 snapshotId不变承诺。若业务要求全列表一致，则需要有限TTL服务器物化只读快照或持有导出快照的生命周期方案（仍现PG/TS，不新增技术栈），需资源/过期/授权撤销决策与专门验收。不能把单事务txid当持久快照，导出快照在提供者事务结束后不可当长期分页凭证。

## 6. 从现页面/API到PG的缺失步骤与DAG
|步骤|可独立继续|前置/接受|
|---|---|---|
|范围/用户/仓库/数据态/分页决策|本报告给出5问，不再抽象扩模块|业务/安全明确答案；未定默认拒绝|
|SQL adapter接口+同client事务生命周期/参数化查询设计|可在明确合成org/仓库/batch假设下静态开发，但不称真实接入|Q1字段/分页改动review；禁止预选真实共享scope|
|字段投影/关联集合/排序契约适配|可列精确字段及合成负测|text ID、负sort、多relation、NULL/version兼容审查|
|授权桥adapter|无真实映射不能启用|user/shops→org/warehouse/batch映射、允许用户、拒绝策略|
|PG隔离验收|当前不执行|真实RR只读/参数注入/跨org仓库/跨页变化/释放失败/查询计划测试，环境门禁未解除|
|只读API与页面|不是直接替换既有可编辑页面|新增独立只读路径/开关与服务端权限；string bigint显示、分页、状态展示，禁止把只读结果接写操作|
|生产启用|不可独立跳过|现场schema/授权数据、运行接受、回滚/观测及G1评估|

DAG：5项决策→授权桥与字段/一致性契约→SQL页查询+assembler→隔离PG/权限/分页运行验证→只读API→只读UI→独立review→批准启用。合成参数化SQL/事务生命周期可与业务问答并行，但所有真实接入依赖决策，不能用连续新增抽象模块替代回答。

## 7. 最小必答问题（五项）
1. 范围：首个真实PG读切片属于哪个组织/库存池？现店铺与其怎样映射，跨店共享哪些cell（或不共享）？
2. 可见用户：哪些会话用户/角色可看该库存池及rejected状态？admin是否跨池可看；无主档/无店铺关联库存归谁可见？
3. 仓库：首切固定哪一个warehouse，还是允许经授权选择？不默认聚合多仓。
4. 数量：要“冻结导入时数量”还是“当前on_hand/占用/可用量”？关联展示用导入审核态还是当前binding？
5. 分页：接受逐页当前视图，还是必须整次浏览固定快照？若后者且查当前量，可接受何种TTL/过期重启与资源限额？

结论：Q2真实接入尚不能安全直接接线。首推明确冻结导入态的小批次只读浏览以降低快照复杂度，但仅为建议，未替业务选择。生产schema、真实scope/单位与授权事实未知；未读配置/凭据/实际库。旧39源码首尾不变，原运行门禁/G1仍OPEN。本轮只交付计划证据与脱敏白名单，结束停写。
