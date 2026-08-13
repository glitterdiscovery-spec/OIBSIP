"""
BMI Calculator app
Stores history in sqlite and plots it.
Make sure you have matplotlib installed.
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

DB_FILE = "bmi_records.db"


# DB setup

class BMIDatabase:
    """Handles all SQLite persistence for BMI records."""

    def __init__(self, db_path=DB_FILE):
        self.db_path = db_path
        try:
            self._init_db()
        except sqlite3.Error as e:
            raise RuntimeError(f"Could not initialize database: {e}")

    def _connect(self):
        # A short timeout avoids indefinite hangs if the file is locked.
        return sqlite3.connect(self.db_path, timeout=5)

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_name TEXT NOT NULL,
                    weight REAL NOT NULL,
                    height REAL NOT NULL,
                    bmi REAL NOT NULL,
                    category TEXT NOT NULL,
                    recorded_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def add_record(self, user_name, weight, height, bmi, category):
        try:
            with self._connect() as conn:
                conn.execute(
                    """INSERT INTO records
                       (user_name, weight, height, bmi, category, recorded_at)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        user_name,
                        weight,
                        height,
                        bmi,
                        category,
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    ),
                )
                conn.commit()
            return True, None
        except sqlite3.Error as e:
            return False, str(e)

    def get_users(self):
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT DISTINCT user_name FROM records ORDER BY user_name COLLATE NOCASE"
                ).fetchall()
            return [r[0] for r in rows], None
        except sqlite3.Error as e:
            return [], str(e)

    def get_records_for_user(self, user_name):
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """SELECT weight, height, bmi, category, recorded_at
                       FROM records WHERE user_name = ?
                       ORDER BY recorded_at ASC""",
                    (user_name,),
                ).fetchall()
            return rows, None
        except sqlite3.Error as e:
            return [], str(e)

    def delete_record(self, record_id):
        try:
            with self._connect() as conn:
                conn.execute("DELETE FROM records WHERE id = ?", (record_id,))
                conn.commit()
            return True, None
        except sqlite3.Error as e:
            return False, str(e)


# BMI calc logic

def calculate_bmi(weight_kg, height_m):
    return weight_kg / (height_m ** 2)


def classify_bmi(bmi):
    if bmi < 18.5:
        return "Underweight", "#1976D2"       # blue
    elif bmi < 25:
        return "Normal", "#2E7D32"            # green
    elif bmi < 30:
        return "Overweight", "#F57C00"        # orange
    else:
        return "Obese", "#C62828"             # red


def validate_inputs(weight_str, height_str):
    # print("inputs:", weight_str, height_str)
    try:
        weight = float(weight_str)
    except ValueError:
        return None, None, "Weight must be a number (e.g. 70.5)."

    try:
        height = float(height_str)
    except ValueError:
        return None, None, "Height must be a number in metres (e.g. 1.75)."

    if weight <= 0:
        return None, None, "Weight must be a positive number."
    if height <= 0:
        return None, None, "Height must be a positive number."
    if height > 3:
        return None, None, "Height should be in metres (e.g. 1.75), not cm."
    if weight > 500:
        return None, None, "Weight seems unreasonably high. Please check your input."

    return weight, height, None


# Main App Class

class BMIApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BMI Calculator")
        self.geometry("460x560")
        self.resizable(False, False)
        self.configure(bg="#F5F5F5")

        try:
            self.db = BMIDatabase()
        except RuntimeError as e:
            messagebox.showerror("Database Error", str(e))
            self.destroy()
            return

        self.last_bmi = None
        self.last_category = None

        self._build_style()
        self._build_input_section()
        self._build_result_section()
        self._build_history_section()

        self._refresh_user_dropdown()

    # UI setup methods

    def _build_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TLabel", background="#F5F5F5", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 15, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("TEntry", padding=4)

    # input fields

    def _build_input_section(self):
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="x")

        ttk.Label(frame, text="BMI Calculator", style="Header.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 15)
        )

        ttk.Label(frame, text="Name:").grid(row=1, column=0, sticky="w", pady=5)
        self.name_entry = ttk.Entry(frame, width=25)
        self.name_entry.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Weight (kg):").grid(row=2, column=0, sticky="w", pady=5)
        self.weight_entry = ttk.Entry(frame, width=25)
        self.weight_entry.grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Height (m):").grid(row=3, column=0, sticky="w", pady=5)
        self.height_entry = ttk.Entry(frame, width=25)
        self.height_entry.grid(row=3, column=1, pady=5)

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=(15, 0))

        ttk.Button(btn_frame, text="Calculate", command=self.on_calculate).pack(
            side="left", padx=5
        )
        ttk.Button(btn_frame, text="Save Record", command=self.on_save).pack(
            side="left", padx=5
        )

    # results area

    def _build_result_section(self):
        self.result_frame = tk.Frame(self, bg="#F5F5F5", pady=10)
        self.result_frame.pack(fill="x")

        self.result_label = tk.Label(
            self.result_frame,
            text="Enter your details and click Calculate",
            font=("Segoe UI", 12, "bold"),
            bg="#F5F5F5",
            fg="#333333",
            wraplength=400,
            justify="center",
        )
        self.result_label.pack()

    # history table and graph

    def _build_history_section(self):
        frame = ttk.Frame(self, padding=(20, 10))
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="History", style="Header.TLabel").pack(anchor="w")

        selector_frame = ttk.Frame(frame)
        selector_frame.pack(fill="x", pady=(5, 10))

        ttk.Label(selector_frame, text="User:").pack(side="left")
        self.user_var = tk.StringVar()
        self.user_dropdown = ttk.Combobox(
            selector_frame, textvariable=self.user_var, state="readonly", width=20
        )
        self.user_dropdown.pack(side="left", padx=8)

        ttk.Button(
            selector_frame, text="Show Graph", command=self.on_show_graph
        ).pack(side="left", padx=5)

        columns = ("date", "weight", "height", "bmi", "category")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=8)
        for col, text, width in [
            ("date", "Date", 130),
            ("weight", "Weight", 65),
            ("height", "Height", 65),
            ("bmi", "BMI", 55),
            ("category", "Category", 90),
        ]:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True)

        self.user_dropdown.bind("<<ComboboxSelected>>", lambda e: self._load_history())

    # events

    def on_calculate(self):
        weight, height, error = validate_inputs(
            self.weight_entry.get().strip(), self.height_entry.get().strip()
        )
        if error:
            messagebox.showerror("Invalid Input", error)
            return

        bmi = calculate_bmi(weight, height)
        category, color = classify_bmi(bmi)

        self.last_bmi = round(bmi, 2)
        self.last_category = category
        # TODO: maybe add a way to clear the results?


        self.result_label.config(
            text=f"BMI: {bmi:.2f}  —  {category}",
            fg=color,
        )

    def on_save(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Invalid Input", "Please enter a name before saving.")
            return

        if self.last_bmi is None:
            messagebox.showerror(
                "Nothing to Save", "Please click Calculate before saving a record."
            )
            return

        weight, height, error = validate_inputs(
            self.weight_entry.get().strip(), self.height_entry.get().strip()
        )
        if error:
            messagebox.showerror("Invalid Input", error)
            return

        success, err = self.db.add_record(
            name, weight, height, self.last_bmi, self.last_category
        )
        if not success:
            messagebox.showerror("Database Error", f"Could not save record:\n{err}")
            return

        messagebox.showinfo("Saved", f"Record saved for {name}.")
        self._refresh_user_dropdown(select=name)

    def on_show_graph(self):
        user = self.user_var.get()
        if not user:
            messagebox.showerror("No User Selected", "Please select a user first.")
            return

        records, error = self.db.get_records_for_user(user)
        if error:
            messagebox.showerror("Database Error", f"Could not load records:\n{error}")
            return
        if not records:
            messagebox.showinfo("No Data", f"No records found for {user}.")
            return

        dates = [r[4] for r in records]
        bmis = [r[2] for r in records]

        graph_win = tk.Toplevel(self)
        graph_win.title(f"BMI Trend — {user}")
        graph_win.geometry("650x450")

        fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=100)
        ax.plot(range(len(bmis)), bmis, marker="o", color="#1976D2", linewidth=2)
        ax.set_title(f"BMI Trend for {user}")
        ax.set_xlabel("Record #")
        ax.set_ylabel("BMI")
        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels(
            [d.split(" ")[0] for d in dates], rotation=45, ha="right", fontsize=8
        )

        # Reference bands for category ranges
        ax.axhspan(0, 18.5, color="#1976D2", alpha=0.05)
        ax.axhspan(18.5, 25, color="#2E7D32", alpha=0.05)
        ax.axhspan(25, 30, color="#F57C00", alpha=0.05)
        ax.axhspan(30, max(40, max(bmis) + 5), color="#C62828", alpha=0.05)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=graph_win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # helper functions

    def _refresh_user_dropdown(self, select=None):
        users, error = self.db.get_users()
        if error:
            messagebox.showerror("Database Error", f"Could not load users:\n{error}")
            return

        self.user_dropdown["values"] = users
        if select and select in users:
            self.user_var.set(select)
        elif users:
            self.user_var.set(users[0])
        else:
            self.user_var.set("")
        self._load_history()

    def _load_history(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        user = self.user_var.get()
        if not user:
            return

        records, error = self.db.get_records_for_user(user)
        if error:
            messagebox.showerror("Database Error", f"Could not load history:\n{error}")
            return

        for weight, height, bmi, category, recorded_at in records:
            self.tree.insert(
                "", "end", values=(recorded_at, weight, height, f"{bmi:.2f}", category)
            )


if __name__ == "__main__":
    app = BMIApp()
    app.mainloop()
