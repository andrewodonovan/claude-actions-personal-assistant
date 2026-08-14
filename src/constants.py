SUPERVISOR_SENDER = "116391426@umail.ucc.ie"
# matched case-insensitively against To/Cc headers, which vary in case across clients
SUPERVISOR_RECIPIENTS = ("karenneville@ucc.ie", "nora.mccarthy@ucc.ie")
SUPERVISOR_SUBJECT_MARKER = "PhD Meeting"
SUPERVISOR_GMAIL_QUERY = 'from:116391426@umail.ucc.ie subject:"PhD Meeting"'

GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/calendar.readonly",
]

NOTION_VERSION = "2022-06-28"
NOTION_DB_ENV = {
    "todos": "NOTION_TODOS_DB",
    "watchlist": "NOTION_WATCHLIST_DB",
    "wanttogo": "NOTION_WANTTOGO_DB",
    "meetings": "NOTION_MEETINGS_DB",
}
