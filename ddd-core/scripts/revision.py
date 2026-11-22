"""Tie verification and review to the Git revision actually inspected."""

import re
import subprocess
from pathlib import Path


def git(root: Path, *args: str) -> str:
    try:
        result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError("cannot resolve Git evidence in the target project") from exc
    return result.stdout.decode("utf-8", errors="replace").rstrip("\r\n")


def current_commit(root: Path, revision: object, label: str) -> str:
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-fA-F]{7,64}", revision):
        raise ValueError(f"{label} needs the measured or inspected Git commit SHA")
    head = git(root, "rev-parse", "--verify", "HEAD^{commit}")
    if revision.lower() == head:
        return head
    if not head.startswith(revision.lower()) or git(root, "rev-parse", "--verify", revision + "^{commit}") != head:
        raise ValueError(f"{label} differs from HEAD; rerun the checks on the current commit")
    return head


def check_worktree(root: Path, evidence_files: list[str]) -> None:
    # The ledger and evidence written by this run cannot be part of the commit they describe.
    exclusions = [":(exclude,literal)" + path for path in evidence_files]
    changes = git(root, "status", "--porcelain=v1", "--untracked-files=all", "--no-renames", "--",
                  ".", ":(exclude,glob).ddd/reviews/**/*.md", *exclusions)
    if changes:
        raise ValueError(f"working tree differs from the tested commit: {changes.splitlines()[0]}")


def check_modules(root: Path, architecture: dict) -> None:
    modules = {*architecture["contexts"].values(), *architecture["ports"], *architecture["ports"].values()}
    for edge in architecture["dependencies"]:
        modules.update(edge.split(" -> "))
    files = git(root, "ls-files", "-z", "--", *(":(literal)" + m for m in sorted(modules))).split("\0")
    for module in sorted(modules):
        if not any(path == module or path.startswith(module + "/") for path in files):
            raise ValueError(f"confirmed architecture module has no tracked implementation: {module}")
