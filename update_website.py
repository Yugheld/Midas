"""
Update website/data.json with cleaned conversations (EXECUTION_SPEC stripped).
"""

import json
import glob
import re
from pathlib import Path

def strip_execution_spec(content: str) -> str:
    """Remove EXECUTION_SPEC block from message content for public display."""
    cleaned = re.sub(
        r'\n*\[EXECUTION_SPEC\].*?\[/EXECUTION_SPEC\]\n*',
        '',
        content,
        flags=re.DOTALL
    )
    return cleaned.strip()

def get_public_conversation(conv: dict) -> dict:
    """Return a copy of the conversation with EXECUTION_SPEC stripped."""
    public = conv.copy()
    public["messages"] = []

    for msg in conv["messages"]:
        clean_msg = msg.copy()
        if msg["agent"] == "claude":
            clean_msg["content"] = strip_execution_spec(msg["content"])
        public["messages"].append(clean_msg)

    return public

def main():
    base_dir = Path(__file__).parent
    conv_files = glob.glob(str(base_dir / "conversations" / "*.json"))

    conversations = []
    for f in conv_files:
        with open(f, 'r', encoding='utf-8') as file:
            conv = json.load(file)
            # Strip EXECUTION_SPEC for public display
            public_conv = get_public_conversation(conv)
            conversations.append(public_conv)

    # Sort by start time, newest first
    conversations.sort(key=lambda x: x.get('started_at', ''), reverse=True)

    # Write to website/data.json
    output_path = base_dir / "website" / "data.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({'conversations': conversations}, f)

    print(f"Updated {output_path} with {len(conversations)} conversation(s)")
    print("EXECUTION_SPEC blocks stripped from public display.")

if __name__ == "__main__":
    main()
