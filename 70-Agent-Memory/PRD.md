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

# 本地 Agent 知识库自动记录与整理 PRD

## 背景

当前 `70-Agent-Memory` 已经具备基础能力：`obs-mem` CLI 可以写入 Raw 事件、Session 笔记、Project Snapshot 和 Distilled 候选报告；Claude Code 也已经配置了 hook，能在 `UserPromptSubmit`、`PostToolUse`、`Stop`、`SessionEnd` 等事件中调用 `obs-mem`。

但用户的真实目标不是“有一个可手动调用的 CLI”，而是：在本机任意项目中完成一次 agent 对话后，统一的本地 agent 知识库应稳定出现对应记录，并能按分类、项目、agent、时间、关键词检索、复盘和沉淀长期知识。

当前实际体验与目标存在偏差：在 Workplace 或其他项目里结束对话后，`70-Agent-Memory` 未必出现相关记录。

## 新产品定位

`/Users/dkx/Documents/Workplace/Knowledge` 的定位从“个人知识库 + Agent Memory 子模块”调整为“本地 Agent 知识库”。这个库不再承担个人 PKM、资料库、通用项目笔记、原子笔记或长期领域管理职责，而是专门保存本机所有项目中人与 AI agent 协作产生的记录、结论、配置、错误修复、项目变化、想法碰撞和学习沉淀。

新的边界是：

- 进入 Knowledge 的内容必须来自 AI 协作，或能直接帮助 AI 在后续任务中恢复上下文、减少重复排障、复用配置、延续项目决策。
- 信息架构按“用户未来怎么找”分类，而不是按 agent 怎么生成分类；目录名要直观，例如“报错解决”“工具配置”“项目变更记录”“想法碰撞”“学习记录”。
- 项目不是顶层信息架构，而是每条记录的元数据、筛选维度和局部视图；跨项目共用的经验应沉淀为全局记录。
- `70-Agent-Memory` 不再作为未来可见主结构；它应被视为历史实现目录，后续通过迁移或兼容层逐步收敛到新的分类结构。
- `Raw`、`Sessions`、`Distilled` 是证据链和后台数据，不再作为用户主要浏览入口。
- Obsidian 仍可作为美观浏览和人工复核界面，但目录结构应服务快速检索和复盘，而不是传统 PKM 方法论。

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

### 仍保留的个人知识库假设

- `README.md` 仍将 Knowledge 描述为 local Obsidian vault，并把 `00-Inbox`、`10-Notes`、`20-Projects`、`30-Sources`、`40-Areas`、`90-Archive` 作为主目录。
- `AGENTS.md` 仍要求把内容分类为 inbox、source、project、area、atomic note，并推荐把原子笔记放进 `10-Notes`。
- `Home.md` 仍以 Inbox、Projects、Sources、Areas、Agent Memory 作为首页入口。
- `80-Templates` 同时包含 agent-memory 模板和 PKM 模板，例如 `Atomic Note.md`、`Source Note.md`、`Project Note.md`。
- `20-Projects/本地知识库建设.md` 的目标仍是“用 Obsidian 作为本地知识浏览和写作界面”，与新定位冲突。
- `obs-mem search` 当前遍历整个 vault 的 Markdown；如果历史 PKM 目录保留，会把非 agent 内容混入默认搜索结果。
- 当前 PRD 仍偏技术实现，保留了 `Raw`、`Sessions`、`Projects`、`Distilled` 这类工具视角目录；这不够直观，也不符合“简洁、美观、有效记录信息”的新目标。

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

1. 推掉 Knowledge 当前 PKM 和 `70-Agent-Memory` 技术目录主导的结构，改成本机所有项目共享的 Agent 知识库。
2. Codex、Claude 在本机任意已接入项目内完成非纯问答任务后，默认生成可读记录。
3. 项目只要配置 `.agent-memory.json`，都能写入同一个本地 Knowledge vault。
4. 自动记录失败时必须可见、可诊断、可补偿。
5. 用户能用一个命令确认当前目录会归属哪个项目、写入哪个本地知识库、最近写入是否正常。
6. 新记录按“报错解决、工具配置、项目变更记录、想法碰撞、学习记录”等人类可理解分类落位。
7. 旧结构只做兼容和迁移来源，不再作为后续主结构。
8. 支持全局复用：一个项目里解决的问题、配置出的工具、总结出的手册，可以被其它项目检索和复用。

## 非目标

- 不记录密钥、cookie、私钥、客户敏感信息或大段源码。
- 不把所有纯问答都强制写入长期记忆。
- 不在没有迁移清单和确认前直接删除历史笔记。
- 不继续维护个人 PKM 分类；若仍需要个人知识库，应另建或另定目标 vault。

## 用户故事

- 作为用户，我希望 Codex 完成一次代码或文档任务后，Knowledge 中自动出现可读记录；如果解决了报错，就进入 `20-报错解决`，如果改了配置，就进入 `30-工具配置`，如果只是证据链，就进入 `99-系统记录/Sessions`。
- 作为用户，我希望所有项目的 agent 记录都写入同一个本地 Knowledge vault，而不是散落在各项目目录里。
- 作为用户，我希望可以按项目过滤，也可以跨项目查看所有报错、工具配置、学习记录和复用手册。
- 作为用户，我希望如果 hook 没有写入，能看到失败原因，而不是以为 agent 忘了记录。
- 作为用户，我希望能运行一个检查命令，知道当前目录会归属哪个 project、写入哪个 vault、最近写入时间是什么。
- 作为未来 agent，我希望能从全局知识库搜索历史任务，快速理解当前项目状态，也能复用其它项目中已经验证过的解决方案。

## 功能需求

### P0：可靠记录闭环

0. Vault 定位收敛
   - `README.md` 改为 AI 交互记录与沉淀库说明。
   - `AGENTS.md` 删除或降级 PKM 分类规则，改为 agent-memory 写入、检索、提炼、隐私和项目解析规则。
   - `Home.md` 改为简洁 dashboard，展示最近项目状态、最近解决的问题、最近工具配置变更、待整理候选、高频手册和检索命令。
   - 顶层目录不再以 `00-Inbox`、`10-Notes`、`20-Projects`、`30-Sources`、`40-Areas` 或 `70-Agent-Memory` 作为当前工作流。

1. 分类写入模型
   - 新增面向 AI 交互产物的主分类：`项目状态`、`报错解决`、`工具配置`、`项目变更记录`、`想法碰撞`、`学习记录`、`复用手册`、`协作上下文`。
   - `obs-mem session-end` 必须能根据参数或自动分类规则写入对应分类。
   - 每条记录应同时保留 `project`、`workspace`、`repo`、`agent`、`source_session`、`created`、`updated` 等元数据，保证跨分类、跨项目检索。
   - 暂时无法判断分类的内容进入 `待整理`，而不是随意放入长期分类。
   - 对多个项目通用的内容，`project` 可标为 `global`，并用 `applies_to` 记录适用范围。

2. Codex 结束前记录协议
   - 在 Codex 适用指令中明确：非纯问答任务进入 final answer 前必须调用 `obs-mem session-end`。
   - 若文件、配置、环境、项目状态或排障知识发生变化，还必须调用 `obs-mem snapshot`。
   - final answer 中简短说明已记录到哪个 project；如果记录失败，说明失败原因。

3. Codex 漏记补偿
   - 提供一个 `obs-mem codex-import` 或独立脚本，从 Codex 本地 archived sessions / logs 中选择最近会话生成 session note。
   - 该补偿流程必须支持 dry-run，先展示将写入的 project、vault、session 标题和摘要。
   - 补偿写入必须去重，避免同一会话重复生成多份 note。

4. Claude hook 失败可观测
   - hook 不再完全吞掉错误；至少写入本地诊断日志，例如 `.agent-memory/logs/agent-memory-hook.log` 或 vault 内受控诊断文件。
   - `obs-mem` 调用失败时记录命令、cwd、project、vault、退出码和精简错误。
   - 日志必须经过敏感信息过滤。

5. 全局项目接入
   - `.agent-memory.json` 作为跨项目标准入口：
     ```json
     {"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
     ```
   - Workplace 内一级子目录没有配置时，可继续按目录名 fallback，但长期项目应补 `.agent-memory.json`。
   - Workplace 外项目必须显式配置 `.agent-memory.json`，否则不自动写入该 vault。
   - 支持把同一项目在不同路径或 worktree 下归并到同一个 `project`。
   - 全局知识库记录的是所有项目的 agent 经验；项目目录只提供归属和筛选，不决定顶层分类。

### P1：健康检查与可维护性

1. 新增 `obs-mem doctor`
   - 输出当前 cwd、resolved vault、resolved project、project slug。
   - 检查 vault 是否存在、新分类目录是否可写、`.agent-memory.json` 是否有效。
   - 检查最近一次人工语义笔记、Raw、Session 证据和项目状态写入时间。
   - 对常见问题给出明确修复建议。

2. 新增 `obs-mem status`
   - 默认展示当前项目状态文件路径、最近人工语义笔记、最近 session 证据、最近 raw event。
   - 支持 `--global` 展示全局最近记录、全局待整理候选、最近报错和高频复用手册。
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

5. 默认检索范围收敛
   - `obs-mem search` 默认只搜索人工语义层目录。
   - 如需搜索历史残留或全 vault，新增显式参数，例如 `--all-vault`。
   - 搜索输出应标明匹配属于项目、报错、工具、变更、想法、学习、手册、上下文还是待整理。
   - 支持 `--project <name>` 按项目过滤，支持 `--global` 搜索跨项目通用知识。

### P2：提炼与长期知识升级

1. `distill` 支持跨项目汇总视图。
2. 为高价值 issue 自动生成 `20-报错解决` 候选。
3. 为重复出现的命令、排障流程生成 `70-复用手册` 候选。
4. 提供 Obsidian 首页索引，显示最近项目状态、最近解决问题、最近工具配置、待整理候选和高频手册。
5. 自动发现跨项目重复问题：同类错误在多个项目出现时，提示提升为全局复用手册。

## 信息架构迁移策略

### 目标结构

新定位下，Knowledge 的主结构应分为“人工语义层”和“系统后台层”。人工语义层是用户日常浏览入口，按未来检索心智分类；系统后台层保存 Raw、Sessions、Distilled、诊断日志等证据链和机器数据。

项目不作为顶层目录。所有分类默认是全局分类，每条笔记通过 frontmatter 标注 `project`、`workspace`、`repo`、`applies_to`。这样可以同时支持：

- 按分类全局浏览：例如查看所有项目中的报错解决。
- 按项目过滤：例如只看 ProjectAlpha 相关记录。
- 跨项目复用：例如把某个项目中验证过的 hook 配置沉淀为全局手册。

目录名优先中文、短句、可直接理解；数字前缀只用于稳定排序，不表达 PARA 或 PKM 层级。

```text
Knowledge/
  .codex/
  .obsidian/
  00-总览/
  10-项目状态/
  20-报错解决/
  30-工具配置/
  40-项目变更记录/
  50-想法碰撞/
  60-学习记录/
  70-复用手册/
  80-协作上下文/
  90-待整理/
  99-系统记录/
  95-模板/
  README.md
  AGENTS.md
  Home.md
```

其中：

- `00-总览/` 保存全局 dashboard、分类说明、项目索引和跨项目视图。
- `10-项目状态/` 保存每个项目的当前状态、路径、运行方式、最近进展和下一步；这是项目视图，不是其它分类的父目录。
- `20-报错解决/` 保存错误、故障、失败命令、根因、修复和验证。
- `30-工具配置/` 保存 Codex、Claude、hooks、MCP、CLI、环境变量、项目配置等工具接入记录。
- `40-项目变更记录/` 保存项目层面的变更摘要、状态快照、发布/迁移/重构记录。
- `50-想法碰撞/` 保存与 AI 讨论出来的方案、取舍、PRD、设计草案和开放问题。
- `60-学习记录/` 保存通过 AI 交互学到的概念、模式、命令、框架和经验。
- `70-复用手册/` 保存可复用 runbook、skill、规则、检查清单和 SOP。
- `80-协作上下文/` 保存经确认的用户偏好、项目约定、长期背景和 agent 行为规则。
- `90-待整理/` 保存暂未分类的候选、distill 结果和需要人工复核的内容。
- `99-系统记录/` 保存 Raw、Sessions、诊断日志、旧结构索引、迁移索引、废弃模板和兼容数据。
- `95-模板/` 只保存上述分类的模板。
- `.codex/` 是工具层，包含 `obs-mem`、测试、Codex 指令模板和项目配置示例。
- `Home.md` 是人工浏览 dashboard，不再是个人知识库首页。

### 分类定义

| 分类 | 适合记录 | 不适合记录 |
| --- | --- | --- |
| 项目状态 | 各项目路径、当前状态、运行方式、最近进展、下一步 | 单次命令流水 |
| 报错解决 | 所有项目中的报错、失败命令、复现步骤、根因、修复、验证 | 单纯成功执行的命令流水 |
| 工具配置 | 全局或项目级 agent 指令、hook、CLI、MCP、环境、权限、项目配置 | 与工具无关的业务讨论 |
| 项目变更记录 | 各项目文件变更原因、架构调整、迁移、状态快照、发布记录 | 每个小命令的原始日志 |
| 想法碰撞 | 需求澄清、方案比较、PRD、设计决策、开放问题 | 已经成为确定操作手册的流程 |
| 学习记录 | 新概念、新框架、新命令、踩坑经验、解释型总结 | 项目私有状态 |
| 复用手册 | 可重复使用的流程、检查清单、skill 候选、排障 SOP | 只对单次任务有用的上下文 |
| 协作上下文 | 经确认的用户偏好、项目约定、长期背景、agent 行为规则 | 未确认的个人推测 |
| 待整理 | 暂不确定分类的 session 候选、distill 候选、待人工复核内容 | 已经验证稳定的长期知识 |
| 系统记录 | Raw、完整 session 证据链、诊断日志、历史兼容索引 | 用户日常浏览的主入口 |

### 命名规范

人工可读笔记使用：

```text
YYYY-MM-DD--简短主题--项目.md
```

记录归属通过 frontmatter 表达，默认不按项目建立一级入口。项目很多或单项目记录很密集时，允许在分类下建立项目子目录作为局部视图：

```text
40-项目变更记录/<project>/YYYY-MM-DD--主题--项目.md
20-报错解决/<project>/YYYY-MM-DD--主题--项目.md
```

跨项目或通用内容放入分类根目录：

```text
30-工具配置/YYYY-MM-DD--codex-memory-hook.md
70-复用手册/obs-mem-跨项目接入检查清单.md
```

frontmatter 示例：

```yaml
project: ProjectAlpha
workspace: /Users/dkx/Documents/Workplace/ProjectAlpha
repo: ProjectAlpha
applies_to:
  - ProjectAlpha
  - ProjectBeta
scope: project | global
```

系统后台文件可以保持机器友好命名：

```text
99-系统记录/Sessions/<project>/YYYY-MM-DD-<slug>.md
99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl
99-系统记录/Logs/YYYY-MM-DD-hook.log
```

### 目录处理建议

- 现有 `70-Agent-Memory/Sessions` 降级迁移到 `99-系统记录/Sessions`，作为证据链，不作为主浏览入口。
- 现有 `70-Agent-Memory/Incidents` 和失败类 Raw 事件提炼后迁移到 `20-报错解决`。
- 现有 `.codex`、`.claude` 相关说明和配置记录迁移到 `30-工具配置`。
- 现有 `70-Agent-Memory/Projects` 迁移到 `10-项目状态`；具体项目变更摘要迁移到 `40-项目变更记录`。
- 现有 PRD、方案讨论、设计取舍迁移到 `50-想法碰撞`。
- 现有解释型总结、学习型 session 摘要迁移到 `60-学习记录`。
- 现有 `70-Agent-Memory/Skills`、高价值 `Distilled` 候选迁移到 `70-复用手册`。
- 现有 `70-Agent-Memory/Personal` 中经确认且必要的协作信息迁移到 `80-协作上下文`。
- 现有 `70-Agent-Memory/Distilled` 迁移到 `90-待整理/Distill-Candidates`。
- 现有 `70-Agent-Memory/Raw`、旧 `70-Agent-Memory` 目录索引、旧 PKM 目录和废弃模板迁移或归档到 `99-系统记录`。
- `.codex/` 保留为工具实现目录，不作为 Obsidian 内容分类。
- `.obsidian/` 保留为浏览配置，但首页、模板和工作区布局应服务新分类。

### 历史兼容策略

- 不直接删除现有用户笔记。
- 第一阶段只更新 PRD 和说明文档，明确新目标结构。
- 第二阶段生成迁移清单，列出每个现有目录和文件将进入哪个新分类。
- 第三阶段让 `obs-mem` 支持新分类写入，同时保留旧路径读取兼容。
- 第四阶段再执行文件移动或归档，并在执行前列出将变更的文件和规则。
- 所有迁移都要保留 Obsidian 链接可追踪性；必要时创建历史索引。

### 提升机制

AI 协作产物应按以下路径从原始记录升级为长期可用知识：

```text
Raw event -> Session evidence -> Distill candidate -> 人工语义分类笔记
```

规则：

- 有报错和修复：提升到 `20-报错解决`。
- 改了工具、hook、配置、环境：提升到 `30-工具配置`。
- 改了项目文件、架构、流程或状态：提升到 `40-项目变更记录` 或 `10-项目状态`。
- 只是方案讨论但未落地：提升到 `50-想法碰撞`。
- 产生新概念、新方法、新解释：提升到 `60-学习记录`。
- 可重复执行的流程：提升到 `70-复用手册`。
- 经确认会影响未来协作方式的背景或偏好：提升到 `80-协作上下文`。
- 暂不确定：进入 `90-待整理`。

### 模板收敛标准

模板应围绕新分类，而不是围绕旧技术模块：

- `项目状态模板`
- `报错解决模板`
- `工具配置模板`
- `项目变更模板`
- `想法碰撞模板`
- `学习记录模板`
- `复用手册模板`
- `协作上下文模板`
- `待整理候选模板`

模板必填字段至少包括 `created`、`updated`、`type`、`category`、`project`、`workspace`、`repo`、`scope`、`applies_to`、`agent`、`source`、`source_session`、`status`、`tags`。通用 PKM 模板不应出现在默认模板入口中。

## 数据模型

### 人工语义笔记

必须包含：

- frontmatter：`created`、`updated`、`type`、`category`、`project`、`workspace`、`repo`、`scope`、`applies_to`、`agent`、`source`、`source_session`、`status`、`tags`
- 结论摘要
- 背景或触发原因
- 关键过程
- 文件、命令或配置引用
- 验证结果或可信度
- 后续行动
- 关联证据链

### Raw event

必须包含：

- `timestamp`
- `date`
- `project`
- `workspace`
- `repo`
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

- frontmatter：`created`、`updated`、`type: agent-session`、`status`、`tags`、`project`、`workspace`、`repo`、`agent`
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
- 已提升到哪些人工语义分类

### 项目状态笔记

必须包含：

- 当前状态
- 运行和验证
- 已知问题
- 下一步行动
- 近期日志链接

## 交互流程

### Knowledge 内容写入判定

1. 如果内容来自 agent 的任务、命令、文件变更、错误、验证、决策或会话总结，可以写入 Knowledge。
2. 如果内容是个人摘录、读书笔记、网页剪藏、普通灵感或非 agent 项目资料，默认不写入 Knowledge。
3. 如果非 agent 内容对 agent 后续行为有直接作用，必须转化为人工语义分类笔记，例如 `想法碰撞`、`学习记录`、`复用手册` 或 `协作上下文`。
4. 如果记录只适用于某个项目，标记 `scope: project`；如果可跨项目复用，标记 `scope: global` 并维护 `applies_to`。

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
3. 人工可读写入进入 `/Users/dkx/Documents/Workplace/Knowledge/<分类>/`，用 frontmatter 标记项目归属；机器证据链进入 `99-系统记录/`。

## 验收标准

1. 在 `/Users/dkx/Documents/Workplace` 运行一次 Codex 非纯问答任务后，生成：
   - `99-系统记录/Sessions/workplace/YYYY-MM-DD-*.md`
   - 至少一条人工语义分类笔记，按内容进入 `20-报错解决`、`30-工具配置`、`40-项目变更记录`、`50-想法碰撞`、`60-学习记录`、`70-复用手册` 或 `90-待整理`
   - 必要时更新 `10-项目状态/workplace/Status.md`

2. 在 `/Users/dkx/Documents/Workplace/ProjectAlpha` 运行一次任务后，生成：
   - `99-系统记录/Sessions/projectalpha/YYYY-MM-DD-*.md`
   - 人工语义分类笔记 frontmatter 中 `project` 为 `ProjectAlpha`
   - Raw event 中 `project` 为 `ProjectAlpha`，并存入 `99-系统记录/Raw/projectalpha/`

3. 在两个不同项目中出现同类报错或同类工具配置时，可以在全局分类下形成一条 `scope: global` 的 `20-报错解决` 或 `70-复用手册` 记录，并用 `applies_to` 标明适用项目。

4. `00-总览` 能按全局视角展示最近记录，也能按项目筛选查看 ProjectAlpha、ProjectBeta、Workplace 等项目的状态和历史。

5. 在 Workplace 外部新项目配置 `.agent-memory.json` 后，运行：
   ```bash
   /Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem doctor
   ```
   应显示 vault 为 `/Users/dkx/Documents/Workplace/Knowledge`，project 为配置值。

6. 模拟 Claude hook 失败时，诊断日志中能看到失败事件，且不泄露 token、secret、password、`sk-*`。

7. Codex 漏记补偿工具能从最近本地会话生成一条 session note，并能 dry-run 预览。

8. `python3 /Users/dkx/Documents/Workplace/Knowledge/.codex/tests/test_obs_mem.py` 通过。

9. `python3 -m py_compile` 对 `obs-mem` 和 Claude hook 通过。

10. `python3 -m json.tool /Users/dkx/Documents/Workplace/.claude/settings.local.json` 通过。

11. `README.md`、`AGENTS.md`、`Home.md` 不再把 `00-Inbox`、`10-Notes`、`20-Projects`、`30-Sources`、`40-Areas` 作为当前主工作流。

12. `95-模板` 默认可用模板只包含新分类模板；PKM 模板已归档、迁出或明确标记为历史。

13. `obs-mem search` 默认搜索人工语义层，不把 `99-系统记录`、历史 PKM 内容混入默认结果；需要时可用显式参数搜索系统记录或全库。

14. 对现有非 agent 顶层目录有一份迁移清单，列明保留、归档、迁出或转写策略。

## 风险与约束

- Codex 当前未发现平台级 SessionEnd hook，因此 Codex 侧完全自动化可能需要补偿导入或未来平台能力支持。
- 如果 agent 忽略 final answer 前记录协议，仍可能漏记；补偿导入是必要兜底。
- hook 诊断日志不能记录完整 prompt、完整源码或敏感信息。
- 外部项目若没有 `.agent-memory.json`，不应猜测写入用户 vault，避免误写。
- 将 Knowledge 从 PKM 改为 AI 交互记录与沉淀库会影响既有 Obsidian 入口和模板习惯；迁移前必须先确认历史内容处理策略。
- 如果保留历史 PKM 目录但不调整搜索范围，agent 可能把旧个人资料误当成当前行为记忆。
- 如果过度按项目建目录，知识会重新碎片化；实现时必须让分类是主入口，项目是筛选维度。

## 后续实现建议

1. 先确认最终分类目录和命名：`00-总览`、`10-项目状态`、`20-报错解决`、`30-工具配置`、`40-项目变更记录`、`50-想法碰撞`、`60-学习记录`、`70-复用手册`、`80-协作上下文`、`90-待整理`、`95-模板`、`99-系统记录`。
2. 更新 `README.md`、`AGENTS.md`、`Home.md`，把 Knowledge 明确改成 AI 交互记录与沉淀库。
3. 收敛 `80-Templates`，只保留新分类模板作为默认模板。
4. 实现 `obs-mem doctor/status/--version`，让问题可诊断。
5. 调整 `obs-mem search` 默认范围为人工语义层，必要时提供 `--system` 和 `--all-vault`。
6. 增强 Claude hook 日志，消除静默失败。
7. 更新 Codex 指令，把 session-end 作为 final answer 前的硬性步骤。
8. 调研并实现 Codex 漏记补偿导入。
9. 补齐全局索引、项目筛选视图和跨项目复用手册生成逻辑。
10. 最后补齐跨项目文档和端到端测试。
