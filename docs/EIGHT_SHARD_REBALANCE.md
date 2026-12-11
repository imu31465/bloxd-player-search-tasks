# Free Neon eight-shard rebalance

## Target layout

The database uses a stable 64-entry virtual bucket namespace. A player's bucket remains
`player_id % 64`; this migration changes only the physical project assigned to each
bucket. The four existing projects each own 16 buckets. The eight destination projects
will own eight buckets each.

| Source project | Destination | Virtual buckets |
|---|---|---|
| old shard 01 | new shard 01 | 0–7 |
| old shard 01 | new shard 02 | 8–15 |
| old shard 02 | new shard 03 | 16–23 |
| old shard 02 | new shard 04 | 24–31 |
| old shard 03 | new shard 05 | 32–39 |
| old shard 03 | new shard 06 | 40–47 |
| old shard 04 | new shard 07 | 48–55 |
| old shard 04 | new shard 08 | 56–63 |

Shard 01 remains the control plane and retains all `meta` rows, including the
ten enrichment cursor state. Player rows and their snapshots move together to
the destination selected by the same virtual bucket.

The original fetch-attempt journal was routed over old shards 02–04. During the
rebalance it is redistributed over new shards 02–08, using the same sorted
non-control key order and modulo-seven rule as
`ShardRouter.key_for_attempt()`. The new control shard intentionally has no
fetch-attempt table.

## Free-only constraints

- Eight newly created Neon projects remain on the Free plan and the same region.
- Compute is pinned to the Free minimum/maximum of 0.25 CU. No plan change,
  billing change, paid compute, or overage is part of this migration.
- Each destination must remain below the migration's 900 MiB safety threshold,
  leaving margin below Neon’s 1 GiB logical branch limit.
- Source projects and source rows remain untouched and retained for rollback.
- The legacy archived project is not reused as a destination.

## Migration safeguards

`.github/workflows/neon-shard-migration.yml` is the sole migration entry point.
It is serialized in `player-search-writers`, fails closed unless the production
cutover gate is disabled, and refuses to run alongside any queued or active
workflow. Database URLs are provided only at runtime through the protected
GitHub Actions OIDC config bridge; no URLs or credentials are stored in Git.

The script is additive and restartable:

1. Audit verifies the four source schemas, bucket ownership, all source counts,
   no orphan snapshots, and no duplicate journal IDs.
2. Existing destination rows are compared against the exact source row values.
   Valid partial copies are retained; unexpected or mismatched rows stop the run.
3. Missing players and snapshots are inserted with `ON CONFLICT DO NOTHING`.
4. All control Meta rows are copied unchanged to destination shard 01.
5. Every legacy journal entry is re-routed to the new seven-shard journal set.
6. Snapshot ID sequences are advanced beyond the copied rows.
7. A full value-by-value verification checks players, snapshots, Meta, journals,
   orphan snapshots, and each destination's database size.

No `DELETE`, `TRUNCATE`, `DROP`, source-side `UPDATE`, or cursor reset is used
by this workflow. A failed copy can be retried after the same exact-row audit.

## Runtime workflow invariants

The isolated `feature/eight-shard-runtime` branch updates the scheduled jobs to
load the eight-project runtime config through OIDC. It preserves the existing
work partitioning and request pacing:

- Census continues to use four non-overlapping numeric scan ranges.
- Enrich continues to use ten modulo-ten workers, its existing v2 cursors,
  1,000-row inspection window, 400-fetch cap, 0.7-second pacing, and 25-row
  write batches.
- Manual recovery Sweep continues to use five sweep partitions.
- Name scan, health checks and maintenance share the writer lock; read-only
  production checks also fail closed when a writer or continuation controller
  is active or queued.

This branch is not activated merely by being pushed. It must pass the isolated
workflow/YAML and 8-PostgreSQL-shard CI, then be merged only after the data copy,
exact verification, Altare production configuration, public gateway health,
and login checks all pass.

## Acceptance and resume

The migration does not complete the full-profile refresh. The ten persisted
v2 cursors and worker retry state must be retained byte-for-byte. Only the
existing controller-authorized recovery workflow may change the paused/running
state and the production cutover gate after the new eight-shard database,
Altare reader, and public gateway are all verified.

The full-profile pass remains incomplete until every worker reaches the current
Census maximum, wraps below the configured lower boundary, passes that
boundary again, resolves retry/pending work, and a final eight-shard
reconciliation proves exact cursor parity and zero orphan snapshots. Do not
report the refresh as complete merely because the storage migration succeeds.
