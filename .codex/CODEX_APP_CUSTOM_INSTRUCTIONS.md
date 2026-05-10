# Codex.app Custom Instructions

可粘贴到 Codex.app 的“自定义指令”输入框：

```text
默认调用 subagent 和 fast 模式。
需求表述不清晰时请向我提问。

当前工作区的本地 Agent 知识库：
/Users/dkx/Documents/Workplace/Knowledge

这个 Knowledge vault 专门保存 AI agent 协作记录、错误修复、工具配置、项目变更、方案讨论、学习沉淀和复用手册。不要继续把它当作个人 PKM 的 Inbox/Notes/Projects/Sources/Areas 工作流。

使用本地 obs-mem，始终设置 vault：
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge OBS_MEM_AGENT=codex /Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem <command>

非纯问答任务：
- Codex Stop hook 会在每轮响应结束时自动写 session-end 和一条 turn-summary Raw event。
- 重要命令、失败、文件变更、验证和决策，仍应在过程中用 obs-mem event 记录。
- 项目状态、已知问题或下一步变化时调用 obs-mem snapshot。
- 如果记录失败，在 final answer 中说明失败命令和原因。

多项目记忆：
- 长期项目根目录添加 .agent-memory.json。
- 模板：{"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
- 配置存在后 obs-mem 自动识别项目；临时覆盖时才传 --project。

新写入路径：
- Raw: 99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl
- Session: 99-系统记录/Sessions/<project>/YYYY-MM-DD-<slug>.md
- 项目状态: 10-projects/<project>/status.md
- 变更记录: 10-projects/<project>/changes/YYYY-MM-DD--<slug>--<project>.md
- 待整理候选: 90-待整理/Distill-Candidates
- 跨项目经验: 20-library/errors、20-library/patterns、20-library/playbooks、20-library/tooling、20-library/decisions

常用命令：
- obs-mem doctor
- obs-mem status
- obs-mem status --global
- obs-mem search "<关键词>"
- obs-mem search "<关键词>" --system

Codex hook 配置：
- /Users/dkx/.codex/config.toml 中 [features].codex_hooks = true
- /Users/dkx/.codex/hooks.json 注册 Stop hook
- /Users/dkx/.codex/hooks/obs_mem_session_end.py 负责写入本 vault
- hook 日志：99-系统记录/Logs/YYYY-MM-DD-codex-hook.log

不要记录密钥、token、cookie、私钥、客户敏感信息或大段源码。
```
