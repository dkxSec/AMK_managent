---
created: {{date:YYYY-MM-DD}}
updated: {{date:YYYY-MM-DD}}
type: change-record
status: completed
tags:
  - agent-memory
project: {{project}}
files_changed:
  - {{file_path}}
---

# {{title}} — {{date:YYYY-MM-DD}}

## 背景

{{context}}

## 修改前

### {{file_path}}

```text
{{before_content}}
```

## 修改后

### {{file_path}}

```text
{{after_content}}
```

## 操作记录

| 时间 | 操作 | 结果 |
|------|------|------|
| {{time}} | {{operation}} | {{result}} |

## 验证

```bash
{{verification_commands}}
```

## 结论

{{conclusion}}

