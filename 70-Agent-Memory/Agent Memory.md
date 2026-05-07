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

- [[70-Agent-Memory/Projects/Workplace Status|Workplace Status]]
- [[70-Agent-Memory/Sessions/README|Sessions]]
- [[70-Agent-Memory/Incidents/README|Incidents]]
- [[70-Agent-Memory/Skills/README|Skills]]
- [[70-Agent-Memory/Personal/README|Personal]]
- [[70-Agent-Memory/Raw/README|Raw]]
- [[70-Agent-Memory/Distilled/README|Distilled]]

## 写入原则

- `Sessions` 保存每次 agent 工作后的任务级日志，重点是目标、改动、命令、文件、失败和验证。
- `Projects` 保存项目级状态快照，重点是当前状态、运行方式、阻塞点和下一步。
- `Incidents` 保存可复现的问题和修复路径，方便再次遇到时检索。
- `Skills` 只保存可复用流程，不把一次性的任务日志直接升级为长期技能。
- `Personal` 只保存明确有用、低敏感度、经过确认的个人偏好或背景。
- `Raw` 保存短期原始事件索引或说明，长期记忆应以整理后的 Markdown 为准。
- `Distilled` 保存从日志自动提取的候选报告，复核后再提升为正式 skill、incident 或 runbook。

## 长期化规则

一次任务结束后先写入 `Sessions`。只有满足以下条件之一，才沉淀到 `Skills`、`Incidents` 或 `Personal`：

- 同类问题可能重复出现。
- 记录能显著减少下一次排障时间。
- 用户明确要求保存为偏好、知识或操作流程。
- 该信息不包含密钥、隐私数据、客户敏感信息或大段源码。
