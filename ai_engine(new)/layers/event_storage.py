import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import logging

logger = logging.getLogger("CalyX-EventStorage")

class EventStorage:
    """
    Simple JSON-based event storage for scheduled meetings and tasks.
    In a production app, this would be a database.
    """
    
    def __init__(self, storage_file: str = "events.json"):
        self.storage_file = storage_file
        self.events = self._load_events()
    
    def _load_events(self) -> Dict[str, List[Dict]]:
        """Load events from JSON file."""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    data = json.load(f)
                    logger.info(f"✅ Loaded {len(data.get('meetings', []))} meetings from storage")
                    return data
            except Exception as e:
                logger.warning(f"⚠️ Failed to load events: {e}")
        
        return {"meetings": [], "tasks": []}
    
    def _save_events(self):
        """Save events to JSON file."""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(self.events, f, indent=2, default=str)
            logger.info(f"✅ Events saved to {self.storage_file}")
        except Exception as e:
            logger.error(f"❌ Failed to save events: {e}")
    
    def add_meeting(self, title: str, datetime_obj: datetime, reminder_minutes: int = 15) -> Dict:
        """
        Add a new meeting event.
        
        Args:
            title: Meeting title
            datetime_obj: Meeting datetime
            reminder_minutes: Minutes before event to remind (default 15)
        
        Returns:
            The created event dictionary
        """
        event = {
            "id": len(self.events["meetings"]) + 1,
            "type": "meeting",
            "title": title,
            "datetime": datetime_obj.isoformat(),
            "datetime_obj": datetime_obj,  # Keep object for sorting
            "reminder_minutes": reminder_minutes,
            "created_at": datetime.now().isoformat(),
            "status": "scheduled"
        }
        
        self.events["meetings"].append(event)
        # Sort by datetime
        self.events["meetings"].sort(key=lambda x: x["datetime"])
        self._save_events()
        
        logger.info(f"✅ Added meeting: {title} at {datetime_obj}")
        return event
    
    def add_task(self, title: str, priority: str = "medium", due_date: Optional[datetime] = None) -> Dict:
        """Add a new task."""
        event = {
            "id": len(self.events["tasks"]) + 1,
            "type": "task",
            "title": title,
            "priority": priority,
            "due_date": due_date.isoformat() if due_date else None,
            "created_at": datetime.now().isoformat(),
            "status": "pending"
        }
        
        self.events["tasks"].append(event)
        self._save_events()
        
        logger.info(f"✅ Added task: {title} ({priority})")
        return event
    
    def get_meetings_for_date(self, target_date: datetime) -> List[Dict]:
        """Get all meetings for a specific date."""
        result = []
        for meeting in self.events["meetings"]:
            meeting_date = datetime.fromisoformat(meeting["datetime"])
            if (meeting_date.year == target_date.year and 
                meeting_date.month == target_date.month and 
                meeting_date.day == target_date.day):
                result.append(meeting)
        
        result.sort(key=lambda x: x["datetime"])
        return result
    
    def get_all_meetings(self) -> List[Dict]:
        """Get all scheduled meetings."""
        # Clean up datetime_obj keys before returning
        meetings = []
        for m in self.events["meetings"]:
            clean_meeting = {k: v for k, v in m.items() if k != "datetime_obj"}
            meetings.append(clean_meeting)
        return meetings
    
    def get_upcoming_meetings(self, days: int = 7) -> List[Dict]:
        """Get meetings within the next N days."""
        now = datetime.now()
        upcoming = []
        
        for meeting in self.events["meetings"]:
            meeting_dt = datetime.fromisoformat(meeting["datetime"])
            days_until = (meeting_dt - now).days
            
            if 0 <= days_until <= days:
                clean_meeting = {k: v for k, v in meeting.items() if k != "datetime_obj"}
                upcoming.append(clean_meeting)
        
        upcoming.sort(key=lambda x: x["datetime"])
        return upcoming
    
    def get_all_tasks(self) -> List[Dict]:
        """Get all tasks."""
        return self.events["tasks"]
    
    def delete_meeting(self, meeting_id: int) -> bool:
        """Delete a meeting by ID."""
        for i, meeting in enumerate(self.events["meetings"]):
            if meeting["id"] == meeting_id:
                self.events["meetings"].pop(i)
                self._save_events()
                logger.info(f"✅ Deleted meeting {meeting_id}")
                return True
        return False
    
    def update_meeting(self, meeting_id: int, **kwargs) -> Optional[Dict]:
        """Update meeting properties."""
        for meeting in self.events["meetings"]:
            if meeting["id"] == meeting_id:
                for key, value in kwargs.items():
                    if key != "datetime_obj":  # Don't store object
                        if key == "datetime" and hasattr(value, 'isoformat'):
                            meeting["datetime"] = value.isoformat()
                        else:
                            meeting[key] = value
                
                self._save_events()
                logger.info(f"✅ Updated meeting {meeting_id}")
                return meeting
        return None
