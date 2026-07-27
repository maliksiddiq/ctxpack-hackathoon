from dataclasses import dataclass


@dataclass
class PackedFile:
    path: str
    content: str
    tokens: int
    truncated: bool
    truncation_note: str


@dataclass
class PackResult:
    packed: list[PackedFile]
    skipped: list[tuple[str, str]]
