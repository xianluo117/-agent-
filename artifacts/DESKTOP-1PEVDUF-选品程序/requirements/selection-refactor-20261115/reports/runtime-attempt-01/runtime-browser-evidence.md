# BrowserSkill 实际操作证据摘要（不包含Cookie/Token）

会话 hpvl；tab 848160624；本机 http://127.0.0.1:18765。以下为实际工具观察整理，不是unit test结果，也不是截图。

|操作|真实观察|工具观察标识|
|---|---|---|
|匿名导航 /products|authentication required|82791d2d-e063-4d1f-8742-34782e761b00|
|临时 exporter 登录后 /products|30 authorized products. Page 1；六列；脚本文本作为文本显示|2b478728-f1d6-4482-a82b-5a9212ec1124|
|填写 category=shirts、batch_id=demo-batch、page_size=2 点击Filter|15 authorized products. Page 1；ID10、12|3dd8d260-c52f-405d-99e4-d8615d6e2aaf|
|点击Next|15 authorized products. Page 2；ID14、16|db69bb9a-4c8a-444c-aa88-5a13bf273bf5|
|点击商品14|shirts / generation1 / id14 / succeeded / Synthetic14 / UTC时间|30788ae7-646c-42b2-8ddd-bbae6c1054a3|
|返回后点击Batch progress|frozen_batch_generations_v1；Products30/tasks30；unknown1 succeeded29|aeba6bef-e93b-416e-82db-46e7cfe7db14|
|返回后点击Create bounded CSV export|**origin denied**，未创建可下载链接|124e4137-16b9-4398-bbc6-f86fe4ecc906|
|导航/products?page_size=101|invalid query|47b8f1a8-ea10-4fec-9b7a-8f73fef9c768|
|临时viewer登录|仅id列；无导出按钮|de228626-7c20-41a6-a5ba-d5ddeab8312b|
|viewer填写category=shirts点击Filter|field access denied|06a89e8d-9fd9-499f-b3cd-b69586cac223|

浏览器工具 session stop 已成功。未读取/输出浏览器Cookie、CSRF Token或其他凭据。登录由仅本次合成包装器在服务端生成随机会话，HttpOnly Cookie，地址中不含凭据。没有为导出伪造浏览器Origin或绕过拒绝。

导出故障原因未抓取网络header确证：代码使用 Referrer-Policy:no-referrer，且POST严格校验Origin，二者与浏览器行为的交互为待查假设，不作为已证实根因。
