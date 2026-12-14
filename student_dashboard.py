"""Student portal — view-only access to own profile, results, attendance."""
from tkinter import *
from tkinter import ttk, messagebox
import json
import os
import sys
import subprocess
from datetime import datetime
from db_config import get_connection, ensure_tables, BASE_DIR
from session import load_session, clear_session
from ui_theme import (
    apply_theme, polish_inputs, PRIMARY, SIDEBAR, ACCENT, SUCCESS, WARNING, BG, CARD,
    TEXT, TEXT_MUTED, BORDER, INPUT_BG, FONT_TITLE, FONT_HEADING, FONT_BODY,
    FONT_BUTTON, FONT_SMALL, FONT_LABEL, FONT_STAT, HOVER, INPUT_BG,
    theme_button_text, toggle_mode, refresh_module_colors, attach_password_toggle, pick_date
)


class StudentPortal:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Student Portal")
        self.root.geometry("1280x720+20+10")
        self.root.minsize(1100, 650)
        self.root.config(bg=BG)

        ensure_tables()
        apply_theme(self.root)
        polish_inputs(self.root)

        self.session = load_session() or {}
        if (self.session.get("role") or "").lower() == "faculty":
            messagebox.showerror("Error", "Students only.", parent=self.root)
            self.root.destroy()
            return

        self.student = self._resolve_student()
        self.nav_buttons = {}
        self.active = None

        # Top bar
        top = Frame(self.root, bg=PRIMARY, height=56)
        top.place(x=0, y=0, relwidth=1, height=56)
        name = f"{self.session.get('f_name', '')} {self.session.get('l_name', '')}".strip() or "Student"
        Label(top, text="  CampusERP", font=FONT_TITLE, bg=PRIMARY, fg="white").pack(side=LEFT, padx=12)
        Label(top, text=name, font=FONT_BODY, bg=PRIMARY, fg="#cbd5e1").pack(side=RIGHT, padx=12)
        Button(
            top, text=theme_button_text(), command=self.toggle_theme,
            font=FONT_SMALL, bg=PRIMARY, fg="#e2e8f0", relief="flat", bd=0, cursor="hand2"
        ).pack(side=RIGHT, padx=8)
        self.lbl_clock = Label(top, text="", font=FONT_SMALL, bg=PRIMARY, fg="#94a3b8")
        self.lbl_clock.pack(side=RIGHT, padx=8)
        self._tick()

        # Sidebar
        side = Frame(self.root, bg=SIDEBAR, width=220)
        side.place(x=0, y=56, width=220, relheight=1)
        Label(side, text="STUDENT MENU", font=FONT_SMALL, bg=SIDEBAR, fg="#64748b", anchor="w").place(x=20, y=16)

        items = [
            ("home", "🏠  Home", self.show_home),
            ("profile", "👤  My Profile", self.show_profile),
            ("results", "📝  My Results", self.show_results),
            ("attendance", "📅  My Attendance", self.show_attendance),
            ("password", "🔑  Change Password", self.show_change_password),
        ]
        y = 48
        for key, text, cmd in items:
            btn = Button(
                side, text=text, anchor="w", font=FONT_BUTTON, bg=SIDEBAR, fg="#e2e8f0",
                activebackground=HOVER, activeforeground="white", relief="flat", bd=0,
                cursor="hand2", padx=16, command=lambda c=cmd, k=key: self._nav(k, c)
            )
            btn.place(x=8, y=y, width=204, height=40)
            self.nav_buttons[key] = btn
            y += 44

        Frame(side, bg="#1e3a5f", height=1).place(x=16, y=y + 12, width=188)
        Button(
            side, text="🚪  Logout", anchor="w", font=FONT_BUTTON, bg=SIDEBAR, fg="#fbbf24",
            activebackground="#1e3a5f", relief="flat", bd=0, cursor="hand2", padx=16,
            command=self.logout
        ).place(x=8, y=y + 28, width=204, height=40)

        self.content = Frame(self.root, bg=BG)
        self.content.place(x=220, y=56, relwidth=1, relheight=1)

        self.status = Label(self.root, text="", anchor="w",
                            font=FONT_SMALL, bg="#1e293b", fg="#94a3b8", padx=12)
        self.status.place(x=220, rely=1, relwidth=1, height=26, y=-26)

        self.show_home()

    def _tick(self):
        try:
            self.lbl_clock.config(text=datetime.now().strftime("%d %b %Y  %I:%M %p"))
            self.root.after(30000, self._tick)
        except Exception:
            pass

    def _nav(self, key, cmd):
        for k, b in self.nav_buttons.items():
            b.config(bg=ACCENT if k == key else SIDEBAR, fg="white" if k == key else "#e2e8f0")
        self.active = key
        cmd()

    def _clear(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _resolve_student(self):
        """Find student row by roll (from account) or email."""
        roll = str(self.session.get("roll") or "").strip()
        email = str(self.session.get("email") or "").strip()
        con = get_connection()
        cur = con.cursor()
        row = None
        try:
            if roll:
                cur.execute("SELECT * FROM student WHERE roll=?", (roll,))
                row = cur.fetchone()
            if row is None and email:
                cur.execute("SELECT * FROM student WHERE email=?", (email,))
                row = cur.fetchone()
        finally:
            con.close()
        if row is None:
            return None
        keys = [
            "roll", "name", "email", "gender", "dob", "contact", "admission",
            "course", "year", "sem", "state", "city", "pin", "address", "section", "password",
        ]
        d = dict(zip(keys, row[:len(keys)]))
        # if section was shifted due to older schema, try index 14
        if len(row) > 14 and not d.get("section"):
            d["section"] = row[14]
        return d

    def show_home(self):
        self._clear()
        self.status.config(text="")
        name = f"{self.session.get('f_name', '')} {self.session.get('l_name', '')}".strip()
        Label(self.content, text=f"Welcome {name}", font=FONT_TITLE, bg=BG, fg=TEXT, anchor="w").place(x=28, y=16)
        Label(
            self.content,
            text="",
            font=FONT_BODY, bg=BG, fg=TEXT_MUTED, anchor="w"
        ).place(x=28, y=52)

        # info cards
        st = self.student
        cards = [
            ("Roll No", st["roll"] if st else (self.session.get("roll") or "Not linked"), ACCENT, 28),
            ("Course", st["course"] if st else "—", "#8b5cf6", 250),
            ("Year / Sem", f"{st['year']}/{st['sem']}" if st else "—", SUCCESS, 472),
            ("Email", self.session.get("email") or "—", WARNING, 694),
        ]
        for title, value, color, x in cards:
            card = Frame(self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
            card.place(x=x, y=100, width=200, height=100)
            Frame(card, bg=color, width=5).place(x=0, y=0, relheight=1)
            Label(card, text=title, font=FONT_SMALL, bg=CARD, fg=TEXT_MUTED).place(x=14, y=16)
            Label(card, text=str(value)[:22], font=FONT_HEADING, bg=CARD, fg=TEXT).place(x=14, y=48)

        tip = Frame(self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        tip.place(x=28, y=230, width=900, height=80)
        if not st:
            Label(
                tip, text="Your profile is not linked yet. Contact the office.",
                font=FONT_BODY, bg=CARD, fg=TEXT_MUTED, justify=LEFT, anchor="nw"
            ).place(x=16, y=14)

        for key, btn in self.nav_buttons.items():
            btn.config(bg=ACCENT if key == "home" else SIDEBAR, fg="white" if key == "home" else "#e2e8f0")

    def show_profile(self):
        self._clear()
        self.status.config(text="")
        Label(self.content, text="My Profile", font=FONT_TITLE, bg=BG, fg=TEXT, anchor="w").place(x=28, y=16)

        st = self.student
        card = Frame(self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        card.place(x=28, y=60, width=900, height=420)

        if not st:
            Label(
                card,
                text="No profile found for this account.",
                font=FONT_BODY, bg=CARD, fg=TEXT_MUTED, justify=LEFT
            ).place(x=30, y=40)
            return

        fields = [
            ("Roll No", st.get("roll")), ("Name", st.get("name")), ("Email", st.get("email")),
            ("Gender", st.get("gender")), ("D.O.B", st.get("dob")), ("Contact", st.get("contact")),
            ("Session", st.get("admission")), ("Course", st.get("course")),
            ("Year", st.get("year")), ("Semester", st.get("sem")), ("Section", st.get("section")),
            ("State", st.get("state")), ("City", st.get("city")), ("Pin", st.get("pin")),
            ("Address", st.get("address")),
        ]
        y = 20
        for i, (lab, val) in enumerate(fields):
            col = 0 if i % 2 == 0 else 1
            if i % 2 == 0 and i > 0:
                y += 48
            x = 30 + col * 430
            Label(card, text=lab, font=FONT_SMALL, bg=CARD, fg=TEXT_MUTED).place(x=x, y=y)
            Label(
                card, text=str(val or "—"), font=FONT_LABEL, bg=INPUT_BG, fg=TEXT,
                anchor="w", padx=8
            ).place(x=x, y=y + 18, width=380, height=28)


    def _my_roll(self):
        if self.student:
            return str(self.student.get("roll") or "")
        return str(self.session.get("roll") or "")

    def _profile_year_sem(self):
        y, s = "", ""
        if self.student:
            y = str(self.student.get("year") or "")
            s = str(self.student.get("sem") or "")
        return y, s


    def show_results(self):
        """Year 1-4, Sem 1-8, Exam types fixed. Search → subject-wise or No result found."""
        self._clear()
        self.status.config(text=" My Results")
        Label(self.content, text="My Results", font=FONT_TITLE, bg=BG, fg=TEXT, anchor="w").place(x=28, y=16)

        roll = self._my_roll()
        if not roll:
            messagebox.showinfo("Info", "No roll number linked to this account.", parent=self.root)
            return

        py, ps = self._profile_year_sem()
        self.res_year = StringVar(value=py if py in ("1", "2", "3", "4") else "1")
        self.res_sem = StringVar(value=ps if ps in tuple(str(i) for i in range(1, 9)) else "1")
        self.res_exam = StringVar(value="All")

        Label(self.content, text="Year", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=28, y=58)
        ttk.Combobox(
            self.content, textvariable=self.res_year, values=("1", "2", "3", "4"),
            font=FONT_BODY, state="readonly", width=8
        ).place(x=80, y=58, width=80)

        Label(self.content, text="Sem", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=180, y=58)
        ttk.Combobox(
            self.content, textvariable=self.res_sem,
            values=("1", "2", "3", "4", "5", "6", "7", "8"),
            font=FONT_BODY, state="readonly", width=8
        ).place(x=230, y=58, width=80)

        Label(self.content, text="Exam", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=330, y=58)
        ttk.Combobox(
            self.content, textvariable=self.res_exam,
            values=(
                "All", "CT1", "CT2", "PUT",
                "Assignment 1", "Assignment 2", "Assignment 3", "Assignment 4", "Assignment 5",
                "CT1 Lab", "CT2 Lab",
            ),
            font=FONT_BODY, state="readonly", width=14
        ).place(x=390, y=58, width=150)

        Button(
            self.content, text="🔍  Show", command=self._load_my_results,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=560, y=55, width=100, height=32)

        Label(
            self.content,
            text="",
            font=FONT_BODY, bg=BG, fg=TEXT_MUTED
        ).place(x=28, y=92)

        left = Frame(self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        left.place(x=28, y=120, width=320, height=480)
        Label(left, text="Exams", font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor=W, padx=10, pady=8)
        self.res_exam_tree = ttk.Treeview(
            left, columns=("exam", "pct", "status"), show="headings", height=18
        )
        self.res_exam_tree.heading("exam", text="Exam")
        self.res_exam_tree.heading("pct", text="%")
        self.res_exam_tree.heading("status", text="Status")
        self.res_exam_tree.column("exam", width=120)
        self.res_exam_tree.column("pct", width=60)
        self.res_exam_tree.column("status", width=80)
        self.res_exam_tree.pack(fill=BOTH, expand=1, padx=8, pady=4)
        self.res_exam_tree.bind("<<TreeviewSelect>>", self._on_exam_select)

        right = Frame(self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        right.place(x=360, y=120, width=680, height=480)
        self.lbl_res_detail = Label(right, text="Subject-wise marks", font=FONT_LABEL, bg=CARD, fg=TEXT)
        self.lbl_res_detail.pack(anchor=W, padx=10, pady=8)
        self.res_mark_tree = ttk.Treeview(
            right, columns=("subject", "obt", "mx", "pct"), show="headings", height=18
        )
        for c, h, w in [
            ("subject", "Subject", 220), ("obt", "Obtained", 100),
            ("mx", "Max", 100), ("pct", "%", 80),
        ]:
            self.res_mark_tree.heading(c, text=h)
            self.res_mark_tree.column(c, width=w)
        self.res_mark_tree.pack(fill=BOTH, expand=1, padx=8, pady=4)
        self.res_mark_tree.tag_configure("fail", foreground="#f87171")
        self.res_mark_tree.tag_configure("pass", foreground=TEXT)

        self.lbl_res_empty = Label(
            self.content, text="", font=FONT_BODY, bg=BG, fg=TEXT_MUTED
        )
        self.lbl_res_empty.place(x=28, y=610)

        # blank until Show
        self._result_cache = {}

    def _load_my_results(self):
        roll = self._my_roll()
        year = self.res_year.get().strip()
        sem = self.res_sem.get().strip()
        exam = self.res_exam.get().strip()
        self.res_exam_tree.delete(*self.res_exam_tree.get_children())
        self.res_mark_tree.delete(*self.res_mark_tree.get_children())
        self.lbl_res_empty.config(text="")
        self.lbl_res_detail.config(text="Subject-wise marks")
        if not year or not sem:
            messagebox.showinfo("Info", "Select Year and Semester.", parent=self.root)
            return

        con = get_connection()
        cur = con.cursor()
        try:
            q = """SELECT exam_type, course, year, sem, total_marks, full_marks, percentage, status, marks_json
                  FROM result WHERE CAST(roll AS TEXT)=? AND CAST(year AS TEXT)=? AND CAST(sem AS TEXT)=?"""
            params = [roll, year, sem]
            if exam and exam != "All":
                q += " AND exam_type=?"
                params.append(exam)
            q += " ORDER BY exam_type"
            cur.execute(q, params)
            rows = cur.fetchall()
            self._result_cache = {}
            if not rows:
                self.lbl_res_empty.config(
                    text=f"No result found for Year {year}, Sem {sem}"
                    + (f", Exam {exam}" if exam and exam != "All" else "")
                )
                return
            for r in rows:
                exam_type, course, y, s, total, full, pct, status, marks_json = r
                iid = str(exam_type)
                # unique iid if duplicates
                base = iid
                n = 1
                while iid in self._result_cache:
                    iid = f"{base}_{n}"
                    n += 1
                self.res_exam_tree.insert(
                    "", END,
                    values=(exam_type, f"{pct}" if pct is not None else "—", status or ""),
                    iid=iid,
                )
                self._result_cache[iid] = {
                    "exam": exam_type, "course": course, "year": y, "sem": s,
                    "total": total, "full": full, "pct": pct, "status": status,
                    "marks_json": marks_json,
                }
            first = next(iter(self._result_cache))
            self.res_exam_tree.selection_set(first)
            self.res_exam_tree.focus(first)
            self._show_subject_marks(first)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def _on_exam_select(self, _ev=None):
        sel = self.res_exam_tree.focus()
        if sel:
            self._show_subject_marks(sel)

    def _show_subject_marks(self, key):
        self.res_mark_tree.delete(*self.res_mark_tree.get_children())
        data = getattr(self, "_result_cache", {}).get(key)
        if not data:
            return
        self.lbl_res_detail.config(
            text=f"{data.get('exam')}  ·  Total {data.get('total')}/{data.get('full')}  "
                 f"({data.get('pct')}%)  {data.get('status')}"
        )
        try:
            marks = json.loads(data["marks_json"]) if data.get("marks_json") else {}
        except Exception:
            marks = {}
        if not marks:
            self.lbl_res_empty.config(text="No subject marks in this result.")
            return
        self.lbl_res_empty.config(text="")
        for sub, m in marks.items():
            if isinstance(m, dict):
                obt = float(m.get("obtained", 0) or 0)
                mx = float(m.get("max", 0) or 0)
            else:
                obt = float(m or 0)
                mx = 100.0
            pct = (obt / mx * 100) if mx else 0
            tag = "fail" if pct < 33 else "pass"
            self.res_mark_tree.insert(
                "", END, values=(sub, obt, mx, f"{pct:.1f}"), tags=(tag,)
            )

    def show_attendance(self):
        """Year 1-4, Sem 1-8. Overall by year/sem. Table: Date | Subject | Status only."""
        self._clear()
        self.status.config(text=" My Attendance")
        Label(self.content, text="My Attendance", font=FONT_TITLE, bg=BG, fg=TEXT, anchor="w").place(x=28, y=16)

        roll = self._my_roll()
        if not roll:
            messagebox.showinfo("Info", "No roll number linked to this account.", parent=self.root)
            return

        py, ps = self._profile_year_sem()
        self.att_year = StringVar(value=py if py in ("1", "2", "3", "4") else "1")
        self.att_sem = StringVar(value=ps if ps in tuple(str(i) for i in range(1, 9)) else "1")
        self.att_date = StringVar(value="")

        Label(self.content, text="Year", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=28, y=58)
        ttk.Combobox(
            self.content, textvariable=self.att_year, values=("1", "2", "3", "4"),
            font=FONT_BODY, state="readonly", width=8
        ).place(x=80, y=58, width=80)

        Label(self.content, text="Sem", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=180, y=58)
        ttk.Combobox(
            self.content, textvariable=self.att_sem,
            values=("1", "2", "3", "4", "5", "6", "7", "8"),
            font=FONT_BODY, state="readonly", width=8
        ).place(x=230, y=58, width=80)

        Label(self.content, text="Date", font=FONT_LABEL, bg=BG, fg=TEXT).place(x=330, y=58)
        Entry(
            self.content, textvariable=self.att_date, font=FONT_BODY, bg=INPUT_BG, fg=TEXT,
            insertbackground=TEXT, width=12
        ).place(x=380, y=58, width=110, height=28)

        Button(
            self.content, text="📅",
            command=lambda: pick_date(self.root, textvariable=self.att_date, pattern="%d/%m/%Y"),
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=500, y=55, width=36, height=32)

        Button(
            self.content, text="🔍  Search", command=self._search_my_attendance,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=550, y=55, width=110, height=32)
        Button(
            self.content, text="📊 Overall", command=self._show_overall_attendance,
            font=FONT_BUTTON, bg=SUCCESS, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=670, y=55, width=110, height=32)

        Label(
            self.content,
            text="",
            font=FONT_BODY, bg=BG, fg=TEXT_MUTED
        ).place(x=28, y=92)

        self.att_sum_frame = Frame(self.content, bg=BG)
        self.att_sum_frame.place(x=28, y=120, width=1000, height=70)

        frame = Frame(self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        frame.place(x=28, y=200, width=1000, height=400)
        # Only Date, Subject, Status
        self.att_tree = ttk.Treeview(
            frame, columns=("date", "subject", "status"), show="headings",
        )
        for c, h, w in [("date", "Date", 140), ("subject", "Subject", 400), ("status", "Status", 140)]:
            self.att_tree.heading(c, text=h)
            self.att_tree.column(c, width=w, anchor="center")
        scroll = Scrollbar(frame, orient=VERTICAL, command=self.att_tree.yview)
        self.att_tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=RIGHT, fill=Y)
        self.att_tree.pack(fill=BOTH, expand=1, padx=8, pady=8)
        # readable text in dark mode
        try:
            style = apply_theme(self.root)
            style.configure("Treeview", foreground=TEXT, fieldbackground=CARD, background=CARD)
        except Exception:
            pass

        self._show_overall_attendance()

    def _show_overall_attendance(self):
        """Overall for selected Year + Sem (dropdowns 1-4 / 1-8)."""
        roll = self._my_roll()
        year = self.att_year.get().strip()
        sem = self.att_sem.get().strip()
        for w in self.att_sum_frame.winfo_children():
            w.destroy()
        self.att_tree.delete(*self.att_tree.get_children())

        clauses = ["CAST(roll AS TEXT)=?"]
        params = [roll]
        if year:
            clauses.append("CAST(year AS TEXT)=?")
            params.append(year)
        if sem:
            clauses.append("CAST(sem AS TEXT)=?")
            params.append(sem)
        where = " AND ".join(clauses)

        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                f"""SELECT date, IFNULL(subject,''), status
                    FROM attendance WHERE {where}
                    ORDER BY date DESC, subject""",
                params,
            )
            rows = cur.fetchall()
            if not rows:
                Label(
                    self.att_sum_frame,
                    text=f"No attendance found for Year {year}, Sem {sem}.",
                    font=FONT_HEADING, bg=BG, fg=TEXT_MUTED
                ).place(x=0, y=16)
                return
            present = sum(1 for r in rows if str(r[2]).lower() == "present")
            total = len(rows)
            pct = f"{(present / total * 100):.1f}%" if total else "—"
            Label(
                self.att_sum_frame,
                text=f"Overall Year {year} Sem {sem}: {pct}  ({present}/{total})",
                font=FONT_HEADING, bg=BG, fg=TEXT
            ).place(x=0, y=16)
            for date, subject, status in rows:
                self.att_tree.insert("", END, values=(date, subject or "—", status))
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def _search_my_attendance(self):
        """Year+Sem required. Date optional → that day only; no date → all of year/sem."""
        roll = self._my_roll()
        year = self.att_year.get().strip()
        sem = self.att_sem.get().strip()
        date_s = self.att_date.get().strip()

        for w in self.att_sum_frame.winfo_children():
            w.destroy()
        self.att_tree.delete(*self.att_tree.get_children())

        if not year or not sem:
            messagebox.showerror("Error", "Select Year and Semester.", parent=self.root)
            return

        clauses = ["CAST(roll AS TEXT)=?", "CAST(year AS TEXT)=?", "CAST(sem AS TEXT)=?"]
        params = [roll, year, sem]
        if date_s:
            variants = {date_s}
            parts = date_s.replace("-", "/").split("/")
            if len(parts) == 3:
                a, b, c = parts
                variants.add(f"{b}/{a}/{c}")
            clauses.append("(" + " OR ".join(["date=?"] * len(variants)) + ")")
            params.extend(list(variants))

        where = " AND ".join(clauses)
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                f"""SELECT date, IFNULL(subject,''), status
                    FROM attendance WHERE {where}
                    ORDER BY date DESC, subject""",
                params,
            )
            rows = cur.fetchall()
            present = sum(1 for r in rows if str(r[2]).lower() == "present")
            total = len(rows)
            pct = f"{(present / total * 100):.1f}%" if total else "—"
            if not rows:
                msg = f"No attendance found for Year {year}, Sem {sem}"
                if date_s:
                    msg += f", Date {date_s}"
                Label(
                    self.att_sum_frame, text=msg + ".",
                    font=FONT_HEADING, bg=BG, fg=TEXT_MUTED
                ).place(x=0, y=16)
                return
            title = f"Year {year} Sem {sem}"
            if date_s:
                title += f" · Date {date_s}"
            Label(
                self.att_sum_frame,
                text=f"{title}: {pct}  ({present}/{total})",
                font=FONT_HEADING, bg=BG, fg=TEXT
            ).place(x=0, y=16)
            for date, subject, status in rows:
                self.att_tree.insert("", END, values=(date, subject or "—", status))
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def show_change_password(self):
        self._clear()
        self.status.config(text=" Change Password")
        Label(self.content, text="Change Password", font=FONT_TITLE, bg=BG, fg=TEXT, anchor="w").place(x=28, y=16)
        Label(
            self.content,
            text="Enter your current password, then set a new one.",
            font=FONT_BODY, bg=BG, fg=TEXT_MUTED, anchor="w"
        ).place(x=28, y=52)

        card = Frame(self.content, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        card.place(x=28, y=100, width=480, height=340)

        Label(card, text="Current Password", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=30, y=30)
        self.ent_old = Entry(card, font=FONT_BODY, bg=INPUT_BG, show="*", relief="solid", bd=1)
        self.ent_old.place(x=30, y=58, width=360, height=34)
        attach_password_toggle(card, self.ent_old, x=395, y=58, width=34, height=34)

        Label(card, text="New Password", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=30, y=110)
        self.ent_new = Entry(card, font=FONT_BODY, bg=INPUT_BG, show="*", relief="solid", bd=1)
        self.ent_new.place(x=30, y=138, width=360, height=34)
        attach_password_toggle(card, self.ent_new, x=395, y=138, width=34, height=34)

        Label(card, text="Confirm New Password", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=30, y=190)
        self.ent_confirm = Entry(card, font=FONT_BODY, bg=INPUT_BG, show="*", relief="solid", bd=1)
        self.ent_confirm.place(x=30, y=218, width=360, height=34)
        attach_password_toggle(card, self.ent_confirm, x=395, y=218, width=34, height=34)

        Button(
            card, text="Update Password", command=self._change_password,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=30, y=275, width=200, height=40)

    def _change_password(self):
        old = self.ent_old.get()
        new = self.ent_new.get()
        conf = self.ent_confirm.get()
        if not old or not new or not conf:
            messagebox.showerror("Error", "All fields are required", parent=self.root)
            return
        if new != conf:
            messagebox.showerror("Error", "New password and confirm password do not match", parent=self.root)
            return
        if len(new) < 4:
            messagebox.showerror("Error", "New password must be at least 4 characters", parent=self.root)
            return

        roll = None
        if self.student:
            roll = str(self.student["roll"])
        elif self.session.get("roll"):
            roll = str(self.session["roll"])
        if not roll:
            messagebox.showerror("Error", "No student roll linked to this account.", parent=self.root)
            return

        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT password FROM student WHERE CAST(roll AS TEXT)=?", (roll,))
            row = cur.fetchone()
            if row is None:
                messagebox.showerror("Error", "Student record not found", parent=self.root)
                return
            stored = (row[0] or "student123").strip()
            if old != stored:
                messagebox.showerror("Error", "Current password is incorrect", parent=self.root)
                return
            cur.execute("UPDATE student SET password=? WHERE CAST(roll AS TEXT)=?", (new, roll))
            con.commit()
            messagebox.showinfo("Success", "Password updated successfully.\nUse the new password next login.", parent=self.root)
            self.ent_old.delete(0, END)
            self.ent_new.delete(0, END)
            self.ent_confirm.delete(0, END)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()


    def toggle_theme(self):
        toggle_mode()
        refresh_module_colors(globals())
        path = os.path.join(BASE_DIR, "student_dashboard.py")
        try:
            subprocess.Popen([sys.executable, path], cwd=BASE_DIR)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
            return
        self.root.destroy()

    def logout(self):

        if messagebox.askyesno("Logout", "Logout from Student Portal?", parent=self.root):
            clear_session()
            path = os.path.join(BASE_DIR, "login.py")
            try:
                subprocess.Popen([sys.executable, path], cwd=BASE_DIR)
            except Exception as ex:
                messagebox.showerror("Error", str(ex), parent=self.root)
                return
            self.root.destroy()


if __name__ == "__main__":
    try:
        root = Tk()
        StudentPortal(root)
        root.mainloop()
    except Exception as ex:
        try:
            e = Tk()
            e.withdraw()
            messagebox.showerror("Student Portal Error", f"{type(ex).__name__}: {ex}")
            e.destroy()
        except Exception:
            print(ex)
