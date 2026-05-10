# Codex Local Tools

## obs-mem

`obs-mem` writes local Agent memory into this Obsidian vault.

## Codex Stop Hook

Codex automatic memory is configured outside this vault:

```text
/Users/dkx/.codex/config.toml
/Users/dkx/.codex/hooks.json
/Users/dkx/.codex/hooks/obs_mem_session_end.py
```

Required settings:

```toml
[features]
codex_hooks = true
```

`hooks.json` registers a `Stop` hook:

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

The hook writes Raw events, Session notes, project change records and diagnostics into the current Agent knowledge-base structure. Hook diagnostics are stored in `99-系统记录/Logs/YYYY-MM-DD-codex-hook.log`.

Default vault:

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge
```

Typical calls:

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem doctor
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem init-project Tools --workspace /Users/dkx/Documents/Tools --register
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem index-projects
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem event --type command --cmd "pnpm test" --status failed --note "缺少依赖"
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem session-end --goal "实现自动记忆脚本" --summary "补齐 event/session-end/snapshot/search"
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem snapshot --state "obs-mem 已切换到新信息架构" --next "复核迁移清单"
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem distill --date 2026-05-09 --min-sessions 3
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge .codex/bin/obs-mem search "obs-mem"
```

From outside the vault, use the absolute script path and keep `OBS_MEM_VAULT` set:

```bash
OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge \
/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem status
```

The `--vault` option is a global option and must come before the subcommand:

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

Paths:

- Raw events: `99-系统记录/Raw/<project>/YYYY-MM-DD.jsonl`.
- Session notes: `99-系统记录/Sessions/<project>/YYYY-MM-DD-<slug>.md`.
- Project snapshots: `10-projects/<project>/status.md`.
- Project documents: `10-projects/<project>/documents/`.
- Project index: `00-总览/项目索引.md`.
- Distillation candidates: `90-待整理/Distill-Candidates/<project>/YYYY-MM-DD-candidates.md`.
- Change records: `10-projects/<project>/changes/YYYY-MM-DD--<slug>--<project>.md`.

`70-Agent-Memory` remains readable for compatibility in search/status commands, but it is not recreated by standard initialization. New writes use the current structure.
