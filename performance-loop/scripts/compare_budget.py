#!/usr/bin/env python3
"""Compare a recorded performance baseline with a confirmed contract."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from performance_gate import (
    PerformanceGateError,
    project_path,
    project_root_from_state,
    require_database_profile_context,
    selected_profile_path,
)
from profile_loader import PROFILE_DIR
from validate_contract import ContractError, load_yaml, validate
from record_utils import digest_json
from revision import check_worktree, current_commit, git


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (FileNotFoundError, OSError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot read baseline JSON: {path}") from exc
    if not isinstance(value, dict):
        raise ContractError("baseline root must be an object")
    return value


def measurement_paths(root: Path, contract: dict) -> tuple[Path, Path]:
    result = contract.get("baseline", {}).get("result")
    if not isinstance(result, str) or not result:
        raise ContractError("performance contract must bind a baseline.result path")
    path = project_path(root, result, "baseline result")
    return path, path.with_suffix(".smoke.json")


def preflight(root: Path, state: dict, contract: dict) -> dict | None:
    """Check the small run before an expensive baseline, and again when consuming it."""
    workload = contract["workload"]
    rows = workload["dataset"]["rows"]
    baseline, smoke = measurement_paths(root, contract)
    outputs = [baseline, smoke]
    outputs.extend(project_path(root, q["plan_evidence"], "plan") for q in contract.get("sql", []))
    evidence = [p.relative_to(root).as_posix() for p in outputs if p.suffix.lower() in {".json", ".txt", ".xml", ".yaml"}]
    check_worktree(root, [".ddd/workflow-state.json", *evidence])
    if rows < 1_000_000 and not workload.get("harness_smoke"):
        return None
    if not smoke.is_file():
        raise ContractError(f"run a small harness smoke before the full baseline: {smoke.name}")
    run = load_json(smoke)
    current_commit(root, run.get("commit"), "smoke.commit")
    small = run.get("dataset_rows")
    if type(small) is not int or not 0 < small < rows or small > 1000:
        raise ContractError("smoke.dataset_rows must be 1..1000 and smaller than the contracted dataset")
    if (run.get("contract_digest") != state["performance_contract"]["digest"]
            or run.get("seam") != contract["seam"] or run.get("status") != "passed"):
        raise ContractError("smoke must pass at the contracted seam with the recorded contract digest")
    counts = run.get("scenarios")
    if not isinstance(counts, dict) or any(type(counts.get(s["id"])) is not int or counts[s["id"]] <= 0
                                           for s in workload["scenarios"]):
        raise ContractError("smoke needs successful sample counts for every contracted scenario")
    harness = run.get("harness")
    if not isinstance(harness, str) or not harness.strip():
        raise ContractError("smoke.harness must name the tracked benchmark entrypoint")
    path = project_path(root, harness, "smoke harness")
    if not path.is_file() or not git(root, "ls-files", "--", ":(literal)" + path.relative_to(root).as_posix()):
        raise ContractError("smoke.harness must name the tracked benchmark entrypoint")
    return run


def compare_selected(root: Path, state: dict, contract: dict, profile: dict) -> dict:
    record = state["performance_contract"]
    path, _ = measurement_paths(root, contract)
    value = load_json(path)
    current_commit(root, value.get("commit"), "baseline.commit")
    smoke = preflight(root, state, contract)
    if smoke and value.get("harness") != smoke["harness"]:
        raise ContractError("baseline.harness differs from the passing smoke run")
    result = compare(project_path(root, record["path"], "performance contract"), path,
                     profile_override=profile, contract_override=contract, baseline_override=value)
    result["baseline_digest"] = digest_json(value)
    return result


def compare(
    contract_path: Path,
    baseline_path: Path,
    *,
    profiles_dir: Path = PROFILE_DIR,
    profile_override: dict[str, Any] | None = None,
    contract_override: dict[str, Any] | None = None,
    baseline_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    summary = validate(
        contract_path,
        profiles_dir=profiles_dir,
        profile_override=profile_override,
        document=contract_override,
    )
    contract = contract_override if contract_override is not None else load_yaml(contract_path)
    if summary["status"] != "confirmed":
        raise ContractError("performance contract must be confirmed before budget comparison")
    baseline = baseline_override if baseline_override is not None else load_json(baseline_path)
    if baseline.get("schema_version") != "1":
        raise ContractError('baseline schema_version must be "1"')
    if baseline.get("contract_id") != summary["id"]:
        raise ContractError("baseline contract_id does not match the contract")
    if baseline.get("slice_id") != summary["slice_id"]:
        raise ContractError("baseline slice_id does not match the contract")
    profile = baseline.get("profile")
    contract_profile = contract.get("profile", {})
    if not isinstance(profile, dict):
        raise ContractError("baseline.profile must be an object")
    if profile.get("id") != contract_profile.get("id") or profile.get("version") != contract_profile.get("version"):
        raise ContractError("baseline profile does not match the contract")
    expected_database_profile = contract_profile.get("database", {}).get("adapter_profile")
    if baseline.get("database_profile") != expected_database_profile:
        raise ContractError("baseline database_profile does not match the contract")
    for field in ("commit", "dataset_digest"):
        value = baseline.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ContractError(f"baseline.{field} must be a non-empty string")
    dataset_rows = baseline.get("dataset_rows")
    expected_rows = contract["workload"]["dataset"]["rows"]
    if isinstance(dataset_rows, bool) or not isinstance(dataset_rows, int) or dataset_rows != expected_rows:
        raise ContractError("baseline.dataset_rows does not match the contract")
    environment = baseline.get("environment")
    if not isinstance(environment, dict) or not environment:
        raise ContractError("baseline.environment must be a non-empty object")
    if profile_override is not None:
        expected_databases = {f"{profile_override.get('engine')}:{profile_override.get('version')}"}
        release = profile_override.get("release")
        if isinstance(release, dict) and isinstance(release.get("tested_minor"), str) and release["tested_minor"].strip():
            expected_databases.add(f"{profile_override.get('engine')}:{release['tested_minor']}")
        if environment.get("database") not in expected_databases:
            raise ContractError("baseline.environment.database does not match the selected database profile")
    workload = contract["workload"]
    for field in ("warmup_seconds", "measurement_seconds"):
        actual = baseline.get(field)
        if isinstance(actual, bool) or not isinstance(actual, (int, float)):
            raise ContractError(f"baseline.{field} must be numeric")
        if actual != workload[field]:
            raise ContractError(f"baseline.{field} does not match the contract")
    results = baseline.get("scenarios")
    if not isinstance(results, dict):
        raise ContractError("baseline.scenarios must be an object keyed by scenario id")

    failures: list[dict[str, Any]] = []
    checked = 0
    for scenario in contract["workload"]["scenarios"]:
        scenario_id = scenario["id"]
        result = results.get(scenario_id)
        if not isinstance(result, dict):
            failures.append({"scenario": scenario_id, "reason": "missing baseline result"})
            continue
        budget = scenario["budget"]
        checked += 1
        concurrency = result.get("concurrency")
        if (
            isinstance(concurrency, bool)
            or not isinstance(concurrency, (int, float))
            or not math.isfinite(float(concurrency))
            or concurrency <= 0
        ):
            failures.append({"scenario": scenario_id, "metric": "concurrency", "reason": "missing numeric result"})
        elif concurrency != scenario["concurrency"]:
            failures.append({
                "scenario": scenario_id,
                "metric": "concurrency",
                "actual": concurrency,
                "expected": scenario["concurrency"],
            })
        for metric in ("p50_ms", "p95_ms", "p99_ms", "error_rate_percent"):
            if metric not in budget:
                continue
            actual = result.get(metric)
            limit = budget[metric]
            if (
                isinstance(actual, bool)
                or not isinstance(actual, (int, float))
                or not math.isfinite(float(actual))
                or actual < 0
            ):
                failures.append({"scenario": scenario_id, "metric": metric, "reason": "missing numeric result"})
            elif actual > limit:
                failures.append({"scenario": scenario_id, "metric": metric, "actual": actual, "limit": limit})
        for metric in ("db_cpu_percent", "db_connections", "lock_wait_ms", "pool_wait_ms", "memory_mb"):
            if metric not in budget:
                continue
            actual = result.get(metric)
            limit = budget[metric]
            if (
                isinstance(actual, bool)
                or not isinstance(actual, (int, float))
                or not math.isfinite(float(actual))
                or actual < 0
            ):
                failures.append({"scenario": scenario_id, "metric": metric, "reason": "missing numeric result"})
            elif actual > limit:
                failures.append({"scenario": scenario_id, "metric": metric, "actual": actual, "limit": limit})
        if "target_rps" in scenario:
            actual = result.get("throughput_rps")
            target = scenario["target_rps"]
            if (
                isinstance(actual, bool)
                or not isinstance(actual, (int, float))
                or not math.isfinite(float(actual))
                or actual < 0
            ):
                failures.append({"scenario": scenario_id, "metric": "throughput_rps", "reason": "missing numeric result"})
            elif actual < target:
                failures.append({"scenario": scenario_id, "metric": "throughput_rps", "actual": actual, "target": target})

    return {
        "ok": not failures,
        "contract_id": summary["id"],
        "checked_scenarios": checked,
        "status": "passed" if not failures else "failed",
        "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("--state", type=Path, required=True, help="project workflow ledger")
    parser.add_argument("--profiles-dir", type=Path, default=PROFILE_DIR)
    args = parser.parse_args()
    try:
        state, _, selected_profile, selected_contract = require_database_profile_context(
            args.state,
            require_performance=True,
        )
        state_record = state.get("performance_contract")
        if not isinstance(state_record, dict):
            raise PerformanceGateError("performance_contract record is missing")
        root = project_root_from_state(args.state)
        if args.contract.resolve() != (root / state_record["path"]).resolve():
            raise PerformanceGateError("baseline contract path does not match the selected performance_contract")
        if not isinstance(selected_contract, dict):
            raise PerformanceGateError("confirmed performance contract snapshot is missing")
        expected_baseline, _ = measurement_paths(root, selected_contract)
        if args.baseline.resolve() != expected_baseline:
            raise PerformanceGateError("baseline path does not match the performance contract")
        selected_path = selected_profile_path(args.state, state["database_profile"])
        if args.profiles_dir.resolve() not in {selected_path.parent.resolve(), PROFILE_DIR.resolve()}:
            raise PerformanceGateError("--profiles-dir must be the selected database profile directory")
        result = compare_selected(root, state, selected_contract, selected_profile)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
