import re
from dataclasses import dataclass
from ctxpack.walker import FileCandidate


PRIORITY_TABLE: list[tuple[re.Pattern, float]] = [
    (re.compile(r"^(main|__main__|__init__)\.\w+$"), 100.0),
    (re.compile(r"^index\."), 100.0),
    (re.compile(r"^app\."), 100.0),
    (re.compile(r"^server\."), 100.0),
    (re.compile(r"\.(md|rst|txt)$"), 90.0),
    (re.compile(r"\.(py|js|ts|go|rs|java|c|cpp)$"), 70.0),
    (re.compile(r"\.(json|toml|yaml|yml|ini|cfg)$"), 40.0),
]

DEFAULT_PRIORITY = 20.0


def _priority_score(fname: str) -> float:
    for pat, score in PRIORITY_TABLE:
        if pat.search(fname):
            return score
    return DEFAULT_PRIORITY


def _tokenize(s: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z_]\w*", s.lower()))


def _filename_score(path: str, task_tokens: set[str]) -> float:
    if not task_tokens:
        return 0.0
    parts = re.split(r"[/\\_.]", path.lower())
    matches = sum(1 for t in task_tokens if any(t in p for p in parts))
    return matches / len(task_tokens)


def _content_score(fpath: str, task_tokens: set[str], total_words: int) -> float:
    if not task_tokens or total_words == 0:
        return 0.0
    try:
        with open(fpath, "r", errors="replace") as f:
            content = []
            for i, line in enumerate(f):
                if i >= 200:
                    break
                content.append(line)
        text = " ".join(content).lower()
    except OSError:
        return 0.0
    matches = sum(1 for t in task_tokens if t in text)
    return matches / len(task_tokens) * min(1.0, total_words / 1000)


@dataclass
class ScoredFile:
    path: str
    abs_path: str
    score: float
    priority_class: str
    size_bytes: int
    depth: int


def rank(files: list[FileCandidate], task: str) -> list[ScoredFile]:
    task_tokens = _tokenize(task)
    scored: list[ScoredFile] = []
    for fc in files:
        fname = fc.path.split("/")[-1]
        priority = _priority_score(fname)
        fscore = _filename_score(fc.path, task_tokens)
        cscore = _content_score(fc.abs_path, task_tokens, fc.size_bytes)
        total = (fscore * 0.3 + cscore * 0.5 + (priority / 100.0) * 0.2) * 100
        priority_class = "data/other"
        for pat, val in PRIORITY_TABLE:
            if pat.search(fname):
                if val == 100:
                    priority_class = "entry point"
                elif val == 90:
                    priority_class = "spec/docs"
                elif val == 70:
                    priority_class = "source code"
                elif val == 40:
                    priority_class = "config"
                break
        scored.append(
            ScoredFile(
                path=fc.path,
                abs_path=fc.abs_path,
                score=round(total, 2),
                priority_class=priority_class,
                size_bytes=fc.size_bytes,
                depth=fc.depth,
            )
        )
    scored.sort(key=lambda s: (-s.score, s.depth, s.path))
    return scored
