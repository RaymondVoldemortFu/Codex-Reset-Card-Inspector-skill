# Codex Reset Card Inspector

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

## 中文简介

这是一个只读的 Codex Skill，用于查询本机当前登录账户的重置卡数量、
准确过期时间以及额度恢复时刻。它直接读取后端返回的 Unix 时间戳，
避免从界面上的日期标签推测“几点过期”。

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

Filter by the machine's local calendar date:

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

[MIT](LICENSE)

