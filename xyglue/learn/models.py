"""Pattern models — patterns with confidence, decay, matching."""

import time
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID, uuid4


@dataclass
class Pattern:
    """A learned or seeded pattern for failure recovery."""

    id: UUID = field(default_factory=uuid4)
    name: str = ""
    signature: str = ""
    category: str = ""
    description: str = ""
    fix_type: str = ""
    fix_params: dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.5
    is_seeded: bool = False
    uses: int = 0
    successes: int = 0
    failures: int = 0
    last_used: float = field(default_factory=time.time)
    created_at: float = field(default_factory=time.time)

    def record_use(self, success: bool) -> None:
        self.uses += 1
        if success:
            self.successes += 1
            self.confidence = min(1.0, self.confidence + 0.05)
        else:
            self.failures += 1
            self.confidence = max(0.0, self.confidence - 0.1)
        self.last_used = time.time()

    def decay(self, days: float, rate: float = 0.001) -> None:
        self.confidence = max(0.0, self.confidence - (days * rate))

    def matches(self, signature: str) -> bool:
        if not self.signature or not signature:
            return False
        # Exact match
        if self.signature == signature:
            return True
        # Prefix match
        if signature.startswith(self.signature) or self.signature.startswith(
            signature
        ):
            return True
        # Component overlap
        sig_parts = set(self.signature.lower().split(":"))
        query_parts = set(signature.lower().split(":"))
        if len(sig_parts & query_parts) >= max(1, len(sig_parts) // 2):
            return True
        return False

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": str(self.id),
            "name": self.name,
            "signature": self.signature,
            "category": self.category,
            "fix_type": self.fix_type,
            "confidence": self.confidence,
            "uses": self.uses,
            "successes": self.successes,
            "failures": self.failures,
        }
