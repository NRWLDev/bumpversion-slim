from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import sys
import time

from bumpversion_slim import (
    config,
    errors,
)
from bumpversion_slim.bump import BumpVersion
from bumpversion_slim.context import Context
from bumpversion_slim.git import Git

version = importlib.metadata.version("bumpversion_slim")
parser = argparse.ArgumentParser(prog="bumpversion")
parser.add_argument("--version", action="version", version=f"%(prog)s {version}")
parser.add_argument("version_number", help="The desired version number to bump to.")
parser.add_argument("--dry-run", action=argparse.BooleanOptionalAction, help="Don't commit changes, check for errors.")
parser.add_argument(
    "--allow-dirty",
    action=argparse.BooleanOptionalAction,
    help="Don't abort if branch contains uncommitted changes.",
)
parser.add_argument(
    "--allow-missing",
    action=argparse.BooleanOptionalAction,
    help="Don't abort if missing commits on origin.",
)
parser.add_argument(
    "--commit",
    action=argparse.BooleanOptionalAction,
    help="Commit changes made to package, and configured files, after writing.",
)
parser.add_argument("--tag", action=argparse.BooleanOptionalAction, help="Tag changes made after commit.")
parser.add_argument("--verbose", "-v", action="count", default=0, help="Set output verbosity.")


def process_info(info: dict, cfg: config.Config) -> None:
    """Check the repository state is valid for a release, raising GitError if not.

    Run in dry runs too, so a dry run fails wherever a real run would.
    """
    if info["dirty"] and not cfg.allow_dirty:
        msg = "Working directory is not clean. Use `allow_dirty` configuration to ignore."
        raise errors.GitError(msg)

    if info["missing_local"] and not cfg.allow_missing:
        msg = (
            f"Current local branch is missing commits from remote {info['branch']}.\n"
            "Use `allow_missing` configuration to ignore."
        )
        raise errors.GitError(msg)

    if info["missing_remote"] and not cfg.allow_missing:
        msg = (
            f"Current remote branch is missing commits from local {info['branch']}.\n"
            "Use `allow_missing` configuration to ignore."
        )
        raise errors.GitError(msg)

    allowed_branches = cfg.allowed_branches
    if allowed_branches and info["branch"] not in allowed_branches:
        msg = "Current branch not in allowed generation branches."
        raise errors.GitError(msg)


def main() -> None:
    """Bump package version."""
    parsed = parser.parse_args()
    start = time.time()
    context = None

    try:
        cfg = config.read(
            allow_dirty=parsed.allow_dirty,
            allow_missing=parsed.allow_missing,
            commit=parsed.commit,
            tag=parsed.tag,
            verbose=parsed.verbose,
        )
        context = Context(cfg, parsed.verbose)
        _bump(
            context,
            cfg,
            parsed.version_number,
            dry_run=parsed.dry_run,
        )
    except errors.BumpException as ex:
        if context is None:
            # Configuration could not be read, so there is no context to report through.
            print(ex)
        else:
            context.stacktrace()
            context.debug("Run time (error) %fms", (time.time() - start) * 1000)
            context.error(str(ex))
        sys.exit(1)

    context.debug("Run time %fms", (time.time() - start) * 1000)
    sys.exit(0)


def _bump(
    context: Context,
    cfg: config.Config,
    new_version: str,
    *,
    dry_run: bool = False,
) -> None:
    bv = BumpVersion(cfg, new_version, dry_run=dry_run, allow_dirty=cfg.allow_dirty)
    git = Git(context=context, dry_run=dry_run, commit=cfg.commit, tag=cfg.tag)

    process_info(git.get_current_info(), cfg)

    version_tag = cfg.version_string.format(new_version=str(new_version))

    def release_hook(_context: Context, new_version: str) -> list[str]:
        return bv.replace(new_version)

    hooks = [release_hook]
    for hook in cfg.hooks:
        try:
            import_path, hook_func = hook.split(":")
        except ValueError as e:
            msg = "Invalid hook format, expected `path.to.module:hook_func`."
            raise errors.HookError(msg) from e

        try:
            mod = importlib.import_module(import_path)
        except ModuleNotFoundError as e:
            msg = f"Invalid hook module `{import_path}`, not found."
            raise errors.HookError(msg) from e

        try:
            hooks.append(getattr(mod, hook_func))
        except AttributeError as e:
            msg = f"Invalid hook func `{hook_func}`, not found in hook module."
            raise errors.HookError(msg) from e

    paths = cfg.commit_extra
    for hook in hooks:
        hook_paths = hook(context, new_version)
        paths.extend(hook_paths)

    git.commit(cfg.current_version, new_version, version_tag, paths)
