# REPORT — deployer-readme-cleanup-20261117 / catalog-deployer-doc / attempt-01

## 交付结论与执行身份

**离线测试通过；真实联调未执行**。此结论仅适用于通过的 31+12 目标单测、测试迁移等价性、链接与通过的帮助/配置检查；全量 runner 仍有与基线完全相同的旧错误，不能称全绿。

当前收口模型：B 档 `newapi/gpt-6.1-sol`，依据本 session 用户的显式模型切换通知及运行上下文确认。前段为 C 档 `newapi-claude/公司-claude-opus-5-5`，完成迁移及大范围回归后遇到 429 model_cooldown 中断；本轮按用户授权继续同 session，并非原任务已经完成。C 段早先路由核对记载 29 次 Claude/0 GPT 只适用于当时，不代表当前整段 session。没有回切 C，没有委派其他编辑。

已加载 `readme-crafter-skill` 及 repo-integrity/style-guide/quality-checklist 三份参考。`project-fast-git-sync` 不在技能目录，缺失；Git 核对、差异审阅、源文件哈希及 manifest 步骤手工执行，没有伪称已调用该技能。

## Git 与改动范围

- 仓库：`D:\Code\xuanping`；分支 `main`；HEAD `ab99a746082e8aecc49f37f3520c8d42ef85751e`，未改变。
- 保留此前 staged 的 41 个 rename 和 unstaged 内容修改，不 reset/clean/stash。stash 检查为空；无 commit/push/部署。
- 原有未跟踪 `plan/` 文件及缓存目录保持不动；历史计划只查阅不改写。没有新增 CI 文件（仓库没有对应 CI/test 配置）。
- README 改为七段部署指引；无 venv 创建/激活、虚构生产启动器、内部测试数字、B 机路径或 ignored artifacts 链接。
- 新增 `docs/development.md` 收纳测试布局、开发命令与历史验收限制；服务文档和迁移 README 更新测试限定名。
- 唯一非测试 Python 改动：`tools/run_isolated_tests.py` discovery 根改为 tests，top_level_dir 指回仓库；audit/环境保护不变。
- 7 个空 `__init__.py` 为新文件；28 个测试在统一换行后的文本内容不变，13 个仅修改 import/路径/模块说明。HEAD blob 与工作树原始 SHA256 可能因 Git 的 LF/CRLF 检出转换不同；“仅移动”表示没有文本语义修改，不表示原始字节 hash 相同。无业务源码或迁移修订文件改变，无断言删改、无新增 skip。
- 原 `test_backup.py` 的安全 chdir、`test_catalog_storage_bridge.py` 的既有外部源码路径与 `test_catalog_assets.py` 的 IMAGEGEN_ROOT 均保留，未清理未知环境。

### Git diff 摘要（已跟踪文件）

```text
README.md                                          | 261 +++++++++++++--------
 docs/catalog-service.md                            |   6 +-
 migrations/README.md                               |   2 +-
 .../catalog/test_catalog_assets.py                 |   2 +-
 .../catalog/test_catalog_import.py                 |   0
 .../catalog/test_catalog_pg.py                     |   0
 .../catalog/test_catalog_runtime.py                |   0
 .../catalog/test_catalog_storage.py                |   0
 .../catalog/test_catalog_storage_bridge.py         |   0
 .../catalog/test_temu_service.py                   |   0
 .../delivery/test_autoexcel.py                     |   0
 .../delivery/test_continuous_delivery.py           |   6 +-
 .../delivery/test_delivery_manifest.py             |   2 +-
 .../delivery/test_delivery_runner.py               |   0
 .../delivery/test_image_delivery.py                |   2 +-
 .../delivery/test_image_executor.py                |   0
 .../delivery/test_image_smoke.py                   |   2 +-
 .../harness/test_catalog_pg_live_harness.py        |   0
 .../harness/test_password_file_preflight.py        |   0
 .../harness/test_pg_live_gate.py                   |   0
 .../harness/test_service_pg_live_harness.py        |   0
 .../harness/test_task_pg_cluster.py                |   0
 .../harness/test_task_tmp_acl_plan.py              |   2 +-
 .../pg/test_migration_audit.py                     |   0
 .../pg/test_number_snapshot.py                     |   0
 .../pg/test_pg_backup_receipt.py                   |   2 +-
 .../pg/test_pg_delivery_receipt.py                 |   2 +-
 .../pg/test_pg_product_number.py                   |   0
 test_pg_read.py => tests/pg/test_pg_read.py        |   4 +-
 test_backup.py => tests/selection/test_backup.py   |   0
 .../selection/test_batch_stop.py                   |   0
 .../selection/test_candidate.py                    |   2 +-
 .../selection/test_feishu_incremental.py           |   0
 .../selection/test_guarded_resume.py               |   0
 .../selection/test_product_number.py               |   0
 .../selection/test_reassess.py                     |   6 +-
 .../selection/test_recovery.py                     |   0
 .../selection/test_size_mapping.py                 |   0
 .../selection/test_text_business_rules.py          |   0
 .../web/test_frontend_redesign.py                  |   2 +-
 .../web/test_read_bridge.py                        |   0
 test_read_form.py => tests/web/test_read_form.py   |   2 +-
 test_read_http.py => tests/web/test_read_http.py   |   0
 test_web_read.py => tests/web/test_web_read.py     |   0
 tools/run_isolated_tests.py                        |   3 +-
 45 files changed, 186 insertions(+), 122 deletions(-)
```

注意 Git diff 不包含未跟踪新文件：`docs/development.md` 与 `tests/{,catalog/,delivery/,harness/,pg/,selection/,web/}__init__.py`（7 个标记）。交付 artifacts 目录被忽略，未强制 stage；请从磁盘获取。

## 每文件移动与删除决定

根目录 41 个有效 test 文件全部移动到 6 个功能组，根目录剩余 0 个。没有删除：没有证据证明某个测试是无用临时文件或重复文件。原重复收集的 RunnerTests 保持不动，不以删测试或加 skip 消除旧失败。

`tests/harness` 避免遮蔽顶层 namespace `tools`。11 处跨测试 import 使用 tests 限定名，6 处 fixture/迁移/工具路径锚定仓库根；runner、活动 docs 引用均修复。历史 plan 引用有意保留为历史。

| 原路径 | 新路径 | 原因 | HEAD 原文 SHA256 | 当前文件 SHA256 |
| --- | --- | --- | --- | --- |
| `test_backup.py` | `tests/selection/test_backup.py` | 筛选/恢复/规则/飞书与编号回归；仅移动 | `bc9fdbed8b31c0d804e4ef5f38b1ae0fa64cea44ab195f010db7a7bb858524cd` | `d2c0a214e4267a3011121153da96fc8ab31bf57d9be63bd17bfaefaefa08aedc` |
| `test_batch_stop.py` | `tests/selection/test_batch_stop.py` | 筛选/恢复/规则/飞书与编号回归；仅移动 | `d278179f60442869c6c240ca670f15132ce61dde56c3a21bf1bf7aeeb946e967` | `5ba7f16ce9f10f43b7ee0fc65d3665ca175fa46ca6ab8e84161d07f40affab10` |
| `test_candidate.py` | `tests/selection/test_candidate.py` | 筛选/恢复/规则/飞书与编号回归；并修 import/仓库根路径或文档模块名 | `a47be4def640bb75b28368694071f85a43b175a5cb9ddedd8b05b8a6827d1107` | `932eec07805b1d6d2f804ac5296d7bc6bfaa048e184f8e518e57fb612b009650` |
| `test_feishu_incremental.py` | `tests/selection/test_feishu_incremental.py` | 筛选/恢复/规则/飞书与编号回归；仅移动 | `9599e2b8240ba4044bd46277a8500b9d12ad5b33994bfd7ac8e24ae413b255e5` | `dc34fc11cfe750f41f6b78ae9fabfd8583048cbafc818364b76ac9fd0e509362` |
| `test_guarded_resume.py` | `tests/selection/test_guarded_resume.py` | 筛选/恢复/规则/飞书与编号回归；仅移动 | `a8ec6d9173f7bc7fce1c0921d15c5e4fc813154667823cfb45dc6f4501c1ef34` | `97bc9a9fb1327424afcae346a3678dc3e4c38dc424ae811a1131f44833ad1634` |
| `test_reassess.py` | `tests/selection/test_reassess.py` | 筛选/恢复/规则/飞书与编号回归；并修 import/仓库根路径或文档模块名 | `10730a0739d14639fe046fe1609344a9c4068e9983c4242b683baf121ca5a364` | `015a32f536dbdee4cd16b1fc4f555138f60fc04b2c096921bc29c29be06bfea1` |
| `test_recovery.py` | `tests/selection/test_recovery.py` | 筛选/恢复/规则/飞书与编号回归；仅移动 | `c8bc28e773bf059ce262ea35b436b4e0d9de54024fc85c03a021f4b4079dd04a` | `70b9eb61678a74dda6baf82988ecdf1e646fa517973be9840e1b91e2674df226` |
| `test_size_mapping.py` | `tests/selection/test_size_mapping.py` | 筛选/恢复/规则/飞书与编号回归；仅移动 | `8dc688be42a9366b24154a701a2266f0654cfd067358cbac1e370732ac756783` | `d6c467e8dda905e472d262ea265ce1588bc50e46f6e33e474a28c25cc3fcb2b6` |
| `test_text_business_rules.py` | `tests/selection/test_text_business_rules.py` | 筛选/恢复/规则/飞书与编号回归；仅移动 | `8d5f77b804af169ba44fbf65d33dc42b2835d40444b2a1d9c13e713752c644cf` | `c680aaad1cadffd4fea24f7357eba3444726cfa1429818c04531dc26fd936631` |
| `test_product_number.py` | `tests/selection/test_product_number.py` | 筛选/恢复/规则/飞书与编号回归；仅移动 | `15c7eb5f4434506b8bc3c102fd4bd9bec247a25a6a0e50333e89770415a0e638` | `afd8d0256432211435d7d142ce91dad8d343c56c1d3da44fbc6c485ec7dd3280` |
| `test_autoexcel.py` | `tests/delivery/test_autoexcel.py` | 生图/AutoExcel/交付回归；仅移动 | `1cd57533ea832245505967b386b79cf4e80eecd49676462a78daeba1af754d90` | `d1e93098f6583407a3a20d9b7ef121d5e0f6d8af067358dda6e36ff27993713f` |
| `test_continuous_delivery.py` | `tests/delivery/test_continuous_delivery.py` | 生图/AutoExcel/交付回归；并修 import/仓库根路径或文档模块名 | `18165f0d49fb22b3e3b51364c1bb0cf0fe27d43d8101e2f11b8b301d4ff99452` | `10e9a324877964fc7edbade81408c0c5729e17b33f211d2e78e9d1dbb34a589b` |
| `test_delivery_manifest.py` | `tests/delivery/test_delivery_manifest.py` | 生图/AutoExcel/交付回归；并修 import/仓库根路径或文档模块名 | `44bd99066f004686d54a1bd18adbc22cfbb4cf5e173804a5d49d8d87fa8646f7` | `caa4b6334e2823fae80266a0593c326826b1c7275fdcc1514708a43cdce96d4f` |
| `test_delivery_runner.py` | `tests/delivery/test_delivery_runner.py` | 生图/AutoExcel/交付回归；仅移动 | `c119ea6968b3d964eaaa3201a8e6ff9dc1711ab41ddf947fb51f199e9e62c7d6` | `9ef8303d47bc11ef9c4c2db8bb6ee6aaf5daa443575201e37f6536d8dfe1de20` |
| `test_image_delivery.py` | `tests/delivery/test_image_delivery.py` | 生图/AutoExcel/交付回归；并修 import/仓库根路径或文档模块名 | `3a97117b18ba185d7974c15b53ab9abd0244fe11b601615556ab8358a52c3543` | `bdf1c104d03a58cb29d2a4e42ce3bf2fe30c58b0d10170489ba9eecc1b4cfc94` |
| `test_image_executor.py` | `tests/delivery/test_image_executor.py` | 生图/AutoExcel/交付回归；仅移动 | `235f6bbba599fc48f8983d225652133e1b40be89c5c48e3aa2b0a0fba80edbeb` | `2464048451e68cb71c7a202e222207eeca40360cd454623d0ad6170db1de8b74` |
| `test_image_smoke.py` | `tests/delivery/test_image_smoke.py` | 生图/AutoExcel/交付回归；并修 import/仓库根路径或文档模块名 | `58e4f79e03db5c5563ff45ef44a3a7b3d89b688cb4e43a7d6837ae7e94a5ffb8` | `90af70da780cb841049c6f1f4e80c8ab0aa9710c9412e0ae3ffe7575959aae2a` |
| `test_catalog_assets.py` | `tests/catalog/test_catalog_assets.py` | 产品库/存储/导入/HTTP 合同；并修 import/仓库根路径或文档模块名 | `14c6ac06ee98a9ac6ecfabd3e90366191de9ad9da9721b2797e051818ba86c13` | `4ebacf348a6f67e29d8ea696df5a216bdf362e653ed080b690a922a6a3872670` |
| `test_catalog_import.py` | `tests/catalog/test_catalog_import.py` | 产品库/存储/导入/HTTP 合同；仅移动 | `ac53489d07b18446346e12872d6349c0641aa8a10659bebbceacdc1f17bfd2ba` | `4c07d9682433607d2423f876c86c8d2d810b753e8c15d4153df1352ccad9124e` |
| `test_catalog_pg.py` | `tests/catalog/test_catalog_pg.py` | 产品库/存储/导入/HTTP 合同；仅移动 | `c9e9300a24b69d04d11f9a323efeb1ea9256ff958df5d60086838711b0cf8495` | `bb30d7d495c0cf2843f56e3138b2005c0c38531be6201ffdb40c11217d6e9cb1` |
| `test_catalog_runtime.py` | `tests/catalog/test_catalog_runtime.py` | 产品库/存储/导入/HTTP 合同；仅移动 | `befbe1810884d522c947a0070952626b48d7e6cad0b0ab3fa9d43659128afedb` | `7c1c60987cc9e7773f5b97083e69b5b35efd553905565ab00e4dd80ebe3fbb7e` |
| `test_catalog_storage.py` | `tests/catalog/test_catalog_storage.py` | 产品库/存储/导入/HTTP 合同；仅移动 | `2c31424670c69a2c95a70c1d8b506713f12c4e9bfbd9b1c5702b4c70379e032a` | `927f8ed99f629f5e4d1d6039ddb337db1e632e251ff803344658607e37aee4cb` |
| `test_catalog_storage_bridge.py` | `tests/catalog/test_catalog_storage_bridge.py` | 产品库/存储/导入/HTTP 合同；仅移动 | `34473d82ad9d5c055ebef3b83c2c291c5eb0278ee3e96a4ca7da1b6ee85f2ccc` | `7ea240221c4dd6bf75a33f705044c555362f7574f0a463f99e5fd5196be5e27c` |
| `test_temu_service.py` | `tests/catalog/test_temu_service.py` | 产品库/存储/导入/HTTP 合同；仅移动 | `b67c86631d250d425cccc5072d7aac4ae90b5aa9dcd3ebcb1e4b253980c14f93` | `b67c86631d250d425cccc5072d7aac4ae90b5aa9dcd3ebcb1e4b253980c14f93` |
| `test_pg_backup_receipt.py` | `tests/pg/test_pg_backup_receipt.py` | PG 投影/迁移/回执回归；并修 import/仓库根路径或文档模块名 | `4abdb57df32cada891a12d87a93b005911bf1d0a1254df6df5ea4f3439e23620` | `c96642ac3b72e22de53a51ce1cb0274b097d2f2dc522a9622cec308d0f4b0870` |
| `test_pg_delivery_receipt.py` | `tests/pg/test_pg_delivery_receipt.py` | PG 投影/迁移/回执回归；并修 import/仓库根路径或文档模块名 | `31acf70d704423814f4393deec8914f78901afedef5122ffb60417c4e0599f75` | `cb2516c603cb9d057b897da3bec2f5316e35afd7be30e60073ce4578558169bd` |
| `test_pg_product_number.py` | `tests/pg/test_pg_product_number.py` | PG 投影/迁移/回执回归；仅移动 | `4d6b59d649fc15c14cf6fd6c45783cf765657180adf492fea255ba344ef6a6d9` | `4c8e656a5e870a45d22484cf436cfa7e485be181e02d5c7c801c6277ed8a8684` |
| `test_pg_read.py` | `tests/pg/test_pg_read.py` | PG 投影/迁移/回执回归；并修 import/仓库根路径或文档模块名 | `fab38ad22aedd6a46acee5d2da98721349e224860aee46cff2643a4431d44db9` | `6a47fb31e3e30e8e21b2dbdcd78644eb177afcc2c407e21ecfc950a8a3dd5b92` |
| `test_migration_audit.py` | `tests/pg/test_migration_audit.py` | PG 投影/迁移/回执回归；仅移动 | `1b162b1d9b174e4ef6d6cbeb60968d1e88613beb24cd8338a39b6bb213d7bc8b` | `c11c751f96842d135681b48ba14831dd3eabc912d9d388555db3c22aed012c25` |
| `test_number_snapshot.py` | `tests/pg/test_number_snapshot.py` | PG 投影/迁移/回执回归；仅移动 | `2f89b3691b5dc301242c11d90be8b36ba34070f40cfea0fe17895e18b4fd5b20` | `79f13eb63ccfe6853fdd78a8f9141519775970f68121201cad203fce5bf8517d` |
| `test_web_read.py` | `tests/web/test_web_read.py` | 只读 Web/ASGI/回环 HTTP 回归；仅移动 | `47dd30121bb5aaa1ec48957364e0321bb3285b5333cbd8adaea710c69c0a2722` | `e3b8175c3d143e069b867bdc877922391ee350b91015d55ee38e06e06cb114b6` |
| `test_frontend_redesign.py` | `tests/web/test_frontend_redesign.py` | 只读 Web/ASGI/回环 HTTP 回归；并修 import/仓库根路径或文档模块名 | `f141ffd7cbd2902b066e1cfc1666068d62c0cb5bffdae1a4c8d9e681fe2acf5d` | `dd45deaeb6bda9891d837ca25f0e53882d83c63fce67f97131ba8c845bc39f35` |
| `test_read_form.py` | `tests/web/test_read_form.py` | 只读 Web/ASGI/回环 HTTP 回归；并修 import/仓库根路径或文档模块名 | `fb359158490ef2a0cd22723482720490f25f51b97c061dc11db9c9d74df83bfc` | `e9befd606db5f20339d0e86c2a9acada92ffaeee5b5dff463db010f8f473e613` |
| `test_read_http.py` | `tests/web/test_read_http.py` | 只读 Web/ASGI/回环 HTTP 回归；仅移动 | `d3750c861f432d83726615e7afd48aa71f142d9c518f1a21b0a7dda8a25cfd00` | `19140c90278674501b2ecf9656c091943ecb4998ed65d12d547cdf94b491ba3c` |
| `test_read_bridge.py` | `tests/web/test_read_bridge.py` | 只读 Web/ASGI/回环 HTTP 回归；仅移动 | `5adb3dff2c71d6f0e8abd41cdd438fd172f8bb0d2880e589f3938be30c9838ee` | `f0e1456228e084303e6f24d7c331b1c83eacf678a50492030b54bd2dcb8b86b0` |
| `test_catalog_pg_live_harness.py` | `tests/harness/test_catalog_pg_live_harness.py` | 隔离任务与 live 工具默认拒绝执行合同；仅移动 | `284b2d3c2470a9bce1bb26b0aebaecf0f6016c0badabbe7f298afa4803a6504d` | `89481cbd175358d5b85708255ae2f0b6af9e32bd9f94e66a86e69fc5dd715e13` |
| `test_service_pg_live_harness.py` | `tests/harness/test_service_pg_live_harness.py` | 隔离任务与 live 工具默认拒绝执行合同；仅移动 | `3a15aeaea21c53e7c2cc44da372db1c6cbb558a69e82a7fbbc432ac1df29b23a` | `3a15aeaea21c53e7c2cc44da372db1c6cbb558a69e82a7fbbc432ac1df29b23a` |
| `test_pg_live_gate.py` | `tests/harness/test_pg_live_gate.py` | 隔离任务与 live 工具默认拒绝执行合同；仅移动 | `13ccd50b1fb448657503370799fdbe13debbcc287b6e5ef6dda28981b29ca49d` | `9a29f30103f4f69bff849f955fcbf0a0914075170813d278f10e39a83087f2b9` |
| `test_password_file_preflight.py` | `tests/harness/test_password_file_preflight.py` | 隔离任务与 live 工具默认拒绝执行合同；仅移动 | `b187a11c2af5983cbf4fe54d83091a548de93a18819d42b903eee72f3bf8020c` | `033219a043ee4a68bcbdf1630b310579ffaf70e930ff2696dab42eb94292df2a` |
| `test_task_pg_cluster.py` | `tests/harness/test_task_pg_cluster.py` | 隔离任务与 live 工具默认拒绝执行合同；仅移动 | `4368e86e177187c19095c106051fd5e8c66cf6b96c90aa17762a215890d8b1c6` | `4bc0d4a0e5f4b1e915db0ee5e8e7052734a3cbef2c117f151005c929792f5154` |
| `test_task_tmp_acl_plan.py` | `tests/harness/test_task_tmp_acl_plan.py` | 隔离任务与 live 工具默认拒绝执行合同；并修 import/仓库根路径或文档模块名 | `30181b1ad534485bd69eb4494f5484d176a6e7e2f19cc15ee5486489155c0f9b` | `df30e3caa46d2d80098beb9d3a588bad3f497e281e48a0bbee0237cb219b0d9f` |

## 实际检查与结果

## 测试发现、运行数与逐例对照

| 口径 | 服务依赖解释器 before → after | 系统 py3 before → after |
| --- | --- | --- |
| discovery 正常条目 | 564 → 564 | 556 → 556 |
| discovery loader errors | 6 → 6 | 9 → 9 |
| discovery 正常唯一 ID | 531 → 531 | 523 → 523 |
| runner testsRun | 570 → 570 | 565 → 565 |
| runner 结果 | errors=31 → 31；exit 1 → 1 | errors=50, skipped=54 → 相同；exit 1 → 1 |
| 结构化唯一记录 | 537 = 506 ok + 31 ERROR | 541 = 437 ok + 50 ERROR + 54 SKIP |
| 规范化逐例状态变化 | 0 | 0 |

差异说明：原 `test_continuous_delivery` 导入 `RunnerTests`，导致 discovery 原有 33 个 RunnerTests ID 重复（本次未通过改测试结构消除）；testsRun 包括重复执行及 loader placeholder。结构化字典按 ID 去重，并记录失败 subtest：服务集 pg_read 的父用例以 1 个失败 revision subtest 记录替代父成功记录；py3 另有 9 个版本 subtest 错误记录。因此 570/565 不能直接与 537/541 相减推算通过数。规范化只移除 `tests.<group>.`（包括 loader 嵌入模块名），不移除类名、方法名或 subtest 参数。

大范围回归不是全绿：错误全部在迁移前存在。服务环境主要为子进程守卫 14、pypinyin 缺失、Pillow/Jinja2 缺失及 loader errors；系统 py3 另缺 SQLAlchemy/FastAPI 等。原 skip 保留，未新增 skip。完整状态对照见本文后表；原始错误文本留在仓库外证据目录，未修业务逻辑掩盖错误。

### 目标命令（前轮已执行，本轮不重复大范围测试）

| 实际命令（服务解释器，加 `-B`） | 退出码 | 结果 |
| --- | --- | --- |
| `-m unittest tests.harness.test_service_pg_live_harness tests.catalog.test_temu_service` | 0 | 31/31 |
| `-m unittest tests.catalog.test_catalog_import` | 0 | 12/12 |
| `tools/run_isolated_tests.py tests.delivery.test_image_smoke tests.pg.test_pg_read tests.pg.test_pg_delivery_receipt tests.pg.test_pg_backup_receipt tests.harness.test_task_tmp_acl_plan` | 1 | 40；1 个旧错误 |
| `tools/run_isolated_tests.py tests.selection.test_candidate tests.selection.test_reassess tests.delivery.test_delivery_manifest tests.delivery.test_continuous_delivery tests.delivery.test_image_delivery` | 1 | 173；1 个旧错误 |
| `-m unittest tests.pg.test_pg_read.OfflineMigrationTests`（当前）/ `-m unittest test_pg_read.OfflineMigrationTests`（HEAD 导出） | 各 1 | 各 2；各 1 个相同旧错误 |

pathfixed 的旧错误为 pg_read 离线迁移；无守卫旧新均为 `NoInspectionAvailable: ... MockConnection`，均已找到 migrations/env.py，不是路径回归。crossimport 的旧错误为 continuous_delivery 的真实执行器重试 fixture（服务解释器缺 PIL）；全量逐例对照亦相同。早期报告对类级/traceback 关键词的粗分类不作为正式计数，本表以 unittest summary 和结构化唯一 ID 为准。


收口 `py -3 -B %TEMP%\xuanping-readme-20261117\finish_checks.py`：checker exit 0；12 条真实 help exit 0；Web demo help exit 1（缺 Jinja2，未通过）；缺服务配置、非法端口、缺存储配置各 exit 2（符合拒绝预期）；来源 dry-run、临时 cwd 的 check-config 和纯 configuration() 合同各 exit 0。23 个本地链接/锚点有效；.env.example 的 9 键逐项匹配；测试函数定义与 skip 文本均保留。

命令详情、配置探针参数和退出码见 commands.log；完整逐例对照和技能 checklist 见 CHECKS.md。`git diff --check HEAD` exit 0；最终 rename-aware diff 已人工自审。所有示例密钥均为源码占位/合成 fixture，没有读出真实凭据。

## 旧失败与未执行项分列

**旧失败**：双解释器的 31/50 errors 均保留且逐例 changed=0；pathfixed/crossimport 的旧错误如上；服务解释器缺 Jinja2 导致 Web demo help 不能运行。未安装新依赖去修改既有环境。

**未执行**：真实 PG/生产迁移、服务启动、Web 演示及浏览器、真实 API 查询、1688/模型/飞书/桶/图床/Temu、生图跨服务投递、付费模型、压力/容量与边界专项、pip 安装/clone、生产托管与身份接入。README 含有供获授权部署者执行的迁移片段，但本任务未执行。真实服务缺失不阻塞文档与迁移整理，不声明可生产上线。

## 源文件 SHA256（最终工作树）

41 个测试的新旧 hash 已在移动表列出；其他文档/入口依赖如下：

| source_path | sha256 |
| --- | --- |
| `README.md` | `a1da29bd579aac7af7a03aa6ec7b1808bfa0e82eef942caf629ac8cac108f3ee` |
| `docs/development.md` | `5be8b27368e0efbd13cc13534cae6d7b697f78f209cb85de487020f248c4b199` |
| `docs/catalog-service.md` | `7ff57a359230e983cd1e51ffa93690a77ff72a4b4f7d83e484ac939ba58cd390` |
| `migrations/README.md` | `33d64c92a374ba3176783e6a44ddb15bd92652126cea2677d8132f7b65219fe5` |
| `tools/run_isolated_tests.py` | `694c3a7d77ce64e23f286a98c7ab2ce1b96d73b2ee77de7ffdf03073c249f8ef` |
| `requirements-catalog-service.txt` | `2aa11d7af1aab436d0de07f4561df1e5b5e73b4e9ebd0e47492bc9c0c854910c` |
| `requirements-read-web.txt` | `ff72785becd763e5cc049a4561fd1b686f44f679f774980bdfed279a48f0696e` |
| `requirements-catalog-storage.txt` | `494651eb9d2d84333ba0c7cfae2f98f210ee1b854050f77d473ae51f40364cf4` |
| `selection_pipeline/catalog_service_runtime.py` | `99362a7556bed14f996ceddadacdbf2ddb9d8d96ade7f44aa9faf53fadd05842` |
| `selection_pipeline/config.py` | `4c5688fbbb853b70692df69fa232466d1b23d96593fe89a4b89f8efb449b0def` |
| `selection_pipeline/cli.py` | `c078a1313afe40d65899eb79039154529228391e56fd778878a4c5736651f664` |
| `selection_pipeline/web_read.py` | `c92a7352b75f726be1721c26200e53ecefadb028e612187da4d3486f0363fa2a` |
| `tools/read_web_demo.py` | `4afb9bba49be6088aed2ad3c7b87d9e317f7d0e3d8878f65a1b0d16aaaf72415` |
| `catalog-storage.r2.example.json` | `9f9d29d8eaa469c4d506c663222b4ba13e58ce8cb7a21a849499b15a1a5c4ded` |
| `catalog-storage.cos.example.json` | `d3ee8536dde50f0136cb1137da719c1891361829afd000c507dc98e6700e386d` |

## 仓库外临时证据与完整性

前段为运行测试和枚举使用了 `C:\Users\ED\xuanping-readme-20261117-work\` 与 `%TEMP%\xuanping-readme-20261117\`，包括 HEAD 的只读导出副本、ID 清单、原始日志及 helper。它们不是其他项目修改，不属于 manifest，不要求部署者访问；本轮未删除这些证据。前段 fixture runner 曾在本仓 `.test-tmp` 创建自身测试临时文件，未进行清理；不声称整个任务只写了五个 artifacts 文件。正式报告只引用安全摘要/哈希，不复制任何 env/db。

| 外部证据文件名（相对于上述 work 目录） | sha256 |
| --- | --- |
| `baseline-svc.txt` | `773268108aeb6e8c55b59854f2bd6c71c7e1b8d851fa5b7c3889aa45d03c3c59` |
| `baseline-py3.txt` | `cc4fd28010786d37fcad086d1b3a4bf63efac6dbe967e740e1e9bc40ad776473` |
| `after-svc.txt` | `bc78a088b648d7dd0a702c848cd902414ce6bff2e1094fcfa1db9942b0536bfc` |
| `after-py3.txt` | `a06f6b12ec51d0fccede75bb16dc2dfee7fd0176fa7735a2b0a553ec56c12b89` |
| `regress-before-svc.txt` | `eb012e5f18af85cf6f393e1fdc06e34381ddb60f522178fa6f1257ec4c9be4e2` |
| `regress-after-svc.txt` | `5ece39fa9ded18562eb02aed3c7bd6e06380d25209c904088f48e856d1d9847c` |
| `regress-before-py3.txt` | `b1867141e534a5d5891c151dea53e296a24c07b13066eea84ab899405870b9bd` |
| `regress-after-py3.txt` | `2fb329fbfef6af464c3425e7e5f92239f0b1eee466e03b4e077fe0ee22307689` |
| `outcome-before-svc.json` | `46ea0797e3b313f35226948791ad6112cfff568523638fcad428d06a3d2f8108` |
| `outcome-after-svc.json` | `dd4f6908759049110793ad474ef7ddc830b3cd806420ff90fb2dda94c7a223d0` |
| `outcome-before-py3.json` | `3e792f704400ff4c975d6a9db6cf8cea9d7efeaba4acb0a1fe2d9608a029f6eb` |
| `outcome-after-py3.json` | `d87060eb3291c80f57d918d3e531554c3ba0d8d2dbd2dfabe53e77636b56a042` |
| `compare-json-svc.txt` | `406fe2d70f2e806e52cf654081a7707de874c4974ecc77d38f50fd0b50e8ab02` |
| `compare-json-py3.txt` | `99e4be591d3d297e1d5606181ecf96b4216c423f2b7aab162955c04140f0f0fb` |
| `final-check-results.json` | `44e4ee3379261ca271b6232cee3c93966abe32b52fd50fc387c4b213f58dae73` |

SYNC-MANIFEST.json 仅列本目录 PLAN.md / REPORT.md / CHECKS.md / commands.log 四项 source_path+sha256，不列源码、env、数据库、凭据或 manifest 自身。四项哈希生成后再验证；报告不会自嵌自身 hash。

## README 技能质量与硬对照清单

- [x] 3 秒：首屏说明选品、来源与 HTTP 生成记录；明确源码应用。
- [x] Copy-paste 静态核对：依赖文件、模块、参数、PowerShell here-string 和变量作用域正确；另一终端需重设 batchId。
- [x] Solo：提供无网络 dry-run 首次成功；API 路径明确需要 owner 基线/凭据/迁移授权，不承诺零配置上线。
- [x] Scan：七个部署段落顺序符合要求；不含 venv 创建/激活、虚构 Docker/systemd/launcher。
- [x] Accuracy / public surface：以真实 `python -m` 入口为主；内部迁移 import 明确为维护片段，不冒充发布包 API。
- [x] Configuration parity：.env.example 的 9 个键及值一致；额外筛选键标为可选功能补充，指向 config.py/handlers.py；服务 JSON 与 docs/catalog-service.md 相同。
- [x] Distribution / freshness：无发布包、CI 或生产上线暗示；环境版本与依赖要求分别呈现。
- [x] Links / assets：4 份相关 Markdown 共 23 个本地链接及显式锚点有效，无忽略产物链接。
- [x] Evidence / scope：历史验收分流；不把合成测试、skip、缺依赖或旧错误当真实联调。
- [x] Hard compare：README 对照 3 份 requirements、CLI parser、样例 JSON、.env.example 和实际引用文档。
- [ ] 尚未真实执行：pip 安装、授权迁移、服务启动、Web 页面、真实 GET 和外部流水线（本任务有意不执行）。

## 后续建议（不在本任务执行）
1. 依赖齐备的获批隔离环境维护离线 CI，并单列子进程保护不兼容项。
2. 先设计生产 Web 认证/repository 工厂，再补正式 Web 运维入口。
3. owner 审查数据库 baseline runbook，明确备份、权限与回滚责任。
4. 真实跨服务投递及供应商验收分别留证，更新支持矩阵而非复用合成截图。

