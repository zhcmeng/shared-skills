# 凭据配置

**本技能自己写的**，不是上游原文。它收的是配 skill-up 凭据时要照做的几步：放哪、怎么写、优先级、`agent_home: temporary` 为什么只认环境变量、没有凭据时怎么退。

本文按 skill-up 0.17.0 写。`environment.agent_home: temporary` 是 0.17.0 才有的字段，旧版本没有，配了会被 `validate` 驳回。按上游 README 装或升 skill-up，本文不重复安装步骤。

## 凭据放哪

`~/.skill-up/credentials.yaml`。这个文件不进仓库，也不进任何工程的目录。

## 最小写法

```yaml
providers:
  anthropic:
    api_key: <你的 API key>
```

要连自建网关时，再按协议补 `base_url`：

```yaml
providers:
  company_gateway:
    api_key: <网关的 key>
    anthropic:
      base_url: https://gateway.example.com/anthropic
```

## 解析优先级

1. 命令行 `--api-key`，最高。
2. 进程环境变量（`ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN`、`OPENAI_API_KEY` 等）。
3. `~/.skill-up/credentials.yaml`。

## `agent_home: temporary` 与凭据

`temporary` 模式给每条用例各起一份临时 home，所以**不读 `credentials.yaml`**：它只认进程环境变量里的 `ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN` 或 `OPENAI_API_KEY`（Codex 那侧是 `OPENAI_API_KEY`）。

要用 `temporary`，凭据必须在环境变量里，例如先 `setx ANTHROPIC_AUTH_TOKEN <值>`（Windows）或 `export ANTHROPIC_AUTH_TOKEN=<值>`（bash），再跑测。

## 没有显式凭据时

用默认的 `inherited` 模式，也就是沿用本机 `claude login` 的登录态。代价是判官与被测共用会话目录，可能撞上 `usage-notes.md` 第八节「判官与被测会话相撞」那个问题。

## 别做的两件事

- 不要把 key 写进仓库里的 `.env`。`.env` 只适合本机临时试验，且必须在 `.gitignore` 里。
- 不要把 `credentials.yaml` 提交到任何仓库。

## 怎么确认配通了

先 `skill-up validate <配置路径>`，过不了会直接说缺什么；再跑一条最小用例，看 `result.json` 里那条的 `judge_context` 有没有 `model`。有就说明判官拿到了凭据。
