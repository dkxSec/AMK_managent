---
created: 2026-05-10
updated: 2026-05-10
type: implementation-plan
status: draft
tags:
  - agent-memory
  - architecture
  - implementation
project: Workplace
depends_on: 99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-design-doc.md
---

# Agent Knowledge Base v0.3 — 实施计划

> 本文档将 [[99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-design-doc]] 拆解为原子级任务，标注依赖关系。
> 依赖用 `←` 表示"需要先完成"，如 `T-1.3 ← T-1.1, T-1.2` 表示 T-1.3 依赖 T-1.1 和 T-1.2。

---

## Phase 0 — 准备工作

### T-0.1 Git 基线快照

- **内容**：在开始任何修改前 `git add -A && git commit` 创建一个干净基线
- **依赖**：无
- **产出**：一个带标签 `v0.2-baseline` 的 commit
- **验证**：`git log --oneline -1` 显示 baseline commit

### T-0.2 备份 obs-mem CLI 当前版本

- **内容**：`cp .codex/bin/obs-mem .codex/bin/obs-mem.v0.2.bak`
- **依赖**：T-0.1
- **产出**：备份文件 `.codex/bin/obs-mem.v0.2.bak`
- **验证**：`diff .codex/bin/obs-mem .codex/bin/obs-mem.v0.2.bak` 输出为空

### T-0.3 备份 hooks 当前版本

- **内容**：
  - `cp /Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py /Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py.v0.2.bak`
  - `cp /Users/dkx/.codex/hooks/obs_mem_session_end.py /Users/dkx/.codex/hooks/obs_mem_session_end.py.v0.2.bak`
- **依赖**：T-0.1
- **产出**：两个 `.v0.2.bak` 文件
- **验证**：`ls -la *.v0.2.bak`

---

## Phase 1 — 基础结构：目录、模板、init-project

### 阶段目标

创建 `10-projects/` 和 `20-library/` 目录骨架，编写模板文件，实现 `init-project` 命令。完成后新项目可被初始化，但写入路径尚未切换。

---

### T-1.1 创建 10-projects/ 顶层目录

- **内容**：`mkdir -p 10-projects/`，添加 `10-projects/README.md` 说明此目录用途
- **依赖**：T-0.1
- **产出**：`Knowledge/10-projects/README.md`
- **验证**：`ls 10-projects/README.md`

### T-1.2 创建 20-library/ 顶层目录及子目录

- **内容**：
  ```bash
  mkdir -p 20-library/{errors,patterns,playbooks,tooling,decisions}
  ```
  添加 `20-library/README.md` 说明经验库用途和贡献方式
- **依赖**：T-0.1
- **产出**：`20-library/` 含 5 个子目录和 `README.md`
- **验证**：`ls 20-library/`

### T-1.3 编写 status.md 模板

- **内容**：创建 `95-模板/project-status.md`，包含设计文档 §5.3 定义的所有标准章节：
  - Frontmatter: `type: project-status`, `status`, `project`, `workspace`, `repo`, `last_agent`, `health`
  - 章节: 概述、技术栈、关键路径、运行方式、当前状态、已知问题、下一步行动、依赖与接口
- **依赖**：T-1.1
- **产出**：`95-模板/project-status.md`
- **验证**：文件存在且包含所有必需章节标题

### T-1.4 编写 progress.md 模板

- **内容**：创建 `95-模板/project-progress.md`，包含：
  - Frontmatter: `type: progress`, `project`
  - `<!-- 新条目追加到此行下方 -->` 标记行
  - 一条示例条目展示格式
- **依赖**：T-1.1
- **产出**：`95-模板/project-progress.md`
- **验证**：文件存在且包含 marker 注释行

### T-1.5 编写 progress.md 单条条目模板

- **内容**：创建 `95-模板/project-progress-entry.md`，包含：
  - `## YYYY-MM-DD HH:MM — <标题>`
  - `- **变更**: ...`
  - `- **文件**: ...`
  - `- **详情**: [[10-projects/<project>/changes/<filename>]]`
  - `- **Session**: [[99-系统记录/Sessions/<project>/<filename>]]`
  - `- **Agent**: <agent> | **分类**: <category>`
- **依赖**：无
- **产出**：`95-模板/project-progress-entry.md`
- **验证**：文件存在

### T-1.6 编写 change-record 模板

- **内容**：创建 `95-模板/change-record.md`，包含设计文档 §5.2 定义的结构：
  - Frontmatter: `type: change-record`, `status`, `tags`, `project`, `files_changed`
  - 章节: 背景、修改前（含子章节占位）、修改后（含子章节占位）、操作记录（表格）、验证、结论
- **依赖**：无
- **产出**：`95-模板/change-record.md`
- **验证**：文件存在且包含"修改前"和"修改后"章节

### T-1.7 编写 library-entry 模板

- **内容**：创建 `95-模板/library-entry.md`，包含设计文档 §5.4 定义的结构：
  - Frontmatter: `type: library-entry`, `category`, `tags`, `source_projects`
  - 章节: 触发场景、解法、适用条件、反例/边界、来源
- **依赖**：T-1.2
- **产出**：`95-模板/library-entry.md`
- **验证**：文件存在

### T-1.8 编写 project-rules 模板

- **内容**：创建 `95-模板/project-rules.md`，包含：
  - Frontmatter: `type: project-rules`, `project`
  - 章节: 通用规则、代码风格、测试要求、部署约定、agent 行为指引
- **依赖**：无
- **产出**：`95-模板/project-rules.md`
- **验证**：文件存在

### T-1.9 obs-mem CLI: 版本号升级到 0.3.0

- **内容**：修改 `.codex/bin/obs-mem` 第 14 行 `OBS_MEM_VERSION = "0.2.0"` → `"0.3.0"`
- **依赖**：T-0.2
- **产出**：版本号变更
- **验证**：`grep OBS_MEM_VERSION .codex/bin/obs-mem` 输出 `0.3.0`

### T-1.10 obs-mem CLI: 新增 PROJECTS_DIR / LIBRARY_DIR 常量

- **内容**：在 `obs-mem` 头部常量区新增：
  ```python
  PROJECTS_DIR = "projects"
  LIBRARY_DIR = "library"
  LIBRARY_SUBDIRS = ["errors", "patterns", "playbooks", "tooling", "decisions"]
  ```
- **依赖**：T-1.9
- **产出**：三个新常量
- **验证**：`grep PROJECTS_DIR .codex/bin/obs-mem`

### T-1.11 obs-mem CLI: 新增 ensure_project_dirs() 函数

- **内容**：编写函数，给定 vault 和 project_slug，确保 `10-projects/<project>/` 下存在 `status.md`、`progress.md`、`rules.md`、`changes/` 目录。若不存在则从模板创建。
- **依赖**：T-1.10, T-1.3, T-1.4, T-1.8
- **产出**：新函数 `ensure_project_dirs(vault, project_slug, project_name)`
- **验证**：py_compile 通过

### T-1.12 obs-mem CLI: 实现 cmd_init_project() 命令

- **内容**：
  - 新增 `init-project` 子命令，接受 `name` 参数
  - 调用 `ensure_project_dirs()` 创建目录结构
  - 若 status.md 已存在则跳过（幂等）
  - 打印创建的文件列表
- **依赖**：T-1.11
- **产出**：新函数 `cmd_init_project()` + argparse 注册
- **验证**：
  ```bash
  obs-mem init-project testproject
  ls 10-projects/testproject/  # 应包含 status.md, progress.md, rules.md, changes/
  ```

### T-1.13 obs-mem CLI: 注册 init-project 到 argparse

- **内容**：在 `main()` 的 argparse 子命令区域添加 `init-project` 解析器，参数：
  - `name`: 位置参数，项目名称
  - `--workspace`: 可选，项目 workspace 路径
- **依赖**：T-1.12
- **产出**：argparse 注册
- **验证**：`obs-mem init-project --help` 不报错

### T-1.14 为已知项目运行 init-project

- **内容**：
  ```bash
  obs-mem init-project Workplace
  ```
- **依赖**：T-1.13
- **验证**：`ls 10-projects/*/status.md`

### T-1.15 更新 ensure_standard_dirs() 包含 10-projects/ 和 20-library/

- **内容**：修改 `ensure_standard_dirs()` 函数，除现有目录外也确保 `10-projects/` 和 `20-library/` 及其子目录存在
- **依赖**：T-1.10
- **产出**：函数更新
- **验证**：py_compile 通过

### T-1.16 单测: 新增 test_init_project

- **内容**：在 `test_obs_mem.py` 中新增测试：
  - 调用 init-project 后验证目录和文件存在
  - 二次调用验证幂等性
  - 验证 status.md 包含标准章节
  - 验证 progress.md 包含 marker 注释
- **依赖**：T-1.13
- **产出**：新测试函数
- **验证**：`python3 .codex/tests/test_obs_mem.py` 通过

### T-1.17 Phase 1 集成验证

- **内容**：运行全部验证命令：
  ```bash
  python3 .codex/tests/test_obs_mem.py
  python3 -m py_compile .codex/bin/obs-mem
  obs-mem doctor
  ls 10-projects/workplace/{status.md,progress.md,rules.md,changes}
  ls 20-library/{errors,patterns,playbooks,tooling,decisions}
  ```
- **依赖**：T-1.14, T-1.15, T-1.16
- **产出**：全部通过的验证日志
- **验证**：所有命令返回 0

### T-1.18 Phase 1 Git Commit

- **内容**：`git add -A && git commit -m "v0.3 Phase 1: 10-projects/ + 20-library/ + init-project + templates"`
- **依赖**：T-1.17
- **产出**：一个 commit
- **验证**：`git log --oneline -1`

---

## Phase 2 — 写入路径切换：session-end / snapshot / search

### 阶段目标

将 `session-end`、`snapshot`、`search` 的写入和搜索路径从编号目录切换到 `10-projects/`，同时保持旧路径双写兼容。实现 progress.md 自动追加。

---

### T-2.1 新增 progress.md 原子追加函数 append_progress_entry()

- **内容**：编写函数：
  ```python
  def append_progress_entry(
      vault: Path,
      project_slug: str,
      timestamp: str,       # "YYYY-MM-DD HH:MM"
      title: str,
      summary: str,
      files: list[str],
      change_link: str,     # wiki-link to change record
      session_link: str,    # wiki-link to session note
      agent: str,
      category: str,
  ) -> Path:
  ```
  - 读取 `10-projects/<project>/progress.md`
  - 找到 `<!-- 新条目追加到此行下方 -->` 标记
  - 在标记行后插入新条目
  - 使用 `fcntl.flock` 文件锁防止并发冲突
  - 更新 frontmatter 的 `updated` 字段
  - 写回文件
- **依赖**：T-1.18
- **产出**：新函数
- **验证**：py_compile 通过

### T-2.2 新增 write_change_record() 函数

- **内容**：编写函数，生成变更记录到 `10-projects/<project>/changes/YYYY-MM-DD--<slug>--<project>.md`：
  - 接受 context, date, slug, args, events 参数
  - 生成 change-record 模板格式的文件
  - 暂不包含"修改前/后"内容（Phase 3 实现 --capture-diff）
  - 返回写入的 Path
- **依赖**：T-1.18, T-1.6
- **产出**：新函数
- **验证**：py_compile 通过

### T-2.3 修改 cmd_session_end(): 写变更记录到 10-projects/

- **内容**：
  - 在现有 `write_semantic_note()` 调用之后（或替代），增加 `write_change_record()` 调用
  - 变更记录写到 `10-projects/<proj>/changes/`
  - 保留旧的 `write_semantic_note()` 作为双写兼容（可通过 `--legacy-semantic` 标志控制，默认开启）
- **依赖**：T-2.2
- **产出**：`cmd_session_end()` 修改
- **验证**：py_compile 通过

### T-2.4 修改 cmd_session_end(): 追加 progress.md 条目

- **内容**：
  - 在 session note 写入后，调用 `append_progress_entry()`
  - 传入 session 的 wiki-link 和 change record 的 wiki-link
  - 确保 `10-projects/<proj>/progress.md` 存在（不存在则先调用 `ensure_project_dirs()`）
- **依赖**：T-2.1, T-2.3
- **产出**：`cmd_session_end()` 追加 progress 逻辑
- **验证**：py_compile 通过

### T-2.5 修改 cmd_session_end(): 更新 session note 关联章节

- **内容**：session note 末尾的"关联"章节，更新 wiki-link：
  - 旧：`[[10-projects/{slug}/status]]`
  - 新：增加 `[[10-projects/{slug}/status]]` 和 `[[10-projects/{slug}/changes/...]]`
- **依赖**：T-2.3
- **产出**：session note 模板更新
- **验证**：py_compile 通过

### T-2.6 修改 cmd_snapshot(): 写到 10-projects/<proj>/status.md

- **内容**：
  - 将 `write_text(context.vault, f"10-项目状态/{context.project_slug}/Status.md", content)` 改为写到 `10-projects/<proj>/status.md`
  - 双写兼容：同时写旧路径（过渡期）
  - 扩展模板：增加概述、技术栈、关键路径、依赖与接口章节（来自 status.md 模板）
  - Frontmatter 增加 `last_agent`, `health` 字段
- **依赖**：T-1.18, T-1.3
- **产出**：`cmd_snapshot()` 修改
- **验证**：py_compile 通过

### T-2.7 修改 search_roots(): 默认搜索范围包含 10-projects/ 和 20-library/

- **内容**：
  - 修改 `search_roots()` 函数
  - 默认搜索范围：`[vault / PROJECTS_DIR, vault / LIBRARY_DIR] + SEMANTIC_DIRS`
  - 新增 `--legacy` 标志：只搜旧编号目录
  - `--system` 行为不变
  - `--all-vault` 行为不变
- **依赖**：T-1.10
- **产出**：`search_roots()` 修改 + `--legacy` 参数
- **验证**：py_compile 通过

### T-2.8 修改 cmd_doctor(): 检查 10-projects/ 完整性

- **内容**：
  - 增加检查 `10-projects/<project>/` 是否存在 status.md、progress.md
  - 输出增加 `project dir: 10-projects/<slug>/ (status.md: ✓/✗, progress.md: ✓/✗)`
  - 如果 10-projects/ 目录不存在，建议运行 `init-project`
- **依赖**：T-1.10
- **产出**：`cmd_doctor()` 更新
- **验证**：`obs-mem doctor` 输出包含 project dir 信息

### T-2.9 修改 cmd_status(): 输出增加 progress.md 最近条目

- **内容**：
  - 读取 `10-projects/<proj>/progress.md`，提取最近 5 条条目标题
  - 输出增加 `recent changes:` 部分
  - 输出增加 `change records: N files` 部分（`changes/` 目录文件计数）
- **依赖**：T-1.10
- **产出**：`cmd_status()` 更新
- **验证**：`obs-mem status` 输出包含 recent changes

### T-2.10 注册 --legacy 标志到 search 子命令

- **内容**：在 `search` 子命令的 argparse 注册中添加 `--legacy` 布尔标志
- **依赖**：T-2.7
- **产出**：argparse 更新
- **验证**：`obs-mem search --help` 显示 `--legacy`

### T-2.11 单测: test_session_end_writes_progress

- **内容**：测试 session-end 后：
  - `10-projects/<proj>/progress.md` 被更新，包含新条目
  - 条目包含正确的时间戳、wiki-link
  - `10-projects/<proj>/changes/` 包含新的变更记录
- **依赖**：T-2.4
- **产出**：新测试函数
- **验证**：测试通过

### T-2.12 单测: test_snapshot_writes_to_projects

- **内容**：测试 snapshot 后：
  - `10-projects/<proj>/status.md` 被创建/更新
  - 包含标准章节
  - frontmatter 包含 `last_agent` 和 `health`
- **依赖**：T-2.6
- **产出**：新测试函数
- **验证**：测试通过

### T-2.13 单测: test_search_includes_projects_and_library

- **内容**：
  - 在 `10-projects/testproj/changes/` 放入一个含关键词的 md
  - 在 `20-library/errors/` 放入一个含关键词的 md
  - 运行 search，验证两个结果都被找到
  - 运行 search --legacy，验证只搜旧目录
- **依赖**：T-2.7
- **产出**：新测试函数
- **验证**：测试通过

### T-2.14 单测: test_append_progress_entry_concurrency

- **内容**：
  - 验证 `append_progress_entry` 的 marker 定位正确
  - 验证条目插入在 marker 之后
  - 验证 frontmatter updated 字段被更新
- **依赖**：T-2.1
- **产出**：新测试函数
- **验证**：测试通过

### T-2.15 Phase 2 集成验证

- **内容**：
  ```bash
  python3 .codex/tests/test_obs_mem.py
  python3 -m py_compile .codex/bin/obs-mem
  obs-mem doctor
  # 模拟完整流程
  obs-mem event --type command --category verification --cmd "test" --status ok
  obs-mem session-end --goal "测试 v0.3 写入路径" --summary "验证 progress.md 追加"
  cat 10-projects/workplace/progress.md  # 应包含新条目
  ls 10-projects/workplace/changes/       # 应包含新变更记录
  obs-mem snapshot --state "v0.3 Phase 2 验证通过"
  cat 10-projects/workplace/status.md     # 应包含更新内容
  obs-mem search "v0.3"               # 应能搜到 10-projects/ 中的内容
  ```
- **依赖**：T-2.11, T-2.12, T-2.13, T-2.14, T-2.8, T-2.9
- **产出**：全部通过
- **验证**：所有命令返回 0

### T-2.16 Phase 2 Git Commit

- **内容**：`git add -A && git commit -m "v0.3 Phase 2: session-end/snapshot/search write to 10-projects/"`
- **依赖**：T-2.15
- **产出**：一个 commit
- **验证**：`git log --oneline -1`

---

## Phase 3 — 变更记录增强：--capture-diff 与源文件备份

### 阶段目标

让变更记录自动包含修改前/后内容，实现 R3 的完整源文件备份能力。

---

### T-3.1 新增 capture_git_diff() 函数

- **内容**：编写函数：
  ```python
  def capture_git_diff(workspace: Path, max_lines: int = 100) -> str:
  ```
  - 运行 `git diff` 和 `git diff --cached` 获取工作区变更
  - 如果 diff 超过 `max_lines`，截断并附注 `（截断，共 N 行）`
  - 过滤掉二进制文件和大文件 diff
  - 对 diff 输出运行 secret redaction
- **依赖**：T-2.16
- **产出**：新函数
- **验证**：py_compile 通过

### T-3.2 新增 capture_file_snapshot() 函数

- **内容**：编写函数，给定文件路径列表，读取每个文件当前内容（最多 50 行），返回 `{path: content}` 字典。用于 hook 在修改前缓存文件。
  - 跳过二进制文件
  - 对内容运行 `redact()`
  - 文件不存在则标注"文件不存在（新建）"
- **依赖**：T-2.16
- **产出**：新函数
- **验证**：py_compile 通过

### T-3.3 修改 write_change_record(): 增加修改前/后章节

- **内容**：
  - 新增参数 `before_snapshots: dict[str, str]`（修改前内容）和 `diff_output: str`（git diff）
  - 在变更记录中填充"修改前"和"修改后"章节
  - 如果没有 before_snapshots，章节显示"未捕获"
  - 如果有 diff_output，在"修改后"章节附加 diff 代码块
- **依赖**：T-3.1, T-3.2, T-2.2
- **产出**：函数更新
- **验证**：py_compile 通过

### T-3.4 session-end 新增 --capture-diff 标志

- **内容**：
  - argparse 注册 `--capture-diff` 布尔标志
  - 当启用时，在 `cmd_session_end()` 中调用 `capture_git_diff()` 并传给 `write_change_record()`
- **依赖**：T-3.3
- **产出**：新参数 + 调用逻辑
- **验证**：`obs-mem session-end --help` 显示 `--capture-diff`

### T-3.5 session-end 新增 --before-files 标志

- **内容**：
  - argparse 注册 `--before-files` 参数，接受 JSON 文件路径
  - JSON 格式：`{"<filepath>": "<content_before>", ...}`
  - 由 hooks 在修改前生成临时文件传入
  - `cmd_session_end()` 读取并传给 `write_change_record()`
- **依赖**：T-3.3
- **产出**：新参数 + 读取逻辑
- **验证**：py_compile 通过

### T-3.6 单测: test_change_record_with_diff

- **内容**：
  - 构造 mock git diff 输出
  - 构造 mock before-files JSON
  - 调用 session-end --capture-diff
  - 验证变更记录包含"修改前"和"修改后"章节
  - 验证 diff 输出包含在内
  - 验证大 diff 被正确截断
- **依赖**：T-3.4, T-3.5
- **产出**：新测试函数
- **验证**：测试通过

### T-3.7 单测: test_capture_git_diff_redaction

- **内容**：
  - 构造包含 secret 的 diff
  - 验证 `capture_git_diff()` 输出中 secret 被替换为 `[REDACTED]`
- **依赖**：T-3.1
- **产出**：新测试函数
- **验证**：测试通过

### T-3.8 Phase 3 集成验证

- **内容**：
  ```bash
  python3 .codex/tests/test_obs_mem.py
  python3 -m py_compile .codex/bin/obs-mem
  # 做一个真实修改然后 session-end --capture-diff
  echo "test" >> /tmp/test-capture.txt
  obs-mem session-end --goal "capture-diff 测试" --summary "测试" --capture-diff
  cat 10-projects/workplace/changes/*.md  # 应包含 diff 内容
  ```
- **依赖**：T-3.6, T-3.7
- **产出**：全部通过
- **验证**：所有命令返回 0

### T-3.9 Phase 3 Git Commit

- **内容**：`git add -A && git commit -m "v0.3 Phase 3: --capture-diff + source file backup in change records"`
- **依赖**：T-3.8
- **产出**：一个 commit
- **验证**：`git log --oneline -1`

---

## Phase 4 — Hook 适配

### 阶段目标

更新 Claude Code hooks 和 Codex Stop hook 以适配 v0.3 写入路径，并在修改文件前缓存原始内容。

---

### T-4.1 Claude hook: PostToolUse 增加文件修改前缓存

- **内容**：修改 `agent-memory.py` 中 `PostToolUse` 处理逻辑：
  - 当检测到文件写入/编辑操作（Write, Edit 工具）时
  - 将修改前的文件内容写入 `/tmp/obs-mem-before-<session_id>.json`
  - 格式：`{"<filepath>": "<content>", ...}`，追加模式
  - 限制每个文件最多保存 50 行
- **依赖**：T-3.9
- **产出**：`agent-memory.py` 更新
- **验证**：`python3 -m py_compile .claude/hooks/agent-memory.py`

### T-4.2 Claude hook: Stop/SessionEnd 传递 --capture-diff 和 --before-files

- **内容**：修改 `agent-memory.py` 中 Stop 和 SessionEnd 处理逻辑：
  - 调用 `obs-mem session-end` 时增加 `--capture-diff`
  - 如果 `/tmp/obs-mem-before-<session_id>.json` 存在，增加 `--before-files <path>`
  - session-end 完成后删除临时文件
- **依赖**：T-4.1, T-3.4, T-3.5
- **产出**：`agent-memory.py` 更新
- **验证**：`python3 -m py_compile .claude/hooks/agent-memory.py`

### T-4.3 Claude hook: snapshot 调用更新路径

- **内容**：确认 `agent-memory.py` 中 `snapshot` 调用无需额外参数变更（因为 `cmd_snapshot()` 内部已切换路径），但验证不会因旧路径硬编码而出错。
- **依赖**：T-2.6
- **产出**：确认或修复
- **验证**：`python3 -m py_compile .claude/hooks/agent-memory.py`

### T-4.4 Codex hook: Stop 增加 --capture-diff

- **内容**：修改 `obs_mem_session_end.py`：
  - 在调用 `obs-mem session-end` 时增加 `--capture-diff`
  - （Codex hook 不收集 before-files，因为 Codex 的 transcript 已有完整记录）
- **依赖**：T-3.4, T-3.9
- **产出**：`obs_mem_session_end.py` 更新
- **验证**：`/usr/bin/python3 -m py_compile /Users/dkx/.codex/hooks/obs_mem_session_end.py`

### T-4.5 单测: 模拟 Claude hook SessionEnd 全链路

- **内容**：
  - 模拟 hook payload（包含文件变更信息）
  - 验证 `/tmp/obs-mem-before-*.json` 被正确创建
  - 验证 session-end 被调用时带 `--capture-diff` 和 `--before-files`
  - 验证临时文件被清理
- **依赖**：T-4.2
- **产出**：新测试或现有测试扩展
- **验证**：测试通过

### T-4.6 手动验证: 模拟 Codex Stop hook

- **内容**：
  ```bash
  printf '%s' '{"session_id":"test-v03","turn_id":"test","cwd":"/Users/dkx/Documents/Workplace","model":"gpt-5.5","transcript_path":"/tmp/test.jsonl","last_assistant_message":"测试 v0.3 hook 适配。"}' \
  | /usr/bin/python3 /Users/dkx/.codex/hooks/obs_mem_session_end.py
  ```
  验证 progress.md 被追加，changes/ 有新文件。
- **依赖**：T-4.4
- **产出**：验证日志
- **验证**：`cat 10-projects/workplace/progress.md` 包含新条目

### T-4.7 Phase 4 集成验证

- **内容**：
  ```bash
  python3 .codex/tests/test_obs_mem.py
  python3 -m py_compile .codex/bin/obs-mem
  python3 -m py_compile /Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py
  /usr/bin/python3 -m py_compile /Users/dkx/.codex/hooks/obs_mem_session_end.py
  python3 -m json.tool /Users/dkx/Documents/Workplace/.claude/settings.local.json
  obs-mem doctor
  ```
- **依赖**：T-4.5, T-4.6
- **产出**：全部通过
- **验证**：所有命令返回 0

### T-4.8 Phase 4 Git Commit

- **内容**：`git add -A && git commit -m "v0.3 Phase 4: hooks adapted for project-first writes + capture-diff"`
- **依赖**：T-4.7
- **产出**：一个 commit
- **验证**：`git log --oneline -1`

---

## Phase 5 — 历史迁移

### 阶段目标

将编号目录中的现有项目记录迁移到 `10-projects/<project>/changes/`，从 Sessions 反向构建 progress.md 历史条目。

---

### T-5.1 实现 cmd_migrate_project() 框架

- **内容**：新增 `migrate-project` 子命令，包含：
  - `name`: 位置参数，项目名称
  - `--dry-run`: 只列出将迁移的文件，不实际执行
  - `--skip-links`: 跳过 wiki-link 更新
  - 函数签名和 argparse 注册
- **依赖**：T-4.8
- **产出**：空壳函数 + argparse
- **验证**：`obs-mem migrate-project --help`

### T-5.2 migrate-project: 扫描编号目录中的项目文件

- **内容**：编写扫描逻辑：
  - 遍历 `20-报错解决/<project>/`、`30-工具配置/<project>/`、...、`80-协作上下文/<project>/` 下的 `.md` 文件
  - 排除 README.md
  - 构建 `[(source_path, target_path)]` 迁移列表
  - target_path = `10-projects/<project>/changes/<original_filename>`
- **依赖**：T-5.1
- **产出**：扫描函数
- **验证**：`obs-mem migrate-project Workplace --dry-run` 输出文件列表

### T-5.3 migrate-project: 复制文件到 10-projects/changes/

- **内容**：
  - 遍历迁移列表
  - 使用 `shutil.copy2` 复制（保留元数据）
  - 如果目标已存在则跳过并警告
  - 打印每个迁移的文件
- **依赖**：T-5.2
- **产出**：复制逻辑
- **验证**：py_compile 通过

### T-5.4 migrate-project: 扫描并更新 wiki-links

- **内容**：
  - 扫描全 vault 的 `.md` 文件
  - 查找形如 `[[10-projects/<project>/changes/filename]]` 的 wiki-link
  - 替换为 `[[10-projects/<project>/changes/filename]]`
  - 在 dry-run 模式下只报告将要修改的文件和链接
- **依赖**：T-5.3
- **产出**：wiki-link 更新逻辑
- **验证**：py_compile 通过

### T-5.5 migrate-project: 从 Sessions 反向构建 progress.md 历史条目

- **内容**：
  - 扫描 `99-系统记录/Sessions/<project>/*.md`
  - 解析每个 session note 的 frontmatter（created, project, agent）和摘要章节
  - 按日期排序
  - 生成 progress.md 条目并追加到 progress.md（按时间倒序）
  - 尝试匹配 changes/ 中已迁移的变更记录文件，生成 wiki-link
- **依赖**：T-5.3, T-2.1
- **产出**：历史回填逻辑
- **验证**：py_compile 通过

### T-5.6 单测: test_migrate_project_dry_run

- **内容**：
  - 在临时 vault 中创建模拟的编号目录文件
  - 运行 migrate-project --dry-run
  - 验证输出列出了正确的迁移对
  - 验证没有文件被实际移动
- **依赖**：T-5.2
- **产出**：新测试函数
- **验证**：测试通过

### T-5.7 单测: test_migrate_project_full

- **内容**：
  - 在临时 vault 中创建模拟数据
  - 运行 migrate-project（非 dry-run）
  - 验证文件被复制到 `10-projects/<proj>/changes/`
  - 验证 wiki-links 被更新
  - 验证 progress.md 包含历史条目
- **依赖**：T-5.5
- **产出**：新测试函数
- **验证**：测试通过

### T-5.8 执行 workplace 项目迁移

- **内容**：
  ```bash
  obs-mem migrate-project Workplace --dry-run   # 先预览
  obs-mem migrate-project Workplace              # 执行
  ```
- **依赖**：T-5.7
- **产出**：workplace 项目迁移完成
- **验证**：
  - `ls 10-projects/workplace/changes/` 包含迁移的文件
  - `cat 10-projects/workplace/progress.md` 包含历史条目
  - `obs-mem search "codex" | grep 10-projects/` 能搜到迁移后的文件

### T-5.9 Phase 5 集成验证

- **内容**：
  ```bash
  python3 .codex/tests/test_obs_mem.py
  obs-mem doctor
  obs-mem status
  obs-mem search "双轨" --all-vault
  # 验证旧链接和新链接都能在 Obsidian 中导航
  ```
- **依赖**：T-5.8
- **产出**：全部通过
- **验证**：所有命令返回 0

### T-5.10 Phase 5 Git Commit

- **内容**：`git add -A && git commit -m "v0.3 Phase 5: migrate-project + workplace migration complete"`
- **依赖**：T-5.9
- **产出**：一个 commit
- **验证**：`git log --oneline -1`

---

## Phase 6 — 跨项目经验库

### 阶段目标

增强 `distill` 命令支持跨项目聚合，创建种子经验条目，完善搜索覆盖。

---

### T-6.1 修改 cmd_distill(): 新增 --cross-project 标志

- **内容**：
  - argparse 注册 `--cross-project` 布尔标志
  - 当启用时，扫描所有项目的 Sessions 和 changes 目录，而非只当前项目
  - 聚合来自多个项目的 events
- **依赖**：T-5.10
- **产出**：`cmd_distill()` 增强
- **验证**：py_compile 通过

### T-6.2 修改 cmd_distill(): 输出到 20-library/

- **内容**：
  - 新增 `--output-to-library` 标志
  - 当启用时，候选条目不再写到 `90-待整理/Distill-Candidates/`，而是写到 `20-library/` 对应子目录
  - 自动分类：issue → `20-library/errors/`、skill → `20-library/playbooks/`、config → `20-library/tooling/`、decision → `20-library/decisions/`
  - 默认仍写到 `90-待整理/`（需人工确认后再移到 library）
- **依赖**：T-6.1
- **产出**：`cmd_distill()` 增强
- **验证**：py_compile 通过

### T-6.3 手动创建种子经验条目 #1: API 中转站 401 排查模式

- **内容**：基于 `30-工具配置/workplace/2026-05-10--codex-dual-track-config--workplace.md` 提炼，使用 library-entry 模板写入 `20-library/errors/api-proxy-401-auth-conflict.md`
- **依赖**：T-1.7, T-1.2
- **产出**：`20-library/errors/api-proxy-401-auth-conflict.md`
- **验证**：文件存在且格式正确

### T-6.4 手动创建种子经验条目 #2: obs-mem 环境变量配置模式

- **内容**：从多次 hook 调试经验提炼，写入 `20-library/tooling/obs-mem-env-config-pattern.md`
- **依赖**：T-1.7, T-1.2
- **产出**：`20-library/tooling/obs-mem-env-config-pattern.md`
- **验证**：文件存在且格式正确

### T-6.5 手动创建种子经验条目 #3: Agent 知识库迁移检查清单

- **内容**：从 v0.2→v0.3 迁移经验提炼，写入 `20-library/playbooks/knowledge-base-migration-checklist.md`
- **依赖**：T-1.7, T-1.2
- **产出**：`20-library/playbooks/knowledge-base-migration-checklist.md`
- **验证**：文件存在且格式正确

### T-6.6 单测: test_distill_cross_project

- **内容**：
  - 在临时 vault 中为两个项目创建 Sessions
  - 运行 `distill --cross-project`
  - 验证两个项目的事件都被包含在报告中
- **依赖**：T-6.1
- **产出**：新测试函数
- **验证**：测试通过

### T-6.7 单测: test_distill_output_to_library

- **内容**：
  - 运行 `distill --output-to-library`
  - 验证候选条目写入 `20-library/` 而非 `90-待整理/`
- **依赖**：T-6.2
- **产出**：新测试函数
- **验证**：测试通过

### T-6.8 Phase 6 集成验证

- **内容**：
  ```bash
  python3 .codex/tests/test_obs_mem.py
  obs-mem doctor
  obs-mem search "401" --all-vault      # 应搜到 20-library/errors/ 中的条目
  obs-mem search "obs-mem" --all-vault   # 应搜到 20-library/tooling/ 中的条目
  ls 20-library/errors/ 20-library/tooling/ 20-library/playbooks/
  ```
- **依赖**：T-6.3, T-6.4, T-6.5, T-6.6, T-6.7
- **产出**：全部通过
- **验证**：所有命令返回 0

### T-6.9 Phase 6 Git Commit

- **内容**：`git add -A && git commit -m "v0.3 Phase 6: cross-project distill + library seed entries"`
- **依赖**：T-6.8
- **产出**：一个 commit
- **验证**：`git log --oneline -1`

---

## Phase 7 — 文档更新与清理

### 阶段目标

更新全部入口文档反映新架构，清理过渡期双写逻辑，完成验收。

---

### T-7.1 更新 README.md

- **内容**：
  - 目录结构章节更新为 v0.3（`10-projects/` + `20-library/` 在前）
  - 当前状态章节更新为 v0.3
  - obs-mem CLI 章节增加 `init-project` 和 `migrate-project` 命令说明
  - 写入行为章节更新 session-end 和 snapshot 的新路径
  - 搜索范围章节更新默认包含 `10-projects/` 和 `20-library/`
  - Agent 接管协议章节更新为三层模型
- **依赖**：T-6.9
- **产出**：`README.md` 更新
- **验证**：文件包含 "10-projects/" 和 "20-library/"

### T-7.2 更新 AGENTS.md

- **内容**：
  - Vault Purpose 章节更新为 project-first 描述
  - 分类列表更新：`10-projects/` 和 `20-library/` 在前，编号目录标注为"过渡期 / 全局笔记"
  - Agent Memory Workflow 章节更新：
    - 新线程接管时先读 `10-projects/<project>/status.md`
    - session-end 自动写到 `10-projects/` 和 progress.md
    - 经验库搜索建议
- **依赖**：T-6.9
- **产出**：`AGENTS.md` 更新
- **验证**：文件包含 "10-projects/" 和 "20-library/"

### T-7.3 更新 Home.md

- **内容**：
  - 增加 10-projects/ 快速入口
  - 增加 20-library/ 快速入口
  - 更新命令快速参考
- **依赖**：T-6.9
- **产出**：`Home.md` 更新
- **验证**：文件包含新入口

### T-7.4 更新 00-总览/Home.md

- **内容**：
  - Dashboard 增加项目视图：链接到各 `10-projects/<project>/status.md`
  - 增加经验库视图
- **依赖**：T-6.9
- **产出**：`00-总览/Home.md` 更新
- **验证**：文件包含新链接

### T-7.5 更新 00-总览/分类说明.md

- **内容**：
  - 增加 `10-projects/` 和 `20-library/` 的分类说明行
  - 编号目录标注为"过渡期保留 / 全局笔记"
- **依赖**：T-6.9
- **产出**：`00-总览/分类说明.md` 更新
- **验证**：文件包含新行

### T-7.6 更新 00-总览/项目索引.md

- **内容**：
  - 每个项目增加 `10-projects/<project>/` 路径和 wiki-link
  - 增加 status.md 和 progress.md 的直接链接
- **依赖**：T-6.9
- **产出**：`00-总览/项目索引.md` 更新
- **验证**：文件包含 10-projects/ 链接

### T-7.7 更新 Workplace CLAUDE.md

- **内容**：更新 `/Users/dkx/Documents/Workplace/CLAUDE.md`：
  - Agent Memory 章节增加 v0.3 三层接管协议
  - 新记录写入路径更新为 `10-projects/`
- **依赖**：T-6.9
- **产出**：`CLAUDE.md` 更新
- **验证**：文件包含 "10-projects/"

### T-7.8 移除双写兼容代码（可选，视稳定性决定）

- **内容**：
  - `cmd_session_end()` 中移除向旧编号目录写语义笔记的代码（或将 `--legacy-semantic` 默认改为关闭）
  - `cmd_snapshot()` 中移除向 `10-项目状态/` 双写的代码
  - 注意：此步可延后到确认稳定后执行
- **依赖**：T-7.1, T-7.2 (确认文档已更新)
- **产出**：代码清理
- **验证**：py_compile + 单测通过

### T-7.9 全量回归测试

- **内容**：
  ```bash
  # 1. 全部单测
  python3 .codex/tests/test_obs_mem.py

  # 2. 语法检查
  python3 -m py_compile .codex/bin/obs-mem
  python3 -m py_compile /Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py
  /usr/bin/python3 -m py_compile /Users/dkx/.codex/hooks/obs_mem_session_end.py

  # 3. JSON 校验
  python3 -m json.tool /Users/dkx/Documents/Workplace/.claude/settings.local.json

  # 4. doctor
  obs-mem doctor

  # 5. 完整端到端流程
  obs-mem init-project TestRegression
  obs-mem event --type command --category verification --cmd "regression test" --status ok
  obs-mem session-end --goal "回归测试" --summary "v0.3 全量验证" --capture-diff
  obs-mem snapshot --state "v0.3 回归测试通过"
  obs-mem search "回归" --all-vault
  obs-mem status
  obs-mem status --global

  # 6. 验证文件完整性
  ls 10-projects/testregression/{status.md,progress.md,rules.md,changes}
  cat 10-projects/testregression/progress.md | head -20

  # 7. 模拟 Codex Stop hook
  printf '%s' '{"session_id":"regression-test","turn_id":"t1","cwd":"/Users/dkx/Documents/Workplace","model":"gpt-5.5","transcript_path":"/tmp/test.jsonl","last_assistant_message":"v0.3 回归测试。"}' \
  | /usr/bin/python3 /Users/dkx/.codex/hooks/obs_mem_session_end.py

  # 8. 清理测试项目
  rm -rf 10-projects/testregression
  ```
- **依赖**：T-7.1 ~ T-7.8 全部完成
- **产出**：回归测试通过的完整日志
- **验证**：所有命令返回 0

### T-7.10 验收标准逐项确认

- **内容**：逐项核对 design-doc §10 验收标准：
  - [ ] `init-project` 创建完整目录 ✓
  - [ ] `session-end` 追加 progress.md + 生成 change record ✓
  - [ ] 变更记录含修改前/后内容 ✓
  - [ ] `snapshot` 写到 `10-projects/` ✓
  - [ ] `search` 默认搜 `10-projects/` + `20-library/` ✓
  - [ ] `distill` 可输出到 `20-library/` ✓
  - [ ] Raw/Sessions 路径不变 ✓
  - [ ] 全部单测 + hooks py_compile + doctor 通过 ✓
  - [ ] 至少 1 个项目完成迁移 ✓
  - [ ] `20-library/` 至少 3 条种子条目 ✓
- **依赖**：T-7.9
- **产出**：验收确认清单
- **验证**：全部 ✓

### T-7.11 Phase 7 Git Commit + 版本标签

- **内容**：
  ```bash
  git add -A && git commit -m "v0.3 Phase 7: docs updated, regression passed, release ready"
  git tag v0.3.0
  ```
- **依赖**：T-7.10
- **产出**：一个 commit + `v0.3.0` tag
- **验证**：`git tag | grep v0.3`

---

## 依赖关系总览

```
Phase 0 (准备)
T-0.1 ──→ T-0.2, T-0.3

Phase 1 (基础结构)
T-0.1 ──→ T-1.1, T-1.2
T-1.1 ──→ T-1.3, T-1.4
            ↓
T-0.2 ──→ T-1.9 → T-1.10 → T-1.11 → T-1.12 → T-1.13 → T-1.14
                      ↓
                    T-1.15
T-1.3, T-1.4, T-1.8, T-1.10 → T-1.11
T-1.14, T-1.15, T-1.16 → T-1.17 → T-1.18

Phase 2 (写入路径切换)
T-1.18 ──→ T-2.1, T-2.2, T-2.6, T-2.7, T-2.8, T-2.9
T-2.2 ──→ T-2.3 → T-2.4, T-2.5
T-2.1 ──→ T-2.4
T-2.7 ──→ T-2.10
T-2.4 ──→ T-2.11
T-2.6 ──→ T-2.12
T-2.7 ──→ T-2.13
T-2.1 ──→ T-2.14
T-2.11, T-2.12, T-2.13, T-2.14, T-2.8, T-2.9 → T-2.15 → T-2.16

Phase 3 (变更记录增强)
T-2.16 ──→ T-3.1, T-3.2
T-3.1, T-3.2, T-2.2 ──→ T-3.3
T-3.3 ──→ T-3.4, T-3.5
T-3.4, T-3.5 ──→ T-3.6
T-3.1 ──→ T-3.7
T-3.6, T-3.7 ──→ T-3.8 → T-3.9

Phase 4 (Hook 适配)
T-3.9 ──→ T-4.1
T-4.1 ──→ T-4.2
T-2.6 ──→ T-4.3
T-3.9 ──→ T-4.4
T-4.2 ──→ T-4.5
T-4.4 ──→ T-4.6
T-4.5, T-4.6 ──→ T-4.7 → T-4.8

Phase 5 (历史迁移)
T-4.8 ──→ T-5.1 → T-5.2 → T-5.3 → T-5.4
T-5.3, T-2.1 ──→ T-5.5
T-5.2 ──→ T-5.6
T-5.5 ──→ T-5.7
T-5.7 ──→ T-5.8
T-5.8 ──→ T-5.9 → T-5.10

Phase 6 (经验库)
T-5.10 ──→ T-6.1 → T-6.2
T-1.7, T-1.2 ──→ T-6.3, T-6.4, T-6.5
T-6.1 ──→ T-6.6
T-6.2 ──→ T-6.7
T-6.3 ~ T-6.7 ──→ T-6.8 → T-6.9

Phase 7 (文档与清理)
T-6.9 ──→ T-7.1 ~ T-7.7
T-7.1, T-7.2 ──→ T-7.8
T-7.1 ~ T-7.8 ──→ T-7.9 → T-7.10 → T-7.11
```

---

## 任务统计

| Phase | 任务数 | 描述 |
|-------|--------|------|
| Phase 0 | 3 | 准备与备份 |
| Phase 1 | 18 | 基础结构、模板、init-project |
| Phase 2 | 16 | 写入路径切换 |
| Phase 3 | 9 | 变更记录增强 |
| Phase 4 | 8 | Hook 适配 |
| Phase 5 | 10 | 历史迁移 |
| Phase 6 | 9 | 跨项目经验库 |
| Phase 7 | 11 | 文档更新与清理 |
| **合计** | **84** | |

---

## 关键路径

最长依赖链（决定最短交付时间）：

```
T-0.1 → T-0.2 → T-1.9 → T-1.10 → T-1.11 → T-1.12 → T-1.13 → T-1.14 → T-1.17 → T-1.18
→ T-2.2 → T-2.3 → T-2.4 → T-2.11 → T-2.15 → T-2.16
→ T-3.1 → T-3.3 → T-3.4 → T-3.6 → T-3.8 → T-3.9
→ T-4.1 → T-4.2 → T-4.5 → T-4.7 → T-4.8
→ T-5.1 → T-5.2 → T-5.3 → T-5.5 → T-5.7 → T-5.8 → T-5.9 → T-5.10
→ T-6.1 → T-6.2 → T-6.7 → T-6.8 → T-6.9
→ T-7.1 → T-7.9 → T-7.10 → T-7.11
```

**关键路径长度**：40 个任务节点

---

## 并行化机会

以下任务组内部无互相依赖，可并行执行：

| 并行组 | 可并行的任务 |
|--------|------------|
| Phase 1 模板 | T-1.3, T-1.4, T-1.5, T-1.6, T-1.7, T-1.8 (互相独立) |
| Phase 1 目录 | T-1.1, T-1.2 (互相独立) |
| Phase 2 独立改造 | T-2.6, T-2.7, T-2.8, T-2.9 (互相独立，都只依赖 T-1.18) |
| Phase 2 单测 | T-2.11, T-2.12, T-2.13, T-2.14 (互相独立) |
| Phase 3 函数 | T-3.1, T-3.2 (互相独立) |
| Phase 4 hooks | T-4.3, T-4.4 (互相独立) |
| Phase 6 种子条目 | T-6.3, T-6.4, T-6.5 (互相独立) |
| Phase 7 文档 | T-7.1 ~ T-7.7 (互相独立) |
