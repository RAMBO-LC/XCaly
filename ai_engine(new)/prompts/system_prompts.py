import re
from typing import Dict, Tuple
from datetime import datetime


class ConversationManager:
    """
    Manages multi-turn conversations with context awareness and typo handling.
    """
    
    def __init__(self):
        self.conversation_history = []
        self.user_context = {}
        self.max_history = 10
        
    def process_message(self, user_input: str, user_id: str = None) -> Dict:
        """
        Process user input with typo correction and context awareness.
        """
        # 1. Clean and normalize input
        cleaned_input = self._clean_input(user_input)
        
        # 2. Check for typos and correct
        corrected_input = self._correct_typos(cleaned_input)
        
        # 3. Extract intent and entities
        intent, entities = self._extract_intent(corrected_input)
        
        # 4. Get context from history
        context = self._get_relevant_context(user_id)
        
        # 5. Store in history
        self._add_to_history(user_id, {
            "input": user_input,
            "cleaned": cleaned_input,
            "corrected": corrected_input,
            "intent": intent,
            "entities": entities,
            "timestamp": datetime.now(),
            "context_used": context
        })
        
        return {
            "processed_input": corrected_input,
            "intent": intent,
            "entities": entities,
            "context": context,
            "requires_clarification": self._needs_clarification(intent, entities)
        }
    
    def _clean_input(self, text: str) -> str:
        """Clean and normalize input text."""
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Handle common abbreviations
        replacements = {
            'tmrw': 'tomorrow',
            'tmw': 'tomorrow',
            'thru': 'through',
            'pls': 'please',
            'plz': 'please',
            'u': 'you',
            'r': 'are',
            'btw': 'by the way'
        }
        
        for abbr, full in replacements.items():
            text = re.sub(rf'\b{abbr}\b', full, text, flags=re.IGNORECASE)
        
        return text.lower()
    
    def _correct_typos(self, text: str) -> str:
        """Simple typo correction for calendar-related terms."""
        # Common calendar-related typos
        typo_dict = {
            'meating': 'meeting',
            'metting': 'meeting',
            'scedule': 'schedule',
            'shedule': 'schedule',
            'calender': 'calendar',
            'tomorow': 'tomorrow',
            'yesterday': 'yesterday',
            'apointment': 'appointment',
            'reminder': 'reminder',
            'confrence': 'conference'
        }
        
        words = text.split()
        corrected_words = []
        
        for word in words:
            if word in typo_dict:
                corrected_words.append(typo_dict[word])
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)
    
    def _extract_intent(self, text: str) -> Tuple[str, Dict]:
        """Extract intent and entities from text."""
        text_lower = text.lower()
        entities = {}
        
        # Check for different intents
        if any(word in text_lower for word in ['schedule', 'set up', 'create', 'book', 'add']):
            intent = "schedule_meeting"
            # Extract time, date, duration
            entities.update(self._extract_time_entities(text))
        elif any(word in text_lower for word in ['cancel', 'delete', 'remove']):
            intent = "cancel_meeting"
        elif any(word in text_lower for word in ['reschedule', 'move', 'change time']):
            intent = "reschedule_meeting"
        elif any(word in text_lower for word in ['what', 'when', 'next meeting', 'schedule today']):
            intent = "query_schedule"
        elif any(word in text_lower for word in ['free time', 'available', 'slot']):
            intent = "find_free_time"
        else:
            intent = "general_inquiry"
        
        return intent, entities
    
    def _extract_time_entities(self, text: str) -> Dict:
        """Extract time-related entities."""
        entities = {}
        
        # Simple regex patterns (in real implementation, use NLP)
        time_pattern = r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?'
        duration_pattern = r'(\d+)\s*(minute|hour|hr|h)'
        
        # Extract time
        time_match = re.search(time_pattern, text, re.IGNORECASE)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2)) if time_match.group(2) else 0
            period = time_match.group(3)
            
            if period and period.lower() == 'pm' and hour < 12:
                hour += 12
            elif period and period.lower() == 'am' and hour == 12:
                hour = 0
            
            entities['time'] = f"{hour:02d}:{minute:02d}"
        
        # Extract duration
        duration_match = re.search(duration_pattern, text, re.IGNORECASE)
        if duration_match:
            amount = int(duration_match.group(1))
            unit = duration_match.group(2).lower()
            
            if unit in ['hour', 'hr', 'h']:
                entities['duration'] = amount * 60
            else:
                entities['duration'] = amount
        
        return entities
    
    def _get_relevant_context(self, user_id: str) -> Dict:
        """Get relevant context from conversation history."""
        if not self.conversation_history:
            return {}
        
        # Get last few messages
        recent = [msg for msg in self.conversation_history[-3:] 
                 if msg.get('user_id') == user_id]
        
        context = {}
        
        # Look for ongoing conversations
        if recent:
            last_intent = recent[-1].get('intent')
            if last_intent in ['schedule_meeting', 'reschedule_meeting']:
                context['ongoing_action'] = last_intent
                context['previous_entities'] = recent[-1].get('entities', {})
        
        return context
    
    def _add_to_history(self, user_id: str, data: Dict):
        """Add message to conversation history."""
        data['user_id'] = user_id
        self.conversation_history.append(data)
        
        # Trim history
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]
    
    def _needs_clarification(self, intent: str, entities: Dict) -> bool:
        """Check if clarification is needed."""
        if intent == "schedule_meeting":
            required = ['time', 'duration']
            missing = [field for field in required if field not in entities]
            return len(missing) > 0
        
        return False
    
    def get_conversation_summary(self, user_id: str = None) -> str:
        """Get summary of recent conversation."""
        if not self.conversation_history:
            return "No recent conversation."
        
        relevant = [msg for msg in self.conversation_history 
                   if not user_id or msg.get('user_id') == user_id]
        
        if not relevant:
            return "No conversation for this user."
        
        summary = []
        for msg in relevant[-3:]:  # Last 3 messages
            summary.append(f"{msg.get('timestamp', '').strftime('%H:%M')}: {msg.get('input', '')}")
        
        return "\n".join(summary)