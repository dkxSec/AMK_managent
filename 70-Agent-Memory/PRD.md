---
created: 2026-05-08
updated: 2026-05-08
type: project
status: active
tags:
  - agent-memory
  - prd
  - codex
  - claude
---

# Agent Memory 自动记录与跨项目接入 PRD

## 背景

当前 `70-Agent-Memory` 已经具备基础能力：`obs-mem` CLI 可以写入 Raw 事件、Session 笔记、Project Snapshot 和 Distilled 候选报告；Claude Code 也已经配置了 hook，能在 `UserPromptSubmit`、`PostToolUse`、`Stop`、`SessionEnd` 等事件中调用 `obs-mem`。

但用户的真实目标不是“有一个可手动调用的 CLI”，而是：在 `/Users/dkx/Documents/Workplace` 以及其他项目中完成一次 agent 对话后，知识库应稳定出现对应记录，并能按项目检索、复盘和沉淀长期知识。

当前实际体验与目标存在偏差：在 Workplace 或其他项目里结束对话后，`70-Agent-Memory` 未必出现相关记录。

## 当前诊断

### 已实现能力

- `obs-mem` 已支持 `event`、`session-end`、`snapshot`、`distill`、`search`。
- 多项目路径已经落地：
  - `70-Agent-Memory/Raw/<project>/YYYY-MM-DD.jsonl`
  - `70-Agent-Memory/Sessions/<project>/YYYY-MM-DD-<slug>.md`
  - `70-Agent-Memory/Projects/<project>/Status.md`
  - `70-Agent-Memory/Distilled/<project>/YYYY-MM-DD-candidates.md`
- `.agent-memory.json` 已能为项目提供稳定的 `project` 和 `vault`。
- Claude Code hook 已配置在 `/Users/dkx/Documents/Workplace/.claude/settings.local.json`，并通过 `/Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py` 调用 `obs-mem`。

### 主要原因

1. Codex 侧没有等价的 SessionEnd hook。
   现有 Codex 接入主要依赖 `AGENTS.md` 和 `CODEX_APP_CUSTOM_INSTRUCTIONS.md` 提醒 agent 在结束前主动调用 `obs-mem`。这不是平台级自动触发，所以 Codex 对话结束不会天然生成记录。

2. Claude hook 只覆盖 `/Users/dkx/Documents/Workplace` 信任根目录。
   对于 Workplace 之外的项目，Claude hook 会跳过；Codex 也不一定会加载 Workplace 下的 `AGENTS.md`，因此“别的项目”不会自动写入该 vault。

3. 失败不可见。
   Claude hook 调用 `obs-mem` 时丢弃 stdout/stderr 且 `check=False`，因此 hook、路径、权限、JSON 配置等错误会静默失败。

4. 缺少健康检查和最近写入状态。
   `obs-mem` 没有 `status`、`doctor` 或 `--version`，用户无法快速确认当前目录会写入哪个 vault、哪个 project、最近一次写入是否成功。

5. “默认记录”和“自动记录”的边界不清晰。
   文档写的是非纯问答任务默认记录，但没有强制定义 Codex/Claude/外部项目分别由谁触发、何时触发、失败后如何补偿。

## 目标

1. Codex、Claude 在 Workplace 内完成非纯问答任务后，默认生成可读 session note。
2. Workplace 外的项目只要配置 `.agent-memory.json`，也能写入同一个 Obsidian vault。
3. 自动记录失败时必须可见、可诊断、可补偿。
4. 用户能用一个命令确认当前项目的 Agent Memory 写入目标和健康状态。
5. 已有 `70-Agent-Memory` 结构和历史记录保持兼容，不迁移、不破坏 Obsidian 链接。

## 非目标

- 不记录密钥、cookie、私钥、客户敏感信息或大段源码。
- 不把所有纯问答都强制写入长期记忆。
- 不重构整个 Obsidian vault。
- 不删除、移动或重命名既有 `70-Agent-Memory` 历史笔记。

## 用户故事

- 作为用户，我希望 Codex 完成一次代码或文档任务后，`70-Agent-Memory/Sessions/<project>/` 自动出现一条 session note。
- 作为用户，我希望在 Workspace 外的项目里也能通过 `.agent-memory.json` 写入同一个 vault，而不是散落在项目目录里。
- 作为用户，我希望如果 hook 没有写入，能看到失败原因，而不是以为 agent 忘了记录。
- 作为用户，我希望能运行一个检查命令，知道当前目录会归属哪个 project、写入哪个 vault、最近写入时间是什么。
- 作为未来 agent，我希望能搜索历史任务，快速理解项目状态、失败修复和下一步。

## 功能需求

### P0：可靠记录闭环

1. Codex 结束前记录协议
   - 在 Codex 适用指令中明确：非纯问答任务进入 final answer 前必须调用 `obs-mem session-end`。
   - 若文件、配置、环境、项目状态或排障知识发生变化，还必须调用 `obs-mem snapshot`。
   - final answer 中简短说明已记录到哪个 project；如果记录失败，说明失败原因。

2. Codex 漏记补偿
   - 提供一个 `obs-mem codex-import` 或独立脚本，从 Codex 本地 archived sessions / logs 中选择最近会话生成 session note。
   - 该补偿流程必须支持 dry-run，先展示将写入的 project、vault、session 标题和摘要。
   - 补偿写入必须去重，避免同一会话重复生成多份 note。

3. Claude hook 失败可观测
   - hook 不再完全吞掉错误；至少写入本地诊断日志，例如 `.agent-memory/logs/agent-memory-hook.log` 或 vault 内受控诊断文件。
   - `obs-mem` 调用失败时记录命令、cwd、project、vault、退出码和精简错误。
   - 日志必须经过敏感信息过滤。

4. 跨项目配置
   - `.agent-memory.json` 作为跨项目标准入口：
     ```json
     {"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
     ```
   - Workplace 内一级子目录没有配置时，可继续按目录名 fallback。
   - Workplace 外项目必须显式配置 `.agent-memory.json`，否则不自动写入该 vault。

### P1：健康检查与可维护性

1. 新增 `obs-mem doctor`
   - 输出当前 cwd、resolved vault、resolved project、project slug。
   - 检查 vault 是否存在、`70-Agent-Memory` 是否可写、`.agent-memory.json` 是否有效。
   - 检查最近一次 Raw / Session / Snapshot 写入时间。
   - 对常见问题给出明确修复建议。

2. 新增 `obs-mem status`
   - 只读展示当前项目状态文件路径、最近 session note、最近 raw event。
   - 支持 `--project` 和自动 project 解析。

3. 新增版本信息
   - `obs-mem --version` 输出脚本版本或日期。
   - PRD 后续实现需在变更时更新版本或 changelog。

4. 文档收敛
   - `AGENTS.md`、`Knowledge/AGENTS.md`、`CLAUDE.md`、`CODEX_APP_CUSTOM_INSTRUCTIONS.md` 只保留一种推荐调用模式。
   - 明确区分：
     - Claude：hook 自动记录。
     - Codex：final answer 前主动记录，另有补偿导入。
     - 外部项目：必须配置 `.agent-memory.json`。

### P2：提炼与长期知识升级

1. `distill` 支持跨项目汇总视图。
2. 为高价值 issue 自动生成 Incident 候选模板。
3. 为重复出现的命令、排障流程生成 Skill Candidate。
4. 提供 Obsidian 首页索引，显示每个项目最近状态和最近 session。

## 数据模型

### Raw event

必须包含：

- `timestamp`
- `date`
- `project`
- `agent`
- `type`
- `category`
- `status`
- `cwd`

可选包含：

- `command`
- `file`
- `note`

### Session note

必须包含：

- frontmatter：`created`、`updated`、`type: agent-session`、`status`、`tags`、`project`、`agent`
- 目标
- 背景
- 分类摘要
- 改动摘要
- 命令记录
- 文件变更
- 失败和修复
- 验证结果
- 后续行动
- Raw events 链接

### Project snapshot

必须包含：

- 当前状态
- 运行和验证
- 已知问题
- 下一步行动
- 近期日志链接

## 交互流程

### Codex 非纯问答任务

1. 任务开始：读取 AGENTS 和 `.agent-memory.json`。
2. 任务过程中：对重要命令、文件变更、失败和决策写 Raw event。
3. final answer 前：调用 `session-end`。
4. 项目状态变化时：调用 `snapshot`。
5. 如果记录失败：final answer 明确说明失败命令和原因。

### Claude Code 任务

1. `UserPromptSubmit` 记录任务入口。
2. `PostToolUse` 记录命令和文件变更。
3. `PostToolUseFailure` 记录失败。
4. `Stop` 记录最终回复摘要。
5. `SessionEnd` 生成 session note 和 snapshot。
6. 任一 hook 失败时写入诊断日志。

### 外部项目

1. 项目根目录创建 `.agent-memory.json`。
2. Codex/Claude/手动命令从项目目录解析 vault 和 project。
3. 所有写入进入 `/Users/dkx/Documents/Workplace/Knowledge/70-Agent-Memory/<area>/<project>/`。

## 验收标准

1. 在 `/Users/dkx/Documents/Workplace` 运行一次 Codex 非纯问答任务后，生成：
   - `70-Agent-Memory/Sessions/workplace/YYYY-MM-DD-*.md`
   - 必要时更新 `70-Agent-Memory/Projects/workplace/Status.md`

2. 在 `/Users/dkx/Documents/Workplace/ProjectAlpha` 运行一次任务后，生成：
   - `70-Agent-Memory/Sessions/projectalpha/YYYY-MM-DD-*.md`
   - Raw event 中 `project` 为 `ProjectAlpha`

3. 在 Workplace 外部新项目配置 `.agent-memory.json` 后，运行：
   ```bash
   /Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem doctor
   ```
   应显示 vault 为 `/Users/dkx/Documents/Workplace/Knowledge`，project 为配置值。

4. 模拟 Claude hook 失败时，诊断日志中能看到失败事件，且不泄露 token、secret、password、`sk-*`。

5. Codex 漏记补偿工具能从最近本地会话生成一条 session note，并能 dry-run 预览。

6. `python3 /Users/dkx/Documents/Workplace/Knowledge/.codex/tests/test_obs_mem.py` 通过。

7. `python3 -m py_compile` 对 `obs-mem` 和 Claude hook 通过。

8. `python3 -m json.tool /Users/dkx/Documents/Workplace/.claude/settings.local.json` 通过。

## 风险与约束

- Codex 当前未发现平台级 SessionEnd hook，因此 Codex 侧完全自动化可能需要补偿导入或未来平台能力支持。
- 如果 agent 忽略 final answer 前记录协议，仍可能漏记；补偿导入是必要兜底。
- hook 诊断日志不能记录完整 prompt、完整源码或敏感信息。
- 外部项目若没有 `.agent-memory.json`，不应猜测写入用户 vault，避免误写。

## 后续实现建议

1. 先实现 `obs-mem doctor/status/--version`，让问题可诊断。
2. 再增强 Claude hook 日志，消除静默失败。
3. 更新 Codex 指令，把 session-end 作为 final answer 前的硬性步骤。
4. 调研并实现 Codex 漏记补偿导入。
5. 最后补齐跨项目文档和端到端测试。
