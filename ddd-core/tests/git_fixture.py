"""Real, isolated revisions for tests that claim verification or review."""

import subprocess
import tempfile
import time
from pathlib import Path


class GitFixtureDirectory(tempfile.TemporaryDirectory):
    """Allow a Windows process to release its last handle on a test checkout."""

    def cleanup(self) -> None:
        for delay in (0.1, 0.2, 0.5, 1, 2):
            try:
                super().cleanup()
                return
            except PermissionError as exc:
                if getattr(exc, "winerror", None) != 32:
                    raise
                time.sleep(delay)
        super().cleanup()


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
         "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={root / '.git' / 'no-hooks'}", *args],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def init_git(root: Path) -> str:
    git(root, "init", "-q")
    git(root, "add", "-f", ".")
    git(root, "commit", "-qm", "Fixture project")
    return git(root, "rev-parse", "HEAD")
