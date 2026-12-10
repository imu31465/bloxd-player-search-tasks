# Bloxd Player Search configuration bridge

This Vercel Serverless Function releases database connection configuration only to short-lived GitHub Actions OIDC tokens from the exact `imu31465/bloxd-player-search-tasks` repository on `main`.

- Runtime credentials are restricted to the allowlisted production workflows.
- Source + target migration credentials are restricted to `neon-shard-migration.yml` only.
- No credentials are stored in this repository, workflow files, or logs.
- Responses are `no-store` and requests must pass issuer, audience, signature, repository ID, owner ID, ref, event, and workflow-ref checks.

Required Vercel environment variables (`sensitive`): `PS_RUNTIME_CONFIG_JSON` and `PS_MIGRATION_CONFIG_JSON`.
