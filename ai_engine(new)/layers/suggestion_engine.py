from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger("CalyX-Suggestions")

class SuggestionEngine:
    def __init__(self, user_profile, event_storage, scheduler):
        self.user_profile = user_profile
        self.event_storage = event_storage
        self.scheduler = scheduler
    
    def generate_daily_briefing(self) -> Dict[str, Any]:
        """
        Generate morning briefing with schedule overview and suggestions.
        """
        today = datetime.now()
        meetings_today = self.event_storage.get_meetings_for_date(today)
        upcoming_week = self.event_storage.get_upcoming_meetings(7)
        
        briefing = {
            "greeting": self._get_time_based_greeting(),
            "summary": {},
            "suggestions": [],
            "warnings": [],
            "motivational_message": None
        }
        
        # Summary
        briefing["summary"]["meetings_today"] = len(meetings_today)
        briefing["summary"]["meetings_this_week"] = len(upcoming_week)
        
        # Analyze today's schedule
        if meetings_today:
            # Check for back-to-back meetings
            for i in range(len(meetings_today) - 1):
                current_end = datetime.fromisoformat(meetings_today[i]["datetime"]) + timedelta(minutes=60)
                next_start = datetime.fromisoformat(meetings_today[i+1]["datetime"])
                
                gap_minutes = (next_start - current_end).total_seconds() / 60
                
                if gap_minutes < 15:
                    briefing["warnings"].append(
                        f"⚠️ Back-to-back meetings: {meetings_today[i]['title']} → {meetings_today[i+1]['title']}. "
                        f"Consider adding a {15-int(gap_minutes)} minute buffer."
                    )
            
            # Check if user has lunch break
            has_lunch_break = self._check_lunch_break(meetings_today)
            if not has_lunch_break:
                briefing["suggestions"].append(
                    "🍽️ No lunch break scheduled today. Want me to block 12-1pm?"
                )
            
            # First meeting prep reminder
            first_meeting = meetings_today[0]
            first_time = datetime.fromisoformat(first_meeting["datetime"])
            minutes_until = (first_time - datetime.now()).total_seconds() / 60
            
            if 30 < minutes_until < 120:
                briefing["suggestions"].append(
                    f"📝 Your first meeting ('{first_meeting['title']}') is in {int(minutes_until)} minutes. Need time to prepare?"
                )
        
        else:
            briefing["motivational_message"] = "🎉 You have a free day! Perfect time for focused work."
            briefing["suggestions"].append(
                "💡 Want me to block some focus time for your important tasks?"
            )
        
        # Weekly outlook
        if len(upcoming_week) > 15:
            briefing["warnings"].append(
                f"📊 You have {len(upcoming_week)} meetings this week - that's quite busy! Consider if any can be rescheduled."
            )
        
        return briefing
    
    def suggest_optimal_meeting_time(self, duration_minutes: int, priority: str, participants: List[str] = None) -> List[Dict]:
        """
        Suggest 3 best meeting times based on user preferences and schedule.
        """
        suggestions = []
        
        # Get next 7 days
        for days_ahead in range(7):
            check_date = datetime.now() + timedelta(days=days_ahead)
            
            # Get free slots for this day
            free_slots = self.scheduler.find_free_slots(
                check_date.strftime("%Y-%m-%d"),
                duration_minutes
            )
            
            for slot in free_slots:
                score = self._score_time_slot(slot, priority, check_date)
                
                suggestions.append({
                    "datetime": f"{check_date.strftime('%Y-%m-%d')} {slot['start']}",
                    "date_friendly": check_date.strftime("%A, %B %d"),
                    "time_friendly": slot['start'],
                    "duration": duration_minutes,
                    "score": score,
                    "reasoning": self._explain_score(slot, score, check_date)
                })
        
        # Sort by score and return top 3
        suggestions.sort(key=lambda x: x["score"], reverse=True)
        return suggestions[:3]
    
    def suggest_task_scheduling(self, task_title: str, estimated_hours: float, deadline: Optional[datetime] = None) -> Dict:
        """
        Suggest when to work on a task based on free time and preferences.
        """
        suggestion = {
            "recommended_slots": [],
            "reasoning": []
        }
        
        # Calculate how many work sessions needed
        sessions_needed = max(1, int(estimated_hours / 2))  # 2-hour sessions
        
        # Find focus time slots
        for days_ahead in range(7):
            check_date = datetime.now() + timedelta(days=days_ahead)
            
            # Check if it's a weekday
            if check_date.weekday() >= 5:  # Weekend
                continue
            
            # Look for morning focus time (9-11 AM)
            morning_slot = {
                "date": check_date.strftime("%Y-%m-%d"),
                "time": "09:00",
                "duration": 120,
                "type": "Deep focus work"
            }
            
            # Check if slot is free
            conflicts = self.scheduler.check_conflicts(
                check_date.replace(hour=9, minute=0),
                120
            )
            
            if not conflicts:
                suggestion["recommended_slots"].append(morning_slot)
                
                if len(suggestion["recommended_slots"]) >= sessions_needed:
                    break
        
        # Generate reasoning
        if suggestion["recommended_slots"]:
            suggestion["reasoning"].append(
                f"💡 I found {len(suggestion['recommended_slots'])} morning slots - your most productive time!"
            )
            
            if deadline:
                days_until_deadline = (deadline - datetime.now()).days
                if days_until_deadline < len(suggestion["recommended_slots"]):
                    suggestion["reasoning"].append(
                        f"⚠️ Deadline is in {days_until_deadline} days - I recommend starting ASAP!"
                    )
        else:
            suggestion["reasoning"].append(
                "⚠️ Your schedule is quite full. Consider rescheduling some meetings to make room for this task."
            )
        
        return suggestion
    
    def suggest_break_times(self) -> List[str]:
        """Suggest when user should take breaks based on schedule."""
        today = datetime.now()
        meetings_today = self.event_storage.get_meetings_for_date(today)
        
        suggestions = []
        
        if len(meetings_today) >= 4:
            suggestions.append(
                "☕ You have a busy day! Remember to take short breaks between meetings to stay energized."
            )
        
        return suggestions
    
    def detect_scheduling_patterns(self) -> List[str]:
        """
        Analyze user's scheduling patterns and provide insights.
        """
        insights = self.user_profile.generate_insights()
        
        # Add AI-generated suggestions
        total_meetings = self.user_profile.profile["statistics"]["total_meetings_scheduled"]
        
        if total_meetings > 20:
            # User has enough data for pattern analysis
            preferred_times = self.user_profile.get_preferred_meeting_times()
            insights.append(
                f"💡 Based on your history, you prefer meetings around {', '.join(preferred_times[:3])}"
            )
        
        return insights
    
    def _score_time_slot(self, slot: Dict, priority: str, date: datetime) -> int:
        """
        Score a time slot based on multiple factors.
        Higher score = better time.
        """
        score = 100  # Base score
        
        hour = int(slot['start'].split(':')[0])
        
        # Prefer productive hours
        if self.user_profile.is_productive_hour(hour):
            score += 30
        
        # Prefer preferred meeting times
        if slot['start'] in self.user_profile.get_preference("preferred_meeting_times", []):
            score += 25
        
        # Avoid lunch time
        if 12 <= hour < 13:
            score -= 40
        
        # High priority meetings get morning slots
        if priority == "high" and hour < 12:
            score += 20
        
        # Avoid end of day
        if hour >= 17:
            score -= 20
        
        # Prefer weekdays over weekends
        if date.weekday() >= 5:
            score -= 30
        
        return score
    
    def _explain_score(self, slot: Dict, score: int, date: datetime) -> str:
        """Generate human-readable reasoning for the score."""
        reasons = []
        
        hour = int(slot['start'].split(':')[0])
        
        if score > 130:
            reasons.append("✨ Excellent time")
        elif score > 110:
            reasons.append("👍 Good time")
        elif score > 90:
            reasons.append("👌 Decent time")
        else:
            reasons.append("⚠️ Not ideal")
        
        if self.user_profile.is_productive_hour(hour):
            reasons.append("during your productive hours")
        
        if 12 <= hour < 13:
            reasons.append("but it's lunch time")
        
        if hour >= 17:
            reasons.append("but it's late in the day")
        
        return " - " + ", ".join(reasons)
    
    def _check_lunch_break(self, meetings: List[Dict]) -> bool:
        """Check if user has a lunch break between meetings."""
        lunch_start = 12
        lunch_end = 13
        
        for meeting in meetings:
            meeting_time = datetime.fromisoformat(meeting["datetime"])
            hour = meeting_time.hour
            
            if lunch_start <= hour < lunch_end:
                return False  # Meeting during lunch
        
        return True
    
    def _get_time_based_greeting(self) -> str:
        """Generate greeting based on time of day."""
        hour = datetime.now().hour
        
        if 5 <= hour < 12:
            return "🌅 Good morning!"
        elif 12 <= hour < 17:
            return "☀️ Good afternoon!"
        elif 17 <= hour < 21:
            return "🌆 Good evening!"
        else:
            return "🌙 Good night!"