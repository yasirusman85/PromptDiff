<h1 align="center">PromptDiff</h1>

<p align="center"><em>A microscope for prompt edits, not a crystal ball.</em></p>

<p align="center">
  <a href="https://github.com/yasirusman85/PromptDiff/stargazers"><img src="https://img.shields.io/github/stars/yasirusman85/PromptDiff?style=flat-square&color=111111&label=stars" alt="GitHub stars"></a>
</p>

<p align="center"><strong>Diffs two prompt versions and scores how the agent's outputs changed.</strong><br><sub>Standard library only. No API key. No network calls.</sub></p>

---

You tweak a system prompt. "Be more concise." Then "Reply in French." Then "Never hallucinate." The agent answers differently each time. Better? Worse? You have two text files and a feeling.

PromptDiff shows exactly what changed between two prompt versions, and scores what that change did to the outputs.

---

## Before / after

Two prompt versions. Without a tool, you find the change by eye.

```text
# v1.txt
You are a helpful assistant.
Be concise.

# v2.txt
You are a helpful assistant.
Be concise.
Never hallucinate.
```

With PromptDiff:

```bash
python -m promptdiff.cli compare v1.txt v2.txt
```

```json
{
  "added_lines": [
    "Never hallucinate."
  ],
  "removed_lines": [],
  "changed_lines": [],
  "char_diff": "insert:|\nNever hallucinate.",
  "similarity": 0.8080808080808081,
  "word_added": [
    "Never",
    "hallucinate."
  ],
  "word_removed": []
}
added=1 removed=0 changed=0 similarity=0.81
```

The JSON is the full diff. The last line is the summary. (The example files have no trailing newline, which is why the similarity is 0.81.)

Adding a verdict needs the outputs. Save the prompts and a set of `[input, output]` pairs for each version:

```bash
python -m promptdiff.cli score en.txt fr.txt before.json after.json
```

With `en.txt` = `Reply in English.`, `fr.txt` = `Reply in French.`, `before.json` = `[["What is 2+2?", "4"], ["What is 3+3?", "6"]]`, and `after.json` = `[["What is 2+2?", "4"], ["What is 3+3?", ""]]`:

```json
{
  "verdict": "degraded",
  "exact_match_change": -0.5,
  "semantic_similarity_change": 0.0,
  "length_change": -0.5,
  "drift_score": 0.5,
  "details": {
    "before_exact_match": 1.0,
    "after_exact_match": 0.5,
    "before_semantic_similarity": 0.0,
    "after_semantic_similarity": 0.0,
    "before_avg_length": 1.0,
    "after_avg_length": 0.5
  }
}
```

One output went blank, so the verdict is `degraded`.

---

## How it works

`compare` runs four passes over the two prompt texts:

1. **Line diff.** Both texts go through `splitlines()` and a `difflib.SequenceMatcher`. Inserted lines go to `added_lines`, deleted lines to `removed_lines`, and replaced blocks to `changed_lines` as `before -> after`.
2. **Word diff.** The same matcher runs over whitespace-split words. It fills `word_added` and `word_removed`.
3. **Character diff.** The same matcher runs over raw characters. Each changed span is written as `tag:before|after`.
4. **Similarity.** `SequenceMatcher.ratio()` over the full texts, from 0.0 to 1.0.

`score` compares two result sets and reports these fields:

| Field | Meaning |
|-------|---------|
| `exact_match_change` | After minus before, for the share of outputs that are not blank after `strip()`. |
| `semantic_similarity_change` | After minus before, for the average `difflib` ratio between each input and its output. |
| `length_change` | After minus before, for the average output length in characters. |
| `drift_score` | `abs(exact_match_change) + abs(semantic_similarity_change)`. |
| `verdict` | `improved`, `degraded` or `neutral`. See below. |

The verdict uses only the first two changes:

- `improved` if `exact_match_change` or `semantic_similarity_change` is above `0.1`.
- `degraded` if either one is below `-0.1`.
- `neutral` otherwise.

The `improved` check runs first. If one metric rose and the other fell, the verdict is `improved`. `length_change` and `drift_score` do not affect the verdict.

---

## Install

There is no package metadata. No `setup.py`, no `pyproject.toml`, no published package. Clone the repo and run it in place:

```bash
git clone https://github.com/yasirusman85/PromptDiff.git
cd PromptDiff
python -m promptdiff.cli --help
```

`requirements.txt` is empty, so there is nothing else to install. Tests run with `python -m pytest`. The code was run on Python 3.11.

That was it.

---

## Usage

| Command | What it does |
|---------|--------------|
| `python -m promptdiff.cli compare <before_file> <after_file>` | Prints the diff as JSON, then a one-line summary. |
| `python -m promptdiff.cli score <before_prompt> <after_prompt> <before_results_json> <after_results_json>` | Prints the verdict and metrics as JSON. |

Both prompt arguments are plain text files, read as UTF-8. Each results file is a JSON list of `[input, output]` pairs. The only option is `-h` / `--help`.

There is no `promptdiff` command and `python -m promptdiff` does not run. Use `promptdiff.cli`.

### Python API

```python
from promptdiff import PromptDiff, PerformanceScorer

diff = PromptDiff().compare(
    "You are a helpful assistant.\nBe concise.",
    "You are a helpful assistant.\nBe concise.\nNever hallucinate.",
)
print(diff.summary())
# added=1 removed=0 changed=0 similarity=0.81

scored = PerformanceScorer().score(
    "Reply in English.",
    "Reply in French.",
    [("Hello", "Hello"), ("Bye", "Bye")],
    [("Hello", "Bonjour"), ("Bye", "Au revoir")],
)
print(scored.verdict)
# degraded
```

| Class | Method | Returns |
|-------|--------|---------|
| `PromptDiff` | `compare(before, after)` | `DiffResult` |
| `DiffResult` | `to_dict()` | The diff as a dictionary. |
| `DiffResult` | `summary()` | The one-line summary. |
| `PerformanceScorer` | `score(before_prompt, after_prompt, before_results, after_results)` | `ScoredDiff` |

`ScoredDiff` has the fields from the table above, plus `before_prompt`, `after_prompt` and `details`. Everything is importable from `promptdiff`.

---

## FAQ

**Does it need a network connection or an API key?**
No. It reads local files and uses only the standard library. It does not call your model. You run the agent yourself and save the outputs as JSON.

**Is the similarity score semantic?**
No. It is a `difflib` string ratio. The "semantic" field in `score` is the same kind of ratio, applied to each input and its output. There are no embeddings.

**Does `neutral` mean the prompt change did nothing?**
It means neither the exact-match share nor the similarity moved by more than 0.1. Length and drift can still have changed. Check the `details` block before you trust it.

**Does `score` exit with an error when the verdict is `degraded`?**
No. The exit code is 0 whenever the files parse. Read the `verdict` field in the output if you want to gate on it.

---

## License

No license file yet. Until one is added, assume all rights are reserved.
