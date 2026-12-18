from __future__ import annotations

import typing as t

import git

from bumpversion_slim import errors

if t.TYPE_CHECKING:
    from bumpversion_slim.context import Context


class Git:
    """VCS implementation for git repositories."""

    def __init__(
        self,
        context: Context,
        *,
        commit: bool = True,
        tag: bool = True,
        dry_run: bool = False,
    ) -> None:
        self.context = context
        self._commit = commit
        self._tag = tag
        self.dry_run = dry_run
        try:
            self.repo = git.Repo()
        except git.exc.InvalidGitRepositoryError as e:
            msg = "No git repository found, please run git init."
            raise errors.GitError(msg) from e

    def get_current_info(self) -> dict[str, str | bool]:
        """Get current state info from git."""
        if self.repo.head.is_detached:
            msg = "HEAD is detached, check out the branch to release from."
            raise errors.GitError(msg)
        branch = self.repo.active_branch.name

        if self._remote_branch_exists(branch):
            try:
                missing_local = any(True for _ in self.repo.iter_commits(f"HEAD..origin/{branch}"))
                missing_remote = any(True for _ in self.repo.iter_commits(f"origin/{branch}..HEAD"))
            except git.GitCommandError as e:
                msg = f"Unable to determine missing commit status: {e}"
                raise errors.GitError(msg) from e
        else:
            # Not pushed yet: nothing to pull, and everything to push.
            missing_local, missing_remote = False, True

        return {
            "missing_local": missing_local,
            "missing_remote": missing_remote,
            "dirty": self.repo.is_dirty(),
            "branch": branch,
        }

    def _remote_branch_exists(self, branch: str) -> bool:
        """Check for the remote tracking branch, without parsing (possibly translated) git error messages."""
        try:
            self.repo.git.rev_parse("--verify", "--quiet", f"refs/remotes/origin/{branch}")
        except git.GitCommandError:
            return False
        return True

    def add_paths(self, paths: list[str]) -> None:
        """Add path to git repository."""
        if self.dry_run:
            self.context.warning("  Would add paths '%s' to Git", "', '".join(paths))
            return
        self.repo.git.add(*paths)

    def commit(self, current: str, new: str, tag: str, paths: list[str] | None = None) -> None:
        """Commit changes to git repository.

        With paths, only those paths are committed: anything else already staged stays staged, out of the release
        commit. Without, the staged changes are committed.
        """
        paths = paths or []

        if paths:
            self.add_paths(paths)

        msg = [
            f"chore(release): Generate {new} release",
            f"Bump version: {current} → {new}",
        ]

        # A blank line separates the subject from the body, as conventional commits require.
        message = "\n\n".join(msg).strip()
        if self.dry_run:
            self.context.warning("  Would commit to Git with message '%s'", message)
            if self._commit and self._tag:
                self.context.warning("  Would tag with version '%s'", tag)
            return

        if not self._commit:
            self.context.warning("  Commit disabled, not committing to Git")
            return

        try:
            self.repo.git.commit("--", *paths, message=message)
        except git.GitCommandError as e:
            msg = f"Unable to commit: {e}"
            raise errors.GitError(msg) from e

        if not self._tag:
            self.context.warning("  Tag disabled, not tagging version '%s'", tag)
            return

        try:
            self.repo.git.tag(tag)
        except git.GitCommandError as e:
            self.revert()
            msg = f"Unable to tag: {e}"
            raise errors.GitError(msg) from e

    def revert(self) -> None:
        """Revert the release commit.

        Undoes the commit and the changes it made, keeping uncommitted changes in the working tree.
        """
        if self.dry_run:
            self.context.warning("Would revert commit in Git")
            return
        try:
            self.repo.git.reset("HEAD~1", keep=True)
        except git.GitCommandError as e:
            msg = f"Unable to revert the release commit: {e}"
            raise errors.GitError(msg) from e
