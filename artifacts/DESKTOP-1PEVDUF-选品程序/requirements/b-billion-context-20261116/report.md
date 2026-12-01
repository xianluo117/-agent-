# billion-context profile 操作报告

## 范围与安全边界

- 工作区：`C:\Users\ED\.dsh`
- 仅操作 profile：`C:\Users\ED\.dsh\profiles\web`、`C:\Users\ED\.dsh\profiles\headless`
- 未读取或写入 `D:\Code\xuanping`。
- 未读取凭据文件；未重启现有 Web 服务；未提交或推送；未使用 GitHub checkout。

## 环境版本

- DSH：`0.2.2-rc.1`
- Node：`v26.13.1`
- npm：`11.20.0`

## 已执行命令与结果

1. `C:\Users\ED\AppData\Roaming\npm\dsh.cmd --version`：成功，`0.2.2-rc.1`。
2. `node --version`：成功，`v26.13.1`。
3. `C:\Program Files\nodejs\npm.cmd --version`：成功，`11.20.0`。
4. 创建备份目录：
   `C:\Users\ED\.dsh\artifacts\b-billion-context-20261116`
5. 备份 web/headless 各自的以下文件：`package.json`、`pnpm-lock.yaml`、`pnpm-workspace.yaml`、`cordis.patch.yml`。
6. npm registry 查询尝试：
   `npm view billion-context version --registry=https://registry.npmjs.org/`
   - 第一次使用默认 npm cache 时因沙箱对 `C:\Users\ED\AppData\Local\npm-cache` 的写入限制失败（`EPERM`）。
   - 第二次改用 artifacts 内缓存后运行超过 120 秒仍未完成，已按要求停止；未获得包版本，未继续网络重试。
7. 未执行安装命令（因此没有对 profile 进行安装变更）：
   - `dsh.cmd plugin --profile web add billion-context`
   - `dsh.cmd plugin --profile headless add billion-context`

## 变更检查

已对四类指定文件逐一计算 SHA-256，并与备份比较：

- web：`package.json`、`pnpm-lock.yaml`、`pnpm-workspace.yaml`、`cordis.patch.yml` 均未变化。
- headless：`package.json`、`pnpm-lock.yaml`、`pnpm-workspace.yaml`、`cordis.patch.yml` 均未变化。
- 在 web/headless 的 `package.json` 与 `pnpm-lock.yaml` 中均未发现 `billion-context`。

结论：**未安装 billion-context**，当前 profile 状态保持安装前状态。

## 备份位置

- `C:\Users\ED\.dsh\artifacts\b-billion-context-20261116\web\`
- `C:\Users\ED\.dsh\artifacts\b-billion-context-20261116\headless\`

## 回滚命令

以下命令仅恢复本次备份的四类 profile 文件；执行前应确认目标为 DSH profile 目录：

```powershell
$artifact = 'C:\Users\ED\.dsh\artifacts\b-billion-context-20261116'
foreach ($p in @('web','headless')) {
  foreach ($f in @('package.json','pnpm-lock.yaml','pnpm-workspace.yaml','cordis.patch.yml')) {
    Copy-Item -LiteralPath (Join-Path (Join-Path $artifact $p) $f) `
      -Destination (Join-Path (Join-Path 'C:\Users\ED\.dsh\profiles' $p) $f) -Force
  }
}
```

本次未安装，因此没有需要卸载的插件回滚步骤。

## 未验证项

- 未能确认 npm registry 上 `billion-context` 的可用版本。
- 未执行 web/headless 安装。
- 未启动 disposable headless。
- 未执行 disposable headless 的 `dump-config` bundle 加载确认。
- 未发起模型请求，未调用 `acp_status`。
- 原因：用户要求停止长时间 npm 网络查询并优先收敛报告。
