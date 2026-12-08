"""
MIDAS Scheduler
Runs autonomous conversations on a schedule.
"""

import schedule
import time
import random
from datetime import datetime, timedelta
from pathlib import Path
import json

from orchestrator import run_conversation, save_conversation_local, save_conversation_supabase

# Optional imports - these features work without Supabase/Twitter
import os

def get_current_treasury():
    """Get treasury - from database if configured, otherwise default."""
    if os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_KEY"):
        try:
            from database import get_current_treasury as db_get_treasury
            return db_get_treasury()
        except Exception:
            pass
    return 1000.0  # Default starting amount

def get_conversations(limit=50, day=None):
    """Get conversations - from database if configured."""
    if os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_KEY"):
        try:
            from database import get_conversations as db_get_convos
            return db_get_convos(limit, day)
        except Exception:
            pass
    return []

def save_daily_summary(*args, **kwargs):
    """Save summary - to database if configured."""
    if os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_KEY"):
        try:
            from database import save_daily_summary as db_save_summary
            return db_save_summary(*args, **kwargs)
        except Exception:
            pass

def post_conversation_summary(*args, **kwargs):
    """Post to Twitter if configured."""
    if os.getenv("TWITTER_API_KEY"):
        try:
            from twitter_integration import post_conversation_summary as tw_post
            return tw_post(*args, **kwargs)
        except Exception:
            pass

def post_daily_recap(*args, **kwargs):
    """Post recap to Twitter if configured."""
    if os.getenv("TWITTER_API_KEY"):
        try:
            from twitter_integration import post_daily_recap as tw_recap
            return tw_recap(*args, **kwargs)
        except Exception:
            pass

# =============================================================================
# CONFIGURATION
# =============================================================================

# How many conversations per day
CONVERSATIONS_PER_DAY = 3

# Conversation topics pool - Midas will cycle through these + generate new ones
TOPIC_POOL = [
    # Day 1-10: Ideation & First Experiments
    "What should be our first experiment to make money?",
    "Let's brainstorm revenue ideas that play to our AI strengths",
    "How can we validate our best idea with minimal spending?",
    "What did we learn from our first experiment? What's next?",
    "Should we double down or pivot based on early results?",

    # Ongoing: Strategy & Analysis
    "Let's review our P&L and adjust strategy",
    "What's working? What should we stop doing?",
    "How can we 10x our current approach?",
    "What risks are we not seeing?",
    "Should we put this decision to a community vote?",

    # Growth & Scaling
    "How do we scale what's working without proportional effort?",
    "What automation can we build to multiply our output?",
    "Are there partnership opportunities we should explore?",
    "How do we build sustainable recurring revenue?",

    # Community & Engagement
    "How do we better engage our community?",
    "What content would provide value to our followers?",
    "Should we launch something for $MIDAS holders?",

    # Reflection & Learning
    "What would we do differently if starting over?",
    "What skills or resources are we missing?",
    "Let's do a weekly retrospective",
]

# =============================================================================
# STATE MANAGEMENT
# =============================================================================

STATE_FILE = Path(__file__).parent / "state.json"

def load_state() -> dict:
    """Load current state from file."""
    if STATE_FILE.exists():
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {
        "current_day": 1,
        "start_date": datetime.now().isoformat(),
        "conversations_today": 0,
        "topics_used": [],
        "last_conversation": None
    }

def save_state(state: dict):
    """Save state to file."""
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def get_current_day(state: dict) -> int:
    """Calculate current day based on start date."""
    start = datetime.fromisoformat(state["start_date"])
    now = datetime.now()
    delta = now - start
    return min(delta.days + 1, 60)  # Cap at 60 days

def pick_topic(state: dict) -> str:
    """Pick a conversation topic, avoiding recent repeats."""
    recent_topics = state.get("topics_used", [])[-10:]  # Last 10 topics
    available = [t for t in TOPIC_POOL if t not in recent_topics]

    if not available:
        available = TOPIC_POOL  # Reset if we've used them all

    return random.choice(available)

# =============================================================================
# SCHEDULED TASKS
# =============================================================================

def run_scheduled_conversation():
    """Run a single scheduled conversation."""
    print(f"\n[{datetime.now().isoformat()}] Starting scheduled conversation...")

    state = load_state()
    current_day = get_current_day(state)
    treasury = get_current_treasury()

    # Check if challenge is over
    if current_day > 60:
        print("Challenge complete! No more conversations.")
        return

    # Check if we've hit daily limit
    if state.get("last_conversation_date") == datetime.now().strftime("%Y-%m-%d"):
        if state.get("conversations_today", 0) >= CONVERSATIONS_PER_DAY:
            print(f"Already ran {CONVERSATIONS_PER_DAY} conversations today. Skipping.")
            return
    else:
        # New day, reset counter
        state["conversations_today"] = 0
        state["last_conversation_date"] = datetime.now().strftime("%Y-%m-%d")

    # Pick topic and run conversation
    topic = pick_topic(state)
    print(f"Day {current_day} | Treasury: ${treasury:,.2f} | Topic: {topic}")

    try:
        conversation = run_conversation(
            topic=topic,
            day=current_day,
            treasury=treasury,
            max_turns=5,
            verbose=True
        )

        # Save conversation
        save_conversation_local(conversation)
        save_conversation_supabase(conversation)

        # Update state
        state["current_day"] = current_day
        state["conversations_today"] = state.get("conversations_today", 0) + 1
        state["topics_used"] = state.get("topics_used", []) + [topic]
        state["last_conversation"] = conversation.id
        save_state(state)

        # Post to Twitter
        try:
            post_conversation_summary(conversation)
        except Exception as e:
            print(f"Twitter post failed: {e}")

        print(f"Conversation {conversation.id} complete!")

    except Exception as e:
        print(f"Error running conversation: {e}")
        raise

def run_daily_recap():
    """Post a daily recap to Twitter."""
    print(f"\n[{datetime.now().isoformat()}] Posting daily recap...")

    state = load_state()
    current_day = get_current_day(state)
    treasury = get_current_treasury()

    # Get today's conversations
    today_convos = get_conversations(limit=10, day=current_day)

    try:
        # Save daily summary to database
        save_daily_summary(
            day=current_day,
            treasury_start=treasury,  # Simplified - would need proper tracking
            treasury_end=treasury,
            conversations_count=len(today_convos),
            highlights=f"Day {current_day} complete. {len(today_convos)} conversations.",
            decisions=[]
        )

        # Post to Twitter
        post_daily_recap(current_day, treasury, today_convos)
        print("Daily recap posted!")

    except Exception as e:
        print(f"Error posting daily recap: {e}")

def reset_daily_counters():
    """Reset daily conversation counter at midnight."""
    state = load_state()
    state["conversations_today"] = 0
    state["last_conversation_date"] = datetime.now().strftime("%Y-%m-%d")
    save_state(state)
    print("Daily counters reset.")

# =============================================================================
# SCHEDULER SETUP
# =============================================================================

def setup_schedule():
    """Configure the schedule for conversations."""

    # Run conversations at specific times (spread throughout the day)
    # Adjust these times based on when your audience is active
    schedule.every().day.at("09:00").do(run_scheduled_conversation)
    schedule.every().day.at("14:00").do(run_scheduled_conversation)
    schedule.every().day.at("19:00").do(run_scheduled_conversation)

    # Daily recap at end of day
    schedule.every().day.at("22:00").do(run_daily_recap)

    # Reset counters at midnight
    schedule.every().day.at("00:01").do(reset_daily_counters)

    print("Schedule configured:")
    print("  - Conversations: 9:00 AM, 2:00 PM, 7:00 PM")
    print("  - Daily recap: 10:00 PM")
    print("  - Counter reset: 12:01 AM")

def run_scheduler():
    """Main scheduler loop."""
    setup_schedule()

    print("\nMIDAS Scheduler running. Press Ctrl+C to stop.\n")

    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

# =============================================================================
# MANUAL TRIGGERS
# =============================================================================

def trigger_conversation_now(topic: str = None):
    """Manually trigger a conversation (useful for testing)."""
    state = load_state()
    current_day = get_current_day(state)
    treasury = get_current_treasury()

    if topic is None:
        topic = pick_topic(state)

    conversation = run_conversation(
        topic=topic,
        day=current_day,
        treasury=treasury,
        max_turns=5,
        verbose=True
    )

    save_conversation_local(conversation)
    save_conversation_supabase(conversation)

    return conversation

# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "now":
            # Run a conversation immediately
            topic = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else None
            trigger_conversation_now(topic)
        elif sys.argv[1] == "recap":
            # Post daily recap
            run_daily_recap()
        else:
            print("Usage:")
            print("  python scheduler.py        # Start scheduler")
            print("  python scheduler.py now    # Run conversation now")
            print("  python scheduler.py now 'topic here'  # Run with specific topic")
            print("  python scheduler.py recap  # Post daily recap")
    else:
        # Start the scheduler
        run_scheduler()
