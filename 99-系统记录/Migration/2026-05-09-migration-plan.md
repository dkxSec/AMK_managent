---
created: 2026-05-09
updated: 2026-05-09
type: migration-plan
status: draft
tags:
  - agent-memory
  - migration
project: Workplace
workspace: /Users/dkx/Documents/Workplace
repo: Knowledge
scope: global
applies_to:
  - Workplace
agent: codex
source: session
source_session:
---

# 2026-05-09 Agent 记忆库迁移清单

## 结论

本轮只建立新写入结构、文档入口和兼容策略，不移动、不删除历史笔记。历史迁移必须在用户确认后另行执行。

## 迁移映射

| 当前路径 | 目标路径 | 操作 | 风险 | 是否需要确认 |
| --- | --- | --- | --- | --- |
| `70-Agent-Memory/Sessions` | `99-系统记录/Sessions` | 迁移候选；当前保持只读兼容 | Obsidian 链接变化 | 是 |
| `70-Agent-Memory/Raw` | `99-系统记录/Raw` | 迁移候选；当前保持只读兼容 | JSONL 去重 | 是 |
| `70-Agent-Memory/Distilled` | `90-待整理/Distill-Candidates` | 迁移候选 | 候选质量参差 | 是 |
| `70-Agent-Memory/Projects` | `10-项目状态` | 迁移候选 | 项目 slug 命名差异 | 是 |
| `70-Agent-Memory/Incidents` | `20-报错解决` | 转写候选 | 需要人工确认根因和验证 | 是 |
| `70-Agent-Memory/Skills` | `70-复用手册` | 转写候选 | 需要去重和验证可复用性 | 是 |
| `70-Agent-Memory/Personal` | `80-协作上下文` | 转写候选 | 只能保留经确认的上下文 | 是 |
| `80-Templates/Agent*.md` | `95-模板` | 已建立新模板；旧模板保留历史 | 旧模板可能被误用 | 否 |
| `80-Templates/Atomic Note.md` 等 PKM 模板 | `99-系统记录/Archive/Templates` 或迁出 | 待确认 | 可能仍有个人 PKM 用途 | 是 |
| `00-Inbox`、`10-Notes`、`20-Projects`、`30-Sources`、`40-Areas`、`90-Archive` | 待定 | 保留原位，当前不作为主工作流 | 直接移动会破坏旧链接 | 是 |

## 执行前检查

- [ ] 用户确认是否保留旧 PKM 内容在本 vault。
- [ ] 生成具体文件级清单。
- [ ] 检查 Obsidian 链接、embeds、block refs。
- [ ] 先 dry-run，确认目标路径和去重策略。
- [ ] 执行后运行 `obs-mem search`、`obs-mem status --global` 和 git diff 复核。
