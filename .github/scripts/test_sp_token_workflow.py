#!/usr/bin/env python3
"""Guard the production SP-token preflight and shared writer lock settings."""
from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WRITER_WORKFLOWS = (
    ".github/workflows/census.yml",
    ".github/workflows/enrich.yml",
    ".github/workflows/sweep.yml",
)


def load(path: str) -> dict:
    value = yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise AssertionError(f"{path}: workflow root is not a mapping")
    return value


def step_named(workflow: dict, name: str, path: str) -> dict:
    matches = [
        step
        for job in workflow.get("jobs", {}).values()
        for step in job.get("steps", [])
        if step.get("name") == name
    ]
    if len(matches) != 1:
        raise AssertionError(f"{path}: expected exactly one {name!r} step, got {len(matches)}")
    return matches[0]


def main() -> None:
    for path in WRITER_WORKFLOWS:
        workflow = load(path)
        concurrency = workflow.get("concurrency", {})
        assert concurrency.get("group") == "player-search-writers", (
            f"{path}: writer concurrency group changed"
        )
        assert concurrency.get("cancel-in-progress") is False, (
            f"{path}: writer cancellation must remain disabled"
        )

    expectations = (
        (
            ".github/workflows/enrich.yml",
            "Drip refresh partition ${{ matrix.shard }}/10",
            "drip",
        ),
        (
            ".github/workflows/sweep.yml",
            "Run shard",
            "sweep",
        ),
    )
    for path, app_step_name, label in expectations:
        workflow = load(path)
        token_step = step_named(workflow, "Resolve and verify a fresh Bloxd SP token", path)
        run = token_step.get("run", "")
        assert "python -m pip install --quiet playwright" in run, (
            f"{path}: Playwright must be installed before capture"
        )
        assert "fetch_sp_token.py --browser-only" in run, (
            f"{path}: production must use the current browser request capture"
        )
        assert "mint validation" in run or "verify" in run.lower(), (
            f"{path}: token must be described as verified"
        )
        assert "continue-on-error" not in token_step, (
            f"{path}: token failure must stop this worker"
        )
        assert "BLOXD_3PSIDMCSP=" in run and "::add-mask::" in run, (
            f"{path}: token must be masked before being written to GITHUB_ENV"
        )

        app_step = step_named(workflow, app_step_name, path)
        env = app_step.get("env", {})
        assert env.get("BLOXD_REQUIRE_FRESH_SP") == "1", (
            f"{path}: app import must reject a missing/stale token"
        )

    source_validation = ROOT / ".github/workflows/source-pr-validation.yml"
    source_text = source_validation.read_text(encoding="utf-8")
    assert "Verify each target connection with read-only SELECT" not in source_text, (
        "source PR validation must not connect to production Neon"
    )
    assert "psycopg.connect(" not in source_text, (
        "source PR validation must not open production database connections"
    )
    print("fresh-SP token guards, shared writer locks, and no-production-Neon validation rule passed")


if __name__ == "__main__":
    main()
