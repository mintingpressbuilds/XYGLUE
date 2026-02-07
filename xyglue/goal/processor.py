"""Goal processor — sanitization, normalization, entity extraction."""

import re
from typing import Any

from xyglue.goal.models import Goal, GoalContext


STOP_WORDS = {
    "that", "this", "with", "from", "have", "been", "will",
    "would", "could", "should", "them", "they", "their", "there",
    "what", "when", "where", "which", "while", "about", "after",
    "before", "between", "into", "through", "during", "each",
    "some", "other", "than", "then", "also", "just", "more",
}


class GoalProcessor:
    """Processes raw goal input into a structured Goal."""

    DOMAIN_KEYWORDS: dict[str, list[str]] = {
        "web": [
            "api", "rest", "endpoint", "server", "http",
            "website", "frontend", "backend", "graphql",
        ],
        "data": [
            "database", "sql", "data", "csv", "json",
            "analytics", "etl", "warehouse", "query",
        ],
        "automation": [
            "scrape", "crawl", "automate", "bot", "schedule",
            "workflow", "pipeline",
        ],
        "communication": [
            "email", "notify", "send", "message", "slack", "sms",
        ],
        "ml": [
            "model", "train", "predict", "classify", "neural",
            "ml", "machine learning", "deep learning",
        ],
    }

    async def process(
        self, goal_input: str, context: dict[str, Any] | None = None
    ) -> Goal:
        raw = goal_input.strip()
        normalized = self._normalize(raw)
        goal_context = self._extract_context(normalized)
        merged_context = {**goal_context.to_dict(), **(context or {})}
        return Goal(
            raw=raw,
            normalized=normalized,
            context=merged_context,
            goal_context=goal_context,
        )

    def _normalize(self, text: str) -> str:
        text = self._sanitize(text)
        text = re.sub(r"\s+", " ", text).strip()
        if text and not text[0].isupper():
            text = text[0].upper() + text[1:]
        return text

    def _sanitize(self, text: str) -> str:
        text = re.sub(r"[<>{}]", "", text)
        return text.strip()

    def _extract_context(self, text: str) -> GoalContext:
        text_lower = text.lower()

        domain = "general"
        for d, keywords in self.DOMAIN_KEYWORDS.items():
            if any(k in text_lower for k in keywords):
                domain = d
                break

        keywords = [
            w
            for w in re.findall(r"\b\w{4,}\b", text_lower)
            if w not in STOP_WORDS
        ]
        entities = [
            w
            for w in re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", text)
            if len(w) > 2
        ]

        return GoalContext(
            domain=domain,
            entities=entities,
            keywords=keywords[:20],
        )
