from claude_agent_sdk import tool

from ..google_auth import calendar_service


@tool(
    "list_calendar_events",
    "List calendar events between two RFC3339 datetimes (e.g. 2026-08-14T00:00:00+01:00)",
    {"time_min": str, "time_max": str},
)
async def list_calendar_events(args: dict) -> dict:
    svc = calendar_service()
    resp = svc.events().list(
        calendarId="primary",
        timeMin=args["time_min"],
        timeMax=args["time_max"],
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    events = [
        {"summary": e.get("summary"), "start": e["start"], "end": e["end"], "location": e.get("location")}
        for e in resp.get("items", [])
    ]
    return {"content": [{"type": "text", "text": str(events)}]}
