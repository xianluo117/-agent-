# attempt-03：独立模型适配器实施计划

requirement imagegen-real-runtime-20261118 / task imagegen-real-runtime / attempt-03-adapters。
B-PC DESKTOP-1PEVDUF；session session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f；writer仅lead。
基线：main/HEAD 503c8a83291e17f969bbea8b83df89f5440cbf23。这是已提交基线，不是本轮未提交实现的commit。

## 已核实范围

起始仅lead一个agent；四个授权源码/测试路径均不存在，无同名用户成果可覆盖。原4项untracked保持（B-PC旧PG规划和web三个本地文件）。无AGENTS.md。只增四文件和本目录七份产物，不改既有business/worker/api/schema/prepare/Web/delivery/pg_store/migrations/README/依赖或参考目录，不切branch/commit/push。

## 实施步骤（本轮已获授权）

1. 新runtime_config.py：不可变normal/offline配置，legacy/gemini明确selector，base/model/auth注入、timeout、响应/图片上限、下载origin列表。默认HTTPS；明文HTTP仅显式服务端origin allowlist。normal不回退fake；offline仅返回模式描述，不能创建真实适配器。秘密不进repr/异常。
2. 新model_adapter.py：urllib默认opener禁代理/redirect、保持默认TLS；可注入最外层opener。输入prompt+有序图片bytes，无seed/任意供应商参数透传。legacy JSON /images/edits及Bearer/data URL/n1/png/1536x2048/medium；Gemini generateContent/x-goog-api-key/inlineData及responseFormat.image 3:4/1K。依据attempt-02所核autoimage精确字段，运行时不import/subprocess参考工程。
3. 返回provider、真实MIME/原bytes/hash/尺寸、provider IDs及有效固定参数。base64优先；legacy URL仅配置的下载origin，有界GET且不带模型key。不转换非PNG，不承诺适用旧PNG回传合同。HTTP202、网络/读取/解码/获取失败为unknown，无重POST、换模型或异步任务轮询。
4. 新tests/test_runtime_config.py、test_model_adapter.py。合成>8×8图片，只mock最外层urllib opener/响应，实际执行新模块配置/请求构造/编码/解析/下载；验证两协议、返回格式/IDs、base64优先、CDN无模型key、unknown单次POST、默认安全transport和配置不fake。
5. 跑新增用例以及受影响的既有test_pg_business/test_host_transport/test_contracts定向核心回归；不全量discover、不连DB/外网、不跑压测/额外边界专项。旧失败如有保留并解释，不改旧源码绕过。
6. 独立agent仅只读审查最终代码/测试与diff，不写任何文件。lead处理必要修正，重新定向测试；最后冻结四份源码/测试SHA256和source_set_sha256，写TESTS/REVIEW/REPORT/commands/SOURCE-HASHES/SYNC-MANIFEST。

## 不变的待决策/未完成事项

normal seed版本化而非伪生效；多格式是否转PNG；图床original URL；catalog decoded1MiB/HTTP2MiB。适配器基础实现不依赖这些决定，不擅改旧合同。新模块**未接worker**，完整业务仍未修复；只有离线外层transport mock验收，真实供应商/图床/双PG跨机联调未执行。

## 同步与回滚

manifest仅md/log与SOURCE-HASHES，不含源码/env/db。逐项absolute source_path/sha256/reviewed_commit（基线）/source_set_sha256（实现内容锚点）。本轮无实现commit，不伪造。仅获授权后可人工回退本轮新文件，保留旧untracked及attempt01/02；无DB/服务变更，无需数据库回滚。本轮不执行任何Git写操作。
