# 🚀 PromptDiff

<p align="center">
  <a href="https://pypi.org/project/promptdiff/"><img src="https://img.shields.io/pypi/v/promptdiff?color=blue&label=PyPI" alt="PyPI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/yasirusman85/PromptDiff?color=green" alt="License"></a>
  <a href=""><img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python"></a>
  <a href="https://github.com/yasirusman85/PromptDiff/stargazers"><img src="https://img.shields.io/github/stars/yasirusman85/PromptDiff?color=yellow" alt="Stars"></a>
  <a href="https://github.com/yasirusman85/PromptDiff/network/members"><img src="https://img.shields.io/github/forks/yasirusman85/PromptDiff" alt="Forks"></a>
  <a href="https://github.com/yasirusman85/PromptDiff/issues"><img src="https://img.shields.io/github/issues/yasirusman85/PromptDiff?color=red" alt="Issues"></a>
  <a href="https://github.com/yasirusman85/PromptDiff/pulls"><img src="https://img.shields.io/github/issues-pr/yasirusman85/PromptDiff?color=orange" alt="PRs"></a>
</p>

**Compare prompt and instruction changes to identify what improved or degraded agent performance.** ✨

---

## What it does

PromptDiff helps AI engineers and prompt designers measure the impact of prompt changes. Diff two prompt versions to see exactly what was added, removed, or changed at line, word, and character level. Then score performance impact using before/after evaluation results to get an improved, degraded, or neutral verdict.

---

## Features

- 🔍 Line-level diff of prompt changes (added, removed, changed)
- 🔤 Character-level diff with opcodes
- 📊 Similarity score (0-1) using difflib
- 🧩 Word-level added/removed tracking
- ⚖️ Performance scoring: exact match rate change, semantic similarity change, length change, drift score
- 🏁 Verdict: improved, degraded, or neutral
- 💻 CLI with `compare` and `score` subcommands
- 📦 Simple Python API with `to_dict()` and `summary()`
- 🧪 Zero dependencies (stdlib only)

---

## Installation

```bash
pip install promptdiff
```

Or from source:

```bash
git clone https://github.com/yasirusman85/PromptDiff.git
cd PromptDiff
pip install -e .
```

---

## Quick start

```python
from promptdiff import PromptDiff, PerformanceScorer

diff = PromptDiff().compare(
    "You are a helpful assistant.\nBe concise.",
    "You are a helpful assistant.\nBe concise.\nNever hallucinate.",
)

print(diff.summary())
# added=1 removed=0 changed=0 similarity=0.93

print(diff.to_dict())
```

```python
scored = PerformanceScorer().score(
    "Reply in English.",
    "Reply in French.",
    [("Hello", "Hello"), ("Bye", "Bye")],
    [("Hello", "Bonjour"), ("Bye", "Au revoir")],
)

print(scored.verdict)
# improved | degraded | neutral
```

---

## Example diff output (JSON)

```json
{
  "added_lines": ["Never hallucinate."],
  "removed_lines": [],
  "changed_lines": [],
  "char_diff": "insert:|Never hallucinate.",
  "similarity": 0.928,
  "word_added": ["Never", "hallucinate."],
  "word_removed": []
}
```

---

## Comparison flow

```mermaid
graph TD
    A[Before Prompt] --> D[PromptDiff.compare]
    B[After Prompt] --> D
    D --> E[Line Diff]
    D --> F[Word Diff]
    D --> G[Char Diff]
    D --> H[Similarity Score]
    E --> I[DiffResult]
    F --> I
    G --> I
    H --> I
    I --> J[to_dict() / summary()]
```

---

## CLI usage

```bash
# Diff two prompt files
promptdiff compare prompts/v1.txt prompts/v2.txt

# Score performance impact
promptdiff score prompts/v1.txt prompts/v2.txt results/before.json results/after.json
```

Example `results/before.json`:

```json
[["What is 2+2?", "4"], ["What is 3+3?", "6"]]
```

---

## API reference

| Class | Method | Description |
|---|---|---|
| `PromptDiff` | `compare(before, after)` | Returns `DiffResult` with added/removed/changed lines, char diff, similarity, word changes |
| `DiffResult` | `to_dict()` | Serializes the diff to a dictionary |
| `DiffResult` | `summary()` | Human-readable one-line summary |
| `PerformanceScorer` | `score(before_prompt, after_prompt, before_results, after_results)` | Returns `ScoredDiff` with verdict |

`ScoredDiff` fields: `exact_match_change`, `semantic_similarity_change`, `length_change`, `drift_score`, `verdict`.

---

## Roadmap

- [ ] Semantic similarity with embeddings (sentence-transformers)
- [ ] HTML diff report output
- [ ] GitHub Action for prompt change CI
- [ ] Regression test suite for prompts

---

## Contributing

Contributions are welcome! Open an issue or submit a pull request.

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/foo`)
3. Commit your changes (`git commit -m "feat: add foo"`)
4. Push to the branch (`git push origin feature/foo`)
5. Open a Pull Request

---

## License

MIT © [yasirusman85](https://github.com/yasirusman85)

---