"""
NLP Helper Functions
====================

Natural language processing utilities for text analysis, extraction, and manipulation.
"""

import re
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger("CalyX-NLP")

# ═══════════════════════════════════════════
# TEXT NORMALIZATION
# ═══════════════════════════════════════════

def normalize_text(text: str, lowercase: bool = True, remove_punctuation: bool = False) -> str:
    """
    Normalize text for processing.
    
    Args:
        text: Input text
        lowercase: Convert to lowercase
        remove_punctuation: Remove punctuation marks
    
    Returns:
        Normalized text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    if lowercase:
        text = text.lower()
    
    if remove_punctuation:
        text = re.sub(r'[^\w\s]', '', text)
    
    return text


def tokenize(text: str) -> List[str]:
    """
    Simple word tokenization.
    
    Args:
        text: Input text
    
    Returns:
        List of tokens (words)
    """
    # Split on whitespace and punctuation
    tokens = re.findall(r'\b\w+\b', text.lower())
    return tokens


def lemmatize(word: str) -> str:
    """
    Basic lemmatization (simplified version without external libraries).
    
    Args:
        word: Word to lemmatize
    
    Returns:
        Lemmatized word
    """
    # Simple suffix stripping rules
    word = word.lower()
    
    # Remove common suffixes
    if word.endswith('ing') and len(word) > 6:
        return word[:-3]
    elif word.endswith('ed') and len(word) > 5:
        return word[:-2]
    elif word.endswith('s') and len(word) > 3 and not word.endswith('ss'):
        return word[:-1]
    
    return word

# ═══════════════════════════════════════════
# ENTITY EXTRACTION
# ═══════════════════════════════════════════

def extract_numbers(text: str) -> List[int]:
    """
    Extract all numbers from text.
    
    Args:
        text: Input text
    
    Returns:
        List of integers
    """
    numbers = re.findall(r'\d+', text)
    return [int(n) for n in numbers]


def extract_phone_numbers(text: str) -> List[str]:
    """
    Extract phone numbers from text.
    
    Args:
        text: Input text
    
    Returns:
        List of phone numbers
    """
    # Patterns for various phone number formats
    patterns = [
        r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # (123) 456-7890 or 123-456-7890
        r'\d{10}',  # 1234567890
        r'\+\d{1,3}[-.\s]?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',  # +1 123-456-7890
    ]
    
    phone_numbers = []
    for pattern in patterns:
        matches = re.findall(pattern, text)
        phone_numbers.extend(matches)
    
    return phone_numbers


def extract_emails(text: str) -> List[str]:
    """
    Extract email addresses from text.
    
    Args:
        text: Input text
    
    Returns:
        List of email addresses
    """
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(pattern, text)
    return emails


def extract_urls(text: str) -> List[str]:
    """
    Extract URLs from text.
    
    Args:
        text: Input text
    
    Returns:
        List of URLs
    """
    pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    urls = re.findall(pattern, text)
    return urls


def extract_entities(text: str) -> Dict[str, List[str]]:
    """
    Extract various entities from text (simplified NER).
    
    Args:
        text: Input text
    
    Returns:
        Dictionary with entity types and their values
    """
    entities = {
        "numbers": extract_numbers(text),
        "emails": extract_emails(text),
        "phones": extract_phone_numbers(text),
        "urls": extract_urls(text),
    }
    
    return entities

# ═══════════════════════════════════════════
# TIME EXTRACTION
# ═══════════════════════════════════════════

def extract_time_from_text(text: str) -> Optional[Dict[str, int]]:
    """
    Extract time information from text.
    
    Args:
        text: Input text
    
    Returns:
        Dictionary with 'hour' and 'minute' or None
    """
    # Pattern: "2pm", "14:00", "2:30 PM", etc.
    patterns = [
        r'(\d{1,2}):(\d{2})\s*(am|pm)?',  # 2:30 PM
        r'(\d{1,2})\s*(am|pm)',  # 2 PM
        r'(\d{1,2})h(\d{2})',  # 14h00
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            groups = match.groups()
            hour = int(groups[0])
            minute = int(groups[1]) if len(groups) > 1 and groups[1] and groups[1].isdigit() else 0
            period = groups[-1] if len(groups) > 2 else None
            
            # Convert to 24-hour format
            if period:
                if period.lower() == 'pm' and hour != 12:
                    hour += 12
                elif period.lower() == 'am' and hour == 12:
                    hour = 0
            
            return {"hour": hour, "minute": minute}
    
    return None

# ═══════════════════════════════════════════
# TEXT ANALYSIS
# ═══════════════════════════════════════════

def is_question(text: str) -> bool:
    """
    Determine if text is a question.
    
    Args:
        text: Input text
    
    Returns:
        True if text appears to be a question
    """
    text = text.strip()
    
    # Check for question mark
    if text.endswith('?'):
        return True
    
    # Check for question words at the start
    question_words = ['what', 'when', 'where', 'who', 'whom', 'whose', 'why', 'how', 'which', 'can', 'could', 'would', 'should', 'is', 'are', 'do', 'does', 'did']
    first_word = text.split()[0].lower() if text.split() else ''
    
    return first_word in question_words


def get_sentiment(text: str) -> str:
    """
    Simple sentiment analysis (positive, negative, neutral).
    
    Args:
        text: Input text
    
    Returns:
        "positive", "negative", or "neutral"
    """
    text_lower = text.lower()
    
    # Simple keyword-based sentiment
    positive_words = ['good', 'great', 'awesome', 'excellent', 'perfect', 'love', 'yes', 'happy', 'wonderful', 'amazing', 'fantastic', 'best']
    negative_words = ['bad', 'terrible', 'awful', 'hate', 'no', 'never', 'worst', 'horrible', 'poor', 'useless', 'wrong', 'fail']
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    if positive_count > negative_count:
        return "positive"
    elif negative_count > positive_count:
        return "negative"
    else:
        return "neutral"


def detect_language(text: str) -> str:
    """
    Simple language detection (English only for now).
    
    Args:
        text: Input text
    
    Returns:
        Language code (e.g., "en")
    """
    # Placeholder - always returns English
    # In a real implementation, use langdetect or similar library
    return "en"


def count_words(text: str) -> int:
    """
    Count words in text.
    
    Args:
        text: Input text
    
    Returns:
        Word count
    """
    return len(tokenize(text))


def get_text_stats(text: str) -> Dict[str, int]:
    """
    Get various statistics about text.
    
    Args:
        text: Input text
    
    Returns:
        Dictionary with statistics
    """
    tokens = tokenize(text)
    
    return {
        "characters": len(text),
        "characters_no_spaces": len(text.replace(' ', '')),
        "words": len(tokens),
        "sentences": text.count('.') + text.count('!') + text.count('?'),
        "unique_words": len(set(tokens)),
    }

# ═══════════════════════════════════════════
# TEXT TRANSFORMATION
# ═══════════════════════════════════════════

def abbreviate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Abbreviate long text.
    
    Args:
        text: Input text
        max_length: Maximum length
        suffix: Suffix to add if truncated
    
    Returns:
        Abbreviated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)].rsplit(' ', 1)[0] + suffix


def capitalize_sentences(text: str) -> str:
    """
    Capitalize first letter of each sentence.
    
    Args:
        text: Input text
    
    Returns:
        Text with capitalized sentences
    """
    sentences = re.split(r'([.!?]\s*)', text)
    capitalized = []
    
    for i, sentence in enumerate(sentences):
        if i % 2 == 0 and sentence:  # Every other item is the sentence
            capitalized.append(sentence[0].upper() + sentence[1:] if sentence else '')
        else:
            capitalized.append(sentence)
    
    return ''.join(capitalized)


def remove_stopwords(text: str, custom_stopwords: Optional[List[str]] = None) -> str:
    """
    Remove common stopwords from text.
    
    Args:
        text: Input text
        custom_stopwords: Optional custom stopword list
    
    Returns:
        Text with stopwords removed
    """
    # Common English stopwords
    stopwords = {
        'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
        'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
        'to', 'was', 'will', 'with'
    }
    
    if custom_stopwords:
        stopwords.update(custom_stopwords)
    
    words = tokenize(text)
    filtered_words = [word for word in words if word.lower() not in stopwords]
    
    return ' '.join(filtered_words)

# ═══════════════════════════════════════════
# PATTERN MATCHING HELPERS
# ═══════════════════════════════════════════

def extract_quoted_text(text: str) -> List[str]:
    """
    Extract text within quotes.
    
    Args:
        text: Input text
    
    Returns:
        List of quoted strings
    """
    # Match text within double or single quotes
    pattern = r'["\']([^"\']+)["\']'
    matches = re.findall(pattern, text)
    return matches


def extract_hashtags(text: str) -> List[str]:
    """
    Extract hashtags from text.
    
    Args:
        text: Input text
    
    Returns:
        List of hashtags (without #)
    """
    pattern = r'#(\w+)'
    hashtags = re.findall(pattern, text)
    return hashtags


def extract_mentions(text: str) -> List[str]:
    """
    Extract @mentions from text.
    
    Args:
        text: Input text
    
    Returns:
        List of mentions (without @)
    """
    pattern = r'@(\w+)'
    mentions = re.findall(pattern, text)
    return mentions


def contains_urgent_keywords(text: str) -> bool:
    """
    Check if text contains urgent/priority keywords.
    
    Args:
        text: Input text
    
    Returns:
        True if urgent keywords found
    """
    urgent_keywords = ['urgent', 'asap', 'immediately', 'critical', 'emergency', 'high priority', 'important']
    text_lower = text.lower()
    
    return any(keyword in text_lower for keyword in urgent_keywords)