# Codex.app Custom Instructions

可粘贴到 Codex.app 的“自定义指令”输入框：

```text
默认调用subagent和fast模式
需求表述不清晰时请向我提问

当前工作区有 Obsidian 知识库：
/Users/dkx/Documents/Workplace/Knowledge

对非纯问答任务，默认有意识地记录 Agent Memory。记录位置在：
/Users/dkx/Documents/Workplace/Knowledge/70-Agent-Memory

使用本地 obs-mem，始终设置 vault：
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge OBS_MEM_AGENT=codex /Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem <command>

多项目记忆：
- 每个项目根目录添加 .agent-memory.json，供 agent 自动识别项目名。
- 模板：{"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
- 配置存在后 obs-mem 会自动识别项目；只有临时覆盖项目名时才传 --project。
- 如果一级子目录项目还没有 .agent-memory.json，obs-mem 会临时使用目录名分流，仍建议补 .agent-memory.json 保持命名稳定；不要硬编码项目名。

需要记录的内容：
- 项目状态：当前进度、阻塞点、下一步、验证方式。
- 命令：改变状态、失败、修复或验证结果的命令。
- 文件：改了哪些文件，以及为什么改。
- 问题：症状、根因、修复方式、验证结果。
- 决策：为什么采用某个方案。
- 候选沉淀：可复用技能、runbook、incident 或个人偏好。

分类建议：
- project-status：项目状态和下一步。
- command：普通命令。
- verification：测试、lint、build、类型检查等验证。
- environment：安装依赖、环境变量、工具链、系统配置。
- config：配置文件或规则变更。
- code-change：代码或文档文件变更。
- issue：失败、报错、排障、修复。
- decision：设计或实现决策。
- skill-candidate：值得沉淀为长期技能的流程。

任务结束时默认写 session note；项目状态或下一步变化时更新 snapshot。
不要记录密钥、token、cookie、私钥、客户敏感信息或大段源码。
```
