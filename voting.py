"""
MIDAS Community Voting System
Handles creating polls, tracking decisions, and incorporating results.
"""

import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

from database import get_supabase_client
from twitter_integration import create_decision_poll, get_poll_results, post_tweet

load_dotenv()

# =============================================================================
# DATABASE OPERATIONS
# =============================================================================

def save_pending_decision(
    decision_id: str,
    description: str,
    options: list,
    context: str,
    tweet_id: str,
    day: int,
    expires_at: str
) -> dict:
    """Save a pending community decision to the database."""
    supabase = get_supabase_client()

    row = {
        "decision_id": decision_id,
        "description": description,
        "options": options,
        "context": context,
        "tweet_id": tweet_id,
        "day": day,
        "status": "pending",
        "expires_at": expires_at,
        "created_at": datetime.now().isoformat()
    }

    result = supabase.table("decisions").insert(row).execute()
    return result.data[0] if result.data else None

def update_decision_result(
    decision_id: str,
    winner: str,
    results: dict
) -> dict:
    """Update a decision with the poll results."""
    supabase = get_supabase_client()

    result = supabase.table("decisions").update({
        "status": "completed",
        "winner": winner,
        "results": results,
        "completed_at": datetime.now().isoformat()
    }).eq("decision_id", decision_id).execute()

    return result.data[0] if result.data else None

def get_pending_decisions() -> list:
    """Get all pending decisions that need to be checked."""
    supabase = get_supabase_client()

    result = supabase.table("decisions").select("*").eq("status", "pending").execute()
    return result.data

def get_active_decisions() -> list:
    """Get decisions that are still being voted on."""
    supabase = get_supabase_client()
    now = datetime.now().isoformat()

    result = supabase.table("decisions").select("*").eq("status", "pending").gt("expires_at", now).execute()
    return result.data

def get_recent_decisions(limit: int = 10) -> list:
    """Get recently completed decisions."""
    supabase = get_supabase_client()

    result = supabase.table("decisions").select("*").eq("status", "completed").order("completed_at", desc=True).limit(limit).execute()
    return result.data

def get_decision_by_id(decision_id: str) -> dict:
    """Get a specific decision."""
    supabase = get_supabase_client()

    result = supabase.table("decisions").select("*").eq("decision_id", decision_id).single().execute()
    return result.data

# =============================================================================
# DECISION CREATION
# =============================================================================

def create_community_decision(
    description: str,
    options: list,
    context: str = None,
    day: int = 1,
    duration_hours: int = 24
) -> dict:
    """
    Create a new community decision poll.

    Args:
        description: What is being decided
        options: List of 2-4 choices
        context: Additional context for voters
        day: Current day of the challenge
        duration_hours: How long voting is open

    Returns:
        Decision record with tweet_id
    """
    # Generate unique ID
    decision_id = f"decision_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # Create Twitter poll
    tweet_data = create_decision_poll(description, options, context)
    tweet_id = tweet_data["id"]

    # Calculate expiration
    expires_at = (datetime.now() + timedelta(hours=duration_hours)).isoformat()

    # Save to database
    decision = save_pending_decision(
        decision_id=decision_id,
        description=description,
        options=options,
        context=context,
        tweet_id=tweet_id,
        day=day,
        expires_at=expires_at
    )

    print(f"Created decision poll: {decision_id}")
    print(f"Tweet: https://twitter.com/i/status/{tweet_id}")

    return decision

# =============================================================================
# RESULT CHECKING
# =============================================================================

def check_decision_results(decision_id: str) -> dict:
    """
    Check if a decision's poll has completed and record results.

    Returns the decision with results if completed, None if still pending.
    """
    decision = get_decision_by_id(decision_id)
    if not decision:
        return None

    if decision["status"] == "completed":
        return decision  # Already processed

    # Check Twitter poll
    poll_results = get_poll_results(decision["tweet_id"])

    if not poll_results:
        return None

    if poll_results["status"] != "closed":
        return None  # Still voting

    # Find winner
    winner = max(poll_results["options"], key=lambda x: x["votes"])

    # Update database
    update_decision_result(
        decision_id=decision_id,
        winner=winner["label"],
        results=poll_results
    )

    # Announce result
    total_votes = sum(opt["votes"] for opt in poll_results["options"])
    announcement = f"""The community has decided!

📊 {decision['description']}

Winner: {winner['label']} ({winner['votes']}/{total_votes} votes)

Midas will now act on this decision."""

    post_tweet(announcement, reply_to=decision["tweet_id"])

    print(f"Decision {decision_id} completed: {winner['label']}")

    return {
        **decision,
        "status": "completed",
        "winner": winner["label"],
        "results": poll_results
    }

def check_all_pending_decisions():
    """Check all pending decisions for results."""
    pending = get_pending_decisions()

    completed = []
    for decision in pending:
        # Check if expired
        if datetime.fromisoformat(decision["expires_at"]) < datetime.now():
            result = check_decision_results(decision["decision_id"])
            if result:
                completed.append(result)

    return completed

# =============================================================================
# CONTEXT FOR AGENTS
# =============================================================================

def get_decision_context_for_agents() -> str:
    """
    Generate context about recent decisions for the agents to reference.
    Include this in agent system prompts or conversation context.
    """
    active = get_active_decisions()
    recent = get_recent_decisions(5)

    context_parts = []

    if active:
        context_parts.append("[ACTIVE COMMUNITY VOTES]")
        for d in active:
            context_parts.append(f"- {d['description']}")
            context_parts.append(f"  Options: {', '.join(d['options'])}")
            context_parts.append(f"  Expires: {d['expires_at']}")
        context_parts.append("")

    if recent:
        context_parts.append("[RECENT COMMUNITY DECISIONS]")
        for d in recent:
            context_parts.append(f"- {d['description']}")
            context_parts.append(f"  Result: {d['winner']}")
            if d.get('results'):
                total = sum(opt['votes'] for opt in d['results'].get('options', []))
                context_parts.append(f"  Votes: {total} total")
        context_parts.append("")

    return "\n".join(context_parts) if context_parts else ""

def should_create_decision(treasury_change: float, is_major_pivot: bool) -> bool:
    """
    Determine if an action should go to community vote.

    Rules:
    - Spending >$200 in one go
    - Major strategic pivots
    - New revenue experiments
    """
    if abs(treasury_change) > 200:
        return True
    if is_major_pivot:
        return True
    return False

# =============================================================================
# DECISION TEMPLATES
# =============================================================================

def create_spending_decision(
    amount: float,
    purpose: str,
    options: list = None,
    day: int = 1
) -> dict:
    """Create a decision about spending money."""
    if options is None:
        options = ["Yes, spend it", "No, save the money", "Spend half", "Need more info"]

    description = f"Should Midas spend ${amount:.0f} on {purpose}?"
    context = f"Treasury before: ${1000 - amount:.0f} | This would be {(amount/1000)*100:.0f}% of remaining funds"

    return create_community_decision(description, options, context, day)

def create_pivot_decision(
    current_strategy: str,
    new_strategy: str,
    day: int = 1
) -> dict:
    """Create a decision about pivoting strategy."""
    options = [
        "Pivot now",
        "Give it more time",
        "Try both",
        "Abandon both"
    ]

    description = f"Should Midas pivot from '{current_strategy}' to '{new_strategy}'?"

    return create_community_decision(description, options, None, day)

def create_experiment_decision(
    experiments: list,
    day: int = 1
) -> dict:
    """Create a decision about which experiment to run next."""
    # Limit to 4 options for Twitter polls
    options = experiments[:4]

    description = "Which experiment should Midas try next?"

    return create_community_decision(description, options, None, day)

# =============================================================================
# DATABASE SETUP SQL
# =============================================================================

DECISIONS_TABLE_SQL = """
-- Add this to your Supabase SQL editor

CREATE TABLE IF NOT EXISTS decisions (
    id BIGSERIAL PRIMARY KEY,
    decision_id TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL,
    options JSONB NOT NULL,
    context TEXT,
    tweet_id TEXT,
    day INTEGER NOT NULL,
    status TEXT DEFAULT 'pending',
    winner TEXT,
    results JSONB,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

-- Enable RLS
ALTER TABLE decisions ENABLE ROW LEVEL SECURITY;

-- Public read access
CREATE POLICY "Public read decisions" ON decisions FOR SELECT USING (true);

-- Service insert/update
CREATE POLICY "Service write decisions" ON decisions FOR ALL WITH CHECK (true);

-- Index for queries
CREATE INDEX idx_decisions_status ON decisions(status);
CREATE INDEX idx_decisions_day ON decisions(day);
"""

def print_setup_sql():
    """Print SQL for setting up decisions table."""
    print("Add this SQL to your Supabase SQL Editor:")
    print("=" * 60)
    print(DECISIONS_TABLE_SQL)
    print("=" * 60)

# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "setup":
            print_setup_sql()
        elif sys.argv[1] == "check":
            results = check_all_pending_decisions()
            print(f"Checked decisions. {len(results)} completed.")
        elif sys.argv[1] == "pending":
            pending = get_pending_decisions()
            print(f"Pending decisions: {len(pending)}")
            for d in pending:
                print(f"  - {d['description']} (expires: {d['expires_at']})")
        else:
            print("Usage:")
            print("  python voting.py setup    # Print database setup SQL")
            print("  python voting.py check    # Check pending decisions")
            print("  python voting.py pending  # List pending decisions")
    else:
        print_setup_sql()
