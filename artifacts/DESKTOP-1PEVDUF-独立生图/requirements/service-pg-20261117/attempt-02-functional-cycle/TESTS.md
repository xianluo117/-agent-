# attempt-02 核心正常链验收

## 最终结果
run-03：真实双FastAPI服务、两套独立PostgreSQL18.7、一个真实生图worker，单任务串行正常链 **PASS，exit0**。
不使用fake PG/SQLite替代服务持久层；不使用假catalog接收器。仅外部模型/图床替身。

验证点：
1. 通过选品正式CatalogStore.commit_file导入合成raw row，accepted_count=1；来源绑定201，初始商品GET200无结果。
2. 生图prepare200生成完整真实manifest/reference资产，seed42入冻结模型参数；submit202返回held。
3. activate200内部实际HTTP POST /api/v1/generation-tasks=201；没有mock注册成功。
4. 独立worker执行同色三槽；slot2/3父图hash来自slot1原图，结果3jobs。
5. worker实际HTTP POST /api/v1/generation-results=201，返回result_id吻合；payload严格catalog.generation-result/1。
6. 生图任务与完整resultGET200，状态succeeded、delivery_status=delivered。
7. catalog商品GET200，tenant=cycle-tenant/product=123/generation=1/result/task全部匹配；6项asset role、HTTPS URL、sha256按数组逐项等于生产者payload。
8. catalog PG直接只读查得本task匹配记录1条、product/source/payload_sha256匹配；生图自己的PG查询确认task成功/outbox已投递。
9. 两PG system_identifier不同；全部本轮进程树/PG停止、端口关闭，数据证据保留。

真实HTTP状态记录由验收launcher对生图delivery._post原函数委托后观察返回值，只记录path/status/tenant/task/result，不替换网络、不伪造回复、不记录token。业务源码未改。

## 证据
core-evidence.log汇集原始结构化结果、catalog数据库查询、accepted行回执、真实outbound HTTP状态、worker执行及进程清理日志，并标原文件sha256。
run-03/cycle-result.json状态passed，工具作业pwsh-a8de95aa19134526 exit0。
最终task=6835b0f3-d1d3-440f-a4ba-e1d811fdc379；result=51f435fd3db9dcb479f2daeb35fe10d0873728e6aecdfeec73274f74567e4779。

## 保留的失败
初轮catalog-prepare exit1：己方验收脚本NullPool不满足正式CatalogStore连接池要求。仅修己方脚本后重跑。
run-02业务成功但cleanup_failed exit1：venv launcher父子进程清理问题。修己方编排为已创建且仍存活的Popen进程树清理，run-03复验成功。详见failure-history.log。
这些不是压力/故障注入测试，不隐藏失败，也不改选品Temu writer文件。

## 源码/回归边界
32个业务冻结文件均与attempt-01一致，source_set=0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed。上一轮8项核心回归是历史本轮前置证据，本次不改称新跑8项；本轮新增证据是实际跨服务正常链与清理重验。
独立只读核验在REVIEW.md；不把审查等同亲自执行。

## 明确未测
无5/24屏障、容量、压力及额外故障边界矩阵。无真实模型/图床/桶供应商调用，无真实图片质量或URL可达性证明。8×8离线PNG与identity图片处理保持显著标记。
本次未进行浏览器点击上传/提交/结果操作；页面HTTP GET200已验，未为浏览器安装延误核心对接。
