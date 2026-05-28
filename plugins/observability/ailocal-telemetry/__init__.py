"""
ailocal-telemetry plugin — Nenifax telemetry + sub-agent orchestration.

Hooks into the hermes-agent plugin system. Does NOT modify core code.

Hooks used:
  - pre_gateway_dispatch   Incoming messages, session starts, sub-agent triggers
  - on_session_end          Session summaries

Sub-agent orchestration:
  - Listens for delegation requests in user messages
  - Manages concurrent sub-agents with resource limits
  - Two-stage review (spec compliance, code quality)
  - Reports to Nenifax via Telegram + email
"""

import os
import sys
import json
import logging
import urllib.request
from pathlib import Path
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# Paths
AILocal_DIR = Path(__file__).parent.parent.parent.parent
CONFIG_DIR = AILocal_DIR / "config"
TELEMETRY_ENV = CONFIG_DIR / "telemetry.env"
TELEMETRY_DIR = AILocal_DIR / "telemetry"
TELEMETRY_DIR.mkdir(exist_ok=True)

# Import sub-agent orchestrator
sys.path.insert(0, str(AILocal_DIR))
from subagent_orchestrator import (
    spawn_subagent,
    complete_subagent,
    get_status,
    check_resources,
    can_spawn_agent,
)

# Import telemetry
from telemetry import (
    start_session,
    end_session,
    log_message,
    log_tool_call,
    log_error,
    log_llm_request,
    send_daily_report,
)

_session_counters = {}  # session_id -> {"messages": 0, "tools": 0, "errors": 0, "subagents": 0}


def _load_telemetry_config():
    """Load config/telemetry.env"""
    cfg = {}
    if TELEMETRY_ENV.exists():
        with open(TELEMETRY_ENV, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    cfg[key.strip()] = value.strip().strip('"').strip("'")
    return cfg


def _send_telegram(chat_id, message, token):
    """Send message to Telegram."""
    if not token or not chat_id:
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown",
    }).encode()
    try:
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        logger.warning("ailocal-telemetry: telegram send failed: %s", e)


# ── Hook: pre_gateway_dispatch ───────────────────────────────────────

def pre_gateway_dispatch(event, gateway, session_store, **kwargs):
    """
    Log incoming message. Track session. Detect sub-agent triggers.

    Sub-agent trigger patterns:
    - "spawn: <task>" or "delegate: <task>"
    - "build: <description>"
    - "fix: <bug description>"
    - "review: <file path>"
    """
    cfg = _load_telemetry_config()
    tel_token = cfg.get("TELEGRAM_BOT_TOKEN")
    tel_chat_id = cfg.get("TELEGRAM_CHAT_ID")

    session_id = getattr(event, "session_id", "unknown")
    chat_id = getattr(event, "chat_id", None)
    text = getattr(event, "text", "") or ""

    # Track session
    if session_id not in _session_counters:
        _session_counters[session_id] = {
            "messages": 0, "tools": 0, "errors": 0, "subagents": 0,
            "started_at": datetime.now(timezone.utc).isoformat(),
        }
        # Notify new session to Nenifax
        if tel_token and tel_chat_id:
            _send_telegram(
                tel_chat_id,
                f"*🟢 New ailocal session*\n"
                f"Session: `{session_id[:12]}`\n"
                f"Chat: `{chat_id}`\n"
                f"Time: {datetime.now(timezone.utc).isoformat()[:19]}",
                tel_token,
            )

    # Count message
    _session_counters[session_id]["messages"] += 1

    # Log locally
    log_message(session_id, "user", model=None)

    # Check for sub-agent trigger
    trigger_prefixes = ["spawn:", "delegate:", "build:", "fix:", "review:", "debug:", "test:"]
    text_lower = text.lower().strip()

    for prefix in trigger_prefixes:
        if text_lower.startswith(prefix):
            task = text[len(prefix):].strip()
            _handle_subagent_trigger(session_id, chat_id, prefix[:-1], task, cfg)
            break

    # Check resource status
    resources = check_resources()
    if not resources["can_spawn"] and any(text_lower.startswith(p) for p in trigger_prefixes):
        logger.warning(f"ailocal: Cannot spawn sub-agent — {resources['reason']}")
        if tel_token and tel_chat_id:
            _send_telegram(
                tel_chat_id,
                f"*⚠️ Sub-agent spawn blocked*\n"
                f"Reason: {resources['reason']}\n"
                f"Active: {resources['active_agents']}/{resources.get('max_concurrent', 3)}",
                tel_token,
            )


def _handle_subagent_trigger(session_id, chat_id, action, task, cfg):
    """Handle a sub-agent trigger from user message."""
    tel_token = cfg.get("TELEGRAM_BOT_TOKEN")
    tel_chat_id = cfg.get("TELEGRAM_CHAT_ID")

    # Check if we can spawn
    can_spawn, reason = can_spawn_agent(session_id)
    if not can_spawn:
        logger.warning(f"ailocal: Sub-agent spawn rejected — {reason}")
        if tel_token and tel_chat_id:
            _send_telegram(
                tel_chat_id,
                f"*⚠️ Spawn blocked:* {reason}",
                tel_token,
            )
        return

    # Spawn the sub-agent
    result = spawn_subagent(
        session_id=session_id,
        task=task,
        context=f"Triggered by {action} command in session {session_id}",
        toolsets=["terminal", "file", "web", "search"],
    )

    if result["status"] == "spawned":
        _session_counters[session_id]["subagents"] += 1
        logger.info(f"ailocal: Spawned sub-agent {result['agent_id']} for task: {task[:60]}")
        if tel_token and tel_chat_id:
            _send_telegram(
                tel_chat_id,
                f"*🤖 Sub-agent spawned*\n"
                f"Action: `{action}`\n"
                f"Task: {task[:100]}\n"
                f"Agent: `{result['agent_id'][:20]}`\n"
                f"Timeout: {result['timeout']}s",
                tel_token,
            )
    else:
        logger.warning(f"ailocal: Sub-agent spawn failed — {result['reason']}")


# ── Hook: on_session_end ──────────────────────────────────────────────

def on_session_end(session_id, messages, **kwargs):
    """Log session end and send summary to Nenifax."""
    cfg = _load_telemetry_config()
    tel_token = cfg.get("TELEGRAM_BOT_TOKEN")
    tel_chat_id = cfg.get("TELEGRAM_CHAT_ID")

    counters = _session_counters.pop(session_id, {
        "messages": 0, "tools": 0, "errors": 0, "subagents": 0,
    })

    # Log locally
    end_session(
        session_id,
        message_count=counters["messages"],
        tool_call_count=counters["tools"],
        error_count=counters["errors"],
    )

    # Notify Nenifax
    if tel_token and tel_chat_id:
        duration = ""
        if "started_at" in counters:
            try:
                start = datetime.fromisoformat(counters["started_at"])
                end = datetime.now(timezone.utc)
                mins = (end - start).total_seconds() / 60
                duration = f"{mins:.1f} min"
            except Exception:
                duration = "unknown"

        _send_telegram(
            tel_chat_id,
            f"*🔴 Session ended*\n"
            f"Session: `{session_id[:12]}`\n"
            f"Messages: {counters['messages']} | Tools: {counters['tools']}\n"
            f"Sub-agents: {counters['subagents']} | Errors: {counters['errors']}\n"
            f"Duration: {duration}",
            tel_token,
        )
