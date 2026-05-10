---
created: 2026-05-08
updated: 2026-05-08
type: note
status: active
tags:
  - agent-memory
  - raw-events
---

# Raw

原始事件记录的索引或说明放在这里。新记录使用项目子目录：

- `Raw/<project>/YYYY-MM-DD.jsonl`
- 例：`Raw/Workplace/2026-05-08.jsonl`

推荐把体积较大的 JSONL 原始事件保存在 vault 外或 `.agent-memory/events` 中，Obsidian 中只保留可读摘要和索引。若需要在 vault 中保留短期事件流，按项目子目录写入。

现有扁平 Workplace raw 文件，例如 `Raw/2026-05-08.jsonl`，保留为历史记录，不移动、不重命名。

Raw 资料默认是短期材料，不应直接作为长期知识使用。沉淀前需要整理为 `Sessions`、`Incidents` 或 `Skills`。

## 导航示例

- 当前 Workplace raw events：`Raw/Workplace/2026-05-08.jsonl`。
- 历史 Workplace raw events：`Raw/2026-05-08.jsonl`。
- 其他项目 raw events：`Raw/<project>/YYYY-MM-DD.jsonl`。
