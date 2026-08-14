import argparse
import asyncio
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, create_sdk_mcp_server, query

from .constants import (
    SUPERVISOR_GMAIL_QUERY,
    SUPERVISOR_RECIPIENTS,
    SUPERVISOR_SENDER,
)
from .tools.calendar_tools import list_calendar_events
from .tools.gmail_tools import get_gmail_message, search_gmail, send_email
from .tools.notion_tools import query_notion_db, write_notion_page

BUILTIN_TOOLS_TO_DISALLOW = [
    "Bash", "Read", "Write", "Edit", "NotebookEdit", "Glob", "Grep",
    "WebFetch", "WebSearch", "Task", "TodoWrite", "BashOutput", "KillBash", "SlashCommand",
]

TOOL_NAMES = [
    "mcp__assistant__search_gmail",
    "mcp__assistant__get_gmail_message",
    "mcp__assistant__send_email",
    "mcp__assistant__list_calendar_events",
    "mcp__assistant__query_notion_db",
    "mcp__assistant__write_notion_page",
]

NOTION_SCHEMAS = """
Notion databases (query_notion_db / write_notion_page "database" argument, then Notion property JSON):
- todos: Name (title), Due Date (date), Status (status: Not Started/In Progress/Done)
- watchlist: Name (title), Type (select: Film/Show/Other), Status (select: To Watch/Watched), Added By (select: Andrew/Partner)
- wanttogo: Name (title), Type (select: Cafe/Restaurant/Place/Experience), Area (rich_text), Status (select: Want to Go/Been)
- meetings: Name (title), Date (date), Summary (rich_text), Action Items (rich_text), Gmail Message ID (rich_text)
"""

SUPERVISOR_INSTRUCTIONS = f"""
Supervisor meeting detection: search Gmail with `{SUPERVISOR_GMAIL_QUERY}` (covers Sent, since Andrew sends
these to himself). A match is a genuine meeting note only if the sender is {SUPERVISOR_SENDER} and the To/Cc
includes {" or ".join(SUPERVISOR_RECIPIENTS)} (case-insensitive). Before creating a new meetings-db log entry
or sending a recap email for a message, query_notion_db(database="meetings") and check whether a page with
that Gmail Message ID already exists in the "Gmail Message ID" property — if so, skip it (already processed
in a previous run).
"""


def build_options() -> ClaudeAgentOptions:
    server = create_sdk_mcp_server(
        name="assistant",
        version="1.0.0",
        tools=[search_gmail, get_gmail_message, send_email, list_calendar_events, query_notion_db, write_notion_page],
    )
    return ClaudeAgentOptions(
        system_prompt="You are Andrew's personal-assistant daily digest agent. Use only the provided tools.",
        mcp_servers={"assistant": server},
        allowed_tools=TOOL_NAMES,
        disallowed_tools=BUILTIN_TOOLS_TO_DISALLOW,
        permission_mode="dontAsk",
        max_turns=40,
    )


def task_prompt(task: str, now: datetime) -> str:
    today = now.date().isoformat()
    if task == "daily-plan":
        return f"""Today is {today} (Europe/Dublin). Compose and send ONE Daily Plan email via send_email.
1. search_gmail for unread mail from roughly the last 15 hours; use your judgement on which are important
   (no fixed VIP list) and summarize the important ones.
2. list_calendar_events for today and tomorrow.
3. query_notion_db(database="todos") for items due today or overdue; surface them.
4. {SUPERVISOR_INSTRUCTIONS}
   Also check the meetings db for the most recent entry and, if a next meeting seems upcoming, include
   a short "prep for next meeting" section drawing on its Summary/Action Items.
{NOTION_SCHEMAS}
Compose one well-organized plain-text email (clear section headers) and send it with subject "Daily Plan - {today}"."""
    return f"""Today is {today} (Europe/Dublin), it is evening. Compose and send ONE Daily Review email via send_email.
1. search_gmail for mail from roughly the last 14 hours; summarize important ones using your judgement.
2. list_calendar_events for today only, to recap what happened.
3. query_notion_db(database="todos") for items due today or overdue, to review what's outstanding.
4. {SUPERVISOR_INSTRUCTIONS}
   If a new supervisor meeting note was found (by sender/recipients/subject as described), extract action
   items, write_notion_page(database="meetings", ...) a new log entry including the Gmail Message ID, and
   send_email a short separate recap (subject "Supervisor Meeting Recap - {today}") in addition to the Daily
   Review email.
{NOTION_SCHEMAS}
Compose the Daily Review as one well-organized plain-text email and send it with subject "Daily Review - {today}"."""


async def run(task: str) -> int:
    now = datetime.now(ZoneInfo("Europe/Dublin"))
    options = build_options()
    async for message in query(prompt=task_prompt(task, now), options=options):
        if isinstance(message, ResultMessage):
            print(message.result)
            return 0 if message.subtype == "success" else 1
    return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", choices=["daily-plan", "daily-review"], required=True)
    args = parser.parse_args()
    sys.exit(asyncio.run(run(args.task)))
