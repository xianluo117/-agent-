# 真实单产品选品端执行报告

## 状态

**选品端独立实现、真实来源/LLM/PG/HTTP已执行并交接ready；真实三槽生图与图床结果尚未回传，不能认定全链完成。服务保持可访问，请勿提前关闭。**

- requirement/task/attempt：imagegen-real-runtime-20261118 / catalog-one-product-real / attempt-01
- 实际session：`session-dfadcb4f-824a-45eb-bec4-634ca0de6efa`
- B-PC DESKTOP-1PEVDUF，D:\Code\xuanping main
- reviewed base commit：`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`；未自动commit/push。最终工作区内容由SOURCE-HASHES绑定。

## 分项真实结果

| 环节 | 结果 |
|---|---|
| 真实1688图搜 | 真实upload POST已提交且已知failed，上游令牌过期；未盲重发、未假造search返回 |
| 真实1688详情查询 | 公开真实商品URL发现后调用既有v2 SKU接口，**803185127170**，任务succeeded、业务partial_success，15SKU，真实标题/原主图返回 |
| 真实DeepSeek | **deepseek-flash真实调用成功一次**，使用既有标题文字阶段；后续复用冻结响应，无替换模型或盲重发 |
| 现有选品流程 | spec颜色尺码集合不一致真实exclude，title/category保持upstream_excluded；额外标题审计不覆盖排除、不自动候选放行 |
| 真实PG | 本任务新建独立loopback cluster+新库，owner基线+Alembic0001..0006；accepted raw_rows1，source注册代次1 |
| 正式HTTP | catalog_service_runtime，source首次201/重放200，GET200；正式商品字段、tenant和来源代次与PG一致 |
| 三槽/图床回传 | 当前只读核对task0/result0，**尚未回传**。收件接口和高清容量已就绪，不把图床另一端登录成功当成图片生成成功 |

商品是“2025秋季蓝色条纹棉麻长袖衬衫宽松薄款亚麻衬衣女休闲上衣”，不是造的1688商品。来源URL：
`https://detail.1688.com/offer/803185127170.html`

参考图为SKU真实返回的供应商主图，HTTPS下载807250bytes，SHA256：
`0587266eef2e80d5fa062035db593befd334c44c1d0e388ac573826ee113346c`。
公开URL、accepted batch/row映射、字段映射均在HANDOFF；不把图搜seed当采集图、不把processed当original。

**业务边界**：商品目录accepted只是原始来源入库，不等于选品通过。本商品eligible_for_selection=false/selection_promoted=false，生图用途仅用户明确授权的真实单品技术联调。category的long_pants是旧业务兜底且仍exclude，不是实际商品类型证据；生图应依据真实衬衫图/标题而非该兜底。

## 正式入口与交接

- 新正式可配置入口 `python -B -m selection_pipeline.catalog_supplier`，支持image-search或实际product-url详情；search/LLM凭据只从显式内存环境读取，无.env发现。实际formal命令已复用真实checkpoint执行成功，非仅离线验收脚本。
- 复用既有SkuHandler、ModelClient、StageHandlers、canonical解析、CatalogStore、SQLAlchemy/psycopg和Alembic；未改产品库权威来源语义。`dianleida_1688`沿用既有canonical来源类型，不冒称另一个店雷达接口被调用。
- 任务启动/保全脚本 `tools/one_product_runtime.py` / `tools/one_product_secure.ps1` 仅用于专属资源；运行数据、原响应和DPAPI服务配置排除Git与同步。
- Catalog：**http://127.0.0.1:63236**，venv启动器PID **19744**，实际监听子进程PID **16744**；Bearer私有DPAPI兄弟文件已放指定路径，仅含HTTP token/tenant，不含数据库配置。HANDOFF不含秘密。
- `GET /api/v1/products/803185127170?tenant_id=one-product-20261118`
- imagegen应GET后冻结input_digest、正式注册generation-task再投递catalog.generation-result/1。三槽各original/processed共6资产，不变更字段合同。
- Catalog显式HD限额HTTP128MiB/decoded90MiB，满足对端提出96MiB/64MiB；默认2MiB/1MiB兼容。仅generation-results HTTP预算扩容，完整hash/鉴权/幂等不变。catalog不声称PNG解码验证，imagegen按其合同负责真实PNG≤16MiB/≤4000000px；未缩图或截断。
- 对端当前只读协调文件：`D:\Code\imagegen-standalone\artifacts\imagegen-real-runtime-20261118\attempt-04-one-product-real\HANDOFF.json` 和CONTRACT。未读其源码/环境/数据库，未向其目录写任何内容。

## 独立只读审查与回归

受影响离线75/75通过；最终新增HTTP路由作用范围后桥接7/7通过。详见TESTS。独立审查发现一项失败upload恢复可能启动search，已最小修复并加入回归；无隐藏旧错误或广域全绿声明。独立审查仅核对代码/脱敏记录，不冒称其亲自访问外部服务或PG。最终hash及审查结论见REVIEW/SOURCE-HASHES。

## 故障、凭据与保全

- 私有测试目录写入拒绝，授权完全权限下ACL技能诊断NOT_THIS_CLASS且无权限变更；不继续改ACL。专属PG/state/log移到已gitignore目录，顶层PowerShell将HTTP token密文复制指定私有兄弟文件。未写明文.env/密码/连接串/Authorization。
- DPAPI尾换行Trim修复、空规则改显式历史九规则配置、CatalogStore有界池验证修复。详情/LLM成功后重跑均复用回执，未增加付费调用。
- 不生产部署、不连5432、不批量采集、不跑Redis/压测/额外边界专项、不自动Git。原删除态zip与原未跟踪plan资料全部保留。

## 资源与回滚/清理

- DB逻辑名：`catalog_one_product_20261118_a01`
- PG port63211 / PID8860，data_directory=`D:\Code\xuanping\.one-product-runtime-20261118\catalog-pg-attempt-01`
- 服务port63236 / 启动器PID19744 / 实际监听PID16744，**仍运行，禁止提前关**。
- 结束联调后如需清理，先核对runtime-resource记录、PID实际命令与专属postmaster.pid的绝对目录/端口，停止本任务服务，再仅执行：
  `"D:\Program Files\PostgreSQL\18\bin\pg_ctl.exe" -D "D:\Code\xuanping\.one-product-runtime-20261118\catalog-pg-attempt-01" -m fast -w stop`
- 本轮未执行清理。保留PG目录和DPAPI供对账，不删除任何旧数据。代码回滚仅针对SOURCE-HASHES列出的本任务精确diff/新增文件，不能git reset/clean或恢复原已删除zip。

## 后续闭环

imagegen完成后通过正式HTTP回传；选品端 `one_product_secure.ps1 verify` 将以只读事务核对source/task/input_digest绑定、HTTP/PG结果元数据及逐URL下载真实hash。当前此回传分支尚无实际资产可验，仍明确待回传，外部等待不阻塞以上独立交付。
