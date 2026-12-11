#!/usr/bin/env python3
"""Additive, resumable 4-to-8 Neon shard migration.

This tool never deletes, truncates, or updates source rows. It only inserts
source records into fresh target projects, and verification is read-only.
"""
from __future__ import annotations

import argparse
import heapq
import json
import os
import sys
import uuid
from itertools import zip_longest
from typing import Any, Iterable, Iterator, Sequence

import psycopg
from psycopg import sql
from psycopg.types.json import Json

BATCH_SIZE = 5000
SAFE_TARGET_LIMIT = 900 * 1024 * 1024
TABLES = ("players", "player_snapshots", "meta", "player_fetch_attempts")
MIGRATION_LOCK = (20261211, 804)


def load_config() -> dict[str, Any]:
    raw = os.environ.get("PS_SHARD_MIGRATION_CONFIG_JSON", "")
    if not raw:
        raise SystemExit("migration config was not provided by the protected config bridge")
    try:
        config = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SystemExit("migration config is invalid JSON") from exc
    required = {
        "sourceDatabaseUrls", "targetDatabaseUrls", "targetProjectIds",
        "targetBucketMap", "groups",
    }
    if not isinstance(config, dict) or not required.issubset(config):
        raise SystemExit("migration config is missing required keys")
    if set(config["sourceDatabaseUrls"]) != {f"shard-{i:02d}" for i in range(1, 5)}:
        raise SystemExit("migration config must contain four source shards")
    keys = {f"shard-{i:02d}" for i in range(1, 9)}
    if set(config["targetDatabaseUrls"]) != keys or set(config["targetProjectIds"]) != keys:
        raise SystemExit("migration config must contain eight unique target shards")
    if len(set(config["targetProjectIds"].values())) != 8:
        raise SystemExit("target Neon project IDs are not unique")
    if len(config["targetBucketMap"]) != 64 or set(config["targetBucketMap"]) != keys:
        raise SystemExit("target bucket map must cover all 64 buckets across eight targets")
    if len(config["groups"]) != 4:
        raise SystemExit("migration config must contain exactly four source groups")
    seen: list[int] = []
    for group in config["groups"]:
        if group.get("source") not in config["sourceDatabaseUrls"]:
            raise SystemExit("migration group references an unknown source")
        if len(group.get("targets", [])) != 2:
            raise SystemExit("each old shard must split into exactly two destinations")
        for target in group["targets"]:
            if target.get("key") not in keys or not target.get("buckets"):
                raise SystemExit("migration group references an invalid target bucket set")
            seen.extend(int(value) for value in target["buckets"])
    if sorted(seen) != list(range(64)):
        raise SystemExit("migration bucket sets must cover every virtual bucket exactly once")
    return config


def connect(url: str) -> psycopg.Connection:
    return psycopg.connect(url, application_name="bloxd-player-search-neon-rebalance")


def query_one(conn: psycopg.Connection, statement: str, params: tuple = ()) -> tuple:
    with conn.cursor() as cur:
        cur.execute(statement, params)
        row = cur.fetchone()
    if row is None:
        raise RuntimeError("expected a database result row")
    return row


def columns(conn: psycopg.Connection, table: str) -> list[str]:
    rows = query_all(
        conn,
        """SELECT column_name
           FROM information_schema.columns
           WHERE table_schema = 'public' AND table_name = %s
           ORDER BY ordinal_position""",
        (table,),
    )
    return [str(row[0]) for row in rows]


def query_all(conn: psycopg.Connection, statement: str, params: tuple = ()) -> list[tuple]:
    with conn.cursor() as cur:
        cur.execute(statement, params)
        return cur.fetchall()


def table_count(conn: psycopg.Connection, table: str) -> int:
    value = query_one(
        conn,
        sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier("public", table)).as_string(conn),
    )[0]
    return int(value)


def table_size(conn: psycopg.Connection) -> int:
    return int(query_one(conn, "SELECT pg_database_size(current_database())")[0])


def table_columns(conn: psycopg.Connection, table: str, expected: list[str] | None = None) -> list[str]:
    found = columns(conn, table)
    if not found:
        raise RuntimeError(f"target/source public.{table} is missing; schema initialization failed")
    if expected is not None and found != expected:
        raise RuntimeError(f"public.{table} column layout differs between source and target")
    return found


def bucket_select(table: str, cols: Sequence[str], bucket_column: str, buckets: list[int]) -> sql.Composed:
    if table == "player_snapshots":
        ordering = sql.SQL(" ORDER BY player_id, id")
    else:
        ordering = sql.SQL(" ORDER BY id")
    return sql.SQL("SELECT {} FROM {} WHERE mod({}, 64) = ANY(%s)").format(
        sql.SQL(", ").join(sql.Identifier(name) for name in cols),
        sql.Identifier("public", table),
        sql.Identifier(bucket_column),
    ) + ordering


def stream_rows(
    conn: psycopg.Connection,
    statement: sql.Composed | sql.SQL,
    params: tuple = (),
    *,
    batch_size: int = BATCH_SIZE,
) -> Iterator[tuple]:
    cursor_name = "ps_rebalance_" + uuid.uuid4().hex[:16]
    with conn.cursor(name=cursor_name) as cur:
        cur.itersize = batch_size
        cur.execute(statement, params)
        while True:
            batch = cur.fetchmany(batch_size)
            if not batch:
                break
            yield from batch


def adapt_insert_row(row: tuple) -> tuple:
    """Wrap Python JSON values explicitly for psycopg 3's PostgreSQL JSON adapter."""
    return tuple(Json(value) if isinstance(value, (dict, list)) else value for value in row)


def execute_insert_batch(cursor, statement, rows: list[tuple]) -> None:
    cursor.executemany(statement, [adapt_insert_row(row) for row in rows])


def insert_query(table: str, cols: Sequence[str]) -> sql.Composed:
    placeholders = sql.SQL(", ").join(sql.Placeholder() for _ in cols)
    return sql.SQL("INSERT INTO {} ({}) VALUES ({}) ON CONFLICT DO NOTHING").format(
        sql.Identifier("public", table),
        sql.SQL(", ").join(sql.Identifier(name) for name in cols),
        placeholders,
    )


def copy_table_subset(
    source: psycopg.Connection,
    target: psycopg.Connection,
    table: str,
    cols: list[str],
    bucket_column: str,
    buckets: list[int],
) -> int:
    statement = bucket_select(table, cols, bucket_column, buckets)
    insert = insert_query(table, cols)
    copied = 0
    try:
        with target.cursor() as target_cursor:
            batch: list[tuple] = []
            for row in stream_rows(source, statement, (buckets,)):
                batch.append(row)
                if len(batch) >= BATCH_SIZE:
                    execute_insert_batch(target_cursor, insert, batch)
                    target.commit()
                    copied += len(batch)
                    batch.clear()
                    if copied % 50_000 == 0:
                        print(f"{table}: copied {copied:,} rows into destination.", flush=True)
            if batch:
                execute_insert_batch(target_cursor, insert, batch)
                target.commit()
                copied += len(batch)
                print(f"{table}: copied {copied:,} rows into destination.", flush=True)
    except Exception:
        source.rollback()
        raise
    else:
        source.commit()
    return copied


def copy_all_meta(source: psycopg.Connection, target: psycopg.Connection, cols: list[str]) -> int:
    select = sql.SQL("SELECT {} FROM public.meta ORDER BY key").format(
        sql.SQL(", ").join(sql.Identifier(name) for name in cols)
    )
    insert = insert_query("meta", cols)
    copied = 0
    try:
        with target.cursor() as target_cursor:
            batch: list[tuple] = []
            for row in stream_rows(source, select):
                batch.append(row)
                if len(batch) >= BATCH_SIZE:
                    execute_insert_batch(target_cursor, insert, batch)
                    target.commit()
                    copied += len(batch)
                    batch.clear()
            if batch:
                execute_insert_batch(target_cursor, insert, batch)
                target.commit()
                copied += len(batch)
    except Exception:
        source.rollback()
        raise
    else:
        source.commit()
    return copied




def copy_attempts(
    config: dict[str, Any],
    cols: list[str],
    *,
    existing_attempt_rows: dict[str, int],
    expected_attempt_rows: dict[str, int],
) -> dict[str, int]:
    """Re-route journals source-by-source and skip already complete targets."""
    route_keys = sorted(key for key in config["targetDatabaseUrls"] if key != "shard-01")
    if len(route_keys) != 7:
        raise RuntimeError("fetch-attempt journal must retain the seven non-control target route")
    insert = insert_query("player_fetch_attempts", cols)
    totals = {key: 0 for key in route_keys}
    complete_targets = {
        key for key in route_keys
        if int(existing_attempt_rows.get(key, 0)) == int(expected_attempt_rows.get(key, -1))
    }

    for source_key in ("shard-02", "shard-03", "shard-04"):
        source = connect(config["sourceDatabaseUrls"][source_key])
        targets: dict[str, psycopg.Connection] = {}
        buffers: dict[str, list[tuple]] = {key: [] for key in route_keys}
        try:
            for target_key in route_keys:
                if target_key not in complete_targets:
                    targets[target_key] = connect(config["targetDatabaseUrls"][target_key])
            select = sql.SQL("SELECT {} FROM public.player_fetch_attempts ORDER BY player_id").format(
                sql.SQL(", ").join(sql.Identifier(name) for name in cols)
            )
            processed = 0
            for row in stream_rows(source, select):
                processed += 1
                target_key = route_keys[int(row[0]) % len(route_keys)]
                if processed % 50_000 == 0:
                    print(f"{source_key}: scanned {processed:,} journal rows.", flush=True)
                if target_key in complete_targets:
                    continue
                batch = buffers[target_key]
                batch.append(row)
                if len(batch) >= BATCH_SIZE:
                    with targets[target_key].cursor() as cur:
                        execute_insert_batch(cur, insert, batch)
                    targets[target_key].commit()
                    totals[target_key] += len(batch)
                    buffers[target_key] = []

            for target_key, batch in buffers.items():
                if batch:
                    with targets[target_key].cursor() as cur:
                        execute_insert_batch(cur, insert, batch)
                    targets[target_key].commit()
                    totals[target_key] += len(batch)
            source.commit()
            print(f"Copied legacy journal source {source_key}.", flush=True)
        except Exception:
            source.rollback()
            for target in targets.values():
                if not target.closed:
                    target.rollback()
            raise
        finally:
            source.close()
            for target in targets.values():
                target.close()
    return totals

def source_orphans(conn: psycopg.Connection) -> int:
    return int(query_one(
        conn,
        """SELECT count(*)
           FROM public.player_snapshots s
           LEFT JOIN public.players p ON p.id = s.player_id
           WHERE p.id IS NULL""",
    )[0])


def compare_subset_rows(
    expected: Iterable[tuple],
    actual: Iterable[tuple],
    key_indices: tuple[int, ...],
    label: str,
) -> int:
    """Verify every existing destination row exactly matches its source row.

    The destination may contain a valid partial copy. Missing rows are allowed
    here because the subsequent ON CONFLICT DO NOTHING pass fills them; extra,
    misplaced, or changed rows always fail closed.
    """
    expected_iter = iter(expected)
    expected_row = next(expected_iter, None)
    checked = 0

    def row_key(row: tuple) -> tuple:
        return tuple(row[index] for index in key_indices)

    for actual_row in actual:
        actual_key = row_key(actual_row)
        while expected_row is not None and row_key(expected_row) < actual_key:
            expected_row = next(expected_iter, None)
        if expected_row is None or row_key(expected_row) != actual_key:
            raise RuntimeError(f"destination has an unknown row in {label}")
        if tuple(expected_row) != tuple(actual_row):
            raise RuntimeError(f"destination row differs from source in {label}")
        checked += 1
        expected_row = next(expected_iter, None)
    return checked


def audit(config: dict[str, Any], sources: dict[str, psycopg.Connection],
          targets: dict[str, psycopg.Connection]) -> dict[str, Any]:
    report: dict[str, Any] = {"source": {}, "target": {}, "orphan_snapshots": 0,
                             "attempt_source_rows": 0, "attempt_duplicate_ids": 0}
    expected_cols: dict[str, list[str]] = {}
    for table in TABLES:
        for source_key, source in sources.items():
            if table == "player_fetch_attempts" and source_key == "shard-01":
                continue
            source_cols = table_columns(source, table)
            expected_cols.setdefault(table, source_cols)
            if source_cols != expected_cols[table]:
                raise RuntimeError(f"source public.{table} schemas differ across source projects")
        for target_key, target in targets.items():
            if table == "player_fetch_attempts" and target_key == "shard-01":
                # The control shard intentionally has no per-player journal table.
                continue
            table_columns(target, table, expected_cols[table])

    for source_key, source in sources.items():
        row = {
            "players": table_count(source, "players"),
            "player_snapshots": table_count(source, "player_snapshots"),
            "meta": table_count(source, "meta"),
            "player_fetch_attempts": 0 if source_key == "shard-01" else table_count(source, "player_fetch_attempts"),
            "database_bytes": table_size(source),
            "orphan_snapshots": source_orphans(source),
        }
        report["source"][source_key] = row
        report["orphan_snapshots"] += row["orphan_snapshots"]
        report["attempt_source_rows"] += row["player_fetch_attempts"]
        source.commit()
        if source_key != "shard-01" and row["meta"] != 0:
            raise RuntimeError("unexpected non-control meta rows exist; refusing to omit them")

    for target_key, target in targets.items():
        row = {
            "players": table_count(target, "players"),
            "player_snapshots": table_count(target, "player_snapshots"),
            "meta": table_count(target, "meta"),
            "player_fetch_attempts": 0 if target_key == "shard-01" else table_count(target, "player_fetch_attempts"),
            "database_bytes": table_size(target),
        }
        report["target"][target_key] = row
        target.commit()

    source_bucket_totals = {
        f"shard-{i:02d}": {
            "players": 0,
            "player_snapshots": 0,
        }
        for i in range(1, 5)
    }
    for group in config["groups"]:
        source_key = group["source"]
        source = sources[source_key]
        for target_group in group["targets"]:
            target_key = target_group["key"]
            buckets = [int(value) for value in target_group["buckets"]]
            for table, col in (("players", "id"), ("player_snapshots", "player_id")):
                bucket_rows = int(query_one(
                    source,
                    sql.SQL("SELECT count(*) FROM {} WHERE mod({},64) = ANY(%s)").format(
                        sql.Identifier("public", table), sql.Identifier(col)
                    ).as_string(source),
                    (buckets,),
                )[0])
                source_bucket_totals[source_key][table] += bucket_rows
                report.setdefault("bucket_rows", {}).setdefault(target_key, {})[table] = bucket_rows
                source.commit()

    for source_key, totals in source_bucket_totals.items():
        source_row = report["source"][source_key]
        if totals["players"] != source_row["players"]:
            raise RuntimeError(f"source {source_key} contains players outside its declared 16-bucket range")
        if totals["player_snapshots"] != source_row["player_snapshots"]:
            raise RuntimeError(f"source {source_key} contains snapshots outside its declared 16-bucket range")

    # Calculate each exact expected modulo-seven destination count.
    # Retry logic can then skip data subsets that the audit has already proven
    # complete and value-identical.
    route_keys = sorted(key for key in targets if key != "shard-01")
    expected_attempt_rows: dict[str, int] = {key: 0 for key in route_keys}
    for index, target_key in enumerate(route_keys):
        for source_key in ("shard-02", "shard-03", "shard-04"):
            expected_attempt_rows[target_key] += int(query_one(
                sources[source_key],
                "SELECT count(*) FROM public.player_fetch_attempts WHERE mod(player_id, %s) = %s",
                (len(route_keys), index),
            )[0])
            sources[source_key].commit()
    report["expected_attempt_rows"] = expected_attempt_rows

    # The three source journals were independently routed by modulo-3.
    # Prove that no player journal key exists in more than one source before
    # changing to the seven-destination route.
    attempt_cols = columns(sources["shard-02"], "player_fetch_attempts")
    attempt_iters = []
    for source_key in ("shard-02", "shard-03", "shard-04"):
        stmt = sql.SQL("SELECT player_id FROM public.player_fetch_attempts ORDER BY player_id")
        attempt_iters.append(stream_rows(sources[source_key], stmt))
    merged = heapq.merge(*attempt_iters, key=lambda row: int(row[0]))
    previous_id = None
    duplicate_count = 0
    for row in merged:
        player_id = int(row[0])
        if player_id == previous_id:
            duplicate_count += 1
        previous_id = player_id
    report["attempt_duplicate_ids"] = duplicate_count
    for connection in sources.values():
        connection.commit()

    if report["orphan_snapshots"] != 0:
        raise RuntimeError("source database contains orphan snapshots")
    if report["attempt_source_rows"] == 0:
        raise RuntimeError("fetch-attempt journal unexpectedly empty")
    if report["attempt_duplicate_ids"] != 0:
        raise RuntimeError("duplicate attempt IDs exist across source projects")
    # Validate any previously copied rows rather than rejecting non-empty
    # targets. This makes a timeout-safe retry additive while still refusing
    # to proceed if a target contains data that is not byte/value-identical
    # to the corresponding original rows.
    existing_verified: dict[str, dict[str, int]] = {}
    for group in config["groups"]:
        source_key = group["source"]
        source = sources[source_key]
        for target_group in group["targets"]:
            target_key = target_group["key"]
            target = targets[target_key]
            buckets = [int(value) for value in target_group["buckets"]]
            existing_verified.setdefault(target_key, {})
            for table, bucket_col in (("players", "id"), ("player_snapshots", "player_id")):
                target_count = report["target"][target_key][table]
                if target_count:
                    cols = expected_cols[table]
                    stmt = bucket_select(table, cols, bucket_col, buckets)
                    key_indices = (
                        (cols.index("player_id"), cols.index("id"))
                        if table == "player_snapshots"
                        else (cols.index("id"),)
                    )
                    matched = compare_subset_rows(
                        stream_rows(source, stmt, (buckets,)),
                        stream_rows(target, stmt, (buckets,)),
                        key_indices,
                        f"{target_key}/{table}",
                    )
                else:
                    matched = 0
                if matched != target_count:
                    raise RuntimeError(
                        f"target {target_key}/{table} contains rows outside its verified source subset"
                    )
                existing_verified[target_key][table] = matched
                source.commit()
                target.commit()

            if report["target"][target_key]["database_bytes"] >= SAFE_TARGET_LIMIT:
                raise RuntimeError(f"target {target_key} is at or above the 900 MiB safety ceiling")

    meta_source = sources["shard-01"]
    meta_cols = expected_cols["meta"]
    meta_stmt = sql.SQL("SELECT {} FROM public.meta ORDER BY key").format(
        sql.SQL(", ").join(sql.Identifier(name) for name in meta_cols)
    )
    control_target = targets["shard-01"]
    control_meta_count = report["target"]["shard-01"]["meta"]
    if control_meta_count:
        verified_meta = compare_subset_rows(
            stream_rows(meta_source, meta_stmt),
            stream_rows(control_target, meta_stmt),
            (meta_cols.index("key"),),
            "shard-01/meta",
        )
    else:
        verified_meta = 0
    if verified_meta != control_meta_count:
        raise RuntimeError("control metadata contains rows outside the verified source subset")
    existing_verified["shard-01"]["meta"] = verified_meta
    meta_source.commit()
    control_target.commit()
    for key in targets:
        if key != "shard-01" and report["target"][key]["meta"] != 0:
            raise RuntimeError(f"unexpected control metadata exists on {key}")

    # The legacy attempt tables are merged by ID and routed with the new
    # seven-shard modulo. Check any prior destination rows for exact value
    # parity before allowing an idempotent retry.
    route_keys = sorted(key for key in targets if key != "shard-01")
    attempt_cols = expected_cols["player_fetch_attempts"]
    attempt_key_index = (attempt_cols.index("player_id"),)
    for index, target_key in enumerate(route_keys):
        target = targets[target_key]
        target_count = report["target"][target_key]["player_fetch_attempts"]
        if target_count:
            expected_iters = []
            for source_key in ("shard-02", "shard-03", "shard-04"):
                statement = sql.SQL(
                    "SELECT {} FROM public.player_fetch_attempts "
                    "WHERE mod(player_id, %s) = %s ORDER BY player_id"
                ).format(sql.SQL(", ").join(sql.Identifier(name) for name in attempt_cols))
                expected_iters.append(stream_rows(
                    sources[source_key], statement, (len(route_keys), index)
                ))
            expected = heapq.merge(*expected_iters, key=lambda row: int(row[0]))
            actual_stmt = ordered_query(
                "player_fetch_attempts", attempt_cols, "player_id"
            )
            matched = compare_subset_rows(
                expected, stream_rows(target, actual_stmt),
                attempt_key_index, f"{target_key}/player_fetch_attempts",
            )
        else:
            matched = 0
        if matched != target_count:
            raise RuntimeError(
                f"target {target_key}/player_fetch_attempts contains rows outside its verified source subset"
            )
        existing_verified.setdefault(target_key, {})["player_fetch_attempts"] = matched
        for source_key in ("shard-02", "shard-03", "shard-04"):
            sources[source_key].commit()
        target.commit()

    report["existing_target_rows_verified"] = existing_verified
    for connection in (*sources.values(), *targets.values()):
        connection.commit()

    report["ready_for_additive_copy"] = True
    return report


def compare_streams(expected: Iterable[tuple], actual: Iterable[tuple], label: str) -> int:
    checked = 0
    for expected_row, actual_row in zip_longest(expected, actual):
        if expected_row is None or actual_row is None or expected_row != actual_row:
            raise RuntimeError(f"exact row verification failed for {label} after {checked} rows")
        checked += 1
    return checked


def ordered_query(table: str, cols: Sequence[str], order_column: str) -> sql.Composed:
    return sql.SQL("SELECT {} FROM {} ORDER BY {}").format(
        sql.SQL(", ").join(sql.Identifier(name) for name in cols),
        sql.Identifier("public", table),
        sql.Identifier(order_column),
    )



def verify(config: dict[str, Any]) -> dict[str, int]:
    """Verify exact contents with fresh connections for each table/shard."""
    verified: dict[str, int] = {}
    table_cols: dict[str, list[str]] = {}

    for table in TABLES:
        source_key = "shard-02" if table == "player_fetch_attempts" else "shard-01"
        source = connect(config["sourceDatabaseUrls"][source_key])
        try:
            table_cols[table] = table_columns(source, table)
        finally:
            source.close()
        for target_key, url in config["targetDatabaseUrls"].items():
            if table == "player_fetch_attempts" and target_key == "shard-01":
                continue
            target = connect(url)
            try:
                table_columns(target, table, table_cols[table])
            finally:
                target.close()

    for group in config["groups"]:
        source_key = group["source"]
        for target_group in group["targets"]:
            target_key = target_group["key"]
            buckets = [int(value) for value in target_group["buckets"]]
            label = f"{source_key}->{target_key}"
            for table, bucket_col in (("players", "id"), ("player_snapshots", "player_id")):
                source = connect(config["sourceDatabaseUrls"][source_key])
                target = connect(config["targetDatabaseUrls"][target_key])
                try:
                    statement = bucket_select(table, table_cols[table], bucket_col, buckets)
                    count = compare_streams(
                        stream_rows(source, statement, (buckets,)),
                        stream_rows(target, statement, (buckets,)),
                        f"{label}/{table}",
                    )
                    verified[f"{target_key}/{table}"] = count
                    print(f"Verified {target_key}/{table}: {count:,} exact rows.", flush=True)
                finally:
                    source.close()
                    target.close()

    meta_source = connect(config["sourceDatabaseUrls"]["shard-01"])
    meta_target = connect(config["targetDatabaseUrls"]["shard-01"])
    try:
        meta_cols = table_cols["meta"]
        meta_stmt = sql.SQL("SELECT {} FROM public.meta ORDER BY key").format(
            sql.SQL(", ").join(sql.Identifier(name) for name in meta_cols)
        )
        verified["shard-01/meta"] = compare_streams(
            stream_rows(meta_source, meta_stmt),
            stream_rows(meta_target, meta_stmt),
            "shard-01/meta",
        )
        print(f"Verified shard-01/meta: {verified['shard-01/meta']:,} exact rows.", flush=True)
    finally:
        meta_source.close()
        meta_target.close()

    route_keys = sorted(key for key in config["targetDatabaseUrls"] if key != "shard-01")
    attempt_cols = table_cols["player_fetch_attempts"]
    for index, target_key in enumerate(route_keys):
        attempt_sources: dict[str, psycopg.Connection] = {}
        target = connect(config["targetDatabaseUrls"][target_key])
        try:
            expected_iters = []
            for source_key in ("shard-02", "shard-03", "shard-04"):
                source = connect(config["sourceDatabaseUrls"][source_key])
                attempt_sources[source_key] = source
                statement = sql.SQL(
                    "SELECT {} FROM public.player_fetch_attempts "
                    "WHERE mod(player_id, %s) = %s ORDER BY player_id"
                ).format(sql.SQL(", ").join(sql.Identifier(name) for name in attempt_cols))
                expected_iters.append(stream_rows(source, statement, (len(route_keys), index)))
            expected = heapq.merge(*expected_iters, key=lambda row: int(row[0]))
            actual_stmt = ordered_query("player_fetch_attempts", attempt_cols, "player_id")
            count = compare_streams(
                expected, stream_rows(target, actual_stmt),
                f"{target_key}/player_fetch_attempts",
            )
            verified[f"{target_key}/player_fetch_attempts"] = count
            print(f"Verified {target_key}/player_fetch_attempts: {count:,} exact rows.", flush=True)
        finally:
            for source in attempt_sources.values():
                source.close()
            target.close()

    for target_key, url in config["targetDatabaseUrls"].items():
        target = connect(url)
        try:
            orphan = int(query_one(
                target,
                """SELECT count(*) FROM public.player_snapshots s
                   LEFT JOIN public.players p ON p.id=s.player_id WHERE p.id IS NULL""",
            )[0])
            if orphan:
                raise RuntimeError(f"destination {target_key} contains orphan snapshots")
            size = table_size(target)
            if size >= SAFE_TARGET_LIMIT:
                raise RuntimeError(f"destination {target_key} reached the 900 MiB safety ceiling")
        finally:
            target.close()

    return verified


def copy(
    config: dict[str, Any],
    preflight: dict[str, Any],
) -> dict[str, Any]:
    """Copy only missing subsets; exact-complete subsets are skipped."""
    report: dict[str, Any] = {
        "player_rows_inserted": 0,
        "snapshot_rows_inserted": 0,
        "meta_rows_inserted": 0,
        "attempt_rows_inserted": {},
        "skipped_complete_targets": [],
    }
    existing = preflight["existing_target_rows_verified"]
    expected_buckets = preflight["bucket_rows"]

    for group in config["groups"]:
        source_key = group["source"]
        for target_group in group["targets"]:
            target_key = target_group["key"]
            buckets = [int(value) for value in target_group["buckets"]]
            for table, column in (("players", "id"), ("player_snapshots", "player_id")):
                expected_rows = int(expected_buckets[target_key][table])
                verified_rows = int(existing.get(target_key, {}).get(table, 0))
                if verified_rows == expected_rows:
                    report["skipped_complete_targets"].append(f"{target_key}/{table}")
                    continue

                source = connect(config["sourceDatabaseUrls"][source_key])
                target = connect(config["targetDatabaseUrls"][target_key])
                try:
                    table_cols = table_columns(source, table)
                    inserted = copy_table_subset(
                        source, target, table, table_cols, column, buckets
                    )
                    if table == "players":
                        report["player_rows_inserted"] += inserted
                    else:
                        report["snapshot_rows_inserted"] += inserted
                finally:
                    source.close()
                    target.close()
            print(f"Checked/copied bucket group into {target_key}.", flush=True)

    meta_expected = int(preflight["source"]["shard-01"]["meta"])
    meta_verified = int(existing.get("shard-01", {}).get("meta", 0))
    if meta_verified == meta_expected:
        report["skipped_complete_targets"].append("shard-01/meta")
    else:
        source = connect(config["sourceDatabaseUrls"]["shard-01"])
        target = connect(config["targetDatabaseUrls"]["shard-01"])
        try:
            report["meta_rows_inserted"] = copy_all_meta(
                source, target, table_columns(source, "meta")
            )
        finally:
            source.close()
            target.close()

    attempt_source = connect(config["sourceDatabaseUrls"]["shard-02"])
    try:
        attempt_cols = table_columns(attempt_source, "player_fetch_attempts")
    finally:
        attempt_source.close()

    existing_attempts = {
        key: int(existing.get(key, {}).get("player_fetch_attempts", 0))
        for key in preflight["expected_attempt_rows"]
    }
    expected_attempts = {
        key: int(value) for key, value in preflight["expected_attempt_rows"].items()
    }
    report["attempt_rows_inserted"] = copy_attempts(
        config, attempt_cols,
        existing_attempt_rows=existing_attempts,
        expected_attempt_rows=expected_attempts,
    )
    report["skipped_complete_targets"].extend(
        f"{key}/player_fetch_attempts"
        for key, expected_rows in expected_attempts.items()
        if existing_attempts[key] == expected_rows
    )
    return report

def sync_sequences(config: dict[str, Any]) -> None:
    """Advance generated-ID sequences after the additive row copy."""
    for target_key, url in config["targetDatabaseUrls"].items():
        target = connect(url)
        try:
            for table in ("players", "player_snapshots"):
                seq_name = query_one(
                    target,
                    "SELECT pg_get_serial_sequence(%s, 'id')",
                    (f"public.{table}",),
                )[0]
                if seq_name:
                    with target.cursor() as cur:
                        cur.execute(
                            sql.SQL(
                                "SELECT setval(%s::regclass, COALESCE(MAX(id), 1), MAX(id) IS NOT NULL) FROM {}"
                            ).format(sql.Identifier("public", table)),
                            (seq_name,),
                        )
                    target.commit()
            target.commit()
        finally:
            target.close()

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("audit", "copy", "verify"))
    args = parser.parse_args()
    config = load_config()
    source_urls = config["sourceDatabaseUrls"]
    target_urls = config["targetDatabaseUrls"]

    source_connections: dict[str, psycopg.Connection] = {}
    target_connections: dict[str, psycopg.Connection] = {}
    try:
        for key, value in source_urls.items():
            source_connections[key] = connect(value)
        for key, value in target_urls.items():
            target_connections[key] = connect(value)

        # Confirm the credentials are the intended restricted app roles and
        # the target project identities are unique before touching any rows.
        for key, conn in source_connections.items():
            role = str(query_one(conn, "SELECT current_user")[0])
            if role != "player_search_app":
                raise RuntimeError(f"source {key} did not authenticate as player_search_app")
        for key, conn in target_connections.items():
            role = str(query_one(conn, "SELECT current_user")[0])
            if role != "player_search_app":
                raise RuntimeError(f"target {key} did not authenticate as player_search_app")

        if args.operation == "audit":
            print(json.dumps(audit(config, source_connections, target_connections), indent=2))
            return 0
        if args.operation == "copy":
            # Preflight again in the same isolated run before any additive write.
            preflight = audit(config, source_connections, target_connections)
            print(json.dumps({"preflight": preflight}, indent=2), flush=True)
            # Close the preflight connections before the long data copy.
            for connection in source_connections.values():
                connection.close()
            for connection in target_connections.values():
                connection.close()
            source_connections.clear()
            target_connections.clear()
            copied = copy(config, preflight)
            print(json.dumps({"copy": copied}, indent=2), flush=True)
            sync_sequences(config)
            checked = verify(config)
            print(json.dumps({
                "exact_verification": checked,
                "source_rows_retained": True,
                "source_connections_read_only": True,
                "target_deletions": 0,
            }, indent=2))
            return 0
        for connection in source_connections.values():
            connection.close()
        for connection in target_connections.values():
            connection.close()
        source_connections.clear()
        target_connections.clear()
        checked = verify(config)
        print(json.dumps({
            "exact_verification": checked,
            "source_rows_retained": True,
            "target_deletions": 0,
        }, indent=2))
        return 0
    finally:
        for conn in target_connections.values():
            conn.close()
        for conn in source_connections.values():
            conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
