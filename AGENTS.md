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

