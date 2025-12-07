import re
import dateparser
from datetime import datetime
from typing import Dict, Any, Optional, Tuple, List
import logging

logger = logging.getLogger("CalyX-PatternMatch")

class PatternMatchingEngine:

    def __init__(self):
        self.intent_patterns = {
            "confirmation": [
                r"^(yes|yeah|yep|sure|ok|okay|do it|go ahead|please|confirm)$",
                r"sounds (good|great)",
                r"that works"
            ],
            "rejection": [
                r"^(no|nope|nah|cancel|don't|stop)$",
                r"change (it|that)",
                r"not that time"
            ],
            "schedule_meeting": [
                r"schedule (a )?meeting",
                r"schedule (a )?date",
                r"schedule (a )?event",
                r"schedule (a )?appointment",
                r"schedule (a )?coffee",
                r"set (a )?remind(er)? for",
                r"book (a )?slot",
                r"set up (a )?call",
                r"meet with",
                r"meeting with",
                r"coffee with",
                r"coffee date",
                r"lunch with",
                r"lunch date",
                r"dinner with",
                r"dinner date",
                r"catch up with",
                r"call with"
            ],
            "create_task": [
                r"remind me to",
                r"add (a )?task",
                r"i need to",
                r"finish the",
                r"work on"
            ],
            "query_schedule": [
                r"what('s| is) (on )?my schedule",
                r"can you tell me my (today('s)?|tomorrow's) schedule",
                r"am i free",
                r"do i have time",
                r"check my calendar"
            ],
            "modify_time": [
                r"^(wait|actually|change|change it to|do it at|make it|set it to)",
                r"(at|on)\s+(\d{1,2}(?::\d{2})?)\s*(am|pm)",  # Captures time changes
                r"(at|on)\s+(\d{1,2})\s+(am|pm)",
                r"reschedule",
                r"move it to",
                r"later",
                r"earlier"
            ],
            "modify_date": [
                r"(on|for)\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday|tomorrow|today|next\s+\w+)",
                r"different day",
                r"another day",
                r"postpone"
            ],
            "modify_reminder": [
                r"remind me",
                r"notification",
                r"alert me"
            ]
        }
        
        self.priority_keywords = {
            "high": ["urgent", "asap", "important", "priority", "deadline"],
            "medium": ["soon", "next week"],
            "low": ["whenever", "sometime", "eventually"]
        }
        
        # Common date/time regex patterns for quick extraction
        self.datetime_patterns = [
            # Matches: "15 dec 2025 at 5pm", "15 December 2025 at 5:00pm", "15 dec 2025 at 4:30pm"
            r'(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{4})\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)',
            # Matches: "15 dec at 5pm" (no year)
            r'(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|may|june|july|august|september|october|november|december)\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)',
            # Matches: "dec 15 at 5pm", "december 15, 2025 at 5pm"
            r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2}),?\s*(\d{4})?\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)',
            # Matches: "tomorrow at 2pm", "today at 5:30pm"
            r'(tomorrow|today)\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)',
            # Matches: "next tuesday at 3pm"
            r'next\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)',
            # Matches: "on 15 dec", "on december 15", "on 4:30 pm" (just time)
            r'on\s+(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|may|june|july|august|september|october|november|december)',
            r'on\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2})',
            # Matches: "at 4:30 pm" - just time (for modifications)
            r'at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)',
            r'on\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)',
            # Generic pattern: 15 dec at 20:00
            r'(\d{1,2})\s+([a-zA-Z]{3,})\s+at\s+(\d{1,2})(?::(\d{2}))?',
        ]
        
        # Casual language patterns
        self.casual_patterns = {
            "yes": ["yeah", "yep", "yup", "sure", "ok", "okay", "k", "kk", "sounds good", "works for me", "let's do it", "go ahead"],
            "no": ["nope", "nah", "no thanks", "not really", "don't think so", "maybe not"],
            "thanks": ["thanks", "thank you", "ty", "thx", "appreciate it"],
            "greeting": ["hi", "hello", "hey", "yo", "sup", "what's up"],
        }
        
        # Intent confidence scoring
        self.intent_confidence_threshold = 0.7


    def detect_intent_with_confidence(self, text: str) -> Tuple[str, float]:
        """
        Detect intent with confidence score.
        Returns: (intent, confidence_score)
        """
        text_lower = text.lower()
        matches = []
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    # Calculate confidence based on match quality
                    match_ratio = len(match.group(0)) / len(text_lower)
                    confidence = min(1.0, 0.7 + (match_ratio * 0.3))
                    matches.append((intent, confidence, pattern))
        
        if matches:
            # Return highest confidence match
            best_match = max(matches, key=lambda x: x[1])
            intent, confidence, pattern = best_match
            logger.info(f"✅ Intent: {intent} (confidence: {confidence:.2f}, pattern: '{pattern}')")
            return intent, confidence
        
        logger.info("❓ No confident intent match - returning 'unknown'")
        return "unknown", 0.0

    def extract_participants(self, text: str) -> List[str]:
        """
        Extract participant names from text.
        Examples:
            "meeting with John" -> ["John"]
            "call with Sarah and Mike" -> ["Sarah", "Mike"]
            "coffee with the team" -> ["team"]
        """
        participants = []
        
        # Pattern: "with [name]", "and [name]"
        with_pattern = r'with\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)'
        and_pattern = r'and\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)'
        
        with_matches = re.findall(with_pattern, text)
        and_matches = re.findall(and_pattern, text)
        
        participants.extend(with_matches)
        participants.extend(and_matches)
        
        if participants:
            logger.info(f"👥 Extracted participants: {participants}")
        
        return participants

    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Enhanced analysis with confidence scoring and participant extraction.
        """
        intent, confidence = self.detect_intent_with_confidence(text)
        
        return {
            "intent": intent,
            "intent_confidence": confidence,
            "datetime": self.extract_datetime(text),
            "priority": self.detect_priority(text),
            "participants": self.extract_participants(text),
            "layer": "PatternMatching (Layer 1)"
        } 
    
    def sanitize_time(self, text: str) -> str:
        """
        Fixes common time format issues while preserving am/pm markers.
        For example: "4:30pm" stays "4:30pm" (dateparser handles this)
        Only fix invalid times like "20 am" (hour > 12 with am/pm).
        """
        # Fix: "20 am" or "15 pm" -> remove am/pm if hour > 12 (invalid)
        def fix_hour(match):
            hour = int(match.group(1))
            minute_part = match.group(2) if match.group(2) else ""
            suffix = match.group(3) if len(match.groups()) >= 3 else ""
            
            # If hour > 12 AND has am/pm suffix, it's invalid - convert to 24h format
            if hour > 12 and suffix.lower() in ['am', 'pm']:
                # Remove the invalid am/pm
                return f"{hour}{minute_part}"
            return match.group(0)  # Keep original
        
        # Regex to find "XX(:MM) am/pm" - be careful not to break valid times
        text = re.sub(r'\b(\d{1,2})(:(\d{2}))?\s*(am|pm)\b', fix_hour, text, flags=re.IGNORECASE)
        return text

    def extract_datetime(self, text: str) -> Optional[datetime]:
        """
        Extracts date and time from text using regex patterns first, then dateparser.
        """
        logger.info(f"🔍 Attempting to extract datetime from: '{text}'")
        
        # Pre-process to fix time issues
        text_sanitized = self.sanitize_time(text)
        if text != text_sanitized:
            logger.info(f"  ✨ Sanitized text: '{text}' -> '{text_sanitized}'")
        
        text_lower = text_sanitized.lower()
        logger.info(f"  🔍 Searching in text: '{text_lower}'")
        
        # Strategy 1: Try regex patterns first (fastest and most reliable)
        logger.info("  Strategy 1: Trying regex patterns...")
        for i, pattern in enumerate(self.datetime_patterns):
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                logger.info(f"  ✅ Regex match found with pattern {i}: {match.groups()}")
                try:
                    # Use dateparser on the matched portion for accurate parsing
                    matched_text = match.group(0)
                    dt = dateparser.parse(matched_text, settings={
                        'PREFER_DATES_FROM': 'future',
                        'RELATIVE_BASE': datetime.now(),
                    })
                    if dt:
                        logger.info(f"  ✅ Successfully extracted datetime: {dt}")
                        return dt
                except Exception as e:
                    logger.warning(f"  ⚠️ Regex match but parsing failed: {e}")
                    continue
        
        # Strategy 2: Try dateparser on full text
        logger.info("  Strategy 2: Trying dateparser on full text...")
        try:
            dt = dateparser.parse(text_sanitized, settings={
                'PREFER_DATES_FROM': 'future',
                'RELATIVE_BASE': datetime.now(),
                'STRICT_PARSING': False,
                'RETURN_AS_TIMEZONE_AWARE': False,
            })
            if dt:
                logger.info(f"  ✅ Successfully extracted datetime: {dt}")
                return dt
            else:
                logger.info(f"  ⚠️ Dateparser returned None")
        except Exception as e:
            logger.warning(f"  ❌ Dateparser failed: {e}")
        
        logger.warning("⚠️ All datetime extraction strategies failed")
        return None

    def detect_intent(self, text: str) -> str:
        """
        Classifies intent based on keyword patterns.
        """
        text_lower = text.lower()
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    logger.info(f"✅ Intent detected: {intent} (matched pattern: '{pattern}')")
                    return intent
        logger.info("❓ No intent pattern matched - returning 'unknown'")
        return "unknown"

    def detect_priority(self, text: str) -> str:
        """
        Detects priority based on keywords.
        """
        text_lower = text.lower()
        for priority, keywords in self.priority_keywords.items():
            if any(k in text_lower for k in keywords):
                logger.info(f"🔺 Priority detected: {priority}")
                return priority
        return "regular"
