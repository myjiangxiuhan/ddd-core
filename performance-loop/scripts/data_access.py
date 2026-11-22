"""Match a query contract to the application's selected data-access roles."""

from pathlib import Path

import yaml


CATALOG = Path(__file__).resolve().parents[2] / "adapter-kit"


def definition(root: Path, kind: str, key: str) -> dict:
    if not isinstance(key, str) or not key or Path(key).name != key or ":" in key:
        raise ValueError("invalid data-access catalog id")
    path = root / ".ddd" / f"adapter-{kind}" / f"{key}.yaml"
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"data-access definition escapes project: {key}")
    if not path.is_file():
        path = CATALOG / kind / f"{key}.yaml"
    if not path.is_file():
        return {}
    result = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    if not isinstance(result, dict) or result.get("id") != key:
        raise ValueError(f"invalid data-access catalog entry: {key}")
    return result


def check_data_access(root: Path, contract: dict, technology: dict, architecture: dict) -> None:
    profile = contract["profile"]
    if profile["id"] != technology.get("id") or str(profile["version"]) != str(technology.get("version")):
        raise ValueError("performance contract application profile differs from selected technology_profile")
    if "components" in technology:
        ids = [item["id"] for item in technology["components"] if item.get("kind") == "data_access"]
    else:
        preset = definition(root, "profiles", profile["id"])
        ids = preset.get("data_access", [])
        if preset.get("driver"):
            ids = [preset["driver"]["name"]]
        elif not ids and isinstance(preset.get("database"), str):
            ids = preset["database"].split("+")
        if str(preset.get("version")) != str(profile["version"]) or not ids:
            raise ValueError("preset has no matching data-access mapping; record independent data_access components")
    drivers = {}
    dedicated_queries = set()
    for key in ids:
        component = definition(root, "components", key)
        roles = component.get("access_roles", ["driver", "query_layer"])
        query_layers = set()
        if "query_layer" in roles:
            query_layers.add(key)
            if component.get("query_model"):
                query_layers.add(component["query_model"])
        if "driver" in roles:
            drivers[key] = query_layers
            if component.get("package"):
                drivers[component["package"]] = query_layers
        else:
            dedicated_queries.update(query_layers)
    db = profile["database"]
    if db["driver"] not in drivers or db["query_layer"] not in (dedicated_queries or drivers[db["driver"]]):
        raise ValueError("performance contract driver/query_layer differs from selected data_access components")
    for query in contract.get("sql", []):
        implementation = query.get("implementation", "selected")
        if implementation == "selected":
            continue
        if implementation != "raw_sql":
            raise ValueError(f"unknown query implementation: {implementation}")
        decision = next((d for d in contract["decisions"] if d.get("id") == query.get("decision")
                         and d.get("query_id") == query["id"] and d.get("source") == "user_decision"), {})
        if not decision.get("answer") or not decision.get("evidence") or decision.get("adapter") not in architecture["ports"].values():
            raise ValueError(f"raw_sql for {query['id']} needs a query-specific user decision naming a confirmed adapter")
