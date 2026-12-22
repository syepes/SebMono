"""Freeze the staged tree for a release, keeping local edits out of its commit."""

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from sebmono.build.publication import RELEASE_FILES


def git(root: Path, *args: str, index: Path | None = None) -> str:
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    result = subprocess.run(
        ["git", *args], cwd=root, env=env, capture_output=True, encoding="utf-8"
    )
    if result.returncode:
        raise ValueError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout


def preflight(root: Path, version: str, publish: bool) -> None:
    tag = f"v{version}"
    if Path(git(root, "rev-parse", "--show-toplevel").strip()).resolve() != root:
        raise ValueError("Run from the SebMono Git checkout")
    if git(root, "ls-files", "--unmerged"):
        raise ValueError("Resolve merge conflicts before preparing a release")
    if git(root, "tag", "--list", tag):
        raise ValueError(f"Tag {tag} already exists locally")
    if publish:
        if git(root, "branch", "--show-current").strip() != "main":
            raise ValueError("Publish from main")
        if git(root, "ls-remote", "--tags", "origin", f"refs/tags/{tag}"):
            raise ValueError(f"Tag {tag} already exists on origin")


@dataclass(frozen=True)
class Snapshot:
    root: Path
    head: str
    staged: str

    @classmethod
    def capture(cls, root: Path):
        return cls(
            root,
            git(root, "rev-parse", "HEAD").strip(),
            git(root, "ls-files", "--stage", "-z"),
        )

    def check(self) -> None:
        if self != Snapshot.capture(self.root):
            raise ValueError("HEAD or staged files changed. Run release again.")

    def checkout(self, work: Path, index: Path) -> None:
        tree = git(self.root, "write-tree").strip()
        self.check()
        git(self.root, "read-tree", tree, index=index)
        git(
            self.root,
            "checkout-index",
            "--all",
            f"--prefix={work.as_posix()}/",
            index=index,
        )

    def verified_tree(self, work: Path, index: Path) -> str:
        # Compute the expected tree independently of the real working files.
        git(self.root, f"--work-tree={work}", "add", "--", *RELEASE_FILES, index=index)
        expected = git(self.root, "write-tree", index=index).strip()
        if expected == git(self.root, "rev-parse", "HEAD^{tree}").strip():
            raise ValueError("No changes to commit for this release")
        return expected

    def publish(self, version: str, expected: str) -> None:
        self.check()
        git(self.root, "add", "--", *RELEASE_FILES)
        if git(self.root, "write-tree").strip() != expected:
            raise ValueError("Staged content differs from the verified release")
        tag = f"v{version}"
        message = f"SebMono {version}"
        print(git(self.root, "commit", "-m", message), end="")
        commit = git(self.root, "rev-parse", "HEAD").strip()
        if git(self.root, "rev-parse", f"{commit}^{{tree}}").strip() != expected:
            raise ValueError(
                "Commit differs from verified release. No tag was created."
            )
        git(self.root, "tag", "-a", tag, commit, "-m", message)
        try:
            git(
                self.root,
                "push",
                "--atomic",
                "origin",
                f"{commit}:refs/heads/main",
                f"refs/tags/{tag}",
            )
        except ValueError as exc:
            raise ValueError(
                f"{exc}\nLocal commit {commit} and tag {tag} retained. Check origin before retrying the atomic push."
            ) from exc
        print(
            f"Pushed {commit} and {tag} to origin. Check GitHub Actions for publication."
        )
