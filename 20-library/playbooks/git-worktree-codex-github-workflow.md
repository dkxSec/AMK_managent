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
