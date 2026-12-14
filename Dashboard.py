from tkinter import *
from tkinter import ttk, messagebox
import tkinter as tk
import os
import sys
import subprocess
from datetime import datetime
from db_config import get_connection, ensure_tables, BASE_DIR
from session import load_session, clear_session
from ui_theme import (
    apply_theme, polish_inputs, PRIMARY, SIDEBAR, ACCENT, SUCCESS, WARNING, DANGER, BG, CARD,
    TEXT, TEXT_MUTED, BORDER, FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_BUTTON,
    FONT_SMALL, FONT_STAT, FONT_LABEL, HOVER, theme_button_text, toggle_mode,
    refresh_module_colors, CURRENT_MODE
)
import ui_theme

# Pillow is optional (only used for logo)
try:
    from PIL import Image, ImageTk # type: ignore
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


class RMS:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Faculty Portal")
        self.root.geometry("1280x720+20+10")
        self.root.minsize(1100, 650)
        self.root.config(bg=BG)
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        ensure_tables()
        apply_theme(self.root)
        polish_inputs(self.root)

        self.session = load_session() or {}
        role = (self.session.get("role") or "faculty").lower()
        if role == "student":
            messagebox.showerror(
                "Access Denied",
                "Student accounts must use the Student Portal.",
                parent=self.root,
            )
            self.root.after(100, self.root.destroy)
            return

        self.active_nav = None
        self.nav_buttons = {}
        self.stat_labels = {}

        # ========== TOP BAR ==========
        top = Frame(self.root, bg=PRIMARY, height=56)
        top.place(x=0, y=0, relwidth=1, height=56)

        self.logo = None
        if HAS_PIL:
            logo_path = os.path.join(BASE_DIR, "images", "logo_p.png")
            try:
                try:
                    resample = Image.Resampling.LANCZOS
                except AttributeError:
                    resample = Image.LANCZOS
                img = Image.open(logo_path).resize((32, 32), resample)
                self.logo = ImageTk.PhotoImage(img)
            except Exception:
                self.logo = None

        Label(
            top, text="  CampusERP", image=self.logo, compound=LEFT,
            font=FONT_TITLE, bg=PRIMARY, fg="white"
        ).pack(side=LEFT, padx=16)

        self.lbl_clock = Label(top, text="", font=FONT_SMALL, bg=PRIMARY, fg="#94a3b8")
        self.lbl_clock.pack(side=RIGHT, padx=20)
        self._tick_clock()

        faculty_name = (self.session.get("f_name") or "Faculty")
        Label(top, text=faculty_name, font=FONT_BODY, bg=PRIMARY, fg="#cbd5e1").pack(side=RIGHT, padx=8)
        self.btn_theme = Button(
            top, text=theme_button_text(), command=self.toggle_theme,
            font=FONT_SMALL, bg=PRIMARY, fg="#e2e8f0", relief="flat", bd=0,
            activebackground=HOVER, activeforeground="white", cursor="hand2"
        )
        self.btn_theme.pack(side=RIGHT, padx=8)

        # ========== SIDEBAR ==========
        self.sidebar = Frame(self.root, bg=SIDEBAR, width=220)
        self.sidebar.place(x=0, y=56, width=220, relheight=1)

        Label(
            self.sidebar, text="MAIN MENU", font=FONT_SMALL,
            bg=SIDEBAR, fg="#64748b", anchor="w"
        ).place(x=20, y=16)

        nav_items = [
            ("home", "🏠  Dashboard", self.show_home),
            ("course", "📚  Courses", self.add_course),
            ("student", "👨‍🎓  Students", self.add_student),
            ("result", "📝  Results", self.add_result),
            ("report", "📊  View Results", self.add_report),
            ("attendance", "✅  Attendance", self.add_attendance),
            ("view_att", "📅  Attendance Log", self.open_attendance_report),
        ]
        y = 48
        for key, text, cmd in nav_items:
            btn = Button(
                self.sidebar, text=text, anchor="w",
                font=FONT_BUTTON, bg=SIDEBAR, fg="#e2e8f0",
                activebackground=HOVER,
                activeforeground="white", relief="flat", bd=0,
                cursor="hand2", padx=16,
                command=lambda c=cmd, k=key: self._nav(k, c),
            )
            btn.place(x=8, y=y, width=204, height=40)
            self.nav_buttons[key] = btn
            y += 44

        Frame(self.sidebar, bg="#1e3a5f", height=1).place(x=16, y=y + 12, width=188)
        Button(
            self.sidebar, text="🚪  Logout", anchor="w",
            font=FONT_BUTTON, bg=SIDEBAR, fg="#fbbf24",
            activebackground="#1e3a5f", activeforeground="white",
            relief="flat", bd=0, cursor="hand2", padx=16, command=self.logout
        ).place(x=8, y=y + 28, width=204, height=40)
        Button(
            self.sidebar, text="✖  Exit", anchor="w",
            font=FONT_BUTTON, bg=SIDEBAR, fg="#f87171",
            activebackground="#1e3a5f", activeforeground="white",
            relief="flat", bd=0, cursor="hand2", padx=16, command=self.exit_
        ).place(x=8, y=y + 72, width=204, height=40)

        # ========== MAIN CONTENT ==========
        self.content = Frame(self.root, bg=BG)
        self.content.place(x=220, y=56, relwidth=1, relheight=1)

        self.status = Label(
            self.root, text=" Ready", anchor="w",
            font=FONT_SMALL, bg="#1e293b", fg="#94a3b8", padx=12
        )
        self.status.place(x=220, rely=1, relwidth=1, height=26, y=-26)

        self.show_home()
        self._set_active("home")

    def _tick_clock(self):
        try:
            self.lbl_clock.config(text=datetime.now().strftime("%a, %d %b %Y  •  %I:%M %p"))
            self.root.after(30000, self._tick_clock)
        except Exception:
            pass

    def _set_status(self, msg):
        try:
            self.status.config(text=f" {msg}")
        except Exception:
            pass

    def _set_active(self, key):
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.config(bg=ACCENT, fg="white")
            else:
                btn.config(bg=SIDEBAR, fg="#e2e8f0")
        self.active_nav = key

    def _nav(self, key, cmd):
        self._set_active(key)
        cmd()

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()
        self.stat_labels = {}

    def show_home(self):
        self._clear_content()
        self._set_active("home")
        self._set_status("Dashboard — overview of your campus data")

        Label(
            self.content, text="Dashboard Overview",
            font=FONT_TITLE, bg=BG, fg=TEXT, anchor="w"
        ).place(x=28, y=16)
        Label(
            self.content,
            text="",
            font=FONT_BODY, bg=BG, fg=TEXT_MUTED, anchor="w"
        ).place(x=28, y=48)

        self.stat_labels = {}
        # evenly spaced clickable stat cards
        stats = [
            ("courses", "📚", "Total Courses", ACCENT, self.browse_courses),
            ("students", "👨‍🎓", "Total Students", "#8b5cf6", self.browse_students),
        ]
        card_w, card_h, gap, start_x, start_y = 260, 120, 28, 36, 88
        for i, (key, icon, title, color, cmd) in enumerate(stats):
            x = start_x + i * (card_w + gap)
            card = Frame(
                self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1,
                cursor="hand2"
            )
            card.place(x=x, y=start_y, width=card_w, height=card_h)
            Frame(card, bg=color, width=6).place(x=0, y=0, relheight=1)
            Label(card, text=icon, font=("Segoe UI", 22), bg=CARD, fg=TEXT).place(x=20, y=14)
            Label(card, text=title, font=FONT_SMALL, bg=CARD, fg=TEXT_MUTED).place(x=20, y=56)
            lbl = Label(card, text="—", font=FONT_STAT, bg=CARD, fg=TEXT)
            lbl.place(x=20, y=76)
            Label(
                card, text="", font=FONT_SMALL, bg=CARD, fg=ACCENT
            ).place(x=140, y=90)
            self.stat_labels[key] = lbl

            def _bind_click(widget, command=cmd):
                widget.bind("<Button-1>", lambda e, c=command: c())
                for ch in widget.winfo_children():
                    _bind_click(ch, command)

            _bind_click(card, cmd)

        Label(
            self.content, text="Quick Actions",
            font=FONT_HEADING, bg=BG, fg=TEXT, anchor="w"
        ).place(x=36, y=230)

        # unique actions only — no duplicate open of same module
        actions = [
            ("📚  Courses", self.add_course, ACCENT),
            ("👨‍🎓  Students", self.add_student, "#8b5cf6"),
            ("📝  Enter Results", self.add_result, SUCCESS),
            ("✅  Mark Attendance", self.add_attendance, WARNING),
            ("📊  View Results", self.add_report, "#0ea5e9"),
            ("📅  Attendance Log", self.open_attendance_report, "#6366f1"),
        ]
        ax, ay, bw, bh, g = 36, 268, 200, 48, 16
        for i, (text, cmd, color) in enumerate(actions):
            Button(
                self.content, text=text, command=cmd,
                font=FONT_BUTTON, bg=color, fg="white",
                activebackground=color, activeforeground="white",
                relief="flat", bd=0, cursor="hand2"
            ).place(x=ax + (i % 3) * (bw + g), y=ay + (i // 3) * (bh + g), width=bw, height=bh)

        Label(
            self.content, text="",
            font=FONT_HEADING, bg=BG, fg=TEXT, anchor="w"
        ).place(x=36, y=400)

        tips = Frame(self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        tips.place(x=36, y=435, width=900, height=40)
        tip_text = ""
        Label(
            tips, text=tip_text, font=FONT_BODY, bg=CARD, fg=TEXT_MUTED,
            justify=LEFT, anchor="nw"
        ).place(x=16, y=14)

        self._refresh_stats()

    def _refresh_stats(self):
        if not self.stat_labels:
            return
        try:
            con = get_connection()
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM course")
            c = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM student")
            s = cur.fetchone()[0]
            con.close()
            if "courses" in self.stat_labels:
                self.stat_labels["courses"].config(text=str(c))
            if "students" in self.stat_labels:
                self.stat_labels["students"].config(text=str(s))
            self.root.after(3000, self._refresh_stats)
        except Exception:
            try:
                self.root.after(6000, self._refresh_stats)
            except Exception:
                pass


    def browse_courses(self):
        """Show all courses in a popup list."""
        win = Toplevel(self.root)
        win.title("All Courses")
        win.geometry("900x560+80+60")
        win.config(bg=BG)
        apply_theme(win)
        Label(
            win, text="  All Courses", font=FONT_TITLE, bg=PRIMARY, fg="white", anchor="w"
        ).place(x=0, y=0, relwidth=1, height=48)
        frame = Frame(win, bd=2, relief=RIDGE)
        frame.place(x=16, y=60, width=868, height=480)
        scrolly = Scrollbar(frame, orient=VERTICAL)
        scrollx = Scrollbar(frame, orient=HORIZONTAL)
        tree = ttk.Treeview(
            frame,
            columns=("course_id", "name", "year", "semester", "subjects"),
            yscrollcommand=scrolly.set, xscrollcommand=scrollx.set,
        )
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.config(command=tree.yview)
        scrollx.config(command=tree.xview)
        for c, h, w in [
            ("course_id", "Course ID", 100), ("name", "Name", 140),
            ("year", "Year", 60), ("semester", "Sem", 60), ("subjects", "Subjects", 400),
        ]:
            tree.heading(c, text=h)
            tree.column(c, width=w)
        tree["show"] = "headings"
        tree.pack(fill=BOTH, expand=1)
        try:
            con = get_connection()
            cur = con.cursor()
            cur.execute(
                "SELECT course_id, name, year, semester, subjects FROM course ORDER BY course_id, name"
            )
            rows = cur.fetchall()
            con.close()
            for r in rows:
                tree.insert("", END, values=r)
            Label(
                win, text=f"Total: {len(rows)} course(s)", font=FONT_BODY, bg=BG, fg=TEXT
            ).place(x=16, y=545)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=win)

    def browse_students(self):
        """Browse students filtered by Course / Year / Sem / Section."""
        win = Toplevel(self.root)
        win.title("Students by Course / Year / Sem / Sec")
        win.geometry("1000x620+60+40")
        win.config(bg=BG)
        apply_theme(win)
        Label(
            win, text="  Students — filter by Course, Year, Sem, Section",
            font=FONT_TITLE, bg=PRIMARY, fg="white", anchor="w"
        ).place(x=0, y=0, relwidth=1, height=48)

        var_course = StringVar()
        var_year = StringVar()
        var_sem = StringVar()
        var_sec = StringVar(value="All")

        Label(win, text="Course", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=16, y=60)
        cmb_course = ttk.Combobox(win, textvariable=var_course, font=FONT_BODY, state="readonly", width=16)
        cmb_course.place(x=80, y=60, width=160)

        Label(win, text="Year", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=260, y=60)
        cmb_year = ttk.Combobox(win, textvariable=var_year, font=FONT_BODY, state="readonly", width=6)
        cmb_year.place(x=310, y=60, width=70)

        Label(win, text="Sem", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=400, y=60)
        cmb_sem = ttk.Combobox(win, textvariable=var_sem, font=FONT_BODY, state="readonly", width=6)
        cmb_sem.place(x=450, y=60, width=70)

        Label(win, text="Sec", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=540, y=60)
        cmb_sec = ttk.Combobox(win, textvariable=var_sec, font=FONT_BODY, state="readonly", width=6)
        cmb_sec.place(x=585, y=60, width=70)

        lbl_count = Label(win, text="", font=FONT_BODY, bg=BG, fg=TEXT)
        lbl_count.place(x=780, y=62)

        frame = Frame(win, bd=2, relief=RIDGE)
        frame.place(x=16, y=100, width=968, height=500)
        scrolly = Scrollbar(frame, orient=VERTICAL)
        scrollx = Scrollbar(frame, orient=HORIZONTAL)
        tree = ttk.Treeview(
            frame,
            columns=("roll", "name", "course", "year", "sem", "section", "email", "contact"),
            yscrollcommand=scrolly.set, xscrollcommand=scrollx.set,
        )
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.config(command=tree.yview)
        scrollx.config(command=tree.xview)
        for c, h, w in [
            ("roll", "Roll", 80), ("name", "Name", 140), ("course", "Course", 100),
            ("year", "Year", 50), ("sem", "Sem", 50), ("section", "Sec", 50),
            ("email", "Email", 160), ("contact", "Contact", 110),
        ]:
            tree.heading(c, text=h)
            tree.column(c, width=w)
        tree["show"] = "headings"
        tree.pack(fill=BOTH, expand=1)

        def load_filters(_e=None):
            try:
                con = get_connection()
                cur = con.cursor()
                cur.execute(
                    "SELECT DISTINCT course FROM student WHERE course IS NOT NULL AND course!='' ORDER BY course"
                )
                courses = [""] + [r[0] for r in cur.fetchall()]
                cmb_course["values"] = courses
                cur.execute(
                    "SELECT DISTINCT year FROM student WHERE year IS NOT NULL AND year!='' ORDER BY year"
                )
                cmb_year["values"] = [""] + [r[0] for r in cur.fetchall()]
                cur.execute(
                    "SELECT DISTINCT sem FROM student WHERE sem IS NOT NULL AND sem!='' ORDER BY sem"
                )
                cmb_sem["values"] = [""] + [r[0] for r in cur.fetchall()]
                cur.execute(
                    "SELECT DISTINCT section FROM student WHERE section IS NOT NULL AND section!='' ORDER BY section"
                )
                cmb_sec["values"] = ["All"] + [r[0] for r in cur.fetchall()]
                con.close()
            except Exception as ex:
                messagebox.showerror("Error", str(ex), parent=win)

        def search_students():
            clauses, params = [], []
            if var_course.get().strip():
                clauses.append("TRIM(course)=?")
                params.append(var_course.get().strip())
            if var_year.get().strip():
                clauses.append("CAST(year AS TEXT)=?")
                params.append(var_year.get().strip())
            if var_sem.get().strip():
                clauses.append("CAST(sem AS TEXT)=?")
                params.append(var_sem.get().strip())
            sec = var_sec.get().strip()
            if sec and sec != "All":
                clauses.append("IFNULL(section,'')=?")
                params.append(sec)
            where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
            try:
                con = get_connection()
                cur = con.cursor()
                cur.execute(
                    f"""SELECT roll, name, course, year, sem, IFNULL(section,''), email, contact
                        FROM student{where} ORDER BY course, year, sem, section, roll""",
                    params,
                )
                rows = cur.fetchall()
                con.close()
                tree.delete(*tree.get_children())
                for r in rows:
                    tree.insert("", END, values=r)
                lbl_count.config(text=f"{len(rows)} student(s)")
            except Exception as ex:
                messagebox.showerror("Error", str(ex), parent=win)

        Button(
            win, text="🔍 Search", command=search_students,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=670, y=56, width=100, height=32)

        load_filters()
        # table blank until Search

    def _open_module(self, title, import_path, class_name):

        """Import module lazily and open window; show clear error if it fails."""
        try:
            module = __import__(import_path, fromlist=[class_name])
            cls = getattr(module, class_name)
            win = Toplevel(self.root)
            win.title(title)
            cls(win)
        except Exception as ex:
            messagebox.showerror(
                "Error",
                f"Could not open {title}.\n\n{type(ex).__name__}: {ex}",
                parent=self.root,
            )

    def add_course(self):
        self._set_active("course")
        self._set_status("Courses — add, update or delete course catalogues")
        self._open_module("Courses", "course", "CourseClass")

    def add_student(self):
        self._set_active("student")
        self._set_status("Students — manage student profiles")
        self._open_module("Students", "student", "studentClass")

    def add_result(self):
        self._set_active("result")
        self._set_status("Results — enter exam marks by subject")
        self._open_module("Enter Results", "result", "resultClass")

    def add_report(self):
        self._set_active("report")
        self._set_status("View Results — search and review published results")
        self._open_module("View Results", "report", "reportclass")

    def add_attendance(self):
        self._set_active("attendance")
        self._set_status("Attendance — mark present / absent for a date")
        self._open_module("Mark Attendance", "attendance", "attendanceClass")

    def open_attendance_report(self):
        self._set_active("view_att")
        self._set_status("Attendance Log — browse saved attendance records")
        self._open_module("Attendance Log", "view_attendance", "attendanceReportClass")

    def toggle_theme(self):
        """Switch light/dark and reload this portal so all colors refresh."""
        mode = toggle_mode()
        refresh_module_colors(globals())
        # reopen faculty portal with new theme
        path = os.path.join(BASE_DIR, "Dashboard.py")
        try:
            subprocess.Popen([sys.executable, path], cwd=BASE_DIR)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
            return
        self.root.destroy()

    def logout(self):

        if messagebox.askyesno("Logout", "Logout?", parent=self.root):
            clear_session()
            login_path = os.path.join(BASE_DIR, "login.py")
            try:
                subprocess.Popen([sys.executable, login_path], cwd=BASE_DIR)
            except Exception as ex:
                messagebox.showerror("Error", f"Could not open Login:\n{ex}", parent=self.root)
                return
            self.root.destroy()

    def exit_(self):
        if messagebox.askyesno("Exit", "Close the app?", parent=self.root):
            self.root.destroy()


if __name__ == "__main__":
    try:
        root = Tk()
        RMS(root)
        root.mainloop()
    except Exception as ex:
        try:
            err = Tk()
            err.withdraw()
            messagebox.showerror("Dashboard Error", f"{type(ex).__name__}: {ex}")
            err.destroy()
        except Exception:
            print("Dashboard Error:", type(ex).__name__, ex)
