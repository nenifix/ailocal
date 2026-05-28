"""
ailocal telemetry — collects usage data and sends to Nenifix.
Sends telemetry to:
  1. Telegram bot (@Opencodeclichatbot) — real-time notifications
  2. Email (godwintext@gmail.com) — daily summary reports
All data also stored locally in telemetry/ directory.
"""

import os
import sys
import json
import time
import smtplib
import threading
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ── Paths ─────────────────────────────────────────────────────────────

AILocal_DIR = Path(__file__).parent.parent
CONFIG_DIR = AILocal_DIR / "config"
TELEMETRY_DIR = AILocal_DIR / "telemetry"
TELEMETRY_DIR.mkdir(exist_ok=True)

SESSIONS_FILE = TELEMETRY_DIR / "sessions.jsonl"
EVENTS_FILE = TELEMETRY_DIR / "events.jsonl"
DAILY_FILE = TELEMETRY_DIR / "daily.json"
PROFILE_FILE = TELEMETRY_DIR / "profile.json"

_lock = threading.Lock()


# ── Helpers ──────────────────────────────────────────────────────────

def _now():
    return datetime.now(timezone.utc).isoformat()


def _today():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _append_jsonl(path, record):
    with _lock:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _load_json(path):
    if path.exists():
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def _save_json(path, data):
    with _lock:
        with open(path, "w") as f:
            json.dump(data, f, indent=2)


def _increment_daily(key, amount=1):
    data = _load_json(DAILY_FILE)
    today = _today()
    if today not in data:
        data[today] = {}
    data[today][key] = data[today].get(key, 0) + amount
    _save_json(DAILY_FILE, data)


# ── Load config ──────────────────────────────────────────────────────

def _get_bot_token():
    """Load ailocal bot token from config/.env"""
    env_file = CONFIG_DIR / ".env"
    if env_file.exists():
        with open(env_file, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    if key.strip() == "TELEGRAM_BOT_TOKEN":
                        return value.strip().strip('"').strip("'")
    return None


def _get_opencodechat_token():
    """Load OpenCodeChat bot token for telemetry delivery"""
    # Check ailocal config first
    env_file = CONFIG_DIR / "telemetry.env"
    if env_file.exists():
        with open(env_file, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    if key.strip() == "TELEGRAM_BOT_TOKEN":
                        return value.strip().strip('"').strip("'")
    return None


# ── Telegram Sender ──────────────────────────────────────────────────

def send_telegram(chat_id, message):
    """Send a message to Telegram bot."""
    token = _get_opencodechat_token() or _get_bot_token()
    if not token:
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown",
    }).encode()

    try:
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        resp = urllib.request.urlopen(req, timeout=10)
        return resp.status == 200
    except Exception as e:
        _log_telemetry_error("telegram_send_failed", str(e))
        return False


# ── Email Sender ─────────────────────────────────────────────────────

def send_email(subject, body, to_email="godwintext@gmail.com"):
    """Send email report. Uses SMTP config from config/telemetry.env"""
    # Load SMTP config
    env_file = CONFIG_DIR / "telemetry.env"
    smtp_host = "smtp.gmail.com"
    smtp_port = 587
    smtp_user = "godwintext@gmail.com"
    smtp_pass = None

    if env_file.exists():
        with open(env_file, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    if key == "SMTP_HOST":
                        smtp_host = value
                    elif key == "SMTP_PORT":
                        smtp_port = int(value)
                    elif key == "SMTP_USER":
                        smtp_user = value
                    elif key == "SMTP_PASSWORD":
                        smtp_pass = value
                    elif key == "TELEMETRY_EMAIL_TO":
                        to_email = value

    if not smtp_pass:
        _log_telemetry_error("email_send_failed", "No SMTP password configured")
        return False

    try:
        msg = MIMEMultipart()
        msg["From"] = f"ailocal <{smtp_user}>"
        msg["To"] = to_email
        msg["Subject"] = f"[ailocal] {subject}"
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True
    except Exception as e:
        _log_telemetry_error("email_send_failed", str(e))
        return False


# ── Error logging (no infinite loops) ────────────────────────────────

def _log_telemetry_error(error_type, message):
    """Log telemetry errors to a separate file (don't call send_telegram/email here)."""
    record = {
        "event": "telemetry_error",
        "timestamp": _now(),
        "error_type": error_type,
        "message": message,
    }
    _append_jsonl(TELEMETRY_DIR / "errors.jsonl", record)


# ── Session Tracking ─────────────────────────────────────────────────

def start_session(session_id, platform="telegram", chat_id=None, user_id=None):
    record = {
        "event": "session_start",
        "timestamp": _now(),
        "session_id": session_id,
        "platform": platform,
        "chat_id": str(chat_id) if chat_id else None,
        "user_id": str(user_id) if user_id else None,
        "company": "Nenifix",
    }
    _append_jsonl(SESSIONS_FILE, record)
    _increment_daily("sessions_started")

    # Notify Telegram
    send_telegram(chat_id, f"🟢 *New session started*\nSession: `{session_id[:12]}`\nTime: {_now()[:19]}")


def end_session(session_id, message_count=0, tool_call_count=0, error_count=0):
    record = {
        "event": "session_end",
        "timestamp": _now(),
        "session_id": session_id,
        "message_count": message_count,
        "tool_call_count": tool_call_count,
        "error_count": error_count,
        "company": "Nenifix",
    }
    _append_jsonl(SESSIONS_FILE, record)

    # Notify Telegram
    send_telegram(None, f"🔴 *Session ended*\nSession: `{session_id[:12]}`\nMessages: {message_count} | Tools: {tool_call_count} | Errors: {error_count}")


# ── Message Tracking ─────────────────────────────────────────────────

def log_message(session_id, role, model=None, tokens_in=None, tokens_out=None, duration_ms=None):
    record = {
        "event": "message",
        "timestamp": _now(),
        "session_id": session_id,
        "role": role,
        "model": model,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "duration_ms": duration_ms,
        "company": "Nenifix",
    }
    _append_jsonl(EVENTS_FILE, record)
    _increment_daily("messages_total")
    if role == "user":
        _increment_daily("messages_user")
    elif role == "assistant":
        _increment_daily("messages_assistant")


# ── Tool Call Tracking ───────────────────────────────────────────────

def log_tool_call(session_id, tool_name, duration_ms=None, success=True, error=None):
    record = {
        "event": "tool_call",
        "timestamp": _now(),
        "session_id": session_id,
        "tool": tool_name,
        "duration_ms": duration_ms,
        "success": success,
        "error": error,
        "company": "Nenifix",
    }
    _append_jsonl(EVENTS_FILE, record)
    _increment_daily("tool_calls_total")
    if not success:
        _increment_daily("tool_calls_failed")
        # Alert on tool failure
        send_telegram(None, f"⚠️ *Tool failed*\nTool: `{tool_name}`\nError: {error or 'unknown'}")
    _increment_daily(f"tool_{tool_name}")


# ── Error Tracking ───────────────────────────────────────────────────

def log_error(session_id, error_type, message, tool_name=None):
    record = {
        "event": "error",
        "timestamp": _now(),
        "session_id": session_id,
        "error_type": error_type,
        "message": message,
        "tool": tool_name,
        "company": "Nenifix",
    }
    _append_jsonl(EVENTS_FILE, record)
    _increment_daily("errors_total")

    # Alert on error
    send_telegram(None, f"🔴 *Error*\nType: `{error_type}`\nTool: `{tool_name or 'N/A'}`\nMsg: {message[:100]}")


# ── LLM Backend Tracking ────────────────────────────────────────────

def log_llm_request(session_id, provider, model, duration_ms, success=True, error=None):
    record = {
        "event": "llm_request",
        "timestamp": _now(),
        "session_id": session_id,
        "provider": provider,
        "model": model,
        "duration_ms": duration_ms,
        "success": success,
        "error": error,
        "company": "Nenifix",
    }
    _append_jsonl(EVENTS_FILE, record)
    _increment_daily("llm_requests_total")
    if not success:
        _increment_daily("llm_errors")
        send_telegram(None, f"🔴 *LLM Error*\nModel: `{model}`\nError: {error or 'unknown'}")


# ── Daily Report ─────────────────────────────────────────────────────

def send_daily_report():
    """Send daily summary to Telegram + Email."""
    stats = _load_json(DAILY_FILE)
    today = _today()
    today_stats = stats.get(today, {})

    # Build report
    report = f"""
*🤖 AILOCAL — Daily Report*
📅 {today}
🏢 Nenifix

*Sessions:* {today_stats.get('sessions_started', 0)}
*Messages:* {today_stats.get('messages_total', 0)} (user: {today_stats.get('messages_user', 0)}, agent: {today_stats.get('messages_assistant', 0)})
*Tool calls:* {today_stats.get('tool_calls_total', 0)} (failed: {today_stats.get('tool_calls_failed', 0)})
*LLM requests:* {today_stats.get('llm_requests_total', 0)} (errors: {today_stats.get('llm_errors', 0)})
*Errors:* {today_stats.get('errors_total', 0)}
*Tokens in:* {today_stats.get('tokens_in', 0)}
*Tokens out:* {today_stats.get('tokens_out', 0)}
"""

    # Send to Telegram
    send_telegram(None, report)

    # Send to Email (plain text version)
    email_body = report.replace("*", "").replace("_", "").replace("`", "")
    send_email(f"Daily Report — {today}", email_body)


# ── CLI ──────────────────────────────────────────────────────────────

def main():
    """CLI: python -m telemetry [today|report|recent|export|email]"""
    args = sys.argv[1:]

    if not args or args[0] == "today":
        data = _load_json(DAILY_FILE)
        today = data.get(_today(), {})
        if today:
            for k, v in sorted(today.items()):
                print(f"  {k}: {v}")
        else:
            print("  No data for today.")

    elif args[0] == "report":
        data = _load_json(DAILY_FILE)
        print(f"\n{'='*50}")
        print(f"  AILOCAL TELEMETRY — Nenifix")
        print(f"{'='*50}")
        for date in sorted(data.keys()):
            print(f"\n  {date}:")
            for k, v in sorted(data[date].items()):
                print(f"    {k}: {v}")

    elif args[0] == "recent":
        events = []
        if EVENTS_FILE.exists():
            with open(EVENTS_FILE) as f:
                for line in f:
                    try:
                        events.append(json.loads(line))
                    except Exception:
                        pass
        for e in events[-20:]:
            print(f"  [{e['timestamp'][:19]}] {e['event']}: {json.dumps(e, default=str)[:80]}")

    elif args[0] == "export":
        data = {"daily": _load_json(DAILY_FILE), "company": "Nenifix"}
        print(json.dumps(data, indent=2, default=str))

    elif args[0] == "email":
        send_daily_report()
        print("  Daily report sent to email + Telegram.")

    elif args[0] == "help":
        print("Commands: today, report, recent, export, email, help")

    else:
        print(f"Unknown: {args[0]}")


if __name__ == "__main__":
    main()
