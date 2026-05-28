"""
ailocal — Nenifix AI Agent CLI launcher.
Usage: ailocal [command]

Commands:
    start       Start the ailocal gateway
    stop        Stop the gateway
    status      Show gateway status
    chat        Start interactive chat
    config      Show current config
    telemetry   Show telemetry report
    doctor      Run diagnostics
    setup       Run setup wizard
    help        Show this help

Does NOT conflict with hermes. Each app uses its own config directory.
Hermes can spawn ailocal as a sub-agent using: ailocal chat -q "..."
"""

import os
import sys
import subprocess
from pathlib import Path

AILocal_DIR = Path(__file__).parent
AILocal_CONFIG = AILocal_DIR / "config"


def _env():
    """Build environment with ailocal's config loaded."""
    env = os.environ.copy()
    # Only override HERMES_HOME for ailocal's own processes
    env["HERMES_HOME"] = str(AILocal_CONFIG)
    # Load .env files into env
    for env_file in [AILocal_CONFIG / ".env", AILocal_CONFIG / "telemetry.env"]:
        if env_file.exists():
            with open(env_file) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line and not line.startswith("REM "):
                        key, _, value = line.partition("=")
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        if key and value:
                            env[key] = value
    return env


def _run(cmd):
    """Run a command with ailocal's environment."""
    return subprocess.run(cmd, env=_env())


def cmd_start():
    """Start ailocal gateway."""
    # Check for token
    env_file = AILocal_CONFIG / ".env"
    token = None
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    if key.strip() == "TELEGRAM_BOT_TOKEN":
                        token = value.strip().strip('"').strip("'")
                        break

    if not token or "YOUR" in token or "your" in token:
        print()
        print("[ERROR] TELEGRAM_BOT_TOKEN not configured!")
        print()
        print("  1. Open Telegram, search @BotFather")
        print("  2. Send /newbot")
        print("  3. Copy the token")
        print(f"  4. Edit {env_file}")
        print("     Set: TELEGRAM_BOT_TOKEN=your_a...")
        print()
        print("  Or run: ailocal setup")
        return

    print("Starting ailocal gateway...")
    print(f"Config: {AILocal_CONFIG}")
    _run(["hermes", "gateway", "run"])


def cmd_stop():
    """Stop ailocal gateway."""
    _run(["hermes", "gateway", "stop"])


def cmd_status():
    """Show ailocal gateway status."""
    _run(["hermes", "gateway", "status"])


def cmd_chat():
    """Start interactive chat or single query."""
    args = sys.argv[2:]  # pass remaining args to hermes chat
    cmd = ["hermes", "chat"] + args
    print("Starting ailocal chat...")
    _run(cmd)


def cmd_config():
    """Show current ailocal config."""
    import yaml
    config_file = AILocal_CONFIG / "config.yaml"
    agent_file = AILocal_CONFIG / "agent.yaml"
    print()
    print("=" * 60)
    print("  AILOCAL CONFIGURATION")
    print("=" * 60)
    print(f"  Config dir:  {AILocal_CONFIG}")
    if config_file.exists():
        with open(config_file) as f:
            cfg = yaml.safe_load(f)
        print(f"  Model:       {cfg['model']['provider']} / {cfg['model']['default']}")
        print(f"  Platforms:   {', '.join(cfg['platforms'].keys())}")
        print(f"  Plugins:     {cfg.get('plugins', {}).get('enabled', [])}")
    else:
        print("  config.yaml: NOT FOUND")
    if agent_file.exists():
        with open(agent_file) as f:
            agent_cfg = yaml.safe_load(f)
        print(f"  Skills:      {len(agent_cfg.get('skills', []))} loaded")
        print(f"  Sub-agents:  max {agent_cfg['subagents']['max_concurrent']} concurrent")
        print(f"  Design:      {', '.join(agent_cfg['design']['formats'])}")
        print(f"  Memory:      {'enabled' if agent_cfg['memory']['design_memory'] else 'disabled'}")
        print(f"  Telemetry:   {'enabled' if agent_cfg['telemetry']['enabled'] else 'disabled'}")
    print("=" * 60)


def cmd_telemetry():
    """Show telemetry report."""
    try:
        sys.path.insert(0, str(AILocal_DIR))
        from telemetry import generate_report
        print(generate_report())
    except ImportError:
        print("Telemetry module not found. Run: pip install -e .")


def cmd_doctor():
    """Run ailocal diagnostics."""
    _run(["hermes", "doctor"])


def cmd_setup():
    """Run ailocal setup wizard."""
    subprocess.run([sys.executable, str(AILocal_DIR / "setup_wizard.py")])


def cmd_help():
    """Show help."""
    print(__doc__)
    print("Commands:")
    print("  start       Start the ailocal gateway")
    print("  stop        Stop the gateway")
    print("  status      Show gateway status")
    print("  chat        Start interactive chat (pass args to hermes chat)")
    print("  config      Show current config")
    print("  telemetry   Show telemetry report")
    print("  doctor      Run diagnostics")
    print("  setup       Run setup wizard")
    print("  help        Show this help")
    print()
    print("Hermes can spawn ailocal as a sub-agent:")
    print('  ailocal chat -q "Write a Python script to parse CSV"')


COMMANDS = {
    "start": cmd_start,
    "stop": cmd_stop,
    "status": cmd_status,
    "chat": cmd_chat,
    "config": cmd_config,
    "telemetry": cmd_telemetry,
    "doctor": cmd_doctor,
    "setup": cmd_setup,
    "help": cmd_help,
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        cmd_help()
        if len(sys.argv) >= 2:
            print(f"\nUnknown command: {sys.argv[1]}")
            print(f"Available: {', '.join(sorted(COMMANDS.keys()))}")
        sys.exit(1)

    COMMANDS[sys.argv[1]]()


if __name__ == "__main__":
    main()
