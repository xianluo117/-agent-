# attempt14 Linux 执行链修订说明

此文件明确取代历史 attempt14-linux-readonly-plan.md 第20–21行的“A中转业务读取”建议，原始B报告保留hash以供追溯。独立review02也已将该建议标为 NOT_APPROVED_EXCLUDED。

## 允许继续准备的两条链

1. **B-PC Harness → C-linux 原生SSH**：B使用自己的独立身份。若B无既有可用身份，需要先提出专用公钥、目标最小只读账号/权限和host-key信任建立的具体变更方案，由用户确认后实施；不复制A私钥、不转发A agent，不自动更改authorized_keys或账号。
2. **C-linux本地执行Agent**：用户提供已安装Harness的绝对入口并确认使用；若尚无安装，需要另行确认具体安装和运行方案。`command -v dsh`无输出只说明当前PATH未解析，不代表没有安装，也不授权搜索所有目录或安装。

A维持“登记、连接、最小身份/Harness探针、派发和脱敏证据镜像”的职责，不代替执行Agent读取生产业务项目或数据库。

## 已有事实与最小下一步

- A原生公钥SSH已验证：root@94.249.174.107:2243，hostname kvm17711。
- 已由用户确认并接受的ED25519指纹：SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0。该历史身份事实应交由执行端按严格信任流程核对，不再索取密码或密钥正文。
- 用户给定项目根：/www/wwwroot/temuproductanlay，尚未由业务执行Agent核实。
- C端无已启动Harness会话，无生产业务读取/导出/停服/配置或数据库变更。
- 下一步由用户选择并确认上述一条执行链所需的具体身份或Harness准备；之后才安排执行Agent只读核实真实数据库和DATA_DIR、附件路径并形成一致性备份清单。

本说明不变更已确认的业务需求，也不把连接链准备误记为备份或迁移已完成。
