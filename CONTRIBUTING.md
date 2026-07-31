# Contributing

Contributions are welcome.

## Development

1. Fork or clone the repository.
2. Keep the Skill itself under `skill/`.
3. Preserve the read-only safety boundary.
4. Run:

   ```powershell
   python -m unittest discover -s tests -v
   ```

5. If Codex's local app-server protocol changed, regenerate its schema locally:

   ```powershell
   codex app-server generate-json-schema --experimental --out "$env:TEMP\codex-app-server-schema"
   ```

6. Confirm `account/rateLimits/read` still accepts `null` parameters and update
   tests and documentation as needed.

## Pull requests

- Explain the behavior change.
- Add or update tests.
- Do not include credentials, account IDs, reset-card IDs, or real usage data.
- Do not add a reset-card consumption feature to this project.

