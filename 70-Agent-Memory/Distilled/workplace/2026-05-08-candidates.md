---
created: 2026-05-08
updated: 2026-05-08
type: agent-distillation
status: active
tags:
  - agent-memory
  - distillation
project: Workplace
---

# 2026-05-08 Workplace Distillation Candidates


## Source Summary

- Sessions reviewed: 6
- Raw events reviewed: 16
- Output policy: candidate-only; do not promote to `Skills` or `Incidents` until reviewed.

## Skill Candidates

- 完成第4步日志到候选 skill/runbook 的自动提炼
- 复核 70-Agent-Memory/Distilled/2026-05-08-workplace-candidates.md，决定哪些 Runbook Candidates 晋升到 Skills。

## Incident Candidates

- search 子命令补齐 project/vault 解析，避免从 workspace 根目录搜索时把 cwd 当 vault

## Runbook Candidates

- 新增 distill 候选报告测试并通过
- Claude hook 改为按 cwd 解析项目和 vault
- 深化 Codex 默认记忆策略和分类规则
- 新增 Claude 根目录记忆规则，覆盖非 hook 和人工入口
- Claude hook 增加任务入口、分类记录和 SessionEnd snapshot
- 7 个 obs-mem 测试通过；py_compile obs-mem 和 Claude hook 通过；settings.local.json 校验通过；Alpha/Beta 临时项目端到端烟测通过；损坏 .agent-memory.json hook 跳过验证通过。
- json.tool settings.local.json；py_compile hook 和 obs-mem；python3 .codex/tests/test_obs_mem.py；从 workspace 根目录 OBS_MEM_VAULT 调用 obs-mem search；确认未生成根目录 70-Agent-Memory。
- 新增 obs-mem category 分类摘要；增强 Claude hooks 记录任务入口、分类命令/文件/失败、SessionEnd snapshot；新增 CLAUDE.md；增强 AGENTS.md；增加 Codex.app 自定义指令模板。
- python3 .codex/tests/test_obs_mem.py: OK；json.tool settings.local.json: OK；py_compile hook 和 obs-mem: OK；临时 vault hook 烟测生成 Raw、Session、Snapshot。
- 将 Knowledge/.codex/CODEX_APP_CUSTOM_INSTRUCTIONS.md 内容粘贴到 Codex.app 自定义指令。
- 先看到 distill 测试失败；实现后 python3 .codex/tests/test_obs_mem.py 通过 4 个测试；py_compile obs-mem 通过；obs-mem search agent-distillation 能找到候选报告。

## Source Sessions

- [[70-Agent-Memory/Sessions/workplace/2026-05-08-multiproject-agent-memory-routing]]
- [[70-Agent-Memory/Sessions/2026-05-08-agent-memory-coupling-and-root-agents]]
- [[70-Agent-Memory/Sessions/2026-05-08-claude-session-other]]
- [[70-Agent-Memory/Sessions/2026-05-08-deepen-agent-memory-classification]]
- [[70-Agent-Memory/Sessions/2026-05-08-distill-agent-memory-candidates]]
- [[70-Agent-Memory/Sessions/2026-05-08-obs-mem-local-script]]

## Review Checklist

- [ ] 删除噪音或重复项。
- [ ] 将可复现问题提升到 `70-Agent-Memory/Incidents`。
- [ ] 将可复用流程提升到 `70-Agent-Memory/Skills`。
- [ ] 更新项目状态中的下一步。
