#!/usr/bin/env python3
"""Fail-closed classification for successful Enrich runs gated off by CUTOVER."""
from __future__ import annotations

import argparse
import re
from typing import Any


def is_disabled_gate_only_run(jobs: list[dict[str, Any]], cutover_enabled: Any) -> bool:
    """Recognize only the exact successful no-writer shape produced by CUTOVER=false."""
    if cutover_enabled is not False:
        return False

    allowed_names = {"cutover-gate", "prepare", "drip", "notify-controller"}
    if any(job.get("name") not in allowed_names for job in jobs):
        return False

    by_name: dict[str, list[dict[str, Any]]] = {}
    for job in jobs:
        by_name.setdefault(str(job.get("name", "")), []).append(job)

    return (
        len(jobs) == 4
        and len(by_name.get("cutover-gate", [])) == 1
        and by_name["cutover-gate"][0].get("conclusion") == "success"
        and len(by_name.get("prepare", [])) == 1
        and by_name["prepare"][0].get("conclusion") == "skipped"
        and len(by_name.get("drip", [])) == 1
        and by_name["drip"][0].get("conclusion") == "skipped"
        and len(by_name.get("notify-controller", [])) == 1
        and by_name["notify-controller"][0].get("conclusion") == "skipped"
    )


def self_test() -> None:
    good = [
        {"name": "cutover-gate", "conclusion": "success"},
        {"name": "prepare", "conclusion": "skipped"},
        {"name": "drip", "conclusion": "skipped"},
        {"name": "notify-controller", "conclusion": "skipped"},
    ]
    assert is_disabled_gate_only_run(good, False)
    assert not is_disabled_gate_only_run(good, True)
    assert not is_disabled_gate_only_run(
        [{**job, "conclusion": "failure"} if job["name"] == "cutover-gate" else job
         for job in good],
        False,
    )
    assert not is_disabled_gate_only_run(
        [{**job, "conclusion": "success"} if job["name"] == "drip" else job
         for job in good],
        False,
    )
    assert not is_disabled_gate_only_run(good[:-1], False)
    assert not is_disabled_gate_only_run(good + [{"name": "unexpected", "conclusion": "skipped"}], False)
    assert not is_disabled_gate_only_run([], False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if not args.self_test:
        parser.error("--self-test is required")
    self_test()
    print("disabled Enrich cutover gate tests passed")
