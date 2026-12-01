# 秘密边界复核

审查范围：冻结的105项源码/规划/采集器和本任务文本证据；不读取 .env、凭据文件、业务数据库或历史私有运行数据。`secret-scan.json`只记命中路径/行号/规则，不回显匹配值。

首次扫描7个credential-bearing-url命中：

- test_image_smoke.py:40：拒绝携带userinfo的测试URL，.test保留域名合成夹具。
- test_pg_backup_receipt.py:128、test_pg_delivery_receipt.py:126：lazy engine构造的明确unused身份/数据库，连接被mock或runner拒绝；不是生产凭据。
- test_pg_live_gate.py:64：模拟异常脱敏测试，execute被patch，不执行PG连接。
- untracked-candidate.diff:2735、2924、3038：上述三个新增测试文件的diff重复，不是新凭据来源。

最终完整闭包diff `approved-source.diff:2745,2934,3048`又产生三个同源重复命中，因此最终扫描为10项（四个fixture+两份diff各三个副本）。这些位置与未跟踪diff引用的相同测试行一致。

结论：本轮已人工回读这四处测试上下文，最终10项均为已审合成夹具或其diff副本，不作为真实秘密泄露。脚本保留原始REVIEW结果，不把扫描标志改成虚假的零命中。后续扫描若增加命中必须逐项复核。没有私钥/AWS/GitHub token形状命中，无链接文件命中。

限制：模式扫描与人工抽查不能证明绝无秘密。当前/历史reports仅evidence-only，原始测试日志不自动获得对外发布许可。inventory中敏感/DB/私有runtime条目size可见、SHA256为null并写明not-read原因；没有为追求全量hash读取这些排除数据。本任务证据和源码hash由最终artifact-manifest与source-freeze分层提供，清单自身不自引用。
