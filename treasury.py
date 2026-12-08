"""
Treasury Tracker
Fetches real-time Solana wallet balance and tracks spending/revenue.
"""

import os
import json
import urllib.request
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

SOLANA_RPC_URL = os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
SOLANA_WALLET = os.getenv("SOLANA_WALLET_ADDRESS", "")
LEDGER_FILE = Path(__file__).parent / "ledger.json"

# Lamports to SOL conversion
LAMPORTS_PER_SOL = 1_000_000_000


# =============================================================================
# LEDGER FUNCTIONS (Manual spending/revenue tracking)
# =============================================================================

def load_ledger() -> dict:
    """Load the ledger file."""
    if LEDGER_FILE.exists():
        with open(LEDGER_FILE) as f:
            return json.load(f)
    return {"starting_capital": 1000, "transactions": []}


def save_ledger(ledger: dict):
    """Save the ledger file."""
    with open(LEDGER_FILE, "w") as f:
        json.dump(ledger, f, indent=2)


def add_transaction(amount: float, description: str, category: str = "other") -> dict:
    """
    Add a transaction to the ledger.

    Args:
        amount: Positive for revenue, negative for expenses
        description: What this transaction was for
        category: Type of transaction (expense, revenue, investment, etc.)

    Returns:
        The new transaction record
    """
    ledger = load_ledger()

    transaction = {
        "id": len(ledger["transactions"]) + 1,
        "date": datetime.now().isoformat(),
        "amount": amount,
        "description": description,
        "category": category,
        "running_total": get_ledger_balance() + amount
    }

    ledger["transactions"].append(transaction)
    save_ledger(ledger)

    return transaction


def get_ledger_balance() -> float:
    """Get current balance based on ledger transactions."""
    ledger = load_ledger()
    total = ledger.get("starting_capital", 1000)
    for t in ledger.get("transactions", []):
        total += t["amount"]
    return total


def get_ledger_summary() -> dict:
    """Get a summary of all ledger activity."""
    ledger = load_ledger()
    transactions = ledger.get("transactions", [])

    total_spent = sum(t["amount"] for t in transactions if t["amount"] < 0)
    total_revenue = sum(t["amount"] for t in transactions if t["amount"] > 0)

    return {
        "starting_capital": ledger.get("starting_capital", 1000),
        "total_spent": abs(total_spent),
        "total_revenue": total_revenue,
        "net_change": total_revenue + total_spent,
        "current_balance": get_ledger_balance(),
        "transaction_count": len(transactions),
        "recent_transactions": transactions[-5:] if transactions else []
    }


def get_sol_balance(wallet_address: str = None) -> dict:
    """
    Fetch SOL balance for a wallet address.

    Returns:
        dict with 'sol', 'usd', 'wallet', 'error' keys
    """
    wallet = wallet_address or SOLANA_WALLET

    if not wallet:
        return {"sol": 0, "usd": 0, "wallet": None, "error": "No wallet address configured"}

    try:
        # Get SOL balance
        payload = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getBalance",
            "params": [wallet]
        }).encode()

        req = urllib.request.Request(
            SOLANA_RPC_URL,
            data=payload,
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        if "error" in data:
            return {"sol": 0, "usd": 0, "wallet": wallet, "error": data["error"]["message"]}

        lamports = data.get("result", {}).get("value", 0)
        sol_balance = lamports / LAMPORTS_PER_SOL

        # Get SOL price in USD
        usd_value = get_sol_price() * sol_balance

        return {
            "sol": round(sol_balance, 4),
            "usd": round(usd_value, 2),
            "wallet": wallet,
            "error": None
        }

    except Exception as e:
        return {"sol": 0, "usd": 0, "wallet": wallet, "error": str(e)}


def get_sol_price() -> float:
    """Fetch current SOL price in USD from CoinGecko."""
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=solana&vs_currencies=usd"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})

        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        return data.get("solana", {}).get("usd", 0)
    except:
        return 0  # Fallback if price fetch fails


def get_treasury_status() -> dict:
    """
    Get full treasury status for display.

    Returns:
        dict with treasury info, ledger summary, and goal progress
    """
    balance = get_sol_balance()
    ledger = get_ledger_summary()

    # Use wallet balance if available, otherwise use ledger balance
    current_value = balance["usd"] if balance["usd"] > 0 else ledger["current_balance"]

    goal = 10000
    progress = min((current_value / goal) * 100, 100) if current_value else 0

    return {
        "balance": balance,
        "ledger": ledger,
        "current_value": current_value,
        "goal": goal,
        "progress": round(progress, 1),
        "remaining": max(goal - current_value, 0)
    }


if __name__ == "__main__":
    # Test the treasury tracker
    print("Testing treasury tracker...")
    print(f"Wallet: {SOLANA_WALLET or 'Not configured'}")

    if SOLANA_WALLET:
        status = get_treasury_status()
        print(f"SOL Balance: {status['balance']['sol']} SOL")
        print(f"USD Value: ${status['balance']['usd']}")
        print(f"Progress: {status['progress']}%")
    else:
        print("Set SOLANA_WALLET_ADDRESS in .env to test")
