---
created: 2026-05-10
updated: 2026-05-10
type: library-entry
category: errors
tags:
  - agent-memory
  - git
  - codex-hook
source_projects:
  - workplace
---

# Codex Stop Hook 导致工作区反复变脏

## 触发场景

合并前清理分支时，`git status` 显示大量未提交改动。主体改动已经通过 `git add -A` 和提交收进 Git 历史后，工作区仍会在最终回复或下一轮响应结束后再次出现少量脏文件，例如：

- `10-projects/<project>/progress.md`
- `99-系统记录/Raw/<project>/<date>.jsonl`
- `99-系统记录/Logs/<date>-codex-hook.log`
- `99-系统记录/Sessions/<project>/<date>-codex-stop-*.md`
- `10-projects/<project>/changes/<date>--codex-stop-*--<project>.md`

根因不是 Git 提交失败，也不是文件损坏，而是 Codex 全局 Stop hook 在响应结束时自动调用 `obs-mem session-end --capture-diff`。如果清理过程中或最终回复前没有暂停这个 hook，那么最后一次 `git status` 之后仍可能被 hook 追加新记录，造成“刚提交完又脏”的循环。

## 解法

- 先只读盘点：运行 `git status --short`、`git diff --stat`，按来源区分结构迁移、系统记录、自动 hook 记录和手工文档改动。
- 如果大量 `D` 和 `??` 是旧路径到新路径迁移，优先用 `git add -A` 让 Git 识别 rename，不要手动删除或回滚 Obsidian 笔记。
- 在最终收口前暂停 Stop hook，例如把 `/Users/dkx/.codex/hooks.json` 中的 `Stop` 配置临时改为 `[]`。
- 暂停后再执行 `git add -A && git commit --amend --no-edit` 或创建新的清理提交，把最后一批自动记录纳入历史。
- 最后再运行 `git status --short`；只有输出为空，才能认为工作区真的清理完成。
- 如果后续需要恢复自动记录，再恢复 Stop hook；不要在合并前立即恢复，否则最终回复可能再次写入新记录。

## 适用条件

- 仓库使用 Codex Stop hook 自动写 Obsidian Agent Memory。
- `git status` 中反复出现 `codex-stop-*`、Raw JSONL、hook log、`progress.md` 等自动记录文件。
- 清理动作本身已提交，但最终回复或下一轮响应结束后工作区又出现新改动。
- 目标是合并前让分支工作区保持干净，而不是删除 Agent Memory 证据层。

## 反例 / 边界

- 如果脏改动来自用户正在编辑的普通笔记，不能套用本流程自动提交或回滚，需先确认文件来源。
- 如果 Stop hook 已关闭但仍然变脏，要检查是否还有其他自动备份、Obsidian 插件、IDE 或外部同步工具在写文件。
- 不要把 secret、API key、cookie 或完整敏感日志写进 error 记录；必要时只记录变量名和脱敏模式。
- 临时关闭 Stop hook 会暂停自动 session 记录，适合合并清理窗口，不适合作为长期无记录状态。

## 来源

- [[10-projects/workplace/changes/2026-05-10--clean-uncommitted-merge-state--workplace]]
