from __future__ import annotations

import io
import re
import sys
import traceback
import typing as t
from enum import IntEnum

if t.TYPE_CHECKING:
    from bumpversion_slim.config import Config

# Lines that only mark the failing expression (`^^^^`, `~~~^^^`), added to tracebacks since Python 3.11.
_CARET_LINE = re.compile(r"^[ \t]*[~^]+[ \t]*\n", re.MULTILINE)


class Verbosity(IntEnum):
    """Verbosity levels."""

    quiet = 0
    verbose1 = 1
    verbose2 = 2
    verbose3 = 3


class Context:
    """Global context class."""

    def __init__(self, config: Config, verbose: int = 0) -> None:
        self.config = config
        self._verbose = verbose
        self._indent = 0

    def reset(self) -> None:
        """Reset context messaging indentation."""
        self._indent = 0

    def indent(self) -> None:
        """Indent context messaging."""
        self._indent += 1

    def dedent(self) -> None:
        """Dedent context messaging."""
        self._indent = max(0, self._indent - 1)

    def _echo(self, message: str, *args: object, **kwargs: object) -> None:  # noqa: ARG002
        """Echo to the console."""
        message = message % args
        print(f"{'  ' * self._indent}{message}")

    def error(self, message: str, *args: object, **kwargs: object) -> None:
        """Echo to the console."""
        self._echo(message, *args, **kwargs)

    def warning(self, message: str, *args: object, **kwargs: object) -> None:
        """Echo to the console for -v."""
        if self._verbose > Verbosity.quiet:
            self._echo(message, *args, **kwargs)

    def info(self, message: str, *args: object, **kwargs: object) -> None:
        """Echo to the console for -vv."""
        if self._verbose > Verbosity.verbose1:
            self._echo(message, *args, **kwargs)

    def debug(self, message: str, *args: object, **kwargs: object) -> None:
        """Echo to the console for -vvv."""
        if self._verbose > Verbosity.verbose2:
            self._echo(message, *args, **kwargs)

    def stacktrace(self) -> None:
        """Echo exceptions to console for -vvv."""
        if self._verbose > Verbosity.verbose2:
            t, v, tb = sys.exc_info()
            sio = io.StringIO()
            traceback.print_exception(t, v, tb, None, sio)
            s = sio.getvalue()
            s = _CARET_LINE.sub("", s)
            sio.close()
            self._echo(s)
