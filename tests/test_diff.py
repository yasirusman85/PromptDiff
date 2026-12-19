from promptdiff.diff import PromptDiff, DiffResult
from promptdiff.scorer import PerformanceScorer, ScoredDiff


def test_diff_detects_added_and_removed_lines():
    before = "You are a helpful assistant.\nBe concise."
    after = "You are a helpful assistant.\nBe concise.\nNever hallucinate."
    result = PromptDiff().compare(before, after)
    assert "Never hallucinate." in result.added_lines
    assert result.similarity < 1.0
    assert result.similarity > 0.5


def test_diff_detects_changed_lines():
    before = "Reply in English.\nBe short."
    after = "Reply in French.\nBe short."
    result = PromptDiff().compare(before, after)
    assert len(result.changed_lines) > 0
    assert "Reply in English." in result.changed_lines[0]
    assert "Reply in French." in result.changed_lines[0]


def test_diff_to_dict_and_summary():
    result = PromptDiff().compare("hello world", "hello world")
    assert result.similarity == 1.0
    d = result.to_dict()
    assert "added_lines" in d
    assert "similarity" in d
    assert "word_added" in d
    assert "word_removed" in d
    summary = result.summary()
    assert "added=0" in summary
    assert "removed=0" in summary
    assert isinstance(result, DiffResult)


def test_scorer_verdict_range():
    before_results = [("q1", "a1"), ("q2", "a2")]
    after_results = [("q1", "a1"), ("q2", "a2")]
    scored = PerformanceScorer().score("p1", "p2", before_results, after_results)
    assert isinstance(scored, ScoredDiff)
    assert scored.verdict in ("improved", "degraded", "neutral")
    assert scored.drift_score >= 0
