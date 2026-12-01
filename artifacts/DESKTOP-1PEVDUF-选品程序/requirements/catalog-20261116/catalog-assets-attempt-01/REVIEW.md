# catalog_assets 独立静态审查

## 范围与结论

最终复审时间：2026-11-17 15:56:51 +08:00。初次审查结果已在15:53返回；本次是后续修复版本复审。

审查对象为 `selection_pipeline/catalog_assets.py`，只读参照 `D:\Code\imagegen-standalone\handoff_tool.py` 的现有 CLI 合同。未修改源码或独立生图项目，未读取秘密/DB，未执行生图、测试或外网调用。本文件为经授权新增的唯一审查文档；结论为静态审查，不构成测试通过证明。

**结论：此前指出的来源声明措辞、OSError 异常合同、原始入口及重放内部链接检查、路径表示不一致问题均已修正。按“显式未验证来源关联、真实 CLI 图片验证、普通成功重放幂等、非生产且不支持崩溃恢复”的收窄范围，可接受本次实现；未发现新的该范围内阻断项。不得据此声称来源快照真实 hash 已验证、权威 catalog 映射已建立或实现已生产就绪。**

## SHA256 绑定

| 文件 | SHA256 |
| --- | --- |
| `selection_pipeline/catalog_assets.py` | `b3b1ef1a70cf7b621cb13d99ef64d05865152672c4cad0058b1c956999f169c0` |
| `D:\Code\imagegen-standalone\handoff_tool.py` | `9790f2ceb4998fc2f7ec94e50a48eaf7bed345c6ba0efb5eded7f7e40aa5f36f` |

本结论仅绑定上述源码版本；后续源码变动需要重新审查和计算 hash。

## 初次发现与修复确认

1. **来源快照 hash 只有格式检查。** 初版 `_source` 仅检查64位小写十六进制，没有快照字节输入或实际计算。最终版没有增加来源真实性验证，而是在 registry 与 receipt 均显式记录 `source_snapshot_verification='caller_claim_unverified'`，并保留 `mapping_status='explicit_unverified'`。这是明确收窄声明，不是完成来源快照真实性校验。无需也不要求自动权威 catalog 映射。
2. **提前 resolve 抹去原始链接路径。** 初版向 sidecar 传参前 resolve，可能绕过其 no_links 路径拒绝规则。最终版 `_no_links` 在原始入口和 sidecar 参数上检查 symlink/reparse；freeze 的 package/registry 在检查后才 resolve。
3. **冻结重放内部文件链接检查遗漏。** 中间修复版只检查包根路径，未检查旧包内部资产、input.json、READY。最终版 `_registry` 在读取 input.json/READY 前检查 `_no_links`，重放资产读取也检查 `_no_links`。
4. **路径表示不一致可能误拒绝重放。** 中间版本入口使用 absolute、记录使用 resolve。最终 freeze 在拒绝原始链接之后统一 resolve package/registry，消除了该处表示不一致。
5. **OSError 与测试预期不一致。** 初版 subprocess.run 的 OSError 未转换，而已有测试预期 ValueError。最终 `_sidecar` 捕获 OSError 并转换为 `ValueError('imagegen_sidecar_unavailable')`。仅静态确认修复，不声称测试已执行。

## 正向合同确认

- freeze/consume 使用现有 handoff_tool CLI 及其参数顺序，不导入独立生图实现。
- sidecar freeze 实际读取图片字节，派生/校验 SHA256、大小、PNG 元信息，再执行 validate-input；图片 hash 不只是格式检查。
- sidecar consume 执行 validate-input 与 verify-export，并核对 tenant/request/input_digest/selection snapshot/generation 绑定；桥接层再次核对主要关联字段。
- 非零 sidecar 返回码会失败，不写新的成功登记；普通校验失败发生在 `_save` 之前。
- 成功 freeze 重放会重新冻结 draft 至临时包，比较完整输入承诺与既有 registry，并校验旧资产字节 hash。
- 成功 consume 重放会先重新验证结果，再接受完全相同的 receipt 字节；冲突不覆盖。

## 保留风险与适用边界

### 1. 不支持崩溃安全发布与恢复幂等

`_save` 直接以 xb 写最终 registry/receipt，没有同目录临时文件原子发布、显式 flush/fsync。IO 错误或进程中断可能留下残缺或完整文件，之后可能出现解析失败或 receipt_conflict。不得以“文件存在”单独判断本次调用成功。

freeze 还有包已发布而 registry 写入失败的窗口；下次运行明确拒绝自动认领已存在但未登记的包。这是 fail-closed 行为，避免静默采用未知包，但不支持自动崩溃恢复。

后续生产化建议：同目录暂存、完整写入及持久化、原子且不覆盖发布；设计显式安全恢复流程；覆盖写入失败、close失败、中断和并发场景。当前验收只能包括普通成功重放幂等，不能包括故障恢复幂等。

### 2. 来源声明不是来源真实性证明

source_type、source_record_id 与 source_snapshot_sha256 都是调用者声明。没有读取快照内容、验证来源身份或建立权威 catalog 关联。若未来需要来源完整性保证，应提供本地快照并定义 raw/canonical hash 规则，实际匹配后另行标记 verified。

### 3. 本地文件和执行环境信任边界

路径检查属于先检查后读取，未构建抵御恶意并发文件替换的原子文件句柄边界；registry 也不是有签名的防篡改证据。调用者提供的 python/imagegen_root 必须可信。本审查未进行对抗并发或运行时验证，不扩大为安全认证。
