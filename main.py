"""
Campus Lost and Found Management System
Python 3 | Tkinter GUI | CSV storage

Run:
    python main.py

Data is stored in lost_found_records.csv beside this file.
"""

import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "lost_found_records.csv")
FIELDS = [
    "report_id", "report_type", "item_name", "location",
    "date", "description", "contact_method"
]


def load_records():
    """Read reports from CSV. Missing file means no reports yet."""
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            records = []
            for row in reader:
                # Keep the expected schema even if an older CSV is incomplete.
                records.append({field: row.get(field, "") or "" for field in FIELDS})
            return records
    except (OSError, csv.Error) as error:
        messagebox.showerror("Read error", f"Could not read records:\n{error}")
        return []


def save_records(records):
    """Safely rewrite the CSV file with the current records."""
    try:
        temp_file = DATA_FILE + ".tmp"
        with open(temp_file, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(
                {field: record.get(field, "") for field in FIELDS}
                for record in records
            )
        os.replace(temp_file, DATA_FILE)
        return True
    except (OSError, csv.Error) as error:
        messagebox.showerror("Save error", f"Could not save records:\n{error}")
        return False


def next_report_id(records):
    """Return one greater than the largest valid report ID."""
    valid_ids = []
    for record in records:
        try:
            valid_ids.append(int(record.get("report_id", "")))
        except (TypeError, ValueError):
            pass
    return str(max(valid_ids, default=0) + 1)


class LostFoundApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Campus Lost & Found")
        self.root.geometry("1120x720")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f3f5f9")

        self.records = load_records()
        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar(value="All reports")

        self.setup_style()
        self.build_ui()
        self.refresh_table()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Treeview",
                       background="white",
                       fieldbackground="white",
                       foreground="#202938",
                       rowheight=34,
                       borderwidth=0,
                       font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                       background="#e9edf5",
                       foreground="#273449",
                       font=("Segoe UI", 10, "bold"),
                       padding=(10, 9))
        style.map("Treeview",
                  background=[("selected", "#dbeafe")],
                  foreground=[("selected", "#123b73")])
        style.configure("TCombobox", padding=6)

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#17243b", height=88)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="CAMPUS LOST & FOUND",
                 bg="#17243b", fg="white",
                 font=("Segoe UI", 20, "bold")).pack(
                     side="left", padx=28, pady=(16, 0))
        tk.Label(header, text="A simple way to reunite people with their belongings",
                 bg="#17243b", fg="#cbd5e1",
                 font=("Segoe UI", 10)).pack(
                     side="left", padx=18, pady=(23, 0))

        body = tk.Frame(self.root, bg="#f3f5f9")
        body.pack(fill="both", expand=True, padx=24, pady=20)

        # Dashboard cards
        cards = tk.Frame(body, bg="#f3f5f9")
        cards.pack(fill="x", pady=(0, 18))

        self.total_value = self.make_stat_card(cards, "TOTAL REPORTS", "0", "#2563eb")
        self.lost_value = self.make_stat_card(cards, "LOST ITEMS", "0", "#dc2626")
        self.found_value = self.make_stat_card(cards, "FOUND ITEMS", "0", "#059669")

        # Main content panel
        panel = tk.Frame(body, bg="white", highlightbackground="#e2e8f0",
                         highlightthickness=1)
        panel.pack(fill="both", expand=True)

        toolbar = tk.Frame(panel, bg="white")
        toolbar.pack(fill="x", padx=18, pady=16)

        tk.Label(toolbar, text="Reports",
                 bg="white", fg="#17243b",
                 font=("Segoe UI", 16, "bold")).pack(side="left")

        ttk.Button(toolbar, text="+ Report item",
                   command=lambda: self.open_form()).pack(side="right", padx=(8, 0))

        filter_box = ttk.Combobox(
            toolbar, textvariable=self.filter_var, state="readonly",
            values=["All reports", "Lost", "Found"], width=14
        )
        filter_box.pack(side="right", padx=8)
        filter_box.bind("<<ComboboxSelected>>", lambda event: self.refresh_table())

        search = ttk.Entry(toolbar, textvariable=self.search_var, width=28)
        search.pack(side="right", padx=8)
        search.insert(0, "")
        search.bind("<KeyRelease>", lambda event: self.refresh_table())

        tk.Label(toolbar, text="Search",
                 bg="white", fg="#64748b",
                 font=("Segoe UI", 9)).pack(side="right")

        # Table
        table_frame = tk.Frame(panel, bg="white")
        table_frame.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        columns = ("id", "type", "item", "location", "date", "contact")
        self.tree = ttk.Treeview(table_frame, columns=columns,
                                 show="headings", selectmode="browse")
        headings = {
            "id": "ID", "type": "TYPE", "item": "ITEM",
            "location": "LOCATION", "date": "DATE", "contact": "CONTACT"
        }
        widths = {
            "id": 65, "type": 90, "item": 190,
            "location": 190, "date": 115, "contact": 180
        }
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], minwidth=55,
                             anchor="w")

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical",
                                 command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal",
                                 command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set,
                            xscrollcommand=x_scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.tag_configure("Lost", foreground="#b91c1c")
        self.tree.tag_configure("Found", foreground="#047857")
        self.tree.bind("<Double-1>", lambda event: self.view_selected())

        # Bottom action bar
        actions = tk.Frame(panel, bg="#f8fafc")
        actions.pack(fill="x", padx=18, pady=(0, 16))

        ttk.Button(actions, text="View details",
                   command=self.view_selected).pack(side="left")
        ttk.Button(actions, text="Edit report",
                   command=self.edit_selected).pack(side="left", padx=8)
        ttk.Button(actions, text="Delete report",
                   command=self.delete_selected).pack(side="left")
        tk.Label(actions, text="Double-click a row to view its details",
                 bg="#f8fafc", fg="#64748b",
                 font=("Segoe UI", 9)).pack(side="right", padx=8)

    def make_stat_card(self, parent, title, value, accent):
        card = tk.Frame(parent, bg="white",
                        highlightbackground="#e2e8f0", highlightthickness=1)
        card.pack(side="left", fill="x", expand=True, padx=(0, 12))
        tk.Frame(card, bg=accent, width=5).pack(side="left", fill="y")
        content = tk.Frame(card, bg="white")
        content.pack(side="left", padx=16, pady=12)
        tk.Label(content, text=title, bg="white", fg="#64748b",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        value_label = tk.Label(content, text=value, bg="white", fg="#17243b",
                               font=("Segoe UI", 22, "bold"))
        value_label.pack(anchor="w", pady=(3, 0))
        return value_label

    def refresh_table(self):
        self.records = load_records()
        for row in self.tree.get_children():
            self.tree.delete(row)

        selected_filter = self.filter_var.get()
        keyword = self.search_var.get().strip().lower()
        visible = []

        for record in self.records:
            report_type = record.get("report_type", "")
            if selected_filter in ("Lost", "Found") and report_type.lower() != selected_filter.lower():
                continue

            searchable = " ".join(record.get(field, "") for field in FIELDS).lower()
            if keyword and keyword not in searchable:
                continue

            visible.append(record)
            self.tree.insert(
                "", "end",
                iid=record.get("report_id") or None,
                values=(
                    record.get("report_id", ""),
                    report_type,
                    record.get("item_name", ""),
                    record.get("location", ""),
                    record.get("date", ""),
                    record.get("contact_method", "")
                ),
                tags=(report_type,)
            )

        lost_count = sum(1 for r in self.records
                         if r.get("report_type", "").lower() == "lost")
        found_count = sum(1 for r in self.records
                          if r.get("report_type", "").lower() == "found")
        self.total_value.config(text=str(len(self.records)))
        self.lost_value.config(text=str(lost_count))
        self.found_value.config(text=str(found_count))

    def selected_record(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a report first.")
            return None
        report_id = str(selection[0])
        for record in self.records:
            if str(record.get("report_id", "")) == report_id:
                return record
        messagebox.showerror("Not found", "The selected report could not be found.")
        return None

    def open_form(self, record=None):
        editing = record is not None
        window = tk.Toplevel(self.root)
        window.title("Edit report" if editing else "Report an item")
        window.geometry("500x590")
        window.resizable(False, False)
        window.configure(bg="white")
        window.transient(self.root)
        window.grab_set()

        tk.Label(window, text="Edit report" if editing else "Report an item",
                 bg="white", fg="#17243b",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=26, pady=(22, 4))
        tk.Label(window, text="Enter the item information below.",
                 bg="white", fg="#64748b",
                 font=("Segoe UI", 10)).pack(anchor="w", padx=26, pady=(0, 15))

        form = tk.Frame(window, bg="white")
        form.pack(fill="both", expand=True, padx=26)

        values = record or {}
        type_var = tk.StringVar(value=values.get("report_type", "Lost"))
        entries = {}

        def add_label(text, row):
            tk.Label(form, text=text, bg="white", fg="#334155",
                     font=("Segoe UI", 10, "bold")).grid(
                         row=row, column=0, sticky="w", pady=(7, 3))

        add_label("Report type", 0)
        type_box = ttk.Combobox(form, textvariable=type_var,
                                values=["Lost", "Found"], state="readonly")
        type_box.grid(row=1, column=0, sticky="ew", ipady=4)

        field_specs = [
            ("Item name", "item_name"),
            ("Campus location", "location"),
            ("Date (DD-MM-YYYY)", "date"),
            ("Contact method (email/phone)", "contact_method"),
        ]
        row = 2
        for label, key in field_specs:
            add_label(label, row)
            entry = ttk.Entry(form)
            entry.grid(row=row + 1, column=0, sticky="ew", ipady=5)
            entry.insert(0, values.get(
                key, datetime.now().strftime("%d-%m-%Y") if key == "date" else ""
            ))
            entries[key] = entry
            row += 2

        add_label("Description", row)
        description = tk.Text(form, height=4, wrap="word",
                              font=("Segoe UI", 10),
                              relief="solid", bd=1,
                              highlightthickness=0)
        description.grid(row=row + 1, column=0, sticky="ew")
        description.insert("1.0", values.get("description", ""))

        form.columnconfigure(0, weight=1)

        def submit():
            item_name = entries["item_name"].get().strip()
            location = entries["location"].get().strip()
            date_text = entries["date"].get().strip()
            contact = entries["contact_method"].get().strip()
            details = description.get("1.0", "end").strip()

            if not all([item_name, location, date_text, contact, details]):
                messagebox.showwarning("Missing information",
                                       "Please fill in every field.",
                                       parent=window)
                return

            try:
                datetime.strptime(date_text, "%d-%m-%Y")
            except ValueError:
                messagebox.showwarning(
                    "Invalid date", "Enter the date in DD-MM-YYYY format.",
                    parent=window
                )
                return

            if editing:
                updated = dict(record)
                updated.update({
                    "report_type": type_var.get(),
                    "item_name": item_name,
                    "location": location,
                    "date": date_text,
                    "description": details,
                    "contact_method": contact
                })
                new_records = [
                    updated if r.get("report_id") == record.get("report_id") else r
                    for r in self.records
                ]
                success_text = "Report updated successfully."
            else:
                new_record = {
                    "report_id": next_report_id(self.records),
                    "report_type": type_var.get(),
                    "item_name": item_name,
                    "location": location,
                    "date": date_text,
                    "description": details,
                    "contact_method": contact
                }
                new_records = self.records + [new_record]
                success_text = f"Report saved. Report ID: {new_record['report_id']}"

            if save_records(new_records):
                window.destroy()
                self.refresh_table()
                messagebox.showinfo("Success", success_text)

        buttons = tk.Frame(window, bg="white")
        buttons.pack(fill="x", padx=26, pady=18)
        ttk.Button(buttons, text="Cancel",
                   command=window.destroy).pack(side="right")
        ttk.Button(buttons, text="Save report",
                   command=submit).pack(side="right", padx=8)

    def view_selected(self):
        record = self.selected_record()
        if not record:
            return

        window = tk.Toplevel(self.root)
        window.title(f"Report #{record.get('report_id', '')}")
        window.geometry("480x450")
        window.configure(bg="white")
        window.transient(self.root)

        tk.Label(window, text=f"Report #{record.get('report_id', '')}",
                 bg="white", fg="#17243b",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=24, pady=(22, 14))

        details = [
            ("Type", "report_type"), ("Item", "item_name"),
            ("Location", "location"), ("Date", "date"),
            ("Description", "description"), ("Contact", "contact_method")
        ]
        content = tk.Frame(window, bg="white")
        content.pack(fill="both", expand=True, padx=24)

        for label, key in details:
            row = tk.Frame(content, bg="white")
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label, width=13, anchor="w",
                     bg="white", fg="#64748b",
                     font=("Segoe UI", 10, "bold")).pack(side="left")
            tk.Label(row, text=record.get(key, "N/A"), anchor="w",
                     justify="left", wraplength=300,
                     bg="white", fg="#17243b",
                     font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True)

        ttk.Button(window, text="Close",
                   command=window.destroy).pack(anchor="e", padx=24, pady=18)

    def edit_selected(self):
        record = self.selected_record()
        if record:
            self.open_form(record)

    def delete_selected(self):
        record = self.selected_record()
        if not record:
            return

        confirm = messagebox.askyesno(
            "Delete report",
            f"Delete report #{record.get('report_id')} for "
            f"'{record.get('item_name')}'?\nThis cannot be undone."
        )
        if not confirm:
            return

        new_records = [
            r for r in self.records
            if r.get("report_id") != record.get("report_id")
        ]
        if save_records(new_records):
            self.refresh_table()
            messagebox.showinfo("Deleted", "Report deleted successfully.")


def main():
    root = tk.Tk()
    LostFoundApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
