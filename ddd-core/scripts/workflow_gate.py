#!/usr/bin/env python3
"""Check and apply one explicit transition in a DDD workflow ledger."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from record_utils import digest_bytes, digest_json
from revision import check_modules, check_worktree, current_commit
from slice_design import candidate_id, check_imports, read_design


REQUIRED_KEYS = {
    "business": ("gates", "decisions"),
    "domain-design": ("gates", "decisions"),
    "slice-approval": ("gates", "active_slice"),
    "technology": ("gates", "active_slice"),
    "database-profile": ("gates", "active_slice", "technology_profile"),
    "performance": ("gates", "active_slice", "technology_profile"),
    "baseline": ("gates", "active_slice", "technology_profile"),
    "complete": ("gates", "active_slice"),
    "ui-system": ("gates",),
    "ui-practices": ("gates",),
    "ui-design": ("gates", "active_slice"),
    "scaffold": ("gates", "active_slice"),
    "scaffold-backend": ("gates", "active_slice"),
    "delivery": ("gates", "active_slice"),
    "repair": ("gates", "active_slice"),
    "review": ("gates", "active_slice"),
}

TRANSITIONS = (
    "record-mainline",
    "confirm-mainline",
    "record-decision",
    "confirm-design",
    "approve-slice",
    "select-profile",
    "select-database-profile",
    "record-performance",
    "start-delivery",
    "verify",
    "block",
    "start-repair",
    "pass-review",
    "block-review",
    "reset-slice",
)

USER_TRANSITIONS = {
    "confirm-mainline",
    "record-decision",
    "confirm-design",
    "approve-slice",
    "select-profile",
    "select-database-profile",
    "reset-slice",
}


def emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def fail(message: str) -> int:
    emit({"allowed": False, "reason": message})
    return 1


def read_state(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise ValueError(f"workflow ledger not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"workflow ledger is not valid JSON: {exc.msg}") from exc
    if not isinstance(value, dict):
        raise ValueError("workflow ledger root must be an object")
    if value.get("schema_version") != "1":
        raise ValueError('workflow ledger schema_version must be "1"')
    if value.get("control_mode") != "human_led":
        raise ValueError("control_mode must be human_led; changing the working agreement requires an explicit workflow rule")
    return value


def project_root_from_state(path: Path) -> Path:
    resolved = path.resolve()
    return resolved.parent.parent if resolved.parent.name == ".ddd" else resolved.parent


def project_path(root: Path, raw: str, label: str) -> Path:
    candidate = Path(raw)
    resolved = candidate.resolve() if candidate.is_absolute() else (root / candidate).resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"{label} escapes project root: {raw}") from exc
    return resolved


def project_yaml(root: Path, relative: str, label: str) -> dict[str, Any]:
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise ValueError("PyYAML is required to validate project UI records") from exc
    path = project_path(root, relative, label)
    try:
        value = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise ValueError(f"{label} not found: {path}") from exc
    except OSError as exc:
        raise ValueError(f"cannot read {label}: {exc}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"{label} is not valid YAML: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{label} root must be an object")
    return value


def database_profile_from_file(root: Path, relative: str, expected_id: str, expected_version: str) -> dict[str, Any]:
    path = project_path(root, relative, "database profile")
    try:
        raw = path.read_bytes()
        current_digest = digest_bytes(raw)
        import yaml  # type: ignore
        scripts = Path(__file__).resolve().parents[2] / "performance-loop" / "scripts"
        if str(scripts) not in sys.path:
            sys.path.insert(0, str(scripts))
        from profile_loader import validate_profile  # type: ignore

        profile_value = yaml.safe_load(raw.decode("utf-8-sig"))
        if not isinstance(profile_value, dict):
            raise ValueError("database profile root must be an object")
        profile = validate_profile(profile_value)
    except FileNotFoundError as exc:
        raise ValueError(f"database profile not found: {relative}") from exc
    except Exception as exc:  # profile_loader exposes a stable validation error, but preserve a gate-level message.
        raise ValueError(f"database profile is invalid: {exc}") from exc
    if profile.get("id") != expected_id:
        raise ValueError("database profile id does not match the selected profile")
    if str(profile.get("version")) != str(expected_version):
        raise ValueError("database profile version does not match the selected profile")
    return {
        "id": profile["id"],
        "version": str(profile["version"]),
        "profile_version": str(profile.get("profile_version", "")),
        "path": Path(relative).as_posix(),
        "digest": current_digest,
    }


def performance_contract_snapshot(
    root: Path,
    relative: str,
    state: dict[str, Any],
    profile: dict | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    path = project_path(root, relative, "performance contract")
    if not path.is_file():
        raise ValueError(f"performance contract not found: {relative}")
    try:
        raw = path.read_bytes()
        current_digest = digest_bytes(raw)
    except OSError as exc:
        raise ValueError(f"cannot read performance contract: {relative}") from exc
    try:
        scripts = Path(__file__).resolve().parents[2] / "performance-loop" / "scripts"
        if str(scripts) not in sys.path:
            sys.path.insert(0, str(scripts))
        from validate_contract import validate  # type: ignore
        import yaml  # type: ignore
        profile_record = state.get("database_profile")
        if not isinstance(profile_record, dict):
            raise ValueError("database_profile must be selected before recording performance evidence")
        profile_path = project_path(root, str(profile_record.get("path")), "database profile")
        contract = yaml.safe_load(raw.decode("utf-8-sig"))
        if not isinstance(contract, dict):
            raise ValueError("performance contract root must be an object")
        from data_access import check_data_access
        from performance_gate import load_selected_profile_at
        if profile is None:
            profile = load_selected_profile_at(profile_path, profile_record)
        result = validate(path, profiles_dir=profile_path.parent, profile_override=profile, document=contract)
        check_data_access(root, contract, require_object(state, "technology_profile"), confirmed_design(root, state))
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"performance contract is invalid: {exc}") from exc
    if result.get("status") != "confirmed":
        raise ValueError("performance contract must be confirmed before recording performance evidence")
    current_slice = active_slice(state)
    if result.get("slice_id") != current_slice.get("id"):
        raise ValueError("performance contract slice_id does not match active_slice")
    database = contract.get("profile", {}).get("database", {}) if isinstance(contract.get("profile"), dict) else {}
    profile_record = state.get("database_profile")
    if not isinstance(profile_record, dict) or database.get("adapter_profile") != profile_record.get("id"):
        raise ValueError("performance contract database profile does not match the selected database profile")
    if str(database.get("version")) != str(profile_record.get("version")):
        raise ValueError("performance contract database version does not match the selected database profile")
    existing_record = state.get("performance_contract")
    technology_digest = digest_json(state["technology_profile"])
    if isinstance(existing_record, dict):
        if existing_record.get("digest") != current_digest:
            raise ValueError("performance contract digest does not match the selected workflow record")
        if existing_record.get("technology_digest", technology_digest) != technology_digest:
            raise ValueError("selected application components or versions changed since recording the performance contract")
    result_record = {
        "path": Path(relative).as_posix(),
        "digest": current_digest,
        "slice_id": result["slice_id"],
        "database_profile": profile_record["id"],
        "technology_digest": technology_digest,
    }
    baseline_spec = contract.get("baseline")
    if isinstance(baseline_spec, dict) and isinstance(baseline_spec.get("result"), str):
        result_record["baseline_result"] = Path(baseline_spec["result"]).as_posix()
    return result_record, contract


def performance_contract_from_file(root: Path, relative: str, state: dict[str, Any]) -> dict[str, Any]:
    return performance_contract_snapshot(root, relative, state)[0]


def require_record_profile(record: dict[str, Any], state: dict[str, Any], label: str, *, optional: bool = False) -> None:
    if optional and record.get("profile") in (None, "") and record.get("profile_version") in (None, ""):
        return
    technology = state.get("technology_profile")
    if not isinstance(technology, dict):
        raise ValueError("technology_profile must be selected before confirming UI records")
    if record.get("profile") != technology.get("id") or str(record.get("profile_version")) != str(technology.get("version")):
        raise ValueError(f"{label} profile does not match selected technology_profile")


def confirmed_ui_record_reason(root: Path | None, relative: str, state: dict[str, Any], *, optional_profile: bool = False) -> str | None:
    """Use the UI record as the source of truth instead of a mirrored gate field."""
    if root is None:
        return None
    label = Path(relative).name
    try:
        record = project_yaml(root, relative, label)
        if record.get("status") != "confirmed":
            return f"{label} must be confirmed"
        decisions = record.get("decisions")
        if not isinstance(decisions, list) or not any(
            isinstance(item, dict)
            and item.get("source") == "user_decision"
            and isinstance(item.get("evidence"), str)
            and item["evidence"].strip()
            for item in decisions
        ):
            return f"{label} needs a user_decision with evidence"
        require_record_profile(record, state, label, optional=optional_profile)
    except ValueError as exc:
        return str(exc)
    return None


def require_object(state: dict[str, Any], key: str) -> dict[str, Any]:
    value = state.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"missing object: {key}")
    return value


def active_slice(state: dict[str, Any]) -> dict[str, Any]:
    value = state.get("active_slice")
    if not isinstance(value, dict) or not value.get("id"):
        raise ValueError("active_slice must contain an id")
    return value


def confirmed_design(root: Path, state: dict) -> dict:
    record = state.get("design_artifact")
    if not isinstance(record, dict) or not isinstance(record.get("path"), str):
        raise ValueError("missing design_artifact; use confirm-design --artifact with the user's structural decision")
    arch, digest = read_design(project_path(root, record["path"], "slice design"), state)
    if digest != record.get("digest"):
        raise ValueError("slice design changed since confirmation; compare the change and confirm-design again")
    return arch


def performance_inputs(root: Path, state: dict) -> tuple[dict, dict]:
    record = require_object(state, "performance_contract")
    profile = require_object(state, "database_profile")
    # Comparing the bound contract uses the same selected bytes as the performance CLI.
    scripts = Path(__file__).resolve().parents[2] / "performance-loop" / "scripts"
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    from performance_gate import load_selected_profile_at
    selected = load_selected_profile_at(project_path(root, profile["path"], "database profile"), profile)
    _, contract = performance_contract_snapshot(root, record["path"], state, selected)
    return contract, selected


def verification_snapshot(root: Path, state: dict, revision: str) -> dict:
    head = current_commit(root, revision, "verification commit")
    result = {"commit": head, "slice_id": active_slice(state)["id"], "design_digest": state["design_artifact"]["digest"],
              "technology_digest": digest_json(require_object(state, "technology_profile"))}
    if state.get("performance_contract") is not None:
        contract, profile = performance_inputs(root, state)
        from compare_budget import compare_selected
        comparison = compare_selected(root, state, contract, profile)
        if not comparison["ok"]:
            raise ValueError(f"performance budget failed: {comparison['failures'][0]}")
        result["baseline_digest"] = comparison["baseline_digest"]
    else:
        check_worktree(root, [".ddd/workflow-state.json"])
    check_modules(root, confirmed_design(root, state))
    return result


def inspect_imports(root: Path, state: dict, source: str, tested: str | None = None) -> int:
    data = sys.stdin.read() if source == "-" else project_path(root, source, "imports").read_text(encoding="utf-8-sig")
    report = json.loads(data)
    if tested is not None:
        if not isinstance(report, dict) or current_commit(root, report.get("commit"), "import report commit") != tested:
            raise ValueError("verification needs resolved imports from the tested commit")
    imports = report.get("imports") if isinstance(report, dict) else report
    return check_imports(confirmed_design(root, state), imports)


def check(
    state: dict[str, Any],
    target: str,
    root: Path | None = None,
) -> str | None:
    for key in REQUIRED_KEYS[target]:
        if key not in state:
            return f"missing field: {key}"

    gates = require_object(state, "gates")
    current_slice = state.get("active_slice")
    if gates.get("slice_approval") == "approved":
        candidate_id(state, approved=True)

    if target == "domain-design":
        if not isinstance(state.get("decisions"), list):
            return "decisions must be an array"
        if state.get("control_mode", "human_led") == "human_led" and gates.get("business_discovery", "not_started") != "confirmed":
            return "business_discovery must be confirmed in human_led mode"
        return None

    if target == "business":
        if not isinstance(state.get("decisions"), list):
            return "decisions must be an array"
        return None

    if target == "ui-system":
        return None

    if target == "ui-practices":
        if gates.get("technology_profile") != "selected":
            return "technology_profile must be selected"
        return None

    if not isinstance(current_slice, dict) or not current_slice.get("id"):
        return "active_slice must contain an id"
    if gates.get("domain_design") != "confirmed":
        return "domain_design must be confirmed"
    if gates.get("slice_approval") != "approved":
        return "slice_approval must be approved"
    if root is not None:
        confirmed_design(root, state)

    if target in {"slice-approval", "technology"}:
        return None
    if target == "database-profile":
        if gates.get("technology_profile") != "selected":
            return "technology_profile must be selected before database profile selection"
        if isinstance(state.get("database_profile"), dict):
            return "database_profile is already selected"
        return None
    if target == "performance":
        if gates.get("technology_profile") != "selected":
            return "technology_profile must be selected before recording performance evidence"
        return None
    if target == "baseline" and root is not None:
        if gates.get("technology_profile") != "selected":
            return "technology_profile must be selected before baseline"
        contract, _ = performance_inputs(root, state)
        from compare_budget import preflight
        preflight(root, state, contract)
        return None
    if target == "ui-design":
        if gates.get("technology_profile") != "selected":
            return "technology_profile must be selected"
        if root is not None:
            for relative, optional_profile in ((".ddd/ui-system.yaml", True), (".ddd/ui-practices.yaml", False)):
                reason = confirmed_ui_record_reason(root, relative, state, optional_profile=optional_profile)
                if reason:
                    return reason
        else:
            if gates.get("ui_system", "not_started") != "confirmed":
                return "ui_system must be confirmed"
            if gates.get("ui_practices", "not_started") != "confirmed":
                return "ui_practices must be confirmed"
        if gates.get("ui_design", "not_started") not in {"not_started", "draft", "confirmed"}:
            return "ui_design must be not_started, draft, or confirmed"
        return None
    if target in {"scaffold", "scaffold-backend"}:
        if gates.get("phase") != "delivery":
            return "phase must be delivery before scaffold"
        if gates.get("business_discovery") != "confirmed":
            return "business_discovery must be confirmed before scaffold"
        if gates.get("technology_profile") != "selected":
            return "technology_profile must be selected"
        if gates.get("delivery") != "not_started":
            return "delivery must be not_started before scaffold"
        decisions = state.get("decisions")
        if not isinstance(decisions, list) or not any(
            isinstance(item, dict)
            and item.get("status") == "answered"
            and item.get("source") == "user_decision"
            and isinstance(item.get("evidence"), str)
            and item["evidence"].strip()
            for item in decisions
        ):
            return "domain design needs an answered user_decision before scaffold"
        return None
    if target == "delivery" and (gates.get("technology_profile") != "selected" or not isinstance(state.get("technology_profile"), dict)):
        return "technology_profile must be selected and recorded"
    if target == "delivery" and root is not None:
        if state.get("performance_contract") is not None:
            performance_inputs(root, state)
        ui_plan_path = root / ".ddd" / "ui-plan.yaml"
        ui_plan = project_yaml(root, ".ddd/ui-plan.yaml", "ui-plan.yaml") if ui_plan_path.exists() else None
        if isinstance(ui_plan, dict) and ui_plan.get("status") != "confirmed":
            return "ui-plan.yaml must be confirmed before delivery"
    if target == "repair":
        if gates.get("delivery") in {"in_progress", "blocked"}:
            return None
        if gates.get("delivery") == "verified" and gates.get("review", "not_started") == "blocked":
            return None
        return "delivery must be in_progress or blocked, or verified with a blocked review"
    if target in {"review", "complete"}:
        if gates.get("technology_profile") != "selected":
            return "technology_profile must be selected"
        ui_design_confirmed = gates.get("ui_design", "not_started") == "confirmed"
        if root is not None:
            ui_plan_path = root / ".ddd" / "ui-plan.yaml"
            if ui_plan_path.exists():
                try:
                    ui_plan = project_yaml(root, ".ddd/ui-plan.yaml", "ui-plan.yaml")
                except ValueError as exc:
                    return str(exc)
                ui_design_confirmed = ui_plan.get("status") == "confirmed"
        if ui_design_confirmed:
            for relative, optional_profile in ((".ddd/ui-system.yaml", True), (".ddd/ui-practices.yaml", False)):
                reason = confirmed_ui_record_reason(root, relative, state, optional_profile=optional_profile)
                if reason:
                    return f"{reason} for a UI review"
        if gates.get("delivery") != "verified":
            return "delivery must be verified before review"
        if root is None:
            return "verification needs the target project path"
        verified = state.get("verification")
        if not isinstance(verified, dict):
            return "verified commit is missing; rerun verification at HEAD"
        if verification_snapshot(root, state, verified.get("commit")) != verified:
            return "verification evidence has changed; rerun verification at HEAD"
        if target == "complete":
            if gates.get("review") != "passed" or state.get("reviewed_commit") != verified["commit"]:
                return "independent review must be passed on the verified commit before closing the slice"
            return None
        if gates.get("review", "not_started") not in {"not_started", "blocked"}:
            return "review must be not_started or blocked"
    return None


def write_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(path.suffix + ".tmp")
    payload = json.dumps(state, ensure_ascii=False, indent=2) + "\n"
    try:
        temp_path.write_text(payload, encoding="utf-8")
        temp_path.replace(path)
    except OSError as exc:
        try:
            if temp_path.exists():
                temp_path.unlink()
        except OSError:
            pass
        raise ValueError(f"cannot write workflow ledger: {exc}") from exc


def add_history(
    state: dict[str, Any],
    transition: str,
    evidence: str,
) -> None:
    history = state.setdefault("history", [])
    if not isinstance(history, list):
        raise ValueError("history must be an array when present")
    entry: dict[str, Any] = {
        "transition": transition,
        "actor": "user" if transition in USER_TRANSITIONS else "agent",
        "evidence": evidence,
    }
    history.append(entry)


def require_evidence(args: argparse.Namespace) -> str:
    evidence = (args.evidence or "").strip()
    if evidence:
        return evidence
    if args.transition in USER_TRANSITIONS:
        raise ValueError("--evidence is required for a user decision transition")
    if args.transition in {"verify", "pass-review", "block-review"}:
        raise ValueError("--evidence must name the verification results or independent review report")
    return f"mechanical transition: {args.transition}"


def parse_components(raw_values: list[str] | None) -> list[dict[str, str]]:
    if not raw_values:
        return []
    components: list[dict[str, str]] = []
    singleton_kinds = {"language", "framework", "runtime", "ui_library"}
    seen_kinds: set[str] = set()
    for raw in raw_values:
        parts = raw.split(":", 2)
        if len(parts) != 3 or any(not part.strip() for part in parts):
            raise ValueError("--component must use kind:id:version")
        kind, component_id, version = (part.strip() for part in parts)
        if kind in singleton_kinds and kind in seen_kinds:
            raise ValueError(f"only one component may be selected for kind: {kind}")
        if kind in singleton_kinds:
            seen_kinds.add(kind)
        components.append({"kind": kind, "id": component_id, "version": version})
    return components


def apply_transition(state: dict[str, Any], args: argparse.Namespace, state_path: Path | None = None) -> str:
    transition = args.transition
    gates = require_object(state, "gates")
    evidence = require_evidence(args)
    root = project_root_from_state(state_path) if state_path is not None else None

    if transition == "record-decision":
        decisions = state.get("decisions")
        if not isinstance(decisions, list):
            raise ValueError("decisions must be an array")
        decision = next((item for item in decisions if isinstance(item, dict) and item.get("id") == args.decision_id), None)
        if decision is None:
            raise ValueError(f"decision not found: {args.decision_id}")
        if gates.get("domain_design") != "draft" and not (
            decision.get("kind") == "architecture" and decision.get("status") == "pending"
        ):
            raise ValueError("confirmed decision is closed; record a pending architecture correction explicitly")
        if not (args.answer or "").strip():
            raise ValueError("--answer is required for record-decision")
        decision.update({"status": "answered", "source": "user_decision", "answer": args.answer.strip(), "evidence": evidence})
        add_history(state, transition, evidence)
        return f"recorded decision {args.decision_id}"

    if transition == "record-mainline":
        if gates.get("business_discovery", "not_started") not in {"not_started", "in_progress", "draft"}:
            raise ValueError("business_discovery must be not_started, in_progress, or draft before record-mainline")
        if not (args.artifact or "").strip():
            raise ValueError("--artifact is required for record-mainline")
        if root is not None and not project_path(root, args.artifact.strip(), "business artifact").is_file():
            raise ValueError(f"business artifact not found: {args.artifact.strip()}")
        state["business_artifact"] = args.artifact.strip()
        gates.update({"business_discovery": "draft", "phase": "business_discovery"})
    elif transition == "confirm-mainline":
        if gates.get("business_discovery", "not_started") != "draft":
            raise ValueError("business_discovery must be draft before confirm-mainline")
        if not (state.get("business_artifact") or "").strip():
            raise ValueError("business_artifact is required before confirm-mainline")
        if root is not None and not project_path(root, state["business_artifact"], "business artifact").is_file():
            raise ValueError(f"business artifact not found: {state['business_artifact']}")
        gates.update({"business_discovery": "confirmed", "phase": "domain_design"})
    elif transition == "confirm-design":
        if gates.get("domain_design") not in {"draft", "confirmed"} or root is None:
            raise ValueError("confirm-design needs the current design and target project")
        if state.get("control_mode", "human_led") == "human_led" and gates.get("business_discovery", "not_started") != "confirmed":
            raise ValueError("business_discovery must be confirmed in human_led mode before confirm-design")
        slice_id = candidate_id(state, approved=gates.get("slice_approval") == "approved")
        existing = state.get("design_artifact") or {}
        relative = args.artifact or existing.get("path") or f".ddd/designs/{slice_id}.md"
        path = project_path(root, relative, "slice design")
        _, digest = read_design(path, state)
        state["design_artifact"] = {"path": path.relative_to(root).as_posix(), "digest": digest}
        if gates.get("slice_approval") != "approved":
            gates.update({"domain_design": "confirmed", "phase": "slice_approval"})
        elif existing != state["design_artifact"] and gates.get("delivery") == "verified":
            gates.update({"delivery": "in_progress", "review": "not_started", "phase": "delivery"})
            state.pop("verification", None)
            state.pop("reviewed_commit", None)
    elif transition == "approve-slice":
        if gates.get("domain_design") != "confirmed":
            raise ValueError("domain_design must be confirmed before approve-slice")
        if gates.get("slice_approval") != "pending":
            raise ValueError("slice_approval must be pending before approve-slice")
        if not (args.slice_id or "").strip():
            raise ValueError("--slice-id is required for approve-slice")
        if root is None or candidate_id(state) != args.slice_id.strip():
            raise ValueError("approved slice id must match scope.current_slice_candidate")
        confirmed_design(root, state)
        candidate = state["scope"]["current_slice_candidate"]
        if candidate.get("status") in {"deferred", "blocked"}:
            raise ValueError("slice candidate cannot be deferred or blocked when approving it")
        if "status" in candidate:
            candidate["status"] = "approved"
        state["active_slice"] = {"id": args.slice_id.strip(), "name": (args.slice_name or args.slice_id).strip()}
        if args.requires_database is not None:
            state["active_slice"]["requires_database"] = bool(args.requires_database)
        gates.update({"slice_approval": "approved", "phase": "technology"})
    elif transition == "select-profile":
        active_slice(state)
        if gates.get("domain_design") != "confirmed" or gates.get("slice_approval") != "approved":
            raise ValueError("domain design and slice approval must be complete before select-profile")
        if gates.get("technology_profile") != "pending":
            raise ValueError("technology_profile must be pending before select-profile")
        candidate_id(state, approved=True)
        if root is not None:
            confirmed_design(root, state)
        components = parse_components(args.component)
        if components:
            profile_id = (args.profile_id or "project-components").strip()
            profile_version = (args.profile_version or "1").strip()
        else:
            if not (args.profile_id or "").strip() or not (args.profile_version or "").strip():
                raise ValueError("--profile-id and --profile-version are required unless --component is used")
            profile_id = args.profile_id.strip()
            profile_version = args.profile_version.strip()
        state["technology_profile"] = {"id": profile_id, "version": profile_version}
        if components:
            state["technology_profile"]["components"] = components
        gates.update({"technology_profile": "selected", "phase": "delivery"})
    elif transition == "select-database-profile":
        reason = check(state, "database-profile", root)
        if reason:
            raise ValueError(reason)
        if not (args.database_profile_id or "").strip() or not (args.database_profile_version or "").strip():
            raise ValueError("--database-profile-id and --database-profile-version are required for select-database-profile")
        if isinstance(state.get("database_profile"), dict):
            raise ValueError("database_profile must not already be selected")
        root = project_root_from_state(state_path) if state_path is not None else None
        if root is None:
            raise ValueError("select-database-profile requires a workflow ledger path")
        relative = (args.database_profile_path or f".ddd/performance-profiles/{args.database_profile_id.strip()}.yaml").strip()
        record = database_profile_from_file(root, relative, args.database_profile_id.strip(), args.database_profile_version.strip())
        state["database_profile"] = record
        state.pop("performance_contract", None)
    elif transition == "record-performance":
        reason = check(state, "performance", root)
        if reason:
            raise ValueError(reason)
        if not isinstance(state.get("database_profile"), dict):
            raise ValueError("database_profile must be selected before record-performance")
        if root is None:
            raise ValueError("record-performance requires a workflow ledger path")
        existing = state.get("performance_contract")
        relative = (args.performance_record or f".ddd/performance/{active_slice(state)['id']}.yaml").strip()
        if existing and (not args.performance_record or relative != existing["path"] or not args.evidence):
            raise ValueError("to revise the recorded contract, name its existing --performance-record and the correction evidence")
        record = performance_contract_from_file(root, relative, {**state, "performance_contract": None})
        state["performance_contract"] = record
        if existing != record and gates.get("delivery") == "verified":
            gates.update({"delivery": "in_progress", "review": "not_started", "phase": "delivery"})
            state.pop("verification", None)
            state.pop("reviewed_commit", None)
    elif transition == "start-delivery":
        reason = check(state, "delivery", project_root_from_state(state_path) if state_path is not None else None)
        if reason:
            raise ValueError(reason)
        if gates.get("delivery") != "not_started":
            raise ValueError("delivery must be not_started before start-delivery")
        gates.update({"delivery": "in_progress", "review": "not_started", "phase": "delivery"})
    elif transition == "verify":
        if gates.get("delivery") not in {"in_progress", "blocked", "verified"} or root is None:
            raise ValueError("start delivery before verifying the tested commit")
        reason = check(state, "delivery", root)
        if reason:
            raise ValueError(reason)
        snapshot = verification_snapshot(root, state, args.commit)
        if args.imports:
            edges = inspect_imports(root, state, args.imports, snapshot["commit"])
            evidence += f" ({edges} observed cross-module imports checked)"
        if gates.get("delivery") == "verified" and snapshot == state.get("verification"):
            raise ValueError("this commit and evidence are already verified")
        state["verification"] = snapshot
        state.pop("reviewed_commit", None)
        gates.update({"delivery": "verified", "review": "not_started", "phase": "verification"})
    elif transition == "block":
        if gates.get("delivery") not in {"in_progress", "blocked", "verified"}:
            raise ValueError("start delivery before recording a failed check")
        state.pop("verification", None)
        state.pop("reviewed_commit", None)
        gates.update({"delivery": "blocked", "review": "not_started", "phase": "verification"})
    elif transition == "start-repair":
        reason = check(state, "repair", root)
        if reason:
            raise ValueError(reason)
        state.pop("verification", None)
        state.pop("reviewed_commit", None)
        gates.update({"delivery": "in_progress", "review": "not_started", "phase": "repair"})
    elif transition in {"pass-review", "block-review"}:
        reason = check(state, "review", root)
        if reason:
            raise ValueError(reason)
        inspected = current_commit(root, args.commit, "reviewed commit")
        if inspected != state["verification"]["commit"]:
            raise ValueError("reviewed commit differs from the verified commit")
        state["reviewed_commit"] = inspected
        gates.update({"review": "passed" if transition == "pass-review" else "blocked", "phase": "verification"})
    elif transition == "reset-slice":
        reason = check(state, "complete", root)
        if reason:
            raise ValueError(reason)
        gates.update({"phase": "discovery", "domain_design": "draft", "slice_approval": "pending", "technology_profile": "pending", "delivery": "not_started", "review": "not_started"})
        for field in ("ui_system", "ui_practices", "ui_design"):
            gates.pop(field, None)
        state["active_slice"] = None
        state["scope"]["current_slice_candidate"] = None
        for field in ("design_artifact", "verification", "reviewed_commit"):
            state.pop(field, None)
        state.pop("technology_profile", None)
        state.pop("database_profile", None)
        state.pop("performance_contract", None)
    else:
        raise ValueError(f"unknown transition: {transition}")

    add_history(state, transition, evidence)
    return transition


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--require", choices=sorted(REQUIRED_KEYS), help="read-only check for the next operation")
    mode.add_argument("--transition", choices=TRANSITIONS, help="apply one explicit state transition")
    parser.add_argument("--evidence", help="user message, test result, or record supporting the transition")
    parser.add_argument("--decision-id")
    parser.add_argument("--answer")
    parser.add_argument("--artifact")
    parser.add_argument("--commit", help="commit SHA captured when the checks or review began")
    parser.add_argument("--imports", help="validate the dependency tool output at delivery check or verify; use - for stdin")
    parser.add_argument("--slice-id")
    parser.add_argument("--slice-name")
    parser.add_argument("--requires-database", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--profile-id")
    parser.add_argument("--profile-version")
    parser.add_argument("--component", action="append", help="independent technology component kind:id:version; repeat per kind")
    parser.add_argument("--database-profile-id")
    parser.add_argument("--database-profile-version")
    parser.add_argument("--database-profile-path")
    parser.add_argument("--performance-record")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        state = read_state(args.state)
        if args.imports and args.require != "delivery" and args.transition != "verify":
            return fail("--imports is supported for the delivery check and verify")
        if args.require:
            root = project_root_from_state(args.state)
            reason = check(state, args.require, root)
            if reason:
                return fail(reason)
            result = {"allowed": True, "require": args.require}
            if args.imports:
                result["checked_edges"] = inspect_imports(root, state, args.imports)
            emit(result)
            return 0
        if args.transition == "record-decision" and not (args.decision_id or "").strip():
            return fail("--decision-id is required for record-decision")
        result = apply_transition(state, args, args.state)
        write_state(args.state, state)
        emit({"allowed": True, "transition": result})
        return 0
    except (ValueError, OSError) as exc:
        return fail(str(exc))


if __name__ == "__main__":
    sys.exit(main())
