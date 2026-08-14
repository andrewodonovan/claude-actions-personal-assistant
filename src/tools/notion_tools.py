from claude_agent_sdk import tool

from .. import notion_client

QUERY_SCHEMA = {
    "type": "object",
    "properties": {
        "database": {"type": "string", "enum": ["todos", "watchlist", "wanttogo", "meetings"]},
        "filter": {"type": "object"},
        "sorts": {"type": "array"},
    },
    "required": ["database"],
}

WRITE_SCHEMA = {
    "type": "object",
    "properties": {
        "database": {"type": "string", "enum": ["todos", "watchlist", "wanttogo", "meetings"]},
        "page_id": {"type": "string"},
        "properties": {"type": "object"},
    },
    "required": ["database", "properties"],
}


@tool(
    "query_notion_db",
    "Query one of the 4 Notion databases (todos, watchlist, wanttogo, meetings) with an optional Notion filter/sorts object",
    QUERY_SCHEMA,
)
async def query_notion_db(args: dict) -> dict:
    result = notion_client.query_database(args["database"], args.get("filter"), args.get("sorts"))
    return {"content": [{"type": "text", "text": str(result)}]}


@tool(
    "write_notion_page",
    "Create a new page (omit page_id) or update an existing page (pass page_id) in one of the 4 Notion "
    "databases, using Notion's property-value JSON shape",
    WRITE_SCHEMA,
)
async def write_notion_page(args: dict) -> dict:
    if args.get("page_id"):
        result = notion_client.update_page(args["page_id"], args["properties"])
    else:
        result = notion_client.create_page(args["database"], args["properties"])
    return {"content": [{"type": "text", "text": str(result)}]}
