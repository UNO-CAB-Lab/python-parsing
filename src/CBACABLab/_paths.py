import os
import stat
from pathlib import Path


def _resolve_path(path):
    return Path(path).expanduser().resolve()


def _require_path(path, description, directory=False):
    resolved = _resolve_path(path)
    try:
        mode = resolved.stat().st_mode
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"{description} not found: {resolved}") from exc
    if directory and not stat.S_ISDIR(mode):
        raise NotADirectoryError(f"{description} is not a directory: {resolved}")
    if not directory and not stat.S_ISREG(mode):
        raise ValueError(f"{description} is not a file: {resolved}")
    return resolved


def _database_target(database):
    target = os.fspath(database)
    if isinstance(target, str) and (target in ("", ":memory:") or target.startswith("file:")):
        return target
    return _resolve_path(target)
