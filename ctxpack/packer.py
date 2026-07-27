import os
from ctxpack.ranker import ScoredFile
from ctxpack.tokenizer import count_tokens
from ctxpack.types import PackedFile, PackResult

TRUNCATION_MARKER = '\n... [truncated: showing first and last portions, {total_lines} total lines] ...\n'

_LANG_MAP = {
    ".py": "python", ".js": "javascript", ".ts": "typescript",
    ".go": "go", ".rs": "rust", ".java": "java",
    ".c": "c", ".cpp": "cpp", ".md": "markdown",
    ".json": "json", ".toml": "toml", ".yaml": "yaml",
    ".yml": "yaml", ".ini": "ini", ".cfg": "ini",
    ".txt": "text", ".rst": "rst", ".html": "html",
    ".css": "css", ".sh": "bash", ".bat": "bat",
    ".ps1": "powershell", ".sql": "sql",
}


def _detect_language(ext: str) -> str:
    return _LANG_MAP.get(ext, "")


def estimate_header_cost(task: str, budget: int = 0) -> int:
    sample = (
        f"# ctxpack bundle\n"
        f"# Task: {task}\n"
        f"# Budget: {budget} tokens | Used: {budget} tokens\n"
        f"# Generated: 2026-12-31T23:59:59.999999+00:00\n"
        f"\n"
    )
    return count_tokens(sample) + 4


def estimate_per_file_overhead(path: str, tokens: int) -> int:
    ext = os.path.splitext(path)[1].lower()
    lang = _detect_language(ext)
    sample = f"## File: {path}\n<!-- tokens: {tokens} -->\n```{lang}\nCONTENT\n```\n\n---\n\n"
    return count_tokens(sample)


def _head_tail_slice(content: str, slice_budget: int) -> tuple[str, int]:
    lines = content.splitlines(keepends=True)
    if not lines:
        return "", 0
    total_lines = len(lines)
    half_budget = slice_budget // 2
    head_lines: list[str] = []
    head_tokens = 0
    for line in lines:
        t = count_tokens(line)
        if head_tokens + t > half_budget:
            break
        head_lines.append(line)
        head_tokens += t
    tail_lines: list[str] = []
    tail_tokens = 0
    for line in reversed(lines):
        t = count_tokens(line)
        if tail_tokens + t > half_budget:
            break
        tail_lines.insert(0, line)
        tail_tokens += t
    marker = TRUNCATION_MARKER.format(total_lines=total_lines)
    marker_tokens = count_tokens(marker)
    combined = "".join(head_lines) + marker + "".join(tail_lines)
    combined_tokens = head_tokens + marker_tokens + tail_tokens
    return combined, combined_tokens


def pack(scored_files: list[ScoredFile], budget: int, task: str = "") -> PackResult:
    packed: list[PackedFile] = []
    skipped: list[tuple[str, str]] = []
    header_cost = estimate_header_cost(task, budget)
    remaining = budget - header_cost

    for sf in scored_files:
        if remaining < 0:
            skipped.append((sf.path, "insufficient budget remaining"))
            continue
        try:
            with open(sf.abs_path, "r", errors="replace") as f:
                content = f.read()
        except OSError as e:
            skipped.append((sf.path, f"unreadable: {type(e).__name__}"))
            continue
        file_tokens = count_tokens(content)
        overhead = estimate_per_file_overhead(sf.path, file_tokens)
        total_cost = file_tokens + overhead
        if total_cost <= remaining:
            packed.append(
                PackedFile(
                    path=sf.path,
                    content=content,
                    tokens=file_tokens,
                    truncated=False,
                    truncation_note="",
                )
            )
            remaining -= total_cost
        elif remaining < 50:
            skipped.append((sf.path, "insufficient budget remaining"))
        elif file_tokens <= 3 * remaining:
            sliced_content, sliced_tokens = _head_tail_slice(
                content, min(remaining - overhead, file_tokens)
            )
            total_sliced = sliced_tokens + overhead
            if total_sliced <= remaining:
                packed.append(
                    PackedFile(
                        path=sf.path,
                        content=sliced_content,
                        tokens=sliced_tokens,
                        truncated=True,
                        truncation_note=f"truncated: {file_tokens} tokens reduced to {sliced_tokens}",
                    )
                )
                remaining -= total_sliced
            else:
                skipped.append((sf.path, "insufficient budget remaining"))
        else:
            skipped.append(
                (sf.path, f"too large: {file_tokens} tokens, only {remaining} remaining")
            )
    return PackResult(packed=packed, skipped=skipped)
