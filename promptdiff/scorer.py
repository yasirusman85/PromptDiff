import difflib
from dataclasses import dataclass
from typing import List, Tuple


Result = List[Tuple[str, str]]


@dataclass
class ScoredDiff:
    before_prompt: str
    after_prompt: str
    exact_match_change: float
    semantic_similarity_change: float
    length_change: float
    drift_score: float
    verdict: str
    details: dict


class PerformanceScorer:
    def score(self, before_prompt: str, after_prompt: str, before_results: Result, after_results: Result) -> ScoredDiff:
        before_exact = self._exact_match_rate(before_results)
        after_exact = self._exact_match_rate(after_results)
        exact_match_change = after_exact - before_exact

        before_semantic = self._semantic_similarity(before_results)
        after_semantic = self._semantic_similarity(after_results)
        semantic_similarity_change = after_semantic - before_semantic

        before_lengths = [len(output) for _, output in before_results]
        after_lengths = [len(output) for _, output in after_results]
        before_avg_len = sum(before_lengths) / len(before_lengths) if before_lengths else 0
        after_avg_len = sum(after_lengths) / len(after_lengths) if after_lengths else 0
        length_change = after_avg_len - before_avg_len

        drift_score = abs(exact_match_change) + abs(semantic_similarity_change)

        if exact_match_change > 0.1 or semantic_similarity_change > 0.1:
            verdict = "improved"
        elif exact_match_change < -0.1 or semantic_similarity_change < -0.1:
            verdict = "degraded"
        else:
            verdict = "neutral"

        return ScoredDiff(
            before_prompt=before_prompt,
            after_prompt=after_prompt,
            exact_match_change=exact_match_change,
            semantic_similarity_change=semantic_similarity_change,
            length_change=length_change,
            drift_score=drift_score,
            verdict=verdict,
            details={
                "before_exact_match": before_exact,
                "after_exact_match": after_exact,
                "before_semantic_similarity": before_semantic,
                "after_semantic_similarity": after_semantic,
                "before_avg_length": before_avg_len,
                "after_avg_length": after_avg_len,
            },
        )

    def _exact_match_rate(self, results):
        if not results:
            return 0.0
        matches = sum(1 for _, output in results if output.strip() != "")
        return matches / len(results)

    def _semantic_similarity(self, results):
        if not results:
            return 0.0
        scores = [difflib.SequenceMatcher(None, inp, out, autojunk=False).ratio() for inp, out in results]
        return sum(scores) / len(scores)
