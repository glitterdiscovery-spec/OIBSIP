import tkinter as tk
from tkinter import messagebox
import string
import secrets
import pyperclip

class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Secure Password Generator")
        self.root.geometry("450x650")
        self.root.configure(padx=20, pady=20)
        
        self.history = []
        
        # --- Variables ---
        self.length_var = tk.IntVar(value=12)
        self.use_upper = tk.BooleanVar(value=True)
        self.use_lower = tk.BooleanVar(value=True)
        self.use_nums = tk.BooleanVar(value=True)
        self.use_syms = tk.BooleanVar(value=True)
        self.exclude_ambiguous = tk.BooleanVar(value=False)
        
        self.create_widgets()

    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="Password Generator", font=("Helvetica", 18, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Length
        length_frame = tk.Frame(self.root)
        length_frame.pack(fill="x", pady=5)
        tk.Label(length_frame, text="Password Length:").pack(side="left")
        
        length_spinbox = tk.Spinbox(length_frame, from_=4, to=128, textvariable=self.length_var, width=5)
        length_spinbox.pack(side="right")
        
        # Options Frame
        options_frame = tk.LabelFrame(self.root, text="Options", padx=10, pady=10)
        options_frame.pack(fill="x", pady=10)
        
        tk.Checkbutton(options_frame, text="Uppercase (A-Z)", variable=self.use_upper).pack(anchor="w")
        tk.Checkbutton(options_frame, text="Lowercase (a-z)", variable=self.use_lower).pack(anchor="w")
        tk.Checkbutton(options_frame, text="Numbers (0-9)", variable=self.use_nums).pack(anchor="w")
        tk.Checkbutton(options_frame, text="Symbols (!@#...)", variable=self.use_syms).pack(anchor="w")
        tk.Checkbutton(options_frame, text="Exclude Ambiguous (0, O, l, 1, I)", variable=self.exclude_ambiguous).pack(anchor="w", pady=(10, 0))
        
        # Generate Button
        generate_btn = tk.Button(self.root, text="Generate Password", font=("Helvetica", 12, "bold"), bg="#4CAF50", fg="white", command=self.generate_password)
        generate_btn.pack(pady=15, fill="x")
        
        # Output Field
        self.output_entry = tk.Entry(self.root, font=("Courier", 14), justify="center", state="readonly")
        self.output_entry.pack(fill="x", pady=5)
        
        # Copy Button
        copy_btn = tk.Button(self.root, text="Copy to Clipboard", command=self.copy_to_clipboard)
        copy_btn.pack(pady=5)
        
        # Strength Indicator
        self.strength_label = tk.Label(self.root, text="Strength: -", font=("Helvetica", 10, "bold"))
        self.strength_label.pack(pady=5)
        
        # History Frame
        history_frame = tk.LabelFrame(self.root, text="Last 5 Passwords (Session Only)", padx=10, pady=10)
        history_frame.pack(fill="both", expand=True, pady=10)
        
        self.history_listbox = tk.Listbox(history_frame, font=("Courier", 10))
        self.history_listbox.pack(fill="both", expand=True)

    def generate_password(self):
        length = self.length_var.get()
        if length < 4:
            messagebox.showwarning("Warning", "Password length must be at least 4.")
            return

        upper_chars = string.ascii_uppercase
        lower_chars = string.ascii_lowercase
        num_chars = string.digits
        sym_chars = string.punctuation

        ambiguous = set("0Ol1I")

        if self.exclude_ambiguous.get():
            upper_chars = "".join([c for c in upper_chars if c not in ambiguous])
            lower_chars = "".join([c for c in lower_chars if c not in ambiguous])
            num_chars = "".join([c for c in num_chars if c not in ambiguous])
            sym_chars = "".join([c for c in sym_chars if c not in ambiguous])

        pool = ""
        guaranteed = []

        if self.use_upper.get():
            pool += upper_chars
            if upper_chars:
                guaranteed.append(secrets.choice(upper_chars))
        if self.use_lower.get():
            pool += lower_chars
            if lower_chars:
                guaranteed.append(secrets.choice(lower_chars))
        if self.use_nums.get():
            pool += num_chars
            if num_chars:
                guaranteed.append(secrets.choice(num_chars))
        if self.use_syms.get():
            pool += sym_chars
            if sym_chars:
                guaranteed.append(secrets.choice(sym_chars))

        if not pool:
            messagebox.showerror("Error", "You must select at least one character type.")
            return

        # Generate the rest
        remaining_length = length - len(guaranteed)
        if remaining_length < 0:
            messagebox.showerror("Error", "Length is too short to guarantee all selected character types.")
            return

        rest = [secrets.choice(pool) for _ in range(remaining_length)]
        
        password_list = guaranteed + rest
        
        # Shuffle using secrets (secrets doesn't have a direct shuffle, so we do it manually)
        # Using Fisher-Yates shuffle with secrets
        for i in range(len(password_list) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            password_list[i], password_list[j] = password_list[j], password_list[i]

        final_password = "".join(password_list)
        
        # Display output
        self.output_entry.config(state="normal")
        self.output_entry.delete(0, tk.END)
        self.output_entry.insert(0, final_password)
        self.output_entry.config(state="readonly")
        
        # Update Strength
        self.update_strength(final_password)
        
        # Update History
        self.add_to_history(final_password)

    def update_strength(self, password):
        length = len(password)
        types_used = 0
        if any(c in string.ascii_lowercase for c in password): types_used += 1
        if any(c in string.ascii_uppercase for c in password): types_used += 1
        if any(c in string.digits for c in password): types_used += 1
        if any(c in string.punctuation for c in password): types_used += 1

        if length < 8 or types_used <= 1:
            strength_text = "🔴 Weak"
            color = "red"
        elif length < 12 or types_used == 2:
            strength_text = "🟡 Medium"
            color = "#FFA500" # Orange/Medium
        else:
            strength_text = "🟢 Strong"
            color = "green"

        self.strength_label.config(text=f"Strength: {strength_text}", fg=color)

    def add_to_history(self, password):
        self.history.insert(0, password)
        if len(self.history) > 5:
            self.history.pop()
            
        self.history_listbox.delete(0, tk.END)
        for p in self.history:
            self.history_listbox.insert(tk.END, p)

    def copy_to_clipboard(self):
        password = self.output_entry.get()
        if password:
            try:
                pyperclip.copy(password)
                messagebox.showinfo("Success", "Password copied to clipboard!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to copy to clipboard: {e}")
        else:
            messagebox.showwarning("Warning", "No password generated yet to copy.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
