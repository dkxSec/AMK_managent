# Knowledge

本 vault 是本机所有项目共享的 Agent 知识库，路径固定为：

```text
/Users/dkx/Documents/Workplace/Knowledge
```

它保存 Codex、Claude 和其它 AI agent 协作产生的记录、结论、配置、错误修复、项目变化、想法碰撞、学习沉淀和复用手册。v0.3 起采用“项目优先 + 跨项目经验库 + 系统证据层”的三层模型：项目当前状态先落在 `10-projects/`，可复用经验沉淀到 `20-library/`，Raw 和 Session 保留在 `99-系统记录/`。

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

- `obs-mem 0.3.0` 已切换到 project-first 信息架构。
- 新 Raw 写入 `99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl`。
- 新 Session 写入 `99-系统记录/Sessions/<project>/YYYY-MM-DD-<slug>.md`。
- `session-end` 会生成 `10-projects/<project>/changes/` 变更记录，并追加 `10-projects/<project>/progress.md`。
- `snapshot` 写入 `10-projects/<project>/status.md`。
- `distill` 可输出跨项目候选经验到 `20-library/`。
- `search` 默认包含 `10-projects/` 和 `20-library/`；系统记录需显式 `--system` 或 `--all-vault`。
- 旧编号目录和 `70-Agent-Memory` 已迁移整理：项目记录进入 `10-projects/`，跨项目经验进入 `20-library/`，证据层进入 `99-系统记录/`，distill 候选进入 `90-待整理/Distill-Candidates/`。
- Codex Stop hook 和 Claude hooks 都已接入本 vault。

## 目录结构

| 路径 | 作用 |
| --- | --- |
| `10-projects` | 项目优先层；每个项目包含 `status.md`、`progress.md`、`rules.md`、`changes/` |
| `20-library` | 跨项目经验库；沉淀 errors、patterns、playbooks、tooling、decisions |
| `00-总览` | dashboard、分类说明、项目索引、跨项目视图 |
| `90-待整理` | 暂不确定分类的候选、distill 结果和待人工复核内容 |
| `95-模板` | 新分类模板 |
| `99-系统记录` | Raw、Sessions、Logs、迁移索引和历史兼容数据 |

关键文档：

- `Home.md`: vault 首页。
- `AGENTS.md`: vault 内 agent 行为规则。
- `00-总览/Home.md`: Agent 知识库 dashboard。
- `00-总览/分类说明.md`: 分类规则。
- `00-总览/项目索引.md`: 已知项目和接入方式。
- `99-系统记录/Migration/2026-05-09-migration-plan.md`: 历史目录迁移清单。
- `99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-design-doc.md`: v0.3 设计文档归档。
- `99-系统记录/Migration/2026-05-10-agent-knowledge-base-v0.3-implementation-plan.md`: v0.3 实施计划归档。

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
obs-mem init-project <ProjectName>
obs-mem init-project <ProjectName> --workspace /path/to/project --register
obs-mem index-projects
obs-mem status
obs-mem status --global
obs-mem search "<关键词>"
obs-mem search "<关键词>" --system
obs-mem search "<关键词>" --all-vault
obs-mem event --type command --category verification --cmd "<command>" --status ok
obs-mem session-end --goal "<goal>" --summary "<summary>" --verification "<checks>"
obs-mem snapshot --state "<state>" --next "<next action>"
obs-mem distill --date YYYY-MM-DD --min-sessions 3
obs-mem migrate-project <ProjectName> --dry-run
obs-mem codex-import --dry-run --latest
```

写入行为：

- `event`: 追加 Raw JSONL 到 `99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl`。
- `init-project`: 初始化 `10-projects/<project>/status.md`、`progress.md`、`rules.md`、`changes/` 和 `documents/`；加 `--workspace <path> --register` 时会在项目工作区写入 `.agent-memory.json`，加 `--no-index` 可跳过索引更新。
- `index-projects`: 扫描 `10-projects/` 下的项目状态，更新 `00-总览/项目索引.md` 的 `## 已注册项目` 表格。
- `session-end`: 写完整 Session note 到 `99-系统记录/Sessions/<project>/`，生成 `10-projects/<project>/changes/` 变更记录，并在 `progress.md` 追加索引条目；需要旧编号语义笔记时显式加 `--legacy-semantic`。
- `snapshot`: 覆盖更新 `10-projects/<project>/status.md`。
- `distill`: 生成候选报告到 `90-待整理/Distill-Candidates/<project>/`，并输出候选经验条目到 `20-library/`。
- `migrate-project`: 将旧编号目录下的项目记录迁移到 `10-projects/<project>/changes/`，建议先用 `--dry-run`。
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
- `/Users/dkx/Documents/Tools/.agent-memory.json`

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
4. 根据最终回复粗分类到 `fix`、`tooling`、`change`、`idea`、`learning`、`playbook` 或 `inbox`，用于项目变更记录元数据。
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

新线程接管时建议按三层模型执行：

```bash
cd /Users/dkx/Documents/Workplace

OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem doctor
```

1. HOT：先读 `10-projects/<project>/status.md`，确认当前状态、问题和下一步。
2. WARM：按需读 `10-projects/<project>/progress.md` 最近条目、对应 `changes/` 变更记录，并检索 `20-library/`。
3. COLD：需要审计细节时再读 `99-系统记录/Sessions/<project>/` 和 Raw JSONL。

辅助命令：

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem status --global

OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem search "关键词"
```

常用检索范围：

- 默认：搜 `10-projects/` 和 `20-library/`。
- `--system`: 搜 `99-系统记录`。
- `--legacy`: 仅用于检查历史提交或恢复出的旧编号语义目录。
- `--all-vault`: 搜整个 vault。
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
- 不直接删除、移动或重命名用户笔记；结构迁移前先复核 `99-系统记录/Migration/` 中的迁移记录。
- 新记录优先写 `10-projects/`、`20-library/`、`90-待整理/` 和 `99-系统记录/`。
- 文档和总结默认中文，除非来源内容本身是其它语言。
- 改动非纯问答任务时，任务结束后应确保 Agent Memory 有 session 记录；Codex Stop hook 通常会自动完成，必要时再用 `obs-mem event`/`snapshot` 补充关键上下文。
