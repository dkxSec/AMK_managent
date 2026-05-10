---
created: 2026-05-10
updated: 2026-05-10
type: library-entry
category: errors
tags:
  - agent-memory
source_projects:
  - workplace
---

# API 中转站 401 认证覆盖冲突

## 触发场景

Codex.app 已经用官方 ChatGPT 账号登录，但请求仍然被发往 API 中转站，并返回 `401 Unauthorized`。表面上像是 OAuth 登录失败，实际可能是本地配置里的 `openai_base_url` 和 `api_key` 仍在生效，覆盖了账号登录的认证路径。

## 解法

- 先确认当前客户端实际读取的是哪个配置目录，例如 Codex.app 的 `~/.codex` 与 Codex CLI 的独立 `CODEX_HOME`。
- 检查配置中是否同时存在 `openai_base_url`、`api_key` 与 OAuth 登录状态；如果存在，按“显式 API 配置优先于账号登录”的模式排查。
- 在中转站模式下，保持 `openai_base_url` 与对应中转 key 一致；不要期望官方账号 OAuth 同时接管认证。
- 在官方账号模式下，移除或隔离中转站配置，避免客户端继续读取硬编码 API base 和 key。
- 若需要双轨使用，使用独立配置目录隔离，例如 app 与 CLI 使用不同 `CODEX_HOME`，避免互相覆盖 `auth.json` 和认证配置。


```
~/.codex/auth.json 

  {
    "auth_mode": "apikey",
    "OPENAI_API_KEY": "sk-8kgq..."
  }

```

```
`~/.codex/config.toml`

model = "gpt-5.5"
openai_base_url = "https://api.freemodel.dev/v1"
api_key = "sk-8kgq..."   # jmrai 中转 key
max_tokens = 1000000
model_reasoning_effort = "xhigh"
personality = "pragmatic"
service_tier = "fast"
```

- 工具同时支持 API key/base URL 配置和 OAuth/账号登录。
- 报错是认证类 401，且请求目标或日志显示仍在访问中转站域名。
- 本地存在多个客户端或多个配置目录，认证状态容易互相覆盖。

## 反例 / 边界

- 如果配置里没有自定义 `openai_base_url` 或 `api_key`，401 更可能来自账号权限、模型权限、网络代理或服务端限制。
- 如果中转站 key 已过期或模型名不被中转站支持，即使没有 OAuth 冲突也会 401 或类似认证错误。
- 不要把完整 secret 写入知识库；记录时只保留变量名、域名模式和脱敏 key 片段。

## 来源

- [[10-projects/workplace/changes/2026-05-10--codex-dual-track-config--workplace]]
