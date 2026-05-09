# Codex Instructions for This Vault

This directory is an Obsidian vault and a Git repository. Treat Markdown files as the source of truth.

## Language

- Default to Chinese for notes, summaries, and explanations unless a source note is in another language.
- Keep file names readable and stable. Prefer Chinese titles for Chinese notes.

## Safety

- Do not delete, rename, or move existing user notes unless the user explicitly asks.
- Before broad edits, list the files that will change and the rule being applied.
- Preserve Obsidian links: `[[Wiki links]]`, `![[embeds]]`, block refs, tags, and YAML frontmatter.
- Do not rewrite quoted source material unless asked to summarize or translate it.
- Use Git before risky operations: inspect `git status`, keep changes small, and avoid destructive commands.

## Vault Purpose

This vault is the local Agent knowledge base for AI collaboration records. It is no longer organized around personal PKM folders as the current workflow.

Use these current categories:

- `10-项目状态`: project state, paths, run/verify commands, next actions.
- `20-报错解决`: errors, failed commands, root cause, fix, verification.
- `30-工具配置`: Codex, Claude, hooks, MCP, CLI, environment, config.
- `40-项目变更记录`: file changes, architecture changes, migrations, releases.
- `50-想法碰撞`: PRD, design discussion, tradeoffs, open questions.
- `60-学习记录`: concepts, commands, patterns, framework usage learned with AI.
- `70-复用手册`: SOP, runbook, checklist, reusable workflow, skill candidate.
- `80-协作上下文`: confirmed preferences, project conventions, durable background.
- `90-待整理`: uncertain candidates and distill outputs awaiting review.
- `99-系统记录`: Raw events, Sessions, Logs, migration indexes, compatibility data.

`70-Agent-Memory` is historical compatibility data. New writes should use the current categories and `99-系统记录`.

## Agent Memory Workflow

Use `.codex/bin/obs-mem` to record meaningful agent work. When running from outside the vault directory, set `OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge` and use the absolute script path:

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem <command>
```

For non-trivial tasks, record by default. Pure Q&A can skip recording unless it creates reusable knowledge.

- During work, record important state-changing commands, failures, file changes, verification and decisions with `event`.
- Before final answer, call `session-end` for non-trivial Codex tasks.
- If project state, known issues or next actions changed, call `snapshot`.
- If recording fails, state the failed command and reason in the final answer.

Use `.agent-memory.json` at each project root:

```json
{"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
```

Do not record secrets, credentials, private keys, cookies, customer-sensitive content or large source dumps.

## Search

- `obs-mem search "<query>"` searches only the human semantic layer by default.
- Use `--system` for `99-系统记录` and legacy `70-Agent-Memory`.
- Use `--all-vault` only when explicitly needed.
