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

This vault is the local Agent knowledge base for AI collaboration records. v0.3 is project-first:

- `projects/`: primary project memory. Each project owns `status.md`, `progress.md`, `rules.md`, and `changes/`.
- `library/`: cross-project experience library for reusable errors, patterns, playbooks, tooling, and decisions.
- `99-系统记录`: evidence layer for Raw events, Sessions, Logs, migration indexes, and compatibility data.

The numbered directories are transitional or global note areas, not the primary project write path:

- `10-项目状态`: legacy/global project status notes.
- `20-报错解决`: legacy/global errors, failed commands, root cause, fix, verification.
- `30-工具配置`: legacy/global Codex, Claude, hooks, MCP, CLI, environment, config.
- `40-项目变更记录`: legacy/global file changes, architecture changes, migrations, releases.
- `50-想法碰撞`: legacy/global PRD, design discussion, tradeoffs, open questions.
- `60-学习记录`: legacy/global concepts, commands, patterns, framework usage learned with AI.
- `70-复用手册`: legacy/global SOP, runbook, checklist, reusable workflow, skill candidate.
- `80-协作上下文`: legacy/global confirmed preferences, project conventions, durable background.
- `90-待整理`: uncertain candidates and distill outputs awaiting review.

`70-Agent-Memory` is historical compatibility data. New project writes should use `projects/`, `library/`, and `99-系统记录`.

## Agent Memory Workflow

Use `.codex/bin/obs-mem` to record meaningful agent work. When running from outside the vault directory, set `OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge` and use the absolute script path:

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
OBS_MEM_AGENT=codex \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem <command>
```

For non-trivial tasks, record by default. Pure Q&A can skip recording unless it creates reusable knowledge.

- During work, record important state-changing commands, failures, file changes, verification and decisions with `event`.
- When taking over a project, read `projects/<project>/status.md` first, then recent `projects/<project>/progress.md` entries and linked `changes/` notes as needed.
- Before final answer, call `session-end` for non-trivial Codex tasks; it writes the Session note, creates a `projects/<project>/changes/` record, and appends `progress.md`.
- If project state, known issues or next actions changed, call `snapshot`; it writes `projects/<project>/status.md`.
- Search `library/` for reusable patterns before repeating known troubleshooting or setup work.
- If recording fails, state the failed command and reason in the final answer.

Use `.agent-memory.json` at each project root:

```json
{"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
```

Do not record secrets, credentials, private keys, cookies, customer-sensitive content or large source dumps.

## Search

- `obs-mem search "<query>"` searches `projects/`, `library/`, and transitional numbered semantic directories by default.
- Use `--system` for `99-系统记录` and legacy `70-Agent-Memory`.
- Use `--legacy` to search only numbered semantic directories.
- Use `--all-vault` only when explicitly needed.
