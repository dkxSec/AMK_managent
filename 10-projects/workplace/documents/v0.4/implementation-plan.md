---
created: 2026-05-10
updated: 2026-05-10
type: implementation-plan
version: v0.4
status: draft
project: Workplace
tags:
  - agent-memory
  - knowledge-base
  - v0.4
---

# Agent Knowledge Base v0.4 — 实施计划

> 对应 PRD v0.4 和设计文档 v0.4。任务编号格式：`T-<Phase>.<序号>`。

---

## Phase 1 — Documents 层：目录结构与模板

**目标**：在 `init-project` 中落地 `documents/` 目录，新增 4 个模板，更新 `status.md` 版本文档章节。

| 任务 | 描述 | 验收 |
|------|------|------|
| T-1.1 | 修改 `ensure_project_dirs()` — 新增 `documents/` 目录 + `.gitkeep` | `init-project` 后 `documents/` 存在 |
| T-1.2 | 新增 `_ensure_documents_readme(vault, project)` — 创建 `documents/README.md`（幂等） | README.md 含正确表头，重复调用不报错 |
| T-1.3 | 新增 `update_documents_readme(vault, project, version, doc_names, date)` — 追加版本行 | 新版本行出现，已有版本不重复 |
| T-1.4 | 新增 `update_status_version_docs(vault, project, version, docs)` — 写/更新 `status.md` 的 `## 版本文档` 章节 | status.md 末尾含 wiki-link 列表 |
| T-1.5 | `cmd_init_project()` 调用 T-1.1 / T-1.2 | `init-project Foo` 完整建目录 |
| T-1.6 | 新增 `95-模板/project-prd.md` — frontmatter + 标准章节骨架 | 模板可用，frontmatter 含 type/version/project |
| T-1.7 | 新增 `95-模板/project-design.md` | 同上 |
| T-1.8 | 新增 `95-模板/project-implementation-plan.md` | 同上 |
| T-1.9 | 新增 `95-模板/project-adr.md` | 同上 |
| T-1.10 | 单测：`test_ensure_project_dirs_creates_documents` | 断言 `documents/` 和 `.gitkeep` 存在 |
| T-1.11 | 单测：`test_documents_readme_created_on_init` | 断言 README.md 存在且含表头 |
| T-1.12 | 单测：`test_update_documents_readme_adds_row` | 验证版本行写入 |
| T-1.13 | 单测：`test_update_documents_readme_idempotent` | 同版本重复调用不新增行 |

**Phase 1 验收**：`obs-mem init-project TestProject` → `10-projects/testproject/documents/README.md` 存在 + `95-模板/project-prd.md` 存在 + 全量单测通过。

---

## Phase 2 — progress.md 格式重构

**目标**：重构 `append_progress_entry()` 为 callout 格式，新增去重保护，文件列表摘要化。

| 任务 | 描述 | 验收 |
|------|------|------|
| T-2.1 | 重构 `append_progress_entry()` — 输出新 callout 格式（`> [!summary]-`） | 写入后 progress.md 含 callout 块 |
| T-2.2 | 新增 `files` 参数 — 文件名摘要（≤3 个直接列出，>3 个写"共 N 个"） | 文件字段格式正确 |
| T-2.3 | 新增 `session_id` 参数 + `_progress_has_session()` 去重检查 | 同 session_id 第二次调用返回 False，不写入 |
| T-2.4 | 去重标记设计：在 callout 中嵌入 `<!-- session_id:xxx -->` HTML 注释 | grep 可检测到标记，Obsidian 不可见 |
| T-2.5 | `append_progress_entry()` 返回值改为 `bool`（True=写入，False=跳过） | 调用方可判断是否实际写入 |
| T-2.6 | 保持函数向后兼容：`files`/`session_id`/`change_slug`/`session_slug` 均为可选参数 | 现有 12 个测试继续通过（不改参数顺序） |
| T-2.7 | `obs-mem status` 输出的 `recent changes:` 与新格式 `## 标题行` 对齐 | status 命令输出标题可读 |
| T-2.8 | 单测：`test_progress_callout_format` — 断言含 `> [!summary]-` 和 `**变更摘要**` | 通过 |
| T-2.9 | 单测：`test_progress_dedup_by_session_id` — 两次写入同 session_id 仅一条记录 | 通过 |
| T-2.10 | 单测：`test_progress_files_summary_short` — ≤3 个文件直接列出 | 通过 |
| T-2.11 | 单测：`test_progress_files_summary_long` — >3 个文件显示"共 N 个" | 通过 |

**Phase 2 验收**：新写入 progress.md 条目使用 callout 格式，同 session_id 无重复条目，`- **变更**:` 字段无原始 JSON，全量单测通过。

---

## Phase 3 — Stop Hook 摘要质量改进

**目标**：改进 Codex Stop hook 和 Claude hook 的摘要提取逻辑，消除 JSON 污染和噪音标题。

| 任务 | 描述 | 验收 |
|------|------|------|
| T-3.1 | 新增 `extract_summary(message: str) -> str` — 移除代码块/JSON 块，取最后自然语言段落 | JSON 消息输出非 JSON 文本 |
| T-3.2 | 新增 `extract_title(message: str, slug: str) -> str` — slug 优先，fallback 取首句 ≤30 字 | 标题不为 "Codex 自动记录本轮响应结束" |
| T-3.3 | 修改 Codex Stop hook (`obs_mem_session_end.py`) — 调用 `extract_summary` / `extract_title` | 模拟 JSON payload 后标题和摘要可读 |
| T-3.4 | 修改 Claude hook (`agent-memory.py`) — 同步使用新提取逻辑 | 同上 |
| T-3.5 | 兜底标题规则：若提取失败，写 `"Agent 响应 HH:MM"` 而非 "Codex 自动记录本轮响应结束" | 兜底标题有时间信息 |
| T-3.6 | 单测：`test_extract_summary_skips_json` — 输入含 JSON 块，输出纯文字 | 通过 |
| T-3.7 | 单测：`test_extract_summary_empty_returns_fallback` — 空消息返回兜底文本 | 通过 |
| T-3.8 | 单测：`test_extract_title_uses_slug_if_provided` — slug 非 "auto" 时优先使用 | 通过 |
| T-3.9 | 单测：`test_extract_title_no_noise` — 噪音输入不产生噪音标题 | 通过 |

**Phase 3 验收**：模拟 `{"suggestions":[...]}` payload 后，progress.md 新条目标题和摘要均可读，全量单测通过。

---

## Phase 4 — 多项目 Hook 落地

**目标**：实现 pre-init 守卫、`--register` 参数、`index-projects` 命令。

| 任务 | 描述 | 验收 |
|------|------|------|
| T-4.1 | 新增 `ensure_project_initialized(vault, project)` — 检测新项目并自动初始化 | 新 slug 写入时目录被自动创建 |
| T-4.2 | 在 `event` / `session-end` / `snapshot` 命令入口调用 T-4.1 | 任意命令写入新项目时不再报路径错误 |
| T-4.3 | `cmd_init_project()` 新增 `--workspace <path>` 参数 | 命令行可传工作区路径 |
| T-4.4 | `cmd_init_project()` 新增 `--register` 参数 — 写入 `.agent-memory.json` | 写入文件，内容正确 |
| T-4.5 | `.agent-memory.json` 冲突检测：project 字段相同跳过，不同则警告不覆盖 | 幂等，无意外覆盖 |
| T-4.6 | 新增 `cmd_index_projects(vault)` 实现 — 扫描 `10-projects/`，读 frontmatter，输出表格 | 生成正确 Markdown 表格 |
| T-4.7 | 实现 `_update_index_table(index_path, rows)` — 替换 `00-总览/项目索引.md` 的 `## 已注册项目` section | 表格内容更新，其余内容保留 |
| T-4.8 | `init-project` 完成后自动调用 `index-projects`（可通过 `--no-index` 跳过） | `init-project` 后 `项目索引.md` 自动更新 |
| T-4.9 | `obs-mem doctor` 对未注册项目输出提示：`！项目未初始化，建议运行 obs-mem init-project` | doctor 输出包含提示 |
| T-4.10 | 单测：`test_ensure_project_initialized_creates_dirs` — 新 slug 触发初始化 | 通过 |
| T-4.11 | 单测：`test_register_creates_agent_memory_json` — 验证文件内容 | 通过 |
| T-4.12 | 单测：`test_register_idempotent` — 重复 register 不报错不覆盖 | 通过 |
| T-4.13 | 单测：`test_index_projects_generates_table` — 含已知项目行 | 通过 |
| T-4.14 | 单测：`test_index_projects_updates_existing_table` — 更新而非追加 | 通过 |

**Phase 4 验收**：
- `obs-mem init-project Tools --workspace /Users/dkx/Documents/Tools --register` 成功创建目录 + 写 `.agent-memory.json`
- `00-总览/项目索引.md` 包含 Tools 项目行
- 在空项目目录运行 `obs-mem event` 自动创建项目目录

---

## Phase 5 — 测试补全与验收

**目标**：全量单测通过，`obs-mem doctor` 和 `obs-mem status --global` 输出正确，所有验收标准（A1–A9）达成。

| 任务 | 描述 | 验收 |
|------|------|------|
| T-5.1 | 运行全量测试：`python3 .codex/tests/test_obs_mem.py` | 全部 PASS，无 FAIL |
| T-5.2 | 验收 A1：`init-project` 创建 `documents/` | ✓ |
| T-5.3 | 验收 A2：`documents/v0.4/` 存在 PRD.md 等文件 | ✓（本文件已在） |
| T-5.4 | 验收 A3：`status.md` 含 `## 版本文档` + wiki-link | 运行 snapshot 或手动更新 |
| T-5.5 | 验收 A4：新 progress 条目使用 callout 格式，无 JSON | 写测试条目验证 |
| T-5.6 | 验收 A5：Stop hook JSON payload 产生可读标题 | 模拟 hook 验证 |
| T-5.7 | 验收 A6：`init-project Tools --workspace ... --register` 成功 | 运行命令验证 |
| T-5.8 | 验收 A7：`项目索引.md` 包含 Tools 项目行 | 目测文件 |
| T-5.9 | 验收 A8：全量单测通过 | `python3 .codex/tests/test_obs_mem.py` |
| T-5.10 | 验收 A9：`obs-mem doctor` 对新项目输出正确状态 | 测试未注册项目场景 |
| T-5.11 | 更新 README.md — 新增命令文档（`register`、`index-projects`） | README 可读，含新命令说明 |
| T-5.12 | 更新 `status.md` — 添加 `## 版本文档` 章节 | status.md 含 v0.4 文档链接 |
| T-5.13 | Python 语法检查 | `python3 -m py_compile .codex/bin/obs-mem` 无报错 |

---

## 里程碑总结

| 里程碑 | 完成标志 |
|--------|---------|
| M1：Documents 层落地 | `init-project` 创建 `documents/`，4 个模板存在 |
| M2：progress 格式升级 | 新条目为 callout 格式，无 JSON 污染，去重生效 |
| M3：Stop hook 质量提升 | 模拟 JSON payload 后输出可读标题和摘要 |
| M4：多项目自动落地 | Tools 项目自动初始化，`项目索引.md` 自动更新 |
| M5：全量验收 | A1–A9 全部通过，单测全绿 |

---

## 依赖顺序

```
Phase 1 (Documents) → Phase 2 (progress 重构)  ← 并行可行
                   → Phase 3 (Stop hook 摘要)   ← 并行可行
Phase 2 + Phase 3  → Phase 4 (多项目 hook)
Phase 4            → Phase 5 (验收)
```

Phase 1、2、3 可以并行实施；Phase 4 依赖 Phase 2（progress 格式已确定）和 Phase 3（hook 摘要已改进）。

---

## 参考

- [[10-projects/workplace/documents/v0.4/PRD|PRD v0.4]]
- [[10-projects/workplace/documents/v0.4/project-design|设计文档 v0.4]]
- [[99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-design-doc|v0.3 设计文档]]
- [[10-projects/workplace/status|Workplace 当前状态]]
