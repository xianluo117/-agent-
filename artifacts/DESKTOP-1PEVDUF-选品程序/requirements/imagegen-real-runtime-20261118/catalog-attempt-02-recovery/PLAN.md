# m02850 同资源恢复计划

session session-dfadcb4f-824a-45eb-bec4-634ca0de6efa；D:\Code\xuanping main，HEAD6c1d349a6bb2eed50127f5ff3e360db007ad6c8e。唯一writer lead。

已核实原catalog63236与PG63211均无监听，旧服务19744/16744、PG8860均已退出。上轮Popen未设置跨SSH/job生命周期托管，监听存活检查不等于跨会话保活；本轮保留此失败，不重复上轮常驻表述。

## 实现/验收
1. 仅读原DPAPI内存配置、原专属PG数据目录；不新建库、不迁移、不重采集、不调用LLM/生图。
2. 使用同ED用户Windows Task Scheduler托管前台正式catalog runtime及同一PG启动，任务独立于SSH/本轮命令进程生命周期。仅已授权测试资源，不生产部署。
3. 核对原库/owner/port/data_directory/tenant/source/accepted observation，恢复63236立即更新原HANDOFF，供imagegen同task/result幂等重投；不得自己伪造结果或操作对端worker。
4. 正式GET与只读PG核对task8fa86cc8-fc5f-49dd-a76d-ec653209c5ce、result5bb05eb0c720f3c938d3278a0ea5d18b781ce05c3ff902cb1d1bba5afe586aa5，以及6资产URL/hash/尺寸。selection仍exclude。
5. 原attempt01最终报告不覆盖，仅原HANDOFF可更新；本恢复目录交付脱敏报告/hash/清单。独立只读审查代码hash。

## 回滚/清理
仅停止精确命名的本任务ScheduledTask及其已核对PID，必要时对原专属目录pg_ctl stop；不删原PG/DPAPI、数据或旧证据。不自动Git，不生产5432/Redis/压测。保活跨命令返回已验证后才报告；跨完整agent退出尚未观察的事实不得虚报。
