# 独立只读审查记录

- reviewer_agent_id: 0cb4b3cd-d34c-45d1-94ca-ce5417bdb4a6
- task: selection-legacy-integration-review-20261116 / attempt-02
- 审查执行：只读源码/报告及明确路径 SHA256；未写项目文件、未运行测试或服务、未连接PG、未读.env/凭据/业务DB。
- 技能：当前browser/frontend/ACL三项无匹配；dsh-doc不可用，不安装插件。
- 本记录由集成主Agent根据本会话独立Agent回报落盘，不冒充外部签字或独立Agent直接写入。

## 初审发现与处置

1. 采集器把未变化ZIP当UTF-8：改为hash筛变化，归档exclude，变化二进制明确记录；仅删除本任务先前产生的ZIP副本，原tracked归档保留。
2. delta遗漏新增/删除：改为验收前/冻结路径并集，明确added/deleted/modified/scope-excluded/newly-fingerprinted-existing-input，避免把增加指纹覆盖误认为源码新增。
3. 重跑覆盖失败证据：run采用递增run名，proof/相关/全量日志不覆盖。
4. 采集器未纳入冻结：capture_acceptance.py加入105项输入，测试后与freeze完全一致。
5. tracked diff绕过范围：先核HEAD/branch/staged及tracked仅.gitignore，再只对.gitignore输出diff；新增源码另外白名单diff。

独立复审确认上述 A/B/C/D 在实际产物中已解决，未要求再次修改已冻结业务源码。

## 审查项目与结果

- whitelist/diff：完整读取candidate-whitelist、acceptance-delta.diff/json及关键冻结条目。业务增量仅read/number四处exact-int校验、相应回归、0001/head范围文档与离线断言；无尺码/旧writer/生产逻辑变更。tracked只有.test-tmp/ ignore一行。
- base HEAD/branch：与指定d1ba56de982677c89e6f663ddb73643f85cfa91b及refactor/selection-refactor-20261115一致，暂存为空。
- hashes：独立核关键源码与四个操作工具，均等于freeze；source-freeze与source-after-tests两个JSON均SHA256 `1ab0b1763f4a36ed1df19f253c06263d32cdc8c1a012ecf0588a08ef37e5c748`。
- tests：本轮96 tests/7.954s/OK及522 tests/79.565s/OK，exit0无skip，与command和原始stderr末尾一致；proof 4 tests/8 failures/8 errors保留，不能充作通过。全量stdout为合成事件输出，未见秘密值。原始stderr含非UTF-8字节不改写，另提供派生可读副本。
- secrets：四个PG/ACL工具源码未见真实明文凭据。使用显式配置/精确门禁；默认导入/计划离线。模式扫描7处合成fixture/diff副本另由主审逐项回读，见secret-review.md，不把模式扫描说成完整秘密证明。
- dependencies/reproducibility：Python3.12.0；pip check成功，实际已安装版本清单存在；requirements是范围不是hash-lock。runner清应用环境，拒PG连接/非loopback/DNS/子进程/非fixture.env和SQLite，是best-effort而非OS隔离。
- source closure：48个untracked候选+tracked .gitignore最初未包含4个测试依赖工具；最终scope-decision必须纳入四工具include-code，同时execution_status=pending-not-authorized。4工具已独立完整阅读：harden38行、password39行、run_task26行、validate384行。源码通过不授权Set-Acl、启动PG或live验证；历史ACL-before等执行输入未验。

## 最终独立结论

在scope-decision实际落实上述源码闭包的前提下，对**当前合成/离线切片源码包**给有限范围PASS，未发现需修改冻结源码的新阻断。不证明PG/ACL实际操作、live/browser、26表迁移、部署、生产提交或运行许可。最终manifest/最终报告由主Agent落盘后另交独立delta核验。

## 过程偏差（不可省略）

审查者报告其两次必要只读Get-FileHash命令误填sandbox_permissions=workspace-write，违反用户禁止设置该参数的明确约束。实际命令只读明确文件hash，无写入/测试/服务/PG，也无扩权提示；但参数违规本身仍存在，不能标为全程严格合规。主Agent同样多次误填该参数，见最终验收报告。技术测试通过不能抹去过程偏差。
