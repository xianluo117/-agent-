# Jinja2 定向复测 — 2026-11-18

## 结论

**离线测试失败；真实联调未执行。原 Jinja2 错误尚未消除。**

本次为 B-PC `DESKTOP-1PEVDUF` 选品程序执行检查，B 档 `newapi/gpt-6.1-sol`。仅执行定向只读验证；没有开发、依赖安装、Git 写入、数据库/生产/供应商调用，也没有启动监听或持久服务。没有重跑全量、并发、容量或边界专项。

- 工作目录：`D:\Code\xuanping`
- 实测时间：`2026-11-18T00:27:16.728437+08:00`
- reviewed_commit：`ab99a746082e8aecc49f37f3520c8d42ef85751e`（只读 `git --no-optional-locks rev-parse HEAD`，exit 0）。这是提交锚点，不声称工作树等于干净 HEAD。
- 已先读取旧 `attempt-01/REPORT.md` 与 `commands.log`；旧日志第 108 行明确记录本次复测的原解释器、绝对脚本路径及参数；旧报告第 156/162 行记录此前缺 Jinja2。

## 原解释器与 Jinja2 探针

原环境实测 `sys.executable`：

```text
D:\Code\xuanping\.service-pg-20261117-venv\Scripts\python.exe
```

该解释器执行 `import jinja2` **exit 1**，报 `ModuleNotFoundError: No module named 'jinja2'`。因此原环境 Jinja2 **版本和模块位置不可获取（未能导入）**，不能填入系统环境的值冒充。

探针 Python 内容（通过 subprocess 的 argv 原样传给 `-B -c`，避免 PowerShell 引号转换）：

```python
import sys; print('sys.executable=' + sys.executable, flush=True); import jinja2; print('Jinja2.version=' + jinja2.__version__); print('Jinja2.module=' + jinja2.__file__)
```

## 原 help-web-demo 命令复测

PowerShell，cwd 为上述工作目录；与旧日志相同解释器和 argv：

```powershell
& 'D:\Code\xuanping\.service-pg-20261117-venv\Scripts\python.exe' -B 'D:\Code\xuanping\tools\read_web_demo.py' --help
```

- **actual exit：1（失败）**。
- stdout：空。
- stderr：`tools\read_web_demo.py:19` 导入 `selection_pipeline.web_read`，随后 `selection_pipeline\web_read.py:21` 导入 Jinja2 时产生 `ModuleNotFoundError: No module named 'jinja2'`。
- 完整 traceback、argv 与分列 stdout/stderr 保存在 `commands.log`。
- `--help` 在导入阶段终止，没有进入创建服务器的流程。

## 最小离线项目模板渲染（单列）

优先复用已有离线 fixture/test，读取并核对 `tests/web/test_web_read.py` 的 Repository、setUp、ASGI 内存调用与目标用例，以及 `web_read.py` 的真实 Jinja2 加载路径。只选择一个与 HTML 渲染相关的测试方法：

```powershell
& 'D:\Code\xuanping\.service-pg-20261117-venv\Scripts\python.exe' -B -m unittest -v tests.web.test_web_read.WebReadTests.test_html_escapes_and_security_headers
```

- **actual exit：1（失败）**，`FAILED (errors=1)`。
- stdout：空；stderr 为完整 unittest 导入错误，见 `commands.log`。
- 模块导入因同一 `ModuleNotFoundError` 失败；unittest 的 `Ran 1 test` 是 loader 错误占位，**目标方法没有运行，实际模板未渲染，不能写离线测试通过**。
- 该方法原本使用纯内存 Repository 和 ASGI harness 请求列表、详情、进度 HTML，验证 HTML 转义与响应头；不使用数据库、不打开网络端口。没有运行同模块的其他专项。

## 系统 py -3 只读对比（不替代原环境结果）

仅执行相同导入探针，**exit 0**：

| 项目 | 实测值 |
| --- | --- |
| sys.executable | `C:\Users\ED\AppData\Local\Programs\Python\Python312\python.exe` |
| Jinja2 版本 | `3.1.6` |
| Jinja2 模块 | `C:\Users\ED\AppData\Local\Programs\Python\Python312\Lib\site-packages\jinja2\__init__.py` |

系统解释器能看到 Jinja2，原项目虚拟环境看不到，符合“手动安装可能装进系统环境，而非上次失败环境”的情况。没有读取用户手工安装命令，不能断言其确切安装过程；但两边当前依赖可见性差异已由实测确认。没有安装或修改任何环境，也没有用系统 Python 的导入成功替代原应用/渲染验证。

## 证据与范围

- 本次只写独立目录内 `REPORT.md`、`commands.log`、`SYNC-MANIFEST.json`；业务源码、测试、README 和旧报告均未修改。
- 所有 Python 使用 `-B`；没有创建持久 helper；验证子进程同步结束，无后台任务。
- 预备包装命令曾有参数校验拒绝及 PowerShell `-c` 引号导致的 SyntaxError；均未执行验证用例，已在日志注明，随后 stdin wrapper 的各子进程退出码才是正式结果。
- `SYNC-MANIFEST.json` 仅列本次 REPORT.md 与 commands.log 的绝对 `source_path` 和 SHA256，并记录上述 reviewed_commit；不列 manifest 自身、源码、env、db 或秘密。
- **真实联调未执行**，不声明 Web 演示、数据库、外部服务或生产可用。
