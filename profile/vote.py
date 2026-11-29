"""Records a Commit Market position from an issue titled "market: buy" or "market: sell".

Everything from the issue is treated as data: the title must match exactly, the login is checked, nothing else is read.
"""
import json, os, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
F = Path(__file__).resolve().parent / "votes.json"
issue = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))["issue"]
m = re.fullmatch(r"market: (buy|sell)", issue["title"].strip().lower())
user = issue["user"]["login"]
if not m or not re.fullmatch(r"[A-Za-z0-9-]{1,39}", user) or issue["user"]["type"] != "User":
    sys.exit("not a market call")
made = datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00")).astimezone(IST)
day = (made.date() + timedelta(1)).isoformat()                         # a call made today is for tomorrow only
votes = json.loads(F.read_text()) if F.exists() else {}
votes.setdefault(day, {})[user] = m[1]
old = (made.date() - timedelta(120)).isoformat()
F.write_bytes((json.dumps({d: v for d, v in sorted(votes.items()) if d > old}, indent=0) + "\n").encode())
with open(os.environ["GITHUB_OUTPUT"], "a") as out:
    out.write(f"side={m[1]}\nday={day}\n")
print(user, m[1], day)
