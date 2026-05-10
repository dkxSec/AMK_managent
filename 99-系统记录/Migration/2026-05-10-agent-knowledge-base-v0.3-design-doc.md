---
created: 2026-05-10
updated: 2026-05-10
type: design-doc
status: draft
tags:
  - agent-memory
  - architecture
  - design
project: Workplace
---

# Agent Knowledge Base v0.3 — 项目设计文档

## 1. 背景与动机

### 1.1 现状诊断

当前 Knowledge vault (v0.2) 采用 **分类优先** 架构：

```
Knowledge/
├── 10-项目状态/workplace/Status.md
├── 20-报错解决/workplace/...
├── 30-工具配置/workplace/...
├── ...
├── 99-系统记录/
│   ├── Raw/workplace/YYYY-MM-DD.jsonl
│   └── Sessions/workplace/YYYY-MM-DD-slug.md
```

每条记录按语义类别（报错、配置、变更…）分到对应编号目录，项目仅作为子目录或 frontmatter 元数据。这种组织在记录量少时清晰，但随着项目增多暴露了以下问题：

| 痛点 | 表现 |
|------|------|
| **项目上下文碎片化** | 一个项目的报错、配置、变更分散在 5+ 个顶层目录，新线程接管时需要跨目录搜索拼凑全貌 |
| **缺少变更时间线** | 没有单一入口查看某个项目"发生了什么"的时间顺序 |
| **变更不可逆** | 记录只写结论不留原始内容，无法回溯或回滚 |
| **项目状态缺少标准化** | status.md 模板过于简略，不同 agent 写出的状态文件差异大 |
| **跨项目知识沉默** | 在 A 项目踩的坑到 B 项目还会再踩，缺少显式的跨项目经验提炼 |

### 1.2 目标

将 Knowledge vault 从 **分类优先** 演进到 **项目优先 + 跨项目经验库**，同时保留系统记录层的 Raw/Session 完整性。

---

## 2. 需求范围

### R1 — 项目优先组织（Project-first hierarchy）

**目标**：以项目为第一层级组织知识，agent 产生的记录自动路由到所属项目。

- 新增 `10-projects/` 顶层目录，每个项目一个子目录。
- 现有 `.agent-memory.json` 项目解析链路保持不变，路由结果直接决定记录写入的项目目录。
- 旧的 `10-项目状态` ~ `90-待整理` 编号目录逐步收敛为跨项目经验库和全局笔记的容器，不再作为项目级记录的主入口。

### R2 — 项目变更日志 progress.md

**目标**：每个项目维护一份按时间倒序的 changelog，作为该项目全部变更的主索引。

- 文件位置：`10-projects/<project>/progress.md`
- 每条记录包含精确时间戳（`YYYY-MM-DD HH:MM`）、变更摘要、涉及的文件/功能、指向详细变更记录的 wiki-link。
- `session-end` 和手动 `event` 写入时自动在 progress.md 头部追加条目。
- 支持按日期范围和关键词过滤浏览。

### R3 — 带源文件备份的详细变更记录

**目标**：每条变更记录包含修改前后的原始内容，支持人工回溯和回滚。

- 文件命名：`YYYY-MM-DD--<slug>--<project>.md`（沿用现有风格）
- 记录结构包含：背景、修改前内容（代码块或引用块）、修改后内容、操作日志、验证、结论。
- 对于配置文件、脚本等关键文件，`obs-mem` 在写入记录时自动捕获 `git diff` 或文件快照。
- 变更记录存放于 `10-projects/<project>/changes/` 子目录。

### R4 — 项目状态文件 status.md

**目标**：标准化的活文档描述项目当前状态，使不同 agent 可快速接管。

- 文件位置：`10-projects/<project>/status.md`
- 标准章节：项目概述、技术栈、目录结构、运行方式、当前状态、已知问题、下一步行动、关键联系人/依赖。
- `snapshot` 命令更新此文件，保留章节结构只覆盖可变内容。
- Frontmatter 包含 `last_agent`、`last_updated`、`health` 字段。

### R5 — 原始会话日志保留

**目标**：Raw events 和 Session notes 继续保留，作为不可变的审计层。

- Raw JSONL 继续写入 `99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl`（不变）。
- Session notes 继续写入 `99-系统记录/Sessions/<project>/`（不变）。
- 新增：session-end 完成后自动在 `10-projects/<project>/progress.md` 插入一条带 wiki-link 的索引条目。

### R6 — 跨项目经验库（Experience Library）

**目标**：在 vault 根目录维护一个从多项目经验中提炼的可复用知识库。

- 顶层目录 `20-library/` 替代原有的编号分类作为跨项目知识的主入口。
- 子目录按知识类型组织：

  ```
  20-library/
  ├── errors/        # 跨项目报错模式与解法
  ├── patterns/      # 可复用架构/代码/配置模式
  ├── playbooks/     # SOP、检查清单、排障手册
  ├── tooling/       # 工具配置最佳实践
  └── decisions/     # 重大技术决策记录 (ADR 风格)
  ```

- `distill` 命令增强：从多个项目的 session/变更记录中提取共性，生成候选条目到 `20-library/` 对应子目录。
- 每条经验笔记包含：来源项目列表、触发场景、解法/模式、适用条件、反例/边界。
- 全局搜索 (`obs-mem search`) 默认同时搜项目记录和经验库。

### R7 — 借鉴主流 Agent Memory 系统

**目标**：参考业界实践优化设计。

参考体系与借鉴点：

| 系统 | 核心模式 | 本项目借鉴 |
|------|----------|-----------|
| **MemGPT / Letta** | 分层记忆（核心/归档/召回），按关联度主动加载上下文 | 采用三层架构：hot (status.md) → warm (progress.md + changes) → cold (Raw/Sessions)；agent 接管时按层级逐步加载 |
| **Claude Memory** | 短期对话 + 持久化 memory artifacts，用户可编辑 | status.md 作为可编辑的持久记忆；progress.md 作为事件流；经验库作为长期知识 |
| **Cursor Rules** | `.cursorrules` 项目级规则文件，agent 启动时自动加载 | 每个项目的 status.md 和 `.agent-memory.json` 起类似作用；新增 `10-projects/<project>/rules.md` 存放项目级 agent 行为规则 |
| **Hermes / Reflexion** | 反思循环：执行 → 评估 → 记忆写入 → 下次改进 | `session-end` + `distill` 构成反思闭环；经验库条目标注来源和触发条件 |
| **OpenDevin / SWE-Agent** | 结构化工作记录 + 任务状态机 | progress.md 记录每步操作和状态转换；status.md 维护任务状态 |

---

## 3. 架构设计

### 3.1 目录结构（v0.3 目标态）

```
Knowledge/
│
├── 10-projects/                          # ★ 新增：项目优先层
│   ├── workplace/
│   │   ├── status.md                  # R4 - 项目状态
│   │   ├── progress.md                # R2 - 变更日志
│   │   ├── rules.md                   # R7 - 项目级 agent 规则
│   │   └── changes/                   # R3 - 详细变更记录
│   │       ├── 2026-05-10--codex-dual-track-config--workplace.md
│   │       └── ...
│   │   ├── status.md
│   │   ├── progress.md
│   │   ├── rules.md
│   │   └── changes/
│       └── ...
│
├── 20-library/                           # ★ 新增：跨项目经验库 (R6)
│   ├── errors/
│   ├── patterns/
│   ├── playbooks/
│   ├── tooling/
│   └── decisions/
│
├── 99-系统记录/                        # 保留：不可变审计层 (R5)
│   ├── Raw/<project>/YYYY-MM-DD.jsonl
│   ├── Sessions/<project>/YYYY-MM-DD-slug.md
│   ├── Logs/
│   └── Migration/
│
├── 00-总览/                           # 保留：全局索引与仪表板
│   ├── Home.md
│   ├── 分类说明.md                     # 更新为新架构说明
│   └── 项目索引.md                     # 更新为 10-projects/ 索引
│
├── 90-待整理/                         # 保留：暂存区
│
├── 95-模板/                           # 保留：模板目录
│
├── 70-Agent-Memory/                   # 冻结：历史兼容只读
│
├── 10~80 编号目录/                     # 过渡期保留，新记录不再写入
│                                       # 迁移完成后归档或合并到 20-library/
│
├── README.md                          # 更新：指向新架构
├── AGENTS.md                          # 更新：新行为规则
├── Home.md                            # 更新：vault 首页
└── .codex/
    ├── bin/obs-mem                     # 升级到 v0.3
    └── tests/test_obs_mem.py
```

### 3.2 三层记忆模型

借鉴 MemGPT 的分层思路，将知识按"热度"分三层：

```
┌─────────────────────────────────────────────────────────┐
│  HOT — 10-projects/<project>/status.md                     │
│  Agent 接管时第一个读取。包含当前状态、已知问题、下一步。  │
│  体积小（< 200 行），由 snapshot 命令维护。               │
├─────────────────────────────────────────────────────────┤
│  WARM — 10-projects/<project>/progress.md + changes/       │
│  需要了解近期发生了什么时查阅。按时间倒序的变更索引 +      │
│  带源文件备份的详细记录。                                 │
│  + 20-library/ 跨项目经验（按需检索）                       │
├─────────────────────────────────────────────────────────┤
│  COLD — 99-系统记录/Raw + Sessions                      │
│  完整的不可变审计日志。通常只在排查问题或做 distill 时访问。│
└─────────────────────────────────────────────────────────┘
```

**Agent 接管协议**：

1. 读 `README.md` → 了解 vault 结构和 obs-mem 用法
2. 读 `10-projects/<project>/status.md` → 了解项目当前状态（HOT 层）
3. 按需读 `10-projects/<project>/progress.md` 最近 N 条 → 了解近期变更（WARM 层）
4. 按需 `obs-mem search` → 检索特定问题（跨层）
5. 按需读 `99-系统记录/Sessions/` → 查原始日志（COLD 层）

### 3.3 数据流

```
Agent 工作中
    │
    ├─── obs-mem event ──────────→ 99-系统记录/Raw/<proj>/YYYY-MM-DD.jsonl
    │
    ├─── obs-mem session-end ───→ 99-系统记录/Sessions/<proj>/YYYY-MM-DD-slug.md
    │                            → 10-projects/<proj>/progress.md  (追加索引条目)
    │                            → 10-projects/<proj>/changes/YYYY-MM-DD--slug--proj.md
    │                               (含修改前/后内容)
    │
    ├─── obs-mem snapshot ──────→ 10-projects/<proj>/status.md  (覆盖更新)
    │
    └─── obs-mem distill ──────→ 20-library/  (候选经验条目，待人工复核)
                                → 90-待整理/  (不确定分类的候选)
```

---

## 4. 模块边界

### 4.1 obs-mem CLI 变更清单

| 命令 | 现有行为 | v0.3 变更 |
|------|---------|----------|
| `event` | 写 JSONL 到 Raw | **不变** |
| `session-end` | 写 Session note + 语义笔记到编号目录 | 语义笔记改写到 `10-projects/<proj>/changes/`；自动追加 progress.md 条目；变更记录模板增加"修改前/后"章节 |
| `snapshot` | 写 `10-项目状态/<proj>/Status.md` | 改写到 `10-projects/<proj>/status.md`；扩展模板章节 |
| `distill` | 写到 `90-待整理/Distill-Candidates/` | 增加输出到 `20-library/` 的能力；增加跨项目聚合模式 |
| `search` | 搜编号目录语义层 | 默认同时搜 `10-projects/` 和 `20-library/`；`--system` 搜 Raw/Sessions；`--legacy` 搜旧编号目录 |
| `doctor` | 检查目录和配置 | 增加检查 `10-projects/` 目录完整性（status.md、progress.md 是否存在） |
| `status` | 显示项目状态 | 输出增加 progress.md 最近 5 条和 changes/ 文件计数 |
| `init-project` | **不存在** | ★ 新增：初始化 `10-projects/<proj>/` 目录结构（status.md、progress.md、rules.md、changes/） |
| `migrate-project` | **不存在** | ★ 新增：将编号目录中的项目子目录记录迁移到 `10-projects/<proj>/changes/`；更新 wiki-links |

### 4.2 Hook 变更

| Hook | 现有行为 | v0.3 变更 |
|------|---------|----------|
| Claude `Stop` | event + snapshot + session-end | session-end 新增 `--capture-diff` 自动抓取 git diff 写入变更记录 |
| Claude `PostToolUse` | event (file_change) | 增加收集修改前文件内容到临时缓存，供 session-end 使用 |
| Claude `SessionEnd` | event + snapshot + session-end | 同 Stop，确保 progress.md 更新 |
| Codex `Stop` | event + session-end | 同上变更 |

### 4.3 模板系统

| 模板 | 用途 |
|------|------|
| `95-模板/project-status.md` | status.md 标准模板（R4） |
| `95-模板/project-progress-entry.md` | progress.md 单条条目模板（R2） |
| `95-模板/change-record.md` | 详细变更记录模板，含修改前/后章节（R3） |
| `95-模板/library-entry.md` | 经验库条目模板（R6） |
| `95-模板/project-rules.md` | 项目级 agent 规则模板（R7） |

---

## 5. 关键数据模型

### 5.1 progress.md 格式

```markdown
---
created: 2026-05-10
updated: 2026-05-10
type: progress
project: workplace
---

# Workplace 变更日志

<!-- 新条目追加到此行下方 -->

## 2026-05-10 15:30 — Codex 双轨配置方案

- **变更**: 确定 Codex.app 和 CLI 都走 jmrai 中转站
- **文件**: `~/.codex/config.toml`, `~/.codex-cli/config.toml`, `~/.zshrc`
- **详情**: [[10-projects/workplace/changes/2026-05-10--codex-dual-track-config--workplace]]
- **Session**: [[99-系统记录/Sessions/workplace/2026-05-10-codex-dual-track-config]]
- **Agent**: codex | **分类**: tooling

---

## 2026-05-10 10:00 — Agent Memory README 接管指南

- **变更**: 将 Knowledge/README.md 扩展为新线程接管指南
- **文件**: `Knowledge/README.md`
- **详情**: [[10-projects/workplace/changes/2026-05-10--agent-memory-readme--workplace]]
- **Session**: [[99-系统记录/Sessions/workplace/2026-05-10-agent-memory-readme-handoff-guide]]
- **Agent**: codex | **分类**: documentation

---
```

### 5.2 变更记录格式（change record）

```markdown
---
created: 2026-05-10
updated: 2026-05-10
type: change-record
status: completed
tags:
  - tooling
  - codex
project: workplace
files_changed:
  - ~/.codex/config.toml
  - ~/.codex-cli/config.toml
---

# Codex 双轨配置方案 — 2026-05-10

## 背景

Codex.app 用官方 ChatGPT 账号登录后发现仍然走中转站...

## 修改前

### ~/.codex/config.toml

​```toml
# 修改前完整内容或关键片段
model = "gpt-5.5"
# ...
​```

### ~/.codex-cli/config.toml

​```toml
# 文件不存在（新建）
​```

## 修改后

### ~/.codex/config.toml

​```toml
model = "gpt-5.5"
openai_base_url = "https://jmrai.net/v1"
api_key = "sk-****"
# ...
​```

### ~/.codex-cli/config.toml

​```toml
model = "gpt-5.4"
openai_base_url = "https://jmrai.net/v1"
# ...
​```

## 操作记录

| 时间 | 操作 | 结果 |
|------|------|------|
| 15:00 | 创建 ~/.codex-cli/ | ✅ |
| 15:10 | 尝试移除中转配置 | ❌ Codex.app 自动恢复 |
| 15:20 | 决策：两边都走中转 | ✅ 确认 |

## 验证

​```bash
codex --version  # 确认 CLI 可用
cat ~/.codex/config.toml  # 确认配置
​```

## 结论

两边都走中转站，不再尝试官方账号登录。
```

### 5.3 status.md 标准化格式

```markdown
---
created: 2026-05-10
updated: 2026-05-10
type: project-status
status: active
project: workplace
workspace: /Users/dkx/Documents/Workplace
repo: Workplace
last_agent: claude
health: green
---

# Workplace 项目状态

## 概述

本机所有项目共享的 Agent 知识库...

## 技术栈

- Obsidian vault (Markdown + YAML frontmatter + wiki-links)
- obs-mem CLI (Python 3)
- Claude Code hooks / Codex Stop hook
- Git

## 关键路径

| 资源 | 路径 |
|------|------|
| Vault | `/Users/dkx/Documents/Workplace/Knowledge` |
| CLI | `.codex/bin/obs-mem` |
| Claude hooks | `.claude/hooks/agent-memory.py` |
| Codex hooks | `~/.codex/hooks/obs_mem_session_end.py` |

## 运行方式

​```bash
obs-mem doctor
obs-mem status --global
python3 .codex/tests/test_obs_mem.py
​```

## 当前状态

Agent 记忆库 v0.2 → v0.3 迁移中。新架构采用 project-first 组织...

## 已知问题

- [ ] 编号目录中的历史记录待迁移到 10-projects/

## 下一步行动

- [ ] 执行 migrate-project workplace
- [ ] 更新 Claude/Codex hooks 适配新路径

## 依赖与接口

- 所有 Workplace 子项目通过 `.agent-memory.json` 接入
- Claude hooks 和 Codex hooks 读取此 vault
```

### 5.4 经验库条目格式

```markdown
---
created: 2026-05-10
type: library-entry
category: errors
tags:
  - api
  - auth
source_projects:
  - workplace
---

# API 中转站 401 错误排查模式

## 触发场景

使用第三方 API 中转站时，同时配置了 `base_url` 和 OAuth 登录...

## 解法

1. 确认认证方式只选一种：API key 或 OAuth，不能混用
2. 如果 base_url 被硬编码，OAuth token 不会被使用
3. ...

## 适用条件

- 任何使用 OpenAI 兼容 API 的工具（Codex、Cursor、Continue 等）
- 中转站 + 官方账号共存场景

## 反例 / 边界

- 如果中转站本身支持 OAuth 转发则不适用

## 来源

- [[10-projects/workplace/changes/2026-05-10--codex-dual-track-config--workplace]]
```

---

## 6. 技术选型

### 6.1 保持不变

| 技术 | 理由 |
|------|------|
| **Python 3 单文件 CLI** | obs-mem 已验证可用，无外部依赖，macOS 自带 Python |
| **Markdown + YAML frontmatter** | Obsidian 原生支持，人类可读可编辑 |
| **JSONL 原始日志** | 追加写入高效，结构化便于程序读取 |
| **Git 版本控制** | vault 本身是 git repo，变更可追溯 |
| **Wiki-links `[[...]]`** | Obsidian 图谱导航，文件重命名自动更新 |

### 6.2 新增 / 调整

| 技术 | 用途 | 理由 |
|------|------|------|
| **git diff 捕获** | session-end 时自动抓取工作目录 diff | 实现 R3 源文件备份，无额外依赖 |
| **文件快照缓存** | PostToolUse hook 在修改前缓存文件内容到 `/tmp/` | 为不在 git 管理下的文件提供修改前备份 |
| **progress.md 原子追加** | 在文件头部 marker 后插入新条目 | 实现 R2 时间线，用 Python 文件操作即可 |
| **Jinja2-style 模板**（可选） | 生成 status.md、change record 时填充模板 | 替代当前硬编码的 f-string；如引入依赖不接受则继续用 f-string |

### 6.3 明确不引入

| 技术 | 理由 |
|------|------|
| 数据库 (SQLite/Postgres) | 增加复杂度，Markdown + JSONL 已满足需求 |
| 向量检索 / embeddings | 当前规模下全文搜索足够，未来可作为 v0.4 考虑 |
| Web UI | Obsidian 已提供可视化，无需额外 UI |
| Node.js / Rust 重写 | Python 单文件足够，不增加工具链 |

---

## 7. 迁移策略

### 7.1 原则

- **渐进式**：不一次性重写，分阶段迁移。
- **向后兼容**：旧路径保留别名或 symlink，搜索默认包含新旧路径。
- **可回滚**：每步迁移前 git commit，出问题可 reset。
- **不丢数据**：只复制/移动，不删除源文件（在迁移验证通过前）。

### 7.2 阶段计划

```
Phase 1 — 基础结构 (本次)
├── 创建 10-projects/ 和 20-library/ 目录
├── 实现 obs-mem init-project 命令
├── 更新 session-end 写入路径和 progress.md 追加逻辑
├── 更新 snapshot 写入路径
└── 更新 search 默认搜索范围

Phase 2 — 变更记录增强
├── 实现 --capture-diff 标志
├── 更新 Claude/Codex hooks 收集修改前内容
├── 更新变更记录模板含修改前/后章节
└── 手动迁移 1-2 个现有变更记录作为示例

Phase 3 — 历史迁移
├── 实现 obs-mem migrate-project 命令
├── 将编号目录中的项目子目录迁移到 10-projects/
├── 生成 progress.md 历史条目（从 Sessions 反向构建）
├── 更新 wiki-links
└── 验证搜索和导航

Phase 4 — 经验库
├── 增强 distill 命令支持跨项目聚合
├── 手动创建 3-5 条种子经验条目
├── 更新搜索包含 20-library/
└── 编写经验库贡献指南

Phase 5 — 清理
├── 编号目录归档或合并残余内容
├── 更新 README.md、AGENTS.md、Home.md
├── 全量回归测试
└── 版本标记 v0.3
```

---

## 8. 兼容性与风险

| 风险 | 影响 | 缓解 |
|------|------|------|
| 编号目录路径硬编码在多处 | hooks、模板、文档中的路径失效 | Phase 1 先做双写（新旧路径都写），Phase 3 统一切换 |
| progress.md 并发写入 | 多个 agent 同时追加可能冲突 | 使用 file lock（`fcntl.flock`）；JSONL 原始日志不受影响 |
| 变更记录体积增大 | 带源文件备份的记录可能很大 | 限制快照行数（默认前后各 50 行）；大文件只记录 diff 不记录全文 |
| wiki-link 断裂 | 迁移文件后旧链接失效 | migrate-project 自动扫描和更新引用 |
| 旧版 obs-mem 不兼容 | Codex/Claude hooks 可能调用旧版 | 版本号校验 + 向后兼容的命令参数 |

---

## 9. 测试策略

| 层级 | 范围 | 工具 |
|------|------|------|
| 单元测试 | obs-mem 各命令的路径生成、模板渲染、progress.md 追加 | `test_obs_mem.py` 扩展 |
| 集成测试 | session-end → Raw + Session + progress.md + change record 全链路 | 新测试文件或扩展现有 |
| Hook 测试 | Claude hook / Codex hook 调用 obs-mem v0.3 命令 | 模拟 hook payload |
| 迁移测试 | migrate-project 对编号目录的迁移正确性 | dry-run 模式 + diff 验证 |
| 搜索测试 | search 在新目录结构下的覆盖率 | 已知关键词断言 |

验证清单（每个 Phase 完成后运行）：

```bash
# 1. 单测全通过
python3 /Users/dkx/Documents/Workplace/Knowledge/.codex/tests/test_obs_mem.py

# 2. CLI 语法检查
python3 -m py_compile /Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem

# 3. Hook 语法检查
python3 -m py_compile /Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py
/usr/bin/python3 -m py_compile /Users/dkx/.codex/hooks/obs_mem_session_end.py

# 4. doctor 通过
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
obs-mem doctor

# 5. 搜索覆盖验证
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
obs-mem search "codex" --all-vault | head -20
```

---

## 10. 验收标准

- [ ] `obs-mem init-project <name>` 可正确创建 `10-projects/<name>/` 含 status.md、progress.md、rules.md、changes/
- [ ] `obs-mem session-end` 自动追加 progress.md 条目并生成变更记录到 `10-projects/<proj>/changes/`
- [ ] 变更记录包含修改前和修改后内容（至少对 git tracked 文件）
- [ ] `obs-mem snapshot` 写到 `10-projects/<proj>/status.md`，保留标准章节结构
- [ ] `obs-mem search` 默认搜索 `10-projects/` + `20-library/`
- [ ] `obs-mem distill` 可输出到 `20-library/`
- [ ] 现有 Raw/Sessions 路径不变，写入行为不受影响
- [ ] 全部单测通过，hooks py_compile 通过，doctor 通过
- [ ] 至少 1 个项目完成从编号目录到 `10-projects/` 的迁移
- [ ] `20-library/` 至少包含 3 条种子经验条目

---

## 11. 术语表

| 术语 | 含义 |
|------|------|
| HOT 层 | `10-projects/<proj>/status.md` — agent 接管时首先读取的项目快照 |
| WARM 层 | `10-projects/<proj>/progress.md` + `changes/` + `20-library/` — 近期变更和可复用经验 |
| COLD 层 | `99-系统记录/Raw` + `Sessions` — 不可变原始日志 |
| 变更记录 | 一次具体变更的详细文档，含修改前/后内容 |
| 经验条目 | 从多项目经验提炼的可复用知识 |
| progress.md | 项目级变更时间线索引 |
| status.md | 项目级可编辑状态快照 |
| rules.md | 项目级 agent 行为规则 |
