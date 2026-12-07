from datetime import date

from storage import load_data, save_data
from habits import add_habit, list_habits, delete_habit, log_checkin, get_habit
from streaks import get_streaks, monthly_rate


def ask_int(prompt):
    """Ask for a number. Returns None if the input is not a number."""
    text = input(prompt).strip()
    if not text.isdigit():
        print("Please enter a valid number.")
        return None
    return int(text)


def menu_add(data):
    name = input("Habit name: ")
    freq = input("Frequency (daily / weekdays / weekly): ")
    ok, result = add_habit(data, name, freq)
    if ok:
        save_data(data)
        print(f"Habit added: {result['name']} (ID {result['id']})")
    else:
        print("Error:", result)


def menu_view(data):
    list_habits(data)


def menu_delete(data):
    list_habits(data)
    if not data["habits"]:
        return
    habit_id = ask_int("Enter habit ID to delete: ")
    if habit_id is None:
        return
    habit = get_habit(data, habit_id)
    if habit is None:
        print("Habit not found.")
        return
    sure = input(f"Delete '{habit['name']}' and all its logs? (y/n): ").strip().lower()
    if sure == "y":
        delete_habit(data, habit_id)
        save_data(data)
        print("Habit deleted.")
    else:
        print("Cancelled.")


def menu_checkin(data):
    list_habits(data)
    if not data["habits"]:
        return
    habit_id = ask_int("Enter habit ID: ")
    if habit_id is None:
        return
    date_str = input("Date (YYYY-MM-DD), press Enter for today: ")
    ok, result = log_checkin(data, habit_id, date_str)
    if ok:
        save_data(data)
        print(f"Check-in saved for {result['date']} (at {result['timestamp']}).")
    else:
        print("Error:", result)


def menu_summary(data):
    if not data["habits"]:
        print("No habits yet.")
        return
    today = date.today()
    print(f"\n{'ID':<4}{'Habit':<22}{'Freq':<10}{'Current':<9}{'Longest':<9}{'This month'}")
    print("-" * 68)
    for h in data["habits"]:
        current, longest = get_streaks(data, h["id"])
        done, expected, pct = monthly_rate(data, h["id"], today.year, today.month)
        print(f"{h['id']:<4}{h['name']:<22}{h['frequency']:<10}"
              f"{current:<9}{longest:<9}{done}/{expected} ({pct}%)")


def menu_monthly(data):
    list_habits(data)
    if not data["habits"]:
        return
    habit_id = ask_int("Enter habit ID: ")
    if habit_id is None:
        return
    if get_habit(data, habit_id) is None:
        print("Habit not found.")
        return
    text = input("Month (YYYY-MM), press Enter for this month: ").strip()
    try:
        if text == "":
            today = date.today()
            year, month = today.year, today.month
        else:
            year, month = map(int, text.split("-"))
            date(year, month, 1)          # validates the month
    except ValueError:
        print("Invalid month. Use YYYY-MM, e.g. 2026-11.")
        return
    done, expected, pct = monthly_rate(data, habit_id, year, month)
    print(f"{year}-{month:02d}: {done} done out of {expected} expected = {pct}%")


def menu_history(data):
    list_habits(data)
    if not data["habits"]:
        return
    habit_id = ask_int("Enter habit ID: ")
    if habit_id is None:
        return
    logs = [l for l in data["logs"] if l["habit_id"] == habit_id]
    if not logs:
        print("No check-ins yet.")
        return
    for l in sorted(logs, key=lambda x: x["date"]):
        print(f"{l['date']}   (recorded at {l['timestamp']})")


MENU = """
===== Habit Tracker =====
1. Add habit
2. View habits
3. Delete habit
4. Log check-in
5. Streak summary
6. Monthly completion rate
7. Check-in history
0. Exit
"""


def main():
    data = load_data()
    actions = {
        "1": menu_add,
        "2": menu_view,
        "3": menu_delete,
        "4": menu_checkin,
        "5": menu_summary,
        "6": menu_monthly,
        "7": menu_history,
    }
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Bye!")
            break
        action = actions.get(choice)
        if action:
            action(data)
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()