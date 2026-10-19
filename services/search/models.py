"""
Data models and response types for Universal Global Search (Milestone 4.5).
Provides normalized, JSON-safe search representations across:
courses, subjects, modules, topics, concepts, skills, practice, quiz, and roadmap.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class SearchResult:
    id: str
    type: str  # 'course', 'subject', 'module', 'topic', 'concept', 'skill', 'practice', 'quiz', 'roadmap'
    title: str
    description: str
    parent_title: Optional[str] = None
    route: str = "/"
    relevance: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "title": self.title,
            "description": self.description,
            "parent_title": self.parent_title,
            "route": self.route,
            "relevance": self.relevance,
            "metadata": self.metadata
        }


@dataclass
class SearchResponse:
    query: str
    total: int
    results: List[SearchResult]
    grouped_results: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "total": self.total,
            "results": [r.to_dict() for r in self.results],
            "grouped_results": self.grouped_results
        }
