# Codex 双轨配置方案 — 2026-05-10

## 背景

Codex.app 用官方 ChatGPT 账号登录后，发现仍然走中转站 `jmrai.net`，报 401 Unauthorized 错误。
原因：`~/.codex/config.toml` 中硬编码了 `openai_base_url` 和 `api_key`，覆盖了账号登录的认证。

决策：**放弃双轨方案**，两边都继续走中转站 `jmrai.net`，保持现状。

---

## 最终配置

### Codex.app — `~/.codex/config.toml`

```toml
model = "gpt-5.5"
openai_base_url = "https://jmrai.net/v1"
api_key = "sk-8kgq..."   # jmrai 中转 key
max_tokens = 1000000
model_reasoning_effort = "xhigh"
personality = "pragmatic"
service_tier = "fast"
```

> Codex.app 走中转站，不使用官方账号 OAuth。

---

### Codex CLI — `~/.codex-cli/config.toml`

```toml
model = "gpt-5.4"
openai_base_url = "https://jmrai.net/v1"
api_key = "sk-8kgq..."   # 同一把 jmrai key
max_tokens = 1000000
model_reasoning_effort = "medium"
personality = "pragmatic"
service_tier = "fast"
```

> 独立 `CODEX_HOME`，与 Codex.app 的 `~/.codex` 完全隔离，互不覆盖 `auth.json`。

---

### ~/.zshrc alias（待修复）

```zsh
alias codex-cli='CODEX_HOME="$HOME/.codex-cli" codex'
alias codex-exec='CODEX_HOME="$HOME/.codex-cli" codex exec'
```

> ⚠️ 注意：`~/.zshrc` 写入时因 heredoc 操作失误，混入了多余的 `EOF` 字符（第74行），
> 导致 `source ~/.zshrc` 报 `command not found: EOF`。
> 需手动用 `nano ~/.zshrc` 删除第 67-74 行的重复/错误内容，只保留一份 alias。

---

## 操作记录

| 时间 | 操作 | 结果 |
|------|------|------|
| 2026-05-10 | 创建 `~/.codex-cli/` 目录和 `config.toml` | ✅ 成功 |
| 2026-05-10 | 尝试从 `~/.codex/config.toml` 移除中转配置 | ❌ Codex.app 自动恢复 |
| 2026-05-10 | 写入 `~/.zshrc` alias（heredoc 方式） | ⚠️ 混入多余 EOF，需手动清理 |
| 2026-05-10 | 决策：两边都走中转站，不再尝试官方账号登录 | ✅ 确认 |

---

## 结论

- `~/.codex` → Codex.app，走 jmrai 中转
- `~/.codex-cli` → Codex CLI，走 jmrai 中转，`CODEX_HOME` 隔离
- 官方 ChatGPT 账号登录无法在有 `openai_base_url` 硬编码时生效
- `~/.zshrc` 的 alias 需要手动用编辑器修复（删除多余 `EOF` 行）
