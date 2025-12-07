"""
Intelligent typo correction using fuzzy matching and context awareness.
Handles common mistakes, autocorrect fails, and casual typing.
"""

from typing import Dict, List, Tuple
from difflib import SequenceMatcher
import re
import logging

logger = logging.getLogger("CalyX-TypoCorrector")

class TypoCorrector:
    def __init__(self):
        # Common calendar-related vocabulary
        self.vocabulary = {
            # Time words
            "time": ["time", "timing", "when", "what time"],
            "tomorrow": ["tomorrow", "tmrw", "tommorow", "tomorow", "2morrow"],
            "today": ["today", "tday", "2day"],
            "morning": ["morning", "morninig", "mornin", "am"],
            "afternoon": ["afternoon", "aftern00n", "pm"],
            "evening": ["evening", "evenin", "eve"],
            
            # Action words
            "schedule": ["schedule", "shedule", "schdule", "shcedule", "scehdule", "book", "set"],
            "meeting": ["meeting", "meting", "meetting", "meet", "meetng"],
            "cancel": ["cancel", "cancle", "canel", "stop", "remove", "delete"],
            "reschedule": ["reschedule", "reshedule", "rechedule", "change", "move"],
            "remind": ["remind", "reminde", "rmeind", "alert", "notify"],
            
            # Days
            "monday": ["monday", "mon", "mnday"],
            "tuesday": ["tuesday", "tue", "tues", "tuseday"],
            "wednesday": ["wednesday", "wed", "wednes"],
            "thursday": ["thursday", "thur", "thurs", "thursdy"],
            "friday": ["friday", "fri", "fridy"],
            "saturday": ["saturday", "sat", "sturday"],
            "sunday": ["sunday", "sun", "sund"],
            
            # Months
            "january": ["january", "jan", "janaury"],
            "february": ["february", "feb", "feburary"],
            "march": ["march", "mar"],
            "april": ["april", "apr"],
            "may": ["may"],
            "june": ["june", "jun"],
            "july": ["july", "jul"],
            "august": ["august", "aug"],
            "september": ["september", "sep", "sept"],
            "october": ["october", "oct"],
            "november": ["november", "nov"],
            "december": ["december", "dec"],
            
            # Common phrases
            "coffee": ["coffee", "coffe", "cofee", "caffee"],
            "lunch": ["lunch", "lnch", "lonch"],
            "dinner": ["dinner", "diner", "dinne"],
            "call": ["call", "cal", "phone"],
            "client": ["client", "clent", "clinet"],
        }
        
        # Build reverse lookup: variant -> canonical
        self.corrections = {}
        for canonical, variants in self.vocabulary.items():
            for variant in variants:
                self.corrections[variant.lower()] = canonical

    def similarity_score(self, word1: str, word2: str) -> float:
        """Calculate similarity between two words (0.0 to 1.0)."""
        return SequenceMatcher(None, word1.lower(), word2.lower()).ratio()

    def correct_word(self, word: str, threshold: float = 0.8) -> str:
        """
        Correct a single word using vocabulary and fuzzy matching.
        
        Args:
            word: Word to correct
            threshold: Minimum similarity score (0.8 = 80% similar)
        
        Returns:
            Corrected word or original if no match
        """
        word_lower = word.lower()
        
        # Direct match
        if word_lower in self.corrections:
            corrected = self.corrections[word_lower]
            if corrected != word_lower:
                logger.info(f"✏️ Corrected: '{word}' → '{corrected}'")
            return corrected
        
        # Fuzzy match
        best_match = None
        best_score = threshold
        
        for canonical in self.vocabulary.keys():
            score = self.similarity_score(word_lower, canonical)
            if score > best_score:
                best_score = score
                best_match = canonical
        
        if best_match:
            logger.info(f"✏️ Fuzzy corrected: '{word}' → '{best_match}' (score: {best_score:.2f})")
            return best_match
        
        # No correction needed
        return word

    def correct_text(self, text: str) -> Tuple[str, Dict]:
        """
        Correct an entire sentence.
        
        Returns:
            Tuple of (corrected_text, changes_dict)
        """
        words = text.split()
        corrected_words = []
        changes = {}
        
        for i, word in enumerate(words):
            # Preserve punctuation
            punct = ""
            if word and not word[-1].isalnum():
                punct = word[-1]
                word = word[:-1]
            
            corrected = self.correct_word(word)
            
            if corrected != word.lower():
                changes[word] = corrected
            
            corrected_words.append(corrected + punct)
        
        corrected_text = " ".join(corrected_words)
        
        if changes:
            logger.info(f"📝 Corrections made: {changes}")
        
        return corrected_text, changes

    def suggest_corrections(self, text: str) -> List[Dict]:
        """
        Generate correction suggestions with confidence scores.
        Used for "Did you mean?" prompts.
        """
        _, changes = self.correct_text(text)
        
        suggestions = []
        for original, corrected in changes.items():
            suggestions.append({
                "original": original,
                "suggestion": corrected,
                "confidence": self.similarity_score(original, corrected)
            })
        
        return suggestions