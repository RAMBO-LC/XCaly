"""
Fuzzy String Matching Utilities
================================

Advanced fuzzy matching for handling typos, variations, and similar strings.
Used for typo correction, intent matching, and entity recognition.
"""

from typing import List, Tuple, Optional, Dict
from difflib import SequenceMatcher, get_close_matches as difflib_get_close_matches
import re
import logging

logger = logging.getLogger("CalyX-FuzzyMatcher")

class FuzzyMatcher:
    """
    Advanced fuzzy string matching with multiple algorithms.
    """
    
    def __init__(self, threshold: float = 0.8):
        """
        Initialize fuzzy matcher.
        
        Args:
            threshold: Minimum similarity score (0.0 to 1.0)
        """
        self.threshold = threshold
    
    def levenshtein_distance(self, s1: str, s2: str) -> int:
        """
        Calculate Levenshtein distance (edit distance) between two strings.
        
        Args:
            s1: First string
            s2: Second string
        
        Returns:
            Number of edits needed to transform s1 into s2
        """
        if len(s1) < len(s2):
            return self.levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                # Cost of insertions, deletions, or substitutions
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def similarity_ratio(self, s1: str, s2: str) -> float:
        """
        Calculate similarity ratio between two strings (0.0 to 1.0).
        
        Args:
            s1: First string
            s2: Second string
        
        Returns:
            Similarity score (1.0 = identical, 0.0 = completely different)
        """
        return SequenceMatcher(None, s1.lower(), s2.lower()).ratio()
    
    def jaro_winkler_similarity(self, s1: str, s2: str, scaling: float = 0.1) -> float:
        """
        Calculate Jaro-Winkler similarity (better for short strings like names).
        
        Args:
            s1: First string
            s2: Second string
            scaling: Scaling factor (default 0.1)
        
        Returns:
            Similarity score (0.0 to 1.0)
        """
        s1 = s1.lower()
        s2 = s2.lower()
        
        # If identical, return 1.0
        if s1 == s2:
            return 1.0
        
        # Calculate Jaro similarity
        len1 = len(s1)
        len2 = len(s2)
        
        if len1 == 0 or len2 == 0:
            return 0.0
        
        match_distance = max(len1, len2) // 2 - 1
        s1_matches = [False] * len1
        s2_matches = [False] * len2
        
        matches = 0
        transpositions = 0
        
        # Find matches
        for i in range(len1):
            start = max(0, i - match_distance)
            end = min(i + match_distance + 1, len2)
            
            for j in range(start, end):
                if s2_matches[j] or s1[i] != s2[j]:
                    continue
                s1_matches[i] = True
                s2_matches[j] = True
                matches += 1
                break
        
        if matches == 0:
            return 0.0
        
        # Count transpositions
        k = 0
        for i in range(len1):
            if not s1_matches[i]:
                continue
            while not s2_matches[k]:
                k += 1
            if s1[i] != s2[k]:
                transpositions += 1
            k += 1
        
        jaro = (matches / len1 + matches / len2 + 
                (matches - transpositions / 2) / matches) / 3
        
        # Calculate common prefix length (up to 4)
        prefix = 0
        for i in range(min(len1, len2, 4)):
            if s1[i] == s2[i]:
                prefix += 1
            else:
                break
        
        # Jaro-Winkler formula
        return jaro + prefix * scaling * (1 - jaro)
    
    def phonetic_similarity(self, s1: str, s2: str) -> bool:
        """
        Check if two strings sound similar (basic soundex-like algorithm).
        
        Args:
            s1: First string
            s2: Second string
        
        Returns:
            True if strings sound similar
        """
        def soundex_code(s: str) -> str:
            """Generate simple soundex code."""
            s = s.upper()
            if not s:
                return "0000"
            
            # Keep first letter
            code = s[0]
            
            # Soundex mapping
            soundex_map = {
                'BFPV': '1', 'CGJKQSXZ': '2', 'DT': '3',
                'L': '4', 'MN': '5', 'R': '6'
            }
            
            for char in s[1:]:
                for key, value in soundex_map.items():
                    if char in key:
                        if code[-1] != value:  # Avoid duplicates
                            code += value
                        break
            
            # Pad or truncate to 4 characters
            code = (code + "000")[:4]
            return code
        
        return soundex_code(s1) == soundex_code(s2)
    
    def find_best_match(
        self,
        target: str,
        candidates: List[str],
        method: str = "sequence_matcher"
    ) -> Tuple[Optional[str], float]:
        """
        Find the best matching string from a list of candidates.
        
        Args:
            target: String to match
            candidates: List of candidate strings
            method: Matching method ("sequence_matcher", "levenshtein", "jaro_winkler")
        
        Returns:
            Tuple of (best_match, score) or (None, 0.0) if no good match
        """
        if not candidates:
            return None, 0.0
        
        best_match = None
        best_score = 0.0
        
        for candidate in candidates:
            if method == "levenshtein":
                distance = self.levenshtein_distance(target, candidate)
                max_len = max(len(target), len(candidate))
                score = 1.0 - (distance / max_len) if max_len > 0 else 0.0
            elif method == "jaro_winkler":
                score = self.jaro_winkler_similarity(target, candidate)
            else:  # sequence_matcher (default)
                score = self.similarity_ratio(target, candidate)
            
            if score > best_score:
                best_score = score
                best_match = candidate
        
        # Only return if above threshold
        if best_score >= self.threshold:
            logger.info(f"✅ Best match for '{target}': '{best_match}' (score: {best_score:.2f})")
            return best_match, best_score
        
        logger.info(f"❌ No good match found for '{target}' (best score: {best_score:.2f})")
        return None, 0.0
    
    def get_close_matches(
        self,
        target: str,
        candidates: List[str],
        n: int = 3,
        cutoff: float = 0.6
    ) -> List[Tuple[str, float]]:
        """
        Get top N closest matches with scores.
        
        Args:
            target: String to match
            candidates: List of candidate strings
            n: Number of matches to return
            cutoff: Minimum similarity score
        
        Returns:
            List of (match, score) tuples sorted by score
        """
        matches = []
        
        for candidate in candidates:
            score = self.similarity_ratio(target, candidate)
            if score >= cutoff:
                matches.append((candidate, score))
        
        # Sort by score (descending)
        matches.sort(key=lambda x: x[1], reverse=True)
        
        return matches[:n]
    
    def fuzzy_search(
        self,
        query: str,
        candidates: List[str],
        key_func=None
    ) -> List[Dict]:
        """
        Perform fuzzy search and return ranked results with scores.
        
        Args:
            query: Search query
            candidates: List of items to search (can be strings or objects)
            key_func: Function to extract string from objects (optional)
        
        Returns:
            List of dictionaries with 'item' and 'score' keys
        """
        results = []
        
        for candidate in candidates:
            # Extract string from object if key_func provided
            if key_func:
                candidate_str = key_func(candidate)
            else:
                candidate_str = str(candidate)
            
            score = self.similarity_ratio(query, candidate_str)
            
            if score >= self.threshold:
                results.append({
                    "item": candidate,
                    "score": score,
                    "matched_text": candidate_str
                })
        
        # Sort by score (descending)
        results.sort(key=lambda x: x["score"], reverse=True)
        
        return results


# ═══════════════════════════════════════════
# STANDALONE UTILITY FUNCTIONS
# ═══════════════════════════════════════════

def calculate_similarity(s1: str, s2: str, method: str = "sequence_matcher") -> float:
    """
    Quick function to calculate similarity between two strings.
    
    Args:
        s1: First string
        s2: Second string
        method: "sequence_matcher", "levenshtein", or "jaro_winkler"
    
    Returns:
        Similarity score (0.0 to 1.0)
    """
    matcher = FuzzyMatcher()
    
    if method == "levenshtein":
        distance = matcher.levenshtein_distance(s1, s2)
        max_len = max(len(s1), len(s2))
        return 1.0 - (distance / max_len) if max_len > 0 else 0.0
    elif method == "jaro_winkler":
        return matcher.jaro_winkler_similarity(s1, s2)
    else:
        return matcher.similarity_ratio(s1, s2)


def find_best_match(
    target: str,
    candidates: List[str],
    threshold: float = 0.8
) -> Optional[str]:
    """
    Find the best matching string from candidates.
    
    Args:
        target: String to match
        candidates: List of candidate strings
        threshold: Minimum similarity score
    
    Returns:
        Best matching string or None
    """
    matcher = FuzzyMatcher(threshold=threshold)
    best_match, score = matcher.find_best_match(target, candidates)
    return best_match


def get_close_matches(
    target: str,
    candidates: List[str],
    n: int = 3,
    cutoff: float = 0.6
) -> List[str]:
    """
    Get top N closest matches (wrapper around difflib for compatibility).
    
    Args:
        target: String to match
        candidates: List of candidate strings
        n: Number of matches to return
        cutoff: Minimum similarity score
    
    Returns:
        List of matching strings
    """
    return difflib_get_close_matches(target, candidates, n=n, cutoff=cutoff)