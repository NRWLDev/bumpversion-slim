from __future__ import annotations

import logging
import typing as t
from dataclasses import dataclass
from pathlib import Path

from bumpversion_slim import errors

if t.TYPE_CHECKING:
    from bumpversion_slim.config import Config

logger = logging.getLogger(__name__)

# Files are read and written as UTF-8 with newline="", so non-ASCII text and line endings come through unchanged
# whatever the platform and locale.
_ENCODING = "utf-8"
_STAGED_SUFFIX = ".bumpversion-staged"

T = t.TypeVar("T", bound="BumpVersion")


@dataclass
class ModifyFile:
    """Configured file for modification."""

    filename: str
    path: Path
    patterns: list[str]

    @property
    def staged_path(self) -> Path:
        """Staging file the updated contents are written to, before replacing the original."""
        return Path(f"{self.path}{_STAGED_SUFFIX}")

    def update(self, current: str, new: str, *, dry_run: bool) -> tuple[Path, Path]:
        """Write the file with configured patterns applied to a staging file beside it.

        Returns the original and staging file paths.
        """
        try:
            with self.path.open(encoding=_ENCODING, newline="") as f:
                contents = f.read()
        except FileNotFoundError as e:
            msg = f"Configured file not found '{self.filename}'."
            raise errors.VersionError(msg) from e

        for pattern in self.patterns:
            try:
                search, replace = pattern.format(version=current), pattern.format(version=new)
            except KeyError as e:
                msg = f"Incorrect pattern '{pattern}' for '{self.filename}'."
                raise errors.VersionError(msg) from e

            if search == replace:
                msg = f"Pattern '{pattern}' generated no change for '{self.filename}'."
                raise errors.VersionError(msg)

            new_contents = contents.replace(search, replace)
            if new_contents == contents:
                msg = f"No change for '{self.filename}', ensure pattern '{pattern}' is correct."
                raise errors.VersionError(msg)
            contents = new_contents

        staged = self.staged_path
        if not dry_run:
            with staged.open("w", encoding=_ENCODING, newline="") as f:
                f.write(contents)

        return (self.path, staged)


class BumpVersion:  # noqa: D101
    def __init__(self, cfg: Config, new: str = "", *, allow_dirty: bool = False, dry_run: bool = False) -> None:
        self.allow_dirty = allow_dirty
        self.dry_run = dry_run
        self.config = cfg
        self.new = new

    def replace(self, version: str) -> list[str]:  # noqa: D102
        cwd = Path.cwd()
        files_to_modify = {
            "pyproject.toml": ModifyFile("pyproject.toml", cwd / "pyproject.toml", ['current_version = "{version}"']),
        }
        for file in self.config.files:
            mf = files_to_modify.get(file["filename"], ModifyFile(file["filename"], cwd / file["filename"], []))
            mf.patterns.append(file.get("pattern", "{version}"))
            files_to_modify[file["filename"]] = mf

        try:
            staged_files = [
                file.update(self.config.current_version, version, dry_run=self.dry_run)
                for file in files_to_modify.values()
            ]
        except Exception:
            if not self.dry_run:
                for file in files_to_modify.values():
                    file.staged_path.unlink(missing_ok=True)
            raise

        if not self.dry_run:
            self._apply(staged_files)

        return sorted({mf.filename for mf in files_to_modify.values()})

    @staticmethod
    def _apply(staged_files: list[tuple[Path, Path]]) -> None:
        """Move every staging file over its original, restoring the originals if any move fails."""
        replaced: list[tuple[Path, bytes]] = []
        try:
            for original, staged in staged_files:
                contents = original.read_bytes()
                # Atomic (os.replace): the original is either untouched or fully replaced.
                staged.replace(original)
                replaced.append((original, contents))
        except Exception:
            for original, contents in replaced:
                original.write_bytes(contents)
            for _original, staged in staged_files:
                staged.unlink(missing_ok=True)
            raise
