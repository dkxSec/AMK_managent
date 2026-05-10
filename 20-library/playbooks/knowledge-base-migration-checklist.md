---
created: 2026-05-10
updated: 2026-05-10
type: library-entry
category: playbooks
tags:
  - agent-memory
source_projects:
  - workplace
---

# Agent 知识库迁移检查清单

## 触发场景

Agent 知识库从分类优先目录迁移到项目优先结构时，需要同时保留历史审计层、项目接管上下文、变更时间线和跨项目经验库。若只移动文件，后续 agent 接管仍会遇到上下文碎片、搜索遗漏和无法回溯的问题。

## 解法

1. 建立基线：提交或标记迁移前状态，备份关键 CLI、hook 和配置文件。
2. 搭建目标结构：创建 `10-projects/`、`20-library/`、项目 `status.md`、`progress.md`、`rules.md`、`changes/`，并准备标准模板。
3. 切换写入路径：让 `session-end` 写入 `10-projects/<project>/changes/`，让 `snapshot` 更新 `10-projects/<project>/status.md`，让 `progress.md` 自动追加索引。
4. 保留审计层：`99-系统记录/Raw/` 和 `99-系统记录/Sessions/` 不删除，作为 cold layer 继续可查。
5. 增强变更记录：为关键文件记录修改前/修改后、操作日志、验证结果和关联 Session。
6. 适配 hooks：让 Codex/Claude hook 调用新路径能力，并在文件修改前尽量缓存 before-files。
7. 历史迁移：先 dry-run，再把旧编号目录中的项目记录复制到 `10-projects/<project>/changes/`，回填 `progress.md`，更新 wiki-link。
8. 建立经验库：从项目记录中提炼 `20-library/errors`、`20-library/tooling`、`20-library/playbooks` 等跨项目条目。
9. 验证：运行单测、py_compile、doctor/status/search，并抽查 Obsidian 链接和 progress 最近条目。

## 适用条件

- 旧知识库已有 Raw/Session 与语义笔记，但项目上下文分散在多个分类目录。
- 目标是让新 agent 通过 `status.md`、`progress.md`、`changes/` 快速接管。
- 需要保留旧记录可追溯性，而不是一次性重写历史。

## 反例 / 边界

- 小型一次性笔记库不一定需要完整三层记忆模型，直接建立 README 和少量索引可能更合适。
- 自动迁移不能替代人工复核；噪音 Session、误分类记录和敏感信息仍需单独清理。
- 迁移中不要删除、重命名或覆盖原始笔记，除非已有明确备份和回滚方案。

## 来源

- [[99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-design-doc]]
- [[99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-implementation-plan]]
- [[10-projects/workplace/changes/2026-05-10--完成-agent-knowledge-base-v0.3-phase-1-的-t-1.1-到-t-1.8--workplace]]
- [[10-projects/workplace/changes/2026-05-10--phase2-complete--workplace]]
- [[10-projects/workplace/changes/2026-05-10--phase4-hook-adaptation--workplace]]
- [[10-projects/workplace/changes/2026-05-10--phase5-migrate-project--workplace]]
