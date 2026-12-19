import difflib
from dataclasses import dataclass, field
from typing import List


@dataclass
class DiffResult:
    before: str
    after: str
    added_lines: List[str] = field(default_factory=list)
    removed_lines: List[str] = field(default_factory=list)
    changed_lines: List[str] = field(default_factory=list)
    char_diff: str = ""
    similarity: float = 0.0
    word_added: List[str] = field(default_factory=list)
    word_removed: List[str] = field(default_factory=list)

    def to_dict(self):
        return {
            "added_lines": self.added_lines,
            "removed_lines": self.removed_lines,
            "changed_lines": self.changed_lines,
            "char_diff": self.char_diff,
            "similarity": self.similarity,
            "word_added": self.word_added,
            "word_removed": self.word_removed,
        }

    def summary(self):
        return (
            f"added={len(self.added_lines)} removed={len(self.removed_lines)} "
            f"changed={len(self.changed_lines)} similarity={self.similarity:.2f}"
        )


class PromptDiff:
    def compare(self, before: str, after: str) -> DiffResult:
        before_lines = before.splitlines()
        after_lines = after.splitlines()
        matcher = difflib.SequenceMatcher(None, before_lines, after_lines, autojunk=False)

        added_lines = []
        removed_lines = []
        changed_lines = []

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "insert":
                added_lines.extend(after_lines[j1:j2])
            elif tag == "delete":
                removed_lines.extend(before_lines[i1:i2])
            elif tag == "replace":
                changed_lines.append(" | ".join(before_lines[i1:i2]) + " -> " + " | ".join(after_lines[j1:j2]))

        char_matcher = difflib.SequenceMatcher(None, before, after, autojunk=False)
        char_diff = []
        for tag, i1, i2, j1, j2 in char_matcher.get_opcodes():
            if tag != "equal":
                char_diff.append(f"{tag}:{before[i1:i2]}|{after[j1:j2]}")
        char_diff_str = " ".join(char_diff)

        before_words = before.split()
        after_words = after.split()
        word_matcher = difflib.SequenceMatcher(None, before_words, after_words, autojunk=False)
        word_added = []
        word_removed = []
        for tag, i1, i2, j1, j2 in word_matcher.get_opcodes():
            if tag == "insert":
                word_added.extend(after_words[j1:j2])
            elif tag == "delete":
                word_removed.extend(before_words[i1:i2])

        similarity = difflib.SequenceMatcher(None, before, after, autojunk=False).ratio()

        return DiffResult(
            before=before,
            after=after,
            added_lines=added_lines,
            removed_lines=removed_lines,
            changed_lines=changed_lines,
            char_diff=char_diff_str,
            similarity=similarity,
            word_added=word_added,
            word_removed=word_removed,
        )
