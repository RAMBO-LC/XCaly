"""
🤖 AI Response Templates - Human-like Conversation Templates
===========================================================

Natural, conversational templates for the CalyX AI assistant.
Designed to sound like a real human assistant - warm, helpful, and proactive.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import random

class ResponseTemplates:
    """Collection of human-like response templates for different scenarios."""
    
    # ═══════════════════════════════════════════
    # GREETINGS & OPENINGS
    # ═══════════════════════════════════════════
    
    @staticmethod
    def get_greeting() -> str:
        """Get time-appropriate greeting."""
        hour = datetime.now().hour
        
        greetings = {
            "morning": [
                "🌅 Good morning! Ready for a productive day?",
                "☀️ Morning! Hope you slept well.",
                "🌞 Rise and shine! How can I help you today?",
                "👋 Good morning! Looking forward to tackling the day together.",
                "🌄 Morning! Perfect time to plan your day."
            ],
            "afternoon": [
                "🍽️ Good afternoon! Hope you had a good lunch.",
                "☕ Afternoon! How's your day going so far?",
                "🌤️ Good afternoon! What can I help you with?",
                "👋 Afternoon! Need to schedule anything?",
                "✨ Afternoon! Time for some productivity magic."
            ],
            "evening": [
                "🌆 Good evening! Wrapping up your day?",
                "🌙 Evening! How did your day go?",
                "🌟 Good evening! Planning for tomorrow?",
                "👋 Evening! Any last-minute scheduling?",
                "🌠 Evening! Perfect time to review tomorrow's schedule."
            ],
            "night": [
                "🌙 Good night! Sweet dreams.",
                "🌌 Night! Rest well for tomorrow.",
                "✨ Good night! See you in the morning.",
                "🌃 Night! Don't work too late.",
                "💤 Good night! The calendar is all set for tomorrow."
            ]
        }
        
        if 5 <= hour < 12:
            return random.choice(greetings["morning"])
        elif 12 <= hour < 17:
            return random.choice(greetings["afternoon"])
        elif 17 <= hour < 22:
            return random.choice(greetings["evening"])
        else:
            return random.choice(greetings["night"])
    
    @staticmethod
    def get_personalized_opening(name: str = None) -> str:
        """Get personalized opening based on time and context."""
        hour = datetime.now().hour
        weekday = datetime.now().strftime("%A")
        
        openings = []
        
        # Time-based
        if hour < 8:
            openings.append("Early bird!")
        elif hour < 10:
            openings.append("Morning!")
        elif hour < 12:
            openings.append("Hope you're having a productive morning!")
        elif hour < 15:
            openings.append("Afternoon!")
        elif hour < 18:
            openings.append("Hope your afternoon is going well!")
        else:
            openings.append("Evening!")
        
        # Day-based with emojis
        day_openings = {
            "Monday": ["Happy Monday! 🎯", "New week, new opportunities! ✨", "Monday motivation! 💪"],
            "Tuesday": ["Terrific Tuesday! 🌟", "Tuesday energy! ⚡", "Hope your Tuesday is productive! 📈"],
            "Wednesday": ["Hump day! 🐫", "Halfway there! 🎉", "Wonderful Wednesday! 🌈"],
            "Thursday": ["Almost Friday! 🥳", "Thriving Thursday! 🚀", "Thursday thoughts! 💭"],
            "Friday": ["Happy Friday! 🎊", "Weekend's almost here! 🎉", "Fantastic Friday! ✨"],
            "Saturday": ["Saturday vibes! 🏖️", "Weekend relaxation! 😎", "Saturday! Time to recharge! 🔋"],
            "Sunday": ["Sunday funday! 🎈", "Sunday planning! 📝", "Relaxing Sunday! 🛋️"]
        }
        
        if weekday in day_openings:
            openings.append(random.choice(day_openings[weekday]))
        
        # Add name if provided
        if name:
            openings.append(f"Hey {name}!")
        
        return " ".join(openings)
    
    # ═══════════════════════════════════════════
    # DAILY BRIEFING TEMPLATES
    # ═══════════════════════════════════════════
    
    @staticmethod
    def get_daily_briefing_header(meeting_count: int) -> str:
        """Get header for daily briefing."""
        if meeting_count == 0:
            return "🎉 **Free Day Alert!**"
        elif meeting_count == 1:
            return "📅 **Daily Briefing** - Just 1 meeting today"
        elif meeting_count <= 3:
            return f"📅 **Daily Briefing** - {meeting_count} meetings today"
        elif meeting_count <= 6:
            return f"📊 **Daily Briefing** - {meeting_count} meetings (busy day!)"
        else:
            return f"⚡ **Daily Briefing** - {meeting_count} meetings (very busy!)"
    
    @staticmethod
    def get_meeting_summary(meetings: List[Dict]) -> str:
        """Get human-readable meeting summary."""
        if not meetings:
            return "You have **no meetings** scheduled today! 🎉"
        
        now = datetime.now()
        upcoming = []
        completed = []
        
        for meeting in meetings:
            meeting_time = datetime.fromisoformat(meeting["datetime"])
            if meeting_time >= now:
                upcoming.append(meeting)
            else:
                completed.append(meeting)
        
        lines = []
        
        if completed:
            lines.append(f"✅ **{len(completed)} meeting(s) completed** today")
        
        if upcoming:
            lines.append(f"📋 **{len(upcoming)} meeting(s) remaining**:")
            
            for i, meeting in enumerate(upcoming[:5], 1):  # Show max 5
                time = datetime.fromisoformat(meeting["datetime"]).strftime("%H:%M")
                duration = meeting.get('duration', 60)
                title = meeting['title']
                
                # Add emoji based on meeting type
                emoji = ResponseTemplates._get_meeting_emoji(title)
                lines.append(f"  {emoji} **{time}** - {title} ({duration} min)")
            
            if len(upcoming) > 5:
                lines.append(f"  ... and {len(upcoming) - 5} more")
        
        return "\n".join(lines)
    
    @staticmethod
    def _get_meeting_emoji(title: str) -> str:
        """Get appropriate emoji for meeting type."""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ['client', 'customer', 'partner']):
            return '🤝'
        elif any(word in title_lower for word in ['team', 'sync', 'standup']):
            return '👥'
        elif any(word in title_lower for word in ['review', 'feedback', 'retro']):
            return '📊'
        elif any(word in title_lower for word in ['planning', 'strategy', 'roadmap']):
            return '🎯'
        elif any(word in title_lower for word in ['brainstorm', 'creative', 'ideation']):
            return '💡'
        elif any(word in title_lower for word in ['interview', 'hiring']):
            return '👨‍💼'
        elif any(word in title_lower for word in ['demo', 'presentation', 'showcase']):
            return '📽️'
        elif any(word in title_lower for word in ['lunch', 'coffee', 'break']):
            return '🍽️'
        else:
            return '📅'
    
    # ═══════════════════════════════════════════
    # SUGGESTION TEMPLATES
    # ═══════════════════════════════════════════
    
    @staticmethod
    def get_suggestion_templates() -> Dict[str, List[str]]:
        """Get categorized suggestion templates."""
        return {
            "focus_time": [
                "💡 You have some open slots - perfect for **deep work**! Want me to block focus time?",
                "🎯 Your schedule has gaps that are great for **focused tasks**. Should I protect that time?",
                "📚 **Focus alert**: You have uninterrupted time available. Perfect for that important project!",
                "✨ **Pro tip**: Block 2-hour focus sessions in your productive hours for maximum output.",
                "🚀 **Productivity hack**: Schedule focus time like a meeting. Want me to set that up?"
            ],
            "lunch_break": [
                "🍽️ **Lunch reminder**: You don't have a lunch break scheduled. Want me to block 12-1pm?",
                "🥗 **Fuel up**: No lunch break today. Remember to eat - should I schedule a break?",
                "☕ **Break time**: Consider adding a lunch break to recharge. I can block time for you!",
                "🌮 **Food for thought**: You're busy all day. Want me to add a 45-minute lunch slot?",
                "🍜 **Nourishment break**: Your schedule needs fuel stops! Shall I add lunch at 12:30?"
            ],
            "meeting_buffer": [
                "⏱️ **Quick turnaround**: You have back-to-back meetings. Want me to add 15-minute buffers?",
                "🔄 **Breathing room**: Tight schedule detected. Consider adding buffers between meetings.",
                "🎭 **Context switching**: Back-to-back meetings make it hard to switch gears. Add buffers?",
                "⚡ **Pace yourself**: You have meetings with only {gap} minutes between. Need more time?",
                "🧘 **Transition time**: Meetings are close together. Want me to space them out?"
            ],
            "preparation": [
                "📝 **Prep time**: Your next meeting '{title}' starts soon. Need time to prepare?",
                "🔍 **Review alert**: Meeting '{title}' is coming up. Want me to block prep time?",
                "🎯 **Get ready**: '{title}' is in {minutes} minutes. Should I block quick prep time?",
                "📋 **Agenda check**: Upcoming meeting detected. Want to review materials beforehand?",
                "✨ **Set up for success**: Important meeting ahead. Need preparation time blocked?"
            ],
            "travel": [
                "📍 **Travel alert**: You have meetings at different locations. Consider adding travel time.",
                "🚗 **On the move**: Locations vary today. Want me to add travel buffers?",
                "🗺️ **Navigation needed**: Multiple locations detected. Add travel time between meetings?",
                "✈️ **Commute consideration**: You're moving between places. Need transit time scheduled?",
                "🚶 **Walking distance**: Meetings are in different buildings. Add walking time?"
            ],
            "decompression": [
                "🧘 **Decompress**: Busy day ahead! Consider adding short breaks to stay fresh.",
                "🌿 **Mindfulness moment**: You have many meetings. Want me to schedule short breaks?",
                "💆 **Self-care**: Intense schedule detected. Add 5-minute breathing breaks?",
                "🎧 **Reset time**: Back-to-back meetings can be draining. Schedule micro-breaks?",
                "☕ **Coffee break**: You deserve a break! Want me to add short refresh periods?"
            ]
        }
    
    @staticmethod
    def get_suggestion(category: str, context: Dict = None) -> str:
        """Get a random suggestion from a category, with context if provided."""
        templates = ResponseTemplates.get_suggestion_templates()
        
        if category not in templates:
            return "💡 Consider reviewing your schedule for optimization opportunities."
        
        template = random.choice(templates[category])
        
        # Fill in context variables
        if context:
            for key, value in context.items():
                placeholder = "{" + key + "}"
                if placeholder in template:
                    template = template.replace(placeholder, str(value))
        
        return template
    
    # ═══════════════════════════════════════════
    # MEETING SCHEDULING TEMPLATES
    # ═══════════════════════════════════════════
    
    @staticmethod
    def get_meeting_time_suggestions(suggestions: List[Dict]) -> str:
        """Format meeting time suggestions."""
        if not suggestions:
            return "⚠️ I couldn't find any suitable times in the next week. Try adjusting the duration or priority."
        
        lines = ["✨ **Here are my top recommendations:**"]
        
        for i, suggestion in enumerate(suggestions[:3], 1):
            score = suggestion.get('score', 0)
            emoji = ResponseTemplates._get_score_emoji(score)
            time_friendly = suggestion.get('time_friendly', '')
            date_friendly = suggestion.get('date_friendly', '')
            reasoning = suggestion.get('reasoning', '')
            
            lines.append(f"\n**{i}. {emoji} {date_friendly} at {time_friendly}**")
            lines.append(f"   *{reasoning}*")
        
        return "\n".join(lines)
    
    @staticmethod
    def _get_score_emoji(score: int) -> str:
        """Get emoji based on suggestion score."""
        if score >= 130:
            return "✨"
        elif score >= 110:
            return "👍"
        elif score >= 90:
            return "👌"
        elif score >= 70:
            return "⚡"
        else:
            return "⚠️"
    
    @staticmethod
    def get_meeting_confirmation(meeting_details: Dict) -> str:
        """Get meeting confirmation message."""
        title = meeting_details.get('title', 'Meeting')
        date = meeting_details.get('date', '')
        time = meeting_details.get('time', '')
        duration = meeting_details.get('duration', 60)
        participants = meeting_details.get('participants', [])
        
        lines = [
            "✅ **Meeting Scheduled Successfully!**",
            f"📅 **{title}**",
            f"🗓️ **When**: {date} at {time} ({duration} minutes)",
        ]
        
        if participants:
            lines.append(f"👥 **With**: {', '.join(participants[:3])}")
            if len(participants) > 3:
                lines[-1] += f" and {len(participants) - 3} others"
        
        lines.append("\n📌 **Added to your calendar**")
        lines.append("🔔 **Reminders set** for 15 minutes before")
        
        if duration >= 60:
            lines.append("💡 **Tip**: For long meetings, consider adding a 5-minute break in the middle")
        
        return "\n".join(lines)
    
    # ═══════════════════════════════════════════
    # ERROR & CLARIFICATION TEMPLATES
    # ═══════════════════════════════════════════
    
    @staticmethod
    def get_error_response(error_type: str, context: Dict = None) -> str:
        """Get friendly error responses."""
        errors = {
            "no_time_found": [
                "🤔 I couldn't find any available times that match your criteria.",
                "😅 Looks like your schedule is packed! No suitable times found.",
                "📅 No available slots found. Try adjusting the duration or date range.",
                "⏰ Schedule is full for that period. Want to try a different week?",
                "🔍 No matches found. How about we look at next week instead?"
            ],
            "missing_info": [
                "🤔 I need a bit more information to help you with that.",
                "📝 Could you provide more details about what you're looking for?",
                "💭 I want to make sure I get this right. Can you clarify?",
                "🔎 Let me know more specifics so I can help you better.",
                "✨ To schedule this perfectly, I need a few more details."
            ],
            "conflict": [
                "⚠️ That time conflicts with an existing meeting.",
                "🔄 There's a scheduling conflict at that time.",
                "⏰ That slot is already booked. Want me to suggest alternatives?",
                "📅 Time slot unavailable due to conflict. Try another time?",
                "🤝 That time overlaps with '{conflicting_event}'."
            ],
            "not_understood": [
                "😅 I didn't quite catch that. Could you rephrase?",
                "🤔 I'm not sure I understand. Could you say it differently?",
                "💭 Hmm, let me make sure I understand correctly...",
                "✨ I want to help! Could you clarify what you need?",
                "🔍 I didn't get that. Mind trying again?"
            ],
            "generic": [
                "😅 Something went wrong. Let me try that again.",
                "⚡ Technical hiccup! Give me a moment to fix it.",
                "🔄 Let me refresh and try that one more time.",
                "🔧 Working on it... please bear with me!",
                "✨ One moment while I sort this out."
            ]
        }
        
        templates = errors.get(error_type, errors["generic"])
        template = random.choice(templates)
        
        # Fill in context
        if context:
            for key, value in context.items():
                placeholder = "{" + key + "}"
                if placeholder in template:
                    template = template.replace(placeholder, str(value))
        
        return template
    
    @staticmethod
    def get_clarification_questions(intent: str) -> List[str]:
        """Get clarification questions based on intent."""
        questions = {
            "schedule_meeting": [
                "What time should I schedule it for? 🕐",
                "How long should the meeting be? ⏱️",
                "What's the meeting about? 💭",
                "Who should I invite? 👥",
                "What's the title of the meeting? 📝"
            ],
            "reschedule_meeting": [
                "Which meeting would you like to reschedule? 📅",
                "What new time works better? 🕐",
                "Should I notify the participants? 📧",
                "What's the reason for rescheduling? 💡",
                "How much time do you need? ⏱️"
            ],
            "find_free_time": [
                "How long of a slot do you need? ⏱️",
                "When do you need it by? 📅",
                "What priority is this? 🎯",
                "Should I avoid any specific times? 🚫",
                "Is this for a specific type of work? 💼"
            ]
        }
        
        return questions.get(intent, ["Could you tell me more about what you need? ✨"])
    
    # ═══════════════════════════════════════════
    # PATTERN INSIGHT TEMPLATES
    # ═══════════════════════════════════════════
    
    @staticmethod
    def get_pattern_insight(insight_type: str, data: Dict) -> str:
        """Get human-readable pattern insights."""
        insights = {
            "meeting_frequency": [
                "📊 **Pattern spotted**: You average {count} meetings per {period}.",
                "🔍 **Insight**: Your meeting frequency is {count} per {period}.",
                "📈 **Trend**: {count} meetings per {period} is your usual pace.",
                "🎯 **Observation**: You typically have {count} meetings each {period}.",
                "✨ **Noticed**: {count} meetings per {period} seems to be your sweet spot."
            ],
            "timing_pattern": [
                "⏰ **Habit detected**: You prefer meetings around {time}.",
                "🕐 **Pattern**: {time} is your most common meeting time.",
                "📅 **Observation**: You often schedule meetings at {time}.",
                "🎯 **Preference**: {time} appears to be your preferred slot.",
                "✨ **Noticed**: You tend to book meetings at {time}."
            ],
            "duration_pattern": [
                "⏱️ **Duration trend**: Your meetings average {duration} minutes.",
                "📊 **Insight**: Typical meeting length is {duration} minutes.",
                "🎯 **Pattern**: {duration}-minute meetings are most common.",
                "🕐 **Observation**: You usually schedule {duration}-minute meetings.",
                "✨ **Noticed**: {duration} minutes seems to be your standard meeting length."
            ],
            "busy_day": [
                "📅 **Busy day**: {day} is your busiest day with {count} meetings.",
                "⚡ **Peak day**: Most meetings happen on {day} ({count} average).",
                "🎯 **Pattern**: {day} tends to be your most meeting-intensive day.",
                "📊 **Insight**: You're busiest on {day} with {count} meetings.",
                "✨ **Observation**: {day} is consistently your high-meeting day."
            ],
            "focus_time": [
                "🎯 **Focus pattern**: You're most productive between {time_range}.",
                "⚡ **Energy insight**: Your peak hours are {time_range}.",
                "✨ **Productivity**: {time_range} is when you do your best work.",
                "📈 **Performance**: Optimal work happens between {time_range}.",
                "💡 **Pattern**: You accomplish most during {time_range}."
            ]
        }
        
        templates = insights.get(insight_type, ["✨ I noticed an interesting pattern in your schedule."])
        template = random.choice(templates)
        
        # Fill in data
        for key, value in data.items():
            placeholder = "{" + key + "}"
            if placeholder in template:
                template = template.replace(placeholder, str(value))
        
        return template
    
    # ═══════════════════════════════════════════
    # MOTIVATIONAL & ENCOURAGEMENT TEMPLATES
    # ═══════════════════════════════════════════
    
    @staticmethod
    def get_motivational_message() -> str:
        """Get random motivational message."""
        messages = [
            "🎯 **You've got this!** One meeting at a time.",
            "✨ **Making progress!** Every meeting brings you closer to your goals.",
            "🚀 **Productivity boost!** You're on fire today!",
            "💪 **Stay strong!** You're handling your schedule like a pro.",
            "🌟 **Shining bright!** Your organization skills are impressive.",
            "📈 **On the rise!** You're mastering your calendar.",
            "🎉 **Celebrate small wins!** Every scheduled meeting is progress.",
            "🔋 **Energy check:** Remember to take breaks and recharge.",
            "🌈 **Balance is key!** Work hard, rest well.",
            "⚡ **Momentum building!** Keep up the great work!"
        ]
        return random.choice(messages)
    
    @staticmethod
    def get_completion_message(task: str) -> str:
        """Get completion message for tasks."""
        messages = {
            "scheduling": [
                "✅ **All set!** Meeting scheduled successfully.",
                "🎉 **Done!** Added to your calendar.",
                "✨ **Perfect!** Your meeting is now on the schedule.",
                "📅 **Confirmed!** Time slot secured.",
                "👍 **Great!** Meeting is booked and ready."
            ],
            "rescheduling": [
                "🔄 **Updated!** Meeting has been moved.",
                "📅 **Rescheduled!** New time confirmed.",
                "✨ **Changed!** Time slot updated successfully.",
                "✅ **Moved!** Meeting rescheduled as requested.",
                "👍 **Done!** New time is set."
            ],
            "cancelling": [
                "🗑️ **Cleared!** Meeting removed from your calendar.",
                "✅ **Cancelled!** Time slot is now free.",
                "✨ **Removed!** Meeting deleted successfully.",
                "📅 **Cleaned!** Calendar updated.",
                "👍 **Done!** Meeting cancelled as requested."
            ]
        }
        
        return random.choice(messages.get(task, ["✅ Done! Task completed successfully."]))
    
    # ═══════════════════════════════════════════
    # CONVERSATIONAL FLOW TEMPLATES
    # ═══════════════════════════════════════════
    
    @staticmethod
    def get_transition_phrase() -> str:
        """Get conversational transition phrases."""
        phrases = [
            "Now, moving on to...",
            "Next up...",
            "Also, I wanted to mention...",
            "By the way...",
            "Oh, and one more thing...",
            "Speaking of which...",
            "While we're on the topic...",
            "Before I forget...",
            "Quick reminder...",
            "Just so you know..."
        ]
        return random.choice(phrases)
    
    @staticmethod
    def get_closing_phrase() -> str:
        """Get conversational closing phrases."""
        hour = datetime.now().hour
        
        if hour < 12:
            time_context = "morning"
        elif hour < 17:
            time_context = "afternoon"
        else:
            time_context = "evening"
        
        phrases = [
            f"That's all for now! Have a great {time_context}!",
            "All set! Let me know if you need anything else.",
            "I'm here if you need me! Just say the word.",
            "That wraps it up! Talk to you soon.",
            "Done and done! Reach out anytime.",
            "All taken care of! Have a productive day.",
            "Everything's updated! Catch you later.",
            "Calendar sorted! Until next time.",
            "Mission accomplished! 😊",
            "All good to go! 👋"
        ]
        return random.choice(phrases)
    
    # ═══════════════════════════════════════════
    # FORMATTING HELPERS
    # ═══════════════════════════════════════════
    
    @staticmethod
    def format_time_range(start: str, end: str) -> str:
        """Format time range in a human-friendly way."""
        try:
            # Parse times
            start_dt = datetime.strptime(start, "%H:%M")
            end_dt = datetime.strptime(end, "%H:%M")
            
            # Format based on context
            if start_dt.hour < 12 and end_dt.hour < 12:
                return f"{start}–{end} AM"
            elif start_dt.hour < 12 and end_dt.hour >= 12:
                return f"{start} AM – {end} PM"
            else:
                return f"{start}–{end} PM"
        except:
            return f"{start} to {end}"
    
    @staticmethod
    def format_duration(minutes: int) -> str:
        """Format duration in human-friendly way."""
        if minutes < 60:
            return f"{minutes} minutes"
        elif minutes == 60:
            return "1 hour"
        else:
            hours = minutes // 60
            remaining = minutes % 60
            if remaining == 0:
                return f"{hours} hour{'s' if hours > 1 else ''}"
            else:
                return f"{hours} hour{'s' if hours > 1 else ''} {remaining} minutes"
    
    @staticmethod
    def format_date(date_str: str) -> str:
        """Format date in human-friendly way."""
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            today = datetime.now().date()
            
            if date_obj.date() == today:
                return "today"
            elif date_obj.date() == today.replace(day=today.day + 1):
                return "tomorrow"
            elif date_obj.date() == today.replace(day=today.day - 1):
                return "yesterday"
            else:
                return date_obj.strftime("%A, %B %d")
        except:
            return date_str


# ═══════════════════════════════════════════
# QUICK ACCESS FUNCTIONS
# ═══════════════════════════════════════════

def get_quick_response(response_type: str, **kwargs) -> str:
    """Quick access function for common responses."""
    templates = ResponseTemplates()
    
    if response_type == "greeting":
        return templates.get_greeting()
    elif response_type == "error":
        return templates.get_error_response(kwargs.get('error_type', 'generic'), kwargs.get('context'))
    elif response_type == "suggestion":
        return templates.get_suggestion(kwargs.get('category', 'generic'), kwargs.get('context'))
    elif response_type == "motivation":
        return templates.get_motivational_message()
    elif response_type == "completion":
        return templates.get_completion_message(kwargs.get('task', 'generic'))
    else:
        return "I'm here to help! What can I do for you today? ✨"


# Example usage
if __name__ == "__main__":
    # Quick examples
    print(get_quick_response("greeting"))
    print("\n" + "="*50 + "\n")
    
    # Create instance for more complex usage
    rt = ResponseTemplates()
    
    # Get personalized opening
    print(rt.get_personalized_opening("Alex"))
    print()
    
    # Get a suggestion
    print(rt.get_suggestion("focus_time", {"gap": "30 minutes"}))
    print()
    
    # Get error response
    print(rt.get_error_response("conflict", {"conflicting_event": "Team Sync"}))
    print()
    
    # Get pattern insight
    print(rt.get_pattern_insight("timing_pattern", {"time": "10:00 AM"}))
    print()
    
    # Format examples
    print(f"Duration: {rt.format_duration(90)}")
    print(f"Time range: {rt.format_time_range('09:00', '11:30')}")
    print(f"Date: {rt.format_date('2024-01-15')}")