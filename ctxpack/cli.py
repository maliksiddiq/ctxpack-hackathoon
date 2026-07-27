import argparse
import sys
import os

from ctxpack.bundler import bundle
from ctxpack.manifest import manifest_to_json, summary_line


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="ctxpack",
        description="Pack code files into a context-window bundle.",
    )
    parser.add_argument("--path", type=str, required=False, help="Folder to pack")
    parser.add_argument("--task", type=str, required=False, help="Task description")
    parser.add_argument("--budget", type=str, required=False, help="Max token budget")
    parser.add_argument("--out", type=str, required=False, help="Write bundle to file")
    parser.add_argument(
        "--manifest", type=str, required=False, help="Write manifest JSON to file"
    )
    args = parser.parse_args(argv)
    return args


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
        if args.path is None:
            print("Error: --path is required", file=sys.stderr)
            return 1
        if args.task is None:
            print("Error: --task is required", file=sys.stderr)
            return 1
        if args.budget is None:
            print("Error: --budget is required", file=sys.stderr)
            return 1
        try:
            budget = int(args.budget)
            if budget <= 0:
                raise ValueError
        except (ValueError, TypeError):
            print("Error: --budget must be a positive integer", file=sys.stderr)
            return 1
        if not os.path.exists(args.path):
            print(
                f"Error: path '{args.path}' not found or unreadable",
                file=sys.stderr,
            )
            return 2
        if not os.path.isdir(args.path):
            print(
                f"Error: path '{args.path}' not found or unreadable",
                file=sys.stderr,
            )
            return 2
        result = bundle(path=args.path, task=args.task, budget=budget)
        bundle_out = result.bundle_str
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(bundle_out)
        else:
            sys.stdout.write(bundle_out)
            sys.stdout.write("\n")
        if args.manifest:
            with open(args.manifest, "w", encoding="utf-8") as f:
                f.write(manifest_to_json(result.manifest))
        else:
            inc = len(result.included)
            exc = len(result.excluded)
            print(
                summary_line(inc, exc, result.tokens_used, budget),
                file=sys.stderr,
            )
        return 0
    except Exception as e:
        print(f"Error: unexpected error — {e}", file=sys.stderr)
        return 1
