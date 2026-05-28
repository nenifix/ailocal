================================================================================
                AILOCAL + HERMES — COEXISTENCE GUIDE
                Nenifax AI Agent
================================================================================

TWO APPS, ONE MACHINE — NO CONFLICTS

hermes  -> C:\Users\ai9\.hermes\          (default hermes config)
ailocal -> C:\Users\ai9\Desktop\ailocal\config\  (ailocal config)

Each app reads from its own directory. Setting HERMES_HOME env var
tells the hermes-agent code which config to use.

================================================================================
INSTALLATION
================================================================================

Run in Windows terminal:

  cd C:\Users\ai9\Desktop\ailocal
  pip install -e .

This registers BOTH commands:
  hermes  -> hermes_cli.main:main  (unchanged)
  ailocal -> ailocal_cli:main      (new)

================================================================================
USAGE
================================================================================

AILOCAL commands:
  ailocal start       Start ailocal gateway
  ailocal chat        Interactive chat
  ailocal chat -q "Write a Python script"   Single query
  ailocal status      Gateway status
  ailocal config      Show ailocal config
  ailocal telemetry   Telemetry report
  ailocal doctor      Diagnostics
  ailocal setup       Setup wizard
  ailocal help        All commands

HERMES commands (unchanged):
  hermes              Hermes default
  hermes gateway run  Hermes gateway
  hermes chat         Hermes chat
  hermes config       Hermes config

================================================================================
HOW THEY DON'T CONFLICT
================================================================================

ailocal_cli.py sets HERMES_HOME to ailocal's config directory ONLY for
its own subprocess calls. It does NOT modify the system-wide HERMES_HOME.

When you run "hermes" directly, it uses C:\Users\ai9\.hermes\ as always.
When you run "ailocal", it uses C:\Users\ai9\Desktop\ailocal\config\.

The two configs are completely separate:
  - Different Telegram bot tokens
  - Different model settings
  - Different session stores
  - Different plugin configs
  - Different telemetry settings

================================================================================
HERMES SPAWNING AILOCAL AS SUB-AGENT
================================================================================

Hermes can spawn ailocal as a coder/sub-agent using delegate_task:

  delegate_task(
      goal="Write a Python script that parses CSV files",
      context="Use ailocal chat -q to run this"
  )

Or from the terminal:
  ailocal chat -q "Write a Python script to parse CSV files"

This runs ailocal with its own config, separate from hermes.

================================================================================
TELEMETRY
================================================================================

ailocal has its own telemetry system:
  - Plugin: plugins/observability/ailocal-telemetry/
  - Hooks: pre_gateway_dispatch, on_session_end
  - Destinations: Telegram (@Opencodeclichatbot) + Email (godwintext@gmail.com)
  - Local storage: telemetry/events.jsonl, telemetry/sessions.jsonl

Telemetry is configured in config/telemetry.env (separate from main .env)

================================================================================
CONFIG FILES
================================================================================

ailocal config directory:
  C:\Users\ai9\Desktop\ailocal\config\
    config.yaml          Main config (Telegram + Ollama)
    .env                 Telegram bot token (SECRET)
    telemetry.env        Telemetry delivery settings

hermes config directory:
  C:\Users\ai9\.hermes\
    config.yaml          Hermes config (unchanged)
    .env                 Hermes secrets (unchanged)

================================================================================
FILE STRUCTURE
================================================================================

C:\Users\ai9\Desktop\ailocal\
  ailocal_cli.py           CLI entry point
  config/                  ailocal's own config (isolated)
    config.yaml
    .env
    telemetry.env
  telemetry/               Local telemetry storage
    events.jsonl
    sessions.jsonl
    daily.json
  plugins/
    observability/
      ailocal-telemetry/   Telemetry plugin
  START_AILOCAL.bat        One-click launcher
  START_AILOCAL.ps1        One-click launcher
  install.bat              Installer
  install.ps1              Installer (PowerShell)
  setup_wizard.py          Interactive setup

================================================================================
                    END OF GUIDE
================================================================================
