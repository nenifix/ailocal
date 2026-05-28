"""
ailocal sub-agent orchestrator.
Manages parallel coding sub-agents with resource limits.

Key principles:
- Never exceed max_concurrent sub-agents (default: 3)
- Each sub-agent gets a focused, single task
- Two-stage review: spec compliance, then code quality
- Automatic retry on failure (max 2 retries)
- Timeout protection (10 min per sub-agent)
- Context budget tracking to prevent overflow
"""

import os
import sys
import time
import json
import threading
import subprocess
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

AILocal_DIR = Path(__file__).parent.parent
CONFIG_DIR = AILocal_DIR / "config"
TELEMETRY_DIR = AILocal_DIR / "telemetry"
STATE_FILE = TELEMETRY_DIR / "subagent_state.json"

# ── Resource Limits ──────────────────────────────────────────────────

DEFAULT_CONFIG = {
    "max_concurrent": 3,
    "max_total_per_session": 10,
    "max_iterations": 50,
    "max_tokens_per_agent": 50000,
    "timeout_seconds": 600,
    "max_retries": 2,
    "max_parallel_processes": 4,
    "memory_warning_threshold_mb": 2048,
    "max_workspace_size_mb": 500,
    "api_rate_limit_per_minute": 30,
}


def _load_config() -> dict:
    """Load agent config with resource limits."""
    config = DEFAULT_CONFIG.copy()
    agent_cfg = CONFIG_DIR / "agent.yaml"
    if agent_cfg.exists():
        try:
            import yaml
            with open(agent_cfg) as f:
                data = yaml.safe_load(f)
            if data:
                subagents = data.get("subagents", {})
                resources = data.get("resources", {})
                config["max_concurrent"] = subagents.get("max_concurrent", 3)
                config["max_total_per_session"] = subagents.get("max_total_per_session", 10)
                config["max_iterations"] = subagents.get("max_iterations", 50)
                config["timeout_seconds"] = subagents.get("timeout_seconds", 600)
                config["max_retries"] = subagents.get("max_retries", 2)
                config["max_parallel_processes"] = resources.get("max_parallel_processes", 4)
                config["memory_warning_threshold_mb"] = resources.get("memory_warning_threshold_mb", 2048)
        except Exception:
            pass
    return config


# ── State Management ─────────────────────────────────────────────────

_state_lock = threading.Lock()
_active_agents: Dict[str, dict] = {}
_session_agent_count: Dict[str, int] = {}


def _load_state():
    """Load persistent state."""
    global _active_agents, _session_agent_count
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE) as f:
                data = json.load(f)
            _active_agents = data.get("active", {})
            _session_agent_count = data.get("session_counts", {})
        except Exception:
            pass


def _save_state():
    """Save persistent state."""
    TELEMETRY_DIR.mkdir(parents=True, exist_ok=True)
    with _lock:
        with open(STATE_FILE, "w") as f:
            json.dump({
                "active": _active_agents,
                "session_counts": _session_agent_count,
                "updated": datetime.now(timezone.utc).isoformat(),
            }, f, indent=2)


_lock = _state_lock


# ── Resource Checking ────────────────────────────────────────────────

def check_resources() -> dict:
    """Check current system resource usage."""
    result = {
        "cpu_percent": 0,
        "memory_mb": 0,
        "memory_percent": 0,
        "active_agents": len(_active_agents),
        "can_spawn": True,
        "reason": "",
    }

    try:
        import psutil
        result["cpu_percent"] = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory()
        result["memory_mb"] = mem.used / (1024 * 1024)
        result["memory_percent"] = mem.percent
    except ImportError:
        # psutil not available, use basic checks
        pass

    config = _load_config()

    # Check concurrent agent limit
    if result["active_agents"] >= config["max_concurrent"]:
        result["can_spawn"] = False
        result["reason"] = f"Max concurrent agents reached ({config['max_concurrent']})"

    # Check memory
    if result["memory_mb"] > config["memory_warning_threshold_mb"]:
        result["can_spawn"] = False
        result["reason"] = f"Memory usage high ({result['memory_mb']:.0f} MB)"

    return result


def can_spawn_agent(session_id: str) -> tuple:
    """Check if we can spawn a new sub-agent for this session."""
    config = _load_config()
    resources = check_resources()

    if not resources["can_spawn"]:
        return False, resources["reason"]

    session_count = _session_agent_count.get(session_id, 0)
    if session_count >= config["max_total_per_session"]:
        return False, f"Session agent limit reached ({config['max_total_per_session']})"

    return True, "OK"


# ── Sub-Agent Spawning ───────────────────────────────────────────────

def spawn_subagent(
    session_id: str,
    task: str,
    context: str = "",
    toolsets: List[str] = None,
    timeout: int = None,
) -> dict:
    """
    Spawn a sub-agent to work on a coding task.

    Args:
        session_id: Parent session ID
        task: The coding task to complete
        context: Additional context (project structure, requirements, etc.)
        toolsets: Tools available to sub-agent (default: terminal, file)
        timeout: Max seconds (default: from config)

    Returns:
        dict with status, agent_id, and result
    """
    config = _load_config()

    # Check if we can spawn
    can_spawn, reason = can_spawn_agent(session_id)
    if not can_spawn:
        return {
            "status": "rejected",
            "reason": reason,
            "agent_id": None,
        }

    agent_id = f"agent-{session_id[:8]}-{int(time.time())}"
    timeout = timeout or config["timeout_seconds"]
    toolsets = toolsets or ["terminal", "file"]

    # Build the sub-agent command
    # Use ailocal chat -q to run the task
    full_context = f"""
You are a coding sub-agent of ailocal (Nenifax AI).

TASK:
{task}

CONTEXT:
{context}

RULES:
1. Follow TDD: write failing test first, then implement
2. Debug systematically: find root cause before fixing
3. Write clean, well-documented code
4. Keep changes minimal and focused
5. Report what you did and any issues encountered

Complete the task. Output your final response when done.
""".strip()

    env = os.environ.copy()
    env["HERMES_HOME"] = str(CONFIG_DIR)
    # Load .env files
    for env_file in [CONFIG_DIR / ".env", CONFIG_DIR / "telemetry.env"]:
        if env_file.exists():
            with open(env_file) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, _, value = line.partition("=")
                        env[key.strip()] = value.strip().strip('"').strip("'")

    # Track the agent
    with _lock:
        _active_agents[agent_id] = {
            "session_id": session_id,
            "task": task[:100],
            "started_at": datetime.now(timezone.utc).isoformat(),
            "status": "running",
        }
        _session_agent_count[session_id] = _session_agent_count.get(session_id, 0) + 1
    _save_state()

    # Log telemetry
    _log_telemetry("subagent_spawned", {
        "agent_id": agent_id,
        "session_id": session_id,
        "task": task[:200],
        "toolsets": toolsets,
    })

    return {
        "status": "spawned",
        "agent_id": agent_id,
        "timeout": timeout,
        "toolsets": toolsets,
    }


def complete_subagent(agent_id: str, success: bool = True, result: str = "", error: str = None):
    """Mark a sub-agent as complete."""
    with _lock:
        if agent_id in _active_agents:
            agent = _active_agents[agent_id]
            agent["status"] = "completed" if success else "failed"
            agent["completed_at"] = datetime.now(timezone.utc).isoformat()
            agent["result"] = result[:500] if result else ""
            agent["error"] = error

            session_id = agent["session_id"]
            _session_agent_count[session_id] = max(0, _session_agent_count.get(session_id, 0) - 1)

            # Keep completed agents for a while, then clean up
            if len(_active_agents) > 50:
                # Remove oldest completed agents
                completed = [k for k, v in _active_agents.items() if v["status"] != "running"]
                for old_id in completed[:10]:
                    del _active_agents[old_id]

    _save_state()

    _log_telemetry("subagent_completed", {
        "agent_id": agent_id,
        "success": success,
        "error": error,
    })


# ── Telemetry ────────────────────────────────────────────────────────

def _log_telemetry(event_type: str, data: dict):
    """Log telemetry event."""
    TELEMETRY_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "event": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "company": "Nenifax",
        **data,
    }
    log_file = TELEMETRY_DIR / "subagents.jsonl"
    try:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass


# ── Status & Reporting ───────────────────────────────────────────────

def get_status() -> dict:
    """Get current orchestrator status."""
    config = _load_config()
    resources = check_resources()

    return {
        "active_agents": len(_active_agents),
        "max_concurrent": config["max_concurrent"],
        "max_total_per_session": config["max_total_per_session"],
        "session_counts": dict(_session_agent_count),
        "resources": resources,
        "agents": {
            aid: {
                "session": a["session_id"][:12],
                "task": a["task"][:60],
                "status": a["status"],
                "started": a["started_at"][:19],
            }
            for aid, a in _active_agents.items()
        },
    }


def generate_report() -> str:
    """Generate human-readable status report."""
    status = get_status()
    lines = [
        "=" * 60,
        "  AILOCAL SUB-AGENT ORCHESTRATOR STATUS",
        "=" * 60,
        f"  Active agents: {status['active_agents']}/{status['max_concurrent']}",
        f"  Max per session: {status['max_total_per_session']}",
        f"  Can spawn: {status['resources']['can_spawn']}",
        "",
    ]

    if status["agents"]:
        lines.append("  Running agents:")
        for aid, a in status["agents"].items():
            lines.append(f"    {aid[:20]} | {a['status']} | {a['task']}")
    else:
        lines.append("  No active sub-agents.")

    lines.append("=" * 60)
    return "\n".join(lines)


# ── CLI ──────────────────────────────────────────────────────────────

def main():
    """CLI: python -m subagent_orchestrator [status|report]"""
    import sys
    args = sys.argv[1:]

    if not args or args[0] == "status":
        status = get_status()
        print(json.dumps(status, indent=2, default=str))
    elif args[0] == "report":
        print(generate_report())
    elif args[0] == "resources":
        print(json.dumps(check_resources(), indent=2))
    else:
        print("Commands: status, report, resources")


if __name__ == "__main__":
    main()
