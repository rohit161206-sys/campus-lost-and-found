"""
Campus Lost and Found Management System
Python 3 | CSV-based console application

Run:
    python main.py

The application stores records in lost_found_records.csv in the same folder.
"""

import csv
import os
from datetime import datetime

DATA_FILE = "lost_found_records.csv"
FIELDS = ["report_id", "report_type", "item_name", "location",
          "date", "description", "contact_method"]


def load_records():
    """Load all saved records. Return an empty list if the file does not exist."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except (OSError, csv.Error) as error:
        print(f"Could not read records: {error}")
        return []


def next_report_id(records):
    """Generate the next numeric report ID."""
    ids = []
    for record in records:
        try:
            ids.append(int(record.get("report_id", "0")))
        except ValueError:
            continue
    return str(max(ids, default=0) + 1)


def save_record(record):
    """Append one report to the CSV file, writing headers when needed."""
    file_exists = os.path.exists(DATA_FILE)
    try:
        with open(DATA_FILE, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            if not file_exists or os.path.getsize(DATA_FILE) == 0:
                writer.writeheader()
            writer.writerow(record)
        return True
    except (OSError, csv.Error) as error:
        print(f"Could not save report: {error}")
        return False


def get_required_input(prompt):
    """Keep asking until a non-empty value is entered."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field is required. Please try again.")


def add_report(report_type):
    """Collect, validate and save a lost/found item report."""
    records = load_records()
    print(f"\n--- Report a {report_type} Item ---")
    item_name = get_required_input("Item name: ")
    location = get_required_input("Campus location: ")
    date = get_required_input("Date (DD-MM-YYYY): ")
    description = get_required_input("Description: ")
    contact = get_required_input("Contact method (email/phone): ")

    record = {
        "report_id": next_report_id(records),
        "report_type": report_type,
        "item_name": item_name,
        "location": location,
        "date": date,
        "description": description,
        "contact_method": contact
    }

    if save_record(record):
        print(f"Report saved successfully. Report ID: {record['report_id']}")


def display_records(records):
    """Display records in a readable format."""
    if not records:
        print("\nNo reports found.")
        return
    print("\n" + "=" * 65)
    for record in records:
        print(f"Report ID : {record.get('report_id', 'N/A')}")
        print(f"Type      : {record.get('report_type', 'N/A')}")
        print(f"Item      : {record.get('item_name', 'N/A')}")
        print(f"Location  : {record.get('location', 'N/A')}")
        print(f"Date      : {record.get('date', 'N/A')}")
        print(f"Details   : {record.get('description', 'N/A')}")
        print(f"Contact   : {record.get('contact_method', 'N/A')}")
        print("-" * 65)


def search_records():
    """Search item name, location and description without case sensitivity."""
    records = load_records()
    keyword = input("\nEnter item name, location or keyword: ").strip().lower()
    if not keyword:
        print("Search keyword cannot be blank.")
        return

    matches = []
    for record in records:
        searchable = " ".join([
            record.get("item_name", ""),
            record.get("location", ""),
            record.get("description", ""),
            record.get("report_type", "")
        ]).lower()
        if keyword in searchable:
            matches.append(record)

    print(f"\n{len(matches)} matching report(s) found.")
    display_records(matches)


def show_menu():
    print("\n========== CAMPUS LOST AND FOUND ==========")
    print("1. Report a lost item")
    print("2. Report a found item")
    print("3. View all reports")
    print("4. Search by item or location")
    print("5. Exit")
    print("===========================================")


def main():
    print("Welcome to the Campus Lost and Found Management System!")
    while True:
        show_menu()
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            add_report("Lost")
        elif choice == "2":
            add_report("Found")
        elif choice == "3":
            display_records(load_records())
        elif choice == "4":
            search_records()
        elif choice == "5":
            print("Thank you for using the system. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
