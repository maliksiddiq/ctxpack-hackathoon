import json
from ctxpack.types import PackedFile


def build_manifest(
    budget: int,
    used: int,
    packed: list[PackedFile],
    excluded: list[tuple[str, str]],
) -> dict:
    included = []
    for pf in packed:
        included.append(
            {
                "path": pf.path,
                "tokens": pf.tokens,
                "reason": "high relevance score"
                if not pf.truncated
                else f"high relevance, {pf.truncation_note}",
            }
        )
    excluded_list = [
        {"path": path, "reason": reason} for path, reason in excluded
    ]
    return {
        "budget": budget,
        "used": used,
        "included": included,
        "excluded": excluded_list,
    }


def manifest_to_json(manifest: dict) -> str:
    return json.dumps(manifest, indent=2)


def summary_line(included: int, excluded: int, used: int, budget: int) -> str:
    return f"ctxpack: {included} files included, {excluded} excluded, {used}/{budget} tokens used"
