"""
Supabase database integration for MIDAS.
Handles saving and retrieving conversations and treasury data.
"""

import os
from datetime import datetime
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# SUPABASE CLIENT
# =============================================================================

def get_supabase_client() -> Client:
    """Get Supabase client instance."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in .env")

    return create_client(url, key)

# =============================================================================
# CONVERSATION OPERATIONS
# =============================================================================

def save_conversation(conversation_data: dict) -> dict:
    """
    Save a conversation to Supabase.

    Args:
        conversation_data: Dict with id, topic, day, treasury, messages, etc.

    Returns:
        Inserted row data
    """
    supabase = get_supabase_client()

    row = {
        "conversation_id": conversation_data["id"],
        "topic": conversation_data["topic"],
        "day": conversation_data["day"],
        "treasury_at_time": conversation_data["treasury"],
        "messages": conversation_data["messages"],
        "turn_count": conversation_data["turn_count"],
        "started_at": conversation_data["started_at"],
        "ended_at": conversation_data["ended_at"]
    }

    result = supabase.table("conversations").insert(row).execute()
    return result.data[0] if result.data else None

def get_conversations(limit: int = 50, day: int = None) -> list:
    """
    Retrieve conversations from Supabase.

    Args:
        limit: Max number of conversations to return
        day: Optional filter by day

    Returns:
        List of conversation records
    """
    supabase = get_supabase_client()

    query = supabase.table("conversations").select("*").order("started_at", desc=True).limit(limit)

    if day is not None:
        query = query.eq("day", day)

    result = query.execute()
    return result.data

def get_conversation_by_id(conversation_id: str) -> dict:
    """Get a specific conversation by ID."""
    supabase = get_supabase_client()

    result = supabase.table("conversations").select("*").eq("conversation_id", conversation_id).single().execute()
    return result.data

# =============================================================================
# TREASURY OPERATIONS
# =============================================================================

def save_treasury_update(
    day: int,
    amount: float,
    change: float,
    description: str,
    category: str = "other"
) -> dict:
    """
    Record a treasury change.

    Args:
        day: Current day of challenge
        amount: New treasury balance
        change: Amount changed (+/-)
        description: What caused the change
        category: Type of change (income, expense, investment, other)

    Returns:
        Inserted row data
    """
    supabase = get_supabase_client()

    row = {
        "day": day,
        "amount": amount,
        "change": change,
        "description": description,
        "category": category,
        "timestamp": datetime.now().isoformat()
    }

    result = supabase.table("treasury").insert(row).execute()
    return result.data[0] if result.data else None

def get_treasury_history(limit: int = 100) -> list:
    """Get treasury transaction history."""
    supabase = get_supabase_client()

    result = supabase.table("treasury").select("*").order("timestamp", desc=True).limit(limit).execute()
    return result.data

def get_current_treasury() -> float:
    """Get the most recent treasury balance."""
    supabase = get_supabase_client()

    result = supabase.table("treasury").select("amount").order("timestamp", desc=True).limit(1).execute()

    if result.data:
        return result.data[0]["amount"]
    return 1000.0  # Default starting amount

# =============================================================================
# DAILY SUMMARY OPERATIONS
# =============================================================================

def save_daily_summary(
    day: int,
    treasury_start: float,
    treasury_end: float,
    conversations_count: int,
    highlights: str,
    decisions: list = None
) -> dict:
    """Save a daily summary."""
    supabase = get_supabase_client()

    row = {
        "day": day,
        "treasury_start": treasury_start,
        "treasury_end": treasury_end,
        "treasury_change": treasury_end - treasury_start,
        "conversations_count": conversations_count,
        "highlights": highlights,
        "decisions": decisions or [],
        "timestamp": datetime.now().isoformat()
    }

    result = supabase.table("daily_summaries").insert(row).execute()
    return result.data[0] if result.data else None

def get_daily_summaries() -> list:
    """Get all daily summaries."""
    supabase = get_supabase_client()

    result = supabase.table("daily_summaries").select("*").order("day", desc=False).execute()
    return result.data


# =============================================================================
# SETUP SQL (Run this in Supabase SQL editor)
# =============================================================================

SETUP_SQL = """
-- Conversations table
CREATE TABLE IF NOT EXISTS conversations (
    id BIGSERIAL PRIMARY KEY,
    conversation_id TEXT UNIQUE NOT NULL,
    topic TEXT,
    day INTEGER NOT NULL,
    treasury_at_time DECIMAL(10,2),
    messages JSONB NOT NULL,
    turn_count INTEGER,
    started_at TIMESTAMPTZ,
    ended_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Treasury ledger
CREATE TABLE IF NOT EXISTS treasury (
    id BIGSERIAL PRIMARY KEY,
    day INTEGER NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    change DECIMAL(10,2) NOT NULL,
    description TEXT,
    category TEXT DEFAULT 'other',
    timestamp TIMESTAMPTZ DEFAULT NOW()
);

-- Daily summaries
CREATE TABLE IF NOT EXISTS daily_summaries (
    id BIGSERIAL PRIMARY KEY,
    day INTEGER UNIQUE NOT NULL,
    treasury_start DECIMAL(10,2),
    treasury_end DECIMAL(10,2),
    treasury_change DECIMAL(10,2),
    conversations_count INTEGER,
    highlights TEXT,
    decisions JSONB,
    timestamp TIMESTAMPTZ DEFAULT NOW()
);

-- Enable Row Level Security (optional but recommended)
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE treasury ENABLE ROW LEVEL SECURITY;
ALTER TABLE daily_summaries ENABLE ROW LEVEL SECURITY;

-- Public read access (since everything is public)
CREATE POLICY "Public read access" ON conversations FOR SELECT USING (true);
CREATE POLICY "Public read access" ON treasury FOR SELECT USING (true);
CREATE POLICY "Public read access" ON daily_summaries FOR SELECT USING (true);

-- Insert with service key only
CREATE POLICY "Service insert" ON conversations FOR INSERT WITH CHECK (true);
CREATE POLICY "Service insert" ON treasury FOR INSERT WITH CHECK (true);
CREATE POLICY "Service insert" ON daily_summaries FOR INSERT WITH CHECK (true);

-- Index for faster queries
CREATE INDEX idx_conversations_day ON conversations(day);
CREATE INDEX idx_treasury_day ON treasury(day);
"""

def print_setup_sql():
    """Print the SQL needed to set up Supabase tables."""
    print("Run this SQL in your Supabase SQL Editor:")
    print("=" * 60)
    print(SETUP_SQL)
    print("=" * 60)

if __name__ == "__main__":
    print_setup_sql()
