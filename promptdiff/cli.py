import argparse
import json
from .diff import PromptDiff
from .scorer import PerformanceScorer


def compare_cmd(args):
    with open(args.before_file, "r", encoding="utf-8") as f:
        before = f.read()
    with open(args.after_file, "r", encoding="utf-8") as f:
        after = f.read()
    result = PromptDiff().compare(before, after)
    print(json.dumps(result.to_dict(), indent=2))
    print(result.summary())


def score_cmd(args):
    with open(args.before_prompt, "r", encoding="utf-8") as f:
        before_prompt = f.read()
    with open(args.after_prompt, "r", encoding="utf-8") as f:
        after_prompt = f.read()
    with open(args.before_results_json, "r", encoding="utf-8") as f:
        before_results = json.load(f)
    with open(args.after_results_json, "r", encoding="utf-8") as f:
        after_results = json.load(f)
    scored = PerformanceScorer().score(before_prompt, after_prompt, before_results, after_results)
    print(json.dumps({
        "verdict": scored.verdict,
        "exact_match_change": scored.exact_match_change,
        "semantic_similarity_change": scored.semantic_similarity_change,
        "length_change": scored.length_change,
        "drift_score": scored.drift_score,
        "details": scored.details,
    }, indent=2))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="promptdiff", description="Compare prompt and instruction changes")
    sub = parser.add_subparsers(dest="command", required=True)

    p_compare = sub.add_parser("compare", help="diff two prompt files")
    p_compare.add_argument("before_file")
    p_compare.add_argument("after_file")
    p_compare.set_defaults(func=compare_cmd)

    p_score = sub.add_parser("score", help="score performance impact")
    p_score.add_argument("before_prompt")
    p_score.add_argument("after_prompt")
    p_score.add_argument("before_results_json")
    p_score.add_argument("after_results_json")
    p_score.set_defaults(func=score_cmd)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
