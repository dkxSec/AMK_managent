# Knowledge

本 vault 是本机所有项目共享的 Agent 知识库，路径固定为：

```text
/Users/dkx/Documents/Workplace/Knowledge
```

它保存 Codex、Claude 和其它 AI agent 协作产生的记录、结论、配置、错误修复、项目变化、想法碰撞、学习沉淀和复用手册。它不再以个人 PKM 的 Inbox、Notes、Projects、Sources、Areas 作为当前工作流；项目只是元数据和筛选维度，主入口按“以后怎么找”分类。

新线程接管本项目时，优先阅读本文件，然后运行：

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem doctor

OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem status --global
```

## 当前状态

- `obs-mem 0.2.0` 已切换到新信息架构。
- 新 Raw 写入 `99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl`。
- 新 Session 写入 `99-系统记录/Sessions/<project>/YYYY-MM-DD-<slug>.md`。
- `session-end` 会同步生成一条人工语义分类笔记。
- `snapshot` 写入 `10-项目状态/<project>/Status.md`。
- `search` 默认只搜人工语义层；系统记录需显式 `--system` 或 `--all-vault`。
- 旧 `70-Agent-Memory` 只作为历史兼容读取和迁移来源，不再作为新记录主入口。
- Codex Stop hook 和 Claude hooks 都已接入本 vault。

## 目录结构

| 路径 | 作用 |
| --- | --- |
| `00-总览` | dashboard、分类说明、项目索引、跨项目视图 |
| `10-项目状态` | 每个项目的当前状态、路径、运行方式、最近进展、下一步 |
| `20-报错解决` | 报错、失败命令、复现、根因、修复、验证 |
| `30-工具配置` | Codex、Claude、hooks、MCP、CLI、环境变量和项目配置 |
| `40-项目变更记录` | 文件变更原因、架构调整、迁移、发布、重要状态变化 |
| `50-想法碰撞` | 需求澄清、方案讨论、PRD、设计取舍和开放问题 |
| `60-学习记录` | AI 协作中学到的概念、命令、模式和库用法 |
| `70-复用手册` | 可重复执行的 SOP、检查清单、排障手册和 skill 候选 |
| `80-协作上下文` | 经确认的用户偏好、项目约定、长期背景和 agent 行为规则 |
| `90-待整理` | 暂不确定分类的候选、distill 结果和待人工复核内容 |
| `95-模板` | 新分类模板 |
| `99-系统记录` | Raw、Sessions、Logs、迁移索引和历史兼容数据 |
| `70-Agent-Memory` | 历史实现目录，只读兼容和迁移来源 |

关键文档：

- `Home.md`: vault 首页。
- `AGENTS.md`: vault 内 agent 行为规则。
- `00-总览/Home.md`: Agent 知识库 dashboard。
- `00-总览/分类说明.md`: 分类规则。
- `00-总览/项目索引.md`: 已知项目和接入方式。
- `99-系统记录/Migration/2026-05-09-migration-plan.md`: 历史目录迁移清单。

## obs-mem CLI

主工具：

```text
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem
```

配套测试：

```text
/Users/dkx/Documents/Workplace/Knowledge/.codex/tests/test_obs_mem.py
```

必须从外部目录调用时设置 vault：

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem <command>
```

常用命令：

```bash
obs-mem doctor
obs-mem status
obs-mem status --global
obs-mem search "<关键词>"
obs-mem search "<关键词>" --system
obs-mem search "<关键词>" --all-vault
obs-mem event --type command --category verification --cmd "<command>" --status ok
obs-mem session-end --goal "<goal>" --summary "<summary>" --verification "<checks>"
obs-mem snapshot --state "<state>" --next "<next action>"
obs-mem distill --date YYYY-MM-DD --min-sessions 3
obs-mem codex-import --dry-run --latest
```

写入行为：

- `event`: 追加 Raw JSONL 到 `99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl`。
- `session-end`: 写完整 Session note 到 `99-系统记录/Sessions/<project>/`，并按分类规则生成一条人工语义笔记。
- `snapshot`: 覆盖更新 `10-项目状态/<project>/Status.md`。
- `distill`: 生成候选报告到 `90-待整理/Distill-Candidates/<project>/`。
- `codex-import`: 从 Codex 本地会话做漏记补偿；先用 `--dry-run`。

## 项目解析

项目配置文件名：

```text
.agent-memory.json
```

模板：

```json
{"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
```

解析优先级：

1. 命令参数 `--project`
2. 环境变量 `OBS_MEM_PROJECT`
3. 最近的 `.agent-memory.json`
4. `/Users/dkx/Documents/Workplace` 下一级子目录名
5. git repo 名
6. `Workplace`

已知接入点：

- `/Users/dkx/Documents/Workplace/.agent-memory.json`
- `/Users/dkx/Documents/Workplace/ProjectAlpha/.agent-memory.json`
- `/Users/dkx/Documents/Workplace/ProjectBeta/.agent-memory.json`

Workplace 外部项目必须显式配置 `.agent-memory.json`，避免误写入本 vault。

## Codex 自动记忆

Codex 侧通过 Stop hook 自动触发，不需要 agent 手动在 final answer 前再写一份 session-end。

配置文件：

```text
/Users/dkx/.codex/config.toml
/Users/dkx/.codex/hooks.json
/Users/dkx/.codex/hooks/obs_mem_session_end.py
```

关键配置：

```toml
[features]
codex_hooks = true
```

`hooks.json` 当前注册：

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "/usr/bin/python3 /Users/dkx/.codex/hooks/obs_mem_session_end.py",
            "timeoutSec": 30,
            "statusMessage": "Recording session to Obsidian"
          }
        ]
      }
    ]
  }
}
```

Codex 每轮响应结束时，Stop hook 会：

1. 读取 hook payload 中的 `session_id`、`turn_id`、`cwd`、`model`、`transcript_path`、`last_assistant_message`。
2. 调用 `obs-mem event` 写一条 `turn-summary` Raw event。
3. 调用 `obs-mem session-end` 写 Session note。
4. 根据最终回复粗分类到 `fix`、`tooling`、`change`、`idea`、`learning`、`playbook` 或 `inbox`。
5. 写入 vault 诊断日志：`99-系统记录/Logs/YYYY-MM-DD-codex-hook.log`。
6. 同步写一份本地 hook 日志：`/Users/dkx/.codex/log/obs-mem-stop-hook.log`。

手动记录仍有价值：如果任务较长，过程中应主动用 `obs-mem event` 记录失败、验证、关键命令、文件变更和决策，因为 Stop hook 主要记录最终回复摘要。

## Claude 自动记忆

Claude Code hook 文件：

```text
/Users/dkx/Documents/Workplace/.claude/settings.local.json
/Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py
```

Claude hooks 覆盖：

- `UserPromptSubmit`
- `PostToolUse`
- `PostToolUseFailure`
- `Stop`
- `SessionEnd`

Claude hook 会记录命令、文件变更、失败、最终回复摘要和 session-end。失败诊断写到：

```text
99-系统记录/Logs/YYYY-MM-DD-hook.log
```

## 搜索与接管流程

新线程接管时建议按顺序执行：

```bash
cd /Users/dkx/Documents/Workplace

OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem doctor

OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem status --global

OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem search "关键词"
```

常用检索范围：

- 默认：只搜 `10-项目状态` 到 `90-待整理` 的人工语义层。
- `--system`: 搜 `99-系统记录` 和旧 `70-Agent-Memory`。
- `--all-vault`: 搜整个 vault，包括历史 PKM 目录。
- `--project <name>`: 按项目过滤。
- `--global`: 只看 `scope: global` 记录。

## 验证命令

修改 CLI、hook 或配置后运行：

```bash
python3 /Users/dkx/Documents/Workplace/Knowledge/.codex/tests/test_obs_mem.py

python3 -m py_compile \
  /Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem \
  /Users/dkx/Documents/Workplace/.claude/hooks/agent-memory.py

/usr/bin/python3 -m py_compile /Users/dkx/.codex/hooks/obs_mem_session_end.py

python3 -m json.tool /Users/dkx/Documents/Workplace/.claude/settings.local.json

OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem doctor
```

模拟 Codex Stop hook：

```bash
printf '%s' '{"session_id":"test-codex-hook","turn_id":"test-turn","cwd":"/Users/dkx/Documents/Workplace","model":"gpt-5.5","transcript_path":"/Users/dkx/.codex/sessions/test.jsonl","last_assistant_message":"测试 Codex Stop hook 自动记忆。"}' \
| /usr/bin/python3 /Users/dkx/.codex/hooks/obs_mem_session_end.py
```

## 维护原则

- 不记录密钥、token、cookie、私钥、客户敏感信息或大段源码。
- 不直接删除、移动或重命名旧笔记；历史迁移前先复核 `99-系统记录/Migration/2026-05-09-migration-plan.md`。
- 新记录优先写当前分类和 `99-系统记录`，不要把 `70-Agent-Memory` 当作新入口。
- 文档和总结默认中文，除非来源内容本身是其它语言。
- 改动非纯问答任务时，任务结束后应确保 Agent Memory 有 session 记录；Codex Stop hook 通常会自动完成，必要时再用 `obs-mem event`/`snapshot` 补充关键上下文。
