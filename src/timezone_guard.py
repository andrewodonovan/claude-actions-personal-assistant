import argparse
import os
from datetime import datetime
from zoneinfo import ZoneInfo


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-hour", type=int, required=True)
    parser.add_argument("--window-minutes", type=int, default=20)
    args = parser.parse_args()

    now = datetime.now(ZoneInfo("Europe/Dublin"))
    target_minutes = args.target_hour * 60
    now_minutes = now.hour * 60 + now.minute
    should_run = abs(now_minutes - target_minutes) <= args.window_minutes

    print(f"Dublin local time {now.isoformat()}, target hour {args.target_hour}, run={should_run}")

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a") as f:
            f.write(f"run={'true' if should_run else 'false'}\n")


if __name__ == "__main__":
    main()
