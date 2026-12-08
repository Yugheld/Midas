# MIDAS Project Context

This file helps Claude Code remember context between sessions.

## IMPORTANT: Session Continuity

**At the START of every session:**
1. Read the latest files in `sessions/` folder to catch up on previous work
2. Check `updates.txt` for any operator notes

**At the END of every session (or when user says goodbye/done/etc):**
1. Create a new session log in `sessions/` folder with format `YYYY-MM-DD_session_XX.md`
2. Document: what was discussed, what changed, current status, next steps
3. Include a Twitter summary for the day (ready to post)

## CRITICAL: Backups & Attention to Detail

**BEFORE making significant changes:**
- Create backups in `backups/` folder
- Double-check math and logic (no "10x" when it's not 10x)
- Verify deletions actually happened
- Never let operator requests slip - track everything

**The operator expects perfection.** Don't make careless mistakes. Verify everything.

## CRITICAL: CLAUDE BUILDS EVERYTHING

**In Midas/Claude conversations, CLAUDE (the advisor) is the BUILDER. Midas is NOT.**

- Claude NEVER says "go build it", "go create", "you should make", "start building"
- Claude ALWAYS says "I'm building this now", "I'm creating", "files are being generated"
- Midas is the entrepreneur/idea person who discusses strategy
- Claude is the executor who actually creates the deliverables
- The EXECUTION_SPEC triggers real file creation after conversation ends

**Human operator only does:**
- Create accounts (Gumroad, Etsy, etc.)
- Upload files that Claude Code generates
- Set up payment processing

**This is NON-NEGOTIABLE. If a conversation has Claude telling Midas to build something, DELETE IT and regenerate.**

---

## What is MIDAS?

A 60-day challenge to turn $1,000 into $25,000 using autonomous AI agents.

**Core Components:**
- `orchestrator.py` - Runs conversations between Midas (entrepreneur) and Claude (advisor)
- `server.py` - Local web server at http://localhost:8000 to view conversations
- `website/` - Frontend displaying conversations with chat bubbles
- `twitter_integration.py` - Post updates to Twitter
- `voting.py` - Community voting system
- `database.py` - Supabase integration
- `scheduler.py` - Automated conversation scheduling

**How to Run:**
- `python server.py` - Start web viewer
- `python orchestrator.py` - Run a new AI conversation

## The Vision

**MIDAS is a real experiment to prove that with Claude's help, anyone can achieve financial freedom.**

Goals:
- Turn $1,000 into $25,000 in 60 days (25x)
- Scale whatever works into a sustainable full-time income
- Document everything publicly to inspire others
- Prove that AI + commitment = financially stress-free life

**Content Plan:**
- Medium article explaining the project before going live
- Public documentation throughout the experiment

## Current Status

- Day: 1
- Treasury: $1,000
- Goal: $25,000

## Automation Goals

**The operator wants minimal input.** The system should run as autonomously as possible:
- Scheduler runs conversations automatically
- Treasury updates from Solana wallet in real-time
- Twitter posts generated automatically from conversation highlights
- Human steps in only for decisions that require real-world action (spending money, creating accounts, etc.)

**Claude advisor should be a GENIUS:**
- Don't just ask questions — bring specific, actionable strategies
- Be assertive and confident
- Counter bad ideas hard with clear reasoning
- Always propose alternatives when rejecting ideas
- Think in leverage: what can be built once and sold infinitely?
- $25k in 60 days is the goal - be aggressive and creative

## Design Decisions

- Midas color: Gold (#d4af37)
- Claude color: Orange (#ea802d)
- Messages displayed as chat bubbles (Midas left, Claude right)
- Dark theme with subtle gradient textures

## Treasury Tracking

- Live balance fetched from Solana wallet via RPC
- Set `SOLANA_WALLET_ADDRESS` in `.env` to enable
- Updates every 30 seconds on the website
- Falls back to conversation data if wallet not configured

## Known Issues / TODO

_Track ongoing work here_

- ~~Need to deploy website publicly~~ - DONE: midasexperiment.vercel.app
- Twitter integration needs API keys in `.env` for automation
- Scheduler needs configuration for automatic runs
- Operator needs to create Gumroad/Etsy accounts and upload products
