import json
import os
from datetime import date, datetime, timedelta

today = date.today()
created = (today - timedelta(days=45)).isoformat()

habits = [
    {"id": 1, "name": "Drink Water", "frequency": "daily",    "created": created},
    {"id": 2, "name": "Gym",         "frequency": "weekdays", "created": created},
    {"id": 3, "name": "Long Run",    "frequency": "weekly",   "created": created},
    {"id": 4, "name": "Read Book",   "frequency": "daily",    "created": created},
]

logs = []


def add_log(habit_id, d, hour=8):
    """Add one check-in. Timestamp is on the same day, at the given hour."""
    stamp = datetime(d.year, d.month, d.day, hour, 15, 30).isoformat(timespec="seconds")
    logs.append({"habit_id": habit_id, "date": d.isoformat(), "timestamp": stamp})


# 1) Drink Water (daily): active streak of 12, one miss, then an older run of 20
for offset in list(range(0, 12)) + list(range(13, 33)):
    add_log(1, today - timedelta(days=offset), hour=9)

# 2) Gym (weekdays): done on every weekday except one miss (weekends are skipped)
weekday_index = 0
for offset in range(0, 40):
    d = today - timedelta(days=offset)
    if d.weekday() >= 5:
        continue                      # Saturday/Sunday are not required days
    if weekday_index != 10:           # the 11th most recent weekday is missed
        add_log(2, d, hour=18)
    weekday_index += 1

# 3) Long Run (weekly): this week + 3 earlier weeks done, one missed week, then 3 more
this_monday = today - timedelta(days=today.weekday())
for week in [0, 1, 2, 3, 5, 6, 7]:
    monday = this_monday - timedelta(weeks=week)
    run_day = min(monday + timedelta(days=5), today)   # Saturday, but never in the future
    add_log(3, run_day, hour=7)

# 4) Read Book (daily): BROKEN streak. Last check-in was 3 days ago
for offset in list(range(3, 12)) + list(range(13, 17)):
    add_log(4, today - timedelta(days=offset), hour=21)

logs.sort(key=lambda l: (l["habit_id"], l["date"]))
data = {"habits": habits, "logs": logs}

os.makedirs("data", exist_ok=True)
for path in (os.path.join("data", "habits.json"), os.path.join("data", "sample_habits.json")):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

print(f"Sample data created with {len(habits)} habits and {len(logs)} check-ins.")
print("Files: data/habits.json and data/sample_habits.json")