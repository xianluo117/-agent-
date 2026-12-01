# 分支与未提交成果审计

## 远端基准的重要修正
origin fetch/push 均 git@github.com:xianluo117/1688xuanpin.git。fetch --no-prune exit0；ls-remote无普通ref并非认证失败。Git v2实际packet广告 `unborn HEAD symref-target:refs/heads/main`，证明默认main尚无提交。旧origin/main=d1ba56d为换URL前遗留缓存，不能当本远端已有提交。未prune/remove此缓存；首次正常push后自动更新。

## 最终逐分支（对已ls-remote验证的origin/main=835c67cb10373c9d402d3446ef29eaf6f0a3a567）

| ref | OID | 落后/独有commit | ancestry / patch结论 | 工作树未提交成果 |
|---|---|---|---|---|
| local main | 835c67cb10373c9d402d3446ef29eaf6f0a3a567 | 0/0 | 已合入；cherry空 | plan历史文档、npm缓存、reports留本地 |
| local catalog/catalog-20261117 | 835c67cb10373c9d402d3446ef29eaf6f0a3a567 | 0/0 | 已合入；cherry空 | artifacts/reports、S0 fidelity manifest留本地 |
| local dependency-repair-20261117 | 4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4 | 1/0 | ancestor exit0；cherry空，已合入 | reports留本地 |
| local refactor/selection-refactor-20261115 | 6e6b05177d015e36fae94f190c48230ad7b04917 | 2/0 | ancestor exit0；cherry空，已合入 | .taste-skill/、backup/、reports留本地 |
| origin/main | 835c67cb10373c9d402d3446ef29eaf6f0a3a567 | 0/0 | 实际远端唯一branch，已验证 | 无工作树 |
| origin/HEAD | ->origin/main | 0/0 | 符号引用，不是独立业务分支 | 不适用 |

未合入分支：无。独有提交：最终全部0。不仅使用branch --merged，已执行merge-base --is-ancestor、rev-list --left-right --count、log origin/main..ref、git cherry。前置branches-before.log是相对陈旧缓存的诊断：main/catalog/dependency独有4d1c6bc与6e6b051且均cherry+；refactor独有6e6b051且cherry+。本次新提交835c67c整体保护catalog成果；main快进集成后已有两个前序提交也一并首次推到新远端。

## untracked / ignored 不会随merge进入
每条路径见 inventory-*.log、ignored-*.log 与 final-*.log。四工作树最终tracked/staged均干净，但不是全工作树干净。所有旧报告、缓存、备份、数据库、环境等原位保留不提交，不声称它们都被集成。业务源码20路径与3规划明确白名单提交；S0 fidelity manifest依赖本地报告，不孤立发布。主仓plan/catalog-20261116-review.md、source-inventory.json、产品库导入与并发改造规划为历史证据，不覆盖新实现；billion-context-task/npm-cache无关排除。refactor无剩余untracked业务源码，只有历史/备份/工具状态。没有删除任何分支/worktree、没有reset/clean/stash，也未合并无关备份。
