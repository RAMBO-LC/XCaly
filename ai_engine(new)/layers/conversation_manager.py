"""
Manages multi-turn conversations with context retention and state tracking.
This is the "brain" that remembers what user said before.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

logger = logging.getLogger("CalyX-Conversation")

class ConversationManager:
    def __init__(self, max_history: int = 10):
        self.max_history = max_history
        self.conversation_history: List[Dict] = []
        self.current_context: Dict[str, Any] = {}
        self.pending_clarifications: List[Dict] = []
        
    def add_turn(self, user_message: str, ai_response: str, analysis: Dict):
        """
        Record a conversation turn.
        
        Args:
            user_message: What user said
            ai_response: AI's response
            analysis: Pattern matching results
        """
        turn = {
            "timestamp": datetime.now().isoformat(),
            "user": user_message,
            "ai": ai_response,
            "intent": analysis.get("intent"),
            "datetime": analysis.get("datetime"),
            "priority": analysis.get("priority")
        }
        
        self.conversation_history.append(turn)
        
        # Keep only recent history
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)
        
        logger.info(f"💬 Conversation turn added (history size: {len(self.conversation_history)})")
    
    def get_recent_context(self, n: int = 3) -> List[Dict]:
        """Get last N conversation turns for context."""
        return self.conversation_history[-n:]
    
    def get_last_datetime(self) -> Optional[datetime]:
        """Get the last mentioned datetime from conversation."""
        for turn in reversed(self.conversation_history):
            if turn.get("datetime"):
                return turn["datetime"]
        return None
    
    def get_last_intent(self) -> Optional[str]:
        """Get the last detected intent."""
        if self.conversation_history:
            return self.conversation_history[-1].get("intent")
        return None
    
    def infer_context(self, current_text: str) -> Dict[str, Any]:
        """
        Infer missing information from conversation history.
        
        Example:
            User: "Schedule meeting tomorrow at 2pm"
            AI: "With whom?"
            User: "John" <- This needs context
        """
        context = {
            "has_time_reference": False,
            "has_person_reference": False,
            "inferred_datetime": None,
            "inferred_participants": []
        }
        
        # Check if current message has time/date info
        if any(word in current_text.lower() for word in ["tomorrow", "today", "monday", "am", "pm", "at"]):
            context["has_time_reference"] = True
        
        # Check if current message has person reference
        if any(word in current_text.lower() for word in ["with", "and", "meet"]):
            context["has_person_reference"] = True
        
        # If missing datetime, use last mentioned
        if not context["has_time_reference"]:
            last_dt = self.get_last_datetime()
            if last_dt:
                context["inferred_datetime"] = last_dt
                logger.info(f"📅 Inferred datetime from history: {last_dt}")
        
        return context
    
    def set_pending_proposal(self, proposal: Dict):
        """Store a pending action that needs confirmation."""
        self.current_context["pending_proposal"] = proposal
        logger.info(f"⏳ Pending proposal set: {proposal.get('type')}")
    
    def get_pending_proposal(self) -> Optional[Dict]:
        """Retrieve pending proposal."""
        return self.current_context.get("pending_proposal")
    
    def clear_pending_proposal(self):
        """Clear pending proposal after confirmation/rejection."""
        if "pending_proposal" in self.current_context:
            del self.current_context["pending_proposal"]
            logger.info("✅ Pending proposal cleared")
    
    def add_clarification_needed(self, question: str, field: str):
        """Track what information we're waiting for."""
        self.pending_clarifications.append({
            "question": question,
            "field": field,
            "asked_at": datetime.now()
        })
    
    def has_pending_clarifications(self) -> bool:
        """Check if we're waiting for user input."""
        return len(self.pending_clarifications) > 0
    
    def get_pending_clarification(self) -> Optional[Dict]:
        """Get the current pending clarification."""
        if self.pending_clarifications:
            return self.pending_clarifications[-1]
        return None
    
    def resolve_clarification(self):
        """Mark clarification as resolved."""
        if self.pending_clarifications:
            self.pending_clarifications.pop()
    
    def get_summary(self) -> str:
        """
        Generate a conversation summary for LLM context.
        """
        if not self.conversation_history:
            return "No previous conversation."
        
        recent = self.get_recent_context(5)
        summary_lines = []
        
        for turn in recent:
            summary_lines.append(f"User: {turn['user']}")
            summary_lines.append(f"Assistant: {turn['ai']}")
        
        return "\n".join(summary_lines)