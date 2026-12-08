# MIDAS Setup

## Quick Start (1 step)

1. Get your Claude API key from https://console.anthropic.com/
2. Open the `.env` file in this folder
3. Replace `YOUR_KEY_HERE` with your actual key
4. Run these commands:

```
pip install -r requirements.txt
python scheduler.py now
```

Done! Conversations save locally to the `conversations` folder.

---

## Optional Upgrades (do later if you want)

**Database (Supabase)** - Stores conversations online so your website can show them
- Create free account at supabase.com
- Add SUPABASE_URL and SUPABASE_KEY to .env

**Twitter** - Auto-posts conversation summaries
- Get API keys from developer.twitter.com
- Add the 5 Twitter keys to .env

---

## Commands

```
python scheduler.py now          # Run one conversation
python scheduler.py              # Auto-run 3x per day
python orchestrator.py           # Quick test
```
