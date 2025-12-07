"""
CalyX AI Engine - Core Layers
==============================

This package contains all the core AI processing layers:
- Pattern Matching: Fast regex-based intent detection
- TinyLM: Lightweight language model for complex queries
- Rule-Based Scheduling: Smart calendar management
- Email Intelligence: Email parsing and meeting extraction
- Context Engine: Environmental context (weather, traffic, etc.)
- Event Storage: Persistent event and task storage
- Conversation Manager: Multi-turn dialogue tracking
- Typo Corrector: Spelling and grammar correction
- User Profile: User preferences and pattern learning
- Suggestion Engine: Proactive AI recommendations
"""

__version__ = "2.0.0"
__author__ = "CalyX Team"

# Import all layers for easy access
from .pattern_matching import PatternMatchingEngine
from .tinylm import TinyLMEngine
from .rule_based import RuleBasedScheduling
from .email_intelligence import EmailIntelligence
from .context_engine import ContextEngine
from .event_storage import EventStorage
from .conversation_manager import ConversationManager
from .typo_corrector import TypoCorrector
from .user_profile import UserProfile
from .suggestion_engine import SuggestionEngine

__all__ = [
    "PatternMatchingEngine",
    "TinyLMEngine",
    "RuleBasedScheduling",
    "EmailIntelligence",
    "ContextEngine",
    "EventStorage",
    "ConversationManager",
    "TypoCorrector",
    "UserProfile",
    "SuggestionEngine",
]

# Layer initialization order (for reference)
INIT_ORDER = [
    "PatternMatchingEngine",    # 1. Fast pattern matching
    "TypoCorrector",             # 2. Text preprocessing
    "ConversationManager",       # 3. Context tracking
    "UserProfile",               # 4. User learning
    "RuleBasedScheduling",       # 5. Scheduling logic
    "EventStorage",              # 6. Data persistence
    "SuggestionEngine",          # 7. AI suggestions
    "TinyLMEngine",              # 8. LLM (background load)
    "EmailIntelligence",         # 9. Email integration
    "ContextEngine",             # 10. Environmental context
]

# Configuration defaults
DEFAULT_CONFIG = {
    "pattern_matching": {
        "confidence_threshold": 0.7,
        "enable_fuzzy_matching": True,
    },
    "conversation": {
        "max_history": 10,
        "context_window": 5,
    },
    "typo_correction": {
        "similarity_threshold": 0.8,
        "auto_correct": True,
    },
    "scheduling": {
        "default_duration": 60,
        "buffer_minutes": 15,
        "working_hours": {"start": "09:00", "end": "18:00"},
    },
    "suggestions": {
        "proactive_mode": True,
        "max_suggestions": 3,
    },
    "llm": {
        "model_id": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
        "max_tokens": 128,
        "temperature": 0.7,
        "timeout_seconds": 3,
    }
}

def get_version():
    """Get the current version of CalyX AI Engine."""
    return __version__

def get_layer_info():
    """Get information about all available layers."""
    return {
        "version": __version__,
        "layers": __all__,
        "init_order": INIT_ORDER,
        "config": DEFAULT_CONFIG,
    }