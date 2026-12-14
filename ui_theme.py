"""Shared UI theme — light / dark mode for CampusERP."""
from tkinter import ttk
import json
import os

try:
    from db_config import BASE_DIR
except Exception:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

THEME_PATH = os.path.join(BASE_DIR, ".theme.json")

LIGHT = {
    "PRIMARY": "#0b1f33",
    "PRIMARY_SOFT": "#132f4c",
    "SIDEBAR": "#0f2744",
    "ACCENT": "#2563eb",
    "ACCENT_SOFT": "#3b82f6",
    "SUCCESS": "#16a34a",
    "WARNING": "#d97706",
    "DANGER": "#dc2626",
    "BG": "#eef2f7",
    "CARD": "#ffffff",
    "TEXT": "#0f172a",
    "TEXT_MUTED": "#64748b",
    "BORDER": "#dbe3ef",
    "INPUT_BG": "#fffbeb",
    "TABLE_HEADER": "#0f2744",
    "HOVER": "#1e3a5f",
    "STATUS_BAR": "#1e293b",
    "STATUS_FG": "#94a3b8",
}

DARK = {
    "PRIMARY": "#0a0e17",
    "PRIMARY_SOFT": "#121826",
    "SIDEBAR": "#0d111a",
    "ACCENT": "#60a5fa",
    "ACCENT_SOFT": "#93c5fd",
    "SUCCESS": "#4ade80",
    "WARNING": "#fbbf24",
    "DANGER": "#f87171",
    "BG": "#0f1419",
    "CARD": "#1a2332",
    "TEXT": "#f1f5f9",
    "TEXT_MUTED": "#cbd5e1",
    "BORDER": "#334155",
    "INPUT_BG": "#1e293b",
    "TABLE_HEADER": "#1e293b",
    "HOVER": "#334155",
    "STATUS_BAR": "#0a0e17",
    "STATUS_FG": "#cbd5e1",
}

COLOR_NAMES = list(LIGHT.keys())

# module-level colors (default light, then load preference)
PRIMARY = LIGHT["PRIMARY"]
PRIMARY_SOFT = LIGHT["PRIMARY_SOFT"]
SIDEBAR = LIGHT["SIDEBAR"]
ACCENT = LIGHT["ACCENT"]
ACCENT_SOFT = LIGHT["ACCENT_SOFT"]
SUCCESS = LIGHT["SUCCESS"]
WARNING = LIGHT["WARNING"]
DANGER = LIGHT["DANGER"]
BG = LIGHT["BG"]
CARD = LIGHT["CARD"]
TEXT = LIGHT["TEXT"]
TEXT_MUTED = LIGHT["TEXT_MUTED"]
BORDER = LIGHT["BORDER"]
INPUT_BG = LIGHT["INPUT_BG"]
TABLE_HEADER = LIGHT["TABLE_HEADER"]
HOVER = LIGHT["HOVER"]
STATUS_BAR = LIGHT["STATUS_BAR"]
STATUS_FG = LIGHT["STATUS_FG"]

CURRENT_MODE = "light"

FONT_TITLE = ("Segoe UI", 17, "bold")
FONT_HEADING = ("Segoe UI", 13, "bold")
FONT_LABEL = ("Segoe UI", 11, "bold")
FONT_BODY = ("Segoe UI", 11)
FONT_BUTTON = ("Segoe UI", 11, "bold")
FONT_SMALL = ("Segoe UI", 10)
FONT_STAT = ("Segoe UI", 26, "bold")

try:
    import tkinter as tk
    _r = tk.Tk()
    _r.withdraw()
    _families = set(_r.tk.call("font", "families"))
    _r.destroy()
    if "Segoe UI" not in _families:
        face = "DejaVu Sans" if "DejaVu Sans" in _families else "TkDefaultFont"
        FONT_TITLE = (face, 17, "bold")
        FONT_HEADING = (face, 13, "bold")
        FONT_LABEL = (face, 11, "bold")
        FONT_BODY = (face, 11)
        FONT_BUTTON = (face, 11, "bold")
        FONT_SMALL = (face, 10)
        FONT_STAT = (face, 26, "bold")
except Exception:
    pass


def load_mode():
    try:
        if os.path.isfile(THEME_PATH):
            with open(THEME_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                mode = (data.get("mode") or "light").lower()
                return "dark" if mode == "dark" else "light"
    except Exception:
        pass
    return "light"


def save_mode(mode):
    try:
        with open(THEME_PATH, "w", encoding="utf-8") as f:
            json.dump({"mode": mode}, f)
    except Exception:
        pass


def apply_palette(mode=None):
    """Set module-level color variables for light or dark."""
    global CURRENT_MODE
    global PRIMARY, PRIMARY_SOFT, SIDEBAR, ACCENT, ACCENT_SOFT, SUCCESS, WARNING, DANGER
    global BG, CARD, TEXT, TEXT_MUTED, BORDER, INPUT_BG, TABLE_HEADER, HOVER, STATUS_BAR, STATUS_FG

    if mode is None:
        mode = load_mode()
    mode = "dark" if mode == "dark" else "light"
    CURRENT_MODE = mode
    palette = DARK if mode == "dark" else LIGHT
    PRIMARY = palette["PRIMARY"]
    PRIMARY_SOFT = palette["PRIMARY_SOFT"]
    SIDEBAR = palette["SIDEBAR"]
    ACCENT = palette["ACCENT"]
    ACCENT_SOFT = palette["ACCENT_SOFT"]
    SUCCESS = palette["SUCCESS"]
    WARNING = palette["WARNING"]
    DANGER = palette["DANGER"]
    BG = palette["BG"]
    CARD = palette["CARD"]
    TEXT = palette["TEXT"]
    TEXT_MUTED = palette["TEXT_MUTED"]
    BORDER = palette["BORDER"]
    INPUT_BG = palette["INPUT_BG"]
    TABLE_HEADER = palette["TABLE_HEADER"]
    HOVER = palette["HOVER"]
    STATUS_BAR = palette["STATUS_BAR"]
    STATUS_FG = palette["STATUS_FG"]
    return mode


def toggle_mode():
    new_mode = "light" if CURRENT_MODE == "dark" else "dark"
    apply_palette(new_mode)
    save_mode(new_mode)
    return new_mode


def refresh_module_colors(module_globals):
    """Copy current theme colors into another module's globals (e.g. Dashboard)."""
    for name in COLOR_NAMES:
        if name in module_globals or name in globals():
            module_globals[name] = globals()[name]


def apply_theme(root):
    """Apply ttk styles for Treeview, Combobox, etc. to match current palette."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure(
        "Treeview",
        background=CARD,
        foreground=TEXT,
        fieldbackground=CARD,
        rowheight=30,
        font=FONT_BODY,
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background=TABLE_HEADER,
        foreground="white",
        font=FONT_LABEL,
        relief="flat",
        padding=8,
    )
    style.map("Treeview.Heading", background=[("active", HOVER)])
    style.map(
        "Treeview",
        background=[("selected", ACCENT)],
        foreground=[("selected", "white")],
    )
    style.configure(
        "TCombobox",
        fieldbackground=INPUT_BG,
        background=CARD,
        foreground=TEXT,
        padding=5,
        font=FONT_BODY,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", INPUT_BG)],
        selectbackground=[("readonly", ACCENT)],
        foreground=[("readonly", TEXT)],
    )
    style.configure(
        "TScrollbar",
        background=BORDER,
        troughcolor=BG,
        borderwidth=0,
        arrowsize=14,
    )
    style.configure(
        "TRadiobutton",
        background=CARD,
        foreground=TEXT,
        font=FONT_BODY,
    )
    style.configure(
        "TCheckbutton",
        background=CARD,
        foreground=TEXT,
        font=FONT_BODY,
    )
    try:
        root.configure(bg=BG)
    except Exception:
        pass

    # Force readable text on inputs/labels (fixes dark-on-dark in dark mode)
    try:
        root.option_add("*Foreground", TEXT)
        root.option_add("*Background", BG)
        root.option_add("*Entry.Foreground", TEXT)
        root.option_add("*Entry.Background", INPUT_BG)
        root.option_add("*Entry.insertBackground", TEXT)  # cursor
        root.option_add("*Entry.selectBackground", ACCENT)
        root.option_add("*Entry.selectForeground", "#ffffff")
        root.option_add("*Text.Foreground", TEXT)
        root.option_add("*Text.Background", INPUT_BG)
        root.option_add("*Text.insertBackground", TEXT)
        root.option_add("*Text.selectBackground", ACCENT)
        root.option_add("*Label.Foreground", TEXT)
        root.option_add("*Button.Foreground", TEXT)
        root.option_add("*Listbox.Foreground", TEXT)
        root.option_add("*Listbox.Background", CARD)
        root.option_add("*Menu.Foreground", TEXT)
        root.option_add("*Menu.Background", CARD)
    except Exception:
        pass

    style.configure(
        "TEntry",
        fieldbackground=INPUT_BG,
        foreground=TEXT,
        insertcolor=TEXT,
    )
    style.map("TCombobox", foreground=[("readonly", TEXT), ("!disabled", TEXT)])
    return style


def polish_inputs(root):
    """Force readable fg/bg on Entry and Text (fixes dark mode typing invisible)."""
    def _walk(w):
        try:
            cls = w.winfo_class()
        except Exception:
            return
        try:
            if cls == "Entry":
                w.configure(
                    fg=TEXT,
                    bg=INPUT_BG,
                    insertbackground=TEXT,
                    disabledforeground=TEXT_MUTED,
                    readonlybackground=INPUT_BG,
                )
                # readonly state still needs fg
                try:
                    w.configure(state=w.cget("state"))
                except Exception:
                    pass
            elif cls == "Text":
                w.configure(
                    fg=TEXT,
                    bg=INPUT_BG,
                    insertbackground=TEXT,
                    selectbackground=ACCENT,
                    selectforeground="#ffffff",
                )
            elif cls == "Listbox":
                w.configure(fg=TEXT, bg=CARD, selectbackground=ACCENT, selectforeground="#ffffff")
            elif cls == "TCombobox":
                pass  # handled by ttk style
        except Exception:
            pass
        try:
            for ch in w.winfo_children():
                _walk(ch)
        except Exception:
            pass
    try:
        _walk(root)
    except Exception:
        pass


def make_card(parent, x, y, w, h):

    from tkinter import Frame
    f = Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
    f.place(x=x, y=y, width=w, height=h)
    return f


def theme_button_text():
    return "☀️  Light" if CURRENT_MODE == "dark" else "🌙  Dark"


# load saved preference at import
apply_palette(load_mode())


def bind_mousewheel(widget, target=None):
    """Enable mouse-wheel scrolling on a widget (Treeview, Canvas, Listbox, Text)."""
    tgt = target or widget

    def _on_mousewheel(event):
        try:
            if hasattr(tgt, "yview_scroll"):
                # Windows / mac delta
                if getattr(event, "num", None) == 4:
                    tgt.yview_scroll(-1, "units")
                elif getattr(event, "num", None) == 5:
                    tgt.yview_scroll(1, "units")
                else:
                    delta = int(-1 * (event.delta / 120)) if event.delta else 0
                    if delta:
                        tgt.yview_scroll(delta, "units")
        except Exception:
            pass

    widget.bind("<MouseWheel>", _on_mousewheel)      # Windows
    widget.bind("<Button-4>", _on_mousewheel)        # Linux up
    widget.bind("<Button-5>", _on_mousewheel)        # Linux down
    try:
        tgt.bind("<MouseWheel>", _on_mousewheel)
        tgt.bind("<Button-4>", _on_mousewheel)
        tgt.bind("<Button-5>", _on_mousewheel)
    except Exception:
        pass


def attach_password_toggle(parent, entry, x, y, width=34, height=28):
    """Place an eye button next to a password Entry to show/hide text.
    parent: widget to place button on; entry: Entry with show='*'
    Returns the toggle Button.
    """
    from tkinter import Button

    def _toggle():
        if entry.cget("show") == "*":
            entry.config(show="")
            btn.config(text="🙈")
        else:
            entry.config(show="*")
            btn.config(text="👁")

    btn = Button(
        parent,
        text="👁",
        command=_toggle,
        font=FONT_SMALL,
        bg=CARD,
        fg=TEXT,
        relief="flat",
        bd=0,
        cursor="hand2",
        activebackground=BORDER,
        activeforeground=TEXT,
    )
    btn.place(x=x, y=y, width=width, height=height)
    return btn



def pick_date(parent, textvariable=None, on_select=None, pattern="%d/%m/%Y"):
    """Simple calendar popup (no tkcalendar dependency).
    Sets textvariable or calls on_select(date_str).
    """
    import calendar as _cal
    from datetime import date as _date
    from tkinter import Toplevel, Frame, Label, Button, StringVar

    top = Toplevel(parent)
    top.title("Select Date")
    top.geometry("300x320")
    top.transient(parent)
    try:
        top.grab_set()
    except Exception:
        pass
    top.config(bg=CARD)

    today = _date.today()
    state = {"year": today.year, "month": today.month}

    hdr = Label(top, text="", font=FONT_HEADING, bg=CARD, fg=TEXT)
    hdr.pack(pady=8)
    grid = Frame(top, bg=CARD)
    grid.pack(padx=12, pady=4)

    def _apply(d):
        s = d.strftime(pattern)
        if textvariable is not None:
            textvariable.set(s)
        if on_select:
            on_select(s)
        top.destroy()

    def _draw():
        for w in grid.winfo_children():
            w.destroy()
        y, m = state["year"], state["month"]
        hdr.config(text=f"{_cal.month_name[m]} {y}")
        for i, day in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
            Label(grid, text=day, font=FONT_SMALL, bg=CARD, fg=TEXT_MUTED, width=3).grid(row=0, column=i)
        weeks = _cal.Calendar(firstweekday=0).monthdayscalendar(y, m)
        for r, week in enumerate(weeks, start=1):
            for c, day in enumerate(week):
                if day == 0:
                    Label(grid, text="", width=3, bg=CARD).grid(row=r, column=c)
                else:
                    d = _date(y, m, day)
                    Button(
                        grid, text=str(day), width=3, font=FONT_BODY,
                        bg=ACCENT if d == today else INPUT_BG, fg=TEXT if d != today else "white",
                        relief="flat", cursor="hand2",
                        command=lambda dd=d: _apply(dd),
                    ).grid(row=r, column=c, padx=1, pady=1)

    def _prev():
        if state["month"] == 1:
            state["month"] = 12
            state["year"] -= 1
        else:
            state["month"] -= 1
        _draw()

    def _next():
        if state["month"] == 12:
            state["month"] = 1
            state["year"] += 1
        else:
            state["month"] += 1
        _draw()

    nav = Frame(top, bg=CARD)
    nav.pack(pady=4)
    Button(nav, text="◀", command=_prev, font=FONT_BUTTON, bg=BORDER, fg=TEXT,
           relief="flat", cursor="hand2", width=4).pack(side="left", padx=8)
    Button(nav, text="▶", command=_next, font=FONT_BUTTON, bg=BORDER, fg=TEXT,
           relief="flat", cursor="hand2", width=4).pack(side="left", padx=8)
    Button(top, text="Today", command=lambda: _apply(today), font=FONT_BUTTON,
           bg=SUCCESS, fg="white", relief="flat", cursor="hand2").pack(pady=6)
    _draw()
    return top


def attach_date_picker(parent, entry_or_var, x, y, pattern="%d/%m/%Y"):
    """Place a 📅 button that opens pick_date. entry_or_var can be Entry or StringVar."""
    from tkinter import Button, StringVar

    def _open():
        if hasattr(entry_or_var, "get") and not isinstance(entry_or_var, StringVar):
            # Entry widget — use its textvariable if any, else set via delete/insert
            var = StringVar(value=entry_or_var.get())
            def _set(s):
                entry_or_var.delete(0, "end")
                entry_or_var.insert(0, s)
            pick_date(parent, textvariable=var, on_select=_set, pattern=pattern)
        else:
            pick_date(parent, textvariable=entry_or_var, pattern=pattern)

    btn = Button(
        parent, text="📅", command=_open, font=FONT_BUTTON,
        bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2",
    )
    btn.place(x=x, y=y, width=36, height=30)
    return btn



def validate_min_age(dob_str, min_years=16):
    """Parse DOB (dd/mm/yyyy or mm/dd/yyyy or yyyy-mm-dd). Return (ok, message)."""
    from datetime import date, datetime
    s = (dob_str or "").strip()
    if not s:
        return False, "Date of Birth is required"
    parsed = None
    for fmt in ("%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            parsed = datetime.strptime(s, fmt).date()
            break
        except ValueError:
            continue
    if parsed is None:
        return False, "Invalid D.O.B format. Use dd/mm/yyyy"
    today = date.today()
    if parsed > today:
        return False, "Date of Birth cannot be in the future"
    age = today.year - parsed.year - ((today.month, today.day) < (parsed.month, parsed.day))
    if age < min_years:
        return False, f"Minimum age is {min_years} years (current age: {age})"
    if age > 100:
        return False, "Please enter a valid Date of Birth"
    return True, str(age)
