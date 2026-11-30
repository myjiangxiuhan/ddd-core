#!/usr/bin/env python3
"""检查技能包结构。"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

YAML_KEYS = ("interface:", "default_prompt:", "allow_implicit_invocation:")
EXPECTED = ("setup", "grilling", "domain", "skeleton", "slices", "ui", "deliver", "improve", "retro", "research", "handoff", "diagnosing-bugs", "writing-for-agents", "code-review", "govern")


def skill_errors(root: Path) -> list[str]:
    skills = sorted(p for p in root.iterdir() if (p / "SKILL.md").is_file())
    errors = [] if {p.name for p in skills} == set(EXPECTED) else [
        f"阶段技能清单不符，应为 {', '.join(EXPECTED)}"]
    for d in skills:
        text = (d / "SKILL.md").read_text(encoding="utf-8")
        head = re.match(r"---\n(.*?)\n---", text, re.S)
        if not head:
            errors.append(f"{d}/SKILL.md: 缺 frontmatter")
            continue
        for key in ("name", "description"):
            if not re.search(rf"^{key}:\s*\S", head.group(1), re.M):
                errors.append(f"{d}/SKILL.md: 缺 {key}")
        if not re.search(rf"^name:\s*{re.escape(d.name)}\s*$", head.group(1), re.M):
            errors.append(f"{d}/SKILL.md: name 必须等于目录名")
        meta = d / "agents" / "openai.yaml"
        if not meta.is_file():
            errors.append(f"{d}: 缺 agents/openai.yaml")
            continue
        y = meta.read_text(encoding="utf-8")
        errors += [f"{meta}: 缺 {k}" for k in YAML_KEYS if k not in y]
    return errors


def self_check() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in EXPECTED:
            d = root / name
            (d / "agents").mkdir(parents=True)
            (d / "SKILL.md").write_text(
                f"---\nname: {d.name}\ndescription: d\n---\n", encoding="utf-8")
            (d / "agents" / "openai.yaml").write_text(
                "interface:\n  default_prompt: x\npolicy:\n  allow_implicit_invocation: true\n", encoding="utf-8")
        assert not skill_errors(root), skill_errors(root)
        (root / EXPECTED[0] / "SKILL.md").write_text(
            "---\nname: wrong\ndescription: d\n---\n", encoding="utf-8")
        assert any("name" in e for e in skill_errors(root))
    print("self-check passed")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--self-check", action="store_true")
    args = parser.parse_args()
    if args.self_check:
        return self_check()
    errors = skill_errors(args.root.resolve())
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    print(f"{'failed' if errors else 'passed'}: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
