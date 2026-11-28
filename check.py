#!/usr/bin/env python3
"""检查技能包结构（默认）或一个切片契约。"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

SECTIONS = ("## 验收场景", "## 视图状态", "## 不变量", "## 测试")
YAML_KEYS = ("interface:", "default_prompt:", "allow_implicit_invocation:")
EXPECTED = ("grilling", "domain", "skeleton", "slices", "ui", "deliver", "improve", "retro")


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


def slice_errors(path: Path) -> list[str]:
    contract, test = path / "contract.md", path / "test.md"
    errors = [f"{p}: 缺文件" for p in (contract, test) if not p.is_file()]
    if errors:
        return errors
    c, t = contract.read_text(encoding="utf-8"), test.read_text(encoding="utf-8")
    errors += [f"{contract}: 缺 {s}" for s in SECTIONS if s not in c]
    if "confirmed" not in c:
        errors.append(f"{contract}: 状态未标 confirmed")
    invariants = re.findall(r"^\|\s*(R\d+)", c, re.M)
    if not invariants:
        errors.append(f"{contract}: 没有 R# 不变量")
    errors += [f"{test}: 未覆盖 {r}" for r in invariants if not re.search(rf"\b{r}\b", t)]
    if not re.search(r"`[^`]*(test|pytest|vitest|jest)\b[^`]*`", t, re.I):
        errors.append(f"{test}: 没有可执行测试命令")
    return errors


def self_check() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in EXPECTED:
            d = root / name
            (d / "agents").mkdir(parents=True)
            (d / "SKILL.md").write_text(
                f"---\nname: {d.name}\ndescription: d\n---\n\n## 硬停止\n", encoding="utf-8")
            (d / "agents" / "openai.yaml").write_text(
                "interface:\n  default_prompt: x\npolicy:\n  allow_implicit_invocation: true\n", encoding="utf-8")
        assert not skill_errors(root), skill_errors(root)
        s = root / "s"
        s.mkdir()
        (s / "contract.md").write_text(
            "状态: confirmed\n## 验收场景\n| A1 |\n## 视图状态\nx\n## 不变量\n| R1 |\n## 测试\nx",
            encoding="utf-8")
        (s / "test.md").write_text("`pytest -q`\nR1\n", encoding="utf-8")
        assert not slice_errors(s), slice_errors(s)
        (s / "test.md").write_text("`pytest -q`\n", encoding="utf-8")
        assert any("R1" in e for e in slice_errors(s))
    print("self-check passed")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--slice", type=Path, action="append")
    parser.add_argument("--self-check", action="store_true")
    args = parser.parse_args()
    if args.self_check:
        return self_check()
    errors = skill_errors(args.root.resolve())
    for path in args.slice or []:
        errors += slice_errors(path)
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    print(f"{'failed' if errors else 'passed'}: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
