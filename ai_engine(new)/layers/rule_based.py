from datetime import datetime, timedelta
from typing import List, Dict, Any

class RuleBasedScheduling:
    def __init__(self):
        # Mock database of events
        self.events = [
            {"title": "Team Sync", "start": datetime.now().replace(hour=10, minute=0), "end": datetime.now().replace(hour=11, minute=0), "priority": "regular"},
            {"title": "Client Call", "start": datetime.now().replace(hour=14, minute=0), "end": datetime.now().replace(hour=15, minute=0), "priority": "high"}
        ]
        
        self.user_preferences = {
            "working_hours": {"start": 9, "end": 17},
            "focus_time": ["09:00-11:00"],
            "lunch_break": "12:00-13:00"
        }

    def check_conflicts(self, start_time: datetime, duration_minutes: int = 60) -> List[Dict]:
        end_time = start_time + timedelta(minutes=duration_minutes)
        conflicts = []
        
        for event in self.events:
            # Simple overlap check
            if (start_time < event["end"]) and (end_time > event["start"]):
                conflicts.append(event)
                
        return conflicts

    def find_optimal_slot(self, duration_minutes: int = 60, priority: str = "regular") -> datetime:
        """
        Finds the next available slot based on preferences and existing events.
        """
        # Simplified logic: Check slots every 30 mins starting from now
        current_check = datetime.now().replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
        
        # Look ahead 48 hours
        for _ in range(48 * 2): 
            if self.is_within_working_hours(current_check):
                conflicts = self.check_conflicts(current_check, duration_minutes)
                if not conflicts:
                    return current_check
            current_check += timedelta(minutes=30)
            
        return None

    def is_within_working_hours(self, dt: datetime) -> bool:
        start_hour = self.user_preferences["working_hours"]["start"]
        end_hour = self.user_preferences["working_hours"]["end"]
        return start_hour <= dt.hour < end_hour

    def suggest_reschedule(self, conflict_event: Dict) -> datetime:
        """
        Suggests a new time for a conflicting event.
        """
        duration = (conflict_event["end"] - conflict_event["start"]).seconds // 60
        return self.find_optimal_slot(duration, conflict_event["priority"])
