"""Minimal git wrapper for isolated component worktrees."""

import subprocess
from pathlib import Path


def _git(repo_dir: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo_dir), *args],
        text=True,
        capture_output=True,
        check=True,
    )
    return proc.stdout.strip()


class Worktree:
    """Controls a single independent git worktree (e.g., target/ or ledger/)."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def head(self) -> str:
        return _git(self.path, "rev-parse", "--short", "HEAD")

    def commit_all(self, message: str) -> str:
        _git(self.path, "add", "-A")
        _git(self.path, "commit", "-m", message)
        return self.head()

    def discard(self) -> None:
        _git(self.path, "reset", "--hard", "HEAD")
        _git(self.path, "clean", "-fd")
