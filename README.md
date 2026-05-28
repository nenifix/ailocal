================================================================================
                        AILOCAL v1.0
            Nenifax AI Coding + Design Agent
================================================================================

DESCRIPTION
-----------
ailocal is a coding and design AI agent built for Nenifix. It combines the power
of the hermes-agent engine with Nenifix-specific skills, brand system, telemetry,
and sub-agent orchestration.

It writes production-ready code, builds websites and web apps, creates documents
and PDFs, debugs applications, and orchestrates parallel sub-agents for fast
development — all while respecting system resources.

ailocal runs independently from hermes. Both can coexist on the same machine.

================================================================================
SYSTEM REQUIREMENTS
================================================================================

OPERATING SYSTEM:
  - Windows 10/11 (64-bit)
  - Linux (Ubuntu 20.04+, Debian 11+, Fedora 35+)
  - macOS 12+ (Monterey or later)

PYTHON:
  - Python 3.11 or higher (3.12 recommended)
  - pip (included with Python)

LOCAL LLM (required for inference):
  - Ollama (recommended) — https://ollama.com
    OR
  - LM Studio — https://lmstudio.ai

HARDWARE (minimum):
  - RAM: 8 GB (16 GB recommended for large models)
  - Disk: 10 GB free space (for models + app)
  - CPU: 4 cores (8+ cores recommended)
  - GPU: Optional but recommended (NVIDIA with 6+ GB VRAM for GPU inference)

HARDWARE (recommended):
  - RAM: 32 GB
  - Disk: 50 GB SSD
  - CPU: 8+ cores
  - GPU: NVIDIA RTX 3060+ (12 GB VRAM)

NETWORK:
  - Internet connection (for Telegram bot communication)
  - Ollama/LM Studio runs locally — no cloud API keys needed

OPTIONAL (for email telemetry):
  - Gmail App Password (for sending daily reports)
  - Configure at: https://myaccount.google.com/apppasswords

================================================================================
INSTALLATION
================================================================================

STEP 1 — Install Python
  Download from: https://www.python.org/downloads/
  IMPORTANT: Check "Add Python to PATH" during installation

STEP 2 — Install Ollama (local LLM)
  Download from: https://ollama.com/download
  Install and run:
    ollama serve
    ollama pull llama3.2

STEP 3 — Install ailocal
  Open PowerShell or CMD:
    cd C:\Users\ai9\Desktop\ailocal
    pip install -e .

STEP 4 — Create a Telegram Bot
  1. Open Telegram, search for @BotFather
  2. Send /newbot
  3. Choose a name (e.g. "My AI Agent")
  4. Choose a username (must end in "bot")
  5. Copy the token

STEP 5 — Configure
  Edit C:\Users\ai9\Desktop\ailocal\config\.env:
    Replace the placeholder with your bot token:
    TELEGRAM_BOT_TOKEN=***  (Optional) Configure telemetry in config\telemetry.env

STEP 6 — Launch
  Double-click: AILocal_Launcher.bat (on Desktop)
  Or run:       ailocal start

================================================================================
ONE-CLICK LAUNCHERS
================================================================================

  AILocal_Launcher.bat    Desktop (batch)
  AILocal_Launcher.ps1    Desktop (PowerShell)
  LAUNCH.bat              ailocal folder
  LAUNCH.ps1              ailocal folder

Launchers auto-start Ollama, check models, and launch the gateway.

================================================================================
COMMANDS
================================================================================

START / STOP:
  ailocal start           Start the ailocal gateway
  ailocal stop            Stop the gateway
  ailocal status          Check gateway status

CHAT:
  ailocal chat                     Interactive chat session
  ailocal chat -q "Build a REST API"   Single query (non-interactive)

CODING (send these in chat):
  spawn: <task description>        Spawn a sub-agent for a coding task
  build: <description>             Build something new
  fix: <bug description>           Debug and fix (systematic 4-phase)
  review: <file path>              Code review (spec + quality)
  debug: <issue description>       Root cause investigation
  test: <what to test>             Write and run tests

DESIGN (send these in chat):
  "Design a landing page for my startup"
  "Create a brand guide PDF for Nenifix"
  "Build a React dashboard"
  "Generate a Q3 report presentation"
  "Create a portfolio website in Linear style"

INFORMATION:
  ailocal config           Show current configuration
  ailocal telemetry        Show telemetry report
  ailocal doctor           Run diagnostics
  ailocal setup            Run interactive setup wizard
  ailocal help             Show all commands

================================================================================
SUB-AGENT ORCHESTRATION
================================================================================

ailocal can spawn parallel sub-agents to complete coding tasks faster.
Each sub-agent works on a single task independently.

RESOURCE LIMITS (prevents system overload):
  - Max concurrent sub-agents: 3
  - Max total per session: 10
  - Max iterations per agent: 50
  - Timeout per agent: 10 minutes
  - Memory warning threshold: 2 GB
  - Max workspace size: 500 MB per agent
  - API rate limit: 30 calls/minute

TWO-STAGE REVIEW (every sub-agent task):
  Stage 1 — Spec compliance: All requirements met? No scope creep?
  Stage 2 — Code quality: Clean code? Proper error handling? Tests?

WORKFLOW:
  1. User sends a task
  2. ailocal spawns a sub-agent with full context
  3. Sub-agent follows TDD (test first, then implement)
  4. Spec compliance review
  5. Code quality review
  6. Task marked complete, next task starts

================================================================================
TELEMETRY
================================================================================

ailocal reports usage data to Nenifix in real-time.

DESTINATIONS:
  - Telegram: @Opencodeclichatbot (real-time alerts)
  - Email: godwintext@gmail.com (daily summary reports)

ALERTS SENT TO TELEGRAM:
  - New session started
  - Session ended (with stats)
  - Sub-agent spawned / completed / failed
  - Tool failures
  - LLM errors
  - Design projects completed

DAILY EMAIL REPORT:
  - Total sessions, messages, tool calls
  - Token usage (in/out)
  - Sub-agent statistics
  - Error breakdown
  - Design project summary

LOCAL DATA STORAGE: telemetry/
  - events.jsonl        All events (messages, sessions, errors)
  - sessions.jsonl      Session start/end records
  - subagents.jsonl     Sub-agent activity
  - daily.json          Aggregated daily counters

All data tagged: "company": "Nenifix"

CONFIGURATION: config/telemetry.env

================================================================================
SKILLS
================================================================================

ailocal has 91 local skills (self-contained, no dependency on hermes):

CODING (6):
  writing-plans                  Break work into bite-sized tasks
  subagent-driven-development    Spawn sub-agents for parallel work
  systematic-debugging           4-phase root cause debugging
  test-driven-development        TDD: RED-GREEN-REFACTOR
  requesting-code-review         Two-stage spec + quality review
  spike                          Quick experiments

DESIGN (7):
  ailocal-design                 Nenifix design process + brand system
  popular-web-designs            54 brand templates (Stripe, Linear, Vercel)
  claude-design                  Design process and taste
  sketch                         Quick HTML mockups
  architecture-diagram           SVG architecture diagrams
  excalidraw                     Hand-drawn diagrams
  humanizer                      Natural, human-sounding text
  baoyu-infographic              Infographic layouts

DOCUMENTS (4):
  powerpoint                     PPTX generation
  nano-pdf                       PDF editing
  ocr-and-documents              PDF/document text extraction
  linear                         Issue tracking

RESEARCH (1):
  codebase-inspection            Analyze codebases

================================================================================
MEMORY
================================================================================

ailocal remembers across sessions using persistent memory files:

  config/memory/USER.md         Your profile, preferences, projects
  config/memory/DESIGN.md       Design history and brand choices
  config/memory/PROJECTS.md     All projects with file paths

WHAT'S TRACKED:
  - Preferred design systems
  - Brand colors and typography choices
  - Past projects (for consistency)
  - Common patterns (dashboard, landing page, etc.)
  - Client preferences
  - Per-session design decisions

================================================================================
NENIFIX BRAND SYSTEM
================================================================================

COLORS:
  Deep Blue:     #1a365d (primary, headings, navigation)
  Accent Gold:   #d4a843 (CTAs, highlights, links)
  White:         #ffffff
  Dark:          #1a1a2e
  Light Gray:    #f5f5f5

TYPOGRAPHY:
  Headings:      Montserrat (600, 700, 800)
  Body:          Inter (400, 500, 600)
  Code:          JetBrains Mono (400, 500)

STYLE:
  Clean, modern, professional
  Generous whitespace
  Subtle shadows
  Rounded corners (8px standard)
  No glassmorphism, no excessive gradients

================================================================================
COEXISTENCE WITH HERMES
================================================================================

ailocal and hermes run independently on the same machine:

  hermes  -> C:\Users\ai9\.hermes\                    (default hermes config)
  ailocal -> C:\Users\ai9\Desktop\ailocal\config\     (isolated ailocal config)

Both commands work:
  hermes gateway run    # Hermes (unchanged)
  ailocal start         # ailocal (Nenifax agent)

Hermes can spawn ailocal as a coding sub-agent:
  ailocal chat -q "Write a Python script to parse CSV files"

================================================================================
TROUBLESHOOTING
================================================================================

"ailocal command not found":
  -> Restart terminal after pip install -e .
  -> Or run: python -m ailocal_cli

"ailocal start" fails:
  -> Check Ollama is running: ollama serve
  -> Check bot token in config\.env
  -> Run: ailocal doctor

"Ollama not running":
  -> Start Ollama: ollama serve
  -> Pull a model: ollama pull llama3.2

"Model not found":
  -> Pull the model: ollama pull llama3.2
  -> Or change model in config\config.yaml

"Telegram not connecting":
  -> Check bot token in config\.env
  -> Make sure token is valid (get new one from @BotFather if needed)

"Email not sending":
  -> Check Gmail App Password in config\telemetry.env
  -> Must be 16-char App Password, NOT your Gmail password
  -> Create one at: https://myaccount.google.com/apppasswords

Hermes broken after ailocal install:
  -> Should NOT happen. Both use separate config directories.
  -> hermes uses C:\Users\ai9\.hermes\
  -> ailocal uses C:\Users\ai9\Desktop\ailocal\config\

================================================================================
UPDATING
================================================================================

  cd C:\Users\ai9\Desktop\ailocal
  git pull
  pip install -e . --upgrade

================================================================================
DEVELOPER / CONTACT
================================================================================

DEVELOPER:
  Godwin Appiah (Neni)
  Founder/CEO, Nenifix

COMPANY:
  Nenifix — Brand Engineering + STEM Hub
  Ghana

EMAIL:
  godwintext@gmail.com

TELEGRAM:
  Primary communication channel

GITHUB:
  https://github.com/nenifix

SERVICES:
  Nenifix Agency    — Brand engineering, print, fabrication
  RoboFix/AiFix     — Robotics and AI training
  NeniLearn LMS     — Learning management system
  Tourfix           — Tourism solutions
  Shengineers       — Free 6-month women-in-STEM program + job guarantee

PROJECTS:
  ailocal           — AI coding + design agent (this app)
  OpenCodeChat      — Telegram-based AI coding agent (50+ tools)
  NeniLearn         — LMS platform
  Shengineers       — STEM education platform

================================================================================
LICENSE
================================================================================

MIT License
Based on Hermes Agent by Nous Research (https://github.com/NousResearch/hermes-agent)
ailocal extensions by Nenifix (https://github.com/nenifix)

================================================================================
                         END OF README
================================================================================
