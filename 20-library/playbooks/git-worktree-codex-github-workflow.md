---
created: 2026-05-11
updated: 2026-05-11
type: library-entry
category: playbooks
tags:
  - git
  - github
  - worktree
  - codex
  - agent-memory
source_projects:
  - workplace
---

# Git、Worktree、Codex 与 GitHub Desktop 开发管理手册

## 触发场景

本地项目已经开发到一个可用版本，例如 `v0.4.0`，后续希望所有变更都能被审查、回滚、隔离开发，并同步到 GitHub。此时不要继续只靠本地文件夹和手工备份，应把 GitHub 远端、tag、分支、worktree、Codex 记录流程一起固定下来。

## 核心概念

- Git 仓库：本地历史数据库，记录每次提交。
- GitHub 仓库：远端备份和协作入口，例如 `https://github.com/dkxSec/AMK_managent`。
- `main`：稳定主线，只放已经验收过的结果。
- branch：一条开发线，例如 `feature/update-docs`、`hotfix/fix-hook`。
- tag：固定版本点，例如 `v0.4.0`，用于以后准确回到某个版本。
- worktree：同一个 Git 仓库的多个工作目录，可以让多个分支同时打开，不需要来回切换。
- GitHub Desktop：适合看 diff、提交、push/pull、处理简单冲突。
- Codex：适合执行具体改动、跑测试、生成记录、总结变更，但应在明确分支或 worktree 内工作。
- `obs-mem`：把关键操作、验证结果和经验沉淀到 Obsidian 知识库。

## 当前项目基线

本项目的推荐基线状态：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge

git status --short --branch
git log --oneline --decorate -5
git remote -v
git tag --list
```

期望结果：

- 当前分支是 `main`。
- `origin` 指向 GitHub 仓库。
- `main` 跟踪 `origin/main`。
- `v0.4.0` tag 指向 v0.4 完成提交。
- 工作树在开始新任务前应尽量干净。

## 一次性初始化

如果 GitHub 远端还没有配置：

```bash
git remote add origin https://github.com/dkxSec/AMK_managent.git
git branch -M main
git push -u origin main
```

如果要固定当前版本：

```bash
git tag -a v0.4.0 -m "Agent Knowledge Base v0.4 complete"
git push origin v0.4.0
```

GitHub 不支持账号密码推送。首次认证建议使用 GitHub CLI：

```bash
gh auth login -h github.com -p https -w
gh auth setup-git
git push -u origin main
```

## 启用 worktree

先让 Git 忽略本地 worktree 目录：

```bash
printf '\n.worktrees/\n' >> .gitignore
git add .gitignore
git commit -m "Ignore local git worktrees"
git push origin main
```

验证规则生效：

```bash
git check-ignore -v .worktrees/example
```

## 日常开发流程

每个新需求都从 `main` 创建独立 worktree：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge
git status --short --branch
git pull --ff-only

git worktree add .worktrees/<task-name> -b feature/<task-name>
cd .worktrees/<task-name>
```

进入 worktree 后先跑基线验证：

```bash
python3 .codex/tests/test_obs_mem.py
python3 -m py_compile .codex/bin/obs-mem
```

开发完成后提交：

```bash
git status --short
git diff
git add <changed-files>
git commit -m "Implement <task>"
```

合并回 `main`：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge
git pull --ff-only
git merge --no-ff feature/<task-name>
python3 .codex/tests/test_obs_mem.py
git push origin main
```

清理 worktree：

```bash
git worktree remove .worktrees/<task-name>
git branch -d feature/<task-name>
```

## 新功能开发：worktree + Codex + GitHub Desktop 图文流程

### 0. 先把 `main` 收干净

开始新功能前，主目录应该没有未提交改动，并且本地提交已经 push 到 GitHub。GitHub Desktop 中看到 `No local changes` 表示没有未提交文件；如果顶部显示 `Push origin` 和数字，表示本地还有提交没推到 GitHub，需要先 push。

![GitHub Desktop 无本地改动但有待 push 提交](assets/git-worktree-codex-github-workflow/github-desktop-no-local-changes-push-origin.png)

终端检查命令：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge
git status --short --branch
git pull --ff-only
git push origin main
```

如果 `git status --short --branch` 只显示类似 `## main...origin/main`，说明没有未提交文件。如果显示 `[ahead 1]`，说明本地有 1 个提交还没 push。

### 1. 创建新功能 worktree

建议由终端创建 worktree，而不是在主目录里直接切分支：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge
git pull --ff-only
git worktree add .worktrees/feature-v0.5-doc-index -b feature/v0.5-doc-index
```

这样会得到一个独立目录：

```text
/Users/dkx/Documents/Workplace/Knowledge/.worktrees/feature-v0.5-doc-index
```

后续 Codex 和 GitHub Desktop 都应该操作这个 worktree 目录，而不是主目录。

### 2. 把 worktree 加到 GitHub Desktop

GitHub Desktop 的分支菜单适合查看当前分支和创建简单分支。若使用 worktree，优先用菜单 `File -> Add Local Repository...` 添加 worktree 目录。

![GitHub Desktop 分支菜单和 New Branch 入口](assets/git-worktree-codex-github-workflow/github-desktop-branch-menu-new-branch.png)

添加时选择：

```text
/Users/dkx/Documents/Workplace/Knowledge/.worktrees/feature-v0.5-doc-index
```

添加后确认顶部显示：

- Current Repository 是该 worktree 对应的仓库。
- Current Branch 是 `feature/v0.5-doc-index`。
- Changes 面板只显示这个功能分支里的改动。

如果只是很小的单任务，也可以在 GitHub Desktop 分支菜单中点 `New Branch` 从 `main` 新建分支。但多任务并行时，worktree 更稳，因为每个任务都有独立目录。

### 3. 让 Codex 在 worktree 里开发

给 Codex 的指令要明确目录和分支边界：

```text
请在 /Users/dkx/Documents/Workplace/Knowledge/.worktrees/feature-v0.5-doc-index 里开发。
开始前检查 git status --short --branch，确认当前分支是 feature/v0.5-doc-index。
不要修改 /Users/dkx/Documents/Workplace/Knowledge 主目录。
完成后运行测试，说明改动文件和验证结果。
```

如果 Codex 需要调用 `obs-mem`，并且你希望这些记录进入功能分支的 PR，`OBS_MEM_VAULT` 应指向当前 worktree，而不是主目录：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge/.worktrees/feature-v0.5-doc-index

OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge/.worktrees/feature-v0.5-doc-index \
OBS_MEM_AGENT=codex \
.codex/bin/obs-mem event \
  --type command \
  --category verification \
  --cmd "python3 .codex/tests/test_obs_mem.py" \
  --status ok \
  --note "功能分支验证通过"
```

如果你只想把过程记录写入主知识库，而不放进 PR，则继续使用主 vault 路径：

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge
```

同一个任务里不要混用两个 vault 路径，否则记录会分散到不同工作树。

### 4. 在 GitHub Desktop 中提交和 push

Codex 完成后，用 GitHub Desktop 查看 Changes：

1. 确认文件列表只包含本次功能需要的改动。
2. 点每个文件看 diff。
3. 在 `Summary` 填 commit message，例如 `Implement document index workflow`。
4. 点击 `Commit to feature/v0.5-doc-index`。
5. 点击 `Push origin` 发布分支。

如果 Commit 按钮点不了，通常是 `Summary` 没填，或者没有勾选任何 changed files。

### 5. 在 GitHub 上开 PR

push 后可以在 GitHub Desktop 或 GitHub 网页创建 Pull Request：

```text
base: main
compare: feature/v0.5-doc-index
```

PR 检查重点：

- diff 是否只包含本功能。
- 是否包含必要的测试或文档。
- 是否有意外的 `Raw`、`Session`、临时文件或截图。
- 如果包含 `obs-mem` 记录，确认它们确实属于本功能。

合并后同步主目录：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge
git pull --ff-only
```

清理 worktree：

```bash
git worktree remove .worktrees/feature-v0.5-doc-index
git branch -d feature/v0.5-doc-index
```

### 6. 常见错误

- 在 `main` 还有未提交文件时开新功能，导致脏改动混进功能分支。
- 在主目录让 Codex 开发，但以为它在 worktree 里。
- worktree 里调用 `obs-mem` 却把 `OBS_MEM_VAULT` 指向主目录，导致 PR 缺少本次记录。
- GitHub Desktop 当前仓库仍是主目录，却误以为在功能 worktree。
- commit 后忘记点 `Push origin`，导致 GitHub 上看不到分支或提交。

## Codex 本地模式、云端和“移交至工作树”

Codex 底部的工作模式菜单通常用于决定当前任务在哪里继续执行。截图里的几个入口可以这样理解：

- `在本地处理`：Codex 直接在你这台电脑的当前目录读写文件、运行命令、使用本地 Git。适合本项目这种 Obsidian vault、GitHub Desktop、`.codex/bin/obs-mem` 都在本机的工作。
- `关联 Codex web`：把当前任务与 Codex web 侧关联，便于从网页继续上下文或查看任务，但实际文件是否能直接操作取决于 web 侧是否有对应环境。
- `发送至云端`：把任务交给云端环境处理。若按钮不可用，通常表示当前任务、仓库、权限或环境不满足云端执行条件。
- `移交至工作树`：把当前对话/任务切换到一个独立 worktree 继续，目的是让后续改动不污染当前主目录或 `main` 分支。

推荐规则：

- 文档查阅、GitHub Desktop 截图、本机 Obsidian vault、需要读写本地路径时，优先 `在本地处理`。
- 新功能或风险较高的改动，优先先创建 worktree，再让 Codex 在 worktree 里继续。
- 如果已经在主目录聊清楚需求，但还没开始改文件，可以用 `移交至工作树` 把接下来的实现放进隔离目录。
- 不要在 `main` 有未提交文件时移交或开新功能，除非这些文件就是本次任务的一部分。

使用 `移交至工作树` 前，先在主目录确认状态：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge
git status --short --branch
git worktree list
```

如果主目录干净，可以让 Codex 创建或使用一个 worktree：

```text
请把这个任务移交到新的 worktree，分支名用 feature/<task-name>。
worktree 路径使用 /Users/dkx/Documents/Workplace/Knowledge/.worktrees/<task-name>。
移交后先运行 git status --short --branch，确认不在 main。
```

移交后，所有后续命令都应该在 worktree 里运行：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge/.worktrees/<task-name>
git status --short --branch
```

判断是否移交成功：

- `git status --short --branch` 显示 `feature/<task-name>`，不是 `main`。
- `pwd` 显示路径在 `.worktrees/<task-name>` 下。
- GitHub Desktop 顶部 Current Branch 也显示对应功能分支。

如果移交后发现目录不对，先停止改文件，重新确认 `pwd` 和 `git status --short --branch`。

## 不上传 GitHub 时，本地 Git 和 worktree 还能怎么用

可以。Git 和 worktree 都是本地能力，不依赖 GitHub。GitHub 只是远端备份、PR 审查和多设备同步入口。

如果完全只做本地管理：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge
git status --short --branch
git log --oneline --decorate -10
git tag --list
```

本地创建功能 worktree：

```bash
git worktree add .worktrees/local-doc-update -b local/doc-update
cd .worktrees/local-doc-update
```

本地开发、测试、提交：

```bash
python3 .codex/tests/test_obs_mem.py
git add <changed-files>
git commit -m "Update local docs"
```

本地合并回 `main`：

```bash
cd /Users/dkx/Documents/Workplace/Knowledge
git merge --no-ff local/doc-update
```

本地打版本：

```bash
git tag -a v0.5.0-local -m "Local v0.5 checkpoint"
```

本地清理 worktree：

```bash
git worktree remove .worktrees/local-doc-update
git branch -d local/doc-update
```

只用本地 Git 的优点：

- 不需要网络和 GitHub 认证。
- 仍然可以提交、回滚、打 tag、开多个 worktree。
- 私密内容不会上传到 GitHub。

只用本地 Git 的限制：

- 电脑损坏或目录丢失时，GitHub 上没有备份。
- 没有网页 PR，也不方便跨设备查看 diff。
- 多人协作和外部审查会困难很多。

本地-only 项目也建议定期做一个离线备份：

```bash
cd /Users/dkx/Documents/Workplace
git clone --mirror Knowledge Knowledge.git.backup
```

或至少把整个仓库目录纳入 Time Machine / 外部硬盘 / NAS 备份。

## Codex 中怎么用 Git

让 Codex 做开发前，先明确任务所在目录：

- 小改动：可以直接在主仓库做，但必须先确认 `git status --short --branch`。
- 功能、修复、重构、文档批量整理：先创建 worktree，再让 Codex 在 worktree 里工作。
- 不要让 Codex 在工作树很脏时直接改同一批文件，除非你明确要它接着已有变更继续做。

推荐对 Codex 这样下指令：

```text
请在 /Users/dkx/Documents/Workplace/Knowledge/.worktrees/<task-name> 里完成这个改动。
开始前检查 git status，完成后运行测试，并说明改了哪些文件。
不要回滚我已有的改动。
```

如果需要记录到知识库，让 Codex 调用：

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem event \
  --type command \
  --category verification \
  --cmd "<command>" \
  --status ok \
  --note "<result>"
```

任务完成后再写 session：

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem session-end \
  --goal "<goal>" \
  --summary "<summary>" \
  --verification "<checks>" \
  --next "<next action>"
```

## GitHub Desktop 怎么用

GitHub Desktop 更适合做这些事：

- 查看 changed files 和 diff。
- 写 commit message 并提交。
- 点击 Push origin / Pull origin。
- 查看当前分支。
- 做简单的分支切换和 merge。

不建议用 GitHub Desktop 做这些事：

- 创建复杂 worktree。
- 在多个并行任务之间来回切目录。
- 处理需要精确命令的认证、tag、远端修复。

常见安全流程：

1. 用终端创建 worktree。
2. 在 GitHub Desktop 里 `File -> Add Local Repository...` 添加该 worktree 目录。
3. 用 GitHub Desktop 看 diff 和提交。
4. 用终端或 GitHub Desktop push 分支。
5. 合并后删除 worktree。

## 版本发布流程

当一个版本完成后：

```bash
git status --short --branch
python3 .codex/tests/test_obs_mem.py
python3 -m py_compile .codex/bin/obs-mem

git tag -a v0.5.0 -m "Agent Knowledge Base v0.5 complete"
git push origin main
git push origin v0.5.0
```

如果只想查看旧版本：

```bash
git switch --detach v0.4.0
```

如果要从旧版本拉修复：

```bash
git worktree add .worktrees/hotfix-v0.4 -b hotfix/v0.4 v0.4.0
```

## 回滚和恢复

查看最近历史：

```bash
git log --oneline --decorate -10
```

撤销一个已经提交的变更，优先用 `revert`：

```bash
git revert <commit-sha>
git push origin main
```

不要随便使用：

```bash
git reset --hard
```

除非已经确认要丢弃本地改动，并且知道会删除什么。

## 新任务检查清单

- `git status --short --branch` 是否干净。
- `git pull --ff-only` 是否成功。
- 是否需要新 worktree。
- 分支名是否清楚，例如 `feature/github-docs`。
- 改动前是否知道验收命令。
- 改动后是否运行测试。
- 是否写入 `obs-mem` 记录关键命令、验证和下一步。
- 合并后是否 push 到 GitHub。
- 发布版本时是否打 tag 并推送 tag。

## 反例 / 边界

- 不要在 `main` 上同时做多个未完成任务。
- 不要把 `.worktrees/` 目录提交进仓库。
- 不要用 GitHub 密码推送，使用 `gh auth login` 或 token。
- 不要把 `obs-mem` 记录、代码改动、临时实验混在一个没有说明的提交里。
- 不要在未确认当前目录的情况下让 Codex 修改文件。

## 来源

- [[10-projects/workplace/changes/2026-05-11--github-remote-v04-baseline--workplace]]
- [[99-系统记录/Sessions/workplace/2026-05-11-github-remote-v04-baseline]]
- [[10-projects/workplace/status]]
