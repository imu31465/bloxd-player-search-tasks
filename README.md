# Bloxd Player Search Tasks

Dedicated public GitHub Actions runner repository for the private
[`bloxd-player-search`](https://github.com/imu31465/bloxd-player-search) source
repository.

**This repository is Player Search (PS)-only.** All PS scheduled jobs,
continuation control, validation, production availability checks, and database
writer workflows belong here. Pandra's CI and measurement jobs are maintained
separately in [`scheduled-tasks`](https://github.com/imu31465/scheduled-tasks),
which is Pandra-only.

This repository contains workflow definitions and operational records only.
The private application source and player data are not copied here.

## 2026-12-11 full-profile refresh pause and eight-shard copy verification block

**Production Enrich remains paused. Do not resume Census, Enrich, or Sweep.** The production cutover gate is disabled in `CUTOVER.json` because the existing Free Neon shard capacity is exhausted. No paid plan, billing, paid runner, private Actions minutes, or spending control was enabled or changed.

- Latest recorded Enrich workflow: **#1311 / [48586488091](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48586488091)**. Its cutover gate passed with the gate disabled; prepare, notify-controller and worker/drip jobs were skipped. It performed no profile writes. Continuation **#1655 / [48715742215](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48715742215)** completed successfully and reported no completed unprocessed Enrich run. The preceding continuation #1654 / [48683987749](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48683987749) also completed. A fresh Actions run-list check at 2026-12-11 10:23 UTC found no active or queued writer/controller. No production Neon query was made in this check.
- Controller-owned `ENRICH_PROGRESS.json` remains **`status=paused`**, `last_run_id=48586488091`, `total_runs_observed=1279`, `completed_shards=[]`, with four consecutive workflow failures recorded from the storage-quota period. All ten cycles remain `wrapped=false` and `completed=false`. Latest finalized Census remains **#174 / [48115384882](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48115384882)**, with 5,803,459 players and maximum ID 6,183,605. Census #175 failed before finalization; later Census #188–#190 were cutover-gated no-ops, not new finalized frontiers.
- Last fully green Enrich batch remains **#1306 / [48449850988](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48449850988)** on source SHA `78340e56fda022d3006adf509d3c1b19764d048b`: 4,000 fetches/refreshed profiles/snapshots, no fetch errors, no skips, pending 6,000, all ten Discord reports HTTP 200. Cursor start → end: worker 0 **4,977,010→4,981,300**; 1 **4,966,311→4,971,051**; 2 **4,960,432→4,965,882**; 3 **4,983,664→4,987,953**; 4 **4,966,904→4,971,754**; 5 **4,968,395→4,973,015**; 6 **4,963,086→4,967,966**; 7 **4,968,557→4,973,127**; 8 **4,957,468→4,963,318**; 9 **4,952,449→4,957,239**. The retained worker summaries are bounded fetch-cap stops, not full-pass completion.
- Current private `runner` HEAD is **`3e1c93b5c87e52c478f7f36c31a8f8a452f7b2a1`**, 22 commits ahead of the older `c2139f5c5ce28690c8376a1383f936ad4db21d3f`; that delta includes runtime changes. The prior exact-head validation [48525122298](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48525122298) validated SHA `78340e56fda022d3006adf509d3c1b19764d048b`, not the current HEAD. The 2026-12-11 eight-shard source integration [48761072393](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48761072393) used the separate test-only source branch at SHA `5f5b08afb2774dfa0b79609a872215f6eec3cb6c`; it is not exact-runner-head validation. Do not claim current source validation is complete.
- Eight-shard additive migration audit **#8 / [48757381716](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48757381716)** passed its preflight and reported `ready_for_additive_copy=true`. Copy attempt **#9 / [48758334288](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48758334288)** copied 5,803,459 player rows, 4,646,600 snapshots, 36 Meta rows, and 3,880,839 fetch-attempt journal rows across the eight target shards. The subsequent exact verification did **not** finish: a source connection returned Neon’s account/project quota-exceeded response; IPv6 attempts also reported network unreachable. The copy step reached its reported row totals, but exact source/target parity is unproven. Source rows were not deleted; this is not authorization to resume or switch production routing. Keep the cutover disabled and do not repeat the copy or run verification until the quota condition is independently resolved without paid usage and a fresh guard check passes.
- Eight-shard disposable validation passed on public GitHub-hosted runners: source test-branch integration [48761072393](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48761072393) passed 98 unit/SQLite tests and the eight-PostgreSQL writer integration; Altare eight-shard validation [48761155300](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48761155300) passed its disposable eight-shard checks. These validate their respective test/feature branches only, not production migration parity or the current private runner HEAD. The eight-shard runtime branch is not production cutover authorization.
- No player rows or snapshots were deleted. No cursor or progress file was manually edited. Keep the ten-worker Enrich pacing unchanged; do not enable the 20-worker prototype. Full-refresh acceptance remains unmet.

**Resume gate:** resolve the Neon quota block with a reviewed no-paid capacity path; complete exact migration verification before any routing change; validate the exact current private runner HEAD on public hosted runners with the matching shard topology; then preserve the controller-owned writer guard and resume only through the existing controller. After all writers/controllers are independently confirmed idle, perform the required read-only reconciliation against the actual production topology and verify cursor parity, pending/error recovery, missing rows and orphan snapshots. Do not mark completion from the bounded copy or worker logs.

## 2026-12-09 full-profile refresh recovery checkpoint

- Latest completed Enrich: **#1221 / [48094933066](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48094933066)**. All ten workers pinned source runner SHA `78340e56fda022d3006adf509d3c1b19764d048b`. Exact current source tip passed public validation **[48283542826](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48283542826)**: compileall, 98 unit tests, PostgreSQL 16 writer integration, Altare reader/migration tests, workflow YAML, live SP-token and production gateway/login checks all passed.
- Invocation remains `--limit 1000 --sleep 0.7 --fetch-cap 400 --write-batch-size 25 --cursor-namespace census_enrich_cursor_v2 --cursor-migrate-from-count 5 --cursor-migrate-from-namespace census_enrich_cursor --shard i/10`. All ten browser-captured SP sessions passed mint validation. Totals: **3,829 successful profile refreshes/snapshots, 16 fetch errors, 0 gone, 0 skipped, 6,171 pending, 3,845 journal outcomes, 154 DB batches / 238.1s persistence**. Discord reports: 3,829 rows / 817,611 bytes; **10/10 HTTP 200 with message IDs**. No HTTP 420/429, HTTP 403, WAF rejection, traceback, DB contention, journal/cursor write failure or token-validation failure. Worker 5 had 14 fetch errors; workers 2 and 7 had one each. Workers 4 and 8 stopped at the explicit periodic re-mint throttling boundary; all unresolved items remain subject to retry verification.
- Cursor starts → ends: **0 4,583,050→4,588,860; 1 4,577,471→4,583,071; 2 4,564,442→4,566,992; 3 4,594,743→4,599,563; 4 4,572,614→4,577,314; 5 4,574,485→4,577,935; 6 4,569,376→4,573,486; 7 4,572,347→4,573,007; 8 4,570,918→4,574,898; 9 4,559,229→4,563,249**. Read-only four-shard reconciliation, performed after confirming no active/queued writer/controller, matched all ten persisted v2 cursors exactly; legacy five-worker cursors were untouched. Controller retry state: worker 2 count 2; workers 5 and 7 count 1; workers 4 and 8 periodic re-mint count 1.
- Four-shard reconciliation: shard 01 players/snapshots/empty cosmetics/nonempty cosmetics/max ID/orphans = **1,431,164 / 1,076,851 / 380,359 / 1,050,805 / 6,183,439 / 0**; shard 02 **1,430,768 / 1,076,278 / 380,578 / 1,050,190 / 6,183,516 / 0**; shard 03 **1,430,604 / 1,076,368 / 380,250 / 1,050,354 / 6,183,467 / 0**; shard 04 **1,431,023 / 1,076,461 / 380,265 / 1,050,758 / 6,183,605 / 0**. Totals: **5,723,559 players, 4,305,958 snapshots, 1,521,452 empty-cosmetics profiles, 4,202,107 nonempty-cosmetics profiles, zero orphan snapshots**. Latest player updates: 2026-12-09 03:02:42 UTC; latest snapshots: 2026-12-08 15:41:11–15:41:14 UTC.
- Census **#175 / [48216822675](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48216822675)** failed on scan shard 1 with PostgreSQL `AdminShutdown`; finalizer did not run. Latest successful finalized Census is **#174 / [48115384882](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48115384882)**. Current DB max from read-only reconciliation: **6,183,605**.
- The continuation controller was repaired to recognize only the source runner's explicit safe partial stop `periodic re-mint unavailable (BloxdThrottled)` when pending work remains and current fetch/429 errors are zero. Per-worker same-cursor retry ceilings and exact-run replay are covered by regression tests. The controller's retry-policy test passed; replay restored progress to `status=running`, all ten worker summaries present, `last_run_id=48094933066`, `total_runs_observed=1196` (no duplicate accounting). Task workflow head: `f52bd4211bde29ea36b508905bfa8707abcfbff3`.
- Controller **[48283542774](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48283542774)** is active in the protected Census/Sweep writer-window wait and owns overdue-Census recovery plus exactly one next Enrich dispatch. No manual/duplicate writer was started. Do not query Neon while any controller/writer is active. Full refresh remains incomplete: all ten cycles are still `wrapped=false` / `completed=false`; pending and retry work must be resolved before acceptance.

## 2026-12-06 journal-storage recovery and writer resume

- The 1 GiB shard-01 storage failure was caused by 2,407,201 legacy bloxd_fetch_* attempt-journal rows remaining in Meta after the copy to the dedicated journal shards. The migration workflow verified all 2,407,201 source rows against the destination values with zero mismatches.
- The old Meta table was compacted to its **32 non-journal control rows**. No player or snapshot rows were deleted. The post-compaction shard-01 database size is below 900 MiB; each destination journal shard is also below that safety threshold.
- The continuation controller now classifies a successful Enrich run with a disabled cutover gate as a no-op instead of parsing it as a ten-worker result. Its regression test and exact-head workflow validation passed before this resume.
- CUTOVER.json and the controller-owned progress checkpoint were resumed only after the migration checks passed. All ten modulo-10 cursors and worker-9's retained retry cursor were preserved; no cursor was reset. The next Census run is triggered by the cutover file change, and the continuation controller owns subsequent Enrich batches.
- This does **not** mark the full refresh complete. All ten workers must continue across the moving player frontier; unresolved retries, fresh four-shard reconciliation, cursor parity, and normal ongoing monitoring remain required.

> **Historical run-log note:** dated sections below preserve what each older
> run actually did at that time. Current enrichment uses ten full-profile
> modulo-10 cursor workers in the versioned `census_enrich_cursor_v2`
> namespace, with fail-closed migration from the legacy five-worker cursor
> namespace. Runtime settings are a 1,000-row inspection window, 400-fetch
> cap, 0.7-second pacing and 25-profile DB write batches. Successful
> `:ok` journal entries use a 24-hour cooldown; `:err`/`:gone` use
> 10 minutes. Discord webhook delivery requires a confirmed message ID
> (`wait=true`). The social sweep is manual recovery only.

## 2026-12-05 full-population rolling maintenance activation

- The enrichment target is now in **`maintenance`** mode. After the last verified fixed-mode checkpoint, the controller preserves all ten committed v2 cursors and starts live-frontier full-profile refresh; it does not reset cursors or increase WAF/API concurrency.
- One already-running fixed-watermark batch is explicitly identified in `ENRICH_TARGET.json` and is allowed to finish under its original watermark. Subsequent batches omit `--target-max-id` and read the current maximum player ID from the four-shard database on each run.
- The ten modulo-10 workers keep traversing all stored player IDs. New Census discoveries are included as the live frontier advances; players discovered behind a worker's cursor are reached on the next wrap. Fetch-cap pending IDs remain at the persisted resume cursor.
- The 24-hour `:ok` journal cooldown is a minimum repeat-fetch interval, **not** a promise that 5.3 million profiles are all refreshed within 24 hours. At the observed ~28–30k successful profile fetches/hour, one unskipped pass over ~5.3 million rows is roughly 7.5–8 days; actual duration varies with API/WAF conditions, skipped cooldown entries, and database growth.
- This is an explicit cursor-preserving early handoff, not a claim that the original fixed-generation final reconciliation has passed. Continuous maintenance has no `completed` state; errors, pending cursors, live maximum ID, and worker progress remain monitored by the continuation controller.

## 2026-12-04 scheduling-efficiency correction

- A scheduled Census run now checks for a completed successful Census started
  within the same 80-minute freshness window used by the recovery controller.
  A delayed cron delivery becomes a no-op when a recent manual/recovery Census
  already completed; an API lookup failure fails open and keeps the scheduled
  Census enabled. Manual dispatches and the CUTOVER push path are unchanged.
- The Enrich continuation writer guard may bypass the reserved `:47 UTC`
  arrival-grace window only when a successful Census completed within the
  80-minute window and no Census/Sweep/Enrich writer is queued or active. In
  every other case the existing 15-minute pre/post-slot protection remains.
- This changes scheduling only. It does not edit `ENRICH_PROGRESS.json`, any
  Neon cursor, the fixed initial watermark, the 10-worker layout, WAF pacing,
  the 400-fetch cap, or database batch sizing.

## Latest verified operational checkpoint — 2026-11-30 11:35 UTC

- Production cutover remains enabled in `CUTOVER.json`; all Census/Enrich/Sweep writers share `player-search-writers` with `cancel-in-progress: false`. Public GitHub-hosted runners only; no paid Actions usage, billing change, paid runner or spending-control change.
- Private source runner HEAD is now **`c2139f5c5ce28690c8376a1383f936ad4db21d3f`**, a documentation-only `README_SYSTEMS.md` commit after runtime SHA `7af346d82bb9862444f40006817b49c615abbfc1`. No runtime source changed. Exact current-head public validation Run #27 / [46410533006](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46410533006) passed on SHA `c2139f5c5ce28690c8376a1383f936ad4db21d3f`: compileall, all 80 unit/SQLite tests and four disposable PostgreSQL 16 shard-writer integrations. The preceding exact runtime-head validation Run #26 / [46409496630](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46409496630) also passed. Neither run accessed production Neon.
- Enrich #413 / [46409406893](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46409406893) completed successfully. Cutover gate, prepare, all ten workers and notify-controller passed. Prepare and all ten workers pinned identical source SHA `7af346d82bb9862444f40006817b49c615abbfc1`. All ten cursor starts matched the prior #412 ends exactly. Invocation remains `--limit 1000 --sleep 0.7 --fetch-cap 400 --write-batch-size 25 --cursor-namespace census_enrich_cursor_v2 --cursor-migrate-from-count 5 --cursor-migrate-from-namespace census_enrich_cursor --shard i/10`.
- Run #413 totals: **4,000 fetched/refreshed profiles, 4,000 snapshots, 4,000 changed, gone 1, fetch errors 0, skipped 0, pending 5,999** at the intended fetch caps; 4,001 journal outcomes; 160 DB batches / 164.7 seconds cumulative persistence; mean worker duration 347.4 seconds. Discord reports contained 4,000 rows / 715,143 attachment bytes; all ten deliveries returned HTTP 200 with message IDs. All ten live SP browser captures and mint validations passed. No HTTP 420/429, traceback, token-mint failure, journal/cursor write failure or DB batch failure was found.
- Run #413 cursor ends by worker: **0=1,124,910; 1=1,121,161; 2=1,111,552; 3=1,119,443; 4=1,115,994; 5=1,124,995; 6=1,121,146; 7=1,115,657; 8=1,119,498; 9=1,115,979**. Controller-owned `ENRICH_PROGRESS.json` now records `last_run_id=46409406893`, `total_runs_observed=397`; all ten cycles remain `wrapped=false` / `completed=false` from boundary242336. Average cursor position is about **19.7% of the numeric ID horizon** to Census max4,687,311, not 19.7% of player rows.
- Controller #554 / [46410504794](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46410504794) has processed #413 and committed progress. It is currently active in **Wait for a safe census/sweep writer window** near the reserved UTC :47 Census slot. It has not yet dispatched #414. No manual/duplicate dispatch was made; leave the controller to enforce the protected wait.
- Latest finalized Census remains #54 / [46401799202](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46401799202): all four scans/finalizer passed; added36,736; total players **4,404,499**; maximum ID **4,687,311**; next frontier cursor **4,685,311**. Its Discord finalizer also returned HTTP200 with a message ID under PR #19's `wait=true` behavior.
- Census growth remains variable: #52→#53 added36,293 over80m18.7s (~27.1k/hour); #53→#54 added36,736 over14m24.9s (~153k/hour). The latter interval is unusually short and not a sustainable estimate; no meaningful throughput headroom is established. Keep ten workers / cap400 / sleep0.7 / batch25. The isolated 10→20 cursor prototype PR #4 remains Draft and unauthorized; no 20-session WAF/Neon canary has been approved.
- Error recovery audit: #405 had one Bloxd HTTP502 on worker2; #406 resumed from that retained cursor and completed with zero fetch errors. #409 had one HTTP502 each on workers8 and9; #410 resumed from both retained cursors and completed with zero fetch errors. Final journal plus later `players.updated_at` / latest-snapshot verification is still required. Run #402 had one worker job fail while only a setup step was visible; its log blob is unavailable, and #403 resumed from the exact last persisted cursor.
- No production Neon reconciliation was performed while controller #554 is active. The full initial refresh is **not complete**: all ten workers remain below the latest max ID and none has wrapped below242336 and returned through the boundary. Do not edit `ENRICH_PROGRESS.json` or either cursor namespace. Final acceptance still requires all ten full cycles, zero pending/unresolved errors, four-shard player/snapshot/cosmetics/orphan checks, persisted cursor parity, exact-head source validation, confirmed Discord delivery and no active/queued writers/controllers.
## Historical checkpoint — 2026-11-29 07:19 UTC (superseded)

- Production cutover remains enabled in `CUTOVER.json`; scheduled writers target four distinct Neon shard projects. **No paid Actions usage, billing change, or plan upgrade is part of this rollout.** All validation and continuation use this public task repository's hosted runners.
- PR #17 is merged at runtime source SHA `94f36d9f7e5202c3d8b015a94fff69a79d8850a0`. Current source `runner` tip is **`ca226e0528bea691b0c8885f91fc29ef8c76d666`**. Five documentation-only commits after PR #17 merge change only `README_SYSTEMS.md`, not runtime source.
- Current runner-tip validation Run #13 / [46234781186](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46234781186) passed exact SHA `2c90b685...`; Run #14 / [46235092545](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46235092545) passed exact SHA `6441017...`. Latest README-only runner tip `ca226e0528bea691b0c8885f91fc29ef8c76d666` passed public exact-tip validation Run #15 / [46235299905](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46235299905): compileall, 59 unit/SQLite tests and four disposable PostgreSQL16 shards. Runs #9–#12, #126 and #127 also passed.
- Enrich Runs **#315–#321** were seven successful live canaries on source SHA `ece2249039808b66268f584971c3034fe526bde2`. Prepare and all five workers pinned that SHA, used `--write-batch-size 25`, persisted attempt journals and delivered all Discord reports with HTTP200. Mean duration was **355.3s** vs Run #314 baseline **488.4s** (about **27.3% faster**); full-load Runs #315–#320 averaged **358.3s** (about **26.6% faster**). API pacing remains five workers / sleep0.7 / cap400.
- Run #321 / [46233481968](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46233481968) stored 1,894 successful profiles/snapshots, one gone, zero errors, 706 successful-cooldown skips and pending2,399 at designed fetch caps. Cursor ends0–4: **865076 / 860361 / 854772 / 858573 / 855834**. Run #319 worker0's transient error was held at its cursor in #320 and successfully recovered in #321.
- Census #34 / [46231743535](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46231743535) completed with added33,147, total3,709,402, max ID**3,927,312**, overlap cursor3,925,312.
- Enrich #323 / [46236738207](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46236738207) completed successfully on validated source SHA `ca226e0528bea691b0c8885f91fc29ef8c76d666`: 2,000 successful fetches/snapshots, gone1, err1, pending2,999, journal2,002 outcomes, 80 DB batches /77.2s persistence, report2,000 rows /346,840 attachment bytes, all five Discord HTTP200. Cursor ends0–4 **869135 / 864361 / 858772 / 862578 / 858199**; mean worker time358.4s (~26.6% faster than Run #314 baseline488.4s). Worker4's one transient error is retained at its cursor (retry_count1), not skipped. Controller #426 / [46237501374](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46237501374) processed #323, advanced progress through `last_run_id=46236738207` (`total_runs_observed=308`), and queued Enrich #324 / [46237341165](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46237341165). Run #324 prepare pins the same validated source SHA `ca226e...`; five workers are active. Do not dispatch another run or edit controller-owned progress.
- The pre-check defect discovered by controller #415 was fixed in task workflow commit `5b568d49326e34e6784c25d2bf7c33da505f9b86`; the controller now waits in the actual shared-writer guard instead of exiting early.
- The full initial refresh remains incomplete. Each worker must pass max ID3,927,312, wrap below boundary242,336, then return through that boundary with zero unresolved errors/pending. Do not edit controller-owned progress or query Neon while a controller/writer is active; final four-shard reconciliation and cursor parity are still required.

## Workflows

| Workflow | Trigger | Work |
|---|---|---|
| `census.yml` | Hourly at :47 UTC + manual + guarded overdue recovery | Four parallel ID-range workers; shared moving frontier |
| `sweep.yml` | Manual recovery + cutover-file transition | Five concurrent social-profile recovery workers |
| `enrich.yml` | Daily + manual + `ENRICH_NOW.json` commit | Ten-part modulo-10 full-profile refresh using the versioned v2 cursor namespace; 1,000-row window, cap400, sleep0.7 and 25-profile DB batches. Also supports forced IDs. |
| `enrich-continuation.yml` | `workflow_run` after enrich/census/sweep completion + every 5 minutes + manual | Reconcile exact worker logs; recover overdue census before dispatching the next enrichment batch |
| `name-scan.yml` | Manual | Four-character name availability scan |
| `source-pr-validation.yml` | Manual + workflow-file update | Test merged source and Altare code, disposable PostgreSQL integration, configured runner secrets and workflow YAML. |
| `source-candidate-validation.yml` | Manual + push of `SOURCE_VALIDATION_REQUEST.json` | Pin one exact private source SHA; run compileall, all unit/SQLite tests and four disposable PostgreSQL 16 shard-writer integrations. No production Neon access. |
| `production-availability.yml` | Every 15 minutes + manual + monitor-file update | Check the public gateway, all four Neon shards, and the login page; send Discord alert only when a check fails |

Each workflow checks out the private source repository's `runner` branch using
the read-only `DEPLOY_KEY` repository secret.

The continuation controller also recovers a missed hourly census schedule. It
checks the latest census run and all queued/active writer runs; only when no
census, sweep, or enrichment writer is queued or active and the last census is
at least 80 minutes old does it dispatch one bounded census run. The guard
preserves 15 minutes around the reserved UTC :47 slot. A recovered census takes
priority over the next enrichment batch; all writers still share the
`player-search-writers` concurrency group.

## Writer serialization

The census, sweep, and enrich workflows share the repository-wide
`player-search-writers` concurrency group. Only one of these database writers
may run at a time; the five sweep shards still run in parallel inside their
single manual recovery run. Census retains its hourly :47 UTC slot. The sweep
is no longer scheduled: the full-profile enrich drip now revisits every player
on its 24-hour successful-fetch cooldown, so a second hourly full-table writer
would duplicate API work and slow the same cursor chain. The daily enrich job
runs at 01:37 UTC, and `ENRICH_NOW.json` can still start a one-shot run. The
continuation controller checks all active/queued census, manual sweep, and
enrich runs, preserves a 15-minute guard around the census slot at UTC :47,
and waits for a safe window before dispatching one bounded batch. If the
hourly census has not started for 80 minutes, it recovers that scan before
starting another enrichment writer.

## Cutover lock

Production writers use the tracked root file `CUTOVER.json` as a fail-closed
switch. Every writer workflow reads it before starting any work:
- `enabled: false` or an invalid/missing file means **no writer jobs run**.
- `enabled: true` allows the scheduled/manual jobs to run.
- A commit changing only `CUTOVER.json` starts one initial census and sweep;
  enrich remains on its daily schedule to avoid an unnecessary extra social-API
  burst at activation. After the first sweep run finishes, commit a one-shot
  `ENRICH_NOW.json` file to start the initial enrichment run without waiting
  for the next daily cron.

This replaces the former `PLAYER_SEARCH_SHARD_CUTOVER` repository variable,
so the switch and every transition are version-controlled and reviewable.

**Keep `enabled: false` until all of the following are true:**

1. The shard-aware writer changes are merged into the private source
   repository's `runner` branch and their exact-head unit and PostgreSQL tests pass.
2. The source-to-shard migration has completed and its manifest reports
   `verified`, including all 64 bucket checks and exact source/target totals.
3. The Altare reader is deployed and authenticated search, profiles/history,
   lists, sorting, pagination, CSV, changes, and health checks pass against all
   four shards.
4. The current Bloxd session token has been derived and mint-validated.
5. The four repository secrets below point to the intended four distinct Neon
   projects, and the four-shard read/write integration tests pass.

To pause future writer starts, change `enabled` back to `false` in
`CUTOVER.json`. A run that has already started is not cancelled by changing
the switch; cancel an active run separately if an immediate stop is required.

The non-secret `SHARD_PROJECT_IDS` and 64-entry bucket map remain pinned in the
workflow files. Keep them synchronized with the four secret URLs and the
Altare/Neon environment; duplicate physical projects are rejected.

## Optional private Altare validation secret

The `source-pr-validation.yml` workflow also validates the private Altare reader/migration PR on public runners. It clones the Altare branch using a separate read-only Deploy Key stored in this repository as `ALTARE_VALIDATION_DEPLOY_KEY`. The validation job starts five disposable PostgreSQL 16 services (one source and four targets), runs the real migration CLI against synthetic records, and never uses Neon or production connection URLs.

This is separate from the source-repository `DEPLOY_KEY`; GitHub Deploy Keys cannot be reused across repositories. This validation key is not used by scheduled production workflows. The public workflow is configured to run after changes to its own workflow file and always validates the merged Altare `main` branch.

## Repository secrets

Open **Settings → Secrets and variables → Actions → Repository secrets** and
add four secrets:

| Name | Value |
|---|---|
| `DEPLOY_KEY` | Read-only SSH private key that can clone `imu31465/bloxd-player-search` |
| `DISCORD_WEBHOOK_URL` | Player Search notification webhook |
| `SHARD_01_DATABASE_URL` | Neon connection URL for `bloxd-search-shard-01` |
| `SHARD_DATABASE_URLS` | One-line JSON object containing all four Neon connection URLs |

Use the Neon Console **Connect** panel for each shard connection string. The
`SHARD_01_DATABASE_URL` value must exactly match the `shard-01` entry inside
`SHARD_DATABASE_URLS`. Do not paste connection strings or private keys into
chat, commits, workflow inputs, or logs.

The non-secret 64-entry bucket map is pinned directly in each workflow file. The four workflows use the same initial placement and must be updated together if the physical placement changes:

```json
["shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-01","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-02","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-03","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04","shard-04"]
```

The URL object must have this shape (replace placeholders locally; never commit
real credentials):

```json
{"shard-01":"postgresql://...","shard-02":"postgresql://...","shard-03":"postgresql://...","shard-04":"postgresql://..."}
```

## Activation after cutover

After the checks above pass, set `enabled: true` in `CUTOVER.json` and commit
the change. That commit starts the initial census and sweep workflows. Confirm
both runs reach their expected completion states, then let the daily enrich schedule resume. The first enrich can be triggered by adding
`ENRICH_NOW.json` after the initial sweep has completed. Keep the old
single-database schedules disabled; never run old
and new writers concurrently. Keep the old database intact for rollback until
the new schedules have completed several clean cycles.

## Boundaries

- This repository owns Player Search scheduled tasks only.
- `scheduled-tasks` retains Pandra CI and Pandra-specific secrets.
- Player Search app source remains private.
- Neon credentials and deploy keys are repository secrets, never files.
- No data artifacts should be uploaded from census or sweep runs. The database
  is the source of truth for scan output and cursor state.


## Production cutover status — 2026-11-23

- The source-to-shard migration completed and the manifest is `verified`.
- Direct source/target SQL checks confirmed exact player, snapshot, and meta totals; all 64 bucket counts match the expected shard placement, snapshot orphan count is zero, and target sequences/indexes are valid.
- Altare PR #1 was merged to `main` at `caa16600106e3d7a4d851a8219d346eefacd251b` and deployed to Vercel Production. Before origin authentication was enabled, `/health` returned `200` with four healthy shards and `/login` returned `200`. After the security guard was enabled, direct Vercel origin requests correctly returned `403`; the Worker-routed health/login flow still needs external verification.
- Cloudflare Worker `bloxd-player-search-gateway` was updated to forward to `bloxd-player-search-altare.vercel.app`. Cloudflare reports the new version deployed at 100% traffic and the `ORIGIN_SECRET` binding remains present.
- Altare Production now uses `ALTARE=0` and a shared encrypted `ORIGIN_SECRET` with Cloudflare. A fresh Production redeploy is READY; direct requests to the Vercel `/health` and `/login` origins both return `403 Forbidden`. Cloudflare Worker secret version 5 is deployed at 100% traffic. The public Worker HTTP path still needs an external smoke check because the planner runtime cannot reach `workers.dev`.
- The tracked `CUTOVER.json` switch is `enabled: true` after the user completed browser acceptance and validation Runs #21/#22 passed. Initial census Run #24 succeeded with 30,000 new players; initial five-shard sweep Run #24 is still processing. Do not start old and new writers concurrently.
- The source project `little-dew-38530794` exhausted its November monthly storage allowance. The user approved removing all eight backup/test branches; the cleanup is verified and only the `production` branch remains (`ready`). The historical monthly allowance may remain exhausted until its December 1 reset. The original production branch and source data remain intact.

The validation workflow now checks merged source `main`, source `runner`, and Altare `main`, rather than obsolete topic branches. Run #14 (`45098137398`) succeeded on all four jobs. Its logs exposed a harmless shell-summary quoting defect, fixed in workflow commit `ebd25697767fe03b40dcfebf0658f2ee976bfd11`. The corrected run #15 (`45101519214`) succeeded on all four jobs and confirmed the exact branch heads and all required PostgreSQL integration tests:

- Source `main`: `ab3b94e25250d03ad95d5351744c22374a8dffe4`; 37 tests + PostgreSQL 4-shard writer integration passed.
- Source `runner`: `dd8d723392be429b88d38aff45b98f587fcb27c1`; 23 tests + PostgreSQL 4-shard writer integration passed.
- Altare `main`: `585c7fc7698ecb2b6c8f9ff5f5d8a1350161657c`; 41 tests passed, including the real PostgreSQL migration integration test (not skipped).
- Scheduled-runner secrets and read-only SELECT plus app-role grants passed for all four Neon targets.

### Latest verified production state

| Area | Verified state |
|---|---|
| Source PR #5 / #6 | Both merged; source main and runner production builds are READY |
| Altare PR #1 | Merged; main commit `caa16600106e3d7a4d851a8219d346eefacd251b` |
| Altare Vercel | Production redeploy `dpl_AR8RABHLATDd6cQsZe9Cin3xUxeb` READY |
| Altare origin guard | `ALTARE=0`; shared ORIGIN_SECRET configured in Vercel and Cloudflare; direct Vercel /health and /login return 403 |
| Cloudflare gateway | Routes to Altare; latest secret-backed version receives 100% traffic |
| Source live refresh | Old Vercel Production has `BLOXD_PROFILE_LIVE_REFRESH_ENABLED=0`; source main deployment is READY at `ab3b94e25250d03ad95d5351744c22374a8dffe4` |
| Neon source cleanup | Eight user-approved backup branches deleted; source production branch only, state ready |
| Scheduled workflows | `CUTOVER.json` enabled; initial census and sweep runs active |

**Completed 2026-11-23:** public gateway health reported all four shards, login returned HTTP 200, and the user verified authenticated search, a populated history profile, list sorting, page 2, changes feed, and CSV export. Production logs show HTTP 200 for the requested pages and CSV route. The source production branch remains intact as the rollback copy.


## Availability monitoring — 2026-11-23

The public Worker route was externally checked by run #16:
- `/health` returned `{"status":"ok","shards":4}`; the endpoint opens a database session to each configured shard.
- `/login` returned HTTP 200 with an HTML page.
- The same run passed the Altare PostgreSQL migration integration suite, source `main` writer tests, source `runner` writer tests, and all four Neon target connection/grant checks.

A 15-minute, read-only availability workflow repeats the public `/health` and `/login` checks. It sends Discord only on failure and does not write to Neon. The authenticated acceptance checks were completed on 2026-11-23; Run #21 and Run #22 also revalidated the production gateway and writer prerequisites. The current cutover switch is tracked in `CUTOVER.json`.

Latest run: https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45107111404
## Latest acceptance and performance verification — 2026-11-23

- The user confirmed authenticated browser acceptance for history, list sorting, page 2, changes feed, and CSV. Production runtime logs show each request returned HTTP 200.
- Altare search optimization PR #2 merged to `main` at `f9dc395e22c268f739297ff8c591f705c6a0a504` and was deployed to Vercel Production as READY. The search path now uses a UNION of current/former-name candidate IDs so PostgreSQL can use the existing trigram GIN index, and runs the four shard queries concurrently.
- Read-only `EXPLAIN (ANALYZE, BUFFERS)` comparisons on all four production shards confirmed the new SQL returned exactly the same ordered player IDs/names as the old SQL for current-name and former-name samples. The old query scanned roughly 718k player rows per shard and took 529–618 ms per shard; the new UNION plan used the trigram GIN index (6 ms warm on shard-03; 40–74 ms in colder-cache runs).
- Public-runner verification Run #21 succeeded: [run #21](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45178124440). It validated Altare `main` at the deployed SHA, passed all 42 Altare tests, ran the real PostgreSQL migration integration test without skipping, passed source `main` (37 tests + disposable four-shard writer integration), source `runner` (23 tests + disposable four-shard writer integration), verified all four Neon connection/app-role grants, checked the production gateway health/login, linted all workflows, and derived/mint-validated the current Bloxd token without logging its value.
- Source heads tested by Run #21: `main` `ab3b94e25250d03ad95d5351744c22374a8dffe4`; `runner` `dd8d723392be429b88d38aff45b98f587fcb27c1`. Altare deployed/tested head: `f9dc395e22c268f739297ff8c591f705c6a0a504`.
- Run #22 also passed after the tracked-gate conversion: [run #22](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45179000969). It validated the `CUTOVER.json` schema and all four updated writer workflow YAML files, reran the full Altare/PostgreSQL/source checks, and re-minted the current Bloxd token without logging its value.
- `CUTOVER.json` was enabled at commit `8a3597ec179e0e7a80601631907bd10b41e6d004` after the `enabled: false` dry-run workflows both completed successfully with every writer job skipped. The latest post-change validation [Run #25](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45182467944) passed all 7 jobs, including the shared writer-group gate checks and the `ENRICH_NOW.json` one-shot trigger. Census, sweep, and enrich now share one workflow-level concurrency group so they cannot write to Neon concurrently. Initial census run [#24](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45179485652) completed successfully: all 4 scan partitions finished with zero per-chunk probe errors, found 31,877 records, added 30,000 new players, and protected 1,877 enriched existing rows. Direct read-only checks after census finalization show 2,902,783 players and 241,919 snapshots, with 0 orphan snapshots; the next frontier cursor is 3,013,345 (2,000-ID overlap). Initial sweep run [#24](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45179485667) completed successfully across all five shards: 2,349 profile attempts, 2,345 successful fetches, 4 deleted/missing profiles (`gone`), 0 other errors, and 2 rank changes. All five worker cursors were saved. Direct read-only SQL after census+sweep shows 2,902,783 players, 243,062 snapshots, and 0 orphan snapshots across four shards. The first post-cutover enrich was then started by `ENRICH_NOW.json`: [run #45184140662](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45184140662); token mint validation passed and the drip refresh is running. Keep the original source database intact for rollback.


## Enrichment cursor recovery — 2026-11-24

The first post-cutover enrichment run was **not a full completion**, despite GitHub Actions showing a successful job conclusion. Run [#3 / 45184140662](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45184140662) ended after 1,490 seconds with the explicit log result:

`ok 400, changed 99, refreshed 179, snapshots 99, gone 14, err 0, skipped 4653, probe429 9345`, cursor `238032 -> 238032`, `ABORTED (fetch cap 400 reached)`.

The old implementation rewound the entire probe batch after a severe 429 storm and advanced to the end of a batch when the 400-call social-fetch budget was hit. That could repeatedly revisit the same range or defer unprocessed candidates until a full table wrap.

**Correction merged to the private source `runner` branch:**
- PR [#7](https://github.com/imu31465/bloxd-player-search/pull/7), merge commit `4747d199f20d903f3704e712e9838932c03722f8`.
- The cursor now resumes at the earliest unresolved ID, including probe 429s, unprocessed candidates after the fetch cap, transient fetch failures, and candidates left after a mint failure.
- The run summary and Discord embed report the number of pending IDs.
- Five new cursor regression tests cover earliest-pending selection, normal advancement, wrap-around, pending priority, and invalid pending IDs.
- Exact candidate head `e8b3b06c82c2d2796910538aeb93b3ca226c03af` passed public-runner validation [#36 / 45208940184](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45208940184): 28 unit/SQLite tests, the four-disposable-PostgreSQL writer integration, plus the full 8-job production validation workflow.

**Enrichment request rate was also reduced:** the scheduled workflow now probes at most 10,000 IDs per run with one probe worker, three retry rounds with 120-second initial wait, a 400-profile social-fetch cap, and a 50-minute job timeout. The daily schedule remains in place; it is not an hourly social-API poll.

Latest direct read-only Neon totals after census, sweep, and the first enrich run: **2,902,783 players, 243,160 snapshots, 0 orphan snapshots** across all four shards.

The corrected one-shot rerun [enrich Run #4 / 45210011080](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45210011080) finished with a green Actions job conclusion, but the source log explicitly says it **ABORTED at the 400-fetch cap**: 400 fetched, 367 changed (name 53 / colour 363 / cosmetics 363 / games 27), 369 refreshed, 367 snapshots, 17 gone, 0 fetch errors, 5,005 skipped, and 4,578 pending. The persisted cursor advanced from `238032` to `242336`; this is resumable progress, not full completion.

Direct read-only checks after Run #4: 2,902,783 players, 243,527 snapshots across four shards, and 0 orphan snapshots.

Keep the source production database intact for rollback.


## Five-way enrichment resumption — 2026-11-24

The 400-profile per-run limit was still too restrictive when applied to one global cursor: Run #4 spent 1,597 seconds probing 10,000 IDs and left 4,578 candidates for the next run. The scheduler now has a five-worker design, matching the already-proven five-worker social sweep:

- Player IDs are partitioned by `id % 5`; each worker reads and writes only its own partition.
- Each worker uses a separate control cursor, `census_enrich_cursor_0` through `census_enrich_cursor_4`. On the first sharded run, missing worker cursors inherit the previous global cursor `census_enrich_cursor` (`242336`), then advance independently.
- All five jobs pin the same private `runner` source SHA. Each has the existing 10,000-row probe limit, one probe thread, bounded 429 retries, 400 social-fetch cap, and 50-minute timeout. Maximum combined social fetch capacity is 2,000 profiles per scheduled run, subject to each partition's eligible candidates.
- Manual `force_ids` dispatch runs only on worker 0 to prevent duplicate forced fetches.

Implementation: private runner branch head `0c0b0d2e723c838926b0d929f54600755126635c`; task workflow commit `908279332b07072100f1c8943d955ece900bf366`. Public validation Run #40 (`45275348602`) and Run #41 (`45275942820`) both passed all 7 jobs. Run #41 validated private `runner` SHA `a2f3acd4770696a93f328e3ae2dbe743349722ac` (32 tests, PostgreSQL writer integration) and private `main` SHA `ab3b94e25250d03ad95d5351744c22374a8dffe4` (37 tests, PostgreSQL writer integration); Altare migration, four-shard GIN checks, secrets/Neon grants, live token, gateway, and workflow YAML all passed. Run #41 also validates the matrix-aware `step.if` correction. The live rollout is now the acceptance gate: all 5 worker logs and `census_enrich_cursor_0..4` must be checked against the four-shard database totals.


## Five-worker live attempt #1 — 2026-11-24

Task enrich Run #8 (`45276229332`) expanded all five partitions but failed before any profile fetch. Every worker cloned the partial private source and checked out the pinned SHA, then `git sparse-checkout set` needed to lazy-fetch a blob from the private promisor remote after the workflow had already deleted `~/.ssh/id_ed25519`. The log ended with `Permission denied (publickey)` / `could not fetch ... from promisor remote`. All five jobs failed at the clone step; no worker reached the DB update step.

Read-only reconciliation after Run #8: players `2,902,783`, snapshots `243,527`, orphan snapshots `0`; legacy cursor remains `242336`; none of `census_enrich_cursor_0..4` exists, confirming no shard wrote progress.

Fix: task workflow commit `5bc105cbbff239c1334d77dab4956daef20711fd` keeps the deploy key until after `sparse-checkout set` completes, then removes it. Validation Run #42 (`45276393947`) passed all 7 jobs: runner SHA `a2f3acd4770696a93f328e3ae2dbe743349722ac` (32 unit/SQLite tests + PostgreSQL writer integration), main SHA `ab3b94e25250d03ad95d5351744c22374a8dffe4` (37 unit/SQLite tests + PostgreSQL writer integration), Altare migration/four-shard GIN checks, live token, Neon grants, gateway and workflow YAML. The key-order fix is validated syntactically and will be exercised by the next live run.

The next one-shot retry uses the same five pinned disjoint partitions. Accept only after all five logs show the enrichment script ran and the five cursor keys plus four-shard integrity have been independently verified.


## Five-worker live attempt #2 — 2026-11-24 (bucket-map correction)

Task enrich Run #9 (`45276688505`) reached all five Drip workers after the private sparse-clone credential-order fix, but all five stopped before profile fetch with `ValueError: SHARD_BUCKET_MAP must be a JSON array of exactly 64 shard names`. Inspection of the workflow showed 63 entries: 16 each for shard-01/02/03 and only 15 for shard-04. This was a workflow configuration defect, not a Neon or Bloxd failure.

Correction in task workflow commit `536b7c6d0e017bbd22fcce6ab7626900c53b58dd`:
- Replaced the map using the proven 64-entry map from `sweep.yml` (16 buckets per each of four shards).
- Added a guard at the beginning of the Drip step to validate exactly 64 entries, 16 per shard, and complete project/URL maps before importing the application or opening a database connection.
- Run #43 (`45276953466`) validated the corrected workflow at that exact task HEAD and passed 7/7 jobs: private main/runner tests and PG writer checks, Altare migration and GIN checks, live token, Neon grants, gateway, and YAML.

Post-Run #9 read-only DB reconciliation: players `2,902,783`, snapshots `243,527`, orphan snapshots `0`; legacy cursor `242336`; no `census_enrich_cursor_0..4` keys. Therefore Run #9 did not update production rows or create shard cursors.

Next attempt must print `Storage map validated: 64 buckets, 16 per shard; all four shard configs present` in every worker log before the script starts. Only accept after all five fetch summaries and cursor keys are reconciled.


## Five-worker live attempt #3 — Run #10 in progress

Task enrich Run #10 (`45277205885`) started after the 64-bucket correction. Fail-closed cutover gate and common-source `prepare` both succeeded; the pinned private runner SHA is `a2f3acd4770696a93f328e3ae2dbe743349722ac`. All five matrix workers completed private sparse clone, Python setup, dependency installation, and live SP-token resolution; all five `Drip refresh partition i/5` steps are now running. Since each step passed the pre-DB storage-map guard before reaching its running state, the earlier 63-entry map error is not recurring.

At the latest check, no new per-worker cursor keys or snapshot count changes were yet visible in read-only Neon queries; this is an in-progress A-wave, not a completion. Wait for all five per-worker summaries before accepting, then reconcile cursor 0..4 and all four database totals.


## Five-worker live Run #10 — 2026-11-24 (verified)

[Run #10 / 45277205885](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45277205885) completed successfully at the Actions level; all five worker jobs and both setup jobs succeeded. All five logs explicitly show the 64-bucket configuration guard passed and the enrichment process ran.

Per-worker results:

| Worker | fetched/ok | changed + snapshots | gone | errors | pending | cursor |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 391 | 3 | 0 | 8,368 | 250,500 |
| 1 | 400 | 400 | 1 | 0 | 9,599 | 244,341 |
| 2 | 400 | 400 | 4 | 0 | 9,596 | 244,357 |
| 3 | 400 | 400 | 2 | 0 | 9,598 | 244,348 |
| 4 | 400 | 400 | 2 | 0 | 9,598 | 244,349 |

Combined: 2,000 social fetches, 1,991 changed profiles/snapshots, 12 gone, 0 errors. Each worker reached its intentional `--fetch-cap 400`, so the script summary says `ABORTED (fetch cap 400 reached)` while the GitHub job concludes success. This is bounded, resumable progress, not a completed full-corpus enrichment.

Independent read-only Neon reconciliation after Run #10:
- Players: `2,925,497` total.
- Snapshots: `246,149` total.
- Orphan snapshots: `0`.
- Per-shard players: shard01 `731,408`; shard02 `731,311`; shard03 `731,429`; shard04 `731,349`.
- Per-shard snapshots: shard01 `61,504`; shard02 `61,533`; shard03 `61,553`; shard04 `61,559`.
- Control DB cursor keys: `census_enrich_cursor_0=250500`, `_1=244341`, `_2=244357`, `_3=244348`, `_4=244349`; legacy cursor remains `242336`.

The count increase since the earlier baseline is also reconciled with independent scheduled jobs: census Run #9 added 22,714 new players across its three successfully published scan partitions (scan 0 rejected six unresolved probes and did not publish partial progress); social sweep Run #9 recorded 631 snapshots across its five workers; enrichment Run #10 recorded 1,991 snapshots. Total snapshot delta = 631 + 1,991 = 2,622, matching `243,527 → 246,149`. No orphan rows were created.

Next: continue the bounded five-worker catch-up from the five stored cursors. Keep the 400-per-worker guard until the backlog is drained; do not mark the corpus fully enriched just because Actions is green.

## Five-worker live Run #11 — 2026-11-24 (verified)

[Task Run #11 / 45310792967](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45310792967) completed with conclusion success. The fail-closed cutover gate and common-source preparation succeeded, and all five drip matrix jobs completed. Each worker cloned the pinned private source SHA a2f3acd4770696a93f328e3ae2dbe743349722ac, derived a live 60-character Bloxd session token and passed mint validation, passed the pre-DB guard confirming exactly 64 buckets (16 per shard) and all four shard configurations, and completed 400 profile fetches with 0 fetch errors.

Per-worker results (cursor values are the persisted end cursors):

| Worker | fetched/ok | changed + snapshots | gone | errors | skipped | pending | cursor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 113 | 9,486 | 253,070 |
| 1 | 400 | 400 | 1 | 0 | 0 | 9,599 | 246,346 |
| 2 | 400 | 400 | 0 | 0 | 0 | 9,600 | 246,357 |
| 3 | 400 | 400 | 1 | 0 | 0 | 9,599 | 246,353 |
| 4 | 400 | 400 | 2 | 0 | 0 | 9,598 | 246,359 |

Combined: 2,000 profile fetches, 2,000 changed profiles/snapshots, 5 gone, 0 fetch errors. All five workers reached the intentional 400-fetch cap, so the script logs say ABORTED (fetch cap 400 reached) despite successful GitHub job conclusions. This is bounded, resumable progress and **not** proof that all profiles are enriched. Worker0's skipped count is retained in the run record; its persisted cursor moved from 250500 to 253070.

Independent read-only Neon reconciliation after Run #11:

| Shard | Players | Snapshots | Orphan snapshots |
|---|---:|---:|---:|
| shard-01 | 731,408 | 62,011 | 0 |
| shard-02 | 731,311 | 62,030 | 0 |
| shard-03 | 731,429 | 62,048 | 0 |
| shard-04 | 731,349 | 62,060 | 0 |
| **Total** | **2,925,497** | **248,149** | **0** |

The five persisted control cursors are census_enrich_cursor_0=253070, _1=246346, _2=246357, _3=246353, and _4=246359; the legacy cursor remains 242336. Snapshot totals reconcile exactly from Run #10's 246,149 to 248,149 (+2,000). Player totals are unchanged. No orphan snapshots were created.

Continue the five-worker catch-up from these saved cursors. Keep the 400-per-worker cap and do not mark full-corpus enrichment complete until unresolved work is demonstrably drained and separately reconciled.

## Full-pass enrichment continuation — 2026-11-24

The one-shot trigger now has a resumable full-pass controller, so catch-up does not require someone to manually push ENRICH_NOW.json after every bounded batch.

- Run #12 (45324488471) was launched from the five persisted cursors after Run #11. Its five workers retain the current conservative limits: one probe worker, 10,000 rows per partition window, 400 social fetches per worker, and 0.7-second spacing.
- .github/workflows/enrich-continuation.yml listens for completion of the enrich workflow. It downloads the completed run logs, parses each active worker's summary and cursor, and updates ENRICH_PROGRESS.json.
- A worker is marked complete after its cursor wraps from its saved high-water mark to a lower ID, proving it reached the end of its remaining ID range. Completed workers are skipped in later runs. The controller dispatches another bounded enrich run for unfinished workers.
- The chain pauses instead of immediately retrying when logs are missing or ambiguous, a worker reports HTTP 429, a fetch error, or an abort other than the intentional 400-fetch cap. The daily schedule remains a safe retry path. Manual force_ids runs are not auto-chained.
- When all five worker cursors have completed their first pass, ENRICH_PROGRESS.json becomes status completed; the gate then skips normal scheduled enrichment workers. A green Actions conclusion alone is never treated as full-pass completion.
- ENRICH_PROGRESS.json starts from the five saved cursors after Run #11 and tracks completed shards, last run, latest worker summaries, and pause reasons.
- Public-runner validation Run #46 / 45325982606 passed all seven jobs against task HEAD a58470252b0eecc84d01c4636a2dff551778d5b0, including every workflow YAML file, both source branch test/PostgreSQL suites, Altare migration/index tests, live token mint validation, four-shard Neon read/grant checks, and production gateway checks.

Read-only profiling found 2,683,506 player rows currently store an empty JSON object in cosmetics (shard counts 670,934 / 670,850 / 670,905 / 670,817). The current A-gate treats an empty cosmetics object as not yet enriched, so this is an upper-bound indication of the work the cursor may encounter, not an exact remaining-fetch count: the probe, cooldown, name-match and other skip rules still filter candidates. Keep the per-runner 400 cap until observed logs justify a change.

## Five-worker live Run #12 — 2026-11-24 (verified)

[Task enrich Run #12 / 45324488471](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45324488471) completed successfully. All five workers passed live SP-token mint validation and the pre-DB storage-map guard (64 buckets, 16 per shard), then fetched 400 profiles each.

| Worker | fetched | changed | snapshots | gone | errors | pending | cursor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 400 | 2 | 0 | 9,598 | 253070 → 255080 |
| 1 | 400 | 400 | 400 | 2 | 0 | 9,598 | 246346 → 248361 |
| 2 | 400 | 400 | 400 | 4 | 0 | 9,596 | 246357 → 248377 |
| 3 | 400 | 400 | 400 | 1 | 0 | 9,599 | 246353 → 248358 |
| 4 | 400 | 400 | 400 | 1 | 0 | 9,599 | 246359 → 248364 |

Combined: 2,000 successful profile fetches, 2,000 changed profiles/snapshots, 10 gone, 0 fetch errors. All five reached the intentional 400-fetch cap, so their summaries say ABORTED (fetch cap 400 reached). This is resumable progress, not full-corpus completion.

Independent post-run read-only reconciliation across all four Neon shards:
- Players: 2,925,497 total (unchanged).
- Snapshots: 250,149 total (up exactly 2,000 from Run #11).
- Orphan snapshots: 0 on all four shards.
- Per-shard players/snapshots: shard-01 731,408 / 62,507; shard-02 731,311 / 62,536; shard-03 731,429 / 62,549; shard-04 731,349 / 62,557.
- Worker cursors persisted as 255080 / 248361 / 248377 / 248358 / 248364; legacy cursor remains 242336.
- Empty cosmetics JSON rows are now 2,681,512 (down from 2,683,506 at Run #11); this is an upper-bound candidate indicator, not an exact remaining-fetch count.

## Continuation controller repair — 2026-11-24

The first controller attempt after Run #12 paused safely with missing-or-ambiguous-summary-0 because the run-log ZIP parsing did not identify the worker logs. No data was rolled back: Run #12 had already saved all five cursors and its database writes were independently reconciled. The controller was rebuilt to query the workflow-run jobs list, map the exact drip (0..4) job IDs, and download each job's plain-text log directly. Progress state was restored with all five verified Run #12 summaries and end cursors; the status is running, with no completed partitions yet.

The rebuilt controller at task HEAD e3c95189a4457e6abfd3303418fb8e907ae20510 passed public validation [Run #49 / 45328454114](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45328454114), all seven jobs including workflow YAML parsing and the source/Altare PostgreSQL integration suites. The direct job-log parser will be live-verified by the next chained run; the chain must pause again on missing summaries, HTTP 429s, fetch errors, or unexpected aborts.
## Five-worker live Run #14 — 2026-11-24

[Enrich continuation Run #14 / 45331636181](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45331636181) completed successfully. The run was launched by the controller after Run #13. All five workers passed live SP mint validation and the 64-bucket/four-shard guard.

| Worker | fetched | changed | snapshots | gone | errors | pending | cursor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 400 | 1 | 0 | 9,599 | 257090 → 259095 |
| 1 | 400 | 400 | 400 | 2 | 0 | 9,598 | 250386 → 252396 |
| 2 | 400 | 400 | 400 | 1 | 0 | 9,599 | 250387 → 252392 |
| 3 | 400 | 400 | 400 | 0 | 0 | 9,600 | 250358 → 252368 |
| 4 | 400 | 400 | 400 | 0 | 0 | 9,600 | 250369 → 252369 |

Combined: 2,000 fetches, 2,000 changed profiles/snapshots, 4 gone, and 0 fetch errors. Each worker reached the intentional 400-fetch cap; this is another bounded batch, not full-pass completion.

Post-run read-only Neon reconciliation across all four shards: 2,925,497 players, 254,149 snapshots, 0 orphan snapshots, and 2,677,526 rows with empty cosmetics JSON. Max player IDs by shard are 3,053,327 / 3,053,343 / 3,053,345 / 3,053,311. Persisted cursors: worker0 259095, worker1 252396, worker2 252392, worker3 252368, worker4 252369 (legacy 242336).

## Continuation trigger matching repair — 2026-11-24

Run #14 was started with workflow_dispatch and run-name 'Enrich continuation'. The controller had been filtered by static workflow name 'enrich', so GitHub did not trigger it again after Run #14. The controller was changed to listen for all workflow_run completions and filter its job by the stable enrich workflow ID 426133266. This avoids depending on run-name. Validation [Run #50 / 45357867951](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45357867951) passed all seven jobs, including every workflow YAML file.

ENRICH_PROGRESS.json was advanced from the verified Run #14 summaries and current Neon cursors. The next bounded enrich run is required to live-test the stable-workflow-ID controller and must not be treated as completion.
## Throughput tuning for next enrichment runs — 2026-11-24

The current in-flight Run #15 still uses the previous 10,000-row probe window. Starting with the next run, `.github/workflows/enrich.yml` uses `--limit 2000` while keeping `--fetch-cap 400`, `--probe-workers 1`, retry cooldowns, and `--sleep 0.7` unchanged. The rationale is that recent worker summaries show essentially no pre-fetch skips and each 10,000-row probe window has about 9,600 fetch candidates; 2,000 rows should still provide well over 400 candidates while cutting unnecessary HEAD probes by 80%. This is a measured tuning hypothesis, not yet accepted. Check the next run's fetched count, cursor delta, 429s, and elapsed time; revert to 10,000 if candidate density falls below the cap or any error pattern appears.
## Full-cycle completion-boundary correction — 2026-11-24

A further audit found 4,974 empty-cosmetics rows with player IDs below the legacy cursor 242336 (1,275 / 1,269 / 1,211 / 1,219 across the four shards). Therefore a worker must **not** be marked complete at its first cursor wrap. `ENRICH_PROGRESS.json` now tracks each worker's `start_cursor=242336` and `wrapped` state; completion is accepted only after the cursor wraps below 242336 and later advances back to or beyond 242336 without an error/429/unexpected abort. The controller was updated accordingly. This prevents missing the low-ID tail.
## Five-worker live Run #15 — 2026-11-24

[Enrich Run #15 / 45358162549](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45358162549) completed successfully across the gate, source preparation, and all five workers. Every worker passed live SP token mint validation and the 64-bucket/four-shard configuration check.

| Worker | fetched | changed | snapshots | gone | errors | pending | cursor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 400 | 0 | 0 | 9,600 | 259095 → 261115 |
| 1 | 400 | 400 | 400 | 4 | 1 | 9,596 | 252396 → 253296 |
| 2 | 400 | 400 | 400 | 2 | 0 | 9,598 | 252392 → 254402 |
| 3 | 400 | 400 | 400 | 0 | 0 | 9,600 | 252368 → 254368 |
| 4 | 400 | 400 | 400 | 2 | 0 | 9,598 | 252369 → 254379 |

Combined: 2,000 fetched, 2,000 changed profiles/snapshots, 8 gone, and one fetch error. Worker 1 hit a Bloxd HTTP 400 throttle during a fetch; its cursor stayed at the first unresolved ID, 253296, so that profile is retried on the next run. The other four workers had zero errors. This is a bounded batch, not full-pass completion.

Four-shard read-only Neon reconciliation after Run #15: 2,925,497 players, 256,149 snapshots, and 0 orphan snapshots. Per-shard player/snapshot totals are 731,408 / 64,009; 731,311 / 64,028; 731,429 / 64,047; and 731,349 / 64,065. The worker cursors are stored in shard-01 meta: 261115 / 253296 / 254402 / 254368 / 254379, with legacy cursor 242336.

### Continuation resilience repair

The first post-run controller delivery was not observed after Run #15, despite the stable workflow ID filter. The controller was hardened in two ways: isolated fetch failures now retry from the unresolved cursor and pause only after the same cursor fails in four consecutive batches; and a five-minute scheduled poll checks for completed, unprocessed enrich runs when GitHub omits a workflow_run delivery. Manual one-off force-ID runs remain excluded from the unattended chain. Public-runner workflow validation passed after the initial controller repair; the follow-up revision is being validated.

## Verified Run #16, source retry fix, and faster probe window — 2026-11-24

[Enrich Run #16 / 45362875074](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45362875074) completed successfully on all five workers using the 2,000-row probe window. The workers reached the unchanged per-worker 400 social-fetch cap in 618–712 seconds; aggregate results were 1,999 updated profiles/snapshots, 7 gone profiles, zero fetch errors, and zero probe HTTP 429s. Worker cursors advanced to 263115 / 256426 / 256407 / 256368 / 256384.

Four-shard read-only reconciliation after Run #16: 2,925,497 players, 258,148 snapshots, and zero orphan snapshots. Per-shard snapshots: 64,508 / 64,525 / 64,550 / 64,565. Per-shard player counts remain 731,408 / 731,311 / 731,429 / 731,349. The full first pass remains in progress: all five cursors are still above the 242336 start boundary and no worker is marked complete.

### Source retry correctness fix

PR [#8](https://github.com/imu31465/bloxd-player-search/pull/8) was independently validated on the public runner and squash-merged to source `runner` at `26bb43760c1344f42cb4238088d3cf0efcfc9108`. A recent per-player `err` journal record previously suppressed the retry for 10 minutes without retaining the player ID in the cursor's unresolved set. The scan could therefore advance past that player before its retry cooldown expired. The merged fix retains recent error IDs as pending until they can be retried. Its focused regression test and all 33 unit tests passed in public-runner validation Run `45364269043`; the merged runner and production validation completed in Run `45364571343`.

### Continuation reliability

The continuation controller now:
- accepts GitHub job-log responses in either ZIP or plain-text form;
- waits/retries when a job log is not immediately available;
- deduplicates workflow-run and scheduled-poll events using the processed run ID;
- handles isolated fetch errors and probe-429 storms with bounded same-cursor retries;
- permits cooldown-deferred rows to remain pending;
- refuses to mark a worker complete until it has wrapped below 242336, returned through the boundary, and has zero errors, probe429s, and pending rows.

Controller implementation at `650c9fb2bd8c34625b510b7c04d4fff08283e597` passed public-runner validation Run `45365950745`. The Run #16 completion was processed by controller job Run `45365691474`, which updated `ENRICH_PROGRESS.json` and dispatched the next run. A five-minute scheduled poll and a push bootstrap are also configured as recovery paths.

### Probe-window optimization

Run #16 confirms that a 2,000-row probe window is substantially larger than the number needed to reach the unchanged 400-fetch cap: each worker left 1,375–1,600 candidates unprobed after hitting the cap. The workflow now reduces the next run's probe window to 1,000 rows, preserving the 400 fetch cap, one probe worker, three 429 cooldown rounds, and 0.7-second inter-fetch delay. This provides a 2.5× candidate buffer at the measured density while halving the HEAD-probe volume compared with 2,000. Run #17 still uses the already-started 2,000-row configuration; verify all five workers on the next run before accepting the 1,000-row setting. Any candidate shortage, probe429, or error pattern requires restoring the previous window or further tuning.

## Verified Run #17 — 2026-11-24

[Enrich Run #17 / 45365831207](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45365831207) completed successfully after source PR #8 merged. The prepare job pinned the merged private source SHA `26bb43760c1344f42cb4238088d3cf0efcfc9108`; gate, prepare, and all five worker jobs succeeded.

| Worker | fetched | changed/snapshots | gone | errors | probe429 | pending | cursor | elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 2 | 0 | 0 | 1,598 | 263115 → 265130 | 686s |
| 1 | 400 | 400 | 1 | 0 | 0 | 1,599 | 256426 → 258431 | 704s |
| 2 | 400 | 400 | 4 | 0 | 0 | 1,596 | 256407 → 258427 | 711s |
| 3 | 400 | 400 | 3 | 0 | 0 | 1,597 | 256368 → 258383 | 714s |
| 4 | 400 | 400 | 3 | 0 | 0 | 1,597 | 256384 → 258399 | 698s |

Aggregate: 2,000 updated profiles/snapshots, 13 gone, zero fetch errors, zero probe429. Four-shard reconciliation after the run: 2,925,497 players, 260,148 snapshots, zero orphan snapshots, and 2,671,561 rows whose cosmetics JSON is still empty (an upper bound, not a count of eligible profile fetches). Per-shard player/snapshot/empty-cosmetics counts are 731,408 / 65,007 / 667,953; 731,311 / 65,026 / 667,864; 731,429 / 65,047 / 667,920; and 731,349 / 65,068 / 667,824. Cursors: 265130 / 258431 / 258427 / 258383 / 258399; legacy cursor remains 242336. All worker cycles remain incomplete.

### Probe-window v2

Run #17 confirms the 2,000-row probe setting still fills the per-worker 400-fetch budget, but leaves 1,596–1,599 rows unprobed after the cap. The next bounded run uses `--limit 1000`, leaving a measured 2.5× margin at the current density while halving serial HEAD probes again. The complete public validation run for the 1,000-row workflow revision is `45366651255` (all seven jobs successful). The 1,000-row setting is accepted only after the next live five-worker batch achieves the intended cap without 429/errors or candidate shortage.

### Failed-run recovery path

Controller revision `5f7f28db0085688cd97b9f1f08d7b75cc06ae62b` adds automatic recovery for a completed unsuccessful enrichment workflow: the next scheduled poll records the failed run, re-dispatches a fresh bounded batch, and pauses only after four consecutive failed workflows. The JSON newline serialization correction is `9a5883a562f043a54cb02edb226ef14cf889eb82`. Public workflow validation for the controller revision passed as Run `45367384896`; a live failed-run recovery has not yet been needed to exercise this branch.

## Verified Enrichment Run #37 — 2026-11-24

[Run #37 / 45408097607](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45408097607) completed successfully after all five workers passed live token validation and the four-shard configuration gate. The run still used the pre-optimization runner SHA `26bb43760c1344f42cb4238088d3cf0efcfc9108` and `--limit 1000`.

| Worker | fetched | snapshots | gone | errors | probe429 | pending | cursor | elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 4 | 0 | 0 | 596 | 297270 → 299290 | 634s |
| 1 | 400 | 400 | 1 | 0 | 0 | 599 | 290631 → 292636 | 613s |
| 2 | 400 | 400 | 3 | 0 | 0 | 597 | 290552 → 292567 | 582s |
| 3 | 400 | 400 | 0 | 0 | 0 | 600 | 290553 → 292558 | 564s |
| 4 | 400 | 400 | 2 | 0 | 0 | 598 | 290554 → 292564 | 626s |

Aggregate: 2,000 profile updates/snapshots, 10 gone, zero fetch errors and zero probe429. The full-cycle scan remains incomplete; all cursors are still above the 242336 start boundary.

Four-shard read-only reconciliation after Run #37:

| Shard | Players | Snapshots | Empty cosmetics | Orphan snapshots |
|---|---:|---:|---:|---:|
| 01 | 732,280 | 73,609 | 660,256 | 0 |
| 02 | 732,164 | 73,619 | 660,153 | 0 |
| 03 | 732,321 | 73,656 | 660,231 | 0 |
| 04 | 732,273 | 73,675 | 660,167 | 0 |
| **Total** | **2,929,038** | **294,559** | **2,640,807** | **0** |

### Remove redundant probes from the dominant empty-cosmetics path

Source PR [#9](https://github.com/imu31465/bloxd-player-search/pull/9) was squash-merged to `runner` at `02c7174de89055c7363d2a143be009e57ac0ff36`. Empty-cosmetics rows are unconditional social-fetch candidates in the enrichment loop, so their HEAD redirect probes never affected the decision. The runner now bypasses those redundant probes and retains A-gate probing only for profiles whose cosmetics are already populated, where the redirect is needed to detect renames.

The regression suite covers empty and populated cosmetics, and the public-runner validation passed 35 unit tests plus the real four-shard PostgreSQL writer integration test in Run [45410431629](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45410431629). The merged `runner` branch was also checked by the follow-up production validation workflow.

The next batch, [Run #38 / 45410345316](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45410345316), pins the merged runner SHA. The task workflow now uses `--limit 600` rather than 1,000 because empty-cosmetics records no longer consume HEAD probes; the 400 social-fetch cap, one probe worker, and 0.7-second inter-fetch delay remain unchanged. Accept this smaller window only after the live batch proves 400 fetches per worker without errors/429 or candidate shortage.

## Verified Enrichment Run #38 — 2026-11-24

[Run #38 / 45410345316](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45410345316) completed successfully on the merged optimized source runner SHA `02c7174de89055c7363d2a143be009e57ac0ff36`. All five worker jobs fetched/changed 400 profiles each and wrote 400 snapshots each. No worker reported a fetch error or probe HTTP 429.

| Worker | fetched | snapshots | gone | errors | probe429 | pending | cursor | elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 600 | 299290 → 301290 | 407s |
| 1 | 400 | 400 | 1 | 0 | 0 | 599 | 292636 → 294646 | 562s |
| 2 | 400 | 400 | 2 | 0 | 0 | 598 | 292567 → 294577 | 544s |
| 3 | 400 | 400 | 0 | 0 | 0 | 600 | 292558 → 294558 | 451s |
| 4 | 400 | 400 | 2 | 0 | 0 | 598 | 292564 → 294579 | 448s |

Aggregate: 2,000 fetched/updated profiles and snapshots, 5 gone, zero errors, zero probe429. Every worker log confirms `probing 0 enriched players (1000 empty-cosmetics rows bypassed)`: all 1,000 rows in each selection window had empty cosmetics and therefore skipped the now-redundant HEAD probes.

**Run #38 still used `--limit 1000`, not 600.** It was dispatched before the `--limit 600` workflow change was pushed. The first live run using 600 is Run #39 / [45412378928](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45412378928). The observed 407–562 second worker durations are already materially lower than the 564–634 seconds in Run #37, before shrinking the window to 600.

Four-shard read-only reconciliation after Run #38:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 732,280 | 74,126 | 659,739 | 3,053,327 | 0 |
| 02 | 732,164 | 74,133 | 659,639 | 3,053,343 | 0 |
| 03 | 732,321 | 74,164 | 659,724 | 3,053,345 | 0 |
| 04 | 732,273 | 74,187 | 659,655 | 3,053,311 | 0 |
| **Total** | **2,929,038** | **296,610** | **2,638,757** | — | **0** |

All five saved cursors remain above the 242336 full-cycle start boundary. The initial full-cursor pass is not complete.

## Verified Enrichment Run #39 — 2026-11-24

[Run #39 / 45412378928](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45412378928) was the first live run using the 600-row selection window. It ran on the optimized source runner SHA `02c7174de89055c7363d2a143be009e57ac0ff36`. All five workers fetched/changed 400 profiles and wrote 400 snapshots each; every worker bypassed all 600 HEAD probes because the selected records had empty cosmetics.

| Worker | fetched | snapshots | gone | errors | probe429 | pending | cursor | elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 199 | 301290 → 303295 | 561s |
| 1 | 400 | 400 | 0 | 0 | 0 | 200 | 294646 → 296646 | 542s |
| 2 | 400 | 400 | 4 | 0 | 0 | 196 | 294577 → 296597 | 432s |
| 3 | 400 | 400 | 0 | 0 | 0 | 200 | 294558 → 296563 | 443s |
| 4 | 400 | 400 | 2 | 0 | 0 | 198 | 294579 → 296589 | 481s |

Aggregate: 2,000 fetches/snapshots, 7 gone, zero fetch errors and zero probe429. The five runtimes were 432–561 seconds. This validates the 600-row window at current candidate density; keep the 400-fetch cap and 0.7-second spacing.

Four-shard read-only reconciliation, isolating snapshots written during Run #39:

| Shard | Players | Snapshots written in Run #39 | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 732,280 | 502 | 659,164 | 3,053,327 | 0 |
| 02 | 732,164 | 497 | 659,061 | 3,053,343 | 0 |
| 03 | 732,321 | 498 | 659,144 | 3,053,345 | 0 |
| 04 | 732,273 | 503 | 659,081 | 3,053,311 | 0 |
| **Total** | **2,929,038** | **2,000** | **2,636,450** | — | **0** |

The five saved cursors are 303295 / 296646 / 296597 / 296563 / 296589. They remain above the initial 242336 cycle boundary; full catch-up is still in progress.

### Controller write-race recovery

The controller successfully parsed Run #39 but its first progress push was rejected because another independent validation-workflow commit reached task-repository `main` at the same time. The bounded enrich run itself succeeded. The controller now fetches `origin/main`, rebases its progress-only commit, and retries a non-fast-forward push up to five times. Its push-triggered recovery run succeeded, persisted Run #39, and dispatched Run #40. The shared writer concurrency group remains unchanged.

## Census unresolved-probe retry fix — 2026-11-24

Scheduled census Run #10 / [45385928930](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45385928930) failed closed because two workers ended with 11 and 4 unresolved HEAD probes. The other two shard writers had written receipts, but the finalizer did not run. Crucially, the persisted `census_frontier_cursor` remained at 3,013,345, so the next census plan will retry the same range instead of skipping the incomplete shards.

Source PR [#10](https://github.com/imu31465/bloxd-player-search/pull/10) merged to `runner` at `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Census runs now make a second pass over all unresolved IDs (including IDs below the moving-horizon tail) while preserving the horizon recheck. The append-only progress journal is summarized by each ID's latest result: a recovered error is accepted, but any ID still ending in `err`, missing coverage, or out-of-range data continues to block shard receipts. Public validation Run [45414008055](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45414008055) passed 39 unit tests, the real four-shard PostgreSQL writer integration test, the merged main/runner checks, Altare integration tests, health/login checks, and workflow YAML validation.

The first enrichment run on the PR #10 runner, [Run #40 / 45414746981](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45414746981), is active. The next scheduled census will be the live test of the retry fix on the retained frontier range.

## Verified Enrichment Run #40 — 2026-11-24

[Run #40 / 45414746981](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45414746981) completed successfully on the exact merged source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755` (PR #10 census retry fix). All five workers fetched/changed 400 profiles and wrote 400 snapshots each; every worker bypassed all 600 HEAD probes because all selected rows had empty cosmetics.

| Worker | fetched | snapshots | gone | errors | probe429 | pending | cursor | elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 2 | 0 | 0 | 198 | 303295 → 305310 | 556s |
| 1 | 400 | 400 | 2 | 0 | 0 | 198 | 296646 → 298656 | 444s |
| 2 | 400 | 400 | 4 | 0 | 0 | 196 | 296597 → 298617 | 510s |
| 3 | 400 | 400 | 1 | 0 | 0 | 199 | 296563 → 298568 | 583s |
| 4 | 400 | 400 | 2 | 0 | 0 | 198 | 296589 → 298599 | 550s |

Aggregate: 2,000 profile updates/snapshots, 11 gone, zero fetch errors, zero probe429, and zero HEAD probes. Worker times were 444–583 seconds. The 600-row window continues to provide more than the 400-profile fetch budget without any redundant probes.

Four-shard read-only reconciliation:

| Shard | Players | New snapshots in Run #40 | Total snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|---:|
| 01 | 732,280 | 502 | 75,087 | 658,783 | 3,053,327 | 0 |
| 02 | 732,164 | 504 | 75,093 | 658,680 | 3,053,343 | 0 |
| 03 | 732,321 | 496 | 75,117 | 658,772 | 3,053,345 | 0 |
| 04 | 732,273 | 498 | 75,137 | 658,707 | 3,053,311 | 0 |
| **Total** | **2,929,038** | **2,000** | **300,434** | **2,634,942** | — | **0** |

Saved cursors: 305310 / 298656 / 298617 / 298568 / 298599. All five still need to pass the current maximum ID, wrap below the initial 242336 cursor, and advance back through that boundary. The full initial pass remains incomplete.

The notify-controller job succeeded and automatically dispatched [Run #41 / 45416901099](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45416901099), which is now active. The controller progress commit uses fetch/rebase/retry to avoid losing progress when another task-repository commit lands concurrently.

## Five-worker live Run #48 — 2026-11-24

[Enrich continuation Run #48 / 45431879918](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45431879918) completed all five worker jobs. Run #48 did **not** complete all 400 fetches on four workers: Bloxd began returning consecutive HTTP 502 responses, followed by a failed periodic session re-mint. Those workers correctly retained the first unresolved profile ID in their cursor.

| Worker | fetched | changed | snapshots | gone | errors | pending | cursor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 400 | 3 | 0 | 197 | 319335 → 321350 |
| 1 | 381 | 381 | 381 | 0 | 8 | 219 | 312726 → 314631 |
| 2 | 377 | 377 | 377 | 1 | 6 | 222 | 310148 → 312042 |
| 3 | 372 | 372 | 372 | 2 | 8 | 226 | 312593 → 314468 |
| 4 | 375 | 375 | 375 | 0 | 7 | 225 | 312654 → 314529 |

Combined: 1,905 successful profile fetches/snapshots, 6 gone, and 29 failed profile requests. The failure logs show sustained Bloxd HTTP 502 responses shortly before the periodic token re-mint was rejected. The cursors remain at each worker's earliest unresolved ID; they must be retried rather than skipped.

Four-shard read-only Neon reconciliation after Run #48: 2,929,038 players, 315,841 snapshots, 0 orphan snapshots, and 2,619,552 empty-cosmetics rows. Per-shard player/snapshot totals are 732,280 / 78,935; 732,164 / 78,947; 732,321 / 78,970; and 732,273 / 78,989. Maximum player IDs remain 3,053,327 / 3,053,343 / 3,053,345 / 3,053,311.

### Recoverable re-mint handling

The previous controller paused on the first "re-mint unavailable after retries" outcome and stopped parsing later worker summaries after the first failed worker. The controller now parses all five jobs, accepts this specific error-plus-retained-cursor case as recoverable, and continues from the earliest unresolved ID. Repeated failure at the same unresolved cursor still pauses after four consecutive batches. Run #49 must validate the new branch. The full-pass cycle boundary remains 242336; no worker has completed its wrap.

## Verified enrichment Run #49 — 2026-11-24

[Run #49 / 45446125712](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45446125712) completed all five workers on source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755` (PR #10). Each worker selected 600 empty-cosmetics rows, skipped all HEAD probes, and completed 400 profile fetches.

| Worker | fetched | snapshots | gone | errors | probe429 | pending | cursor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 199 | 321350 → 323360 |
| 1 | 400 | 400 | 1 | 0 | 0 | 199 | 314631 → 316636 |
| 2 | 400 | 400 | 0 | 0 | 0 | 200 | 312042 → 314042 |
| 3 | 400 | 400 | 0 | 1 | 0 | 200 | 314468 → 314733 |
| 4 | 400 | 400 | 5 | 0 | 0 | 195 | 314529 → 316554 |

Combined: 2,000 successful fetches/snapshots, 7 gone, one fetch error (HTTP 502). The failed worker3 ID is retained at cursor 314733; controller retry_count is 1. No cursor was moved past the unresolved ID.

Four-shard read-only reconciliation after Run #49:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 732,280 | 79,435 | 654,439 | 3,053,327 | 0 |
| 02 | 732,164 | 79,444 | 654,337 | 3,053,343 | 0 |
| 03 | 732,321 | 79,473 | 654,418 | 3,053,345 | 0 |
| 04 | 732,273 | 79,489 | 654,361 | 3,053,311 | 0 |
| **Total** | **2,929,038** | **317,841** | **2,617,555** | — | **0** |

The persisted worker cursors are 323360 / 316636 / 314042 / 314733 / 316554; the legacy cursor remains 242336. The full five-worker cycle is still in progress; none has wrapped.

## Census replay Run #11 — 2026-11-24

Census Run #10 / 45385928930 failed closed on 11 and 4 unresolved probe IDs in two shards, leaving `census_frontier_cursor=3013345` unchanged. After source PR #10 (merged runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`) added the unresolved-ID second pass, one targeted manual replay was dispatched as [Run #11 / 45448123052](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45448123052). It processes the same retained frontier range; no manual cursor advance was made. All four scan receipts and the finalizer must pass before the frontier is accepted. Census and enrichment share `player-search-writers`; the enrichment controller waits for census completion.

## Census Run #11 — resolved previously failed probes — 2026-11-24

[Census Run #11 / 45448123052](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45448123052) successfully replayed the exact range left unfinalized by Run #10, using merged source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755` (PR #10). All four scan jobs completed with round 1 plus the unresolved-ID retry pass in round 2, all four shard receipts were published, and the finalizer succeeded.

| Scan shard | Range | Round 1 accounts | Retry-round accounts | Final accounts | Newly added |
|---|---:|---:|---:|---:|---:|
| 0 | 3,013,346–3,023,345 | 9,377 | 7 | 9,384 | 8,153 |
| 1 | 3,023,346–3,033,345 | 8,133 | 1 | 8,134 | 2,923 |
| 2 | 3,033,346–3,043,345 | 9,631 | 6 | 9,637 | 86 |
| 3 | 3,043,346–3,053,345 | 9,474 | 0 | 9,474 | 3 |
| **Total** | **40,000 IDs** | **36,615** | **14** | **36,629** | **11,165** |

The second pass recovered all 14 IDs that had remained unresolved in Run #10's two failed shards, plus 6 additional errors encountered in the replay (all were resolved by the second pass). No unresolved IDs remained, so all four receipts were accepted. The frontier advanced from 3,013,345 to 3,051,345, retaining the configured 2,000-ID overlap. The next hourly census continues from that saved frontier; no cursor was advanced manually.

Four-shard read-only database reconciliation after finalization:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 735,077 | 79,435 | 657,236 | 3,053,327 | 0 |
| 02 | 734,929 | 79,444 | 657,102 | 3,053,343 | 0 |
| 03 | 735,110 | 79,473 | 657,207 | 3,053,345 | 0 |
| 04 | 735,087 | 79,489 | 657,175 | 3,053,311 | 0 |
| **Total** | **2,940,203** | **317,841** | **2,628,720** | — | **0** |

The one-time replay dispatcher was removed immediately after it launched Run #11. The recurring controller still monitors the normal hourly census/sweep schedule and resumes the enrichment chain only when no writer is active and the next reserved writer slot is sufficiently far away.

## Enrichment Run #50 — pending-ID retry and four-shard reconciliation — 2026-11-24

[Enrich Run #50 / 45449871495](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45449871495) completed all five workers on source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Worker | fetched | changed | snapshots | gone | errors | skipped | pending | cursor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 400 | 2 | 0 | 0 | 198 | 323360 → 325370 |
| 1 | 400 | 400 | 400 | 2 | 0 | 0 | 198 | 316636 → 318646 |
| 2 | 400 | 400 | 400 | 0 | 0 | 0 | 200 | 314042 → 316042 |
| 3 | 258 | 253 | 253 | 0 | 0 | 342 | 0 | 314733 → 317729 |
| 4 | 400 | 400 | 400 | 3 | 0 | 0 | 197 | 316554 → 318569 |
| **Total** | **1,858** | **1,853** | **1,853** | **7** | **0** | **342** | **793** | — |

Worker3 successfully retried the HTTP 502 failure retained from Run #49. It fetched 258 candidates, wrote 253 changed profiles/snapshots, skipped 342 already-protected candidates, and ended with no pending IDs or errors. The other four workers each reached the 400-fetch budget and preserved remaining candidates in their cursors. HTTP probe429 and fetch errors were zero across the run.

Four-shard read-only reconciliation after Run #50:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 735,077 | 79,897 | 656,777 | 3,053,327 | 0 |
| 02 | 734,929 | 79,907 | 656,639 | 3,053,343 | 0 |
| 03 | 735,110 | 79,936 | 656,745 | 3,053,345 | 0 |
| 04 | 735,087 | 79,954 | 656,711 | 3,053,311 | 0 |
| **Total** | **2,940,203** | **319,694** | **2,626,872** | — | **0** |

Persisted worker cursors are 325370 / 318646 / 316042 / 317729 / 318569. Worker3's prior retry state was cleared after its successful retry. All five full-cycle flags remain false because every worker is still above the original 242336 boundary. The continuation controller woke after this run, but its writer guard correctly deferred dispatch because the next hourly census slot was imminent; the five-minute scheduled controller remains responsible for resuming in the next safe window.


## Enrichment Runs #51–54 — 2026-11-24 to 2026-11-25

The four continuation batches after Run #50 were verified from the five worker logs and the persisted controller state:

| Run | GitHub run | fetched | changed / snapshots | gone | errors | probe429 | pending |
|---|---:|---:|---:|---:|---:|---:|---:|
| 51 | [45479479626](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45479479626) | 2,000 | 2,000 | 6 | 0 | 0 | 994 |
| 52 | [45510143795](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45510143795) | 2,000 | 2,000 | 6 | 0 | 0 | 994 |
| 53 | [45556684858](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45556684858) | 2,000 | 2,000 | 10 | 0 | 0 | 990 |
| 54 | [45567479474](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45567479474) | 2,000 | 2,000 | 4 | 0 | 0 | 996 |
| **Total** | — | **8,000** | **8,000** | **26** | **0** | **0** | **3,974** |

All four runs used private runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`, five modulo partitions, `--limit 600`, `--fetch-cap 400`, one HEAD probe worker, and 0.7-second spacing between social-profile fetches. Each worker reached its intended 400-fetch cap; remaining rows were retained in the cursor. None of these runs reported a fetch error or probe429.

Four-shard read-only reconciliation after Run #54:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 750,532 | 81,927 | 670,232 | 3,129,345 | 0 |
| 02 | 750,201 | 81,935 | 669,915 | 3,129,311 | 0 |
| 03 | 750,469 | 81,967 | 670,112 | 3,129,327 | 0 |
| 04 | 750,553 | 81,992 | 670,179 | 3,129,343 | 0 |
| **Total** | **3,001,755** | **327,821** | **2,680,438** | — | **0** |

Persisted worker cursors after Run #54 are 333405 / 326666 / 324082 / 325763 / 326604. All five full-cycle flags remain false; the workers have not yet reached the maximum player ID, wrapped, and returned through the original 242336 boundary. These runs are successful bounded batches, not proof that the full enrichment pass is complete.

### Continuation controller stall repair — 2026-11-25

The controller had safely deferred after Run #53 because the next reserved census/sweep slot was imminent. The five-minute scheduled fallback was not delivered for several hours, leaving the chain idle. Controller commit [31f15be](https://github.com/imu31465/bloxd-player-search-tasks/commit/31f15be761528282192c4fef90e75c4a9ea416e6) changes the guard from a one-shot check into a bounded poll: it checks active census/sweep/enrichment writers every minute and waits up to 25 minutes for a safe window; the controller job timeout is 65 minutes. Run #54 was successfully launched through the repaired wake-up path, and its post-run controller has parsed and committed Run #54 before entering the new wait step.

The controller change passed the exact-head public validation run [45567884623](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45567884623): all seven jobs succeeded, including workflow-YAML validation, token verification, production gateway/login checks, source-writer tests, Altare migration tests, and four-shard index checks.


## Enrichment Runs #55–65 — 2026-11-25

Runs #55–65 were independently checked against all five exact worker job logs. Every worker used private source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`, validated the 64-bucket storage map (16 buckets per shard), fetched and changed exactly 400 profiles, wrote 400 snapshots, and stopped only at the intended `fetch cap 400 reached`. No worker log reported a fetch error or probe429.

| Run | GitHub run | fetched / changed / snapshots | gone | errors | probe429 | pending | Cursor ends (workers 0 / 1 / 2 / 3 / 4) |
|---|---:|---:|---:|---:|---:|---:|---|
| 55 | [45570929143](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45570929143) | 2,000 / 2,000 / 2,000 | 8 | 0 | 0 | 992 | 335410 / 328676 / 326092 / 327783 / 328604 |
| 56 | [45574359438](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45574359438) | 2,000 / 2,000 / 2,000 | 9 | 0 | 0 | 991 | 337415 / 330686 / 328097 / 329803 / 330609 |
| 57 | [45575994363](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45575994363) | 2,000 / 2,000 / 2,000 | 7 | 0 | 0 | 993 | 339425 / 332696 / 330107 / 331808 / 332619 |
| 58 | [45579430531](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45579430531) | 2,000 / 2,000 / 2,000 | 4 | 0 | 0 | 996 | 341450 / 334696 / 332112 / 333823 / 334619 |
| 59 | [45583358147](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45583358147) | 2,000 / 2,000 / 2,000 | 5 | 0 | 0 | 995 | 343460 / 336701 / 334117 / 335838 / 336619 |
| 60 | [45585158575](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45585158575) | 2,000 / 2,000 / 2,000 | 8 | 0 | 0 | 992 | 345465 / 338716 / 336122 / 337838 / 338634 |
| 61 | [45588763298](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45588763298) | 2,000 / 2,000 / 2,000 | 5 | 0 | 0 | 995 | 347475 / 340736 / 338122 / 339853 / 340659 |
| 62 | [45592832620](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45592832620) | 2,000 / 2,000 / 2,000 | 2 | 0 | 0 | 998 | 349485 / 342736 / 340137 / 341863 / 342669 |
| 63 | [45594578315](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45594578315) | 2,000 / 2,000 / 2,000 | 7 | 0 | 0 | 993 | 351490 / 344746 / 342137 / 343888 / 344669 |
| 64 | [45594723163](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45594723163) | 2,000 / 2,000 / 2,000 | 4 | 0 | 0 | 996 | 353495 / 346756 / 344147 / 345888 / 346679 |
| 65 | [45598328252](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45598328252) | 2,000 / 2,000 / 2,000 | 9 | 0 | 0 | 991 | 355510 / 348756 / 346157 / 347918 / 348679 |
| **Total** | — | **22,000 / 22,000 / 22,000** | **68** | **0** | **0** | **10,932** | — |

The five persisted `census_enrich_cursor_0..4` meta keys on shard-01 were read directly after Run #65 and match its worker logs: **355510 / 348756 / 346157 / 347918 / 348679**. The original full-cycle boundary remains 242336; none of the five workers has yet passed the current maximum player ID, wrapped below that boundary, and advanced back through it. All five full-cycle flags remain incomplete. These successful bounded runs are not full-cycle completion.

Four-shard read-only reconciliation after Run #65:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 750,532 | 87,427 | 664,743 | 3,129,345 | 0 |
| 02 | 750,201 | 87,425 | 664,442 | 3,129,311 | 0 |
| 03 | 750,469 | 87,474 | 664,612 | 3,129,327 | 0 |
| 04 | 750,553 | 87,495 | 664,696 | 3,129,343 | 0 |
| **Total** | **3,001,755** | **349,821** | **2,658,493** | — | **0** |

All four shards have zero orphan snapshots. The enrichment workflow remains at `--limit 600 --fetch-cap 400 --probe-workers 1 --sleep 0.7`; the shared `player-search-writers` concurrency group and reserved census/sweep writer slots are unchanged. Run #65's notify-controller wake is queued behind the existing serialized continuation controller; no writer was active at the reconciliation check. The controller remains responsible for recording Run #65 in `ENRICH_PROGRESS.json` and advancing the chain; its worker-cycle flags must remain false until the full cursor-cycle conditions are met.


## Enrichment Runs #66–96 — 2026-11-25 UTC / 2026-11-26 JST (independently verified)

Runs #66–96 were checked against the individual GitHub Actions worker logs. Thirty runs completed successfully; Run #80's five worker jobs succeeded but its old one-shot `notify-controller` step failed on GitHub API HTTP 502. The run is recorded separately below and is excluded from successful-run totals. The current notifier retries five times and falls back to the `workflow_run` trigger and five-minute controller poll, so this historical single-attempt failure mode is now covered.

| Run | GitHub Actions run | Result | Fetched | Changed | Gone | Fetch errors | Probe 429 | Worker cursors after run (0 / 1 / 2 / 3 / 4) |
|---:|---:|---|---:|---:|---:|---:|---:|---|
| 66 | [45602386524](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45602386524) | success | 2,000 | 2,000 | 2 | 0 | 0 | 357510 / 350761 / 348157 / 349933 / 350689 |
| 67 | [45604150161](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45604150161) | success | 2,000 | 2,000 | 6 | 0 | 0 | 359510 / 352766 / 350167 / 351953 / 352704 |
| 68 | [45607739856](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45607739856) | success | 2,000 | 2,000 | 6 | 0 | 0 | 361515 / 354771 / 352172 / 353963 / 354709 |
| 69 | [45611656869](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45611656869) | success | 2,000 | 2,000 | 7 | 0 | 0 | 363530 / 356781 / 354172 / 355968 / 356714 |
| 70 | [45613396710](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45613396710) | success | 2,000 | 2,000 | 3 | 0 | 0 | 365530 / 358791 / 356177 / 357973 / 358719 |
| 71 | [45617148568](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45617148568) | success | 2,000 | 2,000 | 1 | 0 | 0 | 367530 / 360796 / 358177 / 359973 / 360719 |
| 72 | [45621459174](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45621459174) | success | 2,000 | 2,000 | 9 | 0 | 0 | 369535 / 362796 / 360202 / 361973 / 362734 |
| 73 | [45623407205](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45623407205) | success | 2,000 | 2,000 | 5 | 1 | 0 | 371535 / 364361 / 362202 / 363988 / 364739 |
| 74 | [45627244889](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45627244889) | success | 2,000 | 1,999 | 6 | 0 | 0 | 373535 / 366806 / 364207 / 365998 / 366744 |
| 75 | [45631726533](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45631726533) | success | 2,000 | 2,000 | 2 | 0 | 0 | 375540 / 368806 / 366207 / 368003 / 368744 |
| 76 | [45633734782](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45633734782) | success | 2,000 | 2,000 | 4 | 1 | 0 | 377545 / 370811 / 366432 / 370003 / 370749 |
| 77 | [45637999247](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45637999247) | success | 1,849 | 1,844 | 4 | 0 | 0 | 379550 / 372811 / 369428 / 372018 / 372759 |
| 78 | [45642708751](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45642708751) | success | 2,000 | 2,000 | 7 | 0 | 0 | 381555 / 374811 / 371452 / 374023 / 374764 |
| 79 | [45645108715](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45645108715) | success | 2,000 | 2,000 | 4 | 0 | 0 | 383565 / 376811 / 373457 / 376028 / 376764 |
| 80 | [45648805573](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45648805573) | **workflow failed after workers** | 2,000 | 2,000 | 4 | 0 | 0 | No cursor advancement recorded by the controller |
| 81 | [45651910011](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45651910011) | success | 2,000 | 2,000 | 4 | 0 | 0 | 387575 / 380811 / 377467 / 380048 / 380769 |
| 82 | [45653707101](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45653707101) | success, partial fetch due re-mint throttling | 1,398 | 1,398 | 6 | 43 | 0 | 388700 / 382036 / 378842 / 381668 / 382449 |
| 83 | [45657730204](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45657730204) | success | 2,000 | 2,000 | 6 | 0 | 0 | 390700 / 384046 / 380852 / 383678 / 384454 |
| 84 | [45668509722](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45668509722) | success | 2,000 | 2,000 | 5 | 0 | 0 | 392705 / 386046 / 382852 / 385698 / 386454 |
| 85 | [45672938848](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45672938848) | success | 2,000 | 2,000 | 9 | 0 | 0 | 394720 / 388061 / 384862 / 387703 / 388454 |
| 86 | [45674883267](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45674883267) | success | 2,000 | 2,000 | 7 | 0 | 0 | 396730 / 390066 / 386867 / 389713 / 390464 |
| 87 | [45678712271](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45678712271) | success | 2,000 | 2,000 | 4 | 0 | 0 | 398735 / 392066 / 388872 / 391713 / 392474 |
| 88 | [45683073747](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45683073747) | success | 2,000 | 2,000 | 8 | 0 | 0 | 400740 / 394076 / 390882 / 393733 / 394479 |
| 89 | [45684957441](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45684957441) | success | 2,000 | 2,000 | 9 | 0 | 0 | 402750 / 396091 / 392892 / 395738 / 396494 |
| 90 | [45688658903](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45688658903) | success | 2,000 | 2,000 | 9 | 0 | 0 | 404760 / 398111 / 394902 / 397738 / 398509 |
| 91 | [45692888008](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45692888008) | success | 2,000 | 2,000 | 3 | 0 | 0 | 406760 / 400111 / 396907 / 399743 / 400514 |
| 92 | [45694764797](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45694764797) | success | 2,000 | 2,000 | 6 | 0 | 0 | 408765 / 402116 / 398912 / 401743 / 402534 |
| 93 | [45698306511](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45698306511) | success | 2,000 | 2,000 | 9 | 0 | 0 | 410785 / 404136 / 400917 / 403748 / 404544 |
| 94 | [45702303606](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45702303606) | success | 2,000 | 2,000 | 5 | 0 | 0 | 412785 / 406136 / 402917 / 405768 / 406549 |
| 95 | [45704070188](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45704070188) | success | 2,000 | 2,000 | 5 | 0 | 0 | 414795 / 408141 / 404927 / 407768 / 408549 |
| 96 | [45707474147](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45707474147) | success | 2,000 | 2,000 | 8 | 0 | 0 | 416800 / 410156 / 406942 / 409768 / 410554 |
| **Successful-run totals (30 runs)** | — | — | **59,247** | **59,241** | **169** | **45** | **0** | — |

The 45 fetch errors were confined to Runs #73 (1), #76 (1), and #82 (43). Run #82's worker logs explicitly classify the abort as re-mint unavailable after retries (`BloxdThrottled`) and retain the unprocessed candidates for later passes. Runs #83–96 all completed with zero fetch errors and zero probe 429s. This establishes healthy later batches, but does not by itself prove every earlier failed profile ID was eventually refreshed; the final per-ID retry reconciliation is still required.

Four-shard read-only reconciliation after Run #96 (queries completed after all five worker jobs reported success):

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 757,800 | 102,761 | 656,727 | 3,167,311 | 0 |
| 02 | 757,447 | 102,763 | 656,395 | 3,167,327 | 0 |
| 03 | 757,756 | 102,799 | 656,633 | 3,167,343 | 0 |
| 04 | 757,805 | 102,824 | 656,684 | 3,167,345 | 0 |
| **Total** | **3,030,808** | **411,147** | **2,626,439** | — | **0** |

The directly observed shard-01 cursor values after Run #96 are **416800 / 410156 / 406942 / 409768 / 410554**. Original cycle boundary remains 242336. None of the workers has yet reached the current maximum ID near 3.17 million, wrapped below the boundary, and advanced back through it; all five full-cycle flags must remain incomplete. Run #96 is independently verified from its five worker logs, but at the moment this section was written the continuation controller had not yet caught it up in `ENRICH_PROGRESS.json`: controller run [45708894579](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45708894579) was waiting for the next safe census/sweep writer window. Do not manually dispatch a writer or alter the reserved schedule while that serialized controller is active.


### Per-ID retry audit after Run #96

A read-only audit of the shared control-shard `meta` journal found 84 `bloxd_fetch_<id>` entries whose current value ends in `:err`. This is **not** an unresolved-enrichment count by itself: the same journal is shared by the web app's live-profile refresh and the batch runner, and the batch runner does not replace an old `:err` value with `:ok` on a later successful batch fetch.

All 84 journal IDs were cross-checked against the four player and snapshot databases. Seventy-seven have both a player update timestamp and a latest snapshot later than the journaled error timestamp, providing evidence of a subsequent profile refresh. Seven have no later player update or snapshot evidence. All seven IDs are below the original cursor boundary **242336**, so they fall in the low-ID portion that the required wraparound must revisit. Four have empty cosmetics and remain unconditional fetch candidates. The other three have populated cosmetics; adjudicate them using the wraparound HEAD/name probe and latest profile evidence rather than assuming an old `:err` marker alone proves they still need a forced fetch. Do not infer full completion from forward cursor progress or the zero-error Runs #83–97, and do not expose the player IDs publicly.


### Forward-scan workload measured after Run #96

A read-only count using the five actual cursor predicates (`id >= cursor AND id % 5 = worker`) across all four shards found **2,620,803 remaining rows** in the current forward scan: worker0 523,101; worker1 524,276; worker2 524,796; worker3 524,127; worker4 524,503. Every row in these five ranges currently has empty cosmetics, so each remains an unconditional profile-fetch candidate. This is the current forward-scan remainder only; the low-ID wraparound range and explicit retry verification remain additional completion conditions.


## Enrichment Run #97 — 2026-11-25 UTC / 2026-11-26 JST

[Run #97 / 45711497601](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45711497601) completed successfully on the pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Gate, prepare, all five worker jobs, and the notify-controller job succeeded. Every worker fetched and changed exactly 400 profiles; all five jobs stopped only at the intended fetch-cap boundary.

| Worker | Fetched | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 199 | 416800 → 418805 |
| 1 | 400 | 400 | 1 | 0 | 0 | 199 | 410156 → 412161 |
| 2 | 400 | 400 | 1 | 0 | 0 | 199 | 406942 → 408947 |
| 3 | 400 | 400 | 2 | 0 | 0 | 198 | 409768 → 411788 |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 410554 → 412569 |
| **Total** | **2,000** | **2,000** | **5** | **0** | **0** | **995** | — |

Four-shard read-only reconciliation after Run #97:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 757,800 | 103,267 | 656,224 | 3,167,311 | 0 |
| 02 | 757,447 | 103,269 | 655,891 | 3,167,327 | 0 |
| 03 | 757,756 | 103,307 | 656,126 | 3,167,343 | 0 |
| 04 | 757,805 | 103,325 | 656,184 | 3,167,345 | 0 |
| **Total** | **3,030,808** | **413,168** | **2,624,425** | — | **0** |

The five persisted shard-01 cursors were read directly after the batch and match its worker logs: **418805 / 412161 / 408947 / 411788 / 412569**. All five full-cycle flags remain incomplete; the original boundary is 242336 and the current max player ID is 3,167,345.

The current forward scan still contains **2,618,798 rows**, all with empty cosmetics, split by worker as 522,700 / 523,875 / 524,395 / 523,725 / 524,103. These remain candidate profile fetches; wraparound and the seven low-boundary retry IDs are still separate acceptance conditions.

Across successful Runs #66–97 (31 runs; Run #80's notification-only workflow failure is excluded), the independently verified aggregate is **61,247 fetched, 61,241 changed, 174 gone, 45 fetch errors, and zero probe429**. The 45 errors occurred in Runs #73, #76, and #82; Runs #83–97 all completed with zero fetch errors and zero probe429. The seven low-boundary IDs identified by the previous journal audit still require explicit wraparound/retry reconciliation.


## Continuation controller safe-window calibration — 2026-11-25

The continuation controller was recalibrated in commit [f3090deae3e703776bf1c1f107aadd2d3bbef160](https://github.com/imu31465/bloxd-player-search-tasks/commit/f3090deae3e703776bf1c1f107aadd2d3bbef160). Both the pre-dispatch selection and the wait-loop now use a **15-minute minimum buffer** before the reserved census/sweep slots. Enrichment Run #82 took 12m55s end-to-end including setup and retry overhead; the new guard retains just over two minutes before a reserved writer slot while avoiding some unnecessary idle time. The shared `player-search-writers` concurrency group, `cancel-in-progress: false`, and hourly UTC :13 / :47 reservations are unchanged.

Exact-head validation [Run #92 / 45711962515](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45711962515) passed all seven jobs: workflow YAML, current Bloxd session token, production gateway/login, source main writer tests, source runner writer tests, Altare migration tests, and four-shard secret/read access. Controller dispatch run [#134 / 45712986377](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45712986377) then completed successfully and automatically started Enrichment Run #98. The controller remains the only continuation dispatcher; do not manually overlap or bypass its writer guard.


## Enrichment Run #98 — 2026-11-25 UTC / 2026-11-26 JST

[Run #98 / 45713078191](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45713078191) completed successfully on pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Gate, prepare, all five worker jobs, and notify-controller succeeded. Every worker fetched and changed exactly 400 profiles, stopping only at the expected fetch-cap boundary.

| Worker | Fetched | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 199 | 418805 → 420810 |
| 1 | 400 | 400 | 0 | 0 | 0 | 200 | 412161 → 414161 |
| 2 | 400 | 400 | 2 | 0 | 0 | 198 | 408947 → 410957 |
| 3 | 400 | 400 | 2 | 0 | 0 | 198 | 411788 → 413798 |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 412569 → 414569 |
| **Total** | **2,000** | **2,000** | **5** | **0** | **0** | **995** | — |

Four-shard read-only reconciliation after Run #98:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 757,800 | 103,769 | 655,723 | 3,167,311 | 0 |
| 02 | 757,447 | 103,770 | 655,390 | 3,167,327 | 0 |
| 03 | 757,756 | 103,803 | 655,631 | 3,167,343 | 0 |
| 04 | 757,805 | 103,826 | 655,686 | 3,167,345 | 0 |
| **Total** | **3,030,808** | **415,168** | **2,622,430** | — | **0** |

The five persisted shard-01 cursors were read directly after the batch and match its worker logs: **420810 / 414161 / 410957 / 413798 / 414569**. All five full-cycle flags remain incomplete; the original boundary is 242336 and the current maximum player ID remains 3,167,345.

The current forward scan contains **2,616,793 rows**, all with empty cosmetics, split by worker as 522,299 / 523,475 / 523,993 / 523,323 / 523,703. Wraparound and the seven low-boundary journal cases remain separate acceptance conditions.

Across successful Runs #66–98 (32 runs; Run #80's notification-only workflow failure is excluded), the independently verified aggregate is **63,247 fetched, 63,241 changed, 179 gone, 45 fetch errors, and zero probe429**. The 45 errors occurred in Runs #73, #76, and #82; Runs #83–98 all completed with zero fetch errors and zero probe429.


## Verified Enrichment Run #98 and storage headroom — 2026-11-25 UTC / 2026-11-26 JST

Enrichment Run #98 ([45713078191](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45713078191)) completed successfully on pinned private source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Gate, prepare, all five worker jobs, and notify-controller succeeded. Each worker fetched, changed, and wrote exactly 400 snapshots; all stopped only at the expected fetch-cap boundary.

| Worker | Fetched / changed / snapshots | Gone | Fetch errors | Probe 429 | Pending | Cursor start → end | Elapsed |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 / 400 / 400 | 1 | 0 | 0 | 199 | 418805 → 420810 | 367s |
| 1 | 400 / 400 / 400 | 0 | 0 | 0 | 200 | 412161 → 414161 | 447s |
| 2 | 400 / 400 / 400 | 2 | 0 | 0 | 198 | 408947 → 410957 | 408s |
| 3 | 400 / 400 / 400 | 2 | 0 | 0 | 198 | 411788 → 413798 | 549s |
| 4 | 400 / 400 / 400 | 0 | 0 | 0 | 200 | 412569 → 414569 | 584s |
| **Total** | **2,000 / 2,000 / 2,000** | **5** | **0** | **0** | **995** | — | — |

Four-shard read-only reconciliation after Run #98:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 757,800 | 103,769 | 655,723 | 3,167,311 | 0 |
| 02 | 757,447 | 103,770 | 655,390 | 3,167,327 | 0 |
| 03 | 757,756 | 103,803 | 655,631 | 3,167,343 | 0 |
| 04 | 757,805 | 103,826 | 655,686 | 3,167,345 | 0 |
| **Total** | **3,030,808** | **415,168** | **2,622,430** | — | **0** |

The persisted shard-01 cursors were read after the run and match the five worker logs exactly: **420810 / 414161 / 410957 / 413798 / 414569**. All five full-cycle flags remain incomplete; the original boundary is 242336 and the current maximum ID is 3,167,345.

### Remaining forward-scan work

The five live cursor predicates (`id >= cursor AND id % 5 = worker`) currently select **2,616,793 rows** across the four shards: worker0 522,299; worker1 523,475; worker2 523,993; worker3 523,323; worker4 523,703. Each worker-specific count was independently checked against the same range restricted to empty-cosmetics rows; the values match exactly. This is the forward-scan remainder only. The low-ID wraparound and seven explicitly tracked retry candidates below boundary 242336 remain separate acceptance conditions.

### Neon storage headroom check

A read-only Neon project inspection confirmed all four shard projects belong to the `ltf` Free-plan organization and each has a **1 GiB branch logical-size limit**. The current primary-branch logical sizes were:

| Shard | Current branch logical size | Current database size | Snapshot table + index size | Snapshot rows |
|---:|---:|---:|---:|---:|
| 01 | 268.34 MiB | 245.67 MiB | 37.57 MiB | 103,769 |
| 02 | 260.25 MiB | 237.56 MiB | 37.45 MiB | 103,770 |
| 03 | 261.27 MiB | 238.50 MiB | 37.50 MiB | 103,803 |
| 04 | 260.97 MiB | 238.32 MiB | 37.52 MiB | 103,826 |

For capacity planning only, extrapolating the observed per-snapshot heap-plus-index footprint to one new snapshot for every remaining forward-scan row estimates roughly **236 MiB additional logical data per shard**. That gives a rough projected range of **496–505 MiB per shard**, below the 1 GiB branch limit with about 519–528 MiB of headroom. This is an estimate, not a guarantee: snapshot payload sizes, indexes, bloat, retention, and actual profile responses can change the final footprint. No Neon limits, retention settings, or database contents were modified.

The continuation controller recorded Run #98 in `ENRICH_PROGRESS.json` (83 runs observed) and remains responsible for the next safe dispatch. Do not manually dispatch a writer or weaken the reserved-writer guard.


### Low-boundary retry adjudication — read-only A-gate probe

The seven older error-journal entries below boundary 242336 have now been checked against current player rows and a fresh read-only Bloxd HEAD redirect probe. Four still have empty cosmetics and remain unconditional profile-fetch candidates when their cursors wrap. Of the three populated-cosmetics rows, two currently redirect to slugs that do not match their stored names and must be fetched on wraparound; the third currently redirects to an exact stored-name match and can be safely skipped by the runner's A-gate. This probe classifies the work but does not count as a profile refresh: the two mismatches still require an actual successful fetch and post-fetch DB evidence during wraparound. No player IDs or names are reproduced here.


### Remaining low-ID wraparound range

A read-only count of the remaining low-ID segment (`id < 242336`) across all four shards found **241,632 rows** in total. Of these, **4,750 have empty cosmetics** and therefore require an unconditional social-profile fetch; the other **236,882 have populated cosmetics** and are handled by the existing A-gate redirect/name comparison. Per-worker totals (all rows / empty-cosmetics fetch candidates) are: worker0 48,316 / 990; worker1 48,326 / 944; worker2 48,338 / 935; worker3 48,322 / 958; worker4 48,330 / 923. These are workload counts only; the full wraparound still has to run through the cursor workflow, and any mismatched A-gate profile must be fetched successfully before acceptance.


### Full reserved-writer-cycle wait budget — 2026-11-25

The protected continuation wait was extended in commit [745e163748ffce051987e775ae83f5740208f31a](https://github.com/imu31465/bloxd-player-search-tasks/commit/745e163748ffce051987e775ae83f5740208f31a): the writer-window poll now waits up to **60 minutes**, with a **65-minute job timeout**. This was based on the measured actual scheduled writer durations, not a guessed timeout: Sweep Run #13 ([45662203715](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45662203715)) ran its slowest shard for **26m54s**; Census Run #14 ([45639971070](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45639971070)) took **7m05s** from first scan start through finalize. Starting shortly before the :13 sweep slot can therefore require waiting through that sweep and the following :47 census slot before the next safe dispatch window opens; the observed worst-case bridge is about 56 minutes. The 60-minute poll covers that cycle with a small margin. The 15-minute minimum pre-writer buffer, one-minute polling interval, shared `player-search-writers` concurrency, and cancel-in-progress=false remain unchanged.

Exact-head validation [Run #93 / 45715865723](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45715865723) completed successfully on commit `745e163748ffce051987e775ae83f5740208f31a`; all seven jobs passed (workflow YAML, token, gateway/login, source main/runner tests, Altare migration tests, and four-shard secret/read access). This extends the controller's wait duration only; it does not dispatch or overlap any production writer.


## Enrichment Run #99 — 2026-11-25 UTC / 2026-11-26 JST

[Run #99 / 45716269796](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45716269796) completed successfully on pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Gate, prepare, all five worker jobs, and notify-controller succeeded. Every worker fetched and changed exactly 400 profiles; all five stopped only at the expected fetch-cap boundary.

| Worker | Fetched | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 2 | 0 | 0 | 198 | 420810 → 422825 |
| 1 | 400 | 400 | 0 | 0 | 0 | 200 | 414161 → 416161 |
| 2 | 400 | 400 | 1 | 0 | 0 | 199 | 410957 → 412982 |
| 3 | 400 | 400 | 0 | 0 | 0 | 200 | 413798 → 415798 |
| 4 | 400 | 400 | 3 | 0 | 0 | 197 | 414569 → 416594 |
| **Total** | **2,000** | **2,000** | **6** | **0** | **0** | **994** | — |

Four-shard read-only reconciliation after Run #99:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 757,800 | 104,266 | 655,229 | 3,167,311 | 0 |
| 02 | 757,447 | 104,272 | 654,889 | 3,167,327 | 0 |
| 03 | 757,756 | 104,305 | 655,129 | 3,167,343 | 0 |
| 04 | 757,805 | 104,325 | 655,189 | 3,167,345 | 0 |
| **Total** | **3,030,808** | **417,168** | **2,620,436** | — | **0** |

The five persisted shard-01 cursors were read directly after the batch and match its worker logs: **422825 / 416161 / 412982 / 415798 / 416594**. All five full-cycle flags remain incomplete; the original boundary is 242336 and the current maximum player ID remains 3,167,345.

The current forward scan contains **2,614,787 rows**, all with empty cosmetics, split by worker as 521,897 / 523,075 / 523,592 / 522,923 / 523,300. Wraparound and the seven low-boundary journal cases remain separate acceptance conditions.

Across successful Runs #66–99 (33 runs; Run #80's notification-only workflow failure is excluded), the independently verified aggregate is **65,247 fetched, 65,241 changed, 185 gone, 45 fetch errors, and zero probe429**. The 45 errors occurred in Runs #73, #76, and #82; Runs #83–99 all completed with zero fetch errors and zero probe429.


## Verified Enrichment Runs #100–132 — 2026-11-26 UTC

All 33 enrichment runs concluded successfully. Each run had five successful `drip` jobs; each worker log confirmed the same pinned private source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755` and validated the 64-bucket storage map (16 buckets per configured shard). The existing writer concurrency group remained in force. No manual or duplicate dispatch was used.

The table records each worker's `g/e/s/p` = gone / fetch errors / skipped / pending, followed by its exact persisted-cursor transition. Unless an override is shown, each worker fetched 400 and changed 400. Run #101 worker 2 fetched 210 and changed 203; its summary did not emit a pending field. Run #131 workers 0 and 3 changed 398 and 399 respectively. The source summaries for all runs are from the five job logs, not the green workflow conclusion alone.

| Run / Actions run ID | Worker 0 | Worker 1 | Worker 2 | Worker 3 | Worker 4 |
|---|---|---|---|---|---|
| [#100](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45719675428) / `45719675428` | g1/e0/s0/p199; 422825→424835 | g0/e0/s0/p200; 416161→418161 | g0/e1/s0/p200; 412982→413007 | g0/e0/s0/p200; 415798→417798 | g2/e0/s0/p198; 416594→418604 |
| [#101](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45721153325) / `45721153325` | g3/e0/s0/p197; 424835→426850 | g3/e0/s0/p197; 418161→420176 | f210/c203; g2/e0/s388/p—; 413007→416003 | g0/e0/s0/p200; 417798→419798 | g0/e0/s0/p200; 418604→420609 |
| [#102](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45724000442) / `45724000442` | g1/e0/s0/p199; 426850→428855 | g1/e0/s0/p199; 420176→422181 | g3/e0/s0/p197; 416003→418022 | g1/e0/s0/p199; 419798→421808 | g0/e0/s0/p200; 420609→422609 |
| [#103](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45727200410) / `45727200410` | g2/e0/s0/p198; 428855→430865 | g4/e0/s0/p196; 422181→424201 | g0/e0/s0/p200; 418022→420022 | g1/e0/s0/p199; 421808→423813 | g0/e0/s0/p200; 422609→424609 |
| [#104](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45728438329) / `45728438329` | g1/e0/s0/p199; 430865→432870 | g0/e0/s0/p200; 424201→426206 | g1/e0/s0/p199; 420022→422027 | g0/e0/s0/p200; 423813→425813 | g1/e0/s0/p199; 424609→426614 |
| [#105](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45731246931) / `45731246931` | g3/e0/s0/p197; 432870→434885 | g0/e0/s0/p200; 426206→428206 | g2/e0/s0/p198; 422027→424042 | g1/e0/s0/p199; 425813→427818 | g3/e0/s0/p197; 426614→428629 |
| [#106](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45732350334) / `45732350334` | g2/e0/s0/p198; 434885→436895 | g3/e0/s0/p197; 428206→430221 | g2/e0/s0/p198; 424042→426057 | g0/e0/s0/p200; 427818→429818 | g1/e0/s0/p199; 428629→430634 |
| [#107](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45738114407) / `45738114407` | g3/e0/s0/p197; 436895→438910 | g1/e0/s0/p199; 430221→432226 | g1/e0/s0/p199; 426057→428062 | g1/e0/s0/p199; 429818→431823 | g0/e0/s0/p200; 430634→432634 |
| [#108](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45740925032) / `45740925032` | g1/e0/s0/p199; 438910→440915 | g1/e0/s0/p199; 432226→434231 | g2/e0/s0/p198; 428062→430072 | g4/e0/s0/p196; 431823→433843 | g1/e0/s0/p199; 432634→434649 |
| [#109](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45742160703) / `45742160703` | g2/e0/s0/p198; 440915→442925 | g3/e0/s0/p197; 434231→436246 | g1/e0/s0/p199; 430072→432077 | g1/e0/s0/p199; 433843→435848 | g0/e1/s0/p200; 434649→436624 |
| [#110](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45744766201) / `45744766201` | g0/e0/s0/p200; 442925→444925 | g2/e0/s0/p198; 436246→438256 | g1/e0/s0/p199; 432077→434082 | g1/e0/s0/p199; 435848→437853 | g0/e0/s6/p194; 436624→438654 |
| [#111](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45747576896) / `45747576896` | g2/e0/s0/p198; 444925→446935 | g3/e0/s0/p197; 438256→440271 | g1/e0/s0/p199; 434082→436087 | g2/e0/s0/p198; 437853→439868 | g1/e0/s0/p199; 438654→440659 |
| [#112](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45748801477) / `45748801477` | g0/e0/s0/p200; 446935→448940 | g1/e0/s0/p199; 440271→442276 | g2/e0/s0/p198; 436087→438097 | g2/e0/s0/p198; 439868→441883 | g1/e0/s0/p199; 440659→442664 |
| [#113](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45751137410) / `45751137410` | g1/e0/s0/p199; 448940→450945 | g1/e0/s0/p199; 442276→444286 | g2/e0/s0/p198; 438097→440107 | g2/e0/s0/p198; 441883→443893 | g2/e0/s0/p198; 442664→444674 |
| [#114](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45753870294) / `45753870294` | g0/e0/s0/p200; 450945→452945 | g0/e0/s0/p200; 444286→446286 | g1/e0/s0/p199; 440107→442117 | g1/e0/s0/p199; 443893→445898 | g1/e0/s0/p199; 444674→446679 |
| [#115](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45755039153) / `45755039153` | g0/e0/s0/p200; 452945→454945 | g0/e0/s0/p200; 446286→448286 | g1/e0/s0/p199; 442117→444122 | g0/e0/s0/p200; 445898→447903 | g1/e0/s0/p199; 446679→448684 |
| [#116](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45757402550) / `45757402550` | g0/e0/s0/p200; 454945→456945 | g0/e0/s0/p200; 448286→450286 | g1/e0/s0/p199; 444122→446132 | g0/e0/s0/p200; 447903→449903 | g2/e0/s0/p198; 448684→450694 |
| [#117](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45760227325) / `45760227325` | g1/e0/s0/p199; 456945→458950 | g2/e0/s0/p198; 450286→452296 | g0/e0/s0/p200; 446132→448132 | g1/e0/s0/p199; 449903→451908 | g2/e0/s0/p198; 450694→452704 |
| [#118](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45761464137) / `45761464137` | g1/e0/s0/p199; 458950→460960 | g3/e0/s0/p197; 452296→454311 | g0/e0/s0/p200; 448132→450132 | g0/e0/s0/p200; 451908→453908 | g0/e0/s0/p200; 452704→454704 |
| [#119](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45763852040) / `45763852040` | g0/e0/s0/p200; 460960→462960 | g3/e0/s0/p197; 454311→456326 | g0/e0/s0/p200; 450132→452132 | g1/e0/s0/p199; 453908→455913 | g0/e0/s0/p200; 454704→456704 |
| [#120](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45766755471) / `45766755471` | g1/e0/s0/p199; 462960→464965 | g0/e0/s0/p200; 456326→458331 | g0/e0/s0/p200; 452132→454137 | g0/e0/s0/p200; 455913→457913 | g0/e0/s0/p200; 456704→458709 |
| [#121](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45767796186) / `45767796186` | g0/e0/s0/p200; 464965→466965 | g1/e0/s0/p199; 458331→460336 | g0/e1/s0/p200; 454137→455407 | g0/e0/s0/p200; 457913→459913 | g1/e0/s0/p199; 458709→460719 |
| [#122](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45770637056) / `45770637056` | g2/e0/s0/p198; 466965→468975 | g4/e0/s0/p196; 460336→462356 | g1/e0/s146/p53; 455407→458142 | g1/e0/s0/p199; 459913→461918 | g0/e0/s0/p200; 460719→462719 |
| [#123](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45773692522) / `45773692522` | g0/e0/s0/p200; 468975→470975 | g0/e0/s0/p200; 462356→464356 | g1/e0/s0/p199; 458142→460147 | g0/e0/s0/p200; 461918→463918 | g0/e0/s0/p200; 462719→464719 |
| [#124](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45775082773) / `45775082773` | g1/e0/s0/p199; 470975→472980 | g0/e0/s0/p200; 464356→466356 | g0/e0/s0/p200; 460147→462147 | g2/e0/s0/p198; 463918→465928 | g0/e0/s0/p200; 464719→466719 |
| [#125](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45777994679) / `45777994679` | g0/e0/s0/p200; 472980→474980 | g0/e0/s0/p200; 466356→468356 | g1/e0/s0/p199; 462147→464152 | g1/e0/s0/p199; 465928→467933 | g1/e0/s0/p199; 466719→468724 |
| [#126](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45781336365) / `45781336365` | g0/e0/s0/p200; 474980→476980 | g1/e0/s0/p199; 468356→470361 | g1/e0/s0/p199; 464152→466162 | g1/e0/s0/p199; 467933→469938 | g2/e0/s0/p198; 468724→470734 |
| [#127](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45782866814) / `45782866814` | g0/e0/s0/p200; 476980→478980 | g1/e0/s0/p199; 470361→472366 | g1/e0/s0/p199; 466162→468172 | g1/e0/s0/p199; 469938→471943 | g2/e0/s0/p198; 470734→472744 |
| [#128](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45786129705) / `45786129705` | g1/e0/s0/p199; 478980→480985 | g0/e0/s0/p200; 472366→474366 | g1/e0/s0/p199; 468172→470177 | g2/e0/s0/p198; 471943→473958 | g0/e0/s0/p200; 472744→474749 |
| [#129](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45789949381) / `45789949381` | g3/e0/s0/p197; 480985→483000 | g1/e0/s0/p199; 474366→476371 | g2/e0/s0/p198; 470177→472187 | g3/e0/s0/p197; 473958→475978 | g1/e0/s0/p199; 474749→476754 |
| [#130](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45791863761) / `45791863761` | g2/e6/s0/p198; 483000→484205 | g0/e0/s0/p200; 476371→478371 | g2/e0/s0/p198; 472187→474197 | g0/e15/s0/p200; 475978→477178 | g0/e0/s0/p200; 476754→478754 |
| [#131](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45797130944) / `45797130944` | f400/c398; g2/e0/s158/p40; 484205→487135 | g0/e0/s0/p200; 478371→480371 | g1/e0/s0/p199; 474197→476202 | f400/c399; g0/e0/s159/p41; 477178→479973 | g0/e0/s0/p200; 478754→480754 |
| [#132](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45799540748) / `45799540748` | g5/e0/s0/p195; 487135→489420 | g0/e0/s0/p200; 480371→482371 | g0/e0/s0/p200; 476202→478207 | g2/e0/s0/p198; 479973→481983 | g0/e0/s0/p200; 480754→482759 |

Across Runs #100–132: **65,810 fetched, 65,800 changed, 170 gone, 24 fetch errors, and 857 A-gate skips**. The 24 transient fetch errors were confined to Run #100 (1), #109 (1), #121 (1), and #130 (21: workers 0=6, 3=15). The #130 error logs showed HTTP 502 responses, not HTTP 429. A read-only cross-shard audit found all 24 affected player IDs on exactly one shard and found both `players.updated_at` and latest `player_snapshots.observed_at` later than each journaled error timestamp, confirming subsequent successful profile refreshes. Player IDs are intentionally omitted here. The historical worker summaries do not persist a per-run `probe429` field; the current controller-owned progress record for Run #132 records **probe429=0 for all five workers**, and no HTTP 429 markers appeared in the error-producing job logs.

Four-shard read-only reconciliation immediately after Run #132:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 774,697 | 120,949 | 655,650 | 3,243,343 | 0 |
| 02 | 774,299 | 120,940 | 655,281 | 3,243,345 | 0 |
| 03 | 774,564 | 120,992 | 655,459 | 3,243,311 | 0 |
| 04 | 774,541 | 121,019 | 655,446 | 3,243,327 | 0 |
| **Total** | **3,098,101** | **483,900** | **2,621,836** | — | **0** |

The five persisted shard-01 cursor meta keys were read after Run #132 and exactly match the worker logs: **489420 / 482371 / 478207 / 481983 / 482759**. All five `worker_cycles.completed` flags remain false. None has passed the current max player ID **3,243,345**, wrapped below boundary **242336**, and advanced back through that boundary. The seven previously adjudicated low-boundary journal cases remain outstanding until the four empty-cosmetics and two redirect/name-mismatch cases receive their actual wraparound profile fetch and post-fetch evidence; the exact-match case remains eligible for the A-gate skip.

At this checkpoint, the controller had processed Run #132 and dispatched exactly one next batch, Run #133 / `45801306729`, which is the sole active writer. Controller Run #181 / `45801208571` succeeded. No new dispatch should be made while Run #133 is active. The latest live `ENRICH_PROGRESS.json` has `last_run_id=45799540748`, `total_runs_observed=117`, and `status=running`; its note field still describes the older Run #99 checkpoint and must be refreshed only after the controller is no longer writing.


## Verified Enrichment Run #133 — 2026-11-26 UTC / JST

[Run #133 / 45801306729](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45801306729) completed successfully. The cutover gate, prepare, all five worker jobs, and notify-controller succeeded. Every worker used pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`; all five logs confirmed the 64-bucket storage map (16 buckets per configured shard). All five stopped only at the expected fetch-cap boundary.

| Worker | Fetched | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 2 | 0 | 0 | 198 | 489420 → 491710 |
| 1 | 400 | 400 | 3 | 0 | 0 | 197 | 482371 → 484391 |
| 2 | 400 | 400 | 3 | 0 | 0 | 197 | 478207 → 480222 |
| 3 | 400 | 400 | 2 | 0 | 0 | 198 | 481983 → 483993 |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 482759 → 484759 |
| **Total** | **2,000** | **2,000** | **10** | **0** | **0** | **990** | — |

Four-shard read-only reconciliation after Run #133:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 774,697 | 121,407 | 655,194 | 3,243,343 | 0 |
| 02 | 774,299 | 121,392 | 654,831 | 3,243,345 | 0 |
| 03 | 774,564 | 121,446 | 655,007 | 3,243,311 | 0 |
| 04 | 774,541 | 121,469 | 654,997 | 3,243,327 | 0 |
| **Total** | **3,098,101** | **485,714** | **2,620,029** | — | **0** |

The five persisted shard-01 cursor keys were read after completion and exactly match the worker logs: **491710 / 484391 / 480222 / 483993 / 484759**. A read-only forward scan using these five modulo-5 cursor predicates found **2,614,095 rows remaining**, all empty-cosmetics candidates, split by worker as **521,720 / 522,894 / 523,617 / 522,744 / 523,120**. The seven low-boundary error-journal cases remain a separate wraparound acceptance condition.

All five full-cycle flags remain incomplete: no cursor has passed the current four-shard maximum **3,243,345**, wrapped below **242336**, and advanced back through the boundary. The continuation controller was notified successfully by the run; no manual dispatch or concurrency bypass was used.


## Verified Enrichment Runs #134–184 — 2026-11-26 to 2026-11-27 UTC

Runs #134–184 were independently checked against each GitHub Actions run's cutover gate, prepare job, all five exact worker logs, and notify-controller job. All **51 workflow runs** concluded success; all **255 worker jobs** and all 51 notify-controller jobs succeeded. Every prepare log pinned the same private runner revision: `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. The workers stayed in the existing five-way cursor mode and never bypassed the shared writer lock.

| Runs | Actions range | Profiles recorded | Gone | Fetch errors | Probe 429 |
|---:|---|---:|---:|---:|---:|
| 134–138 | [45804613922](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45804613922) – [45817665411](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45817665411) | 10,000 | 18 | 0 | 0 |
| 139–143 | [45819447651](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45819447651) – [45832622027](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45832622027) | 9,999 | 31 | 1 | 0 |
| 144–148 | [45836810539](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45836810539) – [45848928946](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45848928946) | 10,000 | 27 | 0 | 0 |
| 149–153 | [45852637618](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45852637618) – [45865892203](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45865892203) | 9,933 | 19 | 33 | 0 |
| 154–158 | [45867534109](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45867534109) – [45878711094](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45878711094) | 10,000 | 30 | 0 | 0 |
| 159–163 | [45882072666](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45882072666) – [45893608735](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45893608735) | 10,000 | 26 | 0 | 0 |
| 164–168 | [45896701108](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45896701108) – [45903342816](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45903342816) | 10,000 | 21 | 0 | 0 |
| 169–173 | [45904594251](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45904594251) – [45910751632](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45910751632) | 10,000 | 18 | 0 | 0 |
| 174–178 | [45913014269](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45913014269) – [45934124972](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45934124972) | 10,000 | 26 | 0 | 0 |
| 179–183 | [45936308056](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45936308056) – [45944491124](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45944491124) | 10,000 | 20 | 0 | 0 |
| 184 | [45945653225](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45945653225) | 2,000 | 4 | 0 | 0 |
| **Total** | **51 successful runs** | **101,932** | **240** | **34** | **0** |

The 34 fetch errors were isolated to Run #139 (one worker error) and Run #149 (33 errors). Run #149's three affected workers stopped safely when a re-mint remained unavailable after retries (`BloxdThrottled`); they retained the unprocessed candidates as pending and did not lose their cursors. Subsequent batches continued successfully. A fresh cross-shard audit of the 142 current `bloxd_fetch_<id>` error-journal entries found later player-update and snapshot evidence for **135** entries. The remaining **seven** are the known low-boundary cases below 242336: four empty-cosmetics candidates, two populated-cosmetics A-gate mismatches, and one populated-cosmetics exact-name match. The first six still require actual wraparound profile fetches; the exact-name match remains eligible for the A-gate skip. Do not publish player IDs or treat an old `:err` journal marker alone as an unresolved batch error.

### Latest verified checkpoint — Run #184

[Run #184 / 45945653225](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45945653225) completed successfully. All five workers used source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`, fetched and recorded 400 profiles each, and stopped only at the expected fetch cap.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 200 | 592095 → 594100 |
| 1 | 400 | 400 | 1 | 0 | 0 | 199 | 585616 → 587621 |
| 2 | 400 | 400 | 0 | 0 | 0 | 200 | 581012 → 583012 |
| 3 | 400 | 400 | 0 | 0 | 0 | 200 | 585053 → 587053 |
| 4 | 400 | 400 | 3 | 0 | 0 | 197 | 585754 → 587769 |
| **Total** | **2,000** | **2,000** | **4** | **0** | **0** | **996** | — |

The five persisted cursor values on shard01 were read after Run #184 and exactly match the worker logs: **594100 / 587621 / 583012 / 587053 / 587769**.

Four-shard read-only reconciliation after Run #184:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 147,116 | 647,360 | 3,319,311 | 0 |
| 02 | 791,820 | 147,121 | 646,914 | 3,319,327 | 0 |
| 03 | 792,013 | 147,189 | 647,038 | 3,319,343 | 0 |
| 04 | 792,020 | 147,143 | 647,092 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **588,569** | **2,588,404** | — | **0** |

A read-only count using the five current cursor predicates found **2,581,945 forward-scan rows remaining**, all empty-cosmetics candidates, split by worker as **515,312 / 516,423 / 517,209 / 516,309 / 516,692**. This excludes the separate low-ID wraparound acceptance work.

All five full-cycle flags remain incomplete. No cursor has passed the current four-shard maximum **3,319,345**, wrapped below **242336**, and advanced back through the boundary. At the time of this checkpoint the continuation controller was still in its protected reserved-writer wait after processing Run #184; the next bounded pass must remain controller-dispatched after the sweep/census windows clear. This is a progress checkpoint, not full-pass completion.


## Verified Enrichment Run #185 — 2026-11-27 UTC

[Run #185 / 45947876645](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45947876645) completed successfully. The cutover gate, prepare, all five exact worker jobs, and notify-controller succeeded. All five workers used the pinned private source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`; each stopped only at the intended 400-fetch cap. No fetch errors or probe 429s were present.

| Worker | Fetched | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 200 | 594100 → 596105 |
| 1 | 400 | 400 | 1 | 0 | 0 | 199 | 587621 → 589626 |
| 2 | 400 | 400 | 1 | 0 | 0 | 199 | 583012 → 585017 |
| 3 | 400 | 400 | 2 | 0 | 0 | 198 | 587053 → 589068 |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 587769 → 589769 |
| **Total** | **2,000** | **2,000** | **4** | **0** | **0** | **996** | — |

After Run #185, the five persisted shard-01 cursor meta values were independently read and matched the worker logs exactly: **596105 / 589626 / 585017 / 589068 / 589769**.

Four-shard read-only reconciliation after Run #185:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 147,611 | 646,866 | 3,319,311 | 0 |
| 02 | 791,820 | 147,616 | 646,420 | 3,319,327 | 0 |
| 03 | 792,013 | 147,691 | 646,538 | 3,319,343 | 0 |
| 04 | 792,020 | 147,651 | 646,586 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **590,569** | **2,586,410** | — | **0** |

A read-only forward-scan count using the five current modulo-5 cursors found **2,579,941 rows remaining**: **2,579,912 currently empty-cosmetics** and 29 with populated cosmetics, split by worker as follows.

| Worker | Remaining rows | Empty cosmetics | Populated cosmetics |
|---:|---:|---:|---:|
| 0 | 514,912 | 514,912 | 0 |
| 1 | 516,022 | 516,018 | 4 |
| 2 | 516,808 | 516,806 | 2 |
| 3 | 515,907 | 515,894 | 13 |
| 4 | 516,292 | 516,282 | 10 |
| **Total** | **2,579,941** | **2,579,912** | **29** |

The four shards still have zero orphan snapshots. The current maximum ID is **3,319,345**; none of the five cursors has reached it, wrapped below **242336**, and advanced back through that boundary. The seven low-boundary cases from the error-journal audit remain outstanding for actual wraparound fetch/A-gate adjudication. All five worker-cycle flags remain incomplete.

Controller #243 / [45948677568](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45948677568) processed Run #185 and dispatched exactly one next bounded run, Run #186 / [45948742287](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45948742287). Run #186 is the current active writer; do not start another writer manually. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Run #186 — 2026-11-27 UTC

[Run #186 / 45948742287](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45948742287) completed successfully. Its cutover gate, prepare, five worker jobs and notify-controller succeeded; the prepare log pinned the same source SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. All workers reached exactly 400 fetched and changed profiles, with the expected fetch-cap abort and no fetch errors or probe429s.

| Worker | Fetched | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 200 | 596105 → 598105 |
| 1 | 400 | 400 | 2 | 0 | 0 | 198 | 589626 → 591641 |
| 2 | 400 | 400 | 0 | 0 | 0 | 200 | 585017 → 587017 |
| 3 | 400 | 400 | 1 | 0 | 0 | 199 | 589068 → 591073 |
| 4 | 400 | 400 | 2 | 0 | 0 | 198 | 589769 → 591779 |
| **Total** | **2,000** | **2,000** | **5** | **0** | **0** | **995** | — |

The persisted shard-01 meta cursors were read after Run #186 and match the five worker logs exactly: **598105 / 591641 / 587017 / 591073 / 591779**.

Four-shard read-only reconciliation after Run #186:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 148,117 | 646,361 | 3,319,311 | 0 |
| 02 | 791,820 | 148,119 | 645,920 | 3,319,327 | 0 |
| 03 | 792,013 | 148,184 | 646,048 | 3,319,343 | 0 |
| 04 | 792,020 | 148,149 | 646,090 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **592,569** | **2,584,419** | — | **0** |

The four shards still have zero orphan snapshots. A read-only forward-scan count from the five current cursors found **2,577,936 empty-cosmetics rows remaining**, split by worker as **514,512 / 515,620 / 516,408 / 515,506 / 515,890**.

The maximum ID remains **3,319,345** and all five cursor cycles remain incomplete: no cursor has yet passed the maximum, wrapped below **242336**, then advanced back through the original boundary. The seven known low-boundary cases remain open for actual wraparound fetch/A-gate adjudication.

Controller #244 / [45949706757](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45949706757) is processing Run #186 and owns the next dispatch decision. Do not manually start another writer. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Run #187 — 2026-11-27 UTC

[Run #187 / 45950533546](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45950533546) completed successfully. The cutover gate, prepare, all five worker jobs, and notify-controller succeeded. The prepare log pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Every worker fetched and changed exactly 400 profiles, stopped only at the expected fetch cap, and recorded zero fetch errors and zero probe429s.

| Worker | Fetched | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 200 | 598105 → 600105 |
| 1 | 400 | 400 | 0 | 0 | 0 | 200 | 591641 → 593646 |
| 2 | 400 | 400 | 0 | 0 | 0 | 200 | 587017 → 589017 |
| 3 | 400 | 400 | 2 | 0 | 0 | 198 | 591073 → 593083 |
| 4 | 400 | 400 | 1 | 0 | 0 | 199 | 591779 → 593784 |
| **Total** | **2,000** | **2,000** | **3** | **0** | **0** | **997** | — |

The persisted shard-01 cursor meta values were read independently after the workers completed and matched the summaries exactly: **600105 / 593646 / 589017 / 593083 / 593784**.

Four-shard read-only reconciliation after Run #187:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 148,614 | 645,866 | 3,319,311 | 0 |
| 02 | 791,820 | 148,620 | 645,422 | 3,319,327 | 0 |
| 03 | 792,013 | 148,687 | 645,546 | 3,319,343 | 0 |
| 04 | 792,020 | 148,649 | 645,590 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **594,570** | **2,582,424** | — | **0** |

All four shards remain free of orphan snapshots. A read-only forward-scan count from the five current cursors found **2,575,933 rows remaining**: **2,575,877 currently empty-cosmetics** and 56 populated-cosmetics rows. The five-worker split is:

| Worker | Remaining rows | Empty cosmetics | Populated cosmetics |
|---:|---:|---:|---:|
| 0 | 514,112 | 514,095 | 17 |
| 1 | 515,220 | 515,209 | 11 |
| 2 | 516,008 | 515,994 | 14 |
| 3 | 515,104 | 515,091 | 13 |
| 4 | 515,489 | 515,488 | 1 |
| **Total** | **2,575,933** | **2,575,877** | **56** |

Current maximum ID remains **3,319,345**. None of the five workers has yet passed that maximum, wrapped below the original boundary **242336**, and advanced back through that boundary. The seven low-boundary acceptance cases from the error-journal audit remain open. All five worker-cycle flags remain incomplete.

Controller #245 / [45951686463](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45951686463) processed Run #187 and dispatched Run #188 / [45951756541](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45951756541). Run #188 is the current active writer; let its workers and the protected continuation controller complete without manual dispatch. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Run #188 — 2026-11-27 UTC

[Run #188 / 45951756541](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45951756541) completed successfully. The cutover gate, prepare, all five worker jobs and notify-controller succeeded. The pinned private source runner remained `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Each worker fetched and changed 400 profiles, with no fetch errors, no probe429s, and only the expected fetch-cap abort.

| Worker | Fetched | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 199 | 600105 → 602130 |
| 1 | 400 | 400 | 0 | 0 | 0 | 200 | 593646 → 595646 |
| 2 | 400 | 400 | 2 | 0 | 0 | 198 | 589017 → 591027 |
| 3 | 400 | 400 | 1 | 0 | 0 | 199 | 593083 → 595093 |
| 4 | 400 | 400 | 1 | 0 | 0 | 199 | 593784 → 595794 |
| **Total** | **2,000** | **2,000** | **5** | **0** | **0** | **995** | — |

The five persisted shard-01 cursor meta values were independently checked against the exact worker logs: **602130 / 595646 / 591027 / 595093 / 595794**.

Four-shard read-only reconciliation after Run #188:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 149,118 | 645,362 | 3,319,311 | 0 |
| 02 | 791,820 | 149,115 | 644,929 | 3,319,327 | 0 |
| 03 | 792,013 | 149,186 | 645,047 | 3,319,343 | 0 |
| 04 | 792,020 | 149,150 | 645,092 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **596,569** | **2,580,430** | — | **0** |

All four shards remain at zero orphan snapshots. The read-only forward scan from the five current cursors shows **2,573,928 empty-cosmetics rows remaining**, split by worker as **513,711 / 514,820 / 515,606 / 514,703 / 515,088**.

The highest player ID remains **3,319,345**. All five worker-cycle flags remain incomplete; the cursors have not yet passed the maximum, wrapped below boundary **242336**, and advanced back through it. The seven known low-boundary retry/A-gate cases remain open for wraparound adjudication.

Controller #246 / [45952735292](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45952735292) is processing Run #188 and controls the next safe dispatch. Do not start another writer manually or overlap the current controller. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Runs #188–199 — 2026-11-27 UTC

Runs #188–199 were individually checked against the exact GitHub Actions cutover gate, prepare job, five worker logs, and `notify-controller` job. All 12 runs completed successfully; all 60 worker jobs and all 12 notify-controller jobs passed. Every prepare log pinned the same private source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Run | Actions run | Recorded | Changed | Gone | Fetch errors | Skipped by A-gate | Pending | Cursor ends (workers 0 / 1 / 2 / 3 / 4) |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 188 | [45951756541](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45951756541) | 2,000 | 2,000 | 5 | 0 | 0 | 995 | 602130 / 595646 / 591027 / 595093 / 595794 |
| 189 | [45954137269](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45954137269) | 2,000 | 2,000 | 4 | 0 | 0 | 996 | 604130 / 597651 / 593037 / 597093 / 597799 |
| 190 | [45956962298](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45956962298) | 2,000 | 2,000 | 3 | 0 | 0 | 997 | 606150 / 599651 / 595042 / 599098 / 599809 |
| 191 | [45958204147](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45958204147) | 2,000 | 2,000 | 5 | 0 | 0 | 995 | 608160 / 601676 / 597052 / 601113 / 601814 |
| 192 | [45960883265](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45960883265) | 2,000 | 2,000 | 3 | 0 | 0 | 997 | 610165 / 603681 / 599062 / 603113 / 603814 |
| 193 | [45963980854](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45963980854) | 2,000 | 2,000 | 4 | 0 | 0 | 996 | 612170 / 605706 / 601067 / 605138 / 605834 |
| 194 | [45965397347](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45965397347) | 2,000 | 2,000 | 3 | 0 | 0 | 997 | 614170 / 607716 / 603072 / 607138 / 607834 |
| 195 | [45968386026](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45968386026) | 2,000 | 2,000 | 2 | 1 | 0 | 998 | 616170 / 609721 / 605092 / 608803 / 609834 |
| 196 | [45971933037](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45971933037) | 2,000 | 2,000 | 0 | 0 | 68 | 932 | 618170 / 611721 / 607092 / 611148 / 611834 |
| 197 | [45973487812](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45973487812) | 2,000 | 2,000 | 3 | 3 | 0 | 997 | 620180 / 613726 / 609097 / 613148 / 613189 |
| 198 | [45976608382](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45976608382) | 2,000 | 1,999 | 3 | 0 | 129 | 867 | 622190 / 615731 / 611102 / 615153 / 615839 |
| 199 | [45978048145](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45978048145) | 2,000 | 2,000 | 2 | 22 | 0 | 998 | 623490 / 617736 / 613102 / 617153 / 617844 |
| **Total** | **12 successful runs** | **24,000** | **23,999** | **37** | **26** | **197** | **11,765** | — |

All 26 failed fetches in this series were HTTP 502 responses from the Bloxd/Cloudflare endpoint: one in Run #195, three in Run #197, and 22 consecutive IDs in worker 0 of Run #199. These failures were recorded as `:err`, not treated as successful or missing profiles. The cursor selection is inclusive (`Player.id >= cursor`), and `choose_resume_cursor` retains the earliest unresolved ID, so these rows remain eligible for later attempts rather than being passed over. The ten-minute failure cooldown intentionally keeps a just-failed ID pending without immediately hitting the endpoint again.

A read-only cross-shard audit of the 26 error IDs found later player-update and snapshot evidence for **4**; **22** still had no later profile evidence when checked. All 22 are empty-cosmetics candidates in worker 0 and remain queued at the earliest retry cursor **623490**. The next pass must re-attempt them after cooldown and verify successful profile-update and snapshot timestamps; do not clear their error status manually or infer success from cursor advancement. The earlier seven low-boundary cases below 242336 remain a separate wraparound requirement.

Run #196's 68 A-gate skips and Run #198's 129 A-gate skips were populated-cosmetics rows confirmed unchanged by the redirect/name probe; their cursors advanced while the 400-fetch cap remained respected. No run in #188–199 recorded probe429.

At the checkpoint recorded here, Run #200 / [45979180445](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45979180445) was the scheduled active writer, pinned to the same source SHA. Its workers 1, 2, 3 and 4 had completed, while worker 0 was still running; controller #257 / [45979501652](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45979501652) was waiting in its protected writer-window loop. Do not dispatch another writer manually. The controller must catch up Run #200 after it finishes, preserve the pending error cursor, and dispatch the next safe batch. No clean post-Run-199 four-shard reconciliation is claimed while Run #200 is writing.

All five full-cycle flags remain incomplete. The current forward scan is still far from the four-shard maximum, and the low-boundary retry cases still require a complete wraparound pass. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Run #200 — 2026-11-27 UTC

[Run #200 / 45979180445](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45979180445) completed successfully. The cutover gate, prepare, all five workers and notify-controller succeeded; prepare pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Worker | Recorded | Changed | Gone | Errors | Skipped | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 398 | 0 | 0 | 160 | 0 | 62 | 623490 → 623490 |
| 1 | 400 | 400 | 2 | 0 | 0 | 0 | 198 | 617736 → 619746 |
| 2 | 400 | 400 | 0 | 0 | 0 | 0 | 200 | 613102 → 615102 |
| 3 | 400 | 400 | 1 | 0 | 0 | 0 | 199 | 617153 → 619158 |
| 4 | 400 | 400 | 1 | 0 | 0 | 0 | 199 | 617844 → 619849 |
| **Total** | **2,000** | **1,998** | **4** | **0** | **160** | **0** | **858** | — |

Worker 0's cursor deliberately remained at **623490**. The 22 HTTP 502 failures from Run #199 occurred less than three minutes before Run #200 started. The runner's ten-minute failure cooldown kept them pending rather than immediately retrying them; the worker completed 400 other fetches, retained a pending set of 62, and did not advance past the earliest unresolved ID. This is intended retry protection, not evidence that those 22 profiles were repaired. Run #201 began at 2026-11-27T10:20:52Z, more than 17 minutes after the newest Run #199 error timestamp, so the failures are now eligible for a real retry. Verify Run #201 worker 0's log and subsequent player/snapshot timestamps before clearing this issue.

Four-shard read-only reconciliation after Run #200:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 155,117 | 639,386 | 3,319,311 | 0 |
| 02 | 791,820 | 155,110 | 638,949 | 3,319,327 | 0 |
| 03 | 792,013 | 155,177 | 639,085 | 3,319,343 | 0 |
| 04 | 792,020 | 155,162 | 639,102 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **620,566** | **2,556,522** | — | **0** |

The five persisted shard-01 cursors exactly match Run #200 worker logs: **623490 / 619746 / 615102 / 619158 / 619849**. Using the inclusive query predicate (`Player.id >= cursor`), the forward-scan remainder is **2,550,436 rows**, split by worker as **509,443 / 510,010 / 510,798 / 509,901 / 510,284**. Of these, **2,549,899** have empty cosmetics and **537** have populated cosmetics; all 537 populated rows are in worker 0's current window and remain subject to the A-gate.

Controller #260 / [45981232640](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45981232640) completed successfully and dispatched Run #201 / [45981325831](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45981325831). Run #201 passed its cutover gate and prepare, pinning the same source SHA; its five worker jobs were in progress or queued at the checkpoint. Run #201 is the sole active writer. Do not dispatch another run manually.

`ENRICH_PROGRESS.json` now records Run #200, `last_run_id=45979180445`, `total_runs_observed=185`, and `status=running`; its five full-cycle flags remain false. The progress note has been refreshed to this Run #200 checkpoint. The seven older low-boundary cases remain open, and the 22 recent Run #199 HTTP 502 errors still require actual profile and snapshot evidence from the cooldown-expired retry.


## Verified Enrichment Run #201 — 2026-11-27 UTC

[Run #201 / 45981325831](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45981325831) completed successfully. The cutover gate, prepare, all five workers and notify-controller passed. The prepare job pinned private source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Worker | Recorded | Changed | Gone | Errors | Skipped | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 68 | 62 | 0 | 0 | 532 | 0 | 0 | 623490 → 626486 |
| 1 | 400 | 400 | 2 | 0 | 0 | 0 | 198 | 619746 → 621756 |
| 2 | 400 | 400 | 1 | 0 | 0 | 0 | 199 | 615102 → 617107 |
| 3 | 400 | 400 | 1 | 0 | 0 | 0 | 199 | 619158 → 621163 |
| 4 | 400 | 400 | 2 | 0 | 0 | 0 | 198 | 619849 → 621859 |
| **Total** | **1,668** | **1,662** | **6** | **0** | **532** | **0** | **794** | — |

Worker 0 was handling its retained Run #199 retry cursor. Its A-gate probed 537 populated-cosmetics profiles; 63 empty-cosmetics profiles bypassed the redundant HEAD request. It skipped 532 unchanged profiles, fetched 68, and advanced the cursor to 626486 with no fetch error or pending candidate reported in the controller's validated `ENRICH_PROGRESS.json`. The other four workers each reached the intended fetch cap of 400.

### Run #199 HTTP 502 retry audit — resolved

The 22 IDs that failed with HTTP 502 in Run #199 were all re-evaluated after the ten-minute failure cooldown. A fresh read-only lookup across all four shards found every one of the 22 now has both `players.updated_at` and its latest `player_snapshots.observed_at` later than that ID's original error timestamp:
- shard01: 6 / 6 resolved
- shard02: 6 / 6 resolved
- shard03: 7 / 7 resolved
- shard04: 3 / 3 resolved

No one-off cursor rewrite or clearing of error-journal rows was used. The retry was performed through the regular cursor worker. The global error-journal review now has 168 historical `:err` markers, of which **161** have later player-update and snapshot evidence; the remaining **seven** are the known low-boundary cases below 242336 and still require wraparound adjudication.

Four-shard read-only reconciliation after Run #201:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 155,535 | 638,968 | 3,319,311 | 0 |
| 02 | 791,820 | 155,525 | 638,534 | 3,319,327 | 0 |
| 03 | 792,013 | 155,594 | 638,668 | 3,319,343 | 0 |
| 04 | 792,020 | 155,574 | 638,690 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **622,228** | **2,554,860** | — | **0** |

The persisted shard-01 cursor keys match the five Run #201 logs: **626486 / 621756 / 617107 / 621163 / 621859**. All five full-cycle flags remain incomplete; no cursor has crossed the four-shard maximum, wrapped below 242336, and returned through the boundary.

Controller #261 / [45982767152](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45982767152) completed successfully and dispatched Run #202 / [45982866712](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45982866712). Run #202 passed its cutover gate and prepare, pinned the same source SHA, and had its five workers in progress at this checkpoint. Run #202 is the sole active writer; do not dispatch another writer manually or overlap it. This is a verified checkpoint, not full-pass completion.


## Verified Enrichment Run #202 — 2026-11-27 UTC

[Run #202 / 45982866712](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45982866712) completed successfully. The cutover gate, prepare, all five workers, and notify-controller passed. Every worker used pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. All five worker batches were in the empty-cosmetics forward-scan segment; the logs confirmed zero enriched-profile HEAD probes per worker.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 199 | 626486 → 628495 |
| 1 | 400 | 400 | 0 | 0 | 0 | 200 | 621756 → 623756 |
| 2 | 400 | 400 | 1 | 0 | 0 | 199 | 617107 → 619112 |
| 3 | 400 | 400 | 2 | 0 | 0 | 198 | 621163 → 623173 |
| 4 | 400 | 400 | 1 | 0 | 0 | 199 | 621859 → 623864 |
| **Total** | **2,000** | **2,000** | **5** | **0** | **0** | **995** | — |

Four-shard read-only reconciliation after Run #202:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 156,036 | 638,469 | 3,319,311 | 0 |
| 02 | 791,820 | 156,022 | 638,039 | 3,319,327 | 0 |
| 03 | 792,013 | 156,094 | 638,170 | 3,319,343 | 0 |
| 04 | 792,020 | 156,076 | 638,188 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **624,228** | **2,552,866** | — | **0** |

The five persisted shard-01 cursor keys match Run #202 worker logs: **628495 / 623756 / 619112 / 623173 / 623864**. All five full-cycle flags remain incomplete; no cursor has yet passed the four-shard maximum **3,319,345**, wrapped below **242336**, and advanced back through the boundary.

Controller #262 / [45984345087](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45984345087) is processing Run #202 and controls the next safe dispatch. No manual dispatch was used. The seven legacy low-boundary error-journal cases still require wraparound adjudication. This is a verified progress checkpoint, not full-pass completion.


### Forward-scan workload measured after Run #202

A read-only count using the five persisted inclusive cursor predicates (`Player.id >= cursor`) found **2,546,225 rows remaining**, all with empty cosmetics and therefore unconditional social-fetch candidates. The current split is **508,442 / 509,208 / 509,996 / 509,098 / 509,481** for workers 0–4. No populated-cosmetics rows remain ahead of the current five cursors; this count excludes the separate below-boundary wraparound pass.


## Verified Enrichment Run #203 — 2026-11-27 UTC

[Run #203 / 45985015997](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45985015997) completed successfully. The cutover gate, prepare, all five workers, and notify-controller passed. The prepare job pinned private source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Each worker's log confirmed zero enriched-profile HEAD probes; the full 600-row input window consisted of empty-cosmetics rows.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 199 | 628495 → 630505 |
| 1 | 400 | 400 | 1 | 0 | 0 | 199 | 623756 → 625766 |
| 2 | 400 | 400 | 3 | 0 | 0 | 197 | 619112 → 621127 |
| 3 | 400 | 400 | 1 | 0 | 0 | 199 | 623173 → 625178 |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 623864 → 625864 |
| **Total** | **2,000** | **2,000** | **6** | **0** | **0** | **994** | — |

Four-shard read-only reconciliation after Run #203:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 792,272 | 156,536 | 637,972 | 3,319,311 | 0 |
| 02 | 791,820 | 156,525 | 637,541 | 3,319,327 | 0 |
| 03 | 792,013 | 156,592 | 637,674 | 3,319,343 | 0 |
| 04 | 792,020 | 156,575 | 637,691 | 3,319,345 | 0 |
| **Total** | **3,168,125** | **626,228** | **2,550,878** | — | **0** |

The persisted shard-01 cursors match the worker logs: **630505 / 625766 / 621127 / 625178 / 625864**. A read-only count using the five inclusive cursor predicates found **2,544,219 forward-scan rows remaining**, all empty-cosmetics candidates, split **508,041 / 508,807 / 509,593 / 508,697 / 509,081** for workers 0–4. There are no populated-cosmetics rows ahead of the current cursors. The separate below-boundary wraparound pass remains open.

The error journal still contains 168 historical `:err` markers, of which 161 have later player-update and snapshot evidence. The 22 HTTP 502 cases from Run #199 remain resolved by the verified Run #201 retry. The seven outstanding cases are all below boundary 242336 and await wraparound fetch/A-gate adjudication.

Controller #263 / [45986445140](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45986445140) is processing Run #203 and will control the next safe dispatch. No manual dispatch was used. All five cycle flags remain incomplete; this is a verified progress checkpoint, not full-pass completion.


### Forward-scan workload measured after Run #203

The read-only inclusive cursor count (`Player.id >= cursor`) after Run #203 found **2,544,219 rows remaining**, all empty-cosmetics candidates. The five-worker split was **508,041 / 508,807 / 509,593 / 508,697 / 509,081**. There are no populated-cosmetics rows ahead of the current cursors. The below-boundary wraparound segment remains separate.


## Verified Enrichment Runs #204–205 — 2026-11-27 UTC

Runs #204 and #205 were independently verified against their cutover gates, prepare logs, all five exact worker logs, and notify-controller jobs. Both runs succeeded end to end, with all ten worker jobs and both controller-notification jobs successful. Both prepare logs pinned the same source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Run | GitHub Actions | Recorded / changed | Gone | Fetch errors | Probe 429 | Pending | Cursor ends (workers 0 / 1 / 2 / 3 / 4) |
|---:|---|---:|---:|---:|---:|---:|---|
| 204 | [45988744577](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45988744577) | 2,000 / 2,000 | 3 | 0 | 0 | 997 | 632510 / 627771 / 623132 / 627178 / 627864 |
| 205 | [45990315805](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45990315805) | 2,000 / 2,000 | 1 | 0 | 0 | 999 | 634510 / 629776 / 625132 / 629178 / 629864 |
| **Total** | **2 successful runs** | **4,000 / 4,000** | **4** | **0** | **0** | **1,996** | — |

Each worker in both runs reached its expected per-worker fetch cap of 400; all recorded candidates changed, no fetch errors or probe429s occurred, and no unexpected abort was observed. The five worker cursors persisted by Run #205 are **634510 / 629776 / 625132 / 629178 / 629864**. These match the Run #205 log summaries. The corresponding continuation controllers #264 / [45990202383](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45990202383) and #265 / [45991826575](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45991826575) both completed successfully and handed off through the guarded controller chain.

At the checkpoint after Run #205, progress state recorded `last_run_id=45990315805`, `total_runs_observed=190`, and `status=running`. Run #206 / [45993297959](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45993297959) had passed its cutover gate and prepare, pinning the same source SHA, and its five worker jobs were active. Controller #266 / [45992765078](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45992765078) was in the protected writer-window wait. Do not manually dispatch or overlap another writer. No post-Run-205 four-shard reconciliation is claimed while Run #206 is writing.

All five full-cycle flags remain incomplete. The forward scan has not reached the current maximum ID, wrapped below boundary 242336, and advanced back through it. The seven low-boundary retry/A-gate cases also remain open for wraparound adjudication. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Run #206 — 2026-11-27 UTC

[Run #206 / 45993297959](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45993297959) completed successfully. Its cutover gate, prepare job, all five workers, and notify-controller succeeded. Prepare pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 200 | 634510 → 636510 |
| 1 | 400 | 400 | 0 | 1 | 0 | 200 | 629776 → retry held |
| 2 | 400 | 400 | 2 | 0 | 0 | 198 | 625132 → 627142 |
| 3 | 400 | 400 | 0 | 0 | 0 | 200 | 629178 → 631178 |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 629864 → 631869 |
| **Total** | **2,000** | **2,000** | **2** | **1** | **0** | **998** | — |

Worker 1 recorded one HTTP 502 on worker-1 candidate. The error journal was verified as `corresponding `:err` attempt-journal entry`; its player row remains on shard04 with an old 2026-10-26 profile timestamp and no snapshot, so there is no evidence of a later successful refresh. The worker correctly retained cursor retained at pending retry, and the persisted shard-01 cursor values match every Run #206 worker log: **636510 / worker 1 held at retry cursor / 627142 / 631178 / 631869**. This ID must be retried after the ten-minute failure cooldown; do not clear the journal or move the cursor manually. It is still pending, not resolved.

Four-shard read-only reconciliation after Run #206:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 801,447 | 158,036 | 645,673 | 3,357,327 | 0 |
| 02 | 800,995 | 158,023 | 645,255 | 3,357,343 | 0 |
| 03 | 801,176 | 158,092 | 645,371 | 3,357,345 | 0 |
| 04 | 801,197 | 158,077 | 645,398 | 3,357,311 | 0 |
| **Total** | **3,204,815** | **632,228** | **2,581,697** | — | **0** |

The inclusive forward-scan workload after Run #206 is **2,575,039 rows**: **2,574,903 empty-cosmetics** and **136 populated-cosmetics**, split by worker as **514,179 / 515,067 / 515,727 / 514,845 / 515,221**. The populated-cosmetics rows are all in worker 1's window and must continue through the A-gate; they are not blindly fetched.

Controller #266 / [45992765078](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45992765078) has recorded Run #206 in `ENRICH_PROGRESS.json` (`last_run_id=45993297959`, `total_runs_observed=191`) and is still in its protected safe-writer-window wait. The next bounded pass remains controller-dispatched; do not manually dispatch or overlap census/sweep/enrich.

All five full-cycle flags remain incomplete. No cursor has passed the current max ID **3,357,345**, wrapped below boundary **242336**, and advanced back through it. The seven low-boundary cases remain open for the later wraparound phase. This is a verified progress checkpoint, not full-pass completion.


A four-shard read-only audit of all current `:err` attempt-journal entries found **169** records. For **161**, both the player row's `updated_at` and latest snapshot timestamp are later than the recorded error; **8** had no later profile evidence. These eight split into the seven legacy records below boundary 242336 and the single new Run #206 retry still held in worker 1. There were no missing player rows or mixed timestamp cases among the 169 journaled IDs. The journal is intentionally not treated as a success ledger: a later batch refresh can provide definitive profile and snapshot evidence without changing an older `:err` marker. Do not expose individual player IDs or clear unresolved error markers manually.


## Verified Enrichment Run #207 — 2026-11-27 UTC

[Run #207 / 45996795067](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45996795067) completed successfully. Its cutover gate, prepare, all five workers, and notify-controller passed. Prepare pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Worker | Recorded | Changed | Gone | Errors | Skipped | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 200 | 636510 → 640315 |
| 1 | 400 | 399 | 1 | 0 | 135 | 64 | retry-held → 633776 |
| 2 | 400 | 400 | 2 | 0 | 0 | 198 | 627142 → 629152 |
| 3 | 400 | 400 | 0 | 1 | 0 | 200 | 631178 → retry-held |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 631869 → 633869 |
| **Total** | **2,000** | **1,999** | **3** | **1** | **135** | **862** | — |

The worker-1 retry cursor from Run #206 advanced through the cooldown-expired retry window without another fetch error. The four-shard `updated_at` and snapshot comparison is still required before that earlier failed profile is formally marked recovered.

Worker 3 encountered one new HTTP 502 after its initial successful fetches. Its cursor was retained at the first unresolved candidate, and the journal records the error; this is a pending retry, not a resolved profile. The next bounded pass must retry it after the ten-minute cooldown. Do not move the cursor or clear the journal manually.

At this checkpoint, the independently verified progress file records `last_run_id=45996795067`, `total_runs_observed=192`, and `status=running`. Controller #269 / [45998290854](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45998290854) is in its protected wait for the active sweep writer to finish. Sweep Run #18 / [45997091485](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45997091485) is active, so no post-Run-207 four-shard DB reconciliation is claimed yet. The next pass remains controller-dispatched; do not manually dispatch or overlap writers.

All five full-cycle flags remain incomplete. The forward scan is still far from the current four-shard maximum, and the seven below-boundary retry/A-gate cases remain open for wraparound adjudication. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Run #208 — 2026-11-27 UTC

[Run #208 / 46002139269](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46002139269) completed successfully. The cutover gate, prepare, all five workers, and notify-controller passed. Prepare pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Worker | Recorded | Changed | Gone | Errors | Skipped | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 199 | 640315 → 643430 |
| 1 | 400 | 400 | 1 | 0 | 0 | 199 | 633776 → 635781 |
| 2 | 400 | 400 | 0 | 0 | 0 | 200 | 629152 → 631152 |
| 3 | 224 | 206 | 0 | 0 | 376 | 0 reported | retry-held → 634199 |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 633869 → 635869 |
| **Total** | **1,824** | **1,806** | **2** | **0** | **376** | **798 reported** | — |

Worker 3 did not reach the 400-fetch cap because 376 profiles were skipped by the existing A-gate; it fetched the remaining 224, changed 206, and advanced cleanly beyond its retained retry cursor. No worker reported a fetch error or probe429. All five persisted shard-01 cursors match the exact worker log ends: **643430 / 635781 / 631152 / 634199 / 635869**.

The previously unresolved above-boundary fetch errors from Runs #206 and #207 are now independently confirmed recovered: both corresponding player rows have `updated_at` and latest snapshot timestamps later than their respective `:err` journal timestamps. No individual player IDs are published. A fresh cross-shard audit found **170** current `:err` journal entries: **163** have both later player-update and snapshot evidence; the remaining **7** are all below boundary **242336**. There are no unresolved above-boundary error entries, no missing player rows, and no mixed timestamp cases. Old `:err` values are not cleared manually; subsequent profile/snapshot timestamps provide the recovery evidence.

Four-shard read-only reconciliation after Run #208:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 801,447 | 159,124 | 644,770 | 3,357,327 | 0 |
| 02 | 800,995 | 159,106 | 644,341 | 3,357,343 | 0 |
| 03 | 801,176 | 159,184 | 644,461 | 3,357,345 | 0 |
| 04 | 801,197 | 159,153 | 644,494 | 3,357,311 | 0 |
| **Total** | **3,204,815** | **636,567** | **2,578,066** | — | **0** |

The inclusive forward-scan remainder (`Player.id >= cursor`) is **2,571,094 rows**, all empty-cosmetics candidates, split by worker as **513,378 / 514,130 / 514,925 / 514,240 / 514,421**. There are no populated-cosmetics rows remaining ahead of the current cursors; populated rows in the later low-ID wrap still require the existing A-gate.

At this checkpoint, progress remained `status=running`, `last_run_id=45996795067`, `total_runs_observed=192` until the continuation controller's next reconciliation commit. Controller #270 / [46002108858](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46002108858) remains in its protected safe-writer wait. Sweep Run #18 / [45997091485](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/45997091485) completed successfully across all five shards; no sweep/enrich/census writer overlap was observed. Do not manually dispatch another writer.

All five full-cycle flags remain incomplete. No cursor has passed the current four-shard maximum **3,357,345**, wrapped below **242336**, and advanced back through the boundary. The seven low-boundary error/A-gate cases remain to be adjudicated during the full wraparound. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Runs #209–213 — 2026-11-27 UTC

Runs #209–213 were independently verified against their cutover gates, prepare logs, all five exact worker logs, and notify-controller jobs. All five runs completed successfully; all 25 worker jobs and all five notify-controller jobs passed. Every prepare log pinned private source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Run | GitHub Actions | Recorded / changed | Gone | Fetch errors | Skipped | Pending | Cursor ends (workers 0 / 1 / 2 / 3 / 4) |
|---:|---|---:|---:|---:|---:|---:|---|
| 209 | [46005328568](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46005328568) | 2,000 / 2,000 | 2 | 0 | 0 | 998 | 645430 / 637781 / 633162 / 636208 / 637874 |
| 210 | [46007006729](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46007006729) | 2,000 / 2,000 | 1 | 1 | 0 | 999 | 647435 / 642751 / 635162 / 638208 / 638179 |
| 211 | [46010227061](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46010227061) | 1,888 / 1,861 | 2 | 0 | 312 | 798 | 649440 / 644751 / 637167 / 643138 / 644125 |
| 212 | [46013908520](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46013908520) | 2,000 / 2,000 | 0 | 1 | 0 | 1,000 | 651440 / 646621 / 641392 / 645138 / 646129 |
| 213 | [46015719339](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46015719339) | 2,000 / 1,996 | 1 | 0 | 25 | 975 | 653445 / 646621 / 644087 / 647138 / 648134 |
| **Total** | **5 successful runs** | **9,888 / 9,857** | **6** | **2** | **337** | **4,770** | — |

The two HTTP 502 failures in this range were not left unresolved. Run #210 worker 4's failed ID received a later player update and snapshot at 13:49:40Z after the 13:28:12Z failure. Run #212 worker 1's failed ID received a later player update and snapshot at 14:48:48Z after the 14:23:13Z failure, during the subsequent retry pass (Run #214). The previous above-boundary 502s from Runs #206 and #207 were also independently recovered: both have later player-update and snapshot evidence. No player IDs are published.

### Full-shard checkpoint after Run #213

The following read-only counts were captured before Run #214 began writing:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 801,447 | 161,590 | 642,507 | 3,357,327 | 0 |
| 02 | 800,995 | 161,570 | 642,053 | 3,357,343 | 0 |
| 03 | 801,176 | 161,660 | 642,164 | 3,357,345 | 0 |
| 04 | 801,197 | 161,604 | 642,225 | 3,357,311 | 0 |
| **Total** | **3,204,815** | **646,424** | **2,568,949** | — | **0** |

The persisted shard-01 cursors matched the Run #213 worker log ends: **653445 / 646621 / 644087 / 647138 / 648134**. An inclusive cursor query (`Player.id >= cursor`) found **2,561,655 forward-scan rows remaining**, split by worker as **511,376 / 512,557 / 512,923 / 512,239 / 512,560**. Of these, **2,560,747** had empty cosmetics and **908** had populated cosmetics (split **123 / 444 / 100 / 129 / 112**); populated rows remain subject to the redirect/name A-gate.

A cross-shard comparison of the control-shard error journal at this checkpoint found 172 current `:err` markers. **165** already had both a later player `updated_at` and a later profile snapshot. The remaining **seven** are all below the original boundary **242336**: four empty-cosmetics candidates, two populated-cosmetics redirect/name mismatches requiring a fetch, and one populated exact-name match eligible for the A-gate skip. They remain open until the wraparound segment is completed.

### Candidate-window adjustment

Two clean workers showed that a 600-row input window can underfill the 400-fetch cap after A-gate skips: Run #208 worker 3 recorded 224 fetches with 376 skips, and Run #211 worker 4 recorded 288 fetches with 312 skips. The workflow was therefore changed from `--limit 600` to the previously used `--limit 1000` in commit [7bead144](https://github.com/imu31465/bloxd-player-search-tasks/commit/7bead144d4e7f36de22a2ca93e8d9ff631527d62). This only widens the candidate-selection window; **`--fetch-cap 400`, `--sleep 0.7`, and `--probe-workers 1` remain unchanged**, so the per-worker social-API burst and pacing are not increased. The exact-head validation workflow [#94 / 46019321022](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46019321022) passed all seven jobs, including workflow YAML, source main/runner tests, Altare tests, read-only Neon checks, session-token validation, and production gateway/login checks.

Run #214 / [46019020845](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46019020845) started at 14:47:07Z, before the 1,000-row workflow change, so it still uses the prior 600-row selection window. Its worker 1 completed the pending retry and recorded 220 successful profiles, changed 176, skipped 380, with zero errors; its cursor advanced **646621 → 649617**. The other four workers were still in progress at the time of this checkpoint. The next controller-dispatched run will use the validated 1,000-row window. Do not manually dispatch or overlap writers.

All five full-cycle flags remain incomplete. No cursor has passed the current four-shard maximum **3,357,345**, wrapped below **242336**, and advanced back through the original boundary. The seven low-boundary cases remain for wraparound adjudication. This is a verified progress checkpoint, not full-pass completion.


## Verified Enrichment Run #214 — 2026-11-27 UTC

[Run #214 / 46019020845](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46019020845) completed successfully. The cutover gate, prepare, all five workers, and notify-controller passed. Prepare pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Worker | Recorded | Changed | Gone | Errors | Skipped | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 200 | 653445 → 655445 |
| 1 | 220 | 176 | 0 | 0 | 380 | 0 | 646621 → 649617 |
| 2 | 400 | 400 | 0 | 0 | 0 | 200 | 644087 → 646087 |
| 3 | 400 | 400 | 1 | 0 | 0 | 199 | 647138 → 649143 |
| 4 | 400 | 400 | 0 | 0 | 0 | 200 | 648134 → 650134 |
| **Total** | **1,820** | **1,776** | **1** | **0** | **380** | **799** | — |

Worker 1 retried its retained Run #212 HTTP 502 candidate after the ten-minute cooldown and successfully refreshed it. The player's `updated_at` and latest snapshot are both **2026-11-27T14:48:48.566Z**, later than the original failure at 14:23:13Z. The worker completed without a new error and advanced from cursor **646621** to **649617**. This closes the last recent above-boundary HTTP 502 retry identified in Runs #206–212; the seven older unresolved records remain below boundary 242336.

All five persisted cursor keys on shard 01 were read after Run #214 and exactly match the worker logs: **655445 / 649617 / 646087 / 649143 / 650134**.

Four-shard read-only reconciliation after Run #214:

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 801,447 | 162,038 | 642,085 | 3,357,327 | 0 |
| 02 | 800,995 | 162,012 | 641,650 | 3,357,343 | 0 |
| 03 | 801,176 | 162,102 | 641,749 | 3,357,345 | 0 |
| 04 | 801,197 | 162,048 | 641,805 | 3,357,311 | 0 |
| **Total** | **3,204,815** | **648,200** | **2,567,289** | — | **0** |

The inclusive forward-scan query (`Player.id >= cursor`) found **2,559,454 rows remaining**, split by worker as **510,976 / 511,957 / 512,523 / 511,838 / 512,160**. All remaining rows currently have empty cosmetics; no populated-cosmetics rows remain ahead of the five cursors. The separate below-boundary wraparound and its seven retry/A-gate cases still remain.

The continuation controller #278 / [46020583214](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46020583214) has committed the Run #214 progress record (`last_run_id=46019020845`, `total_runs_observed=199`, `status=running`) and is waiting for the next safe writer window. The validated 1,000-row selection window is now on the default branch; Run #214 used the old 600-row window because it began before that workflow change. The next controller-dispatched enrichment batch will use `--limit 1000` while keeping the per-worker fetch cap at 400 and pacing unchanged. Do not manually dispatch or overlap writers.

All five full-cycle flags remain incomplete. No cursor has passed the current four-shard maximum **3,357,345**, wrapped below **242336**, and advanced back through the original boundary. This is a verified progress checkpoint, not full-pass completion.


## Continuation controller hardening and Run #215 launch — 2026-11-27 UTC

- The latest measured reserved-writer runs were sweep #18 (**35m52s**) and census #19 (**17m05s**). The continuation controller was hardened in commit [dbc33f1](https://github.com/imu31465/bloxd-player-search-tasks/commit/dbc33f1edaf96c62270b7fd7c3ced5d5dd14275b): controller timeout **65→90 minutes**, safe-wait deadline **60→80 minutes**, and a **five-minute arrival grace** after the reserved UTC :13 and :47 slots. The existing active/queued writer check and 15-minute pre-slot guard remain.
- Exact-head validation [#95 / 46023091933](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46023091933) passed all seven jobs on commit dbc33f1edaf96c62270b7fd7c3ced5d5dd14275b: Altare tests, merged runner tests, merged main tests, production gateway/login, live SP token, workflow YAML, and read-only Neon access.
- Run [#215 / 46023022533](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46023022533) was dispatched by controller #278 at **2026-11-27T15:13:52Z**. Its workflow revision contains `--limit 1000 --fetch-cap 400 --probe-workers 1 --sleep 0.7 --probe-retry-rounds 3 --probe-retry-wait 120`; prepare confirms source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`, matching the current private `runner` branch. Cutover and prepare passed; all five worker jobs subsequently completed successfully; see the verified Run #215 section below.
- Controller #278 dispatched exactly Run #215. Queued controller #279 and push-triggered controller #280 both completed successfully without duplicate dispatch. Run #215 must be independently audited from its five worker logs, followed by a fresh four-shard read-only reconciliation. Do not manually dispatch another writer or treat this launch checkpoint as completion.


## Verified Enrichment Run #215 — 2026-11-27 UTC

[Run #215 / 46023022533](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46023022533) completed successfully. The cutover gate, prepare, all five worker jobs, and notify-controller passed. All workers used the exact arguments `--limit 1000 --fetch-cap 400 --probe-workers 1 --sleep 0.7 --probe-retry-rounds 3 --probe-retry-wait 120`. Each worker environment and the prepare log independently confirm source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Skipped | Pending | Cursor | Duration |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 655445 → 657460 | 569s |
| 1 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 649617 → 651621 | 603s |
| 2 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 646087 → 648087 | 586s |
| 3 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 649143 → 651153 | 459s |
| 4 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 650134 → 652139 | 576s |
| **Total** | **2,000** | **2,000** | **2** | **0** | **0** | **0** | **2,998** | — | — |

All five workers reached the configured 400-fetch cap. There were no HTTP fetch errors, probe 429s, or A-gate skips. Each worker retained its remaining candidates at the next cursor. Worker setup could not statically extract the SP builder from the current Bloxd bundle and initially lacked Playwright; the browser fallback installed Chromium, captured the live value, and passed mint validation on all five workers. These were recovered setup warnings, not token failures; `ABORTED (fetch cap 400 reached)` is the expected bounded-pass stop, not a job failure. All five worker jobs and the overall workflow concluded successfully.

## Verified Enrichment Run #216 and four-shard reconciliation — 2026-11-27 UTC

[Run #216 / 46024779632](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46024779632) completed successfully. Cutover, prepare, all five worker jobs, and notify-controller passed. Each worker's invocation and environment confirm source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755` and arguments `--limit 1000 --fetch-cap 400 --probe-workers 1 --sleep 0.7 --probe-retry-rounds 3 --probe-retry-wait 120`.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Skipped | Pending | Cursor | Duration |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 657460 → 659460 | 566s |
| 1 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 651621 → 653626 | 436s |
| 2 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 648087 → 650092 | 544s |
| 3 | 400 | 400 | 0 | 1 | 0 | 0 | 600 | 651153 → 653138 | 563s |
| 4 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 652139 → 654144 | 437s |
| **Total** | **2,000** | **2,000** | **3** | **1** | **0** | **0** | **2,997** | — | — |

All five workers reached the configured 400-fetch cap; these bounded stops are expected and all GitHub jobs succeeded. Worker 3 recorded one Cloudflare HTTP 502 on the next candidate. The ID remains pending at its cursor; the error journal and player/snapshot timestamps were checked and there is no later update or snapshot proving recovery. The controller progress state has `retry_cursor=653138`, `retry_count=1` for worker 3. Keep this retry open until a later worker run successfully refreshes the row and a newer player timestamp plus snapshot confirm recovery. No player ID is published here. A complete four-shard check of the current error journal found **173** `bloxd_fetch` error markers: **165** have both a later `players.updated_at` and a later snapshot than their recorded failure time. **Eight remain unresolved**: the seven known below-boundary cases plus this new worker-3 HTTP 502. The new above-boundary failure has neither a later player update nor a snapshot, so it is not counted as recovered. All individual IDs remain private.

Every worker successfully used the browser fallback for the live SP token: Chromium capture and mint validation passed. The initial static-builder anchor and missing-Playwright messages were recovered setup warnings, not token failures.

### Four-shard read-only reconciliation after Run #216

All four Neon shards were queried after Run #216 finished and while no enrichment/census/sweep writer was active. The five persisted cursor values in shard01 meta matched the five worker logs exactly: **659460 / 653626 / 650092 / 653138 / 654144**.

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 801,447 | 163,031 | 641,177 | 3,357,327 | 0 |
| 02 | 800,995 | 163,014 | 640,749 | 3,357,343 | 0 |
| 03 | 801,176 | 163,108 | 640,828 | 3,357,345 | 0 |
| 04 | 801,197 | 163,047 | 640,899 | 3,357,311 | 0 |
| **Total** | **3,204,815** | **652,200** | **2,563,653** | **3,357,345** | **0** |

The inclusive forward scan (`Player.id >= worker cursor`, partitioned by `Player.id % 5`) now contains **2,555,452 rows**:

| Worker | Forward rows remaining |
|---:|---:|
| 0 | 510,175 |
| 1 | 511,156 |
| 2 | 511,722 |
| 3 | 511,040 |
| 4 | 511,359 |
| **Total** | **2,555,452** |

Of these forward rows, 2,555,450 have empty cosmetics and two populated-cosmetics rows remain in worker 3's partition for the A-gate/name check. There are no orphan snapshots. Compared with the post-Run #214 baseline, player count is unchanged, snapshots increased by **4,000**, and empty-cosmetics count decreased by **3,636**, matching the cosmetics-change totals from Runs #215 and #216.

The Run #214-to-Run #216 forward-count delta was verified with a single SQL comparison using both cursor sets. An earlier intermediate tally accidentally reused worker 0's Run #215 cursor instead of the Run #216 cursor; the published **2,555,452** total above is the corrected count using the persisted Run #216 cursors for every worker.

Controller #282 / [46026330457](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46026330457) has committed the Run #216 progress state and is waiting for the next safe writer window. No writer was active at this reconciliation. The next pass must remain controller-dispatched; worker 3's HTTP 502 retry is still outstanding.

All five full-cycle flags remain `wrapped=false` and `completed=false`. Every worker still needs to pass the current four-shard maximum, wrap below **242336**, and advance back through the boundary with zero pending IDs, errors, probe429s, and unresolved retry/A-gate cases. This is a verified progress checkpoint, not completion.

## Verified Enrichment Run #217 and four-shard reconciliation — 2026-11-27 UTC

[Run #217 / 46028687264](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46028687264) completed successfully. The cutover gate, prepare, all five worker jobs, and notify-controller passed. Prepare and each worker pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Worker invocation logs confirm `--limit 1000 --fetch-cap 400 --probe-workers 1 --sleep 0.7 --probe-retry-rounds 3 --probe-retry-wait 120`.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Skipped | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 659460 → 661460 |
| 1 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 653626 → 655626 |
| 2 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 650092 → 652097 |
| 3 | 400 | 399 | 0 | 0 | 0 | 2 | 598 | 653138 → 655148 |
| 4 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 654144 → 656144 |
| **Total** | **2,000** | **1,999** | **1** | **0** | **0** | **2** | **2,997** | — |

Worker 3 resumed at the cursor retained after Run #216's HTTP 502. Its Run #217 worker completed with zero fetch errors and advanced the cursor from 653138 to 655148. The corresponding player record is on shard 02; a direct four-shard lookup confirmed both `players.updated_at` and its latest `player_snapshots.observed_at` are **2026-11-27T15:53:06.530Z**, later than the 15:35:43Z failure. This is timestamp-and-snapshot evidence of recovery, not merely a successful workflow conclusion.

### Four-shard read-only reconciliation after Run #217

All writer workflows were inactive during these reads. Shard01 persisted cursor values match the Run #217 worker logs exactly: **661460 / 655626 / 652097 / 655148 / 656144**.

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 801,447 | 163,537 | 640,720 | 3,357,327 | 0 |
| 02 | 800,995 | 163,510 | 640,306 | 3,357,343 | 0 |
| 03 | 801,176 | 163,604 | 640,393 | 3,357,345 | 0 |
| 04 | 801,197 | 163,548 | 640,456 | 3,357,311 | 0 |
| **Total** | **3,204,815** | **654,199** | **2,561,875** | **3,357,345** | **0** |

The inclusive forward scan (`Player.id >= worker cursor`, partitioned by `Player.id % 5`) now contains **2,553,449 rows**, all empty-cosmetics:

| Worker | Forward rows remaining |
|---:|---:|
| 0 | 509,775 |
| 1 | 510,756 |
| 2 | 511,321 |
| 3 | 510,638 |
| 4 | 510,959 |
| **Total** | **2,553,449** |

No populated-cosmetics rows remain ahead of the five cursors. There are zero orphan snapshots. The two populated rows previously observed in worker 3's forward partition no longer appear ahead of its cursor; the Run #217 worker recorded two A-gate skips while advancing through that range.

The full current error-journal comparison checked **173** `bloxd_fetch` markers across all four data shards. **166** now have both a later player update and a later snapshot than the recorded error time. **Seven remain unresolved**, all below the original boundary **242336**; no above-boundary error remains unresolved. The seven still require the full wraparound/A-gate adjudication. Individual player IDs are intentionally omitted.

The continuation controller #283 / [46030199088](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46030199088) has committed Run #217 progress and is waiting at the protected safe-writer guard. Do not manually dispatch or overlap writers. All five worker cycles remain `wrapped=false` and `completed=false`; every cursor must pass the current max ID **3,357,345**, wrap below **242336**, and return through the boundary with zero pending work, errors, probe429s, and unresolved A-gate/retry cases. This checkpoint is not full-pass completion.

## Verified Enrichment Run #218 — 2026-11-27 UTC

[Run #218 / 46032557974](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46032557974) completed successfully. Cutover, prepare, all five workers, and notify-controller passed. Prepare pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. All five worker logs independently confirm the exact arguments `--limit 1000 --fetch-cap 400 --probe-workers 1 --sleep 0.7 --probe-retry-rounds 3 --probe-retry-wait 120`.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Skipped | Pending | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 661460 → 663465 |
| 1 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 655626 → 657641 |
| 2 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 652097 → 654097 |
| 3 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 655148 → 657168 |
| 4 | 400 | 400 | 2 | 0 | 0 | 0 | 598 | 656144 → 658169 |
| **Total** | **2,000** | **2,000** | **4** | **0** | **0** | **0** | **2,996** | — |

The controller #284 / [46034116473](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46034116473) successfully committed the Run #218 progress state and dispatched Run #219 / [46034217787](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46034217787). Run #219 is the sole active profile writer at this checkpoint. Consequently, **no Neon reconciliation after Run #218 has been performed yet**; wait for Run #219 and any subsequent writer/controller activity to finish before running four-shard read-only counts.

All five worker cycles remain incomplete. The current five-cycle criteria remain unchanged: each cursor must pass the latest cross-shard maximum player ID, wrap below 242336, and advance back through the boundary with no pending work, fetch errors, probe429s, or unresolved retry/A-gate cases. This is not full-pass completion.

## Verified Enrichment Run #219 and four-shard reconciliation — 2026-11-27 UTC

[Run #219 / 46034217787](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46034217787) completed successfully. Cutover, prepare, all five workers, and notify-controller passed. Prepare pinned source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. All worker logs independently confirm `--limit 1000 --fetch-cap 400 --probe-workers 1 --sleep 0.7 --probe-retry-rounds 3 --probe-retry-wait 120`.

| Worker | Recorded | Changed | Gone | Errors | Probe 429 | Skipped | Pending | Cursor | Elapsed |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 663465 → 665470 | 478s |
| 1 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 657641 → 659646 | 507s |
| 2 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 654097 → 656102 | 458s |
| 3 | 400 | 400 | 1 | 0 | 0 | 0 | 599 | 657168 → 659173 | 515s |
| 4 | 400 | 400 | 0 | 0 | 0 | 0 | 600 | 658169 → 660169 | 526s |
| **Total** | **2,000** | **2,000** | **3** | **0** | **0** | **0** | **2,997** | — | — |

### Four-shard read-only reconciliation after Run #219

All enrichment/census/sweep writer workflows were inactive during the following reads. The shard01 cursor metadata exactly matches all five Run #219 logs: **665470 / 659646 / 656102 / 659173 / 660169**.

| Shard | Players | Snapshots | Empty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|
| 01 | 801,447 | 164,534 | 639,814 | 3,357,327 | 0 |
| 02 | 800,995 | 164,519 | 639,399 | 3,357,343 | 0 |
| 03 | 801,176 | 164,608 | 639,481 | 3,357,345 | 0 |
| 04 | 801,197 | 164,538 | 639,549 | 3,357,311 | 0 |
| **Total** | **3,204,815** | **658,199** | **2,558,243** | **3,357,345** | **0** |

The inclusive forward query (`Player.id >= worker cursor`, partitioned by `Player.id % 5`) now finds **2,549,442 rows remaining**, split by worker: **508,973 / 509,956 / 510,520 / 509,836 / 510,157**. All remaining rows currently have empty cosmetics; no populated-cosmetics rows are ahead of any cursor. There are zero orphan snapshots.

The four-shard error-journal audit still finds **173** current `bloxd_fetch` error markers. **166** have both a later `players.updated_at` and later profile snapshot than their recorded error time. **Seven remain unresolved**, all below the original boundary **242336**; no above-boundary error remains unresolved, and all 173 have a player row. Individual IDs remain private. The seven low-boundary cases still require wraparound/A-gate adjudication (four empty-cosmetics cases, two populated redirect/name mismatches requiring fetch, and one populated exact-name case eligible for A-gate skip).

The continuation controller #285 / [46035592477](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46035592477) has committed Run #219 progress (`last_run_id=46034217787`, `total_runs_observed=204`) and is waiting at the protected safe-writer guard. Do not manually dispatch or overlap writers.

All five worker cycles remain `wrapped=false` and `completed=false`. Each cursor must pass the current four-shard maximum **3,357,345**, wrap below **242336**, and advance back through the original boundary with zero pending work, errors, probe429s, and unresolved retry/A-gate cases. This checkpoint is not full-pass completion.


## Full-profile refresh and Discord notification fixes — 2026-11-28

The normal enrichment path is journal-based full-profile refresh, not a
name/redirect A-gate. Source PR [#11](https://github.com/imu31465/bloxd-player-search/pull/11)
merged to runner at `a2d8695bc6e1d1096fbfdb23b60ba5348a860090`. Fetch when no
successful `bloxd_fetch_{id}` journal entry exists or the last success is at
least 24 hours old; recent `err`/`gone` outcomes cool down for 10 minutes.
Player name and cosmetics do not decide eligibility, and normal refresh does
not use HEAD redirect probes.

The five disjoint workers retain `--limit 1000`, `--fetch-cap 400` each,
`--sleep 0.7`, independent modulo-5 cursors, and pending-ID recovery. The
daily enrich schedule and continuation controller dispatch serialized bounded
batches through the shared writer lock. Public `sweep.yml` is manual-only
recovery; census retains its :47 UTC reservation.

The Discord-only gap was that enrich previously showed rename examples while
social sweep suppressed most non-rank field changes. Source PR
[#12](https://github.com/imu31465/bloxd-player-search/pull/12) merged to runner
at `3e0aed333a9711f2abb05643684de8d2f0605528`. Both paths now prepare safe
per-player summaries for name, name colour, cosmetics, ranks, social links,
released games, and relevant profile statistics. Social URLs and raw cosmetic
values are omitted. The shared filter suppresses stats-only changes and
rank-only changes involving only the paid `super` subscription. Source PR
[#13](https://github.com/imu31465/bloxd-player-search/pull/13) merged at
`f5883959e91f8b7a7560a52085eb5b11d8d2214e`; it applies that same filter to
both paths, logs prepared report player-count and attachment byte-count, and
adds regression tests. The webhook helper logs delivered HTTP status, missing
configuration, or request failure.

Source documentation PR [#14](https://github.com/imu31465/bloxd-player-search/pull/14)
merged at `e8cb550ec77dcb9b41f99dee20646e85f12b37fa`; it synchronizes
README_SYSTEMS with the per-player attachment format, super-only noise filter,
and webhook/report diagnostics. It changes documentation only; the runtime
code tested in Run #115 remains the same.

### Validation and live notification evidence

Candidate PR #12 validation [Run #104](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46074878509)
passed all eight jobs against the exact candidate source head, including
44 unit/SQLite tests and the PostgreSQL shard-writer integration. Post-merge
validation [Run #113](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46076359731)
checked runner SHA `63f0ee1374d24b75d971505101768006e84a90e7` and passed all
eight jobs, including 49 unit/SQLite tests and PostgreSQL writer integration.
Candidate PR #13 validation [Run #114](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46084304350)
passed against exact candidate SHA `3a789e003e9606ff1084bead39fe85e827feb2e3`,
including 53 unit/SQLite tests and PostgreSQL writer integration.
Post-merge validation [Run #115](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46084409035)
then cloned exact runner SHA `f5883959e91f8b7a7560a52085eb5b11d8d2214e`;
all eight jobs passed, including 53 unit/SQLite tests, four-shard PostgreSQL
writer tests, Altare migration tests, workflow validation, secret/Neon checks,
token validation, and production gateway health/login.

Enrich Run #239 / [46082477093](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46082477093)
ran on runner SHA `63f0ee1374d24b75d971505101768006e84a90e7` (PR #12 present,
before PR #13). All five workers reached the intended 400-fetch cap:

| Worker | Fetched / changed | Colour | Cosmetics | Name | Games | Snapshots | Gone / errors | Pending | Cursor | Time |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 / 400 | 400 | 362 | 10 | 5 | 400 | 0 / 0 | 600 | 703505 → 705505 | 404s |
| 1 | 400 / 400 | 400 | 349 | 3 | 2 | 400 | 0 / 0 | 600 | 697546 → 699546 | 423s |
| 2 | 400 / 400 | 400 | 346 | 8 | 2 | 400 | 0 / 0 | 600 | 694152 → 696152 | 557s |
| 3 | 400 / 400 | 400 | 346 | 2 | 0 | 400 | 0 / 0 | 600 | 697188 → 699188 | 444s |
| 4 | 400 / 400 | 400 | 357 | 7 | 3 | 400 | 0 / 0 | 600 | 698219 → 700219 | 441s |
| **Total** | **2,000 / 2,000** | **2,000** | **1,760** | **30** | **12** | **2,000** | **0 / 0** | **3,000** | — | — |

Categories may overlap within a player. All five workers logged **discord notify
delivered (HTTP 200)**. Each fetched 400 profiles and produced non-rank field
changes (especially name colour and cosmetics), so the new PR #12 change
report path had data to attach. PR #13 adds an explicit report-row/attachment
size log for subsequent runs so the payload itself is observable in Actions.

### Four-shard read-only reconciliation after Run #239

No profile writer was active during these reads. Worker cursor metadata on
shard01 exactly matched the five run logs.

| Shard | Players | Snapshots | Empty cosmetics | Non-empty cosmetics | Max player ID | Orphan snapshots |
|---:|---:|---:|---:|---:|---:|---:|
| 01 | 809,069 | 174,689 | 638,379 | 170,690 | 3,395,343 | 0 |
| 02 | 808,533 | 174,652 | 637,949 | 170,584 | 3,395,345 | 0 |
| 03 | 808,702 | 174,758 | 638,091 | 170,611 | 3,395,311 | 0 |
| 04 | 808,831 | 174,668 | 638,273 | 170,558 | 3,395,327 | 0 |
| **Total** | **3,235,135** | **698,767** | **2,552,692** | **682,443** | **3,395,345** | **0** |

Persisted worker cursors: **705505 / 699546 / 696152 / 699188 / 700219**.
Every cursor remains below the current maximum ID and above the initial
boundary 242336; no worker has completed its full cycle. The dataset refresh
is therefore still in progress and must not be marked completed.

**Supersession notice:** Any earlier paragraphs in this run history that describe
A-gate/name-redirect filtering, populated-cosmetics skip eligibility, HEAD
probe retry, or the seven old low-boundary A-gate classifications are historical
records of the previous runner and are no longer current acceptance rules.
The new runner fetches profiles without a name/cosmetics gate whenever the
shared success journal is absent or at least 24 hours old. Historical
`:err` markers are retried after the 10-minute failure cooldown and must be
cleared through actual fetch plus later row/snapshot evidence; do not use
redirect/name equality to waive a profile. `probe429` counts belong only to
the old implementation. New acceptance checks are per-run fetch errors,
pending candidates, successful snapshot changes, and exact cursor reconciliation.

## Verified Run batch #220–#239, post-Run #239 reconciliation, and notification PR #13 — 2026-11-28 UTC

Every workflow run #220–#239 completed successfully: each passed cutover, prepare, all five workers, and notify-controller. All five worker logs were independently inspected per run.

| Run | Run ID | Fetched / changed | Gone | Fetch errors | Legacy A-gate skips |
|---:|---:|---:|---:|---:|---:|
| 220 | [46037254278](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46037254278) | 2,000 / 2,000 | 0 | 0 | 0 |
| 221 | [46040777447](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46040777447) | 2,000 / 2,000 | 1 | 0 | 0 |
| 222 | [46042305367](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46042305367) | 2,000 / 2,000 | 2 | 0 | 0 |
| 223 | [46045199635](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46045199635) | 2,000 / 2,000 | 2 | 1 | 0 |
| 224 | [46048540678](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46048540678) | 1,972 / 1,972 | 5 | 0 | 263 |
| 225 | [46049949912](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46049949912) | 2,000 / 2,000 | 1 | 0 | 0 |
| 226 | [46052694096](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46052694096) | 2,000 / 2,000 | 1 | 0 | 0 |
| 227 | [46055813680](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46055813680) | 2,000 / 2,000 | 0 | 0 | 0 |
| 228 | [46057182565](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46057182565) | 2,000 / 2,000 | 1 | 0 | 0 |
| 229 | [46059713660](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46059713660) | 2,000 / 2,000 | 2 | 0 | 0 |
| 230 | [46062693205](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46062693205) | 2,000 / 2,000 | 2 | 0 | 0 |
| 231 | [46066610927](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46066610927) | 2,000 / 2,000 | 1 | 0 | 0 |
| 232 | [46069474495](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46069474495) | 2,000 / 2,000 | 1 | 0 | 0 |
| 233 | [46070747031](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46070747031) | 2,000 / 2,000 | 2 | 0 | 0 |
| 234 | [46073101616](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46073101616) | 2,000 / 2,000 | 2 | 0 | 0 |
| 235 | [46077097438](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46077097438) | 2,000 / 2,000 | 1 | 0 | 0 |
| 236 | [46079202986](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46079202986) | 2,000 / 2,000 | 0 | 0 | 0 |
| 237 | [46080313978](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46080313978) | 2,000 / 2,000 | 2 | 0 | 0 |
| 238 | [46081380606](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46081380606) | 2,000 / 2,000 | 1 | 0 | 0 |
| 239 | [46082477093](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46082477093) | 2,000 / 2,000 | 0 | 0 | 0 |
| **Total** | **20 successful runs** | **39,972 / 39,972** | **27** | **1** | **263** |

Runs #220–234 used the previous source runner SHA `b6af77e8e91c4cce515eb9ec05bf31df8a094755`. Run #235–239 used `63f0ee1374d24b75d971505101768006e84a90e7`, which includes the full-profile eligibility change (PR #11) and field-level Discord reports (PR #12). Run #224 worker 1 was below the 400-fetch cap because the old implementation skipped 263 candidates; it fetched and changed 372 profiles. Run #223 worker 1 had one Cloudflare HTTP 502 at its retained cursor. Run #224 resumed that exact cursor, and a four-shard lookup confirmed a later player update and latest snapshot at **2026-11-27T18:20:26.521Z**, proving recovery after the 17:56:02Z failure. There is no remaining above-boundary fetch error.

Across Runs #235–239, all 25 worker log entries recorded **discord notify delivered (HTTP 200)**. Each worker produced non-rank profile-field updates; Run #239 alone reported 2,000 name-colour, 1,760 cosmetics, 30 name, and 12 released-games changes (categories can overlap). The notification status is now observable, and live delivery for these runs is confirmed.

### Current source runner and notification noise filter

Source PR [#13](https://github.com/imu31465/bloxd-player-search/pull/13) merged to `runner` at **`f5883959e91f8b7a7560a52085eb5b11d8d2214e`**. It applies one shared policy to enrich and social sweep: suppress statistics-only updates and rank-only churn involving only `super`; preserve non-super rank changes and all meaningful non-rank profile changes. It also logs the prepared report player count and attachment byte count before webhook delivery. This is notification-only; fetch eligibility, pacing, concurrency, database writes, cursors, and snapshots are unchanged.

Exact candidate validation Run #114 passed all eight jobs. Post-merge validation [Run #115](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46084409035) passed all eight jobs, including 53 unit/SQLite tests, PostgreSQL writer integration, Altare migration tests, workflow YAML, read-only Neon/secrets, token validation, and production gateway checks. The merged-runner test log includes regression tests for statistics-only suppression, super-only rank suppression, non-super rank notification, and non-rank changes alongside super churn. The live production verification requested here was completed by Runs #240–246 below: all seven prepare jobs pinned the subsequent documentation-only runner SHA, all 35 worker logs recorded report counts and attachment sizes, and every webhook delivery returned HTTP 200.

### Four-shard read-only reconciliation after Run #239

All enrich/census/sweep writer workflows were inactive during these reads. The shard01 persisted cursor values exactly match all five Run #239 worker logs: **705505 / 699546 / 696152 / 699188 / 700219**.

| Shard | Players | Snapshots | Empty cosmetics | Non-empty cosmetics | Max player ID | Orphan snapshots |
|---:|---:|---:|---:|---:|---:|---:|
| 01 | 809,069 | 174,689 | 638,379 | 170,690 | 3,395,343 | 0 |
| 02 | 808,533 | 174,652 | 637,949 | 170,584 | 3,395,345 | 0 |
| 03 | 808,702 | 174,758 | 638,091 | 170,611 | 3,395,311 | 0 |
| 04 | 808,831 | 174,668 | 638,273 | 170,558 | 3,395,327 | 0 |
| **Total** | **3,235,135** | **698,767** | **2,552,692** | **682,443** | **3,395,345** | **0** |

Using the Run #239 cursors, the inclusive forward scan (`Player.id >= worker cursor`, partitioned by `Player.id % 5`) contains **2,539,764 rows**, split **507,030 / 508,038 / 508,585 / 507,908 / 508,203**. All forward rows currently have empty cosmetics; no populated-cosmetics rows remain ahead of the five cursors. There are zero orphan snapshots.

A fresh comparison of the full error journal found **174** current `bloxd_fetch` `:err` markers. **167** have both a later player `updated_at` and later snapshot than the recorded error timestamp. **Seven remain unresolved**, all below the original boundary **242336**; no above-boundary errors remain unresolved, and all markers correspond to an existing player row. Keep individual IDs private. These seven old low-boundary cases must be resolved through the new journal-only fetch policy after wraparound; their prior A-gate classifications are historical and cannot be used to skip them.

All five worker cycles remain `wrapped=false` and `completed=false`. Their cursors have not passed the current four-shard maximum **3,395,345**, wrapped below **242336**, and advanced back through the boundary. This is a verified checkpoint, not full-pass completion. Controller #311 / [46083448179](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46083448179) remains the owner of the next continuation; no manual dispatch or overlapping writer is permitted.

## Live profile-change notification verification — Runs #240–247, 2026-11-28

The first post-PR #13 production batches used the exact merged runner source
SHA `e8cb550ec77dcb9b41f99dee20646e85f12b37fa`. The prepare jobs for Runs
[#240](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46084883098),
[#241](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46085879151),
[#242](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46086941637),
[#243](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46087908032),
[#244](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46090197347),
[#245](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46091149635),
and [#246](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46091929291)
and [#247](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46092864096)
all pinned that exact SHA. All eight runs completed cutover, prepare, five
worker jobs, and notification/controller handoff successfully. Each worker used
`--limit 1000 --sleep 0.7 --fetch-cap 400`; no removed probe arguments or
probe429 activity appeared.

Across these eight bounded runs, the 40 workers recorded **16,000 successful
profile fetches** and **15,274 tracked-profile changes/snapshots**. Field
change counts were **15,274 name-colour**, **13,592 cosmetics**, **326 name**,
**161 released-game**, and **1 rank** changes (categories can overlap).
Remaining fetched profiles were unchanged in tracked display fields; a successful full fetch
still refreshes the player record and play statistics.

Most importantly, every one of the 40 worker logs printed a prepared
`profile_changes_*.txt` report count and attachment byte size, followed by
`discord notify delivered (HTTP 200)`. The reports included 15,274 per-player
entries in total. This confirms the notification change is live, not just
passing unit tests. Social URLs and raw cosmetic values remain redacted.
Stats-only and super-only rank churn remain filtered.

One Cloudflare HTTP 502 occurred in Run #244 on shard 4 at the retained cursor.
Run #245 preserved the cursor while the 10-minute failure cooldown was still
active. Run #246 revisited the same cursor after cooldown, had zero fetch
errors, and advanced from 708594 to 710599; the retry no longer blocks progress.
The expected fetch-cap stops and approximately 599–600 pending rows per worker
are intentional bounded continuation, not failed runs.

Run #247 / [46092864096](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46092864096)
completed successfully. Its prepare job pinned source SHA
`e8cb550ec77dcb9b41f99dee20646e85f12b37fa`; all five workers reached the
intentional fetch cap with zero fetch errors and zero probe429. The worker
fetch/changed/snapshot counts were 400/400/400, 400/400/400, 400/400/400,
400/400/400, and 400/399/399. All five per-player report attachments were
prepared (69,476 / 73,425 / 69,975 / 72,616 / 70,716 bytes) and all five
webhook posts returned HTTP 200. Cursor ends (workers 0–4):
**721515 / 715556 / 712162 / 715203 / 712599**. One player was gone; no fetch
error occurred.

Controller #319 / [46093718093](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46093718093)
has already committed Run #247 to `ENRICH_PROGRESS.json`
(`last_run_id=46092864096`, `total_runs_observed=232`) and is waiting at the
protected writer-window guard. Do not manually dispatch or overlap a writer.
The latest four-shard Neon reconciliation remains the Run #239 checkpoint
above; no DB reads are allowed while controller #319 or another writer is
active. All five worker cycles remain incomplete and the initial full refresh
is still in progress.

After Run #247, source `runner` received documentation-only updates to
`README_SYSTEMS.md`; the current exact branch head is
`e615eb86c7e83935dc86dba30018141cbc819889`. These commits corrected the
current cutover, workflow, notification, and active four-shard documentation;
no application, fetch, rate, cursor, snapshot, or notification code changed.
The next prepare job should pin this documentation-only head.

## Verified Enrichment Run #248 and four-shard reconciliation — 2026-11-28 UTC

[Run #248 / 46095308447](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46095308447) completed successfully. Cutover, prepare, all five workers, and notify-controller passed. Prepare and every worker pinned the exact current source runner SHA **`e615eb86c7e83935dc86dba30018141cbc819889`**. The source branch changes since the prior runtime SHA `e8cb550ec77dcb9b41f99dee20646e85f12b37fa` are documentation-only in `README_SYSTEMS.md`; the diff contains no runtime file changes. The task workflow used `--limit 1000 --sleep 0.7 --fetch-cap 400`, with no probe arguments.

| Worker | Fetched / changed / snapshots | Gone | Errors | Skipped | Pending | Colour | Cosmetics | Name | Games | Report rows | Attachment bytes | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 360 | 15 | 4 | 400 | 70,355 | 721515 → 723515 |
| 1 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 345 | 5 | 2 | 400 | 65,274 | 715556 → 717556 |
| 2 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 353 | 6 | 8 | 400 | 69,277 | 712162 → 714162 |
| 3 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 348 | 6 | 2 | 400 | 64,931 | 715203 → 717203 |
| 4 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 362 | 7 | 9 | 400 | 70,363 | 712599 → 714604 |
| **Total** | **2,000 / 2,000 / 2,000** | **0** | **0** | **0** | **3,000** | **2,000** | **1,768** | **39** | **25** | **2,000** | **340,200** | — |

Field categories can overlap within a player. All five workers logged prepared per-player change reports with nonzero row and attachment counts, then **discord notify delivered (HTTP 200)**. This verifies the post-PR #13 notification filter and report-size instrumentation live on the exact current runner. All 2,000 successful fetches changed tracked profile fields.

### Four-shard read-only reconciliation after Run #248

The Run #248 writer had completed successfully. At the start of these reads there were no active or queued enrich/census/sweep writers; continuation controller #320 was waiting in its protected writer-window guard and had not dispatched another writer. All four shards were queried read-only.

| Shard | Players | Snapshots | Empty cosmetics | Non-empty cosmetics | Max player ID | Orphan snapshots |
|---:|---:|---:|---:|---:|---:|---:|
| 01 | 809,069 | 179,006 | 634,536 | 174,533 | 3,395,343 | 0 |
| 02 | 808,533 | 178,971 | 634,138 | 174,395 | 3,395,345 | 0 |
| 03 | 808,702 | 179,079 | 634,215 | 174,487 | 3,395,311 | 0 |
| 04 | 808,831 | 178,985 | 634,443 | 174,388 | 3,395,327 | 0 |
| **Total** | **3,235,135** | **716,041** | **2,537,332** | **697,803** | **3,395,345** | **0** |

Shard01's persisted cursor metadata exactly matches the five Run #248 worker logs: **723515 / 717556 / 714162 / 717203 / 714604**.

The inclusive forward scan (`Player.id >= worker cursor`, partitioned by `Player.id % 5`) contains **2,522,483 rows**, split by worker **503,430 / 504,437 / 504,983 / 504,306 / 505,327**. Every forward row currently has empty cosmetics; no populated-cosmetics row remains ahead of a cursor. There are zero orphan snapshots.

The current cross-shard `bloxd_fetch` error journal has **175** `:err` markers. **168** have both a later player `updated_at` and later profile snapshot than the recorded error time. **Seven remain unresolved**, all below the original boundary **242336**; there are zero unresolved above-boundary markers and zero missing player rows. Individual IDs are private. The additional Run #244 HTTP 502 at cursor 708594 is now confirmed recovered: the corresponding shard04 player update and latest snapshot are both **2026-11-28T01:14:00.441506Z**, later than the **2026-11-28T00:54:55.321691Z** error. The seven old low-boundary cases remain for actual journal-only retry after wraparound; historical A-gate classifications cannot exempt them.

Controller #320 / [46096067319](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46096067319) has committed Run #248 progress (`last_run_id=46095308447`, `total_runs_observed=233`) and is waiting at the protected writer-window guard. No next writer was active or queued during the reads. Do not manually dispatch or overlap writers.

All five worker cycles remain `wrapped=false` and `completed=false`. The cursors remain below the current four-shard maximum **3,395,345** and have not wrapped below **242336**. This checkpoint is not full-pass completion.

## Verified Enrichment Runs #250–#270 — 2026-11-28 UTC

All 21 enrichment runs completed successfully, each with a successful cutover gate, prepare, all five workers, and notify-controller handoff. Every prepare job and every worker log pinned exact source runner SHA `e615eb86c7e83935dc86dba30018141cbc819889`. The source changes after the PR #13 runtime commit are README_SYSTEMS.md documentation-only changes. Every worker used `--limit 1000 --sleep 0.7 --fetch-cap 400`; no legacy probe arguments were present.

| Run | Run ID | Tracked changes / snapshots | Gone | Fetch errors | Cooldown skips |
|---:|---:|---:|---:|---:|---:|
| 250 | [46097038535](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46097038535) | 2,000 | 0 | 0 | 0 |
| 251 | [46098018861](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46098018861) | 2,000 | 1 | 1 | 0 |
| 252 | [46100192822](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46100192822) | 1,761 | 1 | 0 | 0 |
| 253 | [46101508013](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46101508013) | 2,000 | 1 | 1 | 0 |
| 254 | [46102508777](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46102508777) | 1,839 | 0 | 0 | 1 |
| 255 | [46104882926](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46104882926) | 1,601 | 0 | 0 | 0 |
| 256 | [46105640279](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46105640279) | 1,999 | 0 | 0 | 0 |
| 257 | [46106341720](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46106341720) | 2,000 | 1 | 0 | 0 |
| 258 | [46107279216](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46107279216) | 2,000 | 3 | 1 | 0 |
| 259 | [46109500253](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46109500253) | 1,997 | 1 | 0 | 0 |
| 260 | [46110338527](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46110338527) | 2,000 | 0 | 1 | 0 |
| 261 | [46111196985](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46111196985) | 1,806 | 3 | 1 | 1 |
| 262 | [46112062103](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46112062103) | 1,208 | 0 | 0 | 0 |
| 263 | [46114053575](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46114053575) | 1,999 | 0 | 0 | 0 |
| 264 | [46114861621](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46114861621) | 2,000 | 3 | 0 | 0 |
| 265 | [46115700027](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46115700027) | 2,000 | 0 | 1 | 0 |
| 266 | [46116576627](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46116576627) | 1,791 | 0 | 0 | 1 |
| 267 | [46118640825](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46118640825) | 1,601 | 0 | 0 | 0 |
| 268 | [46119460346](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46119460346) | 1,999 | 1 | 0 | 0 |
| 269 | [46120335900](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46120335900) | 2,000 | 2 | 1 | 0 |
| 270 | [46121203831](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46121203831) | 1,634 | 0 | 0 | 0 |
| **Total** | **21 successful runs** | **39,235** | **17** | **7** | **3** |

All **105/105 worker jobs** printed a nonzero per-player change-report row count and attachment byte count, followed by **Discord webhook HTTP 200**. This verifies the PR #13 notification reporting/filter implementation in production throughout this batch; no delivery failure or HTTP429 appeared. The seven HTTP502s were transient profile fetch failures. Each subsequently had a later run re-enter its retained cursor and progress beyond it without a new error: #251→#252; #253 remained held during cooldown in #254 and moved in #255; #258→#259; #260 remained held in #261 and moved in #262; #261→#262; #265 remained held in #266 and moved in #267; #269→#270. These are cursor-level retry confirmations only; the next no-writer Neon reconciliation must independently verify later `players.updated_at` and later latest snapshot for all seven before marking them recovered.

Run #270 / [46121203831](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46121203831) completed successfully. Its exact worker cursors (workers 0–4) are **764780 / 759801 / 754002 / 759283 / 755704**; the worker summaries report pending 600 / 600 / 600 / 600 / 600. All five remain in the forward pass; every worker cycle is still `wrapped=false` / `completed=false`.

### Continuation and reconciliation boundary

Historical checkpoint immediately after Run #270: controller #345 / [46121996013](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46121996013) was waiting at the protected census/sweep writer guard and owned continuation. It has since completed and dispatched later runs; see the Runs #271–#273 section below for the current continuation state.

The latest full four-shard database reconciliation remains the verified post-Run #248 checkpoint documented above. Do not treat cursor movement as database reconciliation. After controller #345 dispatches and the next run plus progress handoff finish, wait for a no-writer/no-controller window, then re-read all four shards, compare persisted cursors, count current forward rows, and verify the seven HTTP502 recoveries against both player and snapshot timestamps. Refresh the progress note only from the latest JSON blob SHA and preserve all controller-owned cursor, cycle, and last-run fields.

The first full refresh is not complete: no worker has yet crossed the current database maximum, wrapped below 242336, and advanced back through that boundary. Keep `ENRICH_PROGRESS.json` status as running until all five strict cycle conditions and the final all-shard acceptance checks pass.


## Verified Enrichment Runs #271–#272 — 2026-11-28 UTC

Both runs completed successfully with cutover, prepare, all five workers, and notify-controller. All ten worker logs and both prepare logs pinned the exact runner SHA `e615eb86c7e83935dc86dba30018141cbc819889`. Every worker used `--limit 1000 --sleep 0.7 --fetch-cap 400`, generated a per-player report, and delivered its webhook with HTTP 200.

| Run | Run ID | Worker fetched / changed / snapshots | Gone | Errors | Skips | Cursor ends (workers 0–4) |
|---:|---:|---:|---:|---:|---:|---|
| 271 | [46123210794](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46123210794) | 2,000 / 2,000 / 2,000 | 0 | 0 | 0 | 766780 / 761806 / 756002 / 761283 / 757709 |
| 272 | [46124102837](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46124102837) | 2,000 / 2,000 / 2,000 | 0 | 0 | 0 | 768780 / 763821 / 758002 / 763308 / 759709 |

Across these runs the ten attachments contained 4,000 player rows and 685,276 bytes. Name-colour changes: 4,000; cosmetics: 3,836; names: 35; released games: 25; ranks: 1 (one rank row in worker 2 of Run 272; field categories can overlap). All runs stopped at the expected fetch cap with 600 pending per worker. No probe stage or probe429 activity appeared.

Historical first observation: Run #273 / [46124994080](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46124994080) had just been dispatched by controller #347 / [46124923400](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46124923400); prepare had passed and workers were entering refresh. Its completed worker logs and exact results are recorded in the later 'Verified Enrichment Run #273' section below.

## Final acceptance guard in continuation controller

Commit [43472a5](https://github.com/imu31465/bloxd-player-search-tasks/commit/43472a5a2320bd5d9f6b4991fdd8ba8be6e9c94a) updates `.github/workflows/enrich-continuation.yml`: five worker summaries reaching their cursor-cycle conditions no longer self-certify `status=completed`. The controller instead records `status=final_verification_required`, retains the cycle results, and stops automatic dispatch. The planner must independently verify the final four-shard database state, matching persisted cursors, zero orphan snapshots, historical fetch-error recovery via later player and snapshot timestamps, no active/queued writers, exact runner validation, and successful report delivery before setting `completed`.

The push-triggered safety validation controller #348 / [46125577047](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46125577047) completed successfully while Run #273 was active. It detected the in-progress writer and skipped catch-up/dispatch; no duplicate writer was started.

At this checkpoint the last committed structured progress is Run #272 / `last_run_id=46124102837`, `total_runs_observed=257`. All five cycles remain `wrapped=false` and `completed=false`. The last database-wide reconciliation is still the post-Run #248 read-only checkpoint above. Do not mark the current dataset complete based on the worker cursor summaries alone.


## Verified Enrichment Run #273 and active Run #274 — 2026-11-28 UTC

Run #273 / [46124994080](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46124994080) completed successfully. Cutover, prepare, all five workers and notify-controller passed. Prepare and every worker pinned exact runner SHA e615eb86c7e83935dc86dba30018141cbc819889; all workers used --limit 1000 --sleep 0.7 --fetch-cap 400.

| Worker | Fetched / changed / snapshots | Gone | Errors | Skipped | Pending | Colour | Cosmetics | Name | Games | Report rows | Attachment bytes | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 / 400 / 400 | 1 | 0 | 0 | 599 | 400 | 386 | 5 | 3 | 400 | 69,702 | 768780 → 770785 |
| 1 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 389 | 11 | 6 | 400 | 72,647 | 763821 → 765821 |
| 2 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 381 | 0 | 1 | 400 | 65,595 | 758002 → 760002 |
| 3 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 390 | 8 | 5 | 400 | 73,473 | 763308 → 765323 |
| 4 | 400 / 400 / 400 | 1 | 0 | 0 | 599 | 400 | 379 | 7 | 10 | 400 | 68,741 | 759709 → 761719 |
| **Total** | **2,000 / 2,000 / 2,000** | **2** | **0** | **0** | **2,998** | **2,000** | **1,925** | **31** | **25** | **2,000** | **350,158** | — |

Field categories can overlap. All five prepared reports were non-empty and all five Discord deliveries returned HTTP 200. No probe429 stage or unexpected fetch errors occurred. The two gone profiles are handled as expected and are not fetch errors.

Controller #349 / [46125834959](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46125834959) processed Run #273 successfully, committed progress (last_run_id=46124994080, total_runs_observed=258), passed its safe-writer guard and dispatched Run #274 / [46125889821](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46125889821). Run #274's cutover and prepare passed; prepare pinned the same exact runner SHA. Five worker jobs had entered their refresh step after token resolution at the latest check. Do not query Neon until Run #274, its progress controller, and all writers are idle.

All five cycles remain wrapped=false / completed=false. The database-wide checkpoint is still the verified post-Run #248 reconciliation; no post-Run #273 Neon queries were run because Run #274 is active.


## Verified Enrichment Run #274 and four-shard reconciliation — 2026-11-28 UTC

[Run #274 / 46125889821](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46125889821) completed successfully. Cutover, prepare, all five workers, and notify-controller passed. Prepare and every worker pinned exact source runner SHA `e615eb86c7e83935dc86dba30018141cbc819889`. Every worker used `--limit 1000 --sleep 0.7 --fetch-cap 400`; no obsolete probe arguments or probe429 stage appeared.

| Worker | Fetched / changed / snapshots | Gone | Errors | Skipped | Pending | Colour | Cosmetics | Name | Games | Report rows | Attachment bytes | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 391 | 5 | 2 | 400 | 70,020 | 770785 → 772785 |
| 1 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 391 | 10 | 4 | 400 | 70,225 | 765821 → 767821 |
| 2 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 380 | 5 | 6 | 400 | 69,388 | 760002 → 762017 |
| 3 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 385 | 4 | 2 | 400 | 67,478 | 765323 → 767323 |
| 4 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 380 | 1 | 2 | 400 | 67,084 | 761719 → 763729 |
| **Total** | **2,000 / 2,000 / 2,000** | **0** | **0** | **0** | **3,000** | **2,000** | **1,927** | **25** | **16** | **2,000** | **344,195** | — |

All five per-player reports had 400 rows with nonzero attachment bytes, and all five Discord webhook deliveries returned HTTP 200. Field categories can overlap. Run #274's database write was independently confirmed: after the run start, 2,000 player rows and 2,000 snapshots were created/updated across the four physical shards (shard counts 504 / 497 / 500 / 499), matching the worker log total.

### Four-shard read-only reconciliation after Run #274

The audit ran after Run #274 and its notify-controller completed, with no active or queued enrich/census/sweep writer. Continuation controller #350 was in its protected safe-writer-window wait and had not dispatched another writer. No SQL mutation was performed.

| Shard | Players | Snapshots | Empty cosmetics | Non-empty cosmetics | Max player ID | Orphan snapshots |
|---:|---:|---:|---:|---:|---:|---:|
| 01 | 818,243 | 191,328 | 632,497 | 185,746 | 3,433,345 | 0 |
| 02 | 817,695 | 191,277 | 632,141 | 185,554 | 3,433,311 | 0 |
| 03 | 817,823 | 191,383 | 632,107 | 185,716 | 3,433,327 | 0 |
| 04 | 817,987 | 191,288 | 632,347 | 185,640 | 3,433,343 | 0 |
| **Total** | **3,271,748** | **765,276** | **2,529,092** | **742,656** | **3,433,345** | **0** |

Shard01's five persisted meta cursors exactly match Run #274's worker logs: **772785 / 767821 / 762017 / 767323 / 763729**.

The inclusive forward scan (`Player.id >= worker cursor`, partitioned by `id % 5`) contains **2,509,840 rows**, split by workers 0–4 as **500,915 / 501,722 / 502,734 / 501,630 / 502,839**. Every forward row currently has empty cosmetics; no populated-cosmetics rows remain ahead of any worker cursor. There are **zero orphan snapshots**. The current maximum player ID across the four shards is **3,433,345**.

The post-Run #248 snapshot baseline was 716,041; the post-Run #274 total is 765,276, a net increase of **49,235**. This exactly matches the independently audited tracked-change/snapshot totals after Run #248: Run #249 2,000; Runs #250–270 39,235; Runs #271–272 4,000; Run #273 2,000; Run #274 2,000. This cross-check confirms those per-player tracked changes persisted as database snapshots.

The shared error journal has **182 current `:err` markers**. For **175**, both `players.updated_at` and the latest `player_snapshots.observed_at` are later than the recorded error timestamp. **Seven remain unresolved**, all below the original boundary **242336**; no above-boundary markers remain unresolved, and all 182 markers correspond to an existing player. Keep individual IDs private. Importantly, all seven transient HTTP 502 failures from Runs #251, #253, #258, #260, #261, #265 and #269 were independently verified recovered by both later player and snapshot timestamps. Their subsequent cursor advances are corroborated by database evidence.

Controller #350 / [46126735753](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46126735753) has committed Run #274 progress (`last_run_id=46125889821`, `total_runs_observed=259`) and is currently waiting in the protected writer-window guard. At the checkpoint after this reconciliation, no writer was active or queued and no next enrichment run had been dispatched. Do not dispatch manually.

All five worker cycles remain `wrapped=false` and `completed=false`. Their cursors are still far below the current maximum **3,433,345** and have not wrapped below **242336** and advanced back through the boundary. The seven below-boundary error markers still require actual journal-only retry after wraparound. This is a verified progress checkpoint, not full-pass completion. The full-pass controller now stops at `final_verification_required` rather than setting `completed` from worker summaries alone; only independent final acceptance can authorize completion.


## Census arrival grace hardening and active Run #275 — 2026-11-28 UTC

The continuation controller had a five-minute post-:47 UTC census-arrival grace. Actual scheduled census Run #21 / [46100544717](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46100544717) was created at 02:57:35Z despite its :47 cron slot, a 10m35s delay. The old five-minute grace could therefore have admitted an enrichment continuation before that delayed writer appeared.

The controller guard was corrected in commit [f6878bd](https://github.com/imu31465/bloxd-player-search-tasks/commit/f6878bd1660d5fc81303eed6ffc3b8521f81b285): the *post-slot* arrival grace is now 15 minutes; the pre-slot margin remains 15 minutes. Shared writer concurrency remains `player-search-writers` with `cancel-in-progress=false`.

Validation Run #117 / [46127608219](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46127608219) passed all eight jobs. Its scheduled-runner validation pinned exact source SHA `e615eb86c7e83935dc86dba30018141cbc819889`, verified the full-profile journal gate and per-player notification behavior, passed 53 unit/SQLite tests and four-shard PostgreSQL writer integration. Workflow YAML, merged main, Altare migration, secret/Neon, token and gateway checks also passed.

Controller #350 / [46126735753](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46126735753) had already loaded the previous five-minute guard and dispatched Run #275 / [46127792729](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46127792729). This run is the sole active writer. Its cutover and prepare passed; prepare pinned exact runner SHA `e615eb86c7e83935dc86dba30018141cbc819889`; all five worker jobs entered their refresh steps after successful token resolution. Do not query Neon or manually dispatch another writer until Run275 and its progress controller complete, and any delayed census writer is no longer active/queued.

Push-triggered controller #351 / [46127608216](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46127608216) was queued behind #350 in the non-cancelling controller concurrency group, then completed successfully. It detected Run275 already active and skipped catch-up/requeue/dispatch, so it did not create a duplicate. Future controller runs load the corrected 15-minute post-slot grace.

All five full-pass cycles remain wrapped=false/completed=false. The most recent independent all-shard DB checkpoint is post-Run274 above; Run275 still requires its worker-log and subsequent DB reconciliation.


## Verified Enrichment Run #275 and active Run #276 — 2026-11-28 UTC

[Run #275 / 46127792729](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46127792729) completed successfully. Cutover, prepare, all five worker jobs and notify-controller passed. Prepare and all five workers pinned exact source runner SHA `e615eb86c7e83935dc86dba30018141cbc819889`. Each worker used `--limit 1000 --sleep 0.7 --fetch-cap 400`; no deprecated probe arguments or probe429 stage appeared.

| Worker | Fetched / changed / snapshots | Gone | Errors | Skipped | Pending | Colour | Cosmetics | Name | Games | Rank | Report rows | Attachment bytes | Cursor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 392 | 11 | 6 | 1 | 400 | 72,487 | 772785 → 774785 |
| 1 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 384 | 7 | 6 | 0 | 400 | 70,464 | 767821 → 769821 |
| 2 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 381 | 4 | 4 | 0 | 400 | 67,718 | 762017 → 764037 |
| 3 | 400 / 400 / 400 | 1 | 0 | 0 | 599 | 400 | 387 | 8 | 2 | 0 | 400 | 70,765 | 767323 → 769328 |
| 4 | 400 / 400 / 400 | 0 | 0 | 0 | 600 | 400 | 389 | 6 | 5 | 0 | 400 | 72,236 | 763729 → 765734 |
| **Total** | **2,000 / 2,000 / 2,000** | **1** | **0** | **0** | **2,999** | **2,000** | **1,933** | **36** | **23** | **1** | **2,000** | **353,670** | — |

The rank count is a single non-super rank change; field categories may overlap. All five reports had 400 rows and nonzero attachment bytes, and all five Discord webhook deliveries returned HTTP 200. The single gone profile did not block the remaining work.

Controller #352 / [46128572498](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46128572498) processed Run275, committed progress (`last_run_id=46127792729`, `total_runs_observed=260`), passed the 15-minute post-census arrival guard and dispatched Run #276 / [46128617736](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46128617736) at 09:02:59Z. Run276's cutover and prepare passed; prepare pinned the same exact runner SHA. Five worker jobs entered Drip refresh after token resolution. Run276 is the only active writer; do not query Neon or manually dispatch another writer until it and its controller complete.

All five worker cycles remain `wrapped=false` / `completed=false`. The last independent four-shard DB checkpoint remains post-Run274. Run275's worker results are recorded here, but no new database reconciliation was performed because Run276 was already active.



## Historical Runs #276–#278 and profile-fetch journal discovery — 2026-11-28 (resolved by PR #17 on 2026-11-29)

Runs #276 / [46128617736](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46128617736), #277 / [46129396193](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46129396193), and #278 / [46130308404](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46130308404) all completed successfully. Each passed cutover, prepare, five workers, and notify-controller. The prepare and worker jobs used source runner SHA `e615eb86c7e83935dc86dba30018141cbc819889` and arguments `--limit 1000 --sleep 0.7 --fetch-cap 400`; no legacy probe flags or probe429 stage appeared.

Across these three runs: **6,000 successful profile fetches**, **6,000 tracked profile changes/snapshots**, **3 gone**, **0 fetch errors**, **0 skips**, and **8,997 pending** for the next bounded passes. Field changes (categories overlap): colour **6,000**, cosmetics **5,778**, names **91**, released games **58**. All 15 per-player report attachments were prepared, totalling **6,000 rows / 1,051,594 bytes**, and all 15 webhook deliveries returned **HTTP 200**.

Worker cursor ends (workers 0–4):
- Run #276: **776785 / 771821 / 766047 / 771328 / 767734**
- Run #277: **778790 / 773826 / 768047 / 773328 / 769739**
- Run #278: **780790 / 775826 / 770047 / 775333 / 771744**

Run #278's exact worker results are in its Actions logs. Controller #354 / [46130272940](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46130272940) is at the protected census/sweep writer-window guard, and controller #356 / [46131143231](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46131143231) is pending behind it. ENRICH_PROGRESS remains controller-owned at Run #277 / `last_run_id=46129396193`, `total_runs_observed=262`; its latest worker cursors match Run #277 above. Do not edit that file or query Neon while either controller remains active. The most recent all-four-shard database reconciliation remains the post-Run #274 checkpoint; no reconciliation was performed after #274 because a writer/controller was active. All five cycles remain `wrapped=false` and `completed=false`.

### Historical source correctness finding — successful journal outcomes (resolved by PR #17)

Reviewing the exact live source runner uncovered that `tools/enrich_profiles.py` writes `:err` and `:gone` attempt-journal outcomes but does not write `:ok` after successful full-profile fetches. Eligibility is journal-only, so the promised 24-hour success cooldown is not actually established for successful enrich fetches. The first cursor wrap could therefore re-fetch successful profiles. The current cursors have not reached the wrap boundary yet; this must be fixed before the first wrap.

PR #16, [Persist successful full-profile fetch journal outcomes](https://github.com/imu31465/bloxd-player-search/pull/16), is based on the current runner base `5ecd484fd0ae1524992dead43fba99b629165c12` and proposes:
- queue `:ok`, `:err`, and `:gone` attempt results and persist them in one control-shard transaction before cursor advancement;
- fail closed if journal or cursor persistence fails;
- keep malformed profile responses pending as retryable errors;
- test the control-shard journal transaction and four-shard PostgreSQL behavior.

At the 2026-11-28 checkpoint, candidate PR #16 head `a711f6fced9d1e7b3fa34d9181c57d9214dae3f3` passed exact-head public validation Run #3 / [46131853522](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46131853522): compileall, **59 unit/SQLite tests**, and four-disposable-PostgreSQL-shard writer integration. Native private-source attempts failed before any test step (`steps=null`, `logs_url=null`); no assertion ran. At that time PR #16 was open and no bypass was used. This blocker was superseded on 2026-11-29 when PR #17 integrated the same runtime changes, passed exact-head public validation and merged normally.

No production Neon rows, player snapshots, player IDs, or secrets were changed or published by this fix or its validation.



## Continuation-controller polling hardening — 2026-11-28

The continuation controller's protected writer-window guard now bounds each GitHub Actions runs API request with a 10-second connect timeout and 30-second total timeout. Transient API failures are handled by retrying the guard loop instead of allowing one unbounded `curl` to hold the controller indefinitely; the existing 80-minute overall guard deadline and 15-minute census arrival grace remain unchanged.

Workflow update commit: `fb31a1bcf61f9296b174ec6a767244bc23fcf3a0`. It queued controller #357 / [46132428009](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46132428009) behind controller #354 / [46130272940](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46130272940). The earlier pending controller #356 was superseded by the newer pending controller due the workflow's single pending concurrency slot. At the latest check #354 was still at the writer guard and #357 pending; no writer was active. Do not manually dispatch or cancel an enrichment writer. Progress JSON remains at Run277 until a controller catches up Run278 and commits it.

The completed #354 logs are now available and confirm the guard was operating normally, not hung: it observed the #278 enrich writer as active through 09:34:47Z, then waited because the next reserved census slot was within 15 minutes, and after 09:47Z it correctly applied the 15-minute delayed-census arrival grace. The guarded recovery cancelled #354 at 09:57:18Z (after 9.6 minutes of that grace), while no writer was active, and pending replacement #357 immediately took over with the same guard. The 10-second connect / 30-second API timeout remains defense-in-depth, not a fix for a proven curl hang.


## Historical PR #16 validation — head e7a41bcb — 2026-11-28 UTC (superseded by PR #17)

PR #16 / [Persist successful full-profile fetch journal outcomes](https://github.com/imu31465/bloxd-player-search/pull/16) has advanced to exact head `e7a41bcb9d8bc1d3a1f851614522b57a2ddf2c0d`, based directly on current runner `5ecd484fd0ae1524992dead43fba99b629165c12` (ahead6/behind0). Along with batch-persisting enrich :ok/:err/:gone outcomes and failing closed before cursor advancement, this head also makes manual social-sweep workers fail closed if their batched attempt journal + cursor write cannot be committed.

Exact-head validation Run #4 / [46132590203](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46132590203) pinned that exact SHA and passed compileall, all **59 unit/SQLite tests**, and the disposable four-shard PostgreSQL writer integration. The PostgreSQL test asserts the new bulk attempt journal rows remain exclusively on the shard01 control database. No production data changed.

At that historical checkpoint, the native source-repository `Neon sharding tests` check Run [46132581787](https://github.com/imu31465/bloxd-player-search/actions/runs/46132581787) failed before runner allocation (`steps=null`, `logs_url=null`). PR #16 was open then; the native workflow was later confirmed non-required because the runner branch had no required status contexts. PR #16 was closed as superseded by merged PR #17 on 2026-11-29. No required-check bypass was used.



## Recovery handoff completed; Run #279 active — 2026-11-28 UTC

Controller #357 / [46132428009](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46132428009) completed successfully at 10:02:52Z. It rechecked the protected census grace, processed Run #278's completion and dispatched Run #279 / [46133286092](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46133286092) at 10:02:50Z. Run #279's cutover and prepare jobs passed; prepare pinned the exact current source runner HEAD `5ecd484fd0ae1524992dead43fba99b629165c12`. At the latest check all five worker jobs were active. Do not manually dispatch another run.

The controller-owned `ENRICH_PROGRESS.json` now records `last_run_id=46130308404` (Run #278), `total_runs_observed=263`, and worker cursor ends **780790 / 775826 / 770047 / 775333 / 771744** (workers 0–4). All worker cycles remain `wrapped=false` and `completed=false`. Run #279 remains active; Neon reconciliation must wait for its completion and a no-controller/no-writer interval. The latest all-shard database checkpoint remains post-Run #274.


## Historical Runs #279–#281 and PR #16 native-check retry — 2026-11-28 UTC (superseded by PR #17)

Runs [#279](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46133286092), [#280](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46134102423), and [#281](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46135031369) all completed with successful cutover gate, prepare, all five workers, and notify-controller. Every prepare and worker log pinned runner SHA `5ecd484fd0ae1524992dead43bfa99b629165c12`; every worker used `--limit 1000 --sleep 0.7 --fetch-cap 400`. No old probe flags or probe429 appeared.

Across the 15 workers: **6,000 successful profile fetches**, **6,000 changed profiles/snapshots**, **3 gone**, **1 transient HTTP 502**, no skipped profiles, and **15 successful Discord HTTP 200 deliveries**. The 15 report attachments contained 6,000 rows and totalled **1,051,217 bytes**. Field counts (overlap allowed): name-colour 6,000; cosmetics 5,742; name 89; released games 54. Run281 worker0's HTTP502 occurred at the retained cursor; cursor remained at the failed ID for normal retry after the 10-minute cooldown. The next run is expected to revisit this held cursor, but acceptance requires verifying the later player.updated_at and snapshot timestamp as well as cursor advancement.

Worker cursor ends (workers0..4):
- Run279: **782790 / 777826 / 772047 / 777333 / 773749**
- Run280: **784795 / 779826 / 774047 / 779333 / 775749**
- Run281: **785070 / 781826 / 776047 / 781333 / 777754**

Controller #360 / [46135867958](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46135867958) completed its protected wait and dispatched Run #282 / [46137975925](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46137975925) at 11:02:34Z. At the latest observation Run282 is **queued**, not yet running; no manual dispatch was made. The controller-owned progress file is current through Run281: `last_run_id=46135031369`, `total_runs_observed=266`, cursors 785070/781826/776047/781333/777754. The cursor for worker0 is the held HTTP502 ID. Do not read Neon or write controller-managed progress while Run282 is queued/active.

Historical state at the 2026-11-28 checkpoint: PR #16 / [Persist successful full-profile fetch journal outcomes](https://github.com/imu31465/bloxd-player-search/pull/16) was open at exact head `e7a41bcb9d8bc1d3a1f851614522b57a2ddf2c0d`. Exact-head public validation Run #4 / [46132590203](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46132590203) passed compileall, 59 unit/SQLite tests and disposable four-shard PostgreSQL integration. Native source runner allocation failed before tests on Run [46132581787](https://github.com/imu31465/bloxd-player-search/actions/runs/46132581787); no assertion ran. This candidate was superseded by the combined PR #17, merged on 2026-11-29 after successful exact-head public validation. PR #16 was closed (not merged); no check bypass was used.

Historical limitation as of 2026-11-28: PR #16 was not merged, and production runner `5ecd484fd0ae1524992dead43fba99b629165c12` lacked successful `:ok` journal persistence and fail-closed write checks. This was superseded on 2026-11-29 when combined PR #17 merged. Exact-head validation Runs #9/#10 and current-tip Runs #11–#15 passed; Enrich #315–#321 live logs then confirmed journal writes, the 24-hour cooldown and cursor recovery.


## Verified Run #282 — 2026-11-28 UTC

[Run #282 / 46137975925](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46137975925) completed successfully. Cutover gate, prepare, all five workers, and notification-controller were successful. Prepare and every worker pinned exact source runner SHA `5ecd484fd0ae1524992dead43bfa99b629165c12`; the workers used `--limit 1000 --sleep 0.7 --fetch-cap 400`. No probe flags or probe429 activity appeared.

Worker results (workers 0–4):
- w0: fetched400, tracked changes/snapshots56, refreshed55, gone0, err0, skipped0, pending600; colour55, cosmetics53, games1; report56 rows / **9,708 bytes**; cursor **785070→787070**; HTTP200.
- w1: fetched400, changes/snapshots400, refreshed400, gone0, err0, skipped0, pending600; colour400, cosmetics386, name12, games3; report400 / **72,403 bytes**; cursor **781826→783826**; HTTP200.
- w2: fetched400, changes/snapshots400, refreshed400, gone0, err0, skipped0, pending600; colour400, cosmetics387, name6, games4, rank1; report400 / **70,720 bytes**; cursor **776047→778047**; HTTP200.
- w3: fetched400, changes/snapshots400, refreshed400, gone1, err0, skipped0, pending599; colour400, cosmetics385, name10, games4; report400 / **73,191 bytes**; cursor **781333→783338**; HTTP200.
- w4: fetched400, changes/snapshots400, refreshed400, gone0, err0, skipped0, pending600; colour400, cosmetics386, name7, games5; report400 / **70,579 bytes**; cursor **777754→779754**; HTTP200.

Run totals: **2,000 successful fetches**, **1,656 tracked-profile changes/snapshots**, **1 gone**, **0 errors**, **0 skips**, pending **2,999**. Field counts (categories overlap): colour **1,655**, cosmetics **1,597**, name **35**, released-games **17**, rank **1**. Prepared per-player reports totalled **1,656 rows / 296,601 attachment bytes**. Discord delivery was **5/5 HTTP200**.

Importantly, worker0 revisited Run #281's retained HTTP502 cursor **785070** after the retry cooldown, fetched successfully and advanced to **787070** with no new error. This verifies the application retry path and cursor recovery; the later player.updated_at and latest snapshot timestamps still need independent read-only verification. No player IDs are published.

Controller #362 / [46138889169](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46138889169) completed successfully. It detected the last census was overdue by 496.8 minutes, found no active writer, dispatched census Run #22 / [46138937584](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46138937584), and deliberately skipped the next enrich dispatch. At the latest poll census #22 is **queued**; it is the only active/queued writer. Do not start another writer or query Neon until the census and its continuation guard complete and there is no active/queued writer/controller.

The controller updated `ENRICH_PROGRESS.json` to `last_run_id=46137975925`, `total_runs_observed=267`; worker cursor ends are **787070 / 783826 / 778047 / 783338 / 779754** (workers0–4). Pending is **600 / 600 / 600 / 599 / 600**. All five cycles remain `wrapped=false` and `completed=false`. The note still needs a full four-shard read-only reconciliation after a genuine no-writer/no-controller window.

## Historical PR #16 deployment blocker — superseded by PR #17

Historical state at the 2026-11-28 checkpoint: PR #16 / [Persist successful full-profile fetch journal outcomes](https://github.com/imu31465/bloxd-player-search/pull/16) was open at exact head `e7a41bcb9d8bc1d3a1f851614522b57a2ddf2c0d`. Exact-head candidate validation Run #4 / [46132590203](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46132590203) passed compileall, all 59 unit/SQLite tests, and disposable four-shard PostgreSQL writer integration. Native source `Neon sharding tests` Run [46132581787](https://github.com/imu31465/bloxd-player-search/actions/runs/46132581787) attempt3 failed before any runner or step was allocated (`steps=null`, `logs_url=null`, job 140957136546). PR comment 7238288403 records this repeatable runner-allocation failure and the exact-head validation. No required-check bypass or manual merge was performed.

The production runner `5ecd484fd0ae1524992dead43bfa99b629165c12` therefore still lacks successful `:ok` journal writes. Do not represent the 24-hour successful-fetch cooldown as deployed. The full first refresh remains incomplete; the current safe continuation chain is preserved.


## Source validation shallow-history guard fixed — Run #121, 2026-11-28 UTC

Task validation Run [#119 / 46138825440](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46138825440) exposed a separate validation-harness defect: the private runner clone was deepened by a fixed 32 commits, but the merge-base ancestry checks could not resolve the accepted historical PR #11 commit and terminated with "fatal: Not a valid commit name a2d8695...". No application tests ran in that one job. The other seven jobs in that validation run passed.

Fixed .github/workflows/source-pr-validation.yml to use git fetch --unshallow origin runner before the ancestry assertions, rather than an arbitrary depth limit. This keeps the read-only deploy key scoped to the clone step and ensures the two accepted PR ancestry checks operate on actual history.

Validation Run [#121 / 46139149347](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46139149347), on task main commit 7b9392389dbc30ecfbadbaf1876c7669f6bf0770, passed all eight jobs. The scheduled runner validation pinned exact current source 5ecd484fd0ae1524992dead43bfa99b629165c12, confirmed full-profile journal-only fetching and Discord-report behavior, passed all 55 unit/SQLite tests and four-shard disposable PostgreSQL integration. Main source validation (37 tests), Altare PostgreSQL migration suite, current Bloxd token, scheduled-runner secret/Neon access, gateway/login, and workflow YAML validation also passed.

Historical note from the 2026-11-28 task-validation checkpoint: that workflow fix changed only task-repository validation, not the private source runner. PR #16 was still open then. Its intended runtime changes were subsequently incorporated into PR #17, which merged on 2026-11-29; see the current operational checkpoint at the top of this README.


## Census recovery and four-shard reconciliation — Run #22 — 2026-11-28 UTC

The continuation controller's overdue-census recovery was exercised against the live state. After Enrich #282 completed, controller #362 / [46138889169](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46138889169) detected that the latest census was 496.8 minutes old and that no census/sweep/enrich writer was queued or active. It dispatched the canonical four-shard census Run #22 and deliberately skipped the next enrichment dispatch so the two writers could not overlap.

Canonical census Run [#22 / 46138937584](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46138937584) completed successfully:
- Cutover gate and prepare passed; prepare pinned the source runner at `5ecd484fd0ae1524992dead43fba99b629165c12`.
- The 40,000-ID window **3,431,346–3,471,345** was split into four contiguous 10,000-ID shards. All four scan jobs and the finalizer succeeded.
- Shard results (index 0–3): found **9,354 / 9,330 / 9,155 / 9,092**; added **7,611 / 9,330 / 9,155 / 9,092**. Shard 0 preserved **1,743** already-enriched rows instead of overwriting their profile data. Every probe range completed with zero unresolved errors.
- Finalizer: **36,931 found**, **35,188 added**, total **3,306,936**, max player ID **3,471,345**, highest hit offset **40,000/40,000**, and next frontier cursor **3,469,345** (2,000-ID overlap). Elapsed **369 seconds**.
- Discord count notification was accepted by the configured webhook: **HTTP 204**. The corrected source code labels total-player count and maximum player ID separately; Run #22 is the first canonical production census after this correction.

After all writer workflows were completed, a read-only Neon reconciliation confirmed:

| Shard | Players | Max player ID | Snapshots | Orphan snapshots |
|---|---:|---:|---:|---:|
| shard-01 | 827,052 | 3,471,311 | 195,240 | 0 |
| shard-02 | 826,482 | 3,471,327 | 195,192 | 0 |
| shard-03 | 826,612 | 3,471,343 | 195,297 | 0 |
| shard-04 | 826,790 | 3,471,345 | 195,203 | 0 |
| **Total** | **3,306,936** | **3,471,345** | **780,932** | **0** |

The four-shard total increased from **3,271,748** to **3,306,936**, exactly matching the finalizer's **35,188** added count. Census control metadata on shard-01 records `census_last_found=36931`, `census_frontier_cursor=3469345`, and `census_last_update=1795864872`. No player IDs or personal profile details are published here.

## Historical PR #16 exact-head validation and native runner blocker — 2026-11-28 UTC (superseded by PR #17)

PR [#16](https://github.com/imu31465/bloxd-player-search/pull/16) is now at head `868911a48d3e8ed3d0236c8f95b472d01d82e021`, based on production runner `5ecd484fd0ae1524992dead43fba99b629165c12`. The head pins the source repository's native sharding-test runner to Ubuntu 24.04.

Exact-head candidate validation Run [#5 / 46139548311](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46139548311) fetched and verified that exact SHA, passed compileall, all **59 unit/SQLite tests**, and disposable PostgreSQL four-shard writer integration (including control-shard-only attempt-journal writes).

Historical evidence at the 2026-11-28 checkpoint: the native source-repository `Neon sharding tests` check Run [#70 / 46139530862](https://github.com/imu31465/bloxd-player-search/actions/runs/46139530862) failed before runner allocation (`steps=null`, `logs_url=null`). Switching to Ubuntu 24.04 did not fix the allocation failure. PR comment [7238529411](https://github.com/imu31465/bloxd-player-search/pull/16#issuecomment-7238529411) records that observation. PR #16 was later closed as superseded by PR #17, whose changes are merged and live-verified.


## Post-census enrichment resume — Controller #363 — 2026-11-28 UTC

The census completed and the four-shard database reconciliation found no active writers. Because the recovered Census run did not produce a follow-up controller event, the controller was explicitly awakened by a workflow-file push. Controller [#363 / 46140000213](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46140000213) passed its recovery self-tests and writer guard, confirmed Census Run #22 was recent (13.7 minutes old), and resumed the existing full-profile chain with Enrich [#283 / 46140016755](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46140016755). Cutover and prepare passed; all five workers started and all five live-SP-token resolution steps passed.

To prevent this handoff gap on future scans, the census workflow now has a success-gated `notify-controller` job. After all four scan jobs and the finalizer succeed, it dispatches the continuation controller with the workflow's `actions: write` token permission. The controller's push trigger also watches changes to `census.yml`, so changes to the handoff itself wake the safety-gated controller. The next controller run during Enrich #283 correctly refused to start a second writer (`writer-active-or-queued:Enrich continuation#283`).


## Verified Enrichment Runs #280–#287 — 2026-11-28 UTC

All eight consecutive runs completed successfully: cutover, prepare, five workers, and notification/controller handoff. Every prepare and all 40 worker logs pinned production runner SHA `5ecd484fd0ae1524992dead43bfa99b629165c12`, with exact worker arguments `--limit 1000 --sleep 0.7 --fetch-cap 400`. No removed probe arguments or probe429 activity appeared.

| Run | Run ID | Successful fetches | Tracked changes / snapshots | Gone | Fetch errors |
|---:|---:|---:|---:|---:|---:|
| #280 | [46134102423](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46134102423) | 2,000 | 2,000 | 1 | 0 |
| #281 | [46135031369](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46135031369) | 2,000 | 2,000 | 1 | 1 |
| #282 | [46137975925](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46137975925) | 2,000 | 1,656 | 1 | 0 |
| #283 | [46140016755](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46140016755) | 2,000 | 2,000 | 1 | 0 |
| #284 | [46142740229](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46142740229) | 2,000 | 2,000 | 2 | 0 |
| #285 | [46143678251](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46143678251) | 2,000 | 2,000 | 0 | 0 |
| #286 | [46147616906](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46147616906) | 2,000 | 2,000 | 2 | 0 |
| #287 | [46148648893](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46148648893) | 2,000 | 2,000 | 1 | 0 |
| **Total** | **8 runs** | **16,000** | **15,656** | **9** | **1** |

The one HTTP 502 occurred in Run #281 on worker 0 at its retained cursor **785070**. Run #282 resumed from that exact cursor, successfully fetched through the batch, and advanced to **787070** with no further fetch error; only 56 profiles in that worker had tracked-field differences. This confirms the retry/cursor path operationally, but final recovery acceptance still requires later `players.updated_at` and latest snapshot timestamps later than the error time in a safe read-only Neon window.

All **40/40** worker notifications generated `profile_changes_*.txt` reports with row counts and attachment sizes, then delivered via Discord **HTTP 200**. Across these runs the reports contain **15,656 player rows** and total **2,743,471 attachment bytes**. Social URLs and raw cosmetic data remain redacted. Statistics-only and super-only rank churn remain filtered.

Run #287 cursor ends (workers 0–4): **797080 / 793826 / 788052 / 793348 / 789764**. Its worker counts were 400 fetched/changed/snapshots each, one gone, zero fetch errors/skips, and pending 600/600/600/600/599. Its report attachments were 71,430 / 70,874 / 69,545 / 71,959 / 70,522 bytes; all five webhooks returned HTTP 200.

Controller #372 / [46149538540](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46149538540) processed Run #287, committed controller-owned progress (`last_run_id=46148648893`, `total_runs_observed=272`), passed the protected census/writer guard, and dispatched Enrich #288 / [46149588703](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46149588703). Run #288 is the only active writer at this checkpoint. Do not dispatch another writer or run Neon reads while it or a continuation controller is active.

The latest completed four-shard reconciliation predates this batch: canonical Census Run #23 / [46144478197](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46144478197) is the latest known successful census, and the prior post-census reconciliation reported 3,306,936 players, maximum ID 3,471,345, 780,932 snapshots and zero orphans. This is not a post-Run-287 reconciliation; refresh all four shards, cursor persistence and the held #281 HTTP502 timestamp evidence only in a verified no-writer/no-controller window.

All five full-refresh cycles remain `wrapped=false` and `completed=false`; the initial full refresh is not complete. The latest cursors have not yet passed the current known maximum, wrapped below 242336, and advanced back through the boundary with zero pending work.

## Historical PR #16 native-check retry — 2026-11-28 (superseded by PR #17)

PR [#16](https://github.com/imu31465/bloxd-player-search/pull/16) remains open/unmerged at exact head `868911a48d3e8ed3d0236c8f95b472d01d82e021`. Exact-head candidate validation Run #5 / [46139548311](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46139548311) verified that exact SHA, passed compileall, all 59 unit/SQLite tests, and disposable PostgreSQL four-shard writer integration.

The source repository's required native `Neon sharding tests` Run #70 / [46139530862](https://github.com/imu31465/bloxd-player-search/actions/runs/46139530862), attempt 3, again failed before a runner or test step was allocated: latest job `runner_id=0`, empty runner name, `steps=[]`, and `logs_url=null`. Pinning the workflow to Ubuntu 24.04 did not fix runner allocation. PR comment [7239849165](https://github.com/imu31465/bloxd-player-search/pull/16#issuecomment-7239849165) records the exact evidence. No required-check bypass or manual merge was made.

Historical statement as of 2026-11-28: the then-production runner lacked PR #16's successful `:ok` writes. This changed when PR #17 merged on 2026-11-29; its 24-hour success cooldown and 10-minute error/gone cooldown are now deployed and were confirmed by live canaries #315–#321.


### Historical private-repository Actions runner-allocation issue — PR #16 superseded

Private-source workflow attempts on PR #16 and PR #17 repeatedly ended before runner allocation (`runner_id=0`, empty runner name, no steps and no logs). The same source code was successfully validated using the public `bloxd-player-search-tasks` runners. This split is consistent with a private-repository included-minutes limit or spending control, but the account's November usage/billing page is not visible through the connected GitHub API, so exhaustion is not independently confirmed.

**This is no longer a merge blocker.** The `runner` branch is unprotected and has no required status-check contexts. PR #17 was merged normally after exact-head public-runner tests passed; the old PR #16 was closed as superseded. No paid usage was enabled, no billing settings were changed, and no native private Actions retry is needed. Keep all future verification on the public task repository's GitHub-hosted runners; do not force a paid runner or upgrade.


## Verified Enrichment Run #288 — 2026-11-28 UTC

[Run #288 / 46149588703](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46149588703) completed successfully. Cutover gate, prepare, all five workers, and `notify-controller` passed. Prepare and all five worker logs pinned exact private production runner SHA `5ecd484fd0ae1524992dead43bfa99b629165c12`, with `--limit 1000 --sleep 0.7 --fetch-cap 400`. There were no probe arguments, probe429s, or fetch errors.

Worker results (workers 0–4):
- w0: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour383, cosmetics383, name10, games6; report400 rows / **70,457 bytes**; cursor **797080→799080**; HTTP200.
- w1: fetched400 / changed400 / snapshots400; gone1, err0, skipped0, pending599; colour386, cosmetics386, name8, games3; report400 / **69,407 bytes**; cursor **793826→795831**; HTTP200.
- w2: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics380, name9, games6; report400 / **69,707 bytes**; cursor **788052→790052**; HTTP200.
- w3: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics383, name7, games1; report400 / **68,320 bytes**; cursor **793348→795348**; HTTP200.
- w4: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics388, name11, games4; report400 / **70,940 bytes**; cursor **789764→791764**; HTTP200.

Totals: **2,000 successful fetches**, **2,000 tracked-profile changes/snapshots**, **1 gone**, **0 errors**, **0 skips**, pending **2,999**. Field totals (categories may overlap): colour **1,969**, cosmetics **1,920**, name **45**, released-games **20**. Per-player reports totalled **2,000 rows / 348,831 attachment bytes** and all five Discord webhook posts returned **HTTP 200**.

Controller #373 / [46150506117](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46150506117) is processing the completed run and owns the next continuation. At the latest checkpoint, it is the only active controller; no enrichment/census/sweep writer is active or queued. The controller has not yet completed or dispatched the next pass. Do not read Neon until the controller exits and there is no active or queued writer/controller.

`ENRICH_PROGRESS.json` has been committed by the run's notify handoff and now records `last_run_id=46149588703`, `total_runs_observed=273`, with persisted cursor values still pending independent safe-window comparison against the five worker ends above. All five worker cycles remain `wrapped=false` / `completed=false`.

The source `runner` branch also received a documentation-only update, commit `1e5975e1e723607fb69667cde82e350444bd08b5`, clarifying that the successful-fetch `:ok` journal cooldown is not deployed until PR #16 merges. Its parent is the current production runner `5ecd484fd0ae1524992dead43bfa99b629165c12`; only `README_SYSTEMS.md` changed, no runtime code changed.


## Canonical Census Run #23 — latest known dataset frontier (2026-11-28 UTC)

Census [#23 / 46144478197](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46144478197) completed successfully before Enrich #288:
- Prepare and all four scans plus finalizer succeeded. Prepare and scan runners pinned source SHA `5ecd484fd0ae1524992dead43bfa99b629165c12`.
- Census scanned the 40,000-ID range **3,469,346–3,509,345** in four contiguous 10,000-ID shards, with zero chunk errors.
- Per shard (index0–3): found **9,742 / 9,691 / 9,591 / 9,621**; added **7,894 / 9,691 / 9,591 / 9,621**. Shard0 preserved **1,848** existing enriched player rows instead of overwriting them.
- Finalizer: **38,645 found**, **36,797 added**, total database player count **3,343,733**, maximum player ID **3,509,345**, highest hit offset **40,000/40,000**, and next frontier cursor **3,507,345** (2,000-ID overlap). Elapsed **370 seconds**. Discord census notification accepted with **HTTP204**.
- This is the latest census finalizer evidence, not a read-only four-shard reconciliation. It establishes the known max ID for full-refresh cursor progress; snapshot totals, empty/nonempty cosmetics, orphan counts, and persisted enrich cursor matches still require a safe no-writer/no-controller Neon read window.
- The current enrich cursors after Run #288 are about **790k–799k**, far below the newly observed max **3,509,345**. The five cycles remain unwrapped and incomplete; each worker still has millions of records ahead before wraparound can be accepted.


### Rolling aggregate Runs #280–#288

Across the nine consecutively audited runs: **18,000 successful profile fetches**, **17,656 tracked-field changes/snapshots**, **10 gone**, **1 transient HTTP502**, **0 skipped IDs**. Per-field counts (overlap possible): colour **15,624**, cosmetics **15,014**, name **236**, released-games **141**, rank **2**. All 45 worker notifications prepared **17,656 report rows / 3,092,302 attachment bytes** and all **45/45** Discord webhook deliveries returned HTTP200. One HTTP502 at Run #281 cursor785070 was retried in Run #282 from the exact retained cursor and advanced; its final acceptance still awaits later player and snapshot timestamp confirmation on a safe read-only Neon window.


## Historical PR #16 review — superseded by merged PR #17

PR [#16](https://github.com/imu31465/bloxd-player-search/pull/16) was closed (not merged) after its intended runtime changes were incorporated into the combined [PR #17](https://github.com/imu31465/bloxd-player-search/pull/17). PR #17 merged to `runner` as **`94f36d9f7e5202c3d8b015a94fff69a79d8850a0`**. Its source tree was independently validated before and after merge; see the deployed PR #17 section below.

The earlier PR #16 candidate exact-head public validator [Run #5 / 46139548311](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46139548311) passed `compileall`, all **59 unit/SQLite tests**, and disposable four-shard PostgreSQL integration. Native private-source checks failed before runner allocation, but those checks were not required branch protections: the `runner` branch reports `protected=false`, no required status-check contexts, and enforcement off.

The merged PR #17 includes success-path `:ok` journal persistence, batched `:err` / `:gone` journal writes, the 24-hour successful-fetch cooldown, 10-minute error/gone cooldown, and fail-closed journal/cursor commits. These behaviors are deployed and live-confirmed by Enrich #315–#321. No billing upgrade, spending control change, force merge, or required-check bypass was used.


## Verified Enrichment Run #289 — 2026-11-28 UTC

[Run #289 / 46153244797](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46153244797) completed successfully. Cutover gate, prepare, all five workers, and `notify-controller` passed. Prepare and every worker log pinned the exact production runner SHA `1e5975e1e723607fb69667cde82e350444bd08b5`. This runner commit is documentation-only relative to the last merged runtime base `5ecd484fd0ae1524992dead43fba99b629165c12`. Every worker used `--limit 1000 --sleep 0.7 --fetch-cap 400`; no removed probe arguments, probe429s, or fetch errors appeared.

Worker results (workers 0–4):
- w0: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics381, name6, games3; report400 rows / **68,978 bytes**; cursor **799080→801080**; HTTP200.
- w1: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics384, name9, games4; report400 / **69,693 bytes**; cursor **795831→797831**; HTTP200.
- w2: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics392, name7, games5; report400 / **70,704 bytes**; cursor **790052→792052**; HTTP200.
- w3: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics385, name6, games5; report400 / **70,084 bytes**; cursor **795348→797348**; HTTP200.
- w4: fetched400 / changed400 / snapshots400; gone1, err0, skipped0, pending599; colour400, cosmetics385, name6, games1; report400 / **70,754 bytes**; cursor **791764→793769**; HTTP200.

Totals: **2,000 successful profile fetches**, **2,000 tracked-profile changes/snapshots**, **1 gone**, **0 errors**, **0 skips**, pending **2,999**. Field totals (categories may overlap): colour **2,000**, cosmetics **1,927**, name **34**, released-games **18**. All five per-player attachments totalled **2,000 rows / 350,213 bytes**, and all five webhook deliveries returned **HTTP 200**.

Controller #376 / [46154194610](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46154194610) successfully committed Run #289 progress and dispatched Run #290 / [46154248736](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46154248736). Run #290 has passed its cutover gate; prepare was still in progress at the latest check. It is the active writer; do not run Neon reconciliation or edit controller-owned `ENRICH_PROGRESS.json` until the writer and continuation controller are both inactive.

The current progress state after Run #289 is expected to have `last_run_id=46153244797`, `total_runs_observed=274`, with cursor ends **801080 / 797831 / 792052 / 797348 / 793769** (workers 0–4). The five cycles remain `wrapped=false` / `completed=false`. The full refresh remains incomplete; the current known four-shard maximum is **3,509,345** from Census #23 and is far ahead of these cursors.

Historical state at Run #290 (2026-11-28): the successful-fetch `:ok` journal cooldown was not deployed because PR #16 was still under review. On 2026-11-29 its changes were integrated into PR #17, merged, and confirmed in live Enrich #315–#321.


## Neon Free-plan capacity checkpoint — 2026-11-28 UTC

A read-only Neon control-plane audit confirms the owning organization is on the **Free** plan. The four shard projects are each metered independently. Neon's current Free-plan limits are **100 CU-hours / month and 5 GB public network transfer / month per project**, **1 GB Postgres storage per project**, and **20 GB total storage across the organization** ([official plan documentation](https://neon.com/docs/introduction/plans); [Free-plan limits FAQ](https://github.com/neondatabase/website/blob/main/content/faqs/free-plan-limits-and-quotas.md)).

Observed November 1–December 1 consumption period:
- shard01: compute **72,520 CPU/CU-seconds = 20.14 CU-hours (20.1%)**; transfer **365,033,586 bytes (0.365 GB; 7.3%)**; default-branch logical size **346,546,176 bytes (0.347 GB; 34.7%)**.
- shard02: compute **71,037 seconds = 19.73 CU-hours (19.7%)**; transfer **356,810,410 bytes (0.357 GB; 7.1%)**; logical size **336,363,520 bytes (0.336 GB; 33.6%)**.
- shard03: compute **71,008 seconds = 19.72 CU-hours (19.7%)**; transfer **357,446,183 bytes (0.357 GB; 7.1%)**; logical size **337,461,248 bytes (0.337 GB; 33.7%)**.
- shard04: compute **71,571 seconds = 19.88 CU-hours (19.9%)**; transfer **357,896,963 bytes (0.358 GB; 7.2%)**; logical size **336,633,856 bytes (0.337 GB; 33.7%)**.

Across all four projects, logical storage totals **1,357,004,800 bytes (1.357 GB)**, or about **6.8%** of the Free-plan 20 GB organization-wide storage cap. All four main branches are ready. These counters were read from Neon project/branch metadata; no SQL writes, row changes, snapshot changes, plan changes, or paid upgrades were performed.

This checkpoint is comfortably below the published Free-plan limits. Continue checking project-level compute and transfer separately; the compute and egress allowances are **not one shared four-project pool**. The database refresh must not respond to quota pressure by deleting rows or snapshots.


## Verified Enrichment Run #290 — 2026-11-28 UTC

[Run #290 / 46154248736](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46154248736) completed successfully. Cutover gate, prepare, all five workers, and `notify-controller` passed. Prepare and all five worker logs pinned exact production runner SHA `1e5975e1e723607fb69667cde82e350444bd08b5`. Every worker used `--limit 1000 --sleep 0.7 --fetch-cap 400`; no obsolete probe args, probe429s, or fetch errors appeared.

Worker results (workers 0–4):
- w0: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics383, name7, games2; report400 rows / **69,952 bytes**; cursor **801080→803080**; HTTP200.
- w1: fetched400 / changed400 / snapshots400; gone1, err0, skipped0, pending599; colour400, cosmetics392, name11, games7; report400 / **70,033 bytes**; cursor **797831→799836**; HTTP200.
- w2: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics382, name5, games2; report400 / **69,021 bytes**; cursor **792052→794052**; HTTP200.
- w3: fetched400 / changed400 / snapshots400; gone1, err0, skipped0, pending599; colour400, cosmetics389, name5, games2; report400 / **69,728 bytes**; cursor **797348→799353**; HTTP200.
- w4: fetched400 / changed400 / snapshots400; gone0, err0, skipped0, pending600; colour400, cosmetics384, name2, games2; report400 / **68,761 bytes**; cursor **793769→795769**; HTTP200.

Totals: **2,000 successful fetches**, **2,000 tracked-profile changes/snapshots**, **2 gone**, **0 errors**, **0 skips**, pending **2,998**. Field totals (categories may overlap): colour **2,000**, cosmetics **1,930**, name **30**, released-games **15**. All five report attachments totalled **2,000 rows / 347,495 bytes** and all five Discord webhooks returned **HTTP 200**.

Continuation controller #377 / [46155172417](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46155172417) is active after Run #290; no writer was active at the last poll. Do not manually dispatch a writer. Wait for controller #377 to commit the progress state and either dispatch exactly one next bounded run or enter its protected writer-window wait. Four-shard Neon reconciliation and controller-owned progress-note updates remain blocked until both the controller and all writers are inactive and not queued.

Historical note for Run #290 (2026-11-28): Run #290 cursor ends (workers 0–4) are **803080 / 799836 / 794052 / 799353 / 795769**. All five cycles are still `wrapped=false` / `completed=false`. The full refresh remains incomplete; all cursors remain far below the latest known dataset maximum **3,509,345** from Census #23. at that checkpoint the `:ok` cooldown was not yet deployed. PR #17 merged on 2026-11-29 and live Enrich Runs #315–#321 subsequently confirmed the 24-hour success cooldown.

## Enrichment batching + successful-fetch journal deployed — PR #17 — 2026-11-29 UTC

[PR #17](https://github.com/imu31465/bloxd-player-search/pull/17) was merged into the private source `runner` branch at **`94f36d9f7e5202c3d8b015a94fff69a79d8850a0`**. Five documentation-only commits then advanced the branch tip to **`ca226e0528bea691b0c8885f91fc29ef8c76d666`**. GitHub compare confirms all five change only `README_SYSTEMS.md`; no runtime source file changed. Live Enrich canaries #315–#321 pinned `ece224903...`; exact-tip validations #13 and #14 passed their respective README-only tips. Run #15 / [46235299905](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46235299905) passed exact source SHA `ca226e0528bea691b0c8885f91fc29ef8c76d666`: compileall, 59 unit/SQLite tests and four disposable PostgreSQL16 shard integration. The next Enrich prepare and all five workers must pin this tip after validation. The tested runtime tree remains merged PR #17's source tree `3cdef8820bb35d57b4fda6e9cde28c9c20c06ed8`.

### What is now in the runner

- Enrichment buffers **25 successful profiles** and persists them per physical shard in one transaction per flush. Player upserts and changed snapshots share the transaction; latest snapshot lookup and 12-row retention are batched.
- For 400 successful fetches per worker, the old per-profile upsert + snapshot path could make up to **800 profile-data commits** (plus one cursor metadata commit). With 25-profile buffers, player/snapshot writes are capped at 16 flushes × 4 physical shards = **64 profile-data commits**. Add one batched attempt-journal commit and one cursor metadata commit: at most **66 writes/transactions per worker**, versus about **801** in the comparable old success-only path — approximately **91.8% fewer overall** (and ~92% fewer profile-data commits). This is transaction-count arithmetic, not a measured wall-clock speedup.
- Full-profile fetches now queue and persist **`:ok`**, **`:err`**, and **`:gone`** attempt journal outcomes on the control shard. Success cooldown is 24 hours; error/missing cooldown is 10 minutes. Journal and cursor commits return success/failure; a failed required write aborts the run without advancing the cursor.
- The manual social sweep also fails closed if its journal/cursor transaction fails.
- API workload is unchanged: **5 workers**, `--sleep 0.7`, `--fetch-cap 400`. The workflow now passes `--write-batch-size 25` explicitly. No request-rate or concurrency increase was made.

### Validation and rollout

- [Candidate Run #9](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46225047273) tested exact PR head `a34a011464233785f138b9a8e0347d4f635c9748`: compileall passed, **59 unit/SQLite tests passed**, and the four disposable PostgreSQL 16 shard integration passed.
- The merged commit has the identical source tree. [Post-merge exact-SHA Run #10](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46225174370) completed successfully against exact merged SHA `94f36d9f7e5202c3d8b015a94fff69a79d8850a0`.
- Native source `Neon sharding tests` jobs still fail before runner allocation (`runner_id=0`, no steps/logs). The runner branch API confirms `protected=false`, no required status-check contexts and enforcement off; these are non-required infrastructure failures, not failed code tests. No admin bypass or force merge was used.
- Vercel's PR preview deployment is **BLOCKED** by the Vercel project deployment state. It is a preview from the performance branch, not the scheduled task runner; the Vercel production branch was not changed by merging into `runner`.
- PR #16 was closed as superseded because all its successful-fetch journal and fail-closed persistence changes are included in merged PR #17.

### Verification and next live canary

- PR #17 merged by the ordinary GitHub merge endpoint at source runner SHA **`94f36d9f7e5202c3d8b015a94fff69a79d8850a0`**. The merged tree is identical to the candidate tree that passed validation.
- [Pre-merge exact-tree Run #9](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46225047273) and [post-merge exact-SHA Run #10](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46225174370) both passed compileall, **59 unit/SQLite tests**, and the four-disposable-PostgreSQL-16-shard integration. Run #10 explicitly pinned the merged SHA.
- [Run #11](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46226086874) validated exact source SHA `d26a37e873b4ff225d6b94af460bae4d113332b6`: compileall, all **59 unit/SQLite tests**, and four disposable PostgreSQL 16 shard integration passed. It is the previous README-only runner tip, with no runtime-source difference from current.
- [Current runner-tip validation Run #12](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46226475864) passed exact SHA `ece2249039808b66268f584971c3034fe526bde2`. Run #13 / [46234781186](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46234781186) passed exact SHA `2c90b685...` with compileall, all **59 unit/SQLite tests** and four disposable PostgreSQL16 shards. Exact current-tip Run #14 / [46235092545](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46235092545) passed exact source SHA `64410172231143052397638cb42834fe617c5cb2`. Latest Run #15 / [46235299905](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46235299905) passed exact source SHA `ca226e0528bea691b0c8885f91fc29ef8c76d666`.
- [Post-merge public-runner validation Run #126](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46225212565) also passed all eight jobs: source PR validation, merged runner scheduled-writer check, secrets/Neon read access, workflow YAML, merged-main source writer, Altare migrations, SP token, and production gateway/login.
- The enrichment workflow explicitly passes `--write-batch-size 25` (task commit `5fa811cf80a800649c7fb2898515e2f6c49c818a`). Current source runner branch tip is `ca226e0528bea691b0c8885f91fc29ef8c76d666`; exact-tip public validation Run #15 passed, and runtime files remain unchanged.
- Native source-repository checks still sometimes fail before runner allocation (`runner_id=0`, no steps/logs). The `runner` branch has no protection or required-check contexts, so these were non-required infrastructure failures; normal merge was used only after exact-head independent validation passed.
- PR #16 is closed as superseded; all of its successful-fetch cooldown and fail-closed journal/cursor code was integrated into PR #17.

## Latest live canary and full-refresh checkpoint — 2026-11-29 07:03 UTC

### Census frontier

Census Run #34 / [46231743535](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46231743535) completed successfully at 06:10:03Z. It pinned source SHA `ece2249039808b66268f584971c3034fe526bde2`; cutover, prepare, four scan shards, finalize and notify-controller all passed. Finalizer metrics: found **34,628**, added **33,147**, total player rows **3,709,402**, max player ID **3,927,312**, highest hit offset **40,000/40,000**, next overlapping frontier cursor **3,925,312**, elapsed **383s**, Discord notification **HTTP 204**. This supersedes Census #33's max ID3,889,312.

### Live Enrich runs #315–#321

Runs #315–#321 all completed successfully after merged PR #17. Prepare and all five workers pinned exact source SHA **`ece2249039808b66268f584971c3034fe526bde2`**. Each worker used `--limit 1000 --sleep 0.7 --fetch-cap 400 --write-batch-size 25`; each persisted its attempt journal, produced a per-player report, and delivered its Discord webhook with **HTTP 200**. No API pacing or concurrency increases were made.

- The seven-run average worker duration is **355.3s**, compared with the old Run #314 mean of **488.4s** — about **27.3% faster**. The six full-load runs #315–#320 alone averaged **358.3s**, about **26.6% faster**. This is measured wall-time evidence from the live logs; it is separate from the ~91.8% estimated reduction in DB transaction count.
- Runs #318–#321 independently confirm the same exact source SHA in prepare and all five worker logs, the explicit batch-size argument, journal persistence and five HTTP200 deliveries. Run #318 and #321 each had one `:gone` outcome; Run #319 had one transient fetch error; Run #320 correctly held worker0's earliest unresolved cursor instead of advancing around it.
- Recovery chain: Run #319 worker0 recorded one error; Run #320 retained cursor **860080** with **294 pending** after retry/cooldown handling; Run #321 retried that retained work successfully, advanced **860080→865076**, and cleared worker0 pending to **0**. Do not manually move cursors.
- Run #321 fetched/updated **1,894** profiles and snapshots, recorded one gone and zero errors, skipped **706** recently-successful profiles via the 24-hour journal, and retained **2,399** pending candidates at the fetch cap across workers1–4. All five webhooks were HTTP200; report attachments totalled **328,095 bytes**.
- Run #321 controller progress: `last_run_id=46233481968`, `total_runs_observed=306`, worker cursor ends **865076 / 860361 / 854772 / 858573 / 855834** (workers0–4). All five cycles remain `wrapped=false` / `completed=false`.
 
### Verified Enrich Run #322 — 2026-11-29 07:02–07:09 UTC

[Run #322 / 46236136267](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46236136267) completed successfully: cutover gate, prepare, all five workers and `notify-controller` succeeded. Prepare and every worker pinned exact source SHA `ca226e0528bea691b0c8885f91fc29ef8c76d666`; all workers used `--limit 1000 --sleep 0.7 --fetch-cap 400 --write-batch-size 25`, and all five SP token-resolution steps passed.

| Worker | Fetch / snapshots | Gone | Error | Pending | Cursor end | Elapsed | DB flushes / persistence |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 / 400 | 0 | 0 | 600 | 867130 | 372s | 16 / 12.3s |
| 1 | 400 / 400 | 0 | 0 | 600 | 862361 | 364s | 16 / 20.8s |
| 2 | 400 / 400 | 0 | 0 | 600 | 856772 | 367s | 16 / 20.2s |
| 3 | 400 / 400 | 1 | 0 | 599 | 860578 | 356s | 16 / 14.5s |
| 4 | 400 / 400 | 0 | 0 | 600 | 857834 | 368s | 16 / 9.8s |

Totals: **2,000 successful fetches**, **2,000 changed profiles / snapshots**, **1 gone**, **0 errors**, **0 skips**, **2,999 pending** (the intentional per-worker fetch cap). Attempt journal outcomes **2,001** (the extra outcome is the one gone profile); profile-data writes used **80 DB flushes**, with **77.6s total DB persistence**. Five report attachments contained **2,000 rows / 342,703 bytes**; all five Discord webhook deliveries returned **HTTP 200**.

The mean worker duration was **365.4s**, about **25.2% faster** than the old Run #314 mean of488.4s. This run independently confirms the current runner tip, batching, journal writes, profile/snapshot updates and report delivery. All five worker cycles remain `wrapped=false` / `completed=false`.

Controller #425 / [46236689466](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46236689466) processed Run #322 (`last_run_id=46236136267`, `total_runs_observed=307`) and queued Run #323. Controller #426 / [46237501374](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46237501374) then processed Run #323 (`last_run_id=46236738207`, `total_runs_observed=308`) and queued Run #324. Run #324 / [46237341165](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46237341165) passed cutover and prepare, pinned `ca226e0528bea691b0c8885f91fc29ef8c76d666`, and all five workers entered Drip refresh with successful SP-token resolution. This is the sole active writer; no duplicate dispatch.


### Verified Enrich Run #323 — 2026-11-29 07:10–07:17 UTC

[Run #323 / 46236738207](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46236738207) completed successfully: cutover gate, prepare, all five workers and `notify-controller` passed. Prepare and every worker pinned exact source SHA `ca226e0528bea691b0c8885f91fc29ef8c76d666`; all used `--limit 1000 --sleep 0.7 --fetch-cap 400 --write-batch-size 25`, with live SP token resolution successful on all five.

| Worker | Fetch / snapshots | Gone | Error | Pending | Cursor end | Elapsed | DB batches / persistence |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 400 / 400 | 1 | 0 | 599 | 869135 | 371s | 16 / 10.5s |
| 1 | 400 / 400 | 0 | 0 | 600 | 864361 | 358s | 16 / 13.0s |
| 2 | 400 / 400 | 0 | 0 | 600 | 858772 | 350s | 16 / 24.1s |
| 3 | 400 / 400 | 0 | 0 | 600 | 862578 | 365s | 16 / 20.3s |
| 4 | 400 / 400 | 0 | 1 | 600 | 858199 | 348s | 16 / 9.3s |

Totals: **2,000 successful fetches / snapshots**, gone1, err1, skipped0, pending2,999, **2,002 journal outcomes**, **80 DB batches /77.2s persistence**, report2,000 rows /346,840 attachment bytes, all five Discord HTTP200. Worker4's fetch error remains at its cursor and is marked retry_count1 by the controller; do not skip or manually advance it.

Mean worker duration **358.4s**, approximately **26.6% faster** than Run #314's 488.4s baseline. All five full-refresh cycles remain `wrapped=false` / `completed=false`.

Controller #426 / [46237501374](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46237501374) completed successfully and committed `ENRICH_PROGRESS.json` through Run #323 (`last_run_id=46236738207`, `total_runs_observed=308`), with cursors **869135 / 864361 / 858772 / 862578 / 858199**. It queued Enrich #324 / [46237341165](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46237341165); #324 prepare pinned the same validated source SHA, and all five workers entered Drip refresh.
### Continuation controller and next safe window

The controller early-exit bug was fixed in task workflow commit `5b568d49326e34e6784c25d2bf7c33da505f9b86`; it now remains in its existing safe-writer wait loop rather than exiting before the :47 Census reservation. This retains the shared `player-search-writers` concurrency guard and 15-minute pre/post-slot grace.

Controller #424 / [46234006832](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46234006832) started after Run #321 at 06:33:25Z. At the latest check it is the only active controller; there are no active or queued Census, Enrich or sweep writers. It is intentionally waiting for the hourly :47 UTC Census slot and its arrival grace, then should dispatch exactly one next bounded Enrich pass. Do not cancel it, manually dispatch a duplicate, or bypass the writer guard.

### Remaining acceptance

- Current source runner tip is `ca226e0528bea691b0c8885f91fc29ef8c76d666`; GitHub compare confirms five post-merge commits change only `README_SYSTEMS.md`, with no runtime-source difference from the tested merged tree. Exact-tip Run #15 passed.
- Public-runner current-tip validation Run #12 / [46226475864](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46226475864) passed compileall, all **59 unit/SQLite tests** and four disposable PostgreSQL 16 shard integration. The merged PR #17 exact-SHA run #10 and public source validation #126 also passed.
- Enrich #321 logs confirm the static SP-builder anchor no longer matches Bloxd's current bundle, but the workflow then installs Playwright, launches the preinstalled Chrome browser, captures the live token (length60), and resolves it successfully in **all five workers**. These initial static/browser dependency messages are recovered setup warnings, not fallback-token failures; no token-expiry blocker remains in this checkpoint. Keep the live browser/mint validation and do not relax WAF controls.
- No paid/private-repository Actions usage was enabled. All continuation and validation remain on the public task repository's hosted runners.
- Do not update controller-owned `ENRICH_PROGRESS.json` or read Neon while any controller/writer is active. Perform four-shard reconciliation only in a verified no-writer/no-controller window.
- The first full refresh remains incomplete. Each worker must pass current max ID **3,927,312**, wrap below the initial boundary **242,336**, then advance through the boundary with no unresolved pending/errors. Final four-shard reconciliation, cursor parity and webhook evidence are required before marking complete.


## Enrich Runs #324–#329 and Census #36 — 2026-11-29

- Enrich #324 / [46237341165](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46237341165): all five workers completed successfully after the #323 worker4 error recovery path; cursor for worker4 was retained until retry and later advanced. Enrich #325 / [46240702087](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46240702087) resolved the retained error cursor, with 1,872 successful snapshots, gone1, errors0, skips727, 75 DB batches /71.9s, all five Discord HTTP200. Enrich #326 / [46241312442](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46241312442) completed 2,000 snapshots, zero errors/gone, 80 batches /75.8s and all five Discord HTTP200. #327 / [46241932899](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46241932899) completed 2,000 snapshots, gone2, error0, 80 batches /103.9s, reports 2,000 rows /346,228 bytes and all five Discord HTTP200; mean worker elapsed364.2s.
- Controlled cap450 pilot was run only for #328 / [46242567810](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46242567810) and #329 / [46247023749](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46247023749). Both runs completed successfully, with five workers ×450 snapshots =2,250 snapshots/run; all 10 Discord deliveries were HTTP200 and no WAF429/420 was observed. #328 had one fetch error; #329 had one gone and 136 cooldown skips. Mean worker elapsed was ~411s and ~412s; database flushes were 90/run, persistence 90.4s and127.1s. The 400-cap comparison runs #315–326 averaged ~356.1s for2,000 fetches; the 450-cap pilot did not improve effective throughput (approximately2.5–3% lower at the observed mean). The experiment was therefore rejected.
- Fetch cap was restored to400 in task commit [51bde52](https://github.com/imu31465/bloxd-player-search-tasks/commit/51bde52ac0f2cee9e61e73724d65cdad23f4884a). Current invocation is again --limit1000 --sleep0.7 --fetch-cap400 --write-batch-size25; worker count remains5 and pacing remains0.7s.
- The pilot exposed a continuation-parser bug: the controller recognized only the literal abort text "fetch cap 400 reached", so it paused after #329 with worker-0-aborted-fetch cap 450 reached, even though the bounded worker jobs had succeeded. Commit [280e3ea](https://github.com/imu31465/bloxd-player-search-tasks/commit/280e3ea658d10a3405ec4f2139cea62d4fe1089c) made cap-stop parsing numeric and added a narrow recovery for that exact stale cap-only pause. Controller #437 exposed a shell diagnostic quoting issue; the fragile diagnostic was removed in [178fe0e](https://github.com/imu31465/bloxd-player-search-tasks/commit/178fe0e124db539ebd01a681548d8ee178d5fa78). The updated controller #438 / [46254327255](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46254327255) successfully restored progress status to running and committed that recovery. It was still in the protected writer-window wait at the time of this update. Do not manually dispatch or bypass the writer guard.
- Public exact-head validator #131 / [46254327258](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46254327258) passed all eight jobs at task head178fe0e: YAML / embedded Python, source writer tests and PostgreSQL integration, scheduled writer, Altare, live SP token, Neon read access and gateway/login.
- Census #36 / [46247577375](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46247577375) completed successfully: found38,762, added37,006, total player rows3,782,705, maximum ID **4,003,312**, next overlapping cursor4,001,312, elapsed380s, Discord HTTP204. This supersedes Census #35 maximum ID3,965,312.
- Current source runtime remains exact validated SHA ca226e0528bea691b0c8885f91fc29ef8c76d666; no source runtime changes were made during the cap experiment. No private Actions, paid runners or billing changes were used.
- Full initial profile refresh remains incomplete. All five worker cycles are still unwrapped / incomplete. Every cursor must pass Census #36 maximum4,003,312, wrap below242,336, return through the original boundary with no unresolved pending/errors, and then pass final four-shard Neon reconciliation, persisted cursor parity and complete profile/snapshot acceptance.

 
## 10-worker full-profile migration — canary #376 succeeded; #377 active

Both production changes are merged and the first 10-worker canary has completed successfully.

- Private source PR [#18](https://github.com/imu31465/bloxd-player-search/pull/18) is merged to runner at exact SHA `cc9585c0cb3298b76c36f7b7dc898fd90cf53f25`. Task PR [#3](https://github.com/imu31465/bloxd-player-search-tasks/pull/3) is merged to task main. Production Enrich now runs partitions0..9 with cap400, sleep0.7 and DB batch25.
- Exact runtime source validation #23 / [46330653385](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46330653385) passed 73 unit/SQLite tests and four disposable PostgreSQL16 shard integration, including 5→10 partition coverage. Task validations #132–#135 all passed eight jobs each; #135 additionally verifies `/10` summary parsing and parser-only replay protection.
- Census #47 / [46331155321](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46331155321) is the latest full census: 4,161,023 total rows, maximum ID **4,421,311**, next overlapping cursor4,419,311, 32,487 additions, all four scans/finalizer successful and Discord HTTP204.

### Initial 10-worker canary — Enrich #376

[Run #376 / 46332462149](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46332462149) completed success: prepare pinned exact source SHA `cc9585c0cb3298b76c36f7b7dc898fd90cf53f25`; all ten workers cloned and resolved a live SP token; all ten jobs and notify-controller passed.

| Worker | Inherited old cursor | New cursor end | Fetch / snapshots | Gone | Error | Pending | Duration | DB batches / persist |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 972740 (old0) | 976740 | 400 / 400 | 0 | 0 | 600 | 349s | 16 / 31.4s |
| 1 | 968956 (old1) | 972961 | 400 / 400 | 0 | 0 | 600 | 349s | 16 / 29.3s |
| 2 | 963352 (old2) | 967352 | 400 / 400 | 0 | 0 | 600 | 348s | 16 / 29.4s |
| 3 | 967173 (old3) | 971183 | 400 / 400 | 1 | 0 | 599 | 345s | 16 / 8.4s |
| 4 | 963804 (old4) | 967814 | 400 / 400 | 1 | 0 | 599 | 347s | 16 / 7.4s |
| 5 | 972740 (old0) | 976755 | 400 / 400 | 0 | 0 | 600 | 343s | 16 / 27.1s |
| 6 | 968956 (old1) | 972966 | 400 / 400 | 1 | 0 | 599 | 358s | 16 / 12.8s |
| 7 | 963352 (old2) | 967357 | 400 / 400 | 0 | 0 | 600 | 350s | 16 / 12.8s |
| 8 | 967173 (old3) | 971198 | 400 / 400 | 2 | 0 | 598 | 349s | 16 / 9.6s |
| 9 | 963804 (old4) | 967829 | 400 / 400 | 2 | 0 | 598 | 357s | 16 / 15.1s |

Totals: **4,000 fetched / changed / snapshots**, gone7, errors0, skipped0, pending5,993 at the intentional fetch cap, **4,007 journal outcomes**, **160 DB batches /183.3s persistence**, mean worker duration **349.5s**, 4,000 report rows / **867,489 attachment bytes**, and all ten Discord deliveries **HTTP200**. No HTTP420/429 or fetch/mint failures were found in the worker logs.

The observed worker mean is close to the prior five-worker mean (~356s) while the batch contains 4,000 instead of2,000 profiles. This is one successful canary, not yet a long-term throughput guarantee; continue to compare actual start-to-start cadence, WAF behavior and Census growth before calling the scale-up permanently safe.

### Controller parser repair and continuation

The first post-run controller expected log suffix `/5` and therefore paused with `missing-or-ambiguous-summary-0` before recording any worker state. The worker run itself was successful; this was a controller-only parsing bug.

- Controller fix commit `11d57dbc19637e267b0a0a1e6cb62cd741d2befa` changes the exact summary suffix to `/10` and adds a narrowly scoped replay only when the last recorded run succeeded, `latest_workers` is empty and the pause reason is a missing/ambiguous summary. Replay does not increment `total_runs_observed` twice.
- Controller #504 / [46333549491](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46333549491) replayed #376 successfully. `ENRICH_PROGRESS.json` now has `last_run_id=46332462149`, status `running`, `total_runs_observed=361`, latest worker keys0..9 and cycle keys0..9; all ten cycles remain unwrapped/incomplete.
- Public task validation #134 / [46333549557](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46333549557) passed for the parser change; validation #135 / [46333612780](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46333612780) passed all eight jobs with the added ten-way summary/replay guards.
- Enrich #377 / [46333587120](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46333587120) was automatically dispatched from the recovered controller. It has the ten-worker matrix; prepare pinned the same source SHA `cc9585c0cb3298b76c36f7b7dc898fd90cf53f25`; all ten live SP-token steps have passed and all ten Drip steps are running. Its cursor starts must match #376's end cursors.

New target keys `census_enrich_cursor_v2_0..9` are the active cursor namespace. Legacy `census_enrich_cursor_0..4` remain unchanged as migration sources/rollback state. Do not edit either key set manually, overlap writers or query production Neon while any writer/controller is active. No private Actions, paid runners or billing changes.

Full initial refresh remains incomplete. All ten cycles must pass latest Census #47 maximum ID4,421,311, wrap below242,336, revisit through the boundary with no unresolved pending/errors, then pass final read-only four-shard Neon reconciliation and cursor parity.

## Live production cutover follow-up — Enrich #382 and Census #48 — 2026-11-30

Enrich #382 / [46340719601](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46340719601) is the latest independently audited ten-worker batch at this checkpoint. It completed successfully.

- Prepare and all ten worker jobs pinned the same private source runner SHA: `cc9585c0cb3298b76c36f7b7dc898fd90cf53f25`.
- Every worker used `--limit 1000 --sleep 0.7 --fetch-cap 400 --write-batch-size 25`, namespace `census_enrich_cursor_v2`, and the explicit 5-to-10 migration source namespace.
- Ten worker jobs all concluded success: **4,000 fetched/refreshed profiles, 4,000 snapshots, 5 gone, 0 fetch errors, 0 skipped, 5,995 pending** at the intended fetch cap. The journal persisted **4,005 outcomes**.
- Persistence completed in **160 database batches**; aggregate recorded persistence time was **159.8 seconds**. Mean worker elapsed time was **347.8 seconds**.
- All ten workers successfully captured and resolved a live SP token using the browser fallback, wrote journal outcomes, and sent player-change reports. All **10/10 Discord notifications returned HTTP 200**.
- All ten worker logs were independently scanned. No HTTP 420/429, profile-fetch rejection, token-mint failure or traceback was present. The summary suffix `ABORTED (fetch cap 400 reached)` is the expected bounded stop after 400 successful fetches, not a failed Actions job.
- New modulo-10 cursors advanced as follows:

| Worker | Cursor start | Cursor end | Fetched | Gone | Errors | Pending | Elapsed |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 996,750 | 1,000,760 | 400 | 1 | 0 | 599 | 348s |
| 1 | 992,961 | 996,961 | 400 | 0 | 0 | 600 | 350s |
| 2 | 987,392 | 991,392 | 400 | 0 | 0 | 600 | 346s |
| 3 | 991,223 | 995,223 | 400 | 0 | 0 | 600 | 345s |
| 4 | 987,814 | 991,814 | 400 | 0 | 0 | 600 | 339s |
| 5 | 996,805 | 1,000,815 | 400 | 1 | 0 | 599 | 350s |
| 6 | 993,006 | 997,016 | 400 | 1 | 0 | 599 | 345s |
| 7 | 987,387 | 991,397 | 400 | 1 | 0 | 599 | 357s |
| 8 | 991,268 | 995,278 | 400 | 1 | 0 | 599 | 350s |
| 9 | 987,839 | 991,839 | 400 | 0 | 0 | 600 | 348s |

The latest committed `ENRICH_PROGRESS.json` has `last_run_id=46340719601`, `total_runs_observed=367`, and ten cursor-cycle records. Every cycle remains `wrapped=false` / `completed=false`. The legacy five cursor keys remain the migration/rollback source and must not be edited manually.

Census #48 / [46339147736](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46339147736) completed successfully: **4,197,532 players**, maximum ID **4,459,311**, next overlapping frontier cursor **4,457,311**, 36,509 additions, and finalizer Discord HTTP 204. This supersedes Census #47.

Controller #512 / [46341450893](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46341450893) has committed the #382 checkpoint and is in the protected post-Census 15-minute writer-arrival grace. At the last Actions API check it was the only active workflow; there were no active or queued Census, Enrich or Sweep writers. Do not dispatch a duplicate run or edit controller-owned progress.

The source runner branch received a documentation-only commit `c86171359a3b408dcf5544a8caa3cc284a5e7cab` after #382 to mark the ten-worker cutover active and record this evidence. It changes only `README_SYSTEMS.md`; the runtime used by #382 remains the tested source SHA above. Subsequent Enrich prepare jobs must pin and report their exact current source SHA across all ten workers.

Full initial refresh remains incomplete. Every worker must pass the latest Census maximum **4,459,311**, wrap below initial boundary **242,336**, revisit through the boundary with no unresolved pending/errors, and then pass final read-only four-shard Neon reconciliation and cursor parity during a fully inactive writer/controller window. No private-repository Actions, paid runners or billing changes.

## Controller #512 completed; Enrich #383 started on current runner HEAD — 2026-11-30

Controller #512 / [46341450893](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46341450893) completed successfully after its protected post-Census writer-arrival grace. It verified no other active/queued writer, passed the catch-up and overdue-Census guards, and dispatched exactly one bounded Enrich run: #383 / [46344549862](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46344549862). No manual dispatch was used.

Enrich #383 has a successful cutover gate and prepare job. Prepare pinned the current private runner HEAD exactly: `c86171359a3b408dcf5544a8caa3cc284a5e7cab`. All ten `drip (0..9)` jobs have been created; at this checkpoint nine had entered the Drip refresh step and the remaining shard was resolving its live SP token. All completed token-resolution steps succeeded. The run keeps cap400, sleep0.7, write batch25, and the v2 cursor migration arguments.

Because #383 is still running, `ENRICH_PROGRESS.json` remains controller-owned at the last completed batch, #382 / `46340719601`; do not change it. Wait for #383 to finish, then inspect prepare and all ten worker logs, reconcile all worker cursors, attempt-journal/snapshot/DB batch metrics, error/gone/pending, browser token capture, and Discord HTTP200 delivery before accepting the run or allowing the next controller dispatch.

The source compare from the runtime SHA `cc9585c0cb3298b76c36f7b7dc898fd90cf53f25` to current runner HEAD `c86171359a3b408dcf5544a8caa3cc284a5e7cab` contains only `README_SYSTEMS.md`; there is no runtime code delta. The current run therefore exercises the same tested runtime as #382. Do not run a production Neon reconciliation while Enrich #383 or any controller is active.

## Ten-worker production continuation — Enrich #383–#386 — 2026-11-30

All four consecutive runs completed successfully with ten of ten worker jobs, ten journal writes, ten player-change reports and ten Discord HTTP200 deliveries per run. Prepare and all workers in each run used one identical source SHA.

| Enrich run | Source runner SHA | Fetches / snapshots | Gone | Errors | Skipped | Pending | Mean worker time | Discord |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| [#383](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46344549862) | `c86171359a3b408dcf5544a8caa3cc284a5e7cab` | 4,000 / 4,000 | 3 | 0 | 0 | 5,997 | 346.2s | 10/10 HTTP200 |
| [#384](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46345375837) | `c86171359a3b408dcf5544a8caa3cc284a5e7cab` | 4,000 / 4,000 | 1 | 0 | 0 | 5,999 | 348.2s | 10/10 HTTP200 |
| [#385](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46346207347) | `8b554efb1500280dbab71d0f1779306e689e537b` | 4,000 / 4,000 | 2 | 0 | 0 | 5,998 | 352.1s | 10/10 HTTP200 |
| [#386](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46347024340) | `8b554efb1500280dbab71d0f1779306e689e537b` | 4,000 / 4,000 | 6 | 0 | 0 | 5,994 | 349.0s | 10/10 HTTP200 |

Four-run aggregate: **16,000 profiles fetched/refreshed and 16,000 snapshots**, 12 gone, 0 fetch errors, 0 skipped, 23,988 pending at the intentional per-worker cap, **16,012 journal outcomes**, **640 DB batches**, 40/40 successful Discord deliveries. Mean worker elapsed across the 40 workers was **348.9 seconds**. No HTTP420/429, profile rejection, token-mint failure, traceback, journal failure or cursor-commit failure was found in the worker logs.

Live SP token resolution succeeded in all **40/40** workers using the Playwright/browser fallback. All 40 workers persisted their attempt journal, prepared one report with 400 players, and delivered HTTP200. The expected `ABORTED (fetch cap 400 reached)` is a bounded stop, not a failed Actions job.

Cursor continuity was checked across all four runs: every worker's start cursor equals its previous run's end cursor. End cursors by worker0..9:

- #383: 1,004,760 / 1,000,971 / 995,392 / 999,223 / 995,814 / 1,004,825 / 1,001,016 / 995,417 / 999,278 / 995,839
- #384: 1,008,760 / 1,004,971 / 999,392 / 1,003,223 / 999,814 / 1,008,825 / 1,005,016 / 999,427 / 1,003,278 / 999,839
- #385: 1,012,760 / 1,008,971 / 1,003,392 / 1,007,223 / 1,003,824 / 1,012,825 / 1,009,016 / 1,003,427 / 1,007,278 / 1,003,849
- #386: 1,016,780 / 1,012,971 / 1,007,392 / 1,011,243 / 1,007,824 / 1,016,825 / 1,013,016 / 1,007,437 / 1,011,288 / 1,007,849

Run #386's progress checkpoint is controller-owned: `ENRICH_PROGRESS.json` has `last_run_id=46347024340`, `total_runs_observed=371`, ten worker summaries, and all ten worker cycles remain `wrapped=false` / `completed=false`. The initial boundary remains **242,336**. All ten workers are still in the first forward pass.

Controller #517 / [46347754597](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46347754597) has committed the #386 progress and is the only active workflow at this checkpoint. It is in the protected census/sweep safe-writer wait; there are no active or queued Census, Enrich or Sweep writers. Do not dispatch manually, edit progress, or query production Neon.

The private source runner HEAD is `8b554efb1500280dbab71d0f1779306e689e537b`. Compare from `c86171359a3b408dcf5544a8caa3cc284a5e7cab` shows only `tests/test_enrich_progress.py` changed: it adds regression tests for a possible 10-to-20 cursor refinement, without modifying runtime or enabling twenty workers. Production remains ten workers with cap400, sleep0.7 and batch25.

Full initial refresh remains incomplete. The current latest finalized Census boundary remains #48 max ID4,459,311 until a later Census finalizes. Every cursor must pass the latest Census maximum, wrap below242,336, return through the boundary with no unresolved pending/errors, then pass final read-only four-shard Neon reconciliation and persisted cursor parity. No private Actions, paid runners or billing changes.

### Documentation-only source HEAD follow-up — 2026-11-30

After validation #138 pinned and passed exact source runner SHA `8b554efb1500280dbab71d0f1779306e689e537b`, the source `runner` branch advanced to `7160c8f9626d34ae7857e21a065e15d5d4d9f00c` through a documentation-only README_SYSTEMS.md cleanup. No runtime or test code changed in that latest commit. The next Enrich prepare job must pin this current runner HEAD and all ten workers must match it exactly.

## Provisional capacity comparison — first post-cutover Census interval — 2026-11-30

Census #47 finalized at **00:56:24.100Z** and Census #48 at **02:16:26.781Z**. Census #48 added **36,509** player rows over **4,802.681 seconds**, approximately **27,366 additions/hour**.

Enrich #383–#386 each completed **4,000** profile fetches/snapshots. Their start-to-start gaps were **7m48s**, **7m43s**, and **7m44s** (mean465s), corresponding to approximately **30,968 profile refreshes/hour**. The provisional observed headroom is therefore only **13.2%** over the measured Census additions.

This is one Census interval, not a final capacity decision. Census #49 / [46350730411](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46350730411) is still scanning the next 40,000-ID window; the planned upper bound is not a finalized maximum. Once #49 finalizes, calculate its addition rate over the exact #48-finalizer-to-#49-finalizer time span and recompute the weighted two-interval rate-vs-growth. Keep production at ten workers/cap400/sleep0.7/batch25 until that check completes.

Draft 10-to-20 prototype PR [#4](https://github.com/imu31465/bloxd-player-search-tasks/pull/4) is not authorized for production. Its latest isolated validation Run #8 / [46351029820](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46351029820) passed with a temporary progress-copy migration test and read-only token permission guards. Twenty workers at0.7s would double aggregate request rate; do not merge/enable it without meaningful measured headroom and a separate monitored WAF/Neon canary.


## Latest live checkpoint — 2026-12-01 (Enrich #492 / Census #70)

### Enrich #492 — verified bounded batch

[Run #492](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46627076225) completed successfully with the cutover gate, prepare, all ten worker jobs, and the notify-controller handoff successful. Prepare and all ten workers pinned the same exact private source runner SHA `c2139f5c5ce28690c8376a1383f936ad4db21d3f`.

The production invocation remained unchanged: ten workers (modulo-10), `--limit 1000 --sleep 0.7 --fetch-cap 400 --write-batch-size 25`, namespace `census_enrich_cursor_v2`, migration from the legacy five-way namespace. Storage-map validation passed with 64 buckets / 16 per physical shard and all four shard configurations present.

| Worker | Cursor start | Cursor end | Fetches / snapshots | Gone | Errors | Pending | DB batches / persist |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1,437,220 | 1,441,230 | 400 / 400 | 0 | 0 | 600 | 16 / 6.5s |
| 1 | 1,433,061 | 1,437,071 | 400 / 400 | 1 | 0 | 599 | 16 / 32.4s |
| 2 | 1,423,912 | 1,427,912 | 400 / 400 | 0 | 0 | 600 | 16 / 16.3s |
| 3 | 1,431,783 | 1,435,793 | 400 / 400 | 1 | 0 | 599 | 16 / 28.5s |
| 4 | 1,428,254 | 1,432,254 | 400 / 400 | 0 | 0 | 600 | 16 / 31.1s |
| 5 | 1,434,455 | 1,438,455 | 400 / 400 | 0 | 0 | 600 | 16 / 29.9s |
| 6 | 1,431,826 | 1,435,826 | 400 / 400 | 0 | 0 | 600 | 16 / 26.7s |
| 7 | 1,427,997 | 1,430,667 | 400 / 400 | 2 | 1 | 598 | 16 / 29.5s |
| 8 | 1,431,808 | 1,435,808 | 400 / 400 | 0 | 0 | 600 | 16 / 32.3s |
| 9 | 1,426,479 | 1,430,499 | 400 / 400 | 0 | 0 | 600 | 16 / 11.0s |

Run totals: **4,000 fetched/refreshed profiles and 4,000 snapshots; gone 4; fetch errors 1; skipped 0; pending 5,996; journal outcomes 4,005; 160 DB batches; 244.2s cumulative DB persistence; 347.5s mean worker duration.** The bounded `ABORTED (fetch cap 400 reached)` suffix is expected.

Worker 7 encountered one Bloxd/Cloudflare HTTP 502. The run's controller-owned progress retains that retry at the exact failed cursor (`retry_count=1`); this outcome is **not yet resolved**. The next eligible pass must retry it after the configured error cooldown and prove a successful fetch or later updated profile plus later snapshot. No manual cursor/progress edit or force dispatch is allowed. The other nine workers had zero fetch errors.

All ten workers resolved a live SP token through the browser fallback, persisted their attempt journal, prepared 400-player reports, and delivered Discord HTTP200 (10/10). No HTTP420/429, token-mint failure, journal/cursor write failure, database traceback, or worker traceback was found. The expected initial missing-Playwright message was followed by successful installation/browser capture and is not a token failure.

Cursor continuity from #491 to #492 was exact for all ten workers: each #492 start equals the corresponding #491 end. Each cursor remains in its modulo-10 partition. The controller-owned `ENRICH_PROGRESS.json` now records `last_run_id=46627076225`, `total_runs_observed=476`, `status=running`, and worker 7's retained retry cursor. Do not edit this file.

### Census #70 — latest finalized moving frontier

[Census #70](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46626613813) completed all four scans and the finalizer successfully; Discord delivery returned HTTP200. It found 2,984 records in the 3,000-ID window, added 1,365, and finalized at **4,855,601 players**, maximum ID **5,210,809**, next overlapping frontier cursor **5,208,809**. This is the current maximum-ID boundary for full-refresh acceptance; do not use the older #48 maximum.

Census #69 finalized at 09:04:38.081Z with total 4,854,236 / max ID 5,209,809; #70 finalized at 10:28:36.375Z. The #69→#70 interval added 1,365 over 83m58.294s (about 975/hour). The preceding #68→#69 interval added 501 over 86m57.874s (about 346/hour). The combined two-interval rate is about 656/hour. These incremental windows differ in size and observed additions; retain ten workers and do not infer that the isolated 20-worker prototype is safe from this alone.

### Exact-source validation and controller

Public validation [Run #27](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46410533006) pinned exact source SHA `c2139f5c5ce28690c8376a1383f936ad4db21d3f` and passed compileall, all **80 unit/SQLite tests**, and four disposable PostgreSQL 16 shard-writer integrations. The source delta since the previous documented runner head includes the tested Discord `wait=true` delivery confirmation; no production Neon was used by validation.

Continuation controller #652 / [46628269045](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46628269045) is active in the protected Census/Sweep writer-window wait. It has committed #492's progress and must own the next dispatch. No manual dispatch, duplicate writer, cursor edit, or production Neon read while any writer/controller is active.

### Acceptance remains incomplete

All ten cycles still start at boundary **242,336** and remain `wrapped=false` / `completed=false`. Current worker cursors are approximately 1.42–1.44 million, below the current Census maximum 5,210,809. The single HTTP502 retry is unresolved. The 20-worker PR [#4](https://github.com/imu31465/bloxd-player-search-tasks/pull/4) remains Draft and unauthorized. Production stays at ten workers, cap400, sleep0.7, batch25, public GitHub-hosted runners only, with no paid usage or billing changes.

Full acceptance still requires every worker to pass the latest maximum, wrap below 242,336 and revisit the boundary; all pending/error/ambiguous outcomes resolved; final four-shard read-only reconciliation and persisted-cursor parity with zero missing rows/orphan snapshots; exact current-source public validation; successful live Discord delivery; and no active/queued writers or controllers. Do not set `status=completed` before every condition is independently proven.


## Initial full-refresh watermark and rolling maintenance — 2026-12-02

The initial full-profile refresh now has a finite, immutable target. Census keeps increasing the live maximum ID, so the first-pass completion target must not follow that moving value.

- `ENRICH_TARGET.json` pins the initial generation to **ID 5,255,705**, from finalized Census **#74** (run `46679499575`, finalized 2026-12-01 15:39:40 UTC).
- In `mode: initial_fixed`, each of the ten workers passes `--target-max-id 5255705`. The source query is constrained to `Player.id <= 5,255,705`, and cursor wrap uses the same bound. The value is immutable for this generation; later Census runs do not extend it.
- IDs above the fixed target are deliberately excluded from the first generation. The controller stops at `final_verification_required` after all ten workers complete their fixed-target pass and low-ID boundary revisit. This is not final acceptance by itself: the four-shard read-only reconciliation, cursor parity, and unresolved journal/pending checks remain required.
- Only after that independent acceptance, change `ENRICH_TARGET.json` to `mode: maintenance` and set `maintenance_authorized_at` to the acceptance timestamp. The controller then reuses each persisted next cursor (without resetting or hand-editing it) and starts a rolling maintenance generation.
- In maintenance mode the workflow omits `--target-max-id`; each worker uses the current live DB maximum and the controller never declares a moving-frontier pass permanently complete. The 24-hour success journal cooldown keeps already-refreshed profiles from being fetched again immediately; new IDs and profiles whose cooldown expires are picked up as the cursor advances.
- The initial target and its Census provenance remain recorded after the transition. Progress separately reports the latest live maximum observed by maintenance runs.

Production pacing is intentionally unchanged: **10 workers, 400 fetches/worker/run, 0.7-second pacing, 25-profile DB batches, public GitHub-hosted runners, free-only services**. This change does not enable the disabled 20-worker prototype.


## Latest live checkpoint — 2026-12-02 (Enrich #559–#560 / Census #84 / notification PR #22)

### Exact source validation and production revision

- Private source PR [#22](https://github.com/imu31465/bloxd-player-search/pull/22) merged at **`ec2e26b30d9e9400b513b22c62c07042e6bcded7`** on 2026-12-02 11:26:16 UTC. It changes only Enrich/Sweep Discord embed presentation and tests/docs: aggregate counts stay in the embed; player-level changes remain only in the attached report.
- Exact current source HEAD validation passed on public GitHub-hosted runners: candidate validation [Run #31](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46873345972), requested by task-repo commit `d821aa02b9934e0514b4ca22a2281e3cebfc012d`. The job fetched and verified exact source SHA `ec2e26b30d9e9400b513b22c62c07042e6bcded7`, passed compileall, **86 unit/SQLite tests**, and the four disposable PostgreSQL 16 shard-writer integrations. No production Neon was accessed by validation.
- Enrich #559 used task workflow revision `15e3aa7706c4ed6f1a76538e8b4eba8a8010ccef` and pre-merge source runner SHA `fbdeba6f448ba5cad1ead04d8e22c4b34a120c7f`.
- Enrich #560 used task workflow revision `48ddd0751adaa79cb54d9069b4c2f73c40dbd575`; prepare and all ten workers pinned the exact new source runner SHA `ec2e26b30d9e9400b513b22c62c07042e6bcded7`.

Production configuration remained unchanged: ten modulo-10 workers, `--limit 1000 --sleep 0.7 --fetch-cap 400 --write-batch-size 25 --cursor-namespace census_enrich_cursor_v2 --cursor-migrate-from-count 5 --cursor-migrate-from-namespace census_enrich_cursor`, with worker `i/10`. The storage map remains 64 buckets / 16 per physical shard across all four configured shards. Legacy five-way cursor keys remain untouched. No paid runners, private-repository Actions minutes, billing changes, or spending-control changes were used.

### Enrich #559 — successful bounded batch

[Run #559](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46869736865) completed successfully: cutover gate, prepare, all ten workers, and notify-controller passed. All workers used the fixed initial target **5,255,705**.

| Worker | Cursor start | Cursor end | Fetches / snapshots | Gone | Errors | Skips | Pending | DB batches / persist |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1,712,700 | 1,719,380 | 400 / 400 | 2 | 0 | 266 | 332 | 16 / 9.9s |
| 1 | 1,713,321 | 1,717,331 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 11.9s |
| 2 | 1,702,442 | 1,706,442 | 400 / 400 | 0 | 0 | 0 | 600 | 16 / 25.2s |
| 3 | 1,712,443 | 1,716,503 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 29.3s |
| 4 | 1,707,284 | 1,711,304 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 28.9s |
| 5 | 1,712,425 | 1,716,475 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 11.4s |
| 6 | 1,709,406 | 1,713,466 | 400 / 400 | 0 | 0 | 0 | 600 | 16 / 29.7s |
| 7 | 1,707,657 | 1,711,677 | 400 / 400 | 2 | 0 | 0 | 598 | 16 / 28.8s |
| 8 | 1,711,528 | 1,715,598 | 400 / 400 | 0 | 0 | 0 | 600 | 16 / 33.3s |
| 9 | 1,705,609 | 1,709,619 | 400 / 400 | 0 | 0 | 0 | 600 | 16 / 29.0s |

Totals: **4,000 successful fetches, 4,000 refreshed profiles/snapshots, 8 gone outcomes, 0 fetch errors, 266 cooldown skips, 5,726 pending candidates, 4,009 journal outcomes, 160 DB batches / 237.4s cumulative persistence, 358.8s mean worker duration**. Ten report attachments contained 4,000 rows / **862,184 bytes**; all ten Discord deliveries returned HTTP 200. The fetch-cap stop on each worker that reached 400 is expected. No HTTP 420/429, WAF rejection, token failure, journal/cursor write failure, or traceback was found.

Cursor continuity from Enrich #558 to #559 was verified for all ten modulo partitions: every #559 start equals the corresponding #558 end.

### Enrich #560 — successful bounded batch with one retained fetch error

[Run #560](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46871603712) completed successfully at the Actions level: cutover gate, prepare, all ten workers, and notify-controller passed. All ten workers pinned source SHA `ec2e26b30d9e9400b513b22c62c07042e6bcded7`.

| Worker | Cursor start | Cursor end | Fetches / snapshots | Gone | Errors | Skips | Pending | DB batches / persist |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1,719,380 | 1,723,470 | 400 / 400 | 0 | 0 | 0 | 600 | 16 / 7.7s |
| 1 | 1,717,331 | 1,721,401 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 8.5s |
| 2 | 1,706,442 | 1,710,442 | 400 / 400 | 0 | 0 | 0 | 600 | 16 / 10.4s |
| 3 | 1,716,503 | 1,720,513 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 7.2s |
| 4 | 1,711,304 | 1,715,384 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 25.2s |
| 5 | 1,716,475 | 1,720,475 | 400 / 400 | 0 | 0 | 0 | 600 | 16 / 29.1s |
| 6 | 1,713,466 | 1,717,466 | 400 / 400 | 0 | 0 | 0 | 600 | 16 / 10.0s |
| 7 | 1,711,677 | 1,712,567 | 400 / 400 | 1 | 1 | 0 | 599 | 16 / 18.1s |
| 8 | 1,715,598 | 1,719,608 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 9.7s |
| 9 | 1,709,619 | 1,713,699 | 400 / 400 | 1 | 0 | 0 | 599 | 16 / 12.5s |

Totals: **4,000 successful fetches, 4,000 refreshed profiles/snapshots, 6 gone outcomes, 1 fetch error, 0 cooldown skips, 5,994 pending candidates, 4,007 journal outcomes, 160 DB batches / 138.4s cumulative persistence, 362.2s mean worker duration**. Ten report attachments contained 4,000 rows / **860,720 bytes**; all ten Discord deliveries returned HTTP 200. All ten live SP-token resolutions succeeded through the browser fallback. No HTTP 420/429, WAF rejection, DB contention, journal/cursor commit failure, or traceback was found.

Worker 7 recorded one transient SSL handshake timeout during a profile fetch. It is an unresolved fetch error, not a green-run completion: the controller must retain and retry it after the configured cooldown, then prove a later successful fetch or a later `updated_at` plus later latest snapshot. No manual force refresh, cursor edit, or progress edit is permitted.

Cursor continuity from #559 to #560 was exact for all ten workers: each #560 start equals the corresponding #559 end. Every worker remains in its disjoint modulo-10 partition. The bounded `fetch cap 400 reached` stop is expected; it does not mean the full refresh is complete.

### Latest Census and immutable first-generation watermark

[Census #84](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46870113865) completed all four scan shards and finalization successfully. It found **11,351** records in its 12,000-ID window, added **9,627**, and finalized at **4,953,540 player rows**, live maximum ID **5,327,946**, next overlapping frontier **5,325,946**. Census Discord delivery returned HTTP 200.

The initial fixed-refresh watermark remains **5,255,705**, sourced from finalized Census #74 (run `46679499575`, finalized 2026-12-01 15:39:40 UTC). This watermark is deliberately immutable during the initial generation; do not extend or rewrite it just because the live Census maximum has advanced. IDs above the fixed initial watermark are handled by rolling maintenance only after the initial ten-worker cycles and independent final acceptance. Keep the distinction between the current live maximum (**5,327,946**) and the immutable first-generation target (**5,255,705**) explicit in all reports.

### Controller ownership and database-read restriction

- Controller #740 / [run 46870955695](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46870955695) completed the safe-writer checks and dispatched Enrich #560 exactly once.
- Controller #742 / [run 46871495634](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46871495634) remains active in the protected Census/Sweep writer-window wait. Controller #743 / [run 46872982389](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/46872982389) is pending behind the controller concurrency group. Do not manually dispatch, cancel, or bypass either controller.
- Controller-owned `ENRICH_PROGRESS.json` is still at `last_run_id=46869736865` / Enrich #559 and `total_runs_observed=543` because #742 has not yet passed its safe-window wait and caught up #560. This is intentionally not edited by hand; let the controller process #560 and retain the worker-7 retry.
- Enrich #560 and Census #84 are completed; no writer is active in the latest Actions listing. However, controllers #742 and #743 are active/queued, so **do not query production Neon** yet. Read-only four-shard reconciliation, cursor parity, row/snapshot/orphan counts, and latest retry verification must wait until a fresh Actions listing proves no writer or controller is active or queued.

### Acceptance remains incomplete

All ten cycles still have `wrapped=false` / `completed=false`; their cursors remain around 1.70–1.72 million, below the immutable initial target 5,255,705 and low-ID revisit boundary 242,336. Worker 7's one fetch error remains unresolved, and the aggregate pending counts are still bounded-pass remainders. Do not set `ENRICH_PROGRESS.json` to completed.

The 20-worker prototype PR [#4](https://github.com/imu31465/bloxd-player-search-tasks/pull/4) remains Draft and unauthorized. Production stays at ten workers, cap400, sleep0.7, batch25, public GitHub-hosted runners only. Final acceptance still requires all ten fixed-target cycles to wrap below 242,336 and advance back through the boundary, every pending/error/ambiguous outcome to be resolved, exact-source public validation, final read-only four-shard reconciliation with zero missing rows/orphan snapshots and persisted-cursor parity, successful live Discord delivery, and no active/queued writers or controllers.


## BBM-driven Bloxd SP token guard — 2026-12-04

BBM's live production build `gn1nl.b9ab5dee` changed the SP builder call to a module-exported form. The previous static extractor expected an inline builder function and no longer matches that production bundle. The old token step was also allowed to continue after browser capture failed, so `app.py` could fall back to a committed token from an older build; Enrich #648 and #649 exposed that path with HTTP 420 on mint.

The production guard now works as follows:

- Enrich and Sweep install Playwright and use `fetch_sp_token.py --browser-only` to capture the 3PSIDMCSP value from the current live browser request.
- The captured candidate must pass the script's live mint validation and a strict 60-character URL-safe format check before it is masked and written to `GITHUB_ENV`.
- Token-preflight failure is fatal for that worker. It skips profile/social requests rather than trying an old committed token.
- The actual app step sets `BLOXD_REQUIRE_FRESH_SP=1`; `app.py` refuses to initialize in this mode unless a fresh, well-formed token was provided. Local development retains the legacy fallback when this switch is absent.
- No player rows, snapshots, cursors, progress files, or Neon production data are modified by this fix.

Private source PR [#23](https://github.com/imu31465/bloxd-player-search/pull/23) merged to `runner` at `a0911c21a27e185370185f53f7792776d418a5d2`. Public GitHub-hosted exact-source validation [Run #32](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/47271192692) passed on the candidate SHA; post-merge exact-head validation [Run #33](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/47271411960) also passed on the merged SHA. Validation covered compileall, **92 unit/SQLite tests**, and the disposable PostgreSQL 16 shard-writer integration across four isolated shard services. No production Neon connection or write was used.

Task workflow PR [#9](https://github.com/imu31465/bloxd-player-search-tasks/pull/9) carries the Enrich/Sweep preflight changes and regression validation. Its shared writer concurrency remains `player-search-writers` with `cancel-in-progress: false`; production remains ten workers, fetch cap 400, sleep 0.7 seconds, batch size 25, and the existing four-shard storage map. The current automatically running Enrich batch that began before this PR is not retroactively changed; the controller must continue owning all subsequent dispatches.


## Validation runner database isolation — 2026-12-04

The public `source-pr-validation.yml` workflow now validates production secret presence and URL structure only. Its previous scheduled-runner check opened the four production Neon connections to execute a read-only schema-grant `SELECT`; even though it did not write data, that read could overlap a live Enrich/Census/Sweep writer. The connection step and PostgreSQL client installation have been removed. Validation remains on public GitHub-hosted runners and disposable PostgreSQL 16 service containers; no production Neon connection is needed for source validation.

The shared workflow regression test now fails if `source-pr-validation.yml` reintroduces production connection code or the former read-only `SELECT` step. This preserves the hard rule that production Neon is never queried while a writer or continuation controller is active or queued.


## Fetch-attempt journal storage recovery — 2026-12-06

Enrich remains paused after DiskFull failures on shard-01. The root cause was the shared control-plane `Meta` table holding approximately 2.4 million `bloxd_fetch_<id>` cooldown markers (the same per-player cache used by Enrich, Sweep, and the on-demand profile refresher). The other three Neon projects have substantially more available space.

The private source runner now routes these per-player markers to a compact `player_fetch_attempts` table on shard-02, shard-03, or shard-04. shard-01 remains the control plane for census and cursor keys, and the new attempt table is deliberately not created on that saturated project. The 24-hour success cooldown and 10-minute error/gone cooldown remain unchanged. During migration, reads prefer the distributed table and fall back to the old Meta marker when a copy has not yet been completed. Writes go only to the distributed table.

The one-time migration is designed as three separate phases:

1. `audit`: read-only validation of legacy marker shape, row counts, destination table sizes, and available capacity.
2. `copy`: additive/idempotent copy to the distributed shards; it verifies every legacy marker and leaves all old Meta rows untouched.
3. `compact`: verifies the copy again, then transactionally replaces shard-01 Meta with its non-journal control rows only. This avoids `VACUUM FULL` and its temporary-space requirement. The workflow requires a separate manual dispatch and the exact confirmation `COMPACT-SHARD-01-META`.

The guarded workflow is `.github/workflows/fetch-journal-migration.yml`. It refuses to run unless Enrich is paused for the known consecutive storage failures and Census, Sweep, Enrich, and the continuation controller are all idle. The request file currently starts with the read-only audit phase.

Private source candidate validation is requested for exact source head `a8a4c7355a0b86d07b36fdfe9fe87c9f83f2101f` via `SOURCE_VALIDATION_REQUEST.json`. This validation uses public GitHub-hosted runners and disposable PostgreSQL services only; it does not connect to production Neon.

**Current state:** implementation and migration tooling are committed; the read-only audit is requested. No production attempt markers, profiles, snapshots, or cursor rows have been changed by this migration. Enrich must remain paused until the migration copy and compaction are independently verified and Neon confirms the storage headroom is back.


### Audit result — 2026-12-06

The read-only inventory completed successfully in migration Run #1:

- Legacy `bloxd_fetch_*` rows on shard-01: **2,407,201**
- Malformed markers: **0**
- New destination journal rows before copy: **0** on all three destinations
- Destination database sizes: shard-02 **735,199,232 B**, shard-03 **734,920,704 B**, shard-04 **735,133,696 B**
- The destination journal table is present and empty on shard-02..04 (8,192 B each); no journal table was created on shard-01.

The largest destination is about 700.9 MiB, below the copy workflow's 900 MiB stop threshold and the 1 GiB Neon project limit. Copy is now requested as a separate, additive phase. The legacy source remains intact until every row is copied and re-read from its mapped destination.


The task-side `CUTOVER.json` is also temporarily set to `enabled: false` while this recovery runs. This stops any newly scheduled Census / Enrich / Sweep writer from restarting as soon as the copy lock releases. Census Run #140 was observed cancelled by the gate; the queued Sweep Run #20 will pass through the same disabled gate. Re-enable only after the legacy Meta compaction and post-maintenance storage/cursor verification.


### Exact-head source validation — 2026-12-06

The final private source code head before documentation-only commits, `03967c3a4c6c3da348b5d84eb7a26678a205839d`, passed candidate validation Run #40 / [47602623175](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/47602623175):

- Python compile checks passed.
- Migration CLI `--help` succeeded both as a script and as `python -m`.
- All **98** unit and SQLite integration tests passed.
- The integration test against four disposable PostgreSQL 16 shards passed, including off-control-shard journal writes and the absence of the new journal table on shard-01.

The source-side `README_SYSTEMS.md` now documents the separated control Meta and distributed player-attempt journal layout. No production DB writes were part of candidate validation.


## Free-tier logical-size ceiling block — 2026-12-10

The rolling full-profile refresh is **paused, not complete**. The production Neon projects are on the free tier with a 1 GiB branch logical-size limit. Read-only project metadata on 2026-12-10 showed the four production branches at:

| Shard | Logical size | Free-tier limit |
|---|---:|---:|
| shard-01 | 962,011,136 B | 1,073,741,824 B |
| shard-02 | 1,073,750,016 B | 1,073,741,824 B |
| shard-03 | 1,073,233,920 B | 1,073,741,824 B |
| shard-04 | 1,073,168,384 B | 1,073,741,824 B |

Shard-02 is already 8,192 B above the reported limit; shards 03 and 04 have less than 0.6 MiB of headroom. This matches the repeated PostgreSQL `DiskFull` / `project size limit (1024 MB) has been exceeded` errors. No billing, paid usage, row deletion, snapshot deletion, or manual cursor/progress edit was used.

### Runs and source revision

- Last fully green bounded Enrich: [run 48449850988](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48449850988). All ten modulo-10 workers pinned source runner SHA `78340e56fda022d3006adf509d3c1b19764d048b`, each refreshed 400 profiles and wrote 400 snapshots (4,000 total); all ten fresh SP token preflights succeeded and all ten Discord reports returned HTTP 200. This was a bounded batch, not full-refresh acceptance.
- [Run 48450901895](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48450901895) partially completed: workers 0, 2, 4, and 6 each refreshed 400 profiles/snapshots and delivered HTTP 200 reports; the other six workers failed on storage capacity.
- [Runs 48451952175](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48451952175), [48452384078](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48452384078), and [48452717091](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48452717091) then failed all ten workers with the same Neon DiskFull error. In #484527, all ten live browser SP-token validations passed before persistence failed. No HTTP 420/429 or WAF rejection was found.
- Latest finalized Census: [run 48448446378](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48448446378), 5,802,706 players, max ID 6,262,206, next overlapping cursor 6,260,206; finalizer and Discord delivery succeeded.
- Newer [Census run 48493009700](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48493009700) failed three of four scan-shard persistence jobs with the same DiskFull error. Finalization and controller dispatch were skipped; do not treat its partial scan as a finalized Census watermark.
- Current private `runner` HEAD is `78340e56fda022d3006adf509d3c1b19764d048b`. Compared with the earlier `c2139f5c5ce28690c8376a1383f936ad4db21d3f`, the 21-commit delta includes runtime changes in `app.py`, `sharding.py`, `tools/enrich_profiles.py`, token handling, and tests; it is not docs-only. The last green Enrich used this exact SHA. A separate exact-head public validation was triggered by the writer-gate change and must be checked before resuming.

### Read-only reconciliation after confirming no active or queued writers/controllers

The Actions run list was checked before accessing production Neon. The controller chain was idle; the latest controller [run 48493271384](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48493271384) had completed. Read-only four-shard SQL returned:

| Shard | Players | Snapshots | Empty cosmetics | Nonempty cosmetics | Max player ID | Orphan snapshots |
|---|---:|---:|---:|---:|---:|---:|
| shard-01 | 1,451,332 | 1,161,840 | 0 | 1,451,332 | 6,265,167 | 0 |
| shard-02 | 1,450,596 | 1,161,584 | 0 | 1,450,596 | 6,262,175 | 0 |
| shard-03 | 1,450,501 | 1,161,566 | 0 | 1,450,501 | 6,263,727 | 0 |
| shard-04 | 1,451,030 | 1,161,610 | 0 | 1,451,030 | 6,263,740 | 0 |
| **Total** | **5,803,459** | **4,646,600** | **0** | **5,803,459** | **6,265,167** | **0** |

The persisted `census_enrich_cursor_v2_0..9` values on the control shard were read as follows: worker 0 **4,985,580**; 1 **4,971,051**; 2 **4,970,692**; 3 **4,987,953**; 4 **4,976,124**; 5 **4,973,015**; 6 **4,972,746**; 7 **4,973,127**; 8 **4,963,318**; 9 **4,957,239**. Workers 0, 2, 4, and 6 advanced in the four successful partitions of #484509; the other six remain at their #484498 ends. Legacy five-way cursor keys remain present and untouched. No orphan snapshots were found.

Read-only bloat estimates were only about 3.9–9 MiB per main table, far below the headroom required; this does not justify an autonomous vacuum/rewrite. Do not attempt a writer retry, schema/index change, compression migration, repartition, or deletion as an improvised fix.

### Safety pause and continuation criteria

Controller-owned `ENRICH_PROGRESS.json` records `status=paused`, `last_run_id=48452717091`, `total_runs_observed=1278`, and `last_pause_reason=consecutive-enrich-workflow-failures`. All ten cycles remain `wrapped=false` / `completed=false`. The controller recorded the failed run once; failed-run handling intentionally leaves the database cursors authoritative. Do not edit this file or any cursor manually.

To prevent further futile writes, `CUTOVER.json` was set to `enabled: false` in commit `5cfe4abfb5e04fe028c9ed7322777831f4fe0d55`. The push-triggered Census [run 48525018076](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48525018076) and Sweep [run 48525017953](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48525017953) passed their gates and skipped all writer jobs. The controller remains serialized and no production writer is dispatched while the gate is disabled.

Resume only after a separately reviewed, no-paid capacity remediation proves safe logical-size headroom on every shard, exact current-source public validation passes, and a fresh Actions listing confirms no active/queued writer or controller. Then let the controller own the next Enrich dispatch. Do not mark `ENRICH_PROGRESS.json` completed: all ten cursors still need to pass the latest finalized Census maximum, wrap below 242,336, revisit that boundary, and satisfy the complete final acceptance checks. The 20-worker prototype remains unauthorized.


### Exact current-runner validation — 2026-12-10

Public GitHub-hosted validation [run 48525122298](https://github.com/imu31465/bloxd-player-search-tasks/actions/runs/48525122298), triggered by task workflow revision `5cfe4abfb5e04fe028c9ed7322777831f4fe0d55`, completed successfully. The merged runner job resolved the exact private `runner` source SHA `78340e56fda022d3006adf509d3c1b19764d048b` and passed:

- source compile checks;
- all **98 unit and SQLite integration tests**;
- the four-disposable-PostgreSQL-16-shard writer integration;
- explicit assertions for journal-only full-profile eligibility, versioned 5-to-10 cursor migration, Enrich/Sweep per-player reports, webhook HTTP-status/message-ID confirmation, and cursor-refinement tests;
- live Bloxd SP-token derivation and mint validation;
- Altare reader/migration checks, workflow YAML/controller checks, and scheduled-runner secret-structure checks without production database connections;
- production gateway health across all four shards and login page HTTP 200.

The merged-main source job also passed on SHA `a0ba3f0b3c48e183a3120e53a217d9db308441c2` with 37 tests. This validates the current private runner code, but it does not create storage capacity or authorize a production retry. The full refresh remains paused at the free-tier Neon size ceiling.
