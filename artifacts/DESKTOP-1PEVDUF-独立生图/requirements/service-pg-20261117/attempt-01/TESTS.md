# 本轮核心功能测试（已取消并发/压力验收）

用户18:22取消5/24屏障、并发容量、压力及额外故障/边界矩阵。test_pg_concurrency.py整类skip；本轮未运行该文件。没有max_active证据，也不作容量声明。历史72测试不算本轮。

## 冻结源码及统一回归
source_set_sha256：`0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed`，完整文件指纹SOURCE-HASHES.json。
`python tests/run_core_regression.py`：**8 tests PASS**，最终整合后执行，原始UTF8日志core-regression.log。
- 真实PG API 6项：认证/租户、幂等/held/取消、注册闸门、prepare->提交、现存基本输入校验、无默认凭据。注册闸门测试中catalog register为明确mock，不能算真实产品库联调。
- business 1项：UI seed42/slot提示进入冻结manifest和execution；同色slot2/3父图为slot1原图hash；三槽6资产；真实base64 bytes/hash与精确payload_sha256。
- 旧CLI核心兼容1项：完整生图/export/父图冻结。它使用旧SQLite但只作为旧CLI兼容检查，不冒充PG服务测试。
`py_compile`新5模块、`node --check web/app.js`通过。

## PG持久层
真实PostgreSQL18.7，独立集群127.0.0.1:25437，非5432。PgStore.migrate显示[1]。
PG writer单次基础烟测工具exit0：`PG_BASIC_SMOKE_OK 9b1dd328-e055-4ab1-9a74-b34ae99daaca`。包含持久提交/幂等/激活/领取/续约/dispatch/complete/result与catalog_payload保留/outbox ack。该烟测直接调用store，不代表模型或真实产品库HTTP执行。数据库与记录保留。
核心API测试每轮建独立合成数据库，名称见core-regression.log，不drop。

## 真实HTTP页面及提交
实际服务http://127.0.0.1:8787：GET /、/static/styles.css、/static/app.js均200（HTML/CSS/JavaScript MIME正确）。真实HTTP prepare->submit202->PG held，task_id `0b835483-a24a-43e6-9756-a5a335ac7671`，数字product_id10001、seed42，GET任务held。该商品未凭空注册，因此未放开worker，也不称结果回库。
API与worker已分进程启动，worker只设concurrency1用于单任务功能验收，不做压力测试。

## 前端技能与视觉
实际加载design-taste-frontend（tasteskill2.5），中文静态工作台；node语法通过、copy-lint0FAIL/0WARN。
旧技能GATE第一次FAIL30：检查器临时文件server不解析/static，且营销整屏/moment规则不适用日常工作台，未冒充PASS。
真实FastAPI8787页面使用技能shoot.mjs foreground截图1440×3356 exit0，人工核验样式/动态三槽/离线提示/表单/任务空态可见。390旧静态截图已核验。不等于浏览器实际上传/提交闭环。详细web/frontend-checks.md。

## 未完成/未验证
- 真实选品HTTP task注册→worker产出→POST generation-results→选品PG产品GET匹配：等待A提供对端本轮合成地址和授权配置，未用自建假产品库代替。
- 浏览器真实点击上传/下载闭环未独立执行（HTTP参数链已测）。
- 真实模型、桶/图床调用、远端图片URL可达性、真实吞吐均未执行。
- 并发与额外故障矩阵由用户取消，不是失败，也不能报告已通过。

只对外部模型/图床使用离线替身。业务三槽、PG队列/结果持久化、真实API不是替身。最终产品库结论需core-flow.json的真实HTTP证明；没有该文件的成功记录时不得声称闭环。
