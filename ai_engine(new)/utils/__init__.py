from . import nlp_helper

from .fuzzy_matcher import (
    FuzzyMatcher,
    calculate_similarity,
    find_best_match,
    get_close_matches,
)

from .nlp_helper import (
    extract_time_from_text,
    normalize_text,
    extract_numbers,
    detect_language,
    tokenize,
    lemmatize,
    extract_entities,
    is_question,
    get_sentiment,
    extract_phone_numbers,
    extract_emails,
    extract_urls,
)

__all__ = [
    # Fuzzy matching
    "FuzzyMatcher",
    "calculate_similarity",
    "find_best_match",
    "get_close_matches",
    
    # NLP helpers
    "extract_time_from_text",
    "normalize_text",
    "extract_numbers",
    "detect_language",
    "tokenize",
    "lemmatize",
    "extract_entities",
    "is_question",
    "get_sentiment",
    "extract_phone_numbers",
    "extract_emails",
    "extract_urls",
]

__version__ = "2.0.0"