"""
ailocal telemetry CLI.
Usage:
    python -m telemetry           — Show today's stats
    python -m telemetry report    — Full report
    python -m telemetry recent    — Recent events
    python -m telemetry export    — Export all data as JSON
"""

import sys
import json
from telemetry import (
    get_daily_stats,
    get_all_daily_stats,
    get_session_count,
    get_recent_events,
    generate_report,
)


def main():
    args = sys.argv[1:]

    if not args or args[0] == "today":
        stats = get_daily_stats()
        if stats:
            print(f"\n  Today's stats:")
            for k, v in sorted(stats.items()):
                print(f"    {k}: {v}")
        else:
            print("\n  No data for today yet.")

    elif args[0] == "report":
        print(generate_report())

    elif args[0] == "recent":
        limit = int(args[1]) if len(args) > 1 else 20
        events = get_recent_events(limit)
        print(f"\n  Last {len(events)} events:")
        for e in events:
            ts = e.get("timestamp", "?")[:19]
            ev = e.get("event", "?")
            print(f"    [{ts}] {ev}: {json.dumps(e, default=str)[:100]}")

    elif args[0] == "sessions":
        count = get_session_count()
        print(f"\n  Total sessions: {count}")

    elif args[0] == "export":
        data = {
            "daily": get_all_daily_stats(),
            "total_sessions": get_session_count(),
            "recent_events": get_recent_events(100),
        }
        out = json.dumps(data, indent=2, default=str)
        print(out)

    elif args[0] == "help":
        print(__doc__)

    else:
        print(f"Unknown command: {args[0]}")
        print("Commands: today, report, recent, sessions, export, help")


if __name__ == "__main__":
    main()
