"""Read the confirmed slice's rules and its mapping from contexts to code."""

from __future__ import annotations

import re
from pathlib import Path

from record_utils import digest_json


def candidate_id(state: dict, *, approved: bool = False) -> str:
    scope = state.get("scope")
    candidate = scope.get("current_slice_candidate") if isinstance(scope, dict) else None
    if not isinstance(candidate, dict) or not isinstance(candidate.get("id"), str) or not candidate["id"].strip():
        raise ValueError("scope.current_slice_candidate needs a named slice id")
    if approved:
        active = state.get("active_slice")
        if not isinstance(active, dict) or candidate["id"] != active.get("id"):
            raise ValueError("scope.current_slice_candidate.id disagrees with active_slice.id")
        for item in (candidate, active):
            if item.get("status", "approved") not in ("approved", "active"):
                raise ValueError("slice status disagrees with the approved active_slice")
    return candidate["id"]


def module_path(value: object) -> str:
    if not isinstance(value, str) or not value.strip() or value.strip() != value:
        raise ValueError("architecture module needs a project-relative path")
    if any(part in ("", ".", "..") for part in value.split("/")) or any(char in value for char in ":\\*?[]"):
        raise ValueError(f"invalid project-relative architecture module: {value}")
    return value


def check_rule_table(body: str) -> None:
    """Check current rules and explicit unresolved rule IDs outside deferred or historical notes."""
    rule_heading = re.compile(r"^#{1,6}\s+(?:Rules|Current rules|规则|业务规则|当前规则)\s*$", re.I)
    deferred_heading = re.compile(r"^#{1,6}\s+(?:deferred\b|history\b|examples?\b|延期|延后|暂缓|历史|示例)", re.I)
    seen = set()
    depth = 0
    excluded_depth = 0
    fence = ""
    for line in body.splitlines():
        line = line.strip()
        if line.startswith(("```", "~~~")):
            if not fence or line.startswith(fence):
                fence = "" if fence else line[:3]
            continue
        if fence or line.startswith(">"):
            continue
        if re.match(r"^#{1,6}\s", line):
            level = len(line) - len(line.lstrip("#"))
            if level <= excluded_depth:
                excluded_depth = 0
            if deferred_heading.match(line):
                excluded_depth = level
            if rule_heading.match(line):
                depth = level
            elif level <= depth:
                depth = 0
        if excluded_depth or not line:
            continue
        # A business rule can legitimately describe a "pending" business state.
        label = r"(?:R\d+|状态|status)" if depth else r"R\d+"
        if re.match(rf"^(?:[-*#]+\s*)?{label}\s*[:：=]\s*(?:待确认|待定|pending)\b", line, re.I):
            raise ValueError(f"unresolved rule in the current design: {line}")
        if not line.startswith("|"):
            continue
        fields = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if not depth:
            if re.fullmatch(r"R[-_]?\d+", fields[0], re.I) and fields[-1].lower() in {"pending", "待确认", "待定"}:
                raise ValueError(f"unresolved rule in the current design: {line}")
            continue
        if fields[0].lower() in {"id", "编号", "规则编号"} or all(re.fullmatch(r"[: -]+", field) for field in fields):
            continue
        if len(fields) != 3 or not all(fields) or fields[-1] != "confirmed":
            raise ValueError(f"current rule needs ID, rule and confirmed status: {line}")
        if fields[0] in seen:
            raise ValueError(f"duplicate current rule: {fields[0]}")
        seen.add(fields[0])
    if not seen:
        raise ValueError("design needs its current rule table under '## Rules' or '## 规则'")


def read_design(path: Path, state: dict) -> tuple[dict, str]:
    try:
        import yaml
    except ImportError as exc:
        raise ValueError("PyYAML is required to read the slice design") from exc
    try:
        document = path.read_text(encoding="utf-8-sig")
        parts = re.split(r"^---[ \t]*$", document, maxsplit=2, flags=re.M)
        if len(parts) != 3 or parts[0].strip():
            raise ValueError("design needs YAML front matter and a current rule table")
        header = yaml.safe_load(parts[1])
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise ValueError(f"cannot read slice design {path.name}: {exc}") from exc
    if not isinstance(header, dict) or header.get("slice_id") != candidate_id(state):
        raise ValueError("design slice_id disagrees with scope.current_slice_candidate")
    if header.get("status", "confirmed") != "confirmed":
        raise ValueError("design document status disagrees with confirmation")
    check_rule_table(parts[2])
    arch = header.get("architecture")
    if not isinstance(arch, dict):
        raise ValueError("design needs an architecture mapping")
    contexts = arch.get("contexts")
    if not isinstance(contexts, dict) or not contexts:
        raise ValueError("architecture.contexts must map each active context to its owning module")
    for context, module in contexts.items():
        if not isinstance(context, str) or not context.strip():
            raise ValueError("architecture context needs a name")
        module_path(module)
    if len(set(contexts.values())) != len(contexts):
        raise ValueError("distinct contexts need distinct owning modules within the project")
    dependencies = arch.get("dependencies")
    if not isinstance(dependencies, list) or any(not isinstance(edge, str) or " -> " not in edge for edge in dependencies):
        raise ValueError("architecture.dependencies must list allowed caller -> callee edges")
    for edge in dependencies:
        paths = edge.split(" -> ")
        if len(paths) != 2:
            raise ValueError("each architecture dependency must name one caller and one callee")
        for endpoint in paths:
            module_path(endpoint)
    ports = arch.get("ports")
    if not isinstance(ports, dict):
        raise ValueError("architecture.ports must map caller-owned port paths to adapter paths, or be {}")
    for port, adapter in ports.items():
        module_path(port)
        module_path(adapter)
    ids = arch.get("decisions")
    if not isinstance(ids, list) or not ids or not all(isinstance(key, str) and key for key in ids):
        raise ValueError("architecture.decisions must reference the user's structural choices")
    decisions = {}
    for decision in state.get("decisions", []):
        if not isinstance(decision, dict):
            raise ValueError("invalid decision register entry")
        if decision.get("slice_id", header["slice_id"]) != header["slice_id"] or decision.get("scope") == "deferred":
            continue
        if decision.get("status") == "pending" or decision.get("source") == "pending":
            raise ValueError(f"unresolved current decision: {decision.get('id')}")
        if decision.get("id") in decisions:
            raise ValueError(f"duplicate decision id: {decision.get('id')}")
        decisions[decision.get("id")] = decision
    for key in ids:
        decision = decisions.get(key, {})
        if (decision.get("kind") != "architecture" or decision.get("status") != "answered"
                or decision.get("source") != "user_decision"
                or not all(isinstance(decision.get(k), str) and decision[k].strip() for k in ("answer", "evidence"))):
            raise ValueError(f"architecture decision {key} needs an answered user_decision with evidence")
    choices = [{key: decisions[decision_id][key] for key in ("id", "answer", "evidence")} for decision_id in ids]
    return arch, digest_json({"document": document, "architecture_decisions": choices})


def check_imports(architecture: dict, imports: object) -> int:
    """Compare resolved internal import paths from the project's own dependency tool."""
    edges = {tuple(edge.split(" -> ")) for edge in architecture["dependencies"]}
    modules = set(architecture["contexts"].values())
    for caller, callee in edges:
        modules.update((caller, callee))
    ordered = sorted(modules, key=len, reverse=True)

    def owner(path: str) -> str | None:
        return next((m for m in ordered if path == m or path.startswith(m + "/")), None)

    if not isinstance(imports, list):
        raise ValueError("imports must be a JSON array of [caller path, imported path] pairs")
    observed = 0
    for pair in imports:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("each import must have two resolved project-relative paths")
        caller, callee = (module_path(value) for value in pair)
        source, target = owner(caller), owner(callee)
        if source is None and target is None:
            continue
        if source != target and (source, target) not in edges:
            raise ValueError(f"forbidden dependency: {caller} -> {callee}")
        if source != target:
            observed += 1
    if edges and not observed:
        raise ValueError("import output did not exercise a declared module dependency")
    return observed
