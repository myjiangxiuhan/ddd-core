"""Exercise the design, implementation, performance and review handoffs in a real Git project."""

import ast
import io
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import yaml

from database_gate_test import DatabaseProject, WORKFLOW
from git_fixture import git

sys.path.insert(0, str(WORKFLOW.parent))
import workflow_gate as gate


class SliceConsistencyTest(DatabaseProject):
    def transition(self, name: str, *extra: str) -> None:
        args = gate.build_parser().parse_args([
            "--state", str(self.state), "--transition", name, "--evidence", "Fixture decision or check.", *extra,
        ])
        state = gate.read_state(self.state)
        gate.apply_transition(state, args, self.state)
        gate.write_state(self.state, state)

    def require(self, target: str) -> None:
        reason = gate.check(gate.read_state(self.state), target, self.project)
        if reason:
            raise ValueError(reason)

    def commit_file(self, path: Path) -> str:
        git(self.project, "add", "--", path.relative_to(self.project).as_posix())
        git(self.project, "commit", "-qm", "Change the fixture")
        return git(self.project, "rev-parse", "HEAD")

    def test_confirmation_reads_real_rules_and_the_users_architecture_choice(self) -> None:
        self.transition("confirm-mainline")
        document = self.design_path.read_text(encoding="utf-8").replace("## Rules", "## 规则")
        for rule_id in ("R2", "R4", "R10"):
            with self.subTest(rule_id=rule_id):
                self.design_path.write_text(document.replace("| R2", "| " + rule_id).replace("| confirmed |", "| 待确认 |"), encoding="utf-8")
                before = self.state.read_bytes()
                with self.assertRaisesRegex(ValueError, rule_id):
                    self.transition("confirm-design")
                self.assertEqual(self.state.read_bytes(), before)
        self.design_path.write_text(document + "\n## Open decisions\n\n| R4 | Storage ownership | 待确认 |\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "R4"):
            self.transition("confirm-design")
        self.design_path.write_text(document.replace("Fetch one entry.", "List entries in the pending state.")
                                    + "\n## Deferred\n\nR10: 待确认\n", encoding="utf-8")
        state = gate.read_state(self.state)
        state["decisions"][0]["source"] = "agent_recommendation"
        gate.write_state(self.state, state)
        with self.assertRaisesRegex(ValueError, "user_decision"):
            self.transition("confirm-design")
        state["decisions"][0]["source"] = "user_decision"
        gate.write_state(self.state, state)
        self.transition("confirm-design")
        with self.assertRaisesRegex(ValueError, "candidate"):
            self.transition("approve-slice", "--slice-id", "other")
        self.transition("approve-slice", "--slice-id", "admin-shell-template")
        self.design_path.write_text(document + "\nchanged rationale\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "changed since confirmation"):
            self.require("delivery")
        self.transition("confirm-design", "--artifact", ".ddd/designs/admin-shell-template.md")
        state = gate.read_state(self.state)
        state["decisions"][0]["answer"] = "A transport handler owns storage."
        with self.assertRaisesRegex(ValueError, "changed since confirmation"):
            gate.confirmed_design(self.project, state)
        state["scope"]["current_slice_candidate"]["status"] = "candidate"
        gate.write_state(self.state, state)
        with self.assertRaisesRegex(ValueError, "status disagrees"):
            self.require("delivery")

    def test_actual_imports_fail_for_a_shortcut_even_when_behavior_passes(self) -> None:
        self.advance_to_technology()
        caller = self.project / "catalog/api/module.py"
        for owner in ("use_case", "storage"):
            (self.project / f"catalog/{owner}/module.py").write_text("def value(): return 7\n", encoding="utf-8")
        for owner, permitted in (("use_case", True), ("storage", False)):
            caller.write_text(f"from catalog.{owner}.module import value\n", encoding="utf-8")
            subprocess.run([sys.executable, "-B", "-c", "from catalog.api.module import value; assert value() == 7"],
                           cwd=self.project, check=True)
            imports = [["catalog/api/module.py", node.module.replace(".", "/") + ".py"]
                       for node in ast.walk(ast.parse(caller.read_text())) if isinstance(node, ast.ImportFrom)]
            result = subprocess.run([sys.executable, str(WORKFLOW), "--state", str(self.state), "--require", "delivery",
                                     "--imports", "-"], input=json.dumps(imports), capture_output=True, text=True)
            self.assertEqual(result.returncode == 0, permitted, result.stdout + result.stderr)
            if not permitted:
                self.assertIn("forbidden dependency", result.stdout)
        architecture = gate.confirmed_design(self.project, gate.read_state(self.state))
        with self.assertRaisesRegex(ValueError, "other/private"):
            gate.check_imports(architecture, [["catalog/api/module.py", "other/private/db.py"]])

    def test_verified_and_reviewed_refactor_must_be_remeasured_and_reinspected(self) -> None:
        self.record_performance()
        self.transition("start-delivery")
        self.transition("verify", "--commit", self.head)
        with self.assertRaisesRegex(ValueError, "independent review"):
            self.require("complete")
        self.transition("pass-review", "--commit", self.head)
        self.require("complete")
        code = self.project / "catalog/storage/module.py"
        code.write_text("# Changed persistence implementation\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "working tree"):
            self.require("complete")
        updated = self.commit_file(code)
        with self.assertRaisesRegex(ValueError, "HEAD"):
            self.transition("reset-slice")
        with self.assertRaisesRegex(ValueError, "baseline.commit"):
            self.transition("verify", "--commit", updated)
        baseline = json.loads(self.baseline_path.read_text())
        baseline["commit"] = updated
        baseline["scenarios"]["list-root-entries"]["p95_ms"] = 999
        self.baseline_path.write_text(json.dumps(baseline))
        with self.assertRaisesRegex(ValueError, "budget failed"):
            self.transition("verify", "--commit", updated)
        baseline["scenarios"]["list-root-entries"]["p95_ms"] = 140
        self.baseline_path.write_text(json.dumps(baseline))
        self.transition("verify", "--commit", updated)
        self.assertEqual(gate.read_state(self.state)["gates"]["review"], "not_started")
        with self.assertRaisesRegex(ValueError, "HEAD"):
            self.transition("pass-review", "--commit", self.head)
        self.transition("pass-review", "--commit", updated)
        baseline["scenarios"]["list-root-entries"]["p95_ms"] = 141
        self.baseline_path.write_text(json.dumps(baseline))
        with self.assertRaisesRegex(ValueError, "evidence has changed"):
            self.require("complete")
        self.transition("verify", "--commit", updated)
        self.transition("pass-review", "--commit", updated)
        self.transition("reset-slice")
        self.assertIsNone(gate.read_state(self.state)["active_slice"])

    def test_verify_rejects_stale_or_forbidden_import_evidence(self) -> None:
        self.record_performance()
        self.transition("start-delivery")
        allowed = [["catalog/api/module.py", "catalog/use_case/module.py"]]
        for commit, imports, expected in [
            ("abcdef0", allowed, "HEAD"),
            (self.head, [["catalog/api/module.py", "catalog/storage/module.py"]], "forbidden dependency"),
        ]:
            with patch("sys.stdin", io.StringIO(json.dumps({"commit": commit, "imports": imports}))):
                with self.assertRaisesRegex(ValueError, expected):
                    self.transition("verify", "--commit", self.head, "--imports", "-")
        with patch("sys.stdin", io.StringIO(json.dumps({"commit": self.head, "imports": allowed}))):
            self.transition("verify", "--commit", self.head, "--imports", "-")
        self.assertIn("1 observed", gate.read_state(self.state)["history"][-1]["evidence"])

    def test_performance_profile_version_drift_and_explicit_contract_correction(self) -> None:
        self.select_database()
        state = gate.read_state(self.state)
        tech = {"id": "project-components", "version": "1", "components": [
            {"kind": "data_access", "id": "pgx", "version": "5"},
            {"kind": "data_access", "id": "sqlc", "version": "1"},
        ]}
        state["technology_profile"] = tech
        gate.write_state(self.state, state)
        contract = yaml.safe_load(self.contract_path.read_text())
        contract["profile"]["id"] = tech["id"]
        self.contract_path.write_text(yaml.safe_dump(contract))
        self.transition("record-performance")
        state = gate.read_state(self.state)
        state["technology_profile"]["components"][0]["version"] = "6"
        gate.write_state(self.state, state)
        with self.assertRaisesRegex(ValueError, "versions changed"):
            self.require("delivery")
        generated = self.sql_command()
        self.assertNotEqual(generated.returncode, 0)
        self.assertIn("versions changed", generated.stdout)
        self.transition("record-performance", "--performance-record", self.contract_path.relative_to(self.project).as_posix())
        self.require("delivery")
        contract["profile"]["database"]["query_layer"] = "pgx"
        self.contract_path.write_text(yaml.safe_dump(contract))
        with self.assertRaisesRegex(ValueError, "query_layer"):
            self.transition("record-performance", "--performance-record", self.contract_path.relative_to(self.project).as_posix())

    def test_query_layer_and_raw_sql_decision_are_scoped_to_the_selected_adapter(self) -> None:
        self.select_database()
        state = gate.read_state(self.state)
        contract = yaml.safe_load(self.contract_path.read_text())
        selected = {"id": "rust-axum-toasty", "version": "1"}
        state["technology_profile"] = selected
        relative = self.contract_path.relative_to(self.project).as_posix()

        def record():
            self.contract_path.write_text(yaml.safe_dump(contract))
            return gate.performance_contract_from_file(self.project, relative, state)

        with self.assertRaisesRegex(ValueError, "application profile"):
            record()
        contract["profile"].update(selected)
        with self.assertRaisesRegex(ValueError, "query_layer"):
            record()
        db = contract["profile"]["database"]
        db.update(driver="toasty-driver-postgresql", query_layer="toasty")
        record()
        state["technology_profile"] = {"id": "project-components", "version": "1",
                                       "components": [{"kind": "data_access", "id": "toasty", "version": "0.11.0"}]}
        contract["profile"]["id"] = "project-components"
        db["query_layer"] = "raw-sql"
        with self.assertRaisesRegex(ValueError, "query_layer"):
            record()
        db["query_layer"] = "toasty"
        query = contract["sql"][0]
        query.update(implementation="raw_sql", decision=contract["decisions"][0]["id"])
        with self.assertRaisesRegex(ValueError, "query-specific"):
            record()
        exception = dict(contract["decisions"][0], id="list-exception", query_id="another-query", adapter="catalog/storage")
        query["decision"] = exception["id"]
        contract["decisions"].append(exception)
        with self.assertRaisesRegex(ValueError, "query-specific"):
            record()
        exception.update(query_id=query["id"], adapter="catalog/api")
        with self.assertRaisesRegex(ValueError, "confirmed adapter"):
            record()
        exception.update(adapter="catalog/storage", answer="Use the native projection for this query.", evidence="Fixture approval.")
        record()

    def test_large_baseline_requires_smoke_on_the_same_harness_commit_and_scenarios(self) -> None:
        self.select_database()
        contract = yaml.safe_load(self.contract_path.read_text())
        contract["workload"]["dataset"]["rows"] = 1_000_000
        self.contract_path.write_text(yaml.safe_dump(contract))
        head = self.commit_file(self.contract_path)
        self.transition("record-performance")
        state = gate.read_state(self.state)
        with self.assertRaisesRegex(ValueError, "small harness smoke"):
            self.require("baseline")
        path = self.baseline_path.with_suffix(".smoke.json")
        smoke = {"commit": head, "contract_digest": state["performance_contract"]["digest"], "seam": contract["seam"],
                 "dataset_rows": 100, "status": "passed", "harness": "bench.py", "scenarios": {"list-root-entries": 3}}
        for change in [{"commit": self.head}, {"dataset_rows": 1_000_000}, {"status": "failed"},
                       {"scenarios": {}}, {"harness": "missing.py"}, {"contract_digest": "stale"}]:
            with self.subTest(change=change):
                path.write_text(json.dumps({**smoke, **change}))
                with self.assertRaises(ValueError):
                    self.require("baseline")
        path.write_text(json.dumps(smoke))
        self.require("baseline")
        self.transition("start-delivery")
        baseline = dict(json.loads(self.baseline_path.read_text()), commit=head, harness="bench.py")
        self.baseline_path.write_text(json.dumps(baseline))
        with self.assertRaisesRegex(ValueError, "dataset_rows"):
            self.transition("verify", "--commit", head)
        baseline.update(dataset_rows=1_000_000, harness="different.py")
        self.baseline_path.write_text(json.dumps(baseline))
        with self.assertRaisesRegex(ValueError, "baseline.harness"):
            self.transition("verify", "--commit", head)
        baseline["harness"] = "bench.py"
        self.baseline_path.write_text(json.dumps(baseline))
        self.transition("verify", "--commit", head)


if __name__ == "__main__":
    import unittest
    unittest.main()
