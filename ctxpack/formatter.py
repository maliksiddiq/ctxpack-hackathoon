import os
from datetime import datetime, timezone
from ctxpack.types import PackedFile


def _detect_language(ext: str) -> str:
    lang_map = {
        ".py": "python", ".js": "javascript", ".ts": "typescript",
        ".go": "go", ".rs": "rust", ".java": "java",
        ".c": "c", ".cpp": "cpp", ".md": "markdown",
        ".json": "json", ".toml": "toml", ".yaml": "yaml",
        ".yml": "yaml", ".ini": "ini", ".cfg": "ini",
        ".txt": "text", ".rst": "rst", ".html": "html",
        ".css": "css", ".sh": "bash", ".bat": "bat",
        ".ps1": "powershell", ".sql": "sql",
    }
    return lang_map.get(ext, "")


def _build_tree_str(paths: list[str]) -> str:
    tree_lines: list[str] = []
    seen_dirs: set[str] = set()
    for p in sorted(paths):
        parts = p.split("/")
        for i in range(len(parts)):
            prefix = parts[: i + 1]
            dir_path = "/".join(prefix)
            if i < len(parts) - 1 and dir_path not in seen_dirs:
                indent = "  " * i
                tree_lines.append(f"{indent}{prefix[i]}/")
                seen_dirs.add(dir_path)
            elif i == len(parts) - 1:
                indent = "  " * i
                tree_lines.append(f"{indent}{prefix[i]}")
    return "\n".join(tree_lines)


def format_bundle(
    task: str,
    budget: int,
    used: int,
    packed_files: list[PackedFile],
    all_paths: list[str],
    tree_enabled: bool,
    tree_str: str,
) -> str:
    if "SOURCE_DATE_EPOCH" in os.environ:
        ts = datetime.fromtimestamp(
            int(os.environ["SOURCE_DATE_EPOCH"]), tz=timezone.utc
        )
    else:
        ts = datetime.now(timezone.utc)
    timestamp = ts.isoformat()
    lines = [
        f"# ctxpack bundle",
        f"# Task: {task}",
        f"# Budget: {budget} tokens | Used: {used} tokens",
        f"# Generated: {timestamp}",
        "",
    ]
    if tree_enabled and tree_str:
        lines.append("## Project Structure")
        lines.append("")
        lines.append(tree_str)
        lines.append("")
        lines.append("---")
        lines.append("")
    for pf in packed_files:
        ext = os.path.splitext(pf.path)[1].lower()
        lang = _detect_language(ext)
        lines.append(f"## File: {pf.path}")
        lines.append(f"<!-- tokens: {pf.tokens} -->")
        lines.append(f"```{lang}")
        lines.append(pf.content.rstrip("\n"))
        lines.append("```")
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def generate_tree(paths: list[str]) -> str:
    return _build_tree_str(paths)
