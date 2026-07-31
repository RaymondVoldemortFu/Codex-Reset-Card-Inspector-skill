---
name: codex-reset-card-inspector
description: Inspect the signed-in local Codex account's rate-limit windows and reset-credit cards through the read-only app-server protocol, including exact expiration and reset times converted to the local timezone. Use when a user asks about Codex reset cards, free/full resets, card expiration dates or times, remaining reset-card count, weekly/session quota reset times, or current Codex rate limits. Also use for Chinese requests such as “查看重置卡”“几点过期”“额度何时恢复”“还有几张重置卡”.
---

# Codex Reset Card Inspector

Query the local authenticated Codex app-server directly. Prefer the bundled script over browser UI, local-storage inspection, log searches, or reading authentication files.

## Workflow

1. Run:

   ```powershell
   python "<skill-dir>\scripts\inspect_reset_cards.py"
   ```

2. To answer about a particular local calendar date, add:

   ```powershell
   python "<skill-dir>\scripts\inspect_reset_cards.py" --date 2026-08-01
   ```

3. Report the exact local time, timezone/UTC offset, and—when useful—the original Unix timestamp.
4. State clearly when no matching card exists or the backend returned only a count without card details.

The script prefers the newest desktop-bundled `codex.exe` under the standard Windows Codex installation directory, then falls back to `PATH`. This matters because an npm/PowerShell CLI wrapper can be a different build that returns only the card count. Pass `--codex <path>` only if discovery fails. Use `--json` when structured output is more convenient.

The backend can transiently return `availableCount` with `credits: null`. The script automatically retries this read-only request up to two additional times before reporting that only the count is known.

## Safety

- Call only `account/rateLimits/read`.
- Never call `account/rateLimitResetCredit/consume`; it spends a reset card.
- Do not read or print `auth.json`, tokens, cookies, browser local storage, passwords, or session stores.
- Do not expose opaque reset-card IDs unless the user explicitly needs one for a separately authorized action.
- Treat the backend Unix timestamps as the source of truth. Do not infer a time from a date-only UI label.

## Fallback

If the bundled script fails:

1. Confirm `codex app-server --help` is available.
2. Generate the local protocol schema with `codex app-server generate-json-schema --experimental --out <temporary-directory>`.
3. Verify that `account/rateLimits/read` exists and has null parameters.
4. Retry the initialization handshake followed by the read request.
5. If the method is absent, the user is signed out, or the server returns no reset-credit details, explain that the exact expiration time cannot be confirmed from this machine.

Use desktop logs or `logs_2.sqlite` only for historical error/reset messages. They are not authoritative for the current card inventory.

