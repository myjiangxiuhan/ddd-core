#!/usr/bin/env python3
"""Validate the selected database profile and performance evidence."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any


DDD_SCRIPTS = Path(__file__).resolve().parents[2] / "ddd-core" / "scripts"
if str(DDD_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DDD_SCRIPTS))

from workflow_gate import (  # type: ignore  # noqa: E402
    confirmed_design,
    performance_contract_snapshot,
    project_path,
    project_root_from_state,
    read_state,
)
from slice_design import candidate_id
from record_utils import digest_bytes  # type: ignore  # noqa: E402


class PerformanceGateError(ValueError):
    pass


def selected_profile_path(state_path: Path, database_record: dict[str, Any]) -> Path:
    raw_path = database_record.get("path")
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise PerformanceGateError("database_profile.path is missing")
    return project_path(project_root_from_state(state_path), raw_path, "database profile")


def load_selected_profile_at(path: Path, database_record: dict[str, Any]) -> dict[str, Any]:
    """Read and validate the selected profile bytes once for an operation."""
    try:
        raw = path.read_bytes()
    except FileNotFoundError as exc:
        raise PerformanceGateError(f"database profile not found: {path}") from exc
    except OSError as exc:
        raise PerformanceGateError(f"cannot read database profile: {exc}") from exc
    if digest_bytes(raw) != database_record.get("digest"):
        raise PerformanceGateError("database profile digest does not match the workflow record")
    try:
        import yaml  # type: ignore
        from profile_loader import validate_profile  # type: ignore

        value = yaml.safe_load(raw.decode("utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("database profile root must be an object")
        profile = validate_profile(value)
    except Exception as exc:
        raise PerformanceGateError(f"database profile is invalid: {exc}") from exc
    if profile.get("id") != database_record.get("id") or str(profile.get("version")) != str(database_record.get("version")):
        raise PerformanceGateError("database profile no longer matches the workflow record")
    return profile


def require_database_profile_context(
    state_path: Path,
    *,
    require_performance: bool,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    state = read_state(state_path)
    gates = state.get("gates")
    active = state.get("active_slice")
    if not isinstance(gates, dict) or not isinstance(active, dict) or not active.get("id"):
        raise PerformanceGateError("workflow ledger must contain gates and active_slice before project SQL")
    if gates.get("domain_design") != "confirmed":
        raise PerformanceGateError("domain_design must be confirmed before project SQL")
    if gates.get("slice_approval") != "approved":
        raise PerformanceGateError("slice_approval must be approved before project SQL")
    if gates.get("technology_profile") != "selected" or not isinstance(state.get("technology_profile"), dict):
        raise PerformanceGateError("technology_profile must be selected before project SQL")
    database_record = state.get("database_profile")
    if not isinstance(database_record, dict):
        raise PerformanceGateError("database_profile record is missing; select one before project SQL")
    root = project_root_from_state(state_path)
    candidate_id(state, approved=True)
    confirmed_design(root, state)
    profile = load_selected_profile_at(selected_profile_path(state_path, database_record), database_record)
    contract: dict[str, Any] | None = None
    record = state.get("performance_contract")
    if record is not None:
        if not isinstance(record, dict) or not isinstance(record.get("path"), str):
            raise PerformanceGateError("invalid performance_contract record")
        _, contract = performance_contract_snapshot(root, record["path"], state, profile)
    elif require_performance:
        raise PerformanceGateError("performance_contract record is missing before baseline verification")
    return state, database_record, profile, contract
