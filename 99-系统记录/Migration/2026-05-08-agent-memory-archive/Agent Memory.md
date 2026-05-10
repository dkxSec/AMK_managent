---
created: 2026-05-08
updated: 2026-05-08
type: area
status: active
tags:
  - agent-memory
  - index
---

# Agent Memory

这个区域用于保存 AI agent 的项目状态快照、任务日志、故障复盘、可复用技能和少量经过确认的个人上下文。

## 快速入口

- [[99-系统记录/Migration/2026-05-08-agent-memory-archive/Workplace Status|Workplace Status]]
- [[99-系统记录/Migration/2026-05-08-agent-memory-archive/Sessions README|Sessions]]
- [[20-library/errors/README|Incidents]]
- [[20-library/playbooks/README|Skills]]
- [[99-系统记录/Migration/2026-05-08-agent-memory-archive/Personal README|Personal]]
- [[99-系统记录/Migration/2026-05-08-agent-memory-archive/Raw README|Raw]]
- [[99-系统记录/Migration/2026-05-08-agent-memory-archive/Distilled README|Distilled]]

## 多项目布局

新的 Agent Memory 记录按项目子目录组织，避免多个代码库或 vault 共享同一个扁平命名空间：

- `Projects/<project>/Status.md`：项目当前状态、验证方式、阻塞点和下一步。
- `Sessions/<project>/YYYY-MM-DD-HHMM-task.md`：一次明确任务的 session note。
- `Raw/<project>/YYYY-MM-DD.jsonl`：短期原始事件流或事件索引。
- `Distilled/<project>/YYYY-MM-DD-report.md`：从 Raw 和 Sessions 提取的候选报告。

现有扁平 Workplace 记录，例如 [[99-系统记录/Migration/2026-05-08-agent-memory-archive/Workplace Status|Workplace Status]]、`Sessions/2026-05-08-*.md`、`Raw/2026-05-08.jsonl` 和 [[90-待整理/Distill-Candidates/workplace/2026-05-08-workplace-candidates|2026-05-08-workplace-candidates]] 保留为历史记录；不要为了新布局移动或重命名旧笔记。

### 导航示例

- 项目状态：`Projects/Workplace/Status.md`，历史入口仍可读 [[99-系统记录/Migration/2026-05-08-agent-memory-archive/Workplace Status|Workplace Status]]。
- 任务日志：`Sessions/Workplace/2026-05-08-1430-agent-memory-index.md`。
- 原始事件：`Raw/Workplace/2026-05-08.jsonl`。
- 提炼报告：`Distilled/Workplace/2026-05-08-memory-candidates.md`。

## 写入原则

- `Sessions` 按项目保存每次 agent 工作后的任务级日志，重点是目标、改动、命令、文件、失败和验证。
- `Projects` 按项目保存状态快照，重点是当前状态、运行方式、阻塞点和下一步。
- `Incidents` 保存可复现的问题和修复路径，方便再次遇到时检索。
- `Skills` 只保存可复用流程，不把一次性的任务日志直接升级为长期技能。
- `Personal` 只保存明确有用、低敏感度、经过确认的个人偏好或背景。
- `Raw` 按项目保存短期原始事件索引或说明，长期记忆应以整理后的 Markdown 为准。
- `Distilled` 按项目保存从日志自动提取的候选报告，复核后再提升为正式 skill、incident 或 runbook。

## 长期化规则

一次任务结束后先写入 `Sessions`。只有满足以下条件之一，才沉淀到 `Skills`、`Incidents` 或 `Personal`：

- 同类问题可能重复出现。
- 记录能显著减少下一次排障时间。
- 用户明确要求保存为偏好、知识或操作流程。
- 该信息不包含密钥、隐私数据、客户敏感信息或大段源码。
