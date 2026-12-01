# NOT_RUNTIME_ACCEPTED — attempt09 已登记DSH入口补充

Session: session-a9582a73-9242-46a8-8bba-4121b36221c4
cwd: D:\Code\temuproductanlay-pg-foundation-20261115
本补充不改旧feasibility报告、不改38源码、不运行测试或查进程。

## 纠正与已验证锚点
用户已登记且确认本session实际启动入口：C:\Users\ED\AppData\Roaming\npm\dsh.cmd。此前Get-Command为空只表示当时命令解析未命中，不能推出没有可用入口；旧报告“需操作者提供入口”现已满足，不再作为阻塞。

读取该cmd前核大小342字节，读取17行。第17行明确调用相对锚点node_modules\@deepseek-ai\dsh\lib\bin.js；第10–15行选择同目录node.exe或PATH中的node。由此得到实际package锚点：C:\Users\ED\AppData\Roaming\npm\node_modules\@deepseek-ai\dsh。
package.json大小8329字节，仅读1–20行：第2行name=@deepseek-ai/dsh，第4行version=0.2.2-rc.1，第14–15行bin.dsh=lib/bin.js。不是猜测安装目录。

## 文档和help结果（有界）
- 指定锚点docs/user/index.md不存在；对docs的限定glob也报告目录不存在。因此没有该目录下headless/permission文档路径行号可引用。
- 包根README.md大小7284字节，只读取1–20行。第11行文档支持 `dsh <name>` / `dsh --profile <name>` 启动profile；第14行列 `dsh --profile headless "job"` 为新持久会话入口；第20行说明调用目录默认作为workspace root，列出的内建profiles首次使用自动初始化。**workspace root不是file permission mode**，profile名称也不是permission preset名称。
- README第12行的--from-default-profile属于替换/初始化profile操作，本轮不执行、不推荐用于绕过限制。
- 一次README basename glob意外递归枚举了依赖README路径（未读取其内容）；立即收窄到包根README明确路径，没有进一步遍历依赖或读取配置。
- 仅执行用户允许的已登记绝对入口 `headless --help` 一次，exit1，无帮助选项输出。实际调用进入prepareProfile/composeProfile，在用户headless profile配置文件写入时发生EPERM，被workspace-write沙箱拒绝。没有读取该文件内容，没有重试或提权，没有进入新任务会话。本补充不把该命令宣称为纯只读成功；该版本启动链在帮助前即可能准备profile，未来不应在严格只读盘点中重复此命令。

## 精确可确认与未知
已确认：入口、包name/version、README描述的--profile选择及headless新会话语法、默认workspace root与首次profile初始化。这里只列文档事实，不执行启动/初始化。
未知：--permission-mode是否合法及取值；permissionPresets结构与合法preset名称；default preset如何选择；workspace-write默认机制；resume会话继承权限/配置的规则；本session具体preset。当前有效workspace-write是此前运行时事实，不是README推导。不能把headless/sdk等profile名称当preset，不猜danger-full-access是preset。

## 后续最小条件与授权澄清
入口不再需要用户提供。剩余文档缺口应通过该版本对应的正式权限/headless文档或操作者提供的非秘密帮助/选项摘要补足；不读取用户profile配置、不扩权限、不改策略、不重试PG/fork/symlink。可建议提供有效隔离测试环境，但本轮没有配置变更。
旧feasibility中“下一步需明确授权”只描述当轮仅报告、不编码/不测试的操作边界，不表示用户整体开发授权失效。常规开发验收不需要反复索要已有授权；应在既有授权与每轮最新限制内执行。

38封存源码核验无差异，配套JSON记录末次逐文件hash与报告hash/字节。旧报告保留，只有此补充报告与元数据新增。未访问生产、提交/合并/部署；运行验收仍NOT_RUNTIME_ACCEPTED。
