# PLAN — deployer-readme-cleanup-20261117 / catalog-deployer-doc / attempt-01

执行沿革：前段 C 档 `newapi-claude/公司-claude-opus-5-5` 完成测试迁移与回归；因 429 model_cooldown 中断。用户随后明确授权同 session 切换 B 档 `newapi/gpt-6.1-sol` 收口，取代此前“不交 GPT”的限制；不回切 C。

收口计划（检查现有 Git/产物后、README 编辑前补记）：保留全部现有修改与已完成回归；完成七段部署 README 和 docs/development.md；仅追加必要的链接、help、配置入口检查；审查最终 diff 并生成报告和四文件 SHA256 manifest。不重复大范围测试，不安装依赖、不接真实服务。`project-fast-git-sync` 技能缺失，相关核对与 manifest 手工完成。

## 现状（编辑前核实）
- Git：`main...origin/main`，HEAD `ab99a74`；仅既有未跟踪 plan 文件 5 项（不碰）。无 stash、无 CI 配置、无 pytest/pyproject/conftest。
- 根目录 41 个 `test_*.py`（均已跟踪），unittest 风格；互相 import（`from test_web_read import ...` 等），3 处用 `Path(__file__).parent` 定位 `migrations/`、`alembic.ini`、`.env`，1 处依赖 cwd 读 `tools/harden_task_tmp.ps1`。
- 引用：`tools/run_isolated_tests.py` 用 `discover(ROOT)`；README、`docs/catalog-service.md`、`migrations/README.md` 用模块名 `test_xxx`。plan/ 下历史计划只作历史记录，不改。
- pytest 不在任何解释器内；基线用 unittest discovery。

## 步骤
1. 记录基线 discovery：`.service-pg-20261117-venv`（服务依赖齐）与 `py -3`（系统）各一次，保存测试 ID 清单。
2. 分类迁移（`git mv`，不删）：
   - `tests/selection/` 筛选、恢复、飞书、编号、备份
   - `tests/delivery/` autoexcel、生图、交付
   - `tests/catalog/` 产品库导入/PG/运行时/存储/HTTP 服务/Temu
   - `tests/pg/` PG 只读投影、编号、回执、迁移审计
   - `tests/web/` 只读 Web/ASGI/回环 HTTP
   - `tests/harness/` live 工具守卫与 task 工具静态合同
   - 每级加空 `__init__.py`，跨测试 import 改为 `tests.<group>.test_x`；`__file__` 路径改为仓库根；cwd 依赖改为根相对。
3. 删除判定：只删明显临时/重复；若无则不删，报告说明理由。
4. 更新引用：`run_isolated_tests.py`（已改为 discover tests，top_level_dir=仓库根）、`docs/catalog-service.md`、`migrations/README.md`。
5. 重写 README（中文、面向部署者），开发/测试内容移到 `docs/development.md`；不写 venv 创建/激活、Docker、systemd。
6. 迁移后 discovery 对比（短 ID 集合一致）+ 等价离线回归（同解释器、同测试集，基线与迁移后各跑一次比较）。
7. 文档链接检查、真实 `--help` 与配置入口检查（不启动服务、不连 PG、不迁移）。
8. 产出 REPORT/CHECKS/commands.log/SYNC-MANIFEST.json；自审 diff。不 commit/push。


## 已执行归档与收口结果

- 41 个测试均分类移动；无删除：没有足够证据认定临时/重复测试。删除测试不是消除旧错误的手段。
- 7 个空包标记保证 unittest 递归与限定名导入。`harness` 避免遮蔽顶层 `tools` namespace package。
- 11 处跨测试 import、6 处仓库根路径和 1 处测试 docstring 更新；不改业务代码、断言或 skip。
- README 按七段部署顺序；开发/测试/历史验收内容分流到 docs/development.md。Web 仅有注入工厂与合成演示，不虚构生产入口。
- 保留双解释器既有大范围回归，结构化逐例对照 changed=0；只补 bounded help、配置与链接检查。
- 产物目录由 .gitignore 忽略，不强制 add；未 commit/push/部署/迁移生产库。

## 逐文件移动清单（执行后归档）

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
