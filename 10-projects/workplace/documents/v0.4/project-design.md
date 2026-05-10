---
created: 2026-05-10
updated: 2026-05-10
type: project-design
version: v0.4
status: draft
project: Workplace
tags:
  - agent-memory
  - knowledge-base
  - v0.4
---

# Agent Knowledge Base v0.4 — 技术设计文档

> 本文档对应 PRD v0.4，描述三个核心方向的技术实现设计：**文档版本化层（Documents Layer）**、**progress.md 格式重构**、**多项目 hook 自动落地**。

---

## 一、总体架构变更

### 目录结构扩展

v0.4 在 v0.3 三层模型基础上，新增 Documents 层：

```text
10-projects/<project>/
├── status.md            ← HOT: 当前状态快照
├── progress.md          ← WARM: 变更时间线（格式重构）
├── rules.md             ← 项目规则与约定
├── changes/             ← WARM: 单条变更记录（session-end 生成）
└── documents/           ← NEW: 版本化文档层
    ├── README.md        ← 自动维护的版本索引
    ├── v0.3/            ← 已归档版本（只读）
    │   ├── PRD.md
    │   ├── project-design.md
    │   └── implementation-plan.md
    └── v0.4/            ← 当前版本
        ├── PRD.md
        ├── project-design.md    ← 本文件
        └── implementation-plan.md
```

### 数据流变更

```
用户/Agent 工作
      │
      ├─ Stop hook → obs-mem session-end → progress.md (新格式)
      │                                  → changes/
      │                                  → 99-系统记录/Sessions/
      │
      ├─ init-project → 10-projects/<project>/documents/ (新增)
      │
      ├─ register     → .agent-memory.json (新命令)
      │              → 10-projects/<project>/documents/
      │
      └─ index-projects → 00-总览/项目索引.md (新命令)
```

---

## 二、R1 设计：文档版本化层

### 2.1 目录初始化设计

**修改 `ensure_project_dirs()` 函数**，新增 `documents/` 目录创建：

```python
def ensure_project_dirs(vault: str, project: str) -> None:
    """创建/确认项目标准目录结构（幂等）"""
    slug = project.lower()
    base = os.path.join(vault, "10-projects", slug)

    # 现有目录
    os.makedirs(os.path.join(base, "changes"), exist_ok=True)

    # v0.4 新增：documents/ 目录
    docs_dir = os.path.join(base, "documents")
    os.makedirs(docs_dir, exist_ok=True)

    # 创建占位文件（空目录在 git 中不可追踪）
    gitkeep = os.path.join(docs_dir, ".gitkeep")
    if not os.path.exists(gitkeep):
        open(gitkeep, "w").close()

    # 创建 documents/README.md（若不存在）
    _ensure_documents_readme(vault, project)
```

**`_ensure_documents_readme()` 逻辑**：

```python
def _ensure_documents_readme(vault: str, project: str) -> None:
    slug = project.lower()
    readme_path = os.path.join(vault, "10-projects", slug, "documents", "README.md")
    if os.path.exists(readme_path):
        return

    content = f"""# {project} — 文档版本索引

| 版本 | 文档 | 创建时间 |
|------|------|---------|
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(content)
```

### 2.2 documents/README.md 自动更新

新增 `update_documents_readme(vault, project, version, doc_names, date)` 函数：

```python
def update_documents_readme(
    vault: str,
    project: str,
    version: str,          # e.g. "v0.4"
    doc_names: list[str],  # e.g. ["PRD", "project-design"]
    date: str,             # e.g. "2026-05-10"
) -> None:
    """在 documents/README.md 中更新版本行（幂等，版本已存在则跳过）"""
    slug = project.lower()
    readme_path = os.path.join(vault, "10-projects", slug, "documents", "README.md")

    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 若此版本行已存在，跳过
    if f"| {version} |" in content:
        return

    # 构造 wiki-link 列表
    links = ", ".join(
        f"[[10-projects/{slug}/documents/{version}/{name}|{name}]]"
        for name in doc_names
    )
    new_row = f"| {version} | {links} | {date} |\n"

    # 插入到表格末尾（在最后一个 | 行之后）
    content += new_row
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(content)
```

### 2.3 status.md 版本文档章节

**`snapshot` 命令**接受新参数 `--current-version`，在 `status.md` 末尾写入（或更新）`## 版本文档` 章节：

```python
def update_status_version_docs(
    vault: str,
    project: str,
    version: str,
    doc_names: list[str],
) -> None:
    """在 status.md 末尾维护 ## 版本文档 章节"""
    slug = project.lower()
    status_path = os.path.join(vault, "10-projects", slug, "status.md")

    section_header = "## 版本文档"
    links = "\n".join(
        f"- [[10-projects/{slug}/documents/{version}/{name}]]"
        for name in doc_names
    )
    section_content = f"""{section_header}

当前版本：{version}

{links}
"""
    # 读取现有内容，替换或追加 ## 版本文档 章节
    ...
```

### 2.4 新增模板文件

在 `95-模板/` 下新增 4 个模板，各含标准 frontmatter 和章节骨架：

| 模板文件 | type 字段 | 主要章节 |
|---------|----------|---------|
| `project-prd.md` | `prd` | 背景、目标用户、需求详述、非功能需求、验收标准 |
| `project-design.md` | `project-design` | 总体架构、各模块设计、数据流、接口设计 |
| `project-implementation-plan.md` | `implementation-plan` | Phase 划分、任务列表（T-N.M 格式）、验收标准 |
| `project-adr.md` | `adr` | 背景、决策、选项对比、结论、后续 |

---

## 三、R2 设计：progress.md 格式重构

### 3.1 新条目格式规范

**目标格式**（Obsidian callout + 折叠）：

```markdown
## YYYY-MM-DD HH:MM — <人类可读标题>

> [!summary]- 概览
> **分类**: <category> | **Agent**: <agent>
> **影响文件**: `<file1>`, `<file2>`（共 N 个）

**变更摘要**: <一到两句自然语言描述>

- [[10-projects/<project>/changes/<slug>|📋 变更详情]]
- [[99-系统记录/Sessions/<project>/<slug>|🗂 Session 记录]]
```

**字段约束**：

| 字段 | 约束 |
|------|------|
| `## 标题` | `YYYY-MM-DD HH:MM — <标题>`；标题禁止为 "Codex 自动记录本轮响应结束" |
| `[!summary]-` | callout 使用可折叠 `-` 语法，默认折叠元数据 |
| 影响文件 | 仅显示文件名（无绝对路径），超过 3 个时写 "共 N 个" |
| **变更摘要** | 纯自然语言，无 JSON，无代码块 |
| 链接行 | 若无 changes 记录则省略 📋 行；若无 session 记录则省略 🗂 行 |

### 3.2 `append_progress_entry()` 函数重构

**函数签名变更**：

```python
def append_progress_entry(
    vault: str,
    project: str,
    title: str,           # 人类可读标题（已去噪）
    summary: str,         # 自然语言摘要（已过滤 JSON）
    category: str,        # fix|tooling|change|idea|learning|playbook|inbox
    agent: str,           # claude|codex
    files: list[str],     # 影响的文件名列表（不含路径）
    change_slug: Optional[str] = None,    # 对应 changes/ 记录的 slug
    session_slug: Optional[str] = None,  # 对应 Session 记录的 slug
    session_id: Optional[str] = None,    # 用于去重检查
    timestamp: Optional[str] = None,     # 覆盖自动时间戳（测试用）
) -> bool:  # 返回 True=写入，False=跳过（去重）
```

**关键实现逻辑**：

```python
# 1. 去重检查
if session_id and _progress_has_session(progress_path, session_id):
    return False  # 已存在同 session_id 的条目，跳过

# 2. 构造影响文件摘要
if len(files) <= 3:
    file_summary = ", ".join(f"`{f}`" for f in files)
else:
    file_summary = f"`{'`, `'.join(files[:2])}`（共 {len(files)} 个）"

# 3. 构造条目文本（callout 格式）
entry = f"""## {ts} — {title}

> [!summary]- 概览
> **分类**: {category} | **Agent**: {agent}
> **影响文件**: {file_summary}

**变更摘要**: {summary}

"""
if change_slug:
    entry += f"- [[10-projects/{slug}/changes/{change_slug}|📋 变更详情]]\n"
if session_slug:
    entry += f"- [[99-系统记录/Sessions/{slug}/{session_slug}|🗂 Session 记录]]\n"

# 4. fcntl.flock 保护写入（v0.3 已有）
```

### 3.3 去重实现

```python
def _progress_has_session(progress_path: str, session_id: str) -> bool:
    """检查 progress.md 中是否已存在同 session_id 条目（快速扫描）"""
    if not os.path.exists(progress_path):
        return False
    marker = f"session_id:{session_id}"  # 可在 callout 中写入隐藏标记
    try:
        with open(progress_path, "r", encoding="utf-8") as f:
            return marker in f.read()
    except OSError:
        return False
```

> **隐藏标记设计**：在 callout 内嵌入 `<!-- session_id:xxx -->` HTML 注释，Obsidian 渲染时不可见，扫描时可检测。

### 3.4 Stop hook 摘要提取改进

**当前问题**：`last_assistant_message` 直接截取前 N 字，包含 JSON 时写脏数据。

**新的提取逻辑**（`extract_summary(message: str) -> str`）：

```python
def extract_summary(message: str) -> str:
    """从 assistant 消息中提取人类可读摘要"""

    # 移除代码块（``` ... ```）
    msg = re.sub(r'```[\s\S]*?```', '', message)

    # 移除 JSON 对象块（{ ... }）— 仅移除独占段落的 JSON
    msg = re.sub(r'^\s*\{[\s\S]*?\}\s*$', '', msg, flags=re.MULTILINE)

    # 按段落分割，取最后一个非空段落
    paragraphs = [p.strip() for p in msg.split('\n\n') if p.strip()]

    if not paragraphs:
        return "本轮 Agent 响应结束（无明确摘要）"

    # 取最后一个段落，截取前 120 字
    return paragraphs[-1][:120]
```

**标题去噪逻辑**（`extract_title(message: str, slug: str) -> str`）：

```python
def extract_title(message: str, slug: str) -> str:
    """从消息或 slug 提取人类可读标题"""

    # slug 优先（用户/agent 明确传入）
    if slug and slug != "auto":
        return slug.replace("-", " ").strip()

    # 从 summary 中取第一句话（句号/换行截断）
    summary = extract_summary(message)
    title = re.split(r'[。\n]', summary)[0][:30].strip()

    if not title or title == "本轮 Agent 响应结束（无明确摘要）":
        return f"Agent 响应 {datetime.now().strftime('%H:%M')}"

    return title
```

---

## 四、R3 设计：多项目 Hook 落地

### 4.1 Hook 预初始化逻辑（Pre-init）

**在 `resolve_project()` 之后、写入之前**，新增项目存在性检查：

```python
def ensure_project_initialized(vault: str, project: str) -> None:
    """若项目目录不存在，自动初始化（pre-init 策略）"""
    slug = project.lower()
    project_dir = os.path.join(vault, "10-projects", slug)

    if not os.path.isdir(project_dir):
        # 自动初始化：创建目录结构 + 基础文件
        ensure_project_dirs(vault, project)
        _write_initial_status(vault, project)
        _write_initial_progress(vault, project)
        _write_initial_rules(vault, project)

        # 记录到 vault 日志
        _log(vault, f"[pre-init] Auto-initialized project: {project}")
```

**触发时机**：`event`、`session-end`、`snapshot` 命令在调用主逻辑前执行此检查。

### 4.2 `obs-mem register` 命令设计

```bash
obs-mem init-project <ProjectName> --workspace <path> [--register]
```

**处理流程**：

```
1. slug = ProjectName.lower()
2. ensure_project_dirs(vault, project)       # 创建 10-projects/<slug>/
3. _write_initial_files(vault, project)       # status.md / progress.md / rules.md
4. if --register:
   a. config_path = workspace/.agent-memory.json
   b. config = {"project": ProjectName, "vault": vault}
   c. 写入 config_path（若已存在则检查冲突，无冲突则跳过）
   d. 输出确认：✓ Registered {ProjectName} → {config_path}
5. _update_project_index(vault, project)      # 更新 00-总览/项目索引.md
```

**幂等性保证**：
- `os.makedirs(..., exist_ok=True)` — 目录已存在不报错
- `.agent-memory.json` 已存在时：若 `project` 字段相同则跳过，若不同则提示冲突（不覆盖）
- `status.md` 已存在时跳过（不覆盖用户数据）

### 4.3 `obs-mem index-projects` 命令设计

**功能**：扫描 `10-projects/` 所有子目录，读取 `status.md` frontmatter，更新 `00-总览/项目索引.md`。

```python
def cmd_index_projects(vault: str) -> None:
    projects_dir = os.path.join(vault, "10-projects")
    index_path = os.path.join(vault, "00-总览", "项目索引.md")

    rows = []
    for slug in sorted(os.listdir(projects_dir)):
        project_dir = os.path.join(projects_dir, slug)
        if not os.path.isdir(project_dir):
            continue

        status_path = os.path.join(project_dir, "status.md")
        fm = _read_frontmatter(status_path)  # 解析 YAML frontmatter

        project_name = fm.get("project", slug)
        status = fm.get("status", "unknown")
        updated = fm.get("updated", "—")

        # 查找最新版本文档（documents/ 目录中最新 vX.Y 子目录）
        latest_doc_link = _get_latest_doc_link(vault, slug)

        status_link = f"[[10-projects/{slug}/status|status]]"
        rows.append(
            f"| {project_name} | {status_link} | {status} | {updated} | {latest_doc_link} |"
        )

    # 更新 项目索引.md 中的表格（替换 ## 已注册项目 section）
    _update_index_table(index_path, rows)
```

**输出格式**：

```markdown
## 已注册项目

| 项目 | 目录 | 状态 | 最近更新 | 文档 |
|------|------|------|---------|------|
| Workplace | [[10-projects/workplace/status\|status]] | active | 2026-05-10 | [[10-projects/workplace/documents/v0.4/PRD\|PRD v0.4]] |
| Tools | [[10-projects/tools/status\|status]] | active | 2026-05-10 | — |
```

### 4.4 项目解析优先级（不变）

v0.4 保持 v0.3 的解析优先级，仅新增 pre-init 保护：

```
1. 命令参数 --project
2. 环境变量 OBS_MEM_PROJECT
3. 最近的 .agent-memory.json（向上遍历至根目录）
4. workspace 目录名（Workplace 下直接子目录）
5. git repo 名
6. "Workplace"（最终回落）
```

---

## 五、接口设计汇总

### 新增函数

| 函数 | 模块位置 | 说明 |
|------|---------|------|
| `ensure_project_initialized(vault, project)` | obs-mem | pre-init 守卫 |
| `update_documents_readme(vault, project, version, docs, date)` | obs-mem | 维护 documents/README.md |
| `update_status_version_docs(vault, project, version, docs)` | obs-mem | 更新 status.md 版本文档章节 |
| `extract_summary(message)` | obs-mem / stop-hook | 从 assistant 消息提取摘要 |
| `extract_title(message, slug)` | obs-mem / stop-hook | 去噪标题 |
| `_progress_has_session(progress_path, session_id)` | obs-mem | 去重检查 |
| `cmd_index_projects(vault)` | obs-mem | `index-projects` 命令实现 |

### 修改函数

| 函数 | 变更说明 |
|------|---------|
| `ensure_project_dirs()` | 新增 `documents/` 目录和 README.md 创建 |
| `append_progress_entry()` | 重构为 callout 格式，新增去重、files 摘要 |
| `cmd_init_project()` | 新增 `--workspace` 和 `--register` 参数 |

### 新增 CLI 命令

| 命令 | 说明 |
|------|------|
| `obs-mem init-project <Name> --workspace <path> --register` | 初始化 + 注册 `.agent-memory.json` |
| `obs-mem index-projects` | 扫描并更新 `00-总览/项目索引.md` |

---

## 六、向后兼容设计

### progress.md 渐进迁移

- **新写入条目**：使用 callout 格式
- **历史条目**：保持原格式不动（不批量迁移）
- **混合文件**：Obsidian 可正常渲染（老格式条目以 `## 标题` 呈现，新格式带 callout）

### 目录兼容

- `documents/` 为纯新增目录，不影响现有 `changes/`、`status.md`、`progress.md` 路径
- `ensure_project_dirs()` 使用 `exist_ok=True`，已有目录不会被清空

### 测试兼容

- 现有 12 个测试用例继续保持通过（`append_progress_entry` 参数新增为可选参数，保持向后兼容）
- 新增测试覆盖新函数和命令

---

## 七、测试设计

### 新增测试用例（纲要）

| 测试 | 覆盖场景 |
|------|---------|
| `test_ensure_project_dirs_creates_documents` | 验证 `documents/` 和 `.gitkeep` 被创建 |
| `test_documents_readme_created_on_init` | 验证 `documents/README.md` 存在且含表头 |
| `test_update_documents_readme_adds_row` | 验证新增版本行写入 |
| `test_update_documents_readme_idempotent` | 验证同版本不重复写入 |
| `test_progress_callout_format` | 验证新格式含 `> [!summary]-` 和 `**变更摘要**` |
| `test_progress_dedup_by_session_id` | 验证同 session_id 第二次写入返回 False |
| `test_extract_summary_skips_json` | 验证 JSON 消息被跳过，返回自然语言段落 |
| `test_extract_title_no_default_noise` | 验证标题不等于 "Codex 自动记录本轮响应结束" |
| `test_register_creates_agent_memory_json` | 验证 `--register` 写入 `.agent-memory.json` |
| `test_register_idempotent` | 验证重复 register 不报错 |
| `test_index_projects_generates_table` | 验证 `index-projects` 输出包含项目行 |

---

## 八、实施阶段规划

详见 `implementation-plan.md`，概要如下：

| Phase | 内容 | 估算工作量 |
|-------|------|---------|
| Phase 1 | Documents 层：目录初始化、README.md、模板、status.md 章节 | 中 |
| Phase 2 | progress.md 格式重构：callout 格式、去重、文件摘要 | 中 |
| Phase 3 | Stop hook 摘要质量改进：extract_summary、extract_title | 小 |
| Phase 4 | 多项目 hook：pre-init、register 命令、index-projects 命令 | 中 |
| Phase 5 | 测试补全与验收 | 小 |
