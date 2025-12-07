from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from layers.pattern_matching import PatternMatchingEngine
from layers.tinylm import TinyLMEngine
from layers.rule_based import RuleBasedScheduling
from layers.email_intelligence import EmailIntelligence
from layers.context_engine import ContextEngine
from layers.event_storage import EventStorage
from layers.conversation_manager import ConversationManager  # NEW
from layers.typo_corrector import TypoCorrector  # NEW
from layers.user_profile import UserProfile  # NEW
from layers.suggestion_engine import SuggestionEngine  # NEW
import uvicorn
import threading
from fastapi.middleware.cors import CORSMiddleware
import logging
import time
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("CalyX-Main")

app = FastAPI(title="CalyX AI Engine - Enhanced")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # Add your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Layers
logger.info("🚀 Initializing CalyX AI Engine (Enhanced Version)...")

logger.info("📊 Loading Pattern Matching Engine...")
pattern_engine = PatternMatchingEngine()
logger.info("✅ Pattern Matching loaded")

logger.info("✏️ Loading Typo Corrector...")
typo_corrector = TypoCorrector()
logger.info("✅ Typo Corrector loaded")

logger.info("💬 Loading Conversation Manager...")
conversation_manager = ConversationManager()
logger.info("✅ Conversation Manager loaded")

logger.info("👤 Loading User Profile...")
user_profile = UserProfile()
logger.info("✅ User Profile loaded")

logger.info("📅 Loading Rule-Based Scheduler...")
scheduler = RuleBasedScheduling()
logger.info("✅ Scheduler loaded")

logger.info("💾 Loading Event Storage...")
event_storage = EventStorage()
logger.info("✅ Event Storage loaded")

logger.info("💡 Loading Suggestion Engine...")
suggestion_engine = SuggestionEngine(user_profile, event_storage, scheduler)
logger.info("✅ Suggestion Engine loaded")

logger.info("🤖 Initializing TinyLM Engine...")
tinylm_engine = TinyLMEngine()
logger.info("✅ TinyLM Engine initialized (model will load in background)")

logger.info("📧 Loading Email Intelligence...")
email_engine = EmailIntelligence()
logger.info("✅ Email Intelligence loaded")

logger.info("🌍 Loading Context Engine...")
context_engine = ContextEngine()
logger.info("✅ Context Engine loaded")

# Load LLM in background to not block startup
def load_llm():
    logger.info("🧠 Starting LLM model loading in background...")
    tinylm_engine.load_model()
    logger.info("✅ LLM model loading complete!")

logger.info("⚡ Starting background LLM loading thread...")
threading.Thread(target=load_llm, daemon=True).start()
logger.info("🎉 CalyX AI Engine ready!")


class QueryRequest(BaseModel):
    text: str
    context: Optional[str] = ""
    user_id: Optional[str] = "default_user" 
@app.get("/")
def health_check():
    logger.info("❤️ Health check requested")
    return {
        "status": "running",
        "llm_loaded": tinylm_engine.is_loaded,
        "version": "2.0 Enhanced"
    }

# Simple in-memory state management (for demo purposes)
# In a real app, this would be in a database or Redis keyed by user/session ID
class SessionState:
    def __init__(self):
        self.pending_proposal: Optional[Dict[str, Any]] = None

session_state = SessionState()

@app.post("/process")
async def process_query(request: QueryRequest):
    """
    Main AI processing endpoint - handles all user queries with enhanced intelligence.
    """
    start_time = time.time()
    logger.info(f"\n{'='*80}")
    logger.info(f"📨 NEW REQUEST: '{request.text}'")
    logger.info(f"{'='*80}")
    
    # ═══════════════════════════════════════════
    # STEP 1: TYPO CORRECTION
    # ═══════════════════════════════════════════
    
    corrected_text, corrections = typo_corrector.correct_text(request.text)
    
    if corrections:
        logger.info(f"✏️ Text corrected: '{request.text}' → '{corrected_text}'")
    
    # ═══════════════════════════════════════════
    # STEP 2: PATTERN MATCHING
    # ═══════════════════════════════════════════
    
    logger.info("🔍 Layer 1: Running Pattern Matching...")
    pattern_start = time.time()
    analysis = pattern_engine.analyze(corrected_text)
    pattern_time = (time.time() - pattern_start) * 1000
    logger.info(f"✅ Pattern Matching complete in {pattern_time:.2f}ms")
    logger.info(f"   Intent: {analysis['intent']} (confidence: {analysis['intent_confidence']:.2f})")
    logger.info(f"   DateTime: {analysis['datetime']}")
    logger.info(f"   Priority: {analysis['priority']}")
    logger.info(f"   Participants: {analysis['participants']}")
    
    # ═══════════════════════════════════════════
    # STEP 3: CONTEXT INFERENCE
    # ═══════════════════════════════════════════
    
    inferred_context = conversation_manager.infer_context(corrected_text)
    
    # If no datetime found in current message, use inferred from history
    if not analysis["datetime"] and inferred_context.get("inferred_datetime"):
        analysis["datetime"] = inferred_context["inferred_datetime"]
        logger.info(f"📅 Using inferred datetime from conversation history")
    
    # ═══════════════════════════════════════════
    # STEP 4: INTENT PROCESSING
    # ═══════════════════════════════════════════
    
    context = context_engine.get_context()
    
    response = {
        "analysis": analysis,
        "context_used": context,
        "corrections": corrections if corrections else None,
        "action_taken": None,
        "suggestion": None,
        "message": None,
        "suggestions_list": []  # NEW: Proactive suggestions
    }

    # ═══════════════════════════════════════════
    # INTENT HANDLERS
    # ═══════════════════════════════════════════
    
    if analysis["intent"] == "confirmation":
        logger.info("👍 Intent: Confirmation")
        pending = conversation_manager.get_pending_proposal()
        
        if pending:
            if pending["type"] == "meeting":
                # Save to storage
                dt = pending["data"]["datetime"]
                event = event_storage.add_meeting(
                    title=pending["data"]["title"],
                    datetime_obj=dt,
                    reminder_minutes=15
                )
                
                # Learn from this scheduling
                user_profile.record_meeting_scheduled(
                    datetime_obj=dt,
                    title=pending["data"]["title"],
                    participants=analysis.get("participants", [])
                )
                
                response["action_taken"] = "schedule_confirmed"
                response["message"] = (
                    f"🎉 Perfect! I've scheduled '{pending['data']['title']}' for "
                    f"{dt.strftime('%A, %B %d at %I:%M %p')}. "
                    f"I'll remind you 15 minutes before. Added to your calendar!"
                )
                response["event"] = event
                
                # Add follow-up suggestions
                upcoming = event_storage.get_upcoming_meetings(7)
                if len(upcoming) > 10:
                    response["suggestions_list"].append(
                        "💡 Your week is getting full! Want me to help optimize your schedule?"
                    )
                
                logger.info(f"✅ Meeting confirmed and saved")
            
            elif pending["type"] == "task":
                # Save task
                task = event_storage.add_task(
                    title=pending["data"]["title"],
                    priority=pending["data"]["priority"]
                )
                response["action_taken"] = "task_confirmed"
                response["message"] = (
                    f"✅ Task added: '{pending['data']['title']}' with "
                    f"{pending['data']['priority']} priority. "
                    f"Want me to schedule time to work on it?"
                )
                response["task"] = task
            
            conversation_manager.clear_pending_proposal()
        else:
            response["message"] = "I'm not sure what you're confirming. What would you like to schedule?"
    
    elif analysis["intent"] == "rejection":
        logger.info("👎 Intent: Rejection")
        pending = conversation_manager.get_pending_proposal()
        
        if pending:
            conversation_manager.clear_pending_proposal()
            response["message"] = "❌ No problem, I've cancelled that. What would you like to do instead?"
            
            # Offer alternatives
            if pending["type"] == "meeting" and pending["data"].get("datetime"):
                # Suggest alternative times
                suggestions = suggestion_engine.suggest_optimal_meeting_time(
                    duration_minutes=60,
                    priority="medium"
                )
                
                if suggestions:
                    alt_times = [s["date_friendly"] + " at " + s["time_friendly"] for s in suggestions[:2]]
                    response["suggestions_list"] = [
                        f"How about these times instead? {' or '.join(alt_times)}"
                    ]
        else:
            response["message"] = "Okay! How can I help you?"
    
    elif analysis["intent"] == "schedule_meeting":
        logger.info("📅 Intent: Schedule Meeting")
        dt = analysis["datetime"]
        
        if dt:
            logger.info(f"⏰ Extracted datetime: {dt}")
            
            # Check conflicts
            conflicts = scheduler.check_conflicts(dt)
            
            if conflicts:
                logger.info(f"⚠️ Conflict detected with: {conflicts[0]['title']}")
                
                # Get smart suggestions
                suggestions = suggestion_engine.suggest_optimal_meeting_time(
                    duration_minutes=60,
                    priority=analysis["priority"]
                )
                
                response["action_taken"] = "conflict_detected"
                response["message"] = (
                    f"⚠️ You have a conflict with '{conflicts[0]['title']}' at that time.\n\n"
                    f"Here are better options:\n"
                )
                
                for i, sug in enumerate(suggestions[:3], 1):
                    response["message"] += (
                        f"{i}. {sug['date_friendly']} at {sug['time_friendly']} "
                        f"({sug['reasoning']})\n"
                    )
                
                response["message"] += "\nWhich works best for you?"
                
                # Store first suggestion as pending
                if suggestions:
                    best = suggestions[0]
                    best_dt = datetime.fromisoformat(best["datetime"])
                    conversation_manager.set_pending_proposal({
                        "type": "meeting",
                        "data": {
                            "title": "Meeting",
                            "datetime": best_dt
                        }
                    })
                
            else:
                logger.info("✅ No conflicts - slot is available")
                
                # Extract meeting title and participants
                title = "Meeting"
                if analysis["participants"]:
                    title = f"Meeting with {', '.join(analysis['participants'])}"
                
                response["action_taken"] = "schedule_proposed"
                response["message"] = (
                    f"✅ I can schedule that for {dt.strftime('%A, %B %d at %I:%M %p')}. "
                    f"Shall I add it to your calendar?"
                )
                
                # Show smart insights
                insights = suggestion_engine.suggest_break_times()
                if insights:
                    response["suggestions_list"].extend(insights)
                
                # Store as pending
                conversation_manager.set_pending_proposal({
                    "type": "meeting",
                    "data": {"title": title, "datetime": dt}
                })
        else:
            logger.info("⚠️ Could not extract datetime")
            
            # Ask for clarification
            response["message"] = (
                "I'd love to schedule that! Could you specify when? For example:\n"
                "• 'tomorrow at 2pm'\n"
                "• 'next Tuesday at 10am'\n"
                "• 'Friday afternoon'"
            )
            
            conversation_manager.add_clarification_needed(
                question="When would you like to schedule this?",
                field="datetime"
            )
    
    elif analysis["intent"] == "create_task":
        logger.info("📝 Intent: Create Task")
        
        task_title = corrected_text.replace("remind me to", "").replace("add task", "").strip()
        
        response["action_taken"] = "task_proposed"
        response["message"] = (
            f"📝 I'll add '{task_title}' to your tasks. "
            f"What priority should this be? (high/medium/low)"
        )
        
        conversation_manager.set_pending_proposal({
            "type": "task",
            "data": {"title": task_title, "priority": "medium"}
        })
    
    elif analysis["intent"] == "query_schedule":
        logger.info("📅 Intent: Query Schedule")
        
        today = datetime.now()
        meetings_today = event_storage.get_meetings_for_date(today)
        
        if meetings_today:
            response["action_taken"] = "schedule_query"
            response["message"] = f"📅 You have {len(meetings_today)} meeting(s) today:\n\n"
            
            for meeting in meetings_today:
                meeting_dt = datetime.fromisoformat(meeting["datetime"])
                response["message"] += (
                    f"• {meeting['title']} at {meeting_dt.strftime('%I:%M %p')}\n"
                )
            
            # Add proactive suggestions
            briefing = suggestion_engine.generate_daily_briefing()
            if briefing["suggestions"]:
                response["suggestions_list"].extend(briefing["suggestions"])
        else:
            response["message"] = "📅 You have no meetings scheduled for today. It's a great day for focused work!"
    
    elif analysis["intent"] == "unknown":
        logger.info("❓ Intent: Unknown - using fallback")
        
        # Check if LLM is loaded for complex queries
        if tinylm_engine.is_loaded and analysis["intent_confidence"] < 0.5:
            logger.info("🤖 LLM available - generating response...")
            
            try:
                import asyncio
                conversation_summary = conversation_manager.get_summary()
                
                llm_response = await asyncio.wait_for(
                    asyncio.to_thread(
                        tinylm_engine.generate_response,
                        corrected_text,
                        f"Conversation history:\n{conversation_summary}\n\nUser preferences: {user_profile.get_preference('working_hours')}"
                    ),
                    timeout=3.0
                )
                response["message"] = llm_response
            except asyncio.TimeoutError:
                logger.warning("⏱️ LLM timeout")
                response["message"] = "I'm thinking... Could you rephrase that or be more specific?"
        else:
            response["message"] = (
                "I'm not quite sure what you mean. I can help you with:\n"
                "• Scheduling meetings\n"
                "• Creating tasks\n"
                "• Checking your schedule\n"
                "• Managing conflicts"
            )
    
    # ═══════════════════════════════════════════
    # STEP 5: ADD CONVERSATION TO HISTORY
    # ═══════════════════════════════════════════
    
    if response["message"]:
        conversation_manager.add_turn(
            user_message=request.text,
            ai_response=response["message"],
            analysis=analysis
        )
    
    # ═══════════════════════════════════════════
    # STEP 6: ADD PROACTIVE SUGGESTIONS
    # ═══════════════════════════════════════════
    
    # Daily insights
        # ═══════════════════════════════════════════
        # FINAL RESPONSE
        # ═══════════════════════════════════════════
        
        total_time = (time.time() - start_time) * 1000
        logger.info(f"⚡ Total request time: {total_time:.2f}ms")
        logger.info(f"📤 Response: {response['message'][:150] if response['message'] else 'No message'}...")
        logger.info(f"{'='*80}\n")
        
        return response


@app.get("/briefing")
def get_daily_briefing():
    """Get AI-generated daily briefing."""
    briefing = suggestion_engine.generate_daily_briefing()
    return briefing

@app.get("/suggestions/meeting")
def suggest_meeting_times(duration: int = 60, priority: str = "medium"):
    """Get AI suggestions for best meeting times."""
    suggestions = suggestion_engine.suggest_optimal_meeting_time(duration, priority)
    return {"suggestions": suggestions}

@app.get("/insights")
def get_user_insights():
    """Get insights about user's scheduling patterns."""
    insights = user_profile.generate_insights()
    patterns = suggestion_engine.detect_scheduling_patterns()
    return {
        "insights": insights,
        "patterns": patterns
    }

@app.get("/events")
def get_all_events():
    """Get all scheduled meetings."""
    meetings = event_storage.get_all_meetings()
    return {"meetings": meetings}

@app.get("/events/upcoming")
def get_upcoming_events(days: int = 7):
    """Get upcoming meetings within N days."""
    meetings = event_storage.get_upcoming_meetings(days)
    return {"meetings": meetings, "days": days}

@app.get("/events/date/{year}/{month}/{day}")
def get_events_for_date(year: int, month: int, day: int):
    """Get meetings for a specific date."""
    target_date = datetime(year, month, day)
    meetings = event_storage.get_meetings_for_date(target_date)
    return {"meetings": meetings, "date": f"{year}-{month:02d}-{day:02d}"}

@app.post("/conversation/reset")
def reset_conversation():
    """Reset conversation history."""
    conversation_manager.conversation_history = []
    conversation_manager.current_context = {}
    return {"message": "Conversation reset"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
