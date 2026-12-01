# attempt-04：真实单产品实施与验收（实现及真实HTTP闭环已通过）

requirement imagegen-real-runtime-20261118；session session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f；B-PC DESKTOP-1PEVDUF；主工作区D:\Code\imagegen-standalone，main基线503c8a83291e17f969bbea8b83df89f5440cbf23。attempt03未提交模块为本轮起点，不冒称已有实现commit。

用户明确授权：完成一个真实来源商品、一色三槽，模型https://rolldek.com/v1，gpt-image-2.6；真实图床https://qiyeimage.xiaoc-ai.com/。仅指定DPAPI credentials.dpapi在内存读取image_model/image_host，不触碰search/llm秘密，不明文落盘。catalog只读其公开HANDOFF/CONTRACT，凭据按其DPAPI引用内存读取；不跨库/import/改对端。

1. 立即补normal prepare/schema/worker/真实bytes父图、图床桥接、真实original+processed URL、受限容量和Web无seed；保持offline可选、normal不fake。按不重叠范围授权子agent实现并由lead串行整合；其他项目唯一writer不受干扰。
2. 公开OpenAPI已200，含login、upload、metadata及public kind路径；先核实字段和original语义，登录仅一次，不猜POST。PG工具由注册表定位D:\Program Files\PostgreSQL\18；将新建本项目隔离库/端口，不碰5432或既有PG。
3. 容量提案：decoded64MiB、HTTP96MiB、每PNG≤16MiB、≤4000000像素，最多12资产；通过本轮CONTRACT/HANDOFF向catalog协调，ready前不付费生成。保留原/processed分离hash，超限明确拒绝，不截断/占位缩图。
4. 离线定向回归→正式API/独立worker/专属PG→真实来源HTTP图→prepare/held/activate→单任务三槽模型→图床→catalog push delivered→逐项URL下载hash/尺寸、catalog GET及双方独立PG证据。
5. 记录每个真实HTTP状态/安全request id/任务结果商品ID与无秘密证据。unknown不盲重POST、不换ID；出现失败先查询/对账、最小修复。catalog未ready期间持续本仓接线，不最终结束目标。
6. 最终独立hash审查及九份脱敏产物；manifest只含报告/log/hash清单，不源码/env/db/密文/完整响应。无批量/压测/生产部署/Git写操作，不覆盖attempt01-03。

起始状态：catalog HANDOFF为initializing_protocol_and_isolated_pg，当时无product/base/reference，未提前宣称成功。最终执行：来源ready后真实单任务三模型200、三图床上传成功、六公开URL200/hash核验；catalog中途退出由其solewriter恢复同PG端口，本端仅重放同一outbox结果ACK201、delivered和正式GET200通过，ownPG attempts1。详见最终REPORT/HANDOFF。
