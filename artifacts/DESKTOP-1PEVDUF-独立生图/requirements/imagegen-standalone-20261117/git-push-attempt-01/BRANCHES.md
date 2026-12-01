# 分支矩阵：相对 main

本轮推送后再次 fetch --no-prune 并实时 ls-remote --symref 核查。目标 main / 远端 main / HEAD OID 均为 `02ea5c31bab8deb9f63aa2d702d8a1a6d03000cf`，远端默认 HEAD 指向 main。

| 全部 local / origin refs | OID | 是否目标祖先（含相等） | patch 等价检查 | 目标外独有 commit | 未提交残余 |
|---|---|---|---|---:|---|
| local main | 02ea5c31bab8deb9f63aa2d702d8a1a6d03000cf | 是，相同 commit | 完全相同；cherry / symmetric diff 空 | 0 | 当前 worktree 无 tracked dirty、无非忽略 untracked |
| local master | 02ea5c31bab8deb9f63aa2d702d8a1a6d03000cf | 是，相同 commit | 完全相同；cherry / symmetric diff 空 | 0 | 无独立 worktree；未删除 |
| origin/main | 02ea5c31bab8deb9f63aa2d702d8a1a6d03000cf | 是，相同 commit | 完全相同；cherry / symmetric diff 空 | 0 | 远端跟踪 ref，不承载未提交文件 |
| origin/HEAD（符号 ref，非独立分支） | 02ea5c31bab8deb9f63aa2d702d8a1a6d03000cf | 是，相同 commit | 完全相同；cherry / symmetric diff 空 | 0 | 指向 origin/main |

检查不止 branch --merged：对每个 ref 实际执行 merge-base --is-ancestor、rev-list --count main..REF、log main..REF、git cherry main REF、log --left-right --cherry-mark main...REF。所有独有提交列表及 patch 差异均空，无尚未合入目标的分支；无无关分支需要合并或删除。

## 初始与最终 worktree

- 初始唯一 worktree：`D:/Code/imagegen-standalone`，unborn master；实际 local/origin refs 均空，远端实时 refs 为空。
- 在 master 创建 root commit，再新建 main；**master 已保留，不会自动删除，也未推送 master**。
- 最终唯一 worktree 同上，分支 main，upstream origin/main。没有别的 worktree 可藏有未提交修改。
- 最终普通 status 仅 `## main...origin/main`，非忽略 untracked=0，tracked dirty=0。
- 分支核查快照 ignored 文件数 2255；随后生成报告/manifest 会增加该数。这些是保留的本地 venv/cache/历史 evidence、preservation、数据库/运行产物及本轮报告，**不是已提交业务改动，也不是已推送内容**。排除不是删除，不宣称整个磁盘工作区没有文件残余。

原始命令结果见 branches.log；未 prune、未删分支/worktree、无 force 或历史重写。
