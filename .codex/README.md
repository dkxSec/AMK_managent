# Codex Local Tools

## obs-mem

`obs-mem` writes agent memory events, session notes, project snapshots, and
search/distillation results into this Obsidian vault.

Default vault:

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge
```

Typical calls:

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem event --type command --cmd "pnpm test" --status failed --note "缺少依赖"
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem session-end --goal "实现自动记忆脚本" --summary "补齐 event/session-end/snapshot/search"
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem snapshot --state "obs-mem 已可记录事件和生成快照" --next "接入 AGENTS.md 和 Claude hooks"
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem distill --date 2026-05-08 --min-sessions 3
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem search "obs-mem"
```

From outside the vault, use the absolute script path and keep `OBS_MEM_VAULT`
set:

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem search "obs-mem"
```

The `--vault` option is also supported, but it is a global option and must
come before the subcommand:

```bash
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem \
  --vault /Users/dkx/Documents/Workplace/Knowledge \
  search "obs-mem"
```

Environment:

- `OBS_MEM_PROJECT`: memory project name. Overrides `.agent-memory.json` and git repo inference.
- `OBS_MEM_VAULT`: Obsidian vault path. Defaults to `.agent-memory.json` `vault`, then `/Users/dkx/Documents/Workplace/Knowledge`.
- `OBS_MEM_AGENT`: agent name written into events and session notes. Defaults to `codex`.
- `OBS_MEM_NOW`: deterministic timestamp override for tests.

Notes:

- Project config is read from the nearest `.agent-memory.json`, for example `{"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}`.
- Unconfigured first-level child directories under `/Users/dkx/Documents/Workplace` fall back to the directory name instead of `Workplace`.
- Raw events are appended to `70-Agent-Memory/Raw/<project>/YYYY-MM-DD.jsonl`.
- Session notes are written to `70-Agent-Memory/Sessions/<project>/YYYY-MM-DD-<slug>.md`.
- Project snapshots overwrite `70-Agent-Memory/Projects/<project>/Status.md`.
- Distillation candidate reports are written to `70-Agent-Memory/Distilled/<project>/YYYY-MM-DD-candidates.md`.
- Sensitive values matching common `api_key`, `token`, `secret`, `password`, or `sk-*` patterns are redacted before writing.
