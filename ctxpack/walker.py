import os
from dataclasses import dataclass


@dataclass
class FileCandidate:
    path: str
    abs_path: str
    size_bytes: int
    depth: int
    extension: str


NOISE_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "__pycache__",
    ".venv", "venv", "vendor", "dist", "build", ".pytest_cache",
    ".mypy_cache", "target", ".next", ".idea", ".vscode",
}


def is_noise_dir(name: str) -> bool:
    return name in NOISE_DIRS or name.endswith(".egg-info")


def walk(root: str) -> list[FileCandidate]:
    candidates: list[FileCandidate] = []
    root = os.path.abspath(root)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        dirnames[:] = [d for d in dirnames if not is_noise_dir(d)]
        filenames.sort()
        rel_dir = os.path.relpath(dirpath, root)
        depth = 0 if rel_dir == "." else rel_dir.count(os.sep) + 1
        for fname in filenames:
            fpath = os.path.join(dirpath, fname)
            try:
                st = os.stat(fpath)
            except OSError:
                continue
            rel_path = os.path.relpath(fpath, root).replace(os.sep, "/")
            _, ext = os.path.splitext(fname)
            candidates.append(
                FileCandidate(
                    path=rel_path,
                    abs_path=fpath,
                    size_bytes=st.st_size,
                    depth=depth,
                    extension=ext.lower(),
                )
            )
    candidates.sort(key=lambda c: (c.depth, c.path))
    return candidates
