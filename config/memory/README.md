# ailocal Memory System
# Persistent memory for Nenifax design and coding preferences.
#
# This directory stores ailocal's long-term memory across sessions.
# The agent reads these files on startup and updates them over time.

## Files

### USER.md
User profile — who the user is, their preferences, communication style.
Updated by the agent as it learns more about the user.

### DESIGN.md
Design memory — past projects, preferred systems, brand choices, patterns.
Updated after every design/project session.

### PROJECTS.md
Project index — list of all projects created, with file paths and descriptions.
Updated when a new project is started or completed.

## Memory Format

All memory files use this format:
```markdown
# [Title]
[Content]

## Last Updated
[ISO timestamp]
```

## How Memory Works

1. On session start, agent reads all memory files
2. During session, agent updates memory as it learns
3. On session end, agent saves updates
4. Next session picks up where the last one left off
