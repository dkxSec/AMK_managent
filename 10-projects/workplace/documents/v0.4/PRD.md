---
created: 2026-05-10
updated: 2026-05-10
type: prd
version: v0.4
status: draft
project: Workplace
tags:
  - agent-memory
  - knowledge-base
  - v0.4
---

# Agent Knowledge Base v0.4 — 产品需求文档（PRD）

> 上接 v0.3（project-first 三层架构 + obs-mem CLI），本版本围绕三个核心方向提升：**文档版本化管理**、**progress 可读性重构**、**多项目自动 hook 落地**。

---

## 一、背景与现状

v0.3 建立了 `10-projects/<project>/` 的项目优先架构，实现了：

- `status.md` → HOT 层快速接管
- `progress.md` → WARM 层变更时间线
- `changes/` → 单条变更记录
- `20-library/` → 跨项目经验沉淀
- `99-系统记录/` → Raw/Sessions 证据层

**现存问题**：

| 问题 | 来源 |
|------|------|
| 项目文档（PRD、设计文档、实施计划）没有统一落地位置，版本也无法追溯 | 用户反馈 + 现状观察 |
| `progress.md` 条目冗长、变更字段包含 JSON dump 和大段 raw text，在 Obsidian 里阅读体验差 | 截图可见 |
| 新项目（如 `tools`）接入后 hook 无法自动识别并建立文件夹结构 | 用户反馈 |

---

## 二、目标用户

- **主要用户**：本机所有 AI agent（Claude、Codex）共享此 vault 作为工作记忆
- **次要用户**：dkx（人类）在 Obsidian 中浏览和检索项目上下文

---

## 三、需求详述

### R1 — 项目文档版本化管理（Documents Layer）

#### R1.1 每个项目支持 `documents/` 子目录

```text
10-projects/<project>/
├── status.md
├── progress.md
├── rules.md
├── changes/
└── documents/          ← 新增
    ├── v0.1/
    │   ├── PRD.md
    │   └── project-design.md
    ├── v0.3/
    │   ├── PRD.md
    │   ├── project-design.md
    │   └── implementation-plan.md
    └── v0.4/
        ├── PRD.md          ← 本文件
        └── project-design.md
```

**规则**：
- 每个版本用独立子目录隔离，命名格式 `vX.Y`
- 同一版本内文档类型不限（PRD、设计文档、实施计划、ADR、规格书等）
- 文档 frontmatter 必须包含 `version`、`type`、`project` 字段
- 旧版本目录只读，不覆盖修改

#### R1.2 `init-project` 自动创建 `documents/` 目录

`obs-mem init-project <ProjectName>` 执行后，除现有的 `status.md / progress.md / rules.md / changes/` 外，额外创建：

```text
documents/
└── .gitkeep
```

#### R1.3 新增 `documents` 模板

在 `95-模板/` 下新增：
- `95-模板/project-prd.md`
- `95-模板/project-design.md`
- `95-模板/project-implementation-plan.md`
- `95-模板/project-adr.md`（Architecture Decision Record）

每个模板包含标准 frontmatter 和章节骨架。

#### R1.4 `status.md` 增加文档索引章节

在 `status.md` 末尾新增 `## 版本文档` 章节，列出当前版本下的文档 wiki-link：

```markdown
## 版本文档

当前版本：v0.4

- [[10-projects/workplace/documents/v0.4/PRD]]
- [[10-projects/workplace/documents/v0.4/project-design]]
- [[10-projects/workplace/documents/v0.4/implementation-plan]]
```

---

### R2 — progress.md 可读性重构

#### 问题分析

当前 progress.md 存在以下问题（截图可见）：

1. **变更字段塞原始 JSON**：Codex Stop hook 把整个 `suggestions` JSON 对象直接写入 `- **变更**:` 字段，导致条目极长且不可读
2. **重复条目**：同一 session 产生多条内容相同或高度重复的条目（图右栏显示大量"Codex 自动记录本轮响应结束"）
3. **字段无层级**：所有字段平铺，缺少视觉分组，Obsidian 折叠效果差
4. **文件字段冗长**：`- **文件**:` 包含绝对路径和大量逗号分隔文件名，难以一目了然

#### R2.1 progress 条目格式规范重构

新格式设计（利用 Obsidian callout 和折叠语法）：

```markdown
## 2026-05-10 19:01 — 统一 Knowledge 顶层目录编号化

> [!summary]- 概览
> **分类**: tooling | **Agent**: codex
> **影响文件**: `obs-mem`, `README.md`, `AGENTS.md`（共 12 个）

**变更摘要**: 将 `projects/` 迁移为 `10-projects/`，`library/` 迁移为 `20-library/`，同步路径常量、测试和文档。

- [[10-projects/workplace/changes/2026-05-10--numbered-projects-library-paths--workplace|📋 变更详情]]
- [[99-系统记录/Sessions/workplace/2026-05-10-numbered-projects-library-paths|🗂 Session 记录]]
```

**规则**：
- `## 标题行`：`YYYY-MM-DD HH:MM — <人类可读标题>`，标题应为一句话概括，**禁止写** "Codex 自动记录本轮响应结束"
- `> [!summary]-` callout（可折叠）：放置分类元数据和文件列表摘要
- **变更摘要**：一句话至两句话，纯自然语言，无 JSON
- 链接行：变更详情 + Session 链接

#### R2.2 Stop hook 摘要质量过滤

**问题根因**：Codex Stop hook 将 `last_assistant_message` 直接截取前 N 字作为变更摘要，当 assistant 消息是工具调用结果 JSON（如 `suggestions`）时写入脏内容。

**改进方案**：

1. **摘要提取优先级**：
   - 优先提取 `--summary` 明确传入的摘要
   - 其次从 `last_assistant_message` 中提取最后一个自然语言段落（跳过 JSON 块、代码块）
   - 兜底：写 `"本轮 Agent 响应结束（无明确摘要）"` 而非原始 JSON

2. **标题去噪**：
   - 若 `--slug` 未设置，从 message 中提取最后一个非空句子的前 20 字
   - 禁止标题等于 `"Codex 自动记录本轮响应结束"` — 这是 fallback 兜底值，需要更有语义的 slug

3. **去重保护**：
   - 若同一 `session_id` 已存在 progress 条目，Stop hook 跳过重复写入（当前同一 session 写了多次）

#### R2.3 `obs-mem status` 输出 progress 最近 5 条时格式对齐

`obs-mem status` 的 `recent changes:` 部分显示的条目标题应与 progress.md 新格式的 `## 标题行` 对齐。

---

### R3 — 多项目自动 Hook 落地与文件夹索引

#### R3.1 新项目自动识别与初始化

**用户场景**：用户新建 `/Users/dkx/Documents/Tools` 项目，打开 Codex/Claude 开始工作，运行完后希望知识自动记录到 vault 的 `10-projects/tools/` 并建好目录结构。

**当前问题**：
- 新项目根目录无 `.agent-memory.json`，导致 hook 回落到 `Workplace` 项目，污染 workplace 的 progress/changes
- `10-projects/tools/` 目录未初始化，写入时报错或写到错误路径

**解决方案**：

1. **`pre-init` 策略**（推荐）：
   - 在 hook 脚本中，检测到新项目 slug（无对应 `10-projects/<slug>/` 目录时），自动调用 `obs-mem init-project` 初始化
   - 此后正常写入，无需用户手动操作

2. **项目注册引导**：
   - `obs-mem doctor` 输出中，若检测到 cwd 对应的项目未注册，提示用户运行 `obs-mem init-project <name>` 并可选创建 `.agent-memory.json`

#### R3.2 `.agent-memory.json` 自动生成助手

新增 `obs-mem register` 命令（或 `init-project` 增加 `--register` 选项）：

```bash
obs-mem init-project Tools --workspace /Users/dkx/Documents/Tools --register
```

效果：
1. 创建 `10-projects/tools/` 目录结构
2. 在 `/Users/dkx/Documents/Tools/.agent-memory.json` 写入标准配置
3. 输出确认信息

#### R3.3 项目文件夹索引（`00-总览/项目索引.md` 增强）

当前项目索引为静态手写文件。改为**可由 `obs-mem` 自动维护**的格式：

```markdown
## 已注册项目

| 项目 | 目录 | 状态 | 最近更新 | 文档 |
|------|------|------|---------|------|
| Workplace | [[10-projects/workplace/status\|status]] | active | 2026-05-10 | [[10-projects/workplace/documents/v0.4/PRD\|PRD v0.4]] |
| Tools | [[10-projects/tools/status\|status]] | active | — | — |
```

新增 `obs-mem index-projects` 命令（或 `status --global` 的一部分）：
- 扫描 `10-projects/` 下所有子目录
- 读取各项目 `status.md` frontmatter
- 更新 `00-总览/项目索引.md` 的表格

#### R3.4 分类分级目录规范（Documents 扩展）

每个项目的 `documents/` 目录按版本+类型双轴组织：

```text
documents/
├── README.md              ← 列出各版本文档索引
├── v0.3/
│   ├── PRD.md
│   ├── project-design.md
│   └── implementation-plan.md
└── v0.4/
    ├── PRD.md             ← 本文件
    ├── project-design.md
    └── implementation-plan.md
```

`documents/README.md` 自动维护（`obs-mem` 在写入文档时更新）：

```markdown
# Workplace — 文档版本索引

| 版本 | 文档 | 创建时间 |
|------|------|---------|
| v0.4 | [[documents/v0.4/PRD]], [[documents/v0.4/project-design]] | 2026-05-10 |
| v0.3 | [[documents/v0.3/PRD]], [[documents/v0.3/project-design]], [[documents/v0.3/implementation-plan]] | 2026-05-10 |
```

---

## 四、非功能需求

| 项          | 要求                                                  |
| ---------- | --------------------------------------------------- |
| Python 兼容性 | 保持 Python 3.9 兼容（macOS 系统 Python）                   |
| 幂等性        | 所有 `init` / `register` 类操作重复执行无副作用                  |
| 向后兼容       | v0.3 写入路径（`changes/`、`progress.md`、`status.md`）行为不变 |
| 测试覆盖       | 每个新函数/命令有对应单测                                       |
| 文档         | README.md 更新，新命令加入常用命令列表                            |

---

## 五、不在本版本范围内

- 历史 session 批量迁移（已在 v0.3 Phase 5 完成）
- `--capture-diff` 文件内容快照（已在 v0.3 Phase 3 定义，待实施）
- Obsidian 插件开发
- 多机同步

---

## 六、验收标准

| # | 验收项 |
|---|--------|
| A1 | `obs-mem init-project <name>` 创建 `10-projects/<name>/documents/` 目录 |
| A2 | `10-projects/workplace/documents/v0.4/` 存在 PRD.md 等文档文件 |
| A3 | `status.md` 包含 `## 版本文档` 章节及 wiki-link |
| A4 | `progress.md` 新条目使用 callout 格式，**变更**字段无原始 JSON |
| A5 | Stop hook 对 suggestions JSON 消息产生的条目标题有语义（不为"Codex 自动记录本轮响应结束"） |
| A6 | `obs-mem init-project Tools --workspace /Users/dkx/Documents/Tools --register` 成功创建目录并写 `.agent-memory.json` |
| A7 | `00-总览/项目索引.md` 表格包含 Tools 项目行 |
| A8 | 全量单测通过：`python3 .codex/tests/test_obs_mem.py` |
| A9 | `obs-mem doctor` 对新项目输出正确状态 |

---

## 七、依赖

- v0.3 obs-mem CLI（已完成）
- Obsidian Callout 语法（v1.0+，已接入）
- Obsidian CLI（已接入）
- Python 3.9（系统 Python）
- fcntl（Unix only，已在 v0.3 使用）

---

## 八、参考

- [[99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-design-doc|v0.3 设计文档]]
- [[99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-implementation-plan|v0.3 实施计划]]
- [[10-projects/workplace/status|Workplace 当前状态]]
- [[10-projects/workplace/progress|Workplace 变更日志]]
