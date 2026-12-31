---
name: dev-delivery-status-report
description: Always apply when finishing code edits, config changes, build fixes, or deployments to report exact verified Git commit, push, and live deployment status.
---

# 开发与发布交付必报「提交、推送与上线状态」

凡完成代码修改、配置变更、构建修复或服务器部署等开发类任务，最终汇报必须单独列出可核验的 3 项状态（基于实跑命令，未完成须直白写明「未提交 / 未推送 / 未部署」及原因）：

1. **Git 提交状态**：已提交或未提交；若已提交，写明分支名、最新 Commit SHA 及工作区是否干净（`git status --short`）。
2. **远端推送状态**：已推送或未推送；若已推送，写明与远端跟踪分支对齐差异（如 `main` 与 `origin/main` 为 `0 / 0`）。
3. **部署上线状态**：已部署或未部署；若已上线，写明各目标生产节点实测镜像标签/ID（或版本号）、健康状态、保留的回滚备份及公网实时复核结果（含 DDL / 反向代理重载情况）。

纯问答、只读巡检、方案讨论或未触发任何变更的回复无需附带该清单。
