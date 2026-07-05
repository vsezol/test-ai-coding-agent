"""Filesystem sandboxing shared by every file tool.

The agent must never be able to touch anything outside its working directory.
Centralising the check here means there is a single, auditable place enforcing
that invariant instead of four near-identical copies.
"""

import os


class PathOutsideWorkingDirectory(Exception):
    """Raised when a requested path resolves outside the working directory."""


def resolve_within_working_dir(working_directory: str, path: str) -> str:
    """Resolve `path` against `working_directory` and confirm it stays inside.

    Returns the absolute, normalised target path. Raises
    PathOutsideWorkingDirectory if the resolved path escapes the sandbox
    (e.g. via `..` traversal or an absolute path).
    """
    working_dir_abs = os.path.abspath(working_directory)
    target = os.path.normpath(os.path.join(working_dir_abs, path))

    if os.path.commonpath([working_dir_abs, target]) != working_dir_abs:
        raise PathOutsideWorkingDirectory(path)

    return target
