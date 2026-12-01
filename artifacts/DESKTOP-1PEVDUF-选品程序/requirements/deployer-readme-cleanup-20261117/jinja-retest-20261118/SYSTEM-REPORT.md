# 系统 py -3 定向复测 — 2026-11-18

## 结论

**系统环境真实 help 通过；最小离线项目模板测试通过；真实联调未执行。**

用户安装 Jinja2 后，系统 `py -3` 已能运行本次指定的帮助命令和离线模板用例。此结论仅限这两项，不代表服务器运行、数据库、外部服务或生产联调通过。原独立测试 venv 缺 Jinja2 的失败结论保留，不被系统环境结果覆盖。

- 执行身份：B-PC `DESKTOP-1PEVDUF`；B 档 `newapi/gpt-6.1-sol`。
- cwd：`D:\Code\xuanping`
- 时间：`2026-11-18T00:32:48.877335+08:00`
- reviewed_commit：`ab99a746082e8aecc49f37f3520c8d42ef85751e`，沿用紧邻前轮只读 HEAD 核验；此次不额外重跑其他检查，也不声称工作树干净。
- 系统解释器：`C:\Users\ED\AppData\Local\Programs\Python\Python312\python.exe`。
- Jinja2：`3.1.6`；模块位置：`C:\Users\ED\AppData\Local\Programs\Python\Python312\Lib\site-packages\jinja2\__init__.py`。
- 解释器及 Jinja2 身份取自前轮已确认探针，本轮仅执行用户指定的两条验证命令。

## 本次系统环境实测

### 1. 真实帮助命令：通过

```powershell
py -3 -B tools/read_web_demo.py --help
```

- 实际退出码：**0**。
- stdout：正常输出 `usage: read_web_demo.py [-h] [--port PORT]`、合成 HTTP harness 说明及帮助选项。
- stderr：空。
- 这是实际执行脚本的帮助结果，不是仅导入 Jinja2。`--help` 正常退出，没有启动服务器。

### 2. 最小离线项目模板用例：通过

```powershell
py -3 -B -m unittest -v tests.web.test_web_read.WebReadTests.test_html_escapes_and_security_headers
```

- 实际退出码：**0**。
- stdout：空。
- stderr：目标用例 `... ok`，`Ran 1 test in 0.206s`，`OK`。
- 实际运行了一个用例，使用既有内存 Repository / ASGI harness，渲染项目列表、详情、进度 HTML，验证转义和安全响应头；没有打开监听端口或连接数据库。
- 没有运行同模块其他用例、全量、并发、容量或边界专项。

完整 argv、stdout、stderr 和子进程退出码见 `system-commands.log`。

## 与原独立测试 venv 分列

| 环境 | help-web-demo | 同一离线模板用例 | Jinja2 状态 |
| --- | --- | --- | --- |
| 系统 `py -3`（本次实测） | **通过，exit 0** | **通过，1 test，exit 0** | 3.1.6 可导入；本次未再报缺包 |
| `.service-pg-20261117-venv\Scripts\python.exe`（前轮实测，本轮未重跑） | 失败，exit 1 | 导入失败，exit 1；未实际渲染 | `ModuleNotFoundError: No module named 'jinja2'` |

因此：**系统环境中的原 Jinja2 导入障碍在这两条路径上已消除；原 venv 的错误尚未消除。** 没有安装或补装任何包，没有修改任一 Python 环境。

## 范围与证据

- 未修改源码、测试、README、环境或数据库，未安装依赖，未做 Git 写入，未启动服务器或调用外部服务。
- 本轮只新增同目录 `SYSTEM-REPORT.md`、`system-commands.log`、`SYSTEM-MANIFEST.json`；不覆盖原 REPORT.md、commands.log 或 SYNC-MANIFEST.json。
- SYSTEM-MANIFEST.json 仅包含本次 SYSTEM-REPORT.md 和 system-commands.log 两项绝对 source_path / SHA256，以及 reviewed_commit；无源码、env、db、秘密或 manifest 自身。
- **离线测试通过；真实联调未执行。** 不外推为应用整体可生产运行。
