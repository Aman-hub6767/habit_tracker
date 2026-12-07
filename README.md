# Personal Habit & Daily Streak Tracker

A command-line habit tracker written in Python 3. You can create habits, log daily check-ins, and see your current streak, longest streak and monthly completion rate. Data is saved locally in a JSON file.

## Features

- Create, view and delete habits with a frequency: `daily`, `weekdays` or `weekly`
- Log check-ins for today or any past date (with an exact timestamp)
- Reject duplicate check-ins for the same habit on the same date
- Current streak, longest streak and monthly completion rate
- Correct handling of month and year changes (Nov 30 -> Dec 1, Dec 31 -> Jan 1) and leap years
- Local JSON storage with structured history records

## Requirements

- Python 3.8 or newer
- No external libraries (only the standard library: `json`, `os`, `datetime`, `calendar`)

## Project structure

```
habit_tracker/
├── main.py                # CLI menu
├── storage.py             # load/save JSON
├── habits.py              # habits and check-in functions
├── streaks.py             # streak and monthly rate logic
├── generate_sample.py     # creates the sample dataset
├── data/
│   ├── habits.json        # live data used by the program
│   └── sample_habits.json # sample dataset (multiple days, active streaks)
└── README.md
```

## How to run

```
python generate_sample.py   # optional: loads sample data (overwrites data/habits.json)
python main.py
```

## Menu options

| Option | What it does |
|--------|--------------|
| 1 | Add a habit (name + frequency) |
| 2 | View all habits |
| 3 | Delete a habit (also deletes its logs, asks for confirmation) |
| 4 | Log a check-in (press Enter for today, or type `YYYY-MM-DD`) |
| 5 | Streak summary for all habits |
| 6 | Monthly completion rate for one habit |
| 7 | Check-in history for one habit |
| 0 | Exit |

## Data format

One JSON file with two lists:

```json
{
  "habits": [
    {"id": 1, "name": "Drink Water", "frequency": "daily", "created": "2026-11-01"}
  ],
  "logs": [
    {"habit_id": 1, "date": "2026-12-05", "timestamp": "2026-12-05T08:30:12"}
  ]
}
```

- `date` is the day the habit was completed (`YYYY-MM-DD`). All streak maths uses this field.
- `timestamp` is the exact time the check-in was recorded. It is kept only as history.

## Validation rules

- Habit name cannot be empty or duplicate (case-insensitive)
- Frequency must be `daily`, `weekdays` or `weekly`
- Date must be in `YYYY-MM-DD` format and cannot be in the future
- A habit cannot have two check-ins on the same date (duplicate rejected)

## Streak calculation logic

### 1. The "unit"

Every frequency has a unit. A streak is the number of consecutive units that were completed.

| Frequency | Unit | Previous unit |
|-----------|------|---------------|
| daily | one calendar day | the day before (d - 1) |
| weekdays | one Monday-Friday day | the previous weekday (Monday -> Friday, so d - 3) |
| weekly | one week, identified by its Monday | the Monday 7 days earlier (d - 7) |

Logged dates are first converted to units:

- daily: the date itself
- weekdays: the date itself, but Saturday and Sunday logs are ignored
- weekly: the Monday of that week, `monday = date - weekday(date)` days

Because several logs in the same week map to the same Monday, a weekly habit counts once per week.

### 2. Longest streak

Sort all completed units. Walk through them with a running count `run`:

```
if previous_unit(u) == last_unit:   run = run + 1
else:                               run = 1        # gap found, streak restarts
longest = max(longest, run)
```

### 3. Current streak

Let `U` be today's unit.

1. If `U` is completed, count backwards from `U`.
2. If `U` is not completed yet, the streak is **not broken yet** (the day is still running). Start from `previous_unit(U)`.
3. If that unit is also missing, the streak is `0` (broken).
4. Count backwards while each unit is completed: `U, previous(U), previous(previous(U)), ...`

Special case for `weekdays`: on Saturday or Sunday today's unit is the last Friday, and it is already over, so no grace is given.

### 4. Month-to-month transitions

Dates are stored as Python `date` objects, and previous units are found with `date - timedelta(days=n)`. Python handles month length, year change and leap years automatically, so `2026-12-01 - 1 day = 2026-11-30` and `2027-01-01 - 1 day = 2026-12-31`. No custom month logic is needed.

### 5. Monthly completion rate

```
rate = completed units / expected units x 100
```

Expected units are counted only inside this window:

```
start = max(first day of month, habit created date)
end   = min(last day of month, today)
```

- daily: every day in the window
- weekdays: every Monday-Friday in the window
- weekly: every Monday in the window

This way a new habit, or a month that is still running, is not punished for days that have not happened yet. `calendar.monthrange(year, month)` gives the correct month length (28, 29, 30 or 31).

### Worked example

A daily habit with check-ins on Nov 28, 29, 30, Dec 1, 2, then a miss on Dec 3, then Dec 4, 5, 6, 7. Today is Dec 7.

- Longest streak: Nov 28 -> Dec 2 = **5** (crosses the month boundary)
- Current streak: Dec 7, 6, 5, 4, then Dec 3 is missing = **4**

If the user does not check in on Dec 8, then on Dec 9 the current streak becomes **0**, because Dec 8 was missed.

## Sample dataset

`generate_sample.py` creates 4 habits with about 45 days of history, based on today's date, so streaks stay active whenever you run it:

| Habit | Frequency | Shows |
|-------|-----------|-------|
| Drink Water | daily | active streak, one miss, an older longer streak |
| Gym | weekdays | weekends skipped without breaking the streak |
| Long Run | weekly | weekly streak with one missed week |
| Read Book | daily | a **broken** streak (current = 0) |

A copy is saved in `data/sample_habits.json`.

## Limitations

- Single user, one local JSON file
- Dates use the computer's local date
- A missed `weekly` habit is only detected after its week has fully passed