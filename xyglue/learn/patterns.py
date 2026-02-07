"""Pattern Library — in-memory storage with fuzzy matching."""

from typing import Any
from uuid import UUID

from xyglue.learn.models import Pattern


class PatternLibrary:
    """In-memory pattern library with fuzzy matching."""

    def __init__(
        self,
        max_patterns: int = 500,
        min_confidence: float = 0.5,
        decay_rate: float = 0.001,
    ) -> None:
        self.max_patterns = max_patterns
        self.min_confidence = min_confidence
        self.decay_rate = decay_rate
        self._patterns: dict[UUID, Pattern] = {}

    def add(self, pattern: Pattern) -> None:
        if len(self._patterns) >= self.max_patterns:
            self._evict_lowest()
        self._patterns[pattern.id] = pattern

    def find_match(
        self, signature: str, min_confidence: float = 0.5
    ) -> Pattern | None:
        best: Pattern | None = None
        best_conf = 0.0
        for pattern in self._patterns.values():
            if (
                pattern.confidence >= min_confidence
                and pattern.matches(signature)
            ):
                if pattern.confidence > best_conf:
                    best, best_conf = pattern, pattern.confidence
        return best

    def record_use(self, pattern_id: UUID, success: bool) -> None:
        pattern = self._patterns.get(pattern_id)
        if pattern:
            pattern.record_use(success)
            if pattern.confidence < self.min_confidence and not pattern.is_seeded:
                del self._patterns[pattern_id]

    def get(self, pattern_id: UUID) -> Pattern | None:
        return self._patterns.get(pattern_id)

    def get_all(self) -> list[Pattern]:
        return list(self._patterns.values())

    def get_stats(self) -> dict[str, Any]:
        patterns = list(self._patterns.values())
        return {
            "total_patterns": len(patterns),
            "seeded": sum(1 for p in patterns if p.is_seeded),
            "learned": sum(1 for p in patterns if not p.is_seeded),
            "avg_confidence": (
                sum(p.confidence for p in patterns) / len(patterns)
                if patterns
                else 0
            ),
        }

    def _evict_lowest(self) -> None:
        if not self._patterns:
            return
        lowest = min(
            self._patterns.values(),
            key=lambda p: (p.is_seeded, p.confidence),
        )
        if not lowest.is_seeded:
            del self._patterns[lowest.id]
