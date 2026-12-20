# Codex Reset Card Inspector · Codex 重置卡查询

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

Choose your language · 选择语言： [English](#english) | [中文](#中文)

---

<details open>
<summary><h2 id="english">English</h2></summary>

A read-only Codex skill and command-line helper for inspecting:

- available rate-limit reset cards;
- exact reset-card expiration timestamps;
- current Codex quota usage and reset time;
- cards expiring on a specific local calendar date.

The tool talks to the authenticated local Codex app-server through
`account/rateLimits/read`. It does not read browser storage, cookies,
passwords, `auth.json`, or authentication tokens.

> [!WARNING]
> The Codex app-server API used here is experimental and can change between
> Codex releases. This is an independent community project and is not an
> official OpenAI product.

## Requirements

- Windows with Codex Desktop installed, or a compatible `codex` executable
  available on `PATH`;
- Python 3.10 or newer;
- a signed-in Codex account;
- network access to the Codex service.

The script has no third-party Python dependencies.

## Install as a Codex skill

Copy the `skill` directory into your personal Codex skills directory and name
it `codex-reset-card-inspector`.

PowerShell:

```powershell
$destination = Join-Path $env:USERPROFILE ".codex\skills\codex-reset-card-inspector"
Copy-Item -Recurse -Force ".\skill" $destination
```

Start a new Codex task after installation. Example prompts:

```text
Use $codex-reset-card-inspector to list my reset cards.
```

```text
查看 8 月 1 日过期的 Codex 重置卡具体几点过期。
```

## Run directly

```powershell
python .\skill\scripts\inspect_reset_cards.py
```

Filter by the machine`s local calendar date:

```powershell
python .\skill\scripts\inspect_reset_cards.py --date 2026-08-01
```

Get sanitized JSON:

```powershell
python .\skill\scripts\inspect_reset_cards.py --json
```

If automatic Codex discovery fails:

```powershell
python .\skill\scripts\inspect_reset_cards.py --codex "C:\path\to\codex.exe"
```

## Example output

```text
Queried at: 2026-08-01T01:00:00+08:00
Plan: plus
Rate-limit used: 42%
Primary limit resets: 2026-08-05T12:00:00+08:00 (...)
Available reset cards: 2
Cards expiring on local date 2026-08-01: 1

Card 1: Full reset
  Status: available
  Reset type: codexRateLimits
  Expires local: 2026-08-01T03:56:17+08:00
  Expires UTC:   2026-07-31T19:56:17+00:00
```

The values above are illustrative.

## Safety model

The implementation:

- calls only `account/rateLimits/read`;
- never calls `account/rateLimitResetCredit/consume`;
- omits opaque reset-card IDs from output;
- suppresses app-server diagnostic logs;
- emits only rate-limit and reset-card fields;
- retries read-only requests when the backend temporarily returns only a count.

Do not extend this project to collect or print credentials. Consuming a reset
card is a state-changing operation and is intentionally out of scope.

## Repository layout

```text
.
├── skill/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── scripts/inspect_reset_cards.py
├── tests/
├── docs/how-it-works.md
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

## Test

Run offline unit tests:

```powershell
python -m unittest discover -s tests -v
```

Live verification uses the signed-in local account:

```powershell
python .\skill\scripts\inspect_reset_cards.py --date 2026-08-01
```

Live output can contain private account-usage information. Do not paste it
into public issues without redacting values.

## License

[MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)

</details>

<details>
<summary><h2 id="中文">中文</h2></summary>

这是一个只读的 Codex Skill 和命令行工具，用于查询：

- 可用的额度重置卡数量；
- 重置卡的准确过期时间戳；
- 当前 Codex 配额使用量与重置时刻；
- 指定本地日期过期的卡片。

该工具通过 `account/rateLimits/read` 与本机已认证的 Codex 应用服务器通信。
它不会读取浏览器存储、Cookie、密码、`auth.json` 或认证令牌。

> [!WARNING]
> 此处使用的 Codex 应用服务器 API 属于实验性接口，可能随 Codex 版本变化。
> 这是一个独立的社区项目，并非 OpenAI 官方产品。

## 环境要求

- Windows 且已安装 Codex Desktop，或在 `PATH` 上有可用的 `codex` 可执行文件；
- Python 3.10 及以上；
- 已登录的 Codex 账户；
- 可访问 Codex 服务的网络连接。

脚本无第三方 Python 依赖。

## 安装为 Codex Skill

将 `skill` 目录复制到个人 Codex skills 目录，并命名为
`codex-reset-card-inspector`。

PowerShell：

```powershell
$destination = Join-Path $env:USERPROFILE ".codex\skills\codex-reset-card-inspector"
Copy-Item -Recurse -Force ".\skill" $destination
```

安装后启动新的 Codex 任务。示例提示词：

```text
Use $codex-reset-card-inspector to list my reset cards.
```

```text
查看 8 月 1 日过期的 Codex 重置卡具体几点过期。
```

## 直接运行

```powershell
python .\skill\scripts\inspect_reset_cards.py
```

按本机日期筛选：

```powershell
python .\skill\scripts\inspect_reset_cards.py --date 2026-08-01
```

输出脱敏后的 JSON：

```powershell
python .\skill\scripts\inspect_reset_cards.py --json
```

如果自动发现 Codex 失败：

```powershell
python .\skill\scripts\inspect_reset_cards.py --codex "C:\path\to\codex.exe"
```

## 输出示例

```text
Queried at: 2026-08-01T01:00:00+08:00
Plan: plus
Rate-limit used: 42%
Primary limit resets: 2026-08-05T12:00:00+08:00 (...)
Available reset cards: 2
Cards expiring on local date 2026-08-01: 1

Card 1: Full reset
  Status: available
  Reset type: codexRateLimits
  Expires local: 2026-08-01T03:56:17+08:00
  Expires UTC:   2026-07-31T19:56:17+00:00
```

以上数值仅供示意。

## 安全模型

实现细节：

- 仅调用 `account/rateLimits/read`；
- 绝不调用 `account/rateLimitResetCredit/consume`；
- 输出中省略重置卡的透明 ID；
- 抑制应用服务器诊断日志；
- 仅输出额度限制与重置卡字段；
- 当后端临时只返回数量时自动重试只读请求。

请勿扩展本项目以收集或打印凭据。消费重置卡是状态变更操作，故意排除
在本项目范围之外。

## 仓库结构

```text
.
├── skill/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── scripts/inspect_reset_cards.py
├── tests/
├── docs/how-it-works.md
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

## 测试

运行离线单元测试：

```powershell
python -m unittest discover -s tests -v
```

实时验证使用已登录的本地账户：

```powershell
python .\skill\scripts\inspect_reset_cards.py --date 2026-08-01
```

实时输出可能包含私有账户使用信息，请勿在脱敏前粘贴到公开 issue 中。

## 许可证

[MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)

</details>
