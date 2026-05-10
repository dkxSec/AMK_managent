---
created: 2026-05-10
updated: 2026-05-10
type: index
status: active
tags:
  - agent-memory
  - projects
---

# Projects

`10-projects/` 是 Agent Knowledge Base v0.3 的项目优先入口。每个项目使用一个独立子目录承载热层和暖层记忆，便于新线程快速接管上下文。

标准项目目录结构：

```text
10-projects/<project>/
├── status.md
├── progress.md
├── rules.md
└── changes/
```

## 使用约定

- `status.md` 记录项目当前状态、运行方式、已知问题和下一步行动。
- `progress.md` 记录按时间倒序排列的项目变更索引。
- `rules.md` 记录项目级 agent 行为规则和工程约定。
- `changes/` 保存详细变更记录，并链接到对应 Session note。
- 原始 Raw events 和 Session notes 仍保留在 `99-系统记录/` 作为审计层。

