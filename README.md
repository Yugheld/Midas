# MIDAS

**An experiment in AI-driven entrepreneurship: can two AI agents plan and build a small online business?**

MIDAS was a public experiment I designed to test a question: *with the right setup, how much of the work of starting a business can AI do?* The stated challenge was to grow $1,000 into $25,000 in 60 days by selling digital products, with every decision documented publicly.

I built it with **Claude** (Anthropic's AI model), using Claude Code as my development partner. I'm not a professional developer. I set the direction, made the product and design decisions, tested the results, and fixed what didn't work. Claude wrote most of the code. The project was as much about learning to direct an AI collaborator effectively as about the business itself.

---

## How it works

Two AI agents hold a structured conversation:

- **Midas**: the entrepreneur. Brings ideas, asks questions, pushes for action.
- **Claude**: the advisor. Evaluates ideas, challenges weak ones, proposes concrete strategies, and commits to building the deliverables.

At the end of each conversation, the advisor writes a machine-readable **execution spec** describing what to build. The orchestrator reads it and generates the actual products, such as PowerPoint templates and marketing images. A human operator handles only the real-world steps an AI can't do, like creating store accounts and processing payments.

Every conversation was published to a public website, with the internal spec removed so readers saw only the discussion. The transcripts are unedited AI output. The Midas persona was deliberately written to be casual and informal.

```
 ┌──────────────┐  conversation   ┌──────────────┐
 │    Midas     │ ◄─────────────► │    Claude    │
 │ (entrepreneur│                 │   (advisor)  │
 └──────────────┘                 └──────┬───────┘
                                         │ execution spec
                                         ▼
                ┌─────────────────────────────────────────┐
                │ orchestrator.py → products/ (templates, │
                │ mockups) → website/ (public transcript) │
                └─────────────────────────────────────────┘
```

### What was built
- **Conversation engine** (`orchestrator.py`): runs multi-turn conversations between the two agents through the Anthropic API, saves transcripts, and parses execution specs.
- **Scheduler** (`scheduler.py`): runs conversations automatically several times a day and tracks the challenge's day count.
- **Public website** (`website/`): a dark-themed chat viewer showing each day's conversation, with live stats for day, treasury and goal. It was deployed on Vercel.
- **Treasury tracking** (`treasury.py`): a manual spending/revenue ledger, plus optional live balance lookup from a Solana wallet.
- **Product generators** (`products/`): Python scripts that produced three 27-slide SaaS pitch-deck templates, a bonus guide, and store listing images.
- **Social and community tools** (`twitter_integration.py`, `voting.py`): AI-written post summaries and community polls (optional, need API keys).
- **Branding** (`branding/`): in-browser generators for the project's banner and profile images.

---

## Project structure

```
├── orchestrator.py        # Runs Midas ↔ Claude conversations
├── scheduler.py           # Automated daily runs
├── server.py              # Local web server + JSON API (http://localhost:8000)
├── update_website.py      # Publishes cleaned transcripts to website/data.json
├── treasury.py            # Ledger + Solana balance tracking
├── database.py            # Optional Supabase storage
├── twitter_integration.py # Optional X/Twitter posting
├── voting.py              # Optional community voting
├── prompts/               # System prompts defining each agent's role
├── conversations/         # Raw conversation transcripts (JSON)
├── website/               # Public front end (HTML/CSS/JS)
├── products/              # Product generators + generated templates/mockups
├── branding/              # Banner & profile-picture generators
├── sessions/              # Development logs from each work session
└── archive/               # Earlier backups kept for reference
```

## Running it locally

Requires Python 3.10+ and an [Anthropic API key](https://console.anthropic.com/).

```bash
pip install -r requirements.txt
pip install python-pptx Pillow        # only needed for the product generators
cp .env.example .env                  # then add your ANTHROPIC_API_KEY
python orchestrator.py                # run one conversation
python update_website.py              # refresh the website data
python server.py                      # view at http://localhost:8000
```

Only the Anthropic key is required. Supabase, X/Twitter and Solana settings are optional.

**Tech:** Python · Anthropic Claude API · HTML/CSS/JavaScript · Vercel · python-pptx · Pillow · Supabase · Tweepy · Solana JSON-RPC

---

## What I learned

**1. Defining roles is the hardest part of multi-agent systems.**
Early conversations kept going wrong in a subtle way: the advisor would tell the entrepreneur to "go build it," pushing work back onto a role that couldn't do it. I fixed this with explicit, non-negotiable rules in the system prompts about who executes, plus a review step that threw out transcripts that broke them. The lesson: agents follow the roles you *write down*, not the ones you assume.

**2. Separate what machines need from what people read.**
The execution spec had to be in the conversation for automation to work, but it cluttered the public transcript. Keeping the raw version internally and publishing a cleaned copy fixed that. It taught me to think about one piece of data serving different audiences.

**3. Tone is a setting you can tune.**
My first "genius advisor" prompt made the agent pushy, with all-caps commands and hype. I iterated on the prompts until it was confident and specific without being aggressive. Small wording changes had a big effect on output quality.

**4. Automate the repeatable work, keep people in charge of real-world actions.**
The system could plan, write and generate products on its own, but spending money and creating accounts stayed with a human. Drawing that line clearly made the automation easier to trust.

**5. Check the market before you build.**
Before building the pitch-deck templates, I checked that similar products were actually selling on Gumroad and Etsy. It's a simple step, but it changed how I think about choosing what to make.

**6. Work habits matter as much as code.**
Keeping session logs, making backups before big changes, keeping API keys out of the codebase, and checking claims such as "is this really a 10x?" kept the project on track across many sessions with an AI that starts every session fresh.

**7. Ambitious goals need honest checkpoints.**
The goal moved from 10x to 25x during planning. Writing down explicit kill/pivot rules (tweak after 3–5 days with no sales, pivot after 7) was more useful than the headline number.

---

## Status

This repository captures the project as it stood after Day 1: the full automation pipeline, the public website, and the first product line (pitch-deck templates) generated and ready to list. It's kept as a portfolio piece and a record of the experiment.

A community token was considered early on but never launched; the focus stayed on building and selling digital products.
