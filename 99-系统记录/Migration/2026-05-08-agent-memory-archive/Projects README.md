---
created: 2026-05-08
updated: 2026-05-08
type: note
status: active
tags:
  - agent-memory
  - project-status
---

# Projects

项目级状态快照放在这里。新记录使用项目子目录，每个项目保留一个当前状态文件：

- `Projects/<project>/Status.md`
- 例：`Projects/Workplace/Status.md`

现有扁平 Workplace 状态 [[99-系统记录/Migration/2026-05-08-agent-memory-archive/Workplace Status|Workplace Status]] 保留为历史记录，不移动、不重命名。新 agent 可以读取它理解旧状态，但后续多项目写入应使用项目子目录。

状态快照应回答：

- 当前项目是什么，代码和资料在哪里。
- 最近一次 agent 做了什么。
- 如何运行、测试、构建或验证。
- 已知阻塞点和下一步行动。
- 需要新线程或新 agent 优先读取哪些笔记。

## 导航示例

- 当前 Workplace 状态：`Projects/Workplace/Status.md`。
- 历史 Workplace 状态：[[99-系统记录/Migration/2026-05-08-agent-memory-archive/Workplace Status|Workplace Status]]。
- 其他项目状态：`Projects/<project>/Status.md`。
