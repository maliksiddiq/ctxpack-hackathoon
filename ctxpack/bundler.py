from dataclasses import dataclass
from ctxpack.walker import walk
from ctxpack.noise import check_noise_safe
from ctxpack.ranker import rank
from ctxpack.packer import pack
from ctxpack.types import PackedFile
from ctxpack.tokenizer import count_tokens
from ctxpack.formatter import format_bundle, generate_tree
from ctxpack.manifest import build_manifest


@dataclass
class BundleResult:
    bundle_str: str
    included: list[PackedFile]
    excluded: list[tuple[str, str]]
    tokens_used: int
    manifest: dict


def bundle(path: str, task: str, budget: int) -> BundleResult:
    candidates = walk(path)
    all_paths = [c.path for c in candidates]
    excluded: list[tuple[str, str]] = []
    clean: list = []
    for c in candidates:
        is_noise, reason = check_noise_safe(c)
        if is_noise:
            excluded.append((c.path, reason))
        else:
            clean.append(c)
    scored = rank(clean, task)
    pack_result = pack(scored, budget, task=task)
    excluded.extend(pack_result.skipped)
    tree_enabled = False
    tree_str = ""
    if budget >= 2000:
        raw_tree = generate_tree(all_paths)
        tree_tokens = count_tokens(raw_tree)
        if tree_tokens <= min(300, int(budget * 0.05)):
            tree_enabled = True
            tree_str = raw_tree
    from ctxpack.packer import estimate_header_cost
    est_used = estimate_header_cost(task, budget) + sum(pf.tokens for pf in pack_result.packed)
    bundle_str = format_bundle(
        task=task, budget=budget, used=est_used,
        packed_files=pack_result.packed,
        all_paths=all_paths,
        tree_enabled=tree_enabled,
        tree_str=tree_str,
    )
    actual_used = count_tokens(bundle_str)
    bundle_str = format_bundle(
        task=task, budget=budget, used=actual_used,
        packed_files=pack_result.packed,
        all_paths=all_paths,
        tree_enabled=tree_enabled,
        tree_str=tree_str,
    )
    manifest = build_manifest(
        budget=budget, used=actual_used,
        packed=pack_result.packed,
        excluded=excluded,
    )
    return BundleResult(
        bundle_str=bundle_str,
        included=pack_result.packed,
        excluded=excluded,
        tokens_used=actual_used,
        manifest=manifest,
    )
