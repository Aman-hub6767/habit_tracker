from datetime import date, datetime
VALID_FREQUENCIES = ("daily", "weekdays", "weekly")


def next_id(data):
    """Return a new unique id. Uses max id + 1, so ids never repeat after delete."""
    if not data["habits"]:
        return 1
    return max(h["id"] for h in data["habits"]) + 1


def add_habit(data, name, frequency):
    """Add a new habit. Returns (True, habit) or (False, error message)."""
    name = name.strip()
    frequency = frequency.strip().lower()

    if not name:
        return False, "Habit name cannot be empty."
    if frequency not in VALID_FREQUENCIES:
        return False, "Frequency must be daily, weekdays or weekly."
    for h in data["habits"]:
        if h["name"].lower() == name.lower():
            return False, "A habit with this name already exists."

    habit = {
        "id": next_id(data),
        "name": name,
        "frequency": frequency,
        "created": date.today().isoformat(),
    }
    data["habits"].append(habit)
    return True, habit


def get_habit(data, habit_id):
    """Return the habit with this id, or None."""
    for h in data["habits"]:
        if h["id"] == habit_id:
            return h
    return None


def list_habits(data):
    """Print all habits in a simple table."""
    if not data["habits"]:
        print("No habits yet.")
        return
    print(f"{'ID':<4}{'Name':<25}{'Frequency':<10}")
    print("-" * 39)
    for h in data["habits"]:
        print(f"{h['id']:<4}{h['name']:<25}{h['frequency']:<10}")


def delete_habit(data, habit_id):
    """Delete a habit AND all its logs. Returns True if deleted."""
    habit = get_habit(data, habit_id)
    if habit is None:
        return False
    data["habits"].remove(habit)
    data["logs"] = [l for l in data["logs"] if l["habit_id"] != habit_id]
    return True

def parse_date(date_str):
    """Convert 'YYYY-MM-DD' text to a date object. Returns None if invalid."""
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def has_checkin(data, habit_id, check_date):
    """True if this habit already has a log for this date (ISO string)."""
    for log in data["logs"]:
        if log["habit_id"] == habit_id and log["date"] == check_date:
            return True
    return False


def log_checkin(data, habit_id, date_str=""):
    """
    Mark a habit as done for a date. Empty date_str means today.
    Returns (True, log) or (False, error message).
    """
    if get_habit(data, habit_id) is None:
        return False, "Habit not found."

    if date_str.strip() == "":
        check_date = date.today()
    else:
        check_date = parse_date(date_str)
        if check_date is None:
            return False, "Invalid date. Use YYYY-MM-DD, e.g. 2026-12-05."

    if check_date > date.today():
        return False, "You cannot check in for a future date."

    iso = check_date.isoformat()
    if has_checkin(data, habit_id, iso):
        return False, f"Already checked in for {iso}."

    log = {
        "habit_id": habit_id,
        "date": iso,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    data["logs"].append(log)
    return True, log


def get_logged_dates(data, habit_id):
    """Return a sorted list of date objects this habit was completed on."""
    dates = {parse_date(l["date"]) for l in data["logs"] if l["habit_id"] == habit_id}
    return sorted(dates)