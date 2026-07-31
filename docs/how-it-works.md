# How it works

## Protocol

Codex exposes a local app-server protocol over standard input and output:

```text
codex app-server --stdio
```

The client performs this sequence:

1. Send `initialize` with a client name and `experimentalApi: true`.
2. Wait for the initialization response.
3. Send the `initialized` notification.
4. Send `account/rateLimits/read` with `params: null`.
5. Extract rate-limit windows and reset-card summaries from the response.
6. Convert Unix timestamps to UTC and the machine's current local timezone.

The exact reset-card expiration is read from:

```text
rateLimitResetCredits.credits[].expiresAt
```

The primary quota reset time is read from:

```text
rateLimits.primary.resetsAt
```

## Why not scrape the UI?

The UI may show only a formatted date. Browser sessions can also differ from
the account signed in to Codex Desktop. Historical logs and SQLite databases
can reveal old quota messages, but they are not authoritative for current
reset-card inventory.

The app-server response is therefore the preferred source of truth.

## Executable discovery

On Windows, the script first selects the newest desktop-bundled executable:

```text
%LOCALAPPDATA%\OpenAI\Codex\bin\<build>\codex.exe
```

It then falls back to `codex.exe` or `codex` on `PATH`. This order avoids an
npm or PowerShell wrapper that can refer to a different CLI build and omit
reset-card detail rows.

## Partial responses

The backend can return a positive `availableCount` while `credits` is `null`.
The script retries the read-only query up to two additional times. If details
remain unavailable, it reports the count without inventing expiration times.

## Protocol compatibility

To check a local Codex build:

```powershell
codex app-server generate-json-schema --experimental --out "$env:TEMP\codex-app-server-schema"
```

Search `ClientRequest.json` for `account/rateLimits/read`. If the method is
absent, this tool cannot query that build.

