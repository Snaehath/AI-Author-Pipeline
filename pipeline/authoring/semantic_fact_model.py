"""
Structured Semantic Fact Model (AI Author Studio Phase 5A-2).

Provides machine-checkable structured atomic representations of narrative paragraphs:
- Characters, props, actions, stakes, locations, and relational triples.
- Eliminates reliance on ambiguous natural language bullet summaries.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional


@dataclass
class StructuredFactModel:
    """Structured atomic representation of the facts in a narrative passage."""
    characters: List[str] = field(default_factory=list)
    props: List[str] = field(default_factory=list)
    actions: List[str] = field(default_factory=list)
    stakes: List[str] = field(default_factory=list)
    location: Optional[str] = None
    required_relations: List[List[str]] = field(default_factory=list)

    def to_prompt_context(self) -> str:
        """Formats the structured facts for realization prompting."""
        lines = [
            "=== ATOMIC FACTUAL SCHEMA ===",
            f"• Characters: {', '.join(self.characters) if self.characters else 'None'}",
            f"• Props / Objects: {', '.join(self.props) if self.props else 'None'}",
            f"• Location: {self.location if self.location else 'Unspecified'}",
            "• Physical Actions:",
        ]
        for act in self.actions:
            lines.append(f"  - {act}")
        if self.stakes:
            lines.append("• Core Stakes / Emotional Reality:")
            for s in self.stakes:
                lines.append(f"  - {s}")
        if self.required_relations:
            lines.append("• Mandatory Relations:")
            for rel in self.required_relations:
                lines.append(f"  - {' -> '.join(rel)}")
        lines.append("=============================")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> StructuredFactModel:
        return cls(**data)
