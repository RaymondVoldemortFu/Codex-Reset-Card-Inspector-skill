# Security Policy

## Reporting

Please report security issues privately to the repository maintainer rather
than opening a public issue. Configure a private reporting address or GitHub
private vulnerability reporting after publishing the repository.

## Sensitive data

Never attach these values to an issue or pull request:

- `auth.json`;
- access or refresh tokens;
- cookies or browser-session data;
- account or workspace identifiers;
- opaque reset-card identifiers;
- unredacted live usage output.

The project intentionally excludes the state-changing
`account/rateLimitResetCredit/consume` method.

