---
created: 2026-05-08
updated: 2026-05-08
type: design
status: active
tags:
  - agent-memory
  - design
  - implementation
project: Workplace
scope: global
source: PRD.md
---

# 本地 Agent 知识库设计文档

## 1. 目标

把 `/Users/dkx/Documents/Workplace/Knowledge` 从个人 PKM vault 和 `70-Agent-Memory` 技术目录，改造成本机所有项目共享的本地 Agent 知识库。

新系统的核心效果：

- 所有项目的 Codex、Claude、其它 agent 协作记录写入同一个 Knowledge vault。
- 顶层入口按“用户未来怎么找”分类，而不是按项目或工具生成过程分类。
- `project`、`workspace`、`repo`、`scope`、`applies_to` 是元数据和筛选维度。
- `Raw`、`Sessions`、`Distilled` 属于后台证据链，放入 `99-系统记录`。
- 人工日常浏览主要使用报错、配置、项目变更、想法、学习、复用手册、协作上下文等分类。

## 2. 范围

本设计覆盖：

- Knowledge vault 目标目录结构。
- `obs-mem` CLI 写入路径、命令和数据模型改造。
- Codex / Claude / 外部项目接入方式。
- 旧目录兼容和迁移策略。
- 首页、模板、搜索、诊断和验收测试。

不覆盖：

- 删除历史笔记。
- 迁移到另一个个人知识库。
- 记录密钥、cookie、私钥、客户敏感信息或大段源码。
- 平台级 Codex SessionEnd hook，因为当前没有确认可用能力。

## 3. 目标信息架构

目标结构：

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
  95-模板/
  99-系统记录/
  README.md
  AGENTS.md
  Home.md
```

目录职责：

| 目录 | 职责 |
| --- | --- |
| `00-总览` | 全局 dashboard、分类说明、项目索引、跨项目视图 |
| `10-项目状态` | 每个项目的当前状态、路径、运行方式、最近进展、下一步 |
| `20-报错解决` | 报错、失败命令、复现、根因、修复、验证 |
| `30-工具配置` | Codex、Claude、hooks、MCP、CLI、环境变量、项目配置 |
| `40-项目变更记录` | 文件变更原因、架构调整、迁移、发布、重要状态变化 |
| `50-想法碰撞` | 方案讨论、PRD、设计取舍、开放问题 |
| `60-学习记录` | AI 协作中学到的概念、命令、模式、库用法 |
| `70-复用手册` | 可重复执行的 SOP、检查清单、排障手册、skill 候选 |
| `80-协作上下文` | 经确认的偏好、项目约定、长期背景、agent 行为规则 |
| `90-待整理` | 暂未分类候选、distill candidates、待人工复核内容 |
| `95-模板` | 新分类模板 |
| `99-系统记录` | Raw、Sessions、Logs、历史兼容索引、迁移索引 |

项目不是顶层目录。项目归属通过 frontmatter 标记。项目记录很多时，可以在分类下创建项目子目录作为局部视图，但不能把项目目录变成主入口。

## 4. 数据模型

### 4.1 人工语义笔记

人工语义笔记指用户日常浏览和 agent 后续优先检索的笔记，位于 `10` 到 `90` 的分类目录中。

必填 frontmatter：

```yaml
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: fix | tooling | change | idea | learning | playbook | context | project-status | inbox-candidate
category: 报错解决 | 工具配置 | 项目变更记录 | 想法碰撞 | 学习记录 | 复用手册 | 协作上下文 | 项目状态 | 待整理
project: ProjectName | global
workspace: /absolute/project/path
repo: RepoName
scope: project | global
applies_to:
  - ProjectName
agent: codex | claude | other
source: session | manual | distill | import
source_session: relative/or/absolute/session/path
status: active | resolved | draft | archived
tags:
  - agent-memory
```

正文建议结构：

```markdown
# YYYY-MM-DD--主题--项目

## 结论

## 背景

## 关键过程

## 文件、命令或配置

## 验证结果

## 后续行动

## 关联证据
```

### 4.2 Raw event

位置：

```text
99-系统记录/Raw/<project-slug>/YYYY-MM-DD.jsonl
```

字段：

```json
{
  "timestamp": "...",
  "date": "YYYY-MM-DD",
  "project": "ProjectName",
  "workspace": "/absolute/project/path",
  "repo": "RepoName",
  "agent": "codex",
  "type": "command|file|decision|failure|verification|note",
  "category": "verification|issue|tooling|change|idea|learning|playbook|context",
  "status": "ok|failed|changed|resolved",
  "cwd": "/absolute/cwd",
  "command": "",
  "file": "",
  "note": ""
}
```

### 4.3 Session note

位置：

```text
99-系统记录/Sessions/<project-slug>/YYYY-MM-DD-<slug>.md
```

用途：作为完整证据链，不是日常主入口。

必须包含：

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

### 4.4 项目状态笔记

位置：

```text
10-项目状态/<project-slug>/Status.md
```

必须包含：

- 项目路径和配置来源
- 当前状态
- 运行和验证
- 已知问题
- 下一步行动
- 最近人工语义笔记
- 最近 session 证据链

## 5. obs-mem 命令设计

### 5.1 全局约定

保留现有全局参数：

```bash
--vault /path/to/vault
```

保留现有环境变量：

```bash
OBS_MEM_VAULT
OBS_MEM_PROJECT
OBS_MEM_AGENT
OBS_MEM_NOW
```

新增内部上下文字段：

- `workspace`: 当前项目根或 cwd。
- `repo`: git repo 名；无 git 时使用项目名。
- `project_slug`: `safe_slug(project)`。

项目解析顺序沿用现有逻辑，但输出对象应扩展为：

```python
MemoryContext(vault, project, project_slug, workspace, repo)
```

### 5.2 event

现状：

```text
70-Agent-Memory/Raw/<project>/YYYY-MM-DD.jsonl
```

目标：

```text
99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl
```

要求：

- 新写入使用新路径。
- 读取兼容旧路径。
- Raw event 增加 `workspace` 和 `repo`。
- 保留敏感信息 redaction。

### 5.3 session-end

目标行为：

1. 写完整 session note 到：

```text
99-系统记录/Sessions/<project>/YYYY-MM-DD-<slug>.md
```

2. 同时生成至少一条人工语义笔记。

分类规则：

| 条件 | 目标分类 |
| --- | --- |
| 有失败、修复、根因、验证 | `20-报错解决` |
| 改了 hooks、CLI、MCP、env、AGENTS、配置 | `30-工具配置` |
| 改了项目文件、架构、流程、迁移 | `40-项目变更记录` |
| 以方案讨论、PRD、设计为主 | `50-想法碰撞` |
| 以解释、学习、概念、命令用法为主 | `60-学习记录` |
| 明确可重复执行 | `70-复用手册` |
| 涉及确认过的偏好、约定、长期背景 | `80-协作上下文` |
| 无法判断 | `90-待整理` |

实现建议：

- 为 `session-end` 增加可选参数：

```bash
--category fix|tooling|change|idea|learning|playbook|context|inbox
--scope project|global
--applies-to <project>   # appendable
```

- 未提供 `--category` 时，先使用事件 category 和 summary 关键词做保守分类；不确定则写 `90-待整理`。

### 5.4 snapshot

现状：

```text
70-Agent-Memory/Projects/<project>/Status.md
```

目标：

```text
10-项目状态/<project>/Status.md
```

行为：

- 更新项目状态。
- 如果 snapshot 包含重要变更摘要，可额外生成 `40-项目变更记录` 笔记。
- 读取兼容旧 `70-Agent-Memory/Projects`。

### 5.5 distill

目标路径：

```text
90-待整理/Distill-Candidates/YYYY-MM-DD--<project-or-global>-candidates.md
```

要求：

- 支持 `--project <name>`。
- 支持 `--global` 做跨项目汇总。
- 高价值 issue 候选链接到 `20-报错解决`。
- 重复流程、检查清单、SOP 候选链接到 `70-复用手册`。
- 不自动提升长期知识，除非显式参数允许。

### 5.6 search

默认搜索范围：人工语义层。

包含：

```text
10-项目状态
20-报错解决
30-工具配置
40-项目变更记录
50-想法碰撞
60-学习记录
70-复用手册
80-协作上下文
90-待整理
```

不包含：

```text
99-系统记录
70-Agent-Memory
00/10/20/30/40 旧 PKM 目录
```

新增参数：

```bash
obs-mem search <query> --project ProjectAlpha
obs-mem search <query> --global
obs-mem search <query> --system
obs-mem search <query> --all-vault
```

输出应显示：

```text
<category>/<path>:<line>: <match>
```

### 5.7 doctor

新增命令：

```bash
obs-mem doctor
```

输出：

- cwd
- resolved vault
- resolved project
- project slug
- workspace
- repo
- `.agent-memory.json` 来源
- 新分类目录是否存在和可写
- 最近 Raw event
- 最近 Session note
- 最近人工语义笔记
- 最近项目状态
- 常见修复建议

### 5.8 status

新增命令：

```bash
obs-mem status
obs-mem status --project ProjectAlpha
obs-mem status --global
```

默认显示当前项目：

- 项目状态路径
- 最近人工语义笔记
- 最近 session
- 最近 raw event
- 待整理候选

`--global` 显示：

- 最近项目状态变化
- 最近报错解决
- 最近工具配置
- 最近待整理候选
- 高频复用手册

### 5.9 codex-import

新增命令：

```bash
obs-mem codex-import --dry-run
obs-mem codex-import --latest
obs-mem codex-import --session <path-or-id>
```

要求：

- 从 `/Users/dkx/.codex/archived_sessions` 或可配置路径读取最近会话。
- dry-run 展示将写入的 vault、project、session title、summary、目标路径。
- 实际写入时生成 `99-系统记录/Sessions` 和人工语义笔记。
- 必须去重，可以用 session id 或 source hash。

### 5.10 --version

新增：

```bash
obs-mem --version
```

输出脚本版本，例如：

```text
obs-mem 0.2.0
```

## 6. Agent 接入流程

### 6.1 Codex

当前没有确认可用的平台级 SessionEnd hook，因此采用协议加补偿：

1. 非纯问答任务执行期间，重要命令和文件变更写 Raw event。
2. final answer 前调用 `session-end`。
3. 状态变化时调用 `snapshot`。
4. 漏记时下一轮可调用 `codex-import --dry-run` 和实际导入。

### 6.2 Claude

继续使用 `.claude/settings.local.json` hook，但增强失败可见性。

必须改造：

- `run_obs_mem` 不再静默丢弃所有错误。
- hook 失败写入诊断日志：

```text
99-系统记录/Logs/YYYY-MM-DD-hook.log
```

日志字段：

- timestamp
- hook event
- cwd
- project
- vault
- command
- exit code
- redacted stderr

### 6.3 外部项目

外部项目必须添加：

```json
{"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
```

无配置时不得自动猜测写入 Knowledge vault。

## 7. 首页与模板

### 7.1 Home.md

`Home.md` 应变成全局 dashboard，包含：

- 最近项目状态
- 最近报错解决
- 最近工具配置
- 最近项目变更
- 待整理候选
- 高频复用手册
- `doctor/status/search` 命令入口

### 7.2 00-总览

建议文件：

```text
00-总览/Home.md
00-总览/项目索引.md
00-总览/分类说明.md
00-总览/待整理队列.md
```

### 7.3 95-模板

模板清单：

```text
95-模板/项目状态模板.md
95-模板/报错解决模板.md
95-模板/工具配置模板.md
95-模板/项目变更模板.md
95-模板/想法碰撞模板.md
95-模板/学习记录模板.md
95-模板/复用手册模板.md
95-模板/协作上下文模板.md
95-模板/待整理候选模板.md
```

旧 `80-Templates` 中的 PKM 模板归档或标记历史，不作为默认入口。

## 8. 迁移方案

### 阶段 1：文档收敛

修改：

- `README.md`
- `AGENTS.md`
- `Home.md`
- `.codex/README.md`
- `.codex/CODEX_APP_CUSTOM_INSTRUCTIONS.md`
- `CLAUDE.md`

目标：全部说明 Knowledge 是本地 Agent 知识库，不再描述为个人 PKM。

### 阶段 2：迁移清单

生成清单文件：

```text
99-系统记录/Migration/2026-05-08-migration-plan.md
```

列出：

- 当前路径
- 目标路径
- 操作：保留、迁移、归档、转写、删除候选
- 风险
- 是否需要用户确认

### 阶段 3：新路径写入

改造 `obs-mem`：

- 新写入走新路径。
- 旧路径只读兼容。
- 单测覆盖新旧路径。

### 阶段 4：诊断能力

实现：

- `doctor`
- `status`
- `--version`
- Claude hook 诊断日志

### 阶段 5：搜索和模板

实现：

- search 默认人工语义层。
- `--system`
- `--all-vault`
- `--project`
- `--global`
- `95-模板`

### 阶段 6：Codex 补偿导入

实现：

- `codex-import --dry-run`
- `codex-import --latest`
- `codex-import --session`
- 去重机制

### 阶段 7：历史迁移

执行前必须先给用户展示迁移清单。

迁移映射：

| 旧路径 | 新路径 |
| --- | --- |
| `70-Agent-Memory/Sessions` | `99-系统记录/Sessions` |
| `70-Agent-Memory/Raw` | `99-系统记录/Raw` |
| `70-Agent-Memory/Distilled` | `90-待整理/Distill-Candidates` |
| `70-Agent-Memory/Projects` | `10-项目状态` |
| `70-Agent-Memory/Incidents` | `20-报错解决` |
| `70-Agent-Memory/Skills` | `70-复用手册` |
| `70-Agent-Memory/Personal` | `80-协作上下文` |
| `80-Templates/Agent*.md` | `95-模板` |
| PKM templates | `99-系统记录/Archive/Templates` 或迁出 |

## 9. 测试计划

### 单元测试

更新 `/Users/dkx/Documents/Workplace/Knowledge/.codex/tests/test_obs_mem.py`。

覆盖：

- project/vault/workspace/repo 解析。
- Raw event 写入 `99-系统记录/Raw`。
- session-end 写入 `99-系统记录/Sessions`。
- session-end 生成人工语义笔记。
- snapshot 写入 `10-项目状态`。
- search 默认排除 `99-系统记录`。
- search `--system` 包含 `99-系统记录`。
- search `--project` 过滤项目。
- search `--global` 搜索 `scope: global`。
- distill 写入 `90-待整理/Distill-Candidates`。
- 旧路径读取兼容。
- malformed `.agent-memory.json` 清晰失败。
- redaction 保持有效。

### 集成测试

场景：

1. Workplace 根目录任务。
2. Workplace 子项目 `ProjectAlpha`。
3. Workplace 子项目 `ProjectBeta`。
4. 外部临时项目加 `.agent-memory.json`。
5. Claude hook stdin 模拟。
6. hook 失败模拟。
7. codex-import dry-run。

### 验证命令

```bash
python3 /Users/dkx/Documents/Workplace/Knowledge/.codex/tests/test_obs_mem.py
python3 -m py_compile /Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem /Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py
python3 -m json.tool /Users/dkx/Documents/Workplace/.claude/settings.local.json
```

## 10. 验收标准

- 新目录结构存在。
- 新 README / AGENTS / Home 不再以 PKM 目录作为主工作流。
- `event` 新写入 `99-系统记录/Raw`。
- `session-end` 新写入 `99-系统记录/Sessions` 并生成人工语义笔记。
- `snapshot` 写入 `10-项目状态`。
- `distill` 写入 `90-待整理/Distill-Candidates`。
- search 默认不搜索 `99-系统记录`。
- search 支持 `--system`、`--all-vault`、`--project`、`--global`。
- `doctor` 能显示解析上下文和最近写入。
- `status --global` 能显示全局最近记录。
- Claude hook 失败有诊断日志。
- `codex-import --dry-run` 能预览且不写文件。
- `codex-import` 实际导入去重。
- 旧 `70-Agent-Memory` 路径仍可读取。
- 历史迁移前有清单。

## 11. 推荐实施顺序

1. 建立新目录、README、AGENTS、Home、模板。
2. 改 `obs-mem` 写入路径和数据模型。
3. 改 tests，确保新旧路径兼容。
4. 增加 `doctor/status/--version`。
5. 改 search 默认范围和过滤参数。
6. 增强 Claude hook 日志。
7. 增加 `codex-import`。
8. 生成迁移清单。
9. 用户确认后迁移历史内容。

