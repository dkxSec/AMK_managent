# Knowledge

这是本机 Agent 知识库，用来保存 Codex、Claude 和其它 AI agent 在各项目协作中产生的记录、结论、配置、错误修复、项目变化、想法碰撞和学习沉淀。

这个 vault 不再按个人 PKM 的 Inbox、Notes、Projects、Sources、Areas 作为主工作流。未来检索入口按“问题以后怎么找”分类；项目通过 frontmatter 中的 `project`、`workspace`、`repo`、`scope` 和 `applies_to` 过滤。

## 主入口

- `00-总览`: dashboard、分类说明、项目索引、跨项目视图。
- `10-项目状态`: 每个项目的当前状态、运行方式、最近进展、下一步。
- `20-报错解决`: 报错、失败命令、复现、根因、修复、验证。
- `30-工具配置`: Codex、Claude、hooks、MCP、CLI、环境变量和项目配置。
- `40-项目变更记录`: 文件变更原因、架构调整、迁移、发布、重要状态变化。
- `50-想法碰撞`: 需求澄清、方案讨论、PRD、设计取舍和开放问题。
- `60-学习记录`: AI 协作中学到的概念、命令、模式和库用法。
- `70-复用手册`: 可重复执行的 SOP、检查清单、排障手册和 skill 候选。
- `80-协作上下文`: 经确认的用户偏好、项目约定、长期背景和 agent 行为规则。
- `90-待整理`: 暂不确定分类的候选、distill 结果和待人工复核内容。
- `95-模板`: 新分类模板。
- `99-系统记录`: Raw、Sessions、Logs、迁移索引和历史兼容数据。

`70-Agent-Memory` 是历史实现目录，只作为兼容读取和迁移来源，不再作为新记录主入口。

## obs-mem

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem doctor
```

Codex 自动记忆通过 Stop hook 触发：

- `/Users/dkx/.codex/config.toml` 开启 `[features].codex_hooks = true`
- `/Users/dkx/.codex/hooks.json` 注册 Stop hook
- `/Users/dkx/.codex/hooks/obs_mem_session_end.py` 将 Stop payload 写入本 vault

每轮 Codex 响应结束时，hook 会写 Raw、Session、人工语义笔记和 `99-系统记录/Logs/YYYY-MM-DD-codex-hook.log` 诊断日志。

常用命令：

- `obs-mem event`: 写 Raw 事件到 `99-系统记录/Raw`。
- `obs-mem session-end`: 写 Session 证据链到 `99-系统记录/Sessions`，并生成一条人工语义分类笔记。
- `obs-mem snapshot`: 更新 `10-项目状态/<project>/Status.md`。
- `obs-mem distill`: 写候选报告到 `90-待整理/Distill-Candidates`。
- `obs-mem status`: 查看当前项目或全局最近记录。
- `obs-mem search`: 默认只搜索人工语义层；用 `--system` 或 `--all-vault` 扩大范围。

## 项目接入

每个长期项目根目录应添加：

```json
{"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
```

外部项目必须显式配置 `.agent-memory.json`，避免误写入本 vault。不要记录密钥、token、cookie、私钥、客户敏感信息或大段源码。
