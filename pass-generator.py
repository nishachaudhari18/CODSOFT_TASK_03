"""
Python Internship - Task 3
Password Generator (Tkinter + SQLite)

A desktop password generator that lets a user pick which character types
to include, generate a cryptographically secure password of a chosen
length, see its strength, show/hide/copy it, and save it (with a
username) to a local SQLite database.
"""

import string
import secrets
import sqlite3
from tkinter import *
from tkinter import messagebox

# ============================================================
# CONSTANTS
# ============================================================
DB_NAME = "users.db"

# --- Theme: Dark Navy + Yellow Accent -----------------------
COLOR_BG_MAIN = "#0B132B"        # main window background
COLOR_CARD_BG = "#1C2541"        # card / section background
COLOR_INPUT_BG = "#242F4E"       # input fields, unfilled meter segments
COLOR_BORDER = "#2E3B5E"         # subtle card border

COLOR_ACCENT = "#FFC107"         # primary yellow accent
COLOR_ACCENT_HOVER = "#FFCA28"

COLOR_TEXT_LIGHT = "#F2F4F8"     # main readable text
COLOR_TEXT_MUTED = "#8892B0"     # secondary / helper text
COLOR_TEXT_ON_ACCENT = "#0B132B"  # dark text on yellow buttons

# Strength meter colors (kept to a small, meaningful palette)
COLOR_WEAK = "#FF5252"
COLOR_MEDIUM = "#FFA726"
COLOR_STRONG = "#FFD60A"
COLOR_VERY_STRONG = "#4CAF50"

FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_SUBTITLE = ("Segoe UI", 10)
FONT_CARD_TITLE = ("Segoe UI", 11, "bold")
FONT_LABEL = ("Segoe UI", 10)
FONT_ENTRY = ("Segoe UI", 11)
FONT_PASSWORD = ("Consolas", 13, "bold")
FONT_BUTTON = ("Segoe UI", 10, "bold")
FONT_BUTTON_PRIMARY = ("Segoe UI", 11, "bold")

SPECIAL_CHARACTERS = "!@#$%^&*"


# ============================================================
# PASSWORD GENERATOR APPLICATION
# ============================================================
class PasswordGeneratorApp:
    """Main application: builds the UI and handles all user actions."""

    def __init__(self, root):
        self.root = root
        self._configure_window()
        self._initialize_database()

        # ---- Application state (Tkinter variables) ----
        self.username_var = StringVar()
        self.length_var = IntVar(value=12)
        self.length_display_var = StringVar(value="Password Length: 12")
        self.password_var = StringVar()        # the real generated password
        self.display_var = StringVar()         # what the entry actually shows
        self.show_password_var = BooleanVar(value=False)
        self.strength_text_var = StringVar(value="Strength: -")

        self.use_upper = BooleanVar(value=True)
        self.use_lower = BooleanVar(value=True)
        self.use_numbers = BooleanVar(value=True)
        self.use_special = BooleanVar(value=True)

        self.strength_segments = []  # small colored blocks for the meter

        self._build_ui()
        self._center_window()

    # ------------------------------------------------------------
    # Window setup
    # ------------------------------------------------------------
    def _configure_window(self):
        self.root.title("Password Generator - Python Internship Task 3")
        self.root.configure(bg=COLOR_BG_MAIN)
        self.root.resizable(False, False)

    def _center_window(self):
        """Size the window to fit its content, then center it on screen."""
        self.root.update_idletasks()
        width = self.root.winfo_reqwidth()
        height = self.root.winfo_reqheight()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = max((screen_w - width) // 2, 0)
        y = max((screen_h - height) // 2, 0)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    # ------------------------------------------------------------
    # Database
    # ------------------------------------------------------------
    def _initialize_database(self):
        """Create the database/table automatically if it doesn't exist yet.
        Schema matches the original project exactly, so any existing
        users.db file keeps working."""
        conn = sqlite3.connect(DB_NAME)
        try:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS users ("
                "Username TEXT NOT NULL, "
                "GeneratedPassword TEXT NOT NULL"
                ")"
            )
            conn.commit()
        finally:
            conn.close()

    # ------------------------------------------------------------
    # UI construction helpers
    # ------------------------------------------------------------
    def _make_card(self, parent, title_text):
        """Create a themed 'card' section and return its inner content
        frame, ready for child widgets to be packed into."""
        card = Frame(parent, bg=COLOR_CARD_BG, highlightthickness=1,
                     highlightbackground=COLOR_BORDER, highlightcolor=COLOR_BORDER)
        card.pack(fill=X, pady=(0, 14))

        inner = Frame(card, bg=COLOR_CARD_BG, padx=18, pady=14)
        inner.pack(fill=BOTH, expand=True)

        if title_text:
            Label(inner, text=title_text, font=FONT_CARD_TITLE,
                  bg=COLOR_CARD_BG, fg=COLOR_ACCENT, anchor="w").pack(
                fill=X, pady=(0, 10))
        return inner

    def _make_button(self, parent, text, command, bg, fg, border=None,
                      font=None, padx=16, pady=8):
        """Create a themed, flat, hover-enabled button."""
        btn = Button(
            parent, text=text, command=command, font=font or FONT_BUTTON,
            bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
            relief=FLAT, bd=0, cursor="hand2", padx=padx, pady=pady,
        )
        if border:
            btn.configure(highlightthickness=1, highlightbackground=border,
                          highlightcolor=border)
        hover_bg = COLOR_ACCENT_HOVER if bg == COLOR_ACCENT else bg
        btn.bind("<Enter>", lambda _e, b=btn, c=hover_bg: b.configure(bg=c))
        btn.bind("<Leave>", lambda _e, b=btn, c=bg: b.configure(bg=c))
        return btn

    # ------------------------------------------------------------
    def _build_ui(self):
        outer = Frame(self.root, bg=COLOR_BG_MAIN, padx=24, pady=20)
        outer.pack(fill=BOTH, expand=True)

        self._build_header(outer)
        self._build_user_info_card(outer)
        self._build_password_settings_card(outer)
        self._build_generated_password_card(outer)
        self._build_strength_card(outer)
        self._build_action_buttons(outer)

    def _build_header(self, parent):
        Label(parent, text="Password Generator", font=FONT_TITLE,
              bg=COLOR_BG_MAIN, fg=COLOR_ACCENT).pack(anchor="w")
        Label(parent, text="Create secure and customizable passwords",
              font=FONT_SUBTITLE, bg=COLOR_BG_MAIN, fg=COLOR_TEXT_MUTED).pack(
            anchor="w", pady=(2, 16))

    def _build_user_info_card(self, parent):
        card = self._make_card(parent, "User Information")
        Label(card, text="Username", font=FONT_LABEL, bg=COLOR_CARD_BG,
              fg=COLOR_TEXT_LIGHT).pack(anchor="w")
        self.username_entry = Entry(
            card, textvariable=self.username_var, font=FONT_ENTRY,
            bg=COLOR_INPUT_BG, fg=COLOR_TEXT_LIGHT, insertbackground=COLOR_TEXT_LIGHT,
            relief=FLAT, highlightthickness=1, highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_ACCENT,
        )
        self.username_entry.pack(fill=X, ipady=6, pady=(4, 0))
        self.username_entry.focus_set()

    def _build_password_settings_card(self, parent):
        card = self._make_card(parent, "Password Settings")

        Label(card, textvariable=self.length_display_var, font=FONT_LABEL,
              bg=COLOR_CARD_BG, fg=COLOR_TEXT_LIGHT).pack(anchor="w")
        Scale(
            card, from_=6, to=32, orient=HORIZONTAL, variable=self.length_var,
            command=self._on_length_change, showvalue=0, length=300,
            bg=COLOR_CARD_BG, fg=COLOR_ACCENT, troughcolor=COLOR_INPUT_BG,
            highlightthickness=0, bd=0, activebackground=COLOR_ACCENT,
        ).pack(fill=X, pady=(2, 12))

        Label(card, text="Character Types", font=FONT_LABEL, bg=COLOR_CARD_BG,
              fg=COLOR_TEXT_LIGHT).pack(anchor="w", pady=(0, 4))

        checks_frame = Frame(card, bg=COLOR_CARD_BG)
        checks_frame.pack(fill=X)

        options = [
            ("Uppercase Letters (A-Z)", self.use_upper),
            ("Lowercase Letters (a-z)", self.use_lower),
            ("Numbers (0-9)", self.use_numbers),
            ("Special Characters (!@#$%^&*)", self.use_special),
        ]
        for i, (label_text, var) in enumerate(options):
            row, col = divmod(i, 2)
            Checkbutton(
                checks_frame, text=label_text, variable=var, font=FONT_LABEL,
                bg=COLOR_CARD_BG, fg=COLOR_TEXT_LIGHT, activebackground=COLOR_CARD_BG,
                activeforeground=COLOR_TEXT_LIGHT, selectcolor=COLOR_INPUT_BG,
                highlightthickness=0, bd=0, anchor="w",
            ).grid(row=row, column=col, sticky="w", padx=(0, 10), pady=3)

    def _build_generated_password_card(self, parent):
        card = self._make_card(parent, "Generated Password")

        entry_row = Frame(card, bg=COLOR_CARD_BG)
        entry_row.pack(fill=X)

        self.password_entry = Entry(
            entry_row, textvariable=self.display_var, font=FONT_PASSWORD,
            bg=COLOR_INPUT_BG, fg=COLOR_ACCENT, insertbackground=COLOR_ACCENT,
            relief=FLAT, state="readonly", readonlybackground=COLOR_INPUT_BG,
            highlightthickness=1, highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_ACCENT, justify=CENTER,
        )
        self.password_entry.pack(side=LEFT, fill=X, expand=True, ipady=8)

        self.show_hide_btn = self._make_button(
            entry_row, "Show", self.toggle_show_password,
            COLOR_CARD_BG, COLOR_ACCENT, border=COLOR_ACCENT, padx=10, pady=6,
        )
        self.show_hide_btn.pack(side=LEFT, padx=(8, 0))

        button_row = Frame(card, bg=COLOR_CARD_BG)
        button_row.pack(fill=X, pady=(12, 0))

        generate_btn = self._make_button(
            button_row, "GENERATE PASSWORD", self.generate_password,
            COLOR_ACCENT, COLOR_TEXT_ON_ACCENT, font=FONT_BUTTON_PRIMARY,
            padx=18, pady=10,
        )
        generate_btn.pack(side=LEFT, fill=X, expand=True)

        copy_btn = self._make_button(
            button_row, "Copy Password", self.copy_password,
            COLOR_CARD_BG, COLOR_ACCENT, border=COLOR_ACCENT, padx=14, pady=10,
        )
        copy_btn.pack(side=LEFT, padx=(8, 0))

    def _build_strength_card(self, parent):
        card = self._make_card(parent, "Password Strength")

        self.strength_label = Label(
            card, textvariable=self.strength_text_var, font=FONT_LABEL,
            bg=COLOR_CARD_BG, fg=COLOR_TEXT_MUTED,
        )
        self.strength_label.pack(anchor="w")

        meter_frame = Frame(card, bg=COLOR_CARD_BG)
        meter_frame.pack(anchor="w", pady=(8, 0))
        for _ in range(4):
            segment = Frame(meter_frame, bg=COLOR_INPUT_BG, width=60, height=8)
            segment.pack(side=LEFT, padx=(0, 6))
            self.strength_segments.append(segment)

    def _build_action_buttons(self, parent):
        row = Frame(parent, bg=COLOR_BG_MAIN)
        row.pack(fill=X, pady=(4, 0))

        save_btn = self._make_button(
            row, "SAVE / ACCEPT", self.save_password,
            COLOR_CARD_BG, COLOR_ACCENT, border=COLOR_ACCENT,
            font=FONT_BUTTON_PRIMARY, padx=16, pady=10,
        )
        save_btn.pack(side=LEFT, fill=X, expand=True, padx=(0, 8))

        reset_btn = self._make_button(
            row, "RESET", self.reset_fields,
            COLOR_CARD_BG, COLOR_TEXT_LIGHT, border=COLOR_BORDER,
            font=FONT_BUTTON_PRIMARY, padx=16, pady=10,
        )
        reset_btn.pack(side=LEFT, fill=X, expand=True)

    # ------------------------------------------------------------
    # Password length slider
    # ------------------------------------------------------------
    def _on_length_change(self, value):
        length = int(float(value))
        self.length_display_var.set(f"Password Length: {length}")

    # ------------------------------------------------------------
    # Password generation (secure, using the 'secrets' module)
    # ------------------------------------------------------------
    def generate_password(self):
        try:
            # Slider already restricts this to 6-32, but clamp defensively
            # in case anything ever sets length_var out of range.
            length = max(6, min(32, self.length_var.get()))

            categories = []
            if self.use_upper.get():
                categories.append(string.ascii_uppercase)
            if self.use_lower.get():
                categories.append(string.ascii_lowercase)
            if self.use_numbers.get():
                categories.append(string.digits)
            if self.use_special.get():
                categories.append(SPECIAL_CHARACTERS)

            if not categories:
                messagebox.showerror(
                    "No Character Type Selected",
                    "Please select at least one character type "
                    "(uppercase, lowercase, numbers, or special characters).",
                )
                return

            if length < len(categories):
                messagebox.showerror(
                    "Password Too Short",
                    f"Password length must be at least {len(categories)} to "
                    f"include every selected character type.",
                )
                return

            rng = secrets.SystemRandom()  # cryptographically secure RNG

            # Guarantee at least one character from each selected category.
            password_chars = [rng.choice(category) for category in categories]

            # Fill the rest randomly from the combined pool of selected types.
            combined_pool = "".join(categories)
            remaining = length - len(password_chars)
            password_chars += [rng.choice(combined_pool) for _ in range(remaining)]

            # Shuffle so the guaranteed characters aren't always first.
            rng.shuffle(password_chars)
            password = "".join(password_chars)

            self.password_var.set(password)
            self._refresh_password_display()
            self._update_strength(password)

        except Exception as exc:
            messagebox.showerror("Unexpected Error",
                                  f"Could not generate password: {exc}")

    # ------------------------------------------------------------
    # Show / hide password
    # ------------------------------------------------------------
    def _refresh_password_display(self):
        password = self.password_var.get()
        if self.show_password_var.get():
            self.display_var.set(password)
        else:
            self.display_var.set("\u2022" * len(password))

    def toggle_show_password(self):
        self.show_password_var.set(not self.show_password_var.get())
        self._refresh_password_display()
        self.show_hide_btn.configure(
            text="Hide" if self.show_password_var.get() else "Show"
        )

    # ------------------------------------------------------------
    # Copy to clipboard
    # ------------------------------------------------------------
    def copy_password(self):
        password = self.password_var.get()
        if not password:
            messagebox.showwarning("Nothing to Copy",
                                    "Generate a password first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(password)
        self.root.update()  # keeps the clipboard contents after focus changes
        messagebox.showinfo("Copied", "Password copied to clipboard!")

    # ------------------------------------------------------------
    # Password strength
    # ------------------------------------------------------------
    def _calculate_strength(self, password):
        """Return (label, color) based on length and character variety."""
        if not password:
            return "-", None

        length = len(password)
        variety = sum([
            any(c.isupper() for c in password),
            any(c.islower() for c in password),
            any(c.isdigit() for c in password),
            any(not c.isalnum() for c in password),
        ])

        score = variety
        if length >= 8:
            score += 1
        if length >= 12:
            score += 1
        if length >= 16:
            score += 1

        if score <= 2:
            return "Weak", COLOR_WEAK
        elif score <= 4:
            return "Medium", COLOR_MEDIUM
        elif score <= 6:
            return "Strong", COLOR_STRONG
        else:
            return "Very Strong", COLOR_VERY_STRONG

    def _update_strength(self, password):
        label, color = self._calculate_strength(password)
        self.strength_text_var.set(f"Strength: {label}")
        self.strength_label.configure(fg=color or COLOR_TEXT_MUTED)

        level_map = {"Weak": 1, "Medium": 2, "Strong": 3, "Very Strong": 4}
        lit_segments = level_map.get(label, 0)
        for i, segment in enumerate(self.strength_segments):
            segment.configure(bg=color if i < lit_segments else COLOR_INPUT_BG)

    # ------------------------------------------------------------
    # Save / Accept
    # ------------------------------------------------------------
    def save_password(self):
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username:
            messagebox.showerror("Missing Username", "Username cannot be empty.")
            return

        if not password:
            messagebox.showerror("No Password", "Please generate a password first.")
            return

        conn = None
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            # Parameterized query: never build SQL with string formatting.
            cursor.execute("SELECT 1 FROM users WHERE Username = ?", (username,))
            if cursor.fetchone():
                messagebox.showerror(
                    "Username Already Exists",
                    "Username already exists. Please choose another username.",
                )
                return

            cursor.execute(
                "INSERT INTO users (Username, GeneratedPassword) VALUES (?, ?)",
                (username, password),
            )
            conn.commit()
            messagebox.showinfo("Success", "Password saved successfully!")

        except sqlite3.Error as exc:
            messagebox.showerror("Database Error",
                                  f"Could not save password: {exc}")
        finally:
            if conn is not None:
                conn.close()

    # ------------------------------------------------------------
    # Reset
    # ------------------------------------------------------------
    def reset_fields(self):
        self.username_var.set("")
        self.length_var.set(12)
        self.length_display_var.set("Password Length: 12")
        self.password_var.set("")
        self.display_var.set("")
        self.show_password_var.set(False)
        self.show_hide_btn.configure(text="Show")

        self.use_upper.set(True)
        self.use_lower.set(True)
        self.use_numbers.set(True)
        self.use_special.set(True)

        self._update_strength("")
        self.username_entry.focus_set()


# ============================================================
# ENTRY POINT
# ============================================================
if __name__ == "__main__":
    root = Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
