# 测试证据：独立adapter/runtime（未接worker）

基线503c8a83291e17f969bbea8b83df89f5440cbf23；未提交实现内容集SHA256：
`d823703fe3b9eb601db3e8b3ff83880411c1fa8f2423bc43b849bb0afde53e7d`。

## 实际结果

| 阶段 | 实际范围 | 结果 |
|---|---|---|
| 首轮新增 | test_runtime_config.py / test_model_adapter.py | 8+12=20通过；0失败/错误；0.007s+0.077s；两个进程exit0 |
| 既有定向 | test_pg_business.py / test_host_transport.py / test_contracts.py | 18通过，0.442s，exit0；无DB |
| 最终版本统一重跑 | 上述五个模块 | **38通过，0失败，0错误，0跳过，0.754s，exit0** |

最终重跑在runtime_config._error添加`from None`后执行；SOURCE-HASHES绑定最终文件。旧失败没有删除或修改，本轮实际没有测试失败。首轮PowerShell对unittest stderr打印NativeCommandError包装，但测试本身OK且进程exit0；原始记录保留，最终runner改为stream=sys.stdout避免误读。Tee初次保存UTF16日志导致read报binary，随后仅对授权commands.log执行经过roundtrip验证的UTF16→UTF8，不丢原输出。

## 新增功能覆盖（20项，不是20条真实供应商调用）

- runtime 8项：normal显式配置；缺配置可读失败无fake；offline不能创建真实adapter；仅legacy/gemini selector；自有非loopback HTTPS及limits；HTTP必须server origin allowlist；配置异常/representation不回显key；基本数值配置。
- adapter 12项：legacy有序真实data URL bytes、prompt/model/Bearer/确切固定参数；Gemini有序text+inlineData及responseFormat.image而非imageConfig；单图结果原bytes/MIME/hash/IDs；base64优先且不GET附带URL；URL下载有界且不带模型key；JPEG原bytes不转换；未知提交/解析/下载失败无自动重POST；默认无代理/redirect；拒绝redirect/未授权下载origin；legacy明确401脱敏；不支持seed且本地不发HTTP；响应bytes上限与MIME一致性。

新测试图片均Pillow合成32×48（大于8×8），spec红/parent蓝/output绿，可比对不同原始bytes顺序与hash；JPEG场景保留JPEG原字节。没有调用旧FakeGeneration/FakeImageHost来代替正常adapter。唯一注入点为最外层urllib opener/response（含工厂正常runtime测试），未mock generate/_body/解析/下载为成功。

## 实际命令

首轮：

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p test_runtime_config.py -v
.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p test_model_adapter.py -v
```

最终runner由PowerShell here-string送入同一项目Python `-B -X utf8 -`：

```python
import os, sys, unittest
from unittest.mock import patch
patterns = ('test_runtime_config.py', 'test_model_adapter.py',
            'test_pg_business.py', 'test_host_transport.py', 'test_contracts.py')
with patch.dict(os.environ, {}, clear=True), patch('socket.create_connection', side_effect=AssertionError('NETWORK_FORBIDDEN')):
    suite = unittest.TestSuite()
    for pattern in patterns:
        suite.addTests(unittest.TestLoader().discover('tests', pattern=pattern))
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
```

新增adapter测试另外阻断urllib.request.OpenerDirector.open；生产默认opener有ProxyHandler({})和NoRedirect，测试注入自己的响应，真实业务模块照常运行。既有PG-business只是prepare/execute纯业务测试，不启动FastAPI lifespan，不连接PG；验证时产生临时验证目录内容后自动清理，不是数据库写入。其历史fake输出不能充当本轮normal worker接线证据。

## 明确未验证

没有全量discover、test_pg_api/并发测试/历史runner、DB、服务启动/迁移、网络/真实供应商/图床/付费调用、部署或边界专项。本轮没有worker/schema/Web/图床真实接线，**38通过仅证明新独立模块功能与既有核心隔离回归，不证明用户完整业务目标已完成**。

真实供应商现行模型/参数接受度、图片质量/费用、公共URL现实可达以及跨机双服务PG联调未执行。后续继续用外层transport mock验证实际业务接线，凭据缺失不阻塞。
