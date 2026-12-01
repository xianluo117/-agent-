# 已确认范围补充：供根审阅的最小设计（未实现、未执行）

任务 pg-channel-20261116。用户最新确认“确认，但是图片可以不考虑转移”，取代原REPORT的路径/图片范围待确认项；旧REPORT/manifest不改。
已确认DB：`/www/wwwroot/temuproductanlay/data/database/temu-analytics.sqlite`；非图片附件/imports范围在项目data内，不再询问相同路径或图片容量。
**排除外部图片文件字节传输，不删除或改写DB任何图片引用、image_assets行、备注图、手工库存配置/关联。** 不为排图而清表、重标synthetic或过滤完整DB备份中的字段。
默认DB-only快照/交付以保留数据库中的手工库存关系；imports、labels、tasks等非图片文件仅在现有B项目契约证明恢复必需时列精确清单、另批传输，不扫描整个data/browser/security。不保证DB-only恢复所有外部附件功能。
用户“已停写”仍是USER_REPORTED，未技术证明全部writer/WAL稳定；本轮只写此文档，catalog无匹配技能，无C/auth/agent/DB/env/生产操作。

## 最小固定操作设计／命令门（仅根审阅，不是现有可执行命令）
现有wrapper仅identity/probe/inventory-discovery；固定9候选metadata没有精确WAL/SHM、free-space或传输能力。不重跑discovery，不通过强制wrapper塞shell/stdin。
| 拟议固定操作（无调用者路径参数） | 精确范围／权限 | 预期JSON／停止条件 |
|---|---|---|
| `db-source-preflight`（未实现） | 上述main及同名`-wal`、`-shm`仅no-follow metadata；祖先/文件身份前后核验，无DB打开/文件内容读取 | `files:[{role:MAIN/WAL/SHM,present,type,bytes,dev,inode,mtimeNs}]`、`status`、时间窗；缺main、链接、权限或漂移即STOP；缺侧文件明确ABSENT |
| 同一次`db-source-preflight` | 已确认存在的`/www/wwwroot/temuproductanlay/data/database`目录所处文件系统，仅metadata/statvfs | `sourceFilesystem:{freeBytes,availableBytes,freeInodes,availableInodes,quota:UNKNOWN}`；不能获得则UNKNOWN，不判容量足够 |
| B本地目标空间检查（待目标确定） | 用户选B路径后固定到其实际卷；或提出项目下专用备份目录供批准，本轮不创建 | `targetVolume:{availableBytes,inodes:UNKNOWN_OR_SUPPORTED,quota:UNKNOWN}`；精确目标/布局未定前不执行 |
| 后续一致快照创建、传输、work COPY | 源导出/目标写入/传输分别审批，绝非以上只读操作的附带权限 | 闭合产物清单、两端逐文件SHA256/bytes/集合一致；不一致、半成品、空间不足STOP |

源导出目的目录尚未选择，**不得stat猜测目录或把database目录当导出位置批准**。上述sourceFilesystem只用于源盘规划；实际导出目的地另批并核验其自身文件系统/配额，即使与源盘不同也分别预算。
初次只测main+现存WAL/SHM及两个目标盘预算，不图片扫描。预算按原REPORT公式去掉图片bytes；main旧报2,448,166,912 bytes不是完整备份总量，侧文件/暂存/原件/工作COPY/未来PG空间分别实测计入，不假设压缩比。

## 执行路线与一致性
根先审批此固定只读scope与实现/输出上限，后续才审实现；若采用新命名operation，未获批准并实现前不得向当前wrapper发送它。当前无现成可运行新命令，本单不新增账户/复杂通道事务。
后续沿用已接受的**B用户交互入口**，一次执行已审固定allowlist操作；Harness Agent拒绝保持不重试。也可由用户通过既有运维权限自行管理已批准快照/传输；**不让A root代做业务读取**，不新增sudo/chmod授权。
拿不到更强停写证明时，用户确认＋metadata稳定检查也不是绝对一致性证明：优先另批SQLite Backup API生成事务一致新快照；这会读取源DB并写目标，不能夹带在metadata权限里。图片字节不在此快照附加范围，DB图片引用全部保留。
若选择冷拷，必须在所有DB writer及所需非图片附件保持稳定的窗口保留main＋当时存在的WAL/SHM；不得只拷main，不手删侧文件/手动checkpoint。原始WAL始终保留在原件保管范围，不因生成自包含快照就清理源侧；无法证明稳定则STOP另审，不静默切换方式。
原件与work COPY分开，两端比较闭合备份产物而非后续live文件；COPY只读integrity/FK及库存/采购/未发货/扣减关系核对另批。unknown不冒充unbound，T0不重复扣减，32MiB synthetic门不放宽。

下一授权只需：根审上述固定metadata/free-space设计；选定并批准源导出目的地、B接收/原件/工作COPY布局；明确快照与传输审批。**不再请求DB路径或图片容量确认。** 本轮未实现、未安装、未连接、未备份/传输/验证运行时；无后台任务。STOP。
