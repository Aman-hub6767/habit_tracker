import calendar
from datetime import date, timedelta
from habits import get_habit, get_logged_dates


def to_units(dates, frequency):
    """Convert logged dates into a set of 'units' for this frequency."""
    units = set()
    for d in dates:
        if frequency == "weekly":
            units.add(d - timedelta(days=d.weekday()))   # Monday of that week
        elif frequency == "weekdays":
            if d.weekday() < 5:                          # ignore Sat/Sun logs
                units.add(d)
        else:
            units.add(d)
    return units


def previous_unit(unit, frequency):
    """Return the unit just before this one."""
    if frequency == "weekly":
        return unit - timedelta(days=7)
    if frequency == "weekdays" and unit.weekday() == 0:
        return unit - timedelta(days=3)                  # Monday -> Friday
    return unit - timedelta(days=1)


def current_unit(today, frequency):
    """
    Return (unit, in_progress).
    in_progress=True means this unit can still be completed (grace allowed).
    """
    if frequency == "weekly":
        return today - timedelta(days=today.weekday()), True
    if frequency == "weekdays":
        if today.weekday() == 5:                         # Saturday
            return today - timedelta(days=1), False      # Friday is over
        if today.weekday() == 6:                         # Sunday
            return today - timedelta(days=2), False
    return today, True


def longest_streak(dates, frequency):
    units = sorted(to_units(dates, frequency))
    best = run = 0
    prev = None
    for u in units:
        if prev is not None and previous_unit(u, frequency) == prev:
            run += 1
        else:
            run = 1
        best = max(best, run)
        prev = u
    return best


def current_streak(dates, frequency, today=None):
    today = today or date.today()
    units = to_units(dates, frequency)
    unit, in_progress = current_unit(today, frequency)

    if unit not in units:
        if not in_progress:
            return 0                  # that unit already ended without a check-in
        unit = previous_unit(unit, frequency)   # grace: today not done yet
        if unit not in units:
            return 0                  # missed the previous unit too: broken

    count = 0
    while unit in units:
        count += 1
        unit = previous_unit(unit, frequency)
    return count


def get_streaks(data, habit_id, today=None):
    """Return (current, longest) for one habit."""
    habit = get_habit(data, habit_id)
    dates = get_logged_dates(data, habit_id)
    return (
        current_streak(dates, habit["frequency"], today),
        longest_streak(dates, habit["frequency"]),
    )

def monthly_rate(data, habit_id, year, month, today=None):
    """
    Return (done, expected, percent) for one habit in one month.
    """
    today = today or date.today()
    habit = get_habit(data, habit_id)
    freq = habit["frequency"]
    created = date.fromisoformat(habit["created"])

    last_day = calendar.monthrange(year, month)[1]
    first = date(year, month, 1)
    last = date(year, month, last_day)

    start = max(first, created)
    end = min(last, today)
    if start > end:
        return 0, 0, 0.0          # month is before creation or in the future

    # Build the list of expected units inside the window
    expected = []
    if freq == "weekly":
        # first Monday on or after the 1st of the month
        d = first + timedelta(days=(7 - first.weekday()) % 7)
        while d <= end:
            if d + timedelta(days=6) >= start:   # week not fully before creation
                expected.append(d)
            d += timedelta(days=7)
    else:
        d = start
        while d <= end:
            if freq == "daily" or d.weekday() < 5:
                expected.append(d)
            d += timedelta(days=1)

    units = to_units(get_logged_dates(data, habit_id), freq)
    done = sum(1 for u in expected if u in units)
    percent = round(done / len(expected) * 100, 1) if expected else 0.0
    return done, len(expected), percent