# 2027-01-01 parity verify note (updated 2026-12-22)

Writer (census + enrich) was resumed on 2026-12-22 JST by imu decision,
before the old 4 Neon shards' quota reset.

Therefore the 2027-01-01 verify must NOT compare the old 4 shards against
the live 8-shard data (new players and updates have been written since).
Compare the old 4 shards against the recorded pre-resume state in
`pre-resume-snapshot-2026-12-22.json`:

- Per-shard players / player_snapshots counts, min/max/sum player ID,
  hash aggregate (hashtextextended over id|name|total_play_minutes|last_online
  for players; player_id|name|observed_at for snapshots, seed 42),
  meta table contents (control shard 01a), database size.
- Totals at recording: players 5,803,459 / snapshots 4,646,600 /
  max player ID 6,265,167 — matching the 2026-12-11 copy report.

Note: neon-shard-migration.yml verify requires CUTOVER.json disabled.
Do not disable the writer just to run it without imu's decision; prefer a
read-only comparison of old 4 shards vs the recorded snapshot.
