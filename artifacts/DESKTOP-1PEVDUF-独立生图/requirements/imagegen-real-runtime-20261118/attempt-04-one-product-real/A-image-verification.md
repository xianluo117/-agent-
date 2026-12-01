# A端公开原图独立复核

- 日期：2026-11-18（Asia/Shanghai）。
- 来源：本轮已授权唯一真实商品803185127170；任务8fa86cc8-fc5f-49dd-a76d-ec653209c5ce。
- 操作：A端仅对B已发布的三个图床公开original URL执行GET；未调用模型、图床登录或上传接口。下载到本目录images后Get-FileHash SHA256与B报告逐项一致，三个read_image已实际查看。
- 图片均1086×1448 PNG。目视分别为蓝白条纹长袖衬衫正面、侧面、背面，白底。仅证实内容及视角，未据此判定完整商品保真、视觉质量商业验收或选品合格。

| 槽位 | 字节数 | SHA256 | 本地原图 |
|---|---:|---|---|
| 1 | 1413271 | 5c744f07f416e61341de85ab84f56fff4eb8d8ae0e084db1e23f993391f62ec8 | [slot-1.png](images/slot-1.png) |
| 2 | 1261002 | c9db18ce06f42aeb56499b1a5394beb3a08ba7f21d66691edb0c114fb14f9e8a | [slot-2.png](images/slot-2.png) |
| 3 | 1378100 | 85d82e59a4bd78f39d275f33e1a95c7f4a0c52c3426db29640471e1a89ef881d | [slot-3.png](images/slot-3.png) |

公开原图路径前缀：https://qiyeimage.xiaoc-ai.com/api/public/images/excel/803185127170/

各路径后缀依次：
1. 95b7256b1e13097c8763eb919a72c662cbfa12e09454e5956c79db595679599f/original
2. 33325b65dbd059521437faecf24c3a2c6e0cfb91bcfa2c58eff43cdd2554b5d1/original
3. 18cdca2b29acfbdf59ad590e59668c20940741e889e022f5bf49046e03f76d61/original

执行记录：A端job pwsh-9829d62a1b534842 completed exit0，三项hash一致。此记录不属于B原始报告镜像，不会反向同步覆盖B文件。

最终全链技术状态已验收：选品原会话恢复同63236/PG63211后，同一结果ACK201、outbox delivered，选品GET200及PG六表各1，六资产逐项与HTTP/PG/生图匹配，完整payload摘要重建相同。A另已核验选品恢复13/13与生图8/8报告SHA256并回读证据；并非仅用本图片复核替代全链验收。图搜令牌过期与业务exclude仍保留，不宣称商业质量/生产验收。
