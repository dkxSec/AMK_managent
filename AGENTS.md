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

## Note Structure

- New notes should normally include YAML frontmatter:
  - `created`: `YYYY-MM-DD`
  - `updated`: `YYYY-MM-DD`
  - `type`: one of `note`, `project`, `source`, `area`, `daily`
  - `status`: one of `inbox`, `active`, `evergreen`, `archived`
  - `tags`: list
- Prefer concise atomic notes in `10-Notes`.
- Put captured raw material in `00-Inbox` or `30-Sources` before refining it.
- Put active outcomes, tasks, and working decisions in `20-Projects`.
- Put long-lived responsibility domains in `40-Areas`.

## Codex Workflow

- Use `rg` for searching the vault.
- When asked to organize notes, first classify content into inbox, source, project, area, or atomic note.
- When creating indexes, use Obsidian links rather than absolute paths.
- Keep summaries short and source-linked.
- When task lists are needed, use Markdown checkboxes with dates where useful.

## Agent Memory Workflow

- Use `.codex/bin/obs-mem` to record meaningful agent work into `70-Agent-Memory`.
- When running from outside the vault directory, set `OBS_MEM_VAULT=/Users/dkx/Documents/Workplace/Knowledge` and use the absolute script path `/Users/dkx/Documents/Workplace/Knowledge/.codex/bin/obs-mem`.
- For multi-project work, each project should add `.agent-memory.json` at its project root so agents can detect the memory project automatically. Template:
  ```json
  {"project":"ProjectName","vault":"/Users/dkx/Documents/Workplace/Knowledge"}
  ```
- After `.agent-memory.json` exists, `obs-mem` detects the project automatically. For unconfigured first-level child directories under `/Users/dkx/Documents/Workplace`, `obs-mem` falls back to the directory name instead of `Workplace`; still prefer adding `.agent-memory.json` for stable naming.
- Use `--project` only for an explicit one-off override.
- For non-trivial tasks, record Agent Memory by default. Pure Q&A can skip recording unless it creates reusable knowledge.
- Before or after important shell commands, record the intent or result when it helps future recovery:
  - `.codex/bin/obs-mem event --type command --category verification --cmd "<command>" --status ok`
  - Use `--status failed` and `--note "<symptom / fix>"` when a command fails or exposes a useful troubleshooting path.
- When changing files, record only paths and a short reason; do not copy large file contents into memory:
  - `.codex/bin/obs-mem event --type file --category code-change --file "<path>" --status changed --note "<why>"`
- Use categories consistently: `project-status`, `command`, `verification`, `environment`, `config`, `code-change`, `issue`, `decision`, `skill-candidate`.
- Record issues with symptom, root cause, fix, and verification. If a fix is likely reusable, also record a `skill-candidate` event.
- At task end, create a session note:
  - `.codex/bin/obs-mem session-end --goal "<goal>" --summary "<what changed>" --verification "<checks run>"`
- Update the project snapshot when the current state or next actions changed:
  - `.codex/bin/obs-mem snapshot --state "<current state>" --next "<next action>"`
- Never write secrets, credentials, private keys, cookies, or large source dumps into Agent Memory. The script redacts common token patterns, but agents must still avoid collecting sensitive material.
