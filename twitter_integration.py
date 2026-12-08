"""
MIDAS Twitter/X Integration
Handles posting updates, summaries, and polls to X.
"""

import os
import tweepy
from datetime import datetime
from dotenv import load_dotenv
import anthropic

load_dotenv()

# =============================================================================
# TWITTER CLIENT SETUP
# =============================================================================

def get_twitter_client() -> tweepy.Client:
    """Get authenticated Twitter API v2 client."""
    return tweepy.Client(
        consumer_key=os.getenv("TWITTER_API_KEY"),
        consumer_secret=os.getenv("TWITTER_API_SECRET"),
        access_token=os.getenv("TWITTER_ACCESS_TOKEN"),
        access_token_secret=os.getenv("TWITTER_ACCESS_SECRET"),
        bearer_token=os.getenv("TWITTER_BEARER_TOKEN")
    )

def get_claude_client():
    """Get Anthropic client for generating summaries."""
    return anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# =============================================================================
# TWEET GENERATION
# =============================================================================

def generate_conversation_summary(conversation) -> str:
    """Use Claude to generate a tweet-sized summary of a conversation."""
    client = get_claude_client()

    # Format conversation for Claude
    convo_text = "\n\n".join([
        f"[{msg['agent'].upper()}]: {msg['content']}"
        for msg in conversation.messages
    ])

    response = client.messages.create(
        model="claude-sonnet-4-20250514",  # Use Sonnet for summaries (cheaper)
        max_tokens=150,
        system="""You write engaging Twitter summaries for an AI entrepreneur experiment called $MIDAS.
Keep it under 250 characters. Be punchy and interesting. Include 1-2 relevant emojis.
Don't use hashtags excessively - max 1-2 if any.
The tone should be exciting but authentic.""",
        messages=[{
            "role": "user",
            "content": f"""Summarize this conversation between Midas (AI entrepreneur) and their Advisor:

Day {conversation.day}/60 | Treasury: ${conversation.treasury:,.0f}
Topic: {conversation.topic}

{convo_text}

Write a tweet summarizing the key insight or decision from this conversation."""
        }]
    )

    return response.content[0].text

def generate_daily_recap_thread(day: int, treasury: float, conversations: list) -> list:
    """Generate a thread for daily recap."""
    client = get_claude_client()

    # Summarize the day's conversations
    convo_summaries = []
    for conv in conversations[:5]:  # Max 5 conversations
        topics = conv.get("topic", "Discussion")
        convo_summaries.append(f"- {topics}")

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        system="""You write Twitter threads for $MIDAS, an AI entrepreneur experiment.
Write a 2-3 tweet thread recapping the day.
Each tweet must be under 280 characters.
Be engaging and authentic. Light emoji use is fine.
Format: Return each tweet on a new line, separated by ---""",
        messages=[{
            "role": "user",
            "content": f"""Write a daily recap thread for Day {day}/60.

Treasury: ${treasury:,.0f} (goal: $10,000)
Progress: {(treasury/10000)*100:.1f}%
Conversations today: {len(conversations)}
Topics discussed:
{chr(10).join(convo_summaries)}

End with something that builds anticipation for tomorrow."""
        }]
    )

    # Parse tweets from response
    tweets = [t.strip() for t in response.content[0].text.split("---") if t.strip()]
    return tweets

# =============================================================================
# POSTING FUNCTIONS
# =============================================================================

def post_tweet(text: str, reply_to: str = None) -> dict:
    """Post a single tweet."""
    client = get_twitter_client()

    kwargs = {"text": text}
    if reply_to:
        kwargs["in_reply_to_tweet_id"] = reply_to

    response = client.create_tweet(**kwargs)
    print(f"Posted tweet: {response.data['id']}")
    return response.data

def post_thread(tweets: list) -> list:
    """Post a thread of tweets."""
    client = get_twitter_client()
    posted = []

    reply_to = None
    for tweet_text in tweets:
        kwargs = {"text": tweet_text}
        if reply_to:
            kwargs["in_reply_to_tweet_id"] = reply_to

        response = client.create_tweet(**kwargs)
        posted.append(response.data)
        reply_to = response.data["id"]
        print(f"Posted tweet {len(posted)}/{len(tweets)}: {response.data['id']}")

    return posted

def post_conversation_summary(conversation):
    """Post a summary of a conversation to Twitter."""
    summary = generate_conversation_summary(conversation)

    # Add link to website (update with your actual URL)
    website_url = os.getenv("WEBSITE_URL", "https://midas.ai")
    full_tweet = f"{summary}\n\nFull convo: {website_url}"

    # Ensure under 280 chars
    if len(full_tweet) > 280:
        # Truncate summary to fit
        max_summary_len = 280 - len(f"\n\nFull convo: {website_url}") - 3
        summary = summary[:max_summary_len] + "..."
        full_tweet = f"{summary}\n\nFull convo: {website_url}"

    return post_tweet(full_tweet)

def post_daily_recap(day: int, treasury: float, conversations: list):
    """Post the daily recap thread."""
    tweets = generate_daily_recap_thread(day, treasury, conversations)
    return post_thread(tweets)

# =============================================================================
# POLLS
# =============================================================================

def create_poll(question: str, options: list, duration_hours: int = 24) -> dict:
    """
    Create a poll on Twitter.

    Args:
        question: The poll question (max 280 chars)
        options: List of 2-4 options (each max 25 chars)
        duration_hours: How long the poll runs (default 24h)

    Returns:
        Tweet data with poll
    """
    client = get_twitter_client()

    # Validate inputs
    if len(options) < 2 or len(options) > 4:
        raise ValueError("Polls must have 2-4 options")

    for opt in options:
        if len(opt) > 25:
            raise ValueError(f"Option too long (max 25 chars): {opt}")

    # Convert hours to minutes for API
    duration_minutes = duration_hours * 60

    response = client.create_tweet(
        text=question,
        poll_options=options,
        poll_duration_minutes=duration_minutes
    )

    print(f"Created poll: {response.data['id']}")
    return response.data

def get_poll_results(tweet_id: str) -> dict:
    """
    Get results of a poll.

    Returns dict with options and vote counts.
    """
    client = get_twitter_client()

    # Need to use API v2 with poll fields
    response = client.get_tweet(
        tweet_id,
        expansions=["attachments.poll_ids"],
        poll_fields=["options", "voting_status", "end_datetime"]
    )

    if not response.includes or "polls" not in response.includes:
        return None

    poll = response.includes["polls"][0]
    return {
        "id": poll.id,
        "options": [
            {"label": opt["label"], "votes": opt["votes"]}
            for opt in poll.options
        ],
        "status": poll.voting_status,
        "end_time": poll.end_datetime
    }

# =============================================================================
# COMMUNITY DECISION POLLS
# =============================================================================

def create_decision_poll(
    decision_description: str,
    options: list,
    context: str = None
) -> dict:
    """
    Create a poll for a community decision.

    Args:
        decision_description: What Midas is deciding
        options: The choices (2-4 options)
        context: Optional additional context

    Returns:
        Poll tweet data
    """
    # Format the question
    question = f"$MIDAS Decision Time!\n\n{decision_description}"

    if context:
        question += f"\n\n{context}"

    # Ensure question fits
    if len(question) > 280:
        question = question[:277] + "..."

    return create_poll(question, options, duration_hours=24)

def check_and_announce_poll_result(tweet_id: str) -> dict:
    """
    Check a poll's results and post the outcome.

    Returns the winning option.
    """
    results = get_poll_results(tweet_id)

    if not results:
        return None

    if results["status"] != "closed":
        print("Poll still active")
        return None

    # Find winner
    winner = max(results["options"], key=lambda x: x["votes"])
    total_votes = sum(opt["votes"] for opt in results["options"])

    # Post result
    result_tweet = f"""Poll Results Are In!

Winner: {winner['label']} ({winner['votes']}/{total_votes} votes)

The community has spoken. Let's do this!"""

    post_tweet(result_tweet, reply_to=tweet_id)

    return {
        "winner": winner["label"],
        "votes": winner["votes"],
        "total_votes": total_votes,
        "all_results": results["options"]
    }

# =============================================================================
# ENGAGEMENT HELPERS
# =============================================================================

def post_milestone(milestone: str, treasury: float, day: int):
    """Post when hitting a milestone."""
    tweet = f"""MILESTONE ALERT!

{milestone}

Day {day}/60 | Treasury: ${treasury:,.0f}

Thank you to everyone following along on this journey!"""

    return post_tweet(tweet)

def post_experiment_update(
    experiment_name: str,
    status: str,  # "started", "update", "completed", "failed"
    details: str,
    revenue: float = None
):
    """Post an update about an ongoing experiment."""
    status_emoji = {
        "started": "🚀",
        "update": "📊",
        "completed": "✅",
        "failed": "❌"
    }.get(status, "📌")

    tweet = f"""{status_emoji} Experiment {status.upper()}: {experiment_name}

{details}"""

    if revenue is not None:
        if revenue > 0:
            tweet += f"\n\n💰 Revenue: +${revenue:,.2f}"
        else:
            tweet += f"\n\n💸 Cost: ${abs(revenue):,.2f}"

    return post_tweet(tweet)

# =============================================================================
# TESTING
# =============================================================================

def test_connection():
    """Test Twitter API connection."""
    try:
        client = get_twitter_client()
        me = client.get_me()
        print(f"Connected as: @{me.data.username}")
        return True
    except Exception as e:
        print(f"Connection failed: {e}")
        return False

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            test_connection()
        elif sys.argv[1] == "tweet" and len(sys.argv) > 2:
            text = " ".join(sys.argv[2:])
            post_tweet(text)
        else:
            print("Usage:")
            print("  python twitter_integration.py test     # Test connection")
            print("  python twitter_integration.py tweet 'text here'  # Post tweet")
    else:
        test_connection()
