"""
Universal Global Search Package for ResumeAI (Milestone 4.5).
"""

from services.search.models import SearchResult, SearchResponse
from services.search.search_service import search_learning_catalog, search_universe

__all__ = ["SearchResult", "SearchResponse", "search_learning_catalog", "search_universe"]

