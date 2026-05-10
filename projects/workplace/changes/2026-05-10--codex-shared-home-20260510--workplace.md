---
created: 2026-05-10
updated: 2026-05-10
type: tooling
category: 工具配置
project: Workplace
workspace: /Users/dkx
repo: dkx
scope: global
applies_to:
  - /Users/dkx/.codex,/Users/dkx/.codex-cli,/Users/dkx/.zshrc
agent: codex
source: session
source_session: 99-系统记录/Sessions/workplace/2026-05-10-codex-shared-home-20260510.md
status: active
tags:
  - agent-memory
---

# 2026-05-10--让 Codex.app 与 Codex CLI 共用 ~/.codex 本地记录--Workplace

## 结论

将 ~/.codex/config.toml 接入 jmrai.net 中转站认证，同时保留 Codex.app 原有的本地记录、hooks、plugins 和 /resume 数据；更新 ~/.zshrc，使 codex-cli/codex-exec 指向 ~/.codex，并新增 codex-cli-standalone/codex-exec-standalone 指向保留的 ~/.codex-cli 备用配置。未修改 ~/.codex-cli/config.toml。

## 背景

cwd=/Users/dkx; vault=/Users/dkx/Documents/Workplace/Knowledge; touched=/Users/dkx/.codex/config.toml,/Users/dkx/.zshrc; preserved=/Users/dkx/.codex-cli/config.toml

## 关键过程

- config: 1

## 文件、命令或配置

### 命令

```bash
# none
```

### 文件

- none

## 验证结果

脱敏检查确认 ~/.codex 存在 openai_base_url=https://jmrai.net/v1 和 API-key 条目；交互 zsh 验证 codex-cli/codex-exec 指向 ~/.codex，standalone 别名指向 ~/.codex-cli；~/.codex/sessions 当前有 56 个 jsonl，会作为共享 /resume 来源。

## 后续行动

- [ ] 新终端中使用 codex 或 codex-cli 进入共享 ~/.codex；需要独立中转站配置时使用 codex-cli-standalone 或 codex-exec-standalone。

## 关联证据

- [[99-系统记录/Sessions/workplace/2026-05-10-codex-shared-home-20260510]]
- 无失败记录
