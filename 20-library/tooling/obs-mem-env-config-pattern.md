---
created: 2026-05-10
updated: 2026-05-10
type: library-entry
category: tooling
tags:
  - agent-memory
source_projects:
  - workplace
---

# obs-mem 环境变量配置模式

## 触发场景

从 workspace 根目录、其他项目目录或全局 hook 中调用 `obs-mem` 时，命令可能无法可靠判断 vault 位置和 agent 身份，导致记录写错项目、写入失败，或落到默认项目名。

## 解法

- 从 vault 外运行时显式设置：

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem <command>
```

- hook、脚本和长任务中的手动记录都使用绝对路径调用 `.codex/bin/obs-mem`，不要依赖当前 shell 的 PATH 或 cwd。
- 多项目工作时，在项目根目录放置 `.agent-memory.json`，让项目名和 vault 解析稳定。
- 只有一次性覆盖项目归属时才使用 `--project`；常规路径优先依赖 `.agent-memory.json` 和显式 `OBS_MEM_VAULT`。
- 记录 session-end、snapshot、event 前，确认不会写入 secrets、cookies、私钥或完整大段源码。

## 适用条件

- Agent Memory vault 固定在一个 Obsidian vault 内，但 agent 可能从 vault 外部、workspace 根目录或其他子项目运行。
- Codex Stop hook、Claude hook、手动命令都需要写入同一套知识库。
- 需要区分 `OBS_MEM_AGENT`，让记录可以追溯到 codex、claude 或其他 agent。

## 反例 / 边界

- 在 vault 根目录内直接运行调试命令时，工具可能能自动发现 vault；但脚本和 hook 仍应显式设置环境变量。
- 不要在 workspace 根目录裸跑 `obs-mem` 并假设它一定会选中正确 vault。
- `.agent-memory.json` 解决项目归属，不替代从外部运行时的 `OBS_MEM_VAULT`。

## 来源

- [[AGENTS]]
- [[Knowledge/AGENTS]]
- [[10-projects/workplace/changes/2026-05-10--phase4-hook-adaptation--workplace]]
- [[10-projects/workplace/changes/2026-05-10--agent-memory-readme-handoff-guide--workplace]]
