"""
MIDAS Orchestrator
Runs autonomous conversations between Midas and Claude agents.
"""

import anthropic
import os
import sys
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Fix Windows encoding issues
sys.stdout.reconfigure(encoding='utf-8')

# =============================================================================
# CONFIGURATION
# =============================================================================

MODEL = "claude-sonnet-4-20250514"
MAX_TOKENS = 1024
MAX_TURNS = 10  # Each turn = one message from each agent

# Load system prompts
PROMPTS_DIR = Path(__file__).parent / "prompts"

def load_prompt(filename: str) -> str:
    with open(PROMPTS_DIR / filename, "r") as f:
        return f.read()

MIDAS_SYSTEM_PROMPT = load_prompt("midas.txt")
CLAUDE_SYSTEM_PROMPT = load_prompt("advisor.txt")

# =============================================================================
# ANTHROPIC CLIENT
# =============================================================================

client = anthropic.Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

# =============================================================================
# CONVERSATION STATE
# =============================================================================

class Conversation:
    def __init__(self, topic: str = None, day: int = 1, treasury: float = 1000.0):
        self.id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.topic = topic
        self.day = day
        self.treasury = treasury
        self.messages = []  # Full conversation history
        self.started_at = datetime.now().isoformat()

    def add_message(self, role: str, agent: str, content: str):
        """Add a message to the conversation."""
        self.messages.append({
            "agent": agent,
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def get_history_for_agent(self, agent: str) -> list:
        """
        Get conversation history formatted for Claude API.
        Alternates user/assistant roles based on perspective.
        """
        history = []
        for msg in self.messages:
            if msg["agent"] == agent:
                # This agent's messages are "assistant"
                history.append({"role": "assistant", "content": msg["content"]})
            else:
                # Other agent's messages are "user"
                history.append({"role": "user", "content": msg["content"]})
        return history

    def to_dict(self) -> dict:
        """Convert conversation to dictionary for saving."""
        return {
            "id": self.id,
            "topic": self.topic,
            "day": self.day,
            "treasury": self.treasury,
            "started_at": self.started_at,
            "ended_at": datetime.now().isoformat(),
            "messages": self.messages,
            "turn_count": len(self.messages) // 2
        }

# =============================================================================
# AGENT FUNCTIONS
# =============================================================================

def get_context_block(day: int, treasury: float) -> str:
    """Generate current context for agents, including updates."""
    base_context = f"""
[CURRENT STATUS]
- Day: {day}/60
- Treasury: ${treasury:,.2f}
- Goal: $25,000
- Progress: {(treasury / 25000) * 100:.1f}%
"""
    # Try to read updates from operator
    try:
        updates_file = Path(__file__).parent / "updates.txt"
        if updates_file.exists():
            with open(updates_file, "r") as f:
                updates = f.read().strip()
                # Filter out comments and empty lines
                lines = [l for l in updates.split("\n") if l.strip() and not l.strip().startswith("#")]
                if lines:
                    base_context += "\n[UPDATES FROM OPERATOR]\n"
                    base_context += "\n".join(lines)
                    base_context += "\n"
    except Exception:
        pass

    return base_context

def call_agent(
    agent: str,
    system_prompt: str,
    messages: list,
    context: str
) -> str:
    """Call Claude API for an agent response."""

    full_system = f"{system_prompt}\n\n{context}"

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=full_system,
        messages=messages
    )

    return response.content[0].text

def midas_speak(conversation: Conversation, is_opener: bool = False) -> str:
    """Generate Midas's next message."""

    context = get_context_block(conversation.day, conversation.treasury)

    if is_opener:
        # First message - Midas opens with the topic
        messages = [{
            "role": "user",
            "content": f"Start a conversation about: {conversation.topic}\n\nShare your current thinking and what you want to discuss with Claude."
        }]
    else:
        messages = conversation.get_history_for_agent("midas")

    response = call_agent("midas", MIDAS_SYSTEM_PROMPT, messages, context)
    conversation.add_message("assistant", "midas", response)

    return response

def claude_speak(conversation: Conversation) -> str:
    """Generate Claude's next message."""

    context = get_context_block(conversation.day, conversation.treasury)
    messages = conversation.get_history_for_agent("claude")

    response = call_agent("claude", CLAUDE_SYSTEM_PROMPT, messages, context)
    conversation.add_message("assistant", "claude", response)

    return response

# =============================================================================
# CONVERSATION LOOP
# =============================================================================

def run_conversation(
    topic: str,
    day: int = 1,
    treasury: float = 1000.0,
    max_turns: int = MAX_TURNS,
    verbose: bool = True
) -> Conversation:
    """
    Run a full conversation between Midas and Claude.

    Args:
        topic: What the conversation is about
        day: Current day of the challenge (1-60)
        treasury: Current treasury balance
        max_turns: Maximum back-and-forth exchanges
        verbose: Print conversation as it happens

    Returns:
        Completed Conversation object
    """

    conversation = Conversation(topic=topic, day=day, treasury=treasury)

    if verbose:
        print(f"\n{'='*60}")
        print(f"MIDAS CONVERSATION - Day {day}")
        print(f"Topic: {topic}")
        print(f"Treasury: ${treasury:,.2f}")
        print(f"{'='*60}\n")

    for turn in range(max_turns):
        # Midas speaks
        if verbose:
            print(f"[MIDAS]")

        midas_msg = midas_speak(conversation, is_opener=(turn == 0))

        if verbose:
            print(f"{midas_msg}\n")
            print("-" * 40 + "\n")

        # Claude responds
        if verbose:
            print(f"[CLAUDE]")

        claude_msg = claude_speak(conversation)

        if verbose:
            print(f"{claude_msg}\n")
            print("-" * 40 + "\n")

        # Check for natural ending (optional: could add logic here)
        # For now, just run the full max_turns

    return conversation

# =============================================================================
# EXECUTION PHASE
# =============================================================================

import re
import subprocess

def parse_execution_spec(conversation: Conversation) -> dict:
    """Extract EXECUTION_SPEC JSON from any Claude message (prefers last one with spec)."""
    # Look through all Claude messages from newest to oldest
    for msg in reversed(conversation.messages):
        if msg["agent"] == "claude":
            content = msg["content"]
            # Look for [EXECUTION_SPEC] block
            match = re.search(r'\[EXECUTION_SPEC\]\s*(\{.*?\})\s*\[/EXECUTION_SPEC\]',
                            content, re.DOTALL)
            if match:
                try:
                    spec = json.loads(match.group(1))
                    # Normalize the spec if it's missing products array
                    if "products" not in spec and "files_ready" in spec:
                        # Convert old format to new format
                        spec["products"] = [{
                            "type": "pitch_deck_templates",
                            "name": spec.get("name", "Product"),
                            "files": spec.get("files_ready", [])
                        }]
                    return spec
                except json.JSONDecodeError as e:
                    print(f"Warning: Could not parse EXECUTION_SPEC: {e}")
                    continue  # Try earlier messages
    return None

def execute_spec(spec: dict):
    """Execute the creation tasks based on the spec."""
    if not spec:
        print("No execution spec found - conversation was discussion only.")
        return

    print("\n" + "="*60)
    print("EXECUTION PHASE")
    print("="*60)

    products = spec.get("products", [])

    for product in products:
        product_type = product.get("type", "")
        print(f"\nCreating: {product.get('name', 'Unknown product')}")

        if product_type in ["pitch_deck_templates", "startup_founder_kit", "founder_kit"]:
            # Run the pitch deck creator
            print("  - Generating PowerPoint templates...")
            result = subprocess.run([sys.executable, "products/create_pitch_deck.py"],
                         capture_output=True, text=True)
            if result.returncode == 0:
                print("  - PowerPoint templates created")
            else:
                print(f"  - Error: {result.stderr}")

            # Run mockup creator
            print("  - Generating product mockups...")
            result = subprocess.run([sys.executable, "products/create_mockups.py"],
                         capture_output=True, text=True)
            if result.returncode == 0:
                print("  - Mockup images created")
            else:
                print(f"  - Error: {result.stderr}")

            print("  - All files created in products/pitch_deck_templates/")

        elif product_type in ["content_calendar", "social_media_templates"]:
            print("  - Content calendar creation not yet implemented")

        elif product_type in ["email_sequences", "email_templates"]:
            print("  - Email sequence creation not yet implemented")

        elif product_type in ["notion_template", "notion_dashboard"]:
            print("  - Notion template creation not yet implemented")

        else:
            # Try to run generic creation anyway
            print(f"  - Product type '{product_type}' - running pitch deck creator as default")
            subprocess.run([sys.executable, "products/create_pitch_deck.py"],
                         capture_output=True)
            subprocess.run([sys.executable, "products/create_mockups.py"],
                         capture_output=True)
            print("  - Files created in products/pitch_deck_templates/")

    # Show operator actions
    operator_actions = spec.get("operator_actions", [])
    if operator_actions:
        print("\n" + "-"*60)
        print("OPERATOR ACTIONS REQUIRED:")
        for i, action in enumerate(operator_actions, 1):
            print(f"  {i}. {action}")

    print("\n" + "="*60)

# =============================================================================
# SAVING CONVERSATIONS
# =============================================================================

def strip_execution_spec(content: str) -> str:
    """Remove EXECUTION_SPEC block from message content for public display."""
    # Remove the entire [EXECUTION_SPEC]...[/EXECUTION_SPEC] block
    cleaned = re.sub(
        r'\n*\[EXECUTION_SPEC\].*?\[/EXECUTION_SPEC\]\n*',
        '',
        content,
        flags=re.DOTALL
    )
    return cleaned.strip()

def get_public_conversation(conversation_dict: dict) -> dict:
    """Return a copy of the conversation with EXECUTION_SPEC stripped for public display."""
    public = conversation_dict.copy()
    public["messages"] = []

    for msg in conversation_dict["messages"]:
        clean_msg = msg.copy()
        if msg["agent"] == "claude":
            clean_msg["content"] = strip_execution_spec(msg["content"])
        public["messages"].append(clean_msg)

    return public

def save_conversation_local(conversation: Conversation):
    """Save conversation to local JSON file."""

    output_dir = Path(__file__).parent / "conversations"
    output_dir.mkdir(exist_ok=True)

    # Sanitize filename - remove characters Windows doesn't allow
    safe_topic = conversation.topic[:30].replace(' ', '_')
    for char in ['?', '/', '\\', ':', '*', '"', '<', '>', '|']:
        safe_topic = safe_topic.replace(char, '')
    filename = f"{conversation.id}_{safe_topic}.json"
    filepath = output_dir / filename

    with open(filepath, "w") as f:
        json.dump(conversation.to_dict(), f, indent=2)

    print(f"Saved conversation to: {filepath}")
    return filepath

def save_conversation_supabase(conversation: Conversation):
    """Save conversation to Supabase."""
    try:
        from database import save_conversation
        result = save_conversation(conversation.to_dict())
        print(f"Saved conversation to Supabase: {conversation.id}")
        return result
    except Exception as e:
        print(f"Warning: Could not save to Supabase: {e}")
        print("Conversation saved locally only.")
        return None

# =============================================================================
# MAIN
# =============================================================================

def main():
    """Run a test conversation."""

    # Example conversation
    conversation = run_conversation(
        topic="What should be our first experiment to make money?",
        day=1,
        treasury=1000.0,
        max_turns=5,
        verbose=True
    )

    # Save locally (always)
    save_conversation_local(conversation)

    # Save to Supabase (if configured)
    save_conversation_supabase(conversation)

    print(f"\nConversation complete! {len(conversation.messages)} messages.")

    # Parse and execute any creation tasks
    spec = parse_execution_spec(conversation)
    if spec:
        execute_spec(spec)
    else:
        print("\nNo EXECUTION_SPEC found - manual review may be needed.")

if __name__ == "__main__":
    main()
