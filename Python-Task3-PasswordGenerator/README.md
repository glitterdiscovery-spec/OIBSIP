# Password Generator

A secure, GUI-based random password generator built in Python using the `tkinter` and `secrets` modules.

## Features

- **Tkinter GUI**: Easy-to-use graphical interface.
- **Customizable Length**: Choose a password length from 4 to 128 characters.
- **Character Options**: Checkboxes to include Uppercase, Lowercase, Numbers, and Symbols.
- **Secure Generation**: Uses Python's cryptographically secure `secrets` module instead of `random`.
- **Character Guarantee**: Ensures at least one character of each selected type is included in the password.
- **Ambiguous Character Filter**: Option to exclude easily confused characters (like `0, O, l, 1, I`).
- **Strength Indicator**: Real-time evaluation of password complexity based on length and character variety (Weak, Medium, Strong).
- **Clipboard Integration**: One-click "Copy to Clipboard" functionality powered by `pyperclip`.
- **Session History**: Keeps track of the last 5 passwords generated during the current session (cleared on exit for security).

## Requirements

- Python 3.x
- `pyperclip` module

To install the required module, run:
```bash
pip install pyperclip
```

## Usage

1. Run the application:
```bash
python password_generator.py
```
2. Adjust your desired password settings.
3. Click **Generate Password**.
4. Use the **Copy to Clipboard** button to copy your new password!
