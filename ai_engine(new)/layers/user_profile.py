"""
User profile management - learns user preferences, patterns, and habits.
This makes the AI truly personalized like a human assistant.
"""

from typing import Dict, List, Any
from datetime import datetime, time
from collections import defaultdict
import json
import os
import logging

logger = logging.getLogger("CalyX-UserProfile")

class UserProfile:
    def __init__(self, profile_file: str = "user_profile.json"):
        self.profile_file = profile_file
        self.profile = self._load_profile()
    
    def _load_profile(self) -> Dict:
        """Load user profile from file."""
        if os.path.exists(self.profile_file):
            try:
                with open(self.profile_file, 'r') as f:
                    profile = json.load(f)
                    logger.info(f"✅ Loaded user profile")
                    return profile
            except Exception as e:
                logger.warning(f"⚠️ Failed to load profile: {e}")
        
        # Default profile
        return {
            "preferences": {
                "working_hours": {"start": "09:00", "end": "18:00"},
                "lunch_break": {"start": "12:00", "end": "13:00"},
                "preferred_meeting_duration": 60,
                "buffer_between_meetings": 15,
                "focus_hours": ["09:00-11:00", "14:00-16:00"],
                "preferred_meeting_times": ["10:00", "14:00", "15:00"]
            },
            "patterns": {
                "frequent_contacts": {},
                "common_meeting_titles": {},
                "rescheduling_patterns": {},
                "productive_hours": {}
            },
            "statistics": {
                "total_meetings_scheduled": 0,
                "total_tasks_completed": 0,
                "meetings_rescheduled": 0,
                "conflicts_detected": 0
            },
            "habits": {
                "morning_person": None,  # True/False/None
                "preferred_day_for_meetings": None,
                "average_meeting_duration": 60
            }
        }
    
    def _save_profile(self):
        """Save profile to file."""
        try:
            with open(self.profile_file, 'w') as f:
                json.dump(self.profile, f, indent=2)
            logger.info("✅ Profile saved")
        except Exception as e:
            logger.error(f"❌ Failed to save profile: {e}")
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference."""
        return self.profile["preferences"].get(key, default)
    
    def set_preference(self, key: str, value: Any):
        """Set a user preference."""
        self.profile["preferences"][key] = value
        self._save_profile()
        logger.info(f"✅ Updated preference: {key} = {value}")
    
    def record_meeting_scheduled(self, datetime_obj: datetime, title: str, participants: List[str] = None):
        """
        Learn from scheduled meetings to detect patterns.
        """
        hour = datetime_obj.hour
        day = datetime_obj.strftime("%A")
        
        # Update statistics
        self.profile["statistics"]["total_meetings_scheduled"] += 1
        
        # Track productive hours (when user schedules meetings)
        hour_key = f"{hour:02d}:00"
        if hour_key not in self.profile["patterns"]["productive_hours"]:
            self.profile["patterns"]["productive_hours"][hour_key] = 0
        self.profile["patterns"]["productive_hours"][hour_key] += 1
        
        # Track common meeting titles
        if title not in self.profile["patterns"]["common_meeting_titles"]:
            self.profile["patterns"]["common_meeting_titles"][title] = 0
        self.profile["patterns"]["common_meeting_titles"][title] += 1
        
        # Track frequent contacts
        if participants:
            for person in participants:
                if person not in self.profile["patterns"]["frequent_contacts"]:
                    self.profile["patterns"]["frequent_contacts"][person] = 0
                self.profile["patterns"]["frequent_contacts"][person] += 1
        
        self._save_profile()
        logger.info(f"📊 Learned from meeting: {title} at {hour_key} on {day}")
    
    def record_conflict_resolved(self, original_time: datetime, new_time: datetime):
        """Learn from rescheduling patterns."""
        self.profile["statistics"]["conflicts_detected"] += 1
        self.profile["statistics"]["meetings_rescheduled"] += 1
        self._save_profile()
    
    def is_productive_hour(self, hour: int) -> bool:
        """Check if a given hour is typically productive for user."""
        focus_hours = self.profile["preferences"]["focus_hours"]
        for period in focus_hours:
            start_str, end_str = period.split("-")
            start_hour = int(start_str.split(":")[0])
            end_hour = int(end_str.split(":")[0])
            
            if start_hour <= hour < end_hour:
                return True
        
        return False
    
    def get_preferred_meeting_times(self) -> List[str]:
        """Get user's preferred meeting times based on history."""
        # If we have learned patterns, use them
        if self.profile["patterns"]["productive_hours"]:
            sorted_hours = sorted(
                self.profile["patterns"]["productive_hours"].items(),
                key=lambda x: x[1],
                reverse=True
            )
            return [hour for hour, _ in sorted_hours[:5]]
        
        # Otherwise use defaults
        return self.profile["preferences"]["preferred_meeting_times"]
    
    def get_frequent_contacts(self, top_n: int = 5) -> List[str]:
        """Get most frequent meeting participants."""
        contacts = self.profile["patterns"]["frequent_contacts"]
        sorted_contacts = sorted(contacts.items(), key=lambda x: x[1], reverse=True)
        return [name for name, _ in sorted_contacts[:top_n]]
    
    def suggest_duration_for_title(self, title: str) -> int:
        """Suggest meeting duration based on title."""
        title_lower = title.lower()
        
        # Common patterns
        if "coffee" in title_lower or "catch up" in title_lower:
            return 30
        elif "lunch" in title_lower or "dinner" in title_lower:
            return 90
        elif "quick" in title_lower or "brief" in title_lower:
            return 15
        elif "standup" in title_lower or "daily" in title_lower:
            return 15
        elif "review" in title_lower or "presentation" in title_lower:
            return 60
        
        # Use learned average
        return self.profile["habits"]["average_meeting_duration"]
    
    def generate_insights(self) -> List[str]:
        """Generate insights about user's scheduling patterns."""
        insights = []
        
        # Meeting frequency
        total_meetings = self.profile["statistics"]["total_meetings_scheduled"]
        if total_meetings > 10:
            insights.append(f"You've scheduled {total_meetings} meetings so far!")
        
        # Conflict rate
        conflicts = self.profile["statistics"]["conflicts_detected"]
        if total_meetings > 0:
            conflict_rate = (conflicts / total_meetings) * 100
            if conflict_rate > 20:
                insights.append(f"⚠️ {conflict_rate:.0f}% of your meetings had conflicts. Consider spacing them out more.")
        
        # Peak meeting times
        if self.profile["patterns"]["productive_hours"]:
            peak_hour = max(self.profile["patterns"]["productive_hours"], 
                          key=self.profile["patterns"]["productive_hours"].get)
            insights.append(f"📊 You schedule most meetings around {peak_hour}")
        
        # Frequent contacts
        frequent = self.get_frequent_contacts(3)
        if frequent:
            insights.append(f"👥 You meet most often with: {', '.join(frequent)}")
        
        return insights