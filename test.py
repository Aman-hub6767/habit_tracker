from datetime import date
from streaks import monthly_rate

TODAY = date(2026, 12, 7)

def make(freq, days):
    return {
        "habits": [{"id": 1, "name": "T", "frequency": freq, "created": "2026-11-01"}],
        "logs": [{"habit_id": 1, "date": x, "timestamp": x + "T08:00:00"} for x in days],
    }

# DAILY, November: 15 days done out of 30
nov = [f"2026-11-{i:02d}" for i in range(1, 16)]
print(monthly_rate(make("daily", nov), 1, 2026, 11, TODAY))      # (15, 30, 50.0)

# DAILY, December: only 1 to 7 counted (today is Dec 7)
dec = ["2026-12-01", "2026-12-02", "2026-12-03"]
print(monthly_rate(make("daily", dec), 1, 2026, 12, TODAY))      # (3, 7, 42.9)

# WEEKDAYS, November: Saturday log (Nov 7) must be ignored
wd = ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-07"]
print(monthly_rate(make("weekdays", wd), 1, 2026, 11, TODAY))    # (3, 21, 14.3)

# WEEKLY, November: 5 Mondays (2, 9, 16, 23, 30), 2 weeks done
wk = ["2026-11-04", "2026-11-18"]
print(monthly_rate(make("weekly", wk), 1, 2026, 11, TODAY))      # (2, 5, 40.0)

# Month before habit was created
print(monthly_rate(make("daily", nov), 1, 2026, 10, TODAY))      # (0, 0, 0.0)