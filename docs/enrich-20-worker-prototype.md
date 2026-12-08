# Ten-to-twenty enrichment cursor prototype

Status: **isolated prototype; not production-authorized**.

This branch tests a possible second modulo refinement without changing the live ten-worker chain.

## Proposed mapping

The current production namespace is `census_enrich_cursor_v2_0..9`. The prototype target namespace is `census_enrich_cursor_v3_0..19`.

For each target worker `i`:

- It inherits source cursor `census_enrich_cursor_v2_(i % 10)`.
- Its data query uses `id % 20 == i`.
- Its sibling worker `i + 10` uses the same source cursor but a disjoint modulo-20 partition.
- The pair `i` and `i + 10` therefore covers the old modulo-10 partition without gaps or duplicate IDs after the same next-unprocessed cursor.

The private runner helper for this mapping has already been validated in public candidate validation Run #138 at source SHA `8b554efb1500280dbab71d0f1779306e689e537b`: compileall, 77 unit/SQLite tests (including four 10-to-20 cursor tests), and four disposable PostgreSQL 16 writer-integration shards. Current private runner head `7160c8f9626d34ae7857e21a065e15d5d4d9f00c` is documentation-only after that validated runtime/test SHA.

## Progress transition

The isolated transition helper validates the existing ten-worker controller state and creates twenty target worker-cycle records by copying each source cycle to children `i` and `i + 10`. It keeps the last completed run ID, previous worker count, previous cursor namespace, old worker summaries, and an explicit source-to-target mapping. Invalid or inconsistent source/target progress fails closed.

Before any future production transition, the disabled controller plan requires:

1. No active or queued Census, Enrich, or Sweep writer.
2. The reserved Census :47 UTC window and 15-minute pre/post arrival grace have elapsed.
3. A read-only Neon cursor-parity check confirms all ten persisted `census_enrich_cursor_v2_0..9` values exactly match the controller's latest ten-worker summaries.
4. Only then may controller progress move to `worker_count=20`, namespace v3, and the next writer be considered.

The parity helper uses a read-only transaction and only selects the expected `meta__ cursor keys. It never updates Neon.

## Request rate and capacity

The prototype retains cap400, inspection limit1000, sleep0.7, and DB batch25. Twenty workers at 0.7 seconds doubles aggregate request rate relative to the current ten workers (20/0.7 versus 10/0.7). This is intentionally recorded as a **2x capacity experiment**, not as WAF approval.

The ten-worker production runs #383–#386 delivered 16,000 profiles and snapshots over 40 workers, mean worker duration348.9 seconds, 0 errors, no observed HTTP420/429, and Discord HTTP200 on 40/40 reports. Four runs cover only one partial observation window; they are not yet two complete Census intervals and do not independently prove that doubling aggregate request rate is safe.

## Safety boundary

- The prototype writer workflow is manual-only, uses a separate concurrency group, and reads `writer_authorized=false`; prepare, Drip, and notify-controller jobs require `writer_authorized == 'true'` and therefore remain skipped.
- The prototype controller is manual-only and its entire runtime job has `if: false`.
- No production cursor, `ENRICH_PROGRESS.json`, Census schedule, Enrich schedule, or live `CUTOVER.json` setting is changed.
- Do not merge or authorize production use based only on static tests. Require at least two completed Census intervals after the current ten-worker cutover, an updated rate-vs-growth assessment, public exact-head validation, and a separately approved monitored canary with all 20 egress sessions, WAF outcomes, Neon contention, cursor parity, journals, snapshots, and 20 Discord HTTP200 deliveries checked.

The production ten-worker workflow remains unchanged.
