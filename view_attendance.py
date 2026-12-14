from course import subject_names_only
from tkinter import *
from tkinter import ttk, messagebox
from db_config import get_connection, ensure_tables
from ui_theme import (
    pick_date,
    bind_mousewheel, polish_inputs,
    apply_theme, PRIMARY, ACCENT, BG, INPUT_BG, FONT_TITLE, FONT_LABEL, FONT_BODY, FONT_BUTTON
)
try:
    from tkcalendar import DateEntry # type: ignore
    HAS_TKCALENDAR = True
except ImportError:
    HAS_TKCALENDAR = False


class attendanceReportClass:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Attendance Log")
        self.root.geometry("1280x700+30+25")
        self.root.minsize(1100, 600)
        self.root.config(bg=BG)
        apply_theme(self.root)
        polish_inputs(self.root)
        self.root.focus_force()
        ensure_tables()
        self._log_ready = False

        Label(
            self.root, text="  Attendance Log",
            font=FONT_TITLE, bg=PRIMARY, fg="white", anchor="w"
        ).place(x=0, y=0, relwidth=1, height=48)

        self.var_course = StringVar()
        self.var_year = StringVar()
        self.var_sem = StringVar()
        self.var_section = StringVar()
        self.var_subject = StringVar()
        self.var_date = StringVar()
        self.var_roll = StringVar()

        y0 = 58
        Label(self.root, text="Course", font=FONT_LABEL, bg=BG).place(x=12, y=y0)
        self.cmb_course = ttk.Combobox(
            self.root, textvariable=self.var_course, font=FONT_BODY, state="readonly", justify=CENTER
        )
        self.cmb_course.place(x=75, y=y0, width=120)
        self.cmb_course.bind("<<ComboboxSelected>>", self._on_course)

        Label(self.root, text="Year", font=FONT_LABEL, bg=BG).place(x=200, y=y0)
        self.cmb_year = ttk.Combobox(
            self.root, textvariable=self.var_year, font=FONT_BODY, state="readonly", justify=CENTER
        )
        self.cmb_year.place(x=245, y=y0, width=55)
        self.cmb_year.bind("<<ComboboxSelected>>", self._on_year)

        Label(self.root, text="Sem", font=FONT_LABEL, bg=BG).place(x=320, y=y0)
        self.cmb_sem = ttk.Combobox(
            self.root, textvariable=self.var_sem, font=FONT_BODY, state="readonly", justify=CENTER
        )
        self.cmb_sem.place(x=365, y=y0, width=55)
        self.cmb_sem.bind("<<ComboboxSelected>>", self._on_sem)

        Label(self.root, text="Sec", font=FONT_LABEL, bg=BG).place(x=440, y=y0)
        self.cmb_section = ttk.Combobox(
            self.root, textvariable=self.var_section, font=FONT_BODY, state="readonly", justify=CENTER
        )
        self.cmb_section.place(x=465, y=y0, width=55)

        Label(self.root, text="Subject", font=FONT_LABEL, bg=BG).place(x=530, y=y0)
        self.cmb_subject = ttk.Combobox(
            self.root, textvariable=self.var_subject, font=FONT_BODY, state="readonly", justify=CENTER
        )
        self.cmb_subject.place(x=600, y=y0, width=140)

        Label(self.root, text="Roll", font=FONT_LABEL, bg=BG).place(x=750, y=y0)
        Entry(self.root, textvariable=self.var_roll, font=FONT_BODY, bg=INPUT_BG).place(
            x=790, y=y0, width=80, height=28
        )

        Label(self.root, text="Date", font=FONT_LABEL, bg=BG).place(x=880, y=y0)
        # leave empty until user picks — avoids accidental "today" filter
        self.var_date.set("")
        self.ent_date = Entry(
            self.root, textvariable=self.var_date, font=FONT_BODY, bg=INPUT_BG, width=12
        )
        self.ent_date.place(x=925, y=y0, width=100, height=28)
        Button(
            self.root, text="📅", command=self._pick_date,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=1030, y=y0 - 2, width=36, height=32)

        y1 = 95
        Button(
            self.root, text="🔍 Show Log", command=self.search_records,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=12, y=y1, width=120, height=32)
        Button(
            self.root, text="", command=lambda: self.show_summary(overall=False),
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=140, y=y1, width=140, height=32)
        Button(
            self.root, text="📈 Overall %", command=lambda: self.show_summary(overall=True),
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=290, y=y1, width=120, height=32)
        Button(
            self.root, text="🧹 Clear", command=self.clear_filters,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=420, y=y1, width=120, height=32)

        self._load_courses()

        Label(self.root, text="Daily log", font=FONT_LABEL, bg=BG).place(x=12, y=135)
        frame = Frame(self.root, bd=2, relief=RIDGE)
        frame.place(x=12, y=160, width=720, height=500)
        scrolly = Scrollbar(frame, orient=VERTICAL)
        scrollx = Scrollbar(frame, orient=HORIZONTAL)
        self.ReportTable = ttk.Treeview(
            frame,
            columns=("roll", "name", "course", "year", "sem", "section", "subject", "date", "status"),
            yscrollcommand=scrolly.set, xscrollcommand=scrollx.set,
        )
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.config(command=self.ReportTable.yview)
        scrollx.config(command=self.ReportTable.xview)
        for c, h in [
            ("roll", "Roll"), ("name", "Name"), ("course", "Course"),
            ("year", "Y"), ("sem", "S"), ("section", "Sec"), ("subject", "Subject"),
            ("date", "Date"), ("status", "Status"),
        ]:
            self.ReportTable.heading(c, text=h)
            self.ReportTable.column(c, width=70 if c not in ("name", "subject") else 110)
        self.ReportTable["show"] = "headings"
        self.ReportTable.pack(fill=BOTH, expand=1)
        bind_mousewheel(self.ReportTable)

        Label(self.root, text="Student summary", font=FONT_LABEL, bg=BG).place(x=750, y=135)
        self.lbl_sum_mode = Label(self.root, text="", font=FONT_BODY, bg=BG, fg="#64748b")
        self.lbl_sum_mode.place(x=900, y=135)
        frame2 = Frame(self.root, bd=2, relief=RIDGE)
        frame2.place(x=750, y=160, width=510, height=500)
        sc2 = Scrollbar(frame2, orient=VERTICAL)
        self.SumTable = ttk.Treeview(
            frame2,
            columns=("roll", "name", "section", "subject", "present", "total", "percent"),
            yscrollcommand=sc2.set,
        )
        sc2.pack(side=RIGHT, fill=Y)
        sc2.config(command=self.SumTable.yview)
        for c, h, w in [
            ("roll", "Roll", 60), ("name", "Name", 100), ("section", "Sec", 40),
            ("subject", "Subject", 90), ("present", "P", 40), ("total", "T", 40), ("percent", "%", 50),
        ]:
            self.SumTable.heading(c, text=h)
            self.SumTable.column(c, width=w)
        self.SumTable["show"] = "headings"
        self.SumTable.pack(fill=BOTH, expand=1)
        bind_mousewheel(self.SumTable)

        # blank until user searches
        self.ReportTable.delete(*self.ReportTable.get_children())
        self.SumTable.delete(*self.SumTable.get_children())

    def _load_courses(self):
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT DISTINCT TRIM(name) FROM course WHERE name IS NOT NULL AND TRIM(name)!=''
                   UNION
                   SELECT DISTINCT TRIM(course) FROM attendance WHERE course IS NOT NULL AND TRIM(course)!=''
                   ORDER BY 1"""
            )
            courses = [r[0] for r in cur.fetchall()]
            self.cmb_course["values"] = [""] + courses
            self.cmb_year["values"] = [""]
            self.cmb_sem["values"] = [""]
            self.cmb_subject["values"] = [""]
            self.cmb_section["values"] = ["All"]
            self.var_section.set("All")
        finally:
            con.close()

    def _on_course(self, _e=None):
        course = self.var_course.get().strip()
        self.var_year.set("")
        self.var_sem.set("")
        self.var_subject.set("")
        if not course:
            self.cmb_year["values"] = [""]
            self.cmb_sem["values"] = [""]
            self.cmb_subject["values"] = [""]
            return
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT DISTINCT year FROM course WHERE TRIM(name)=? AND year IS NOT NULL AND year!=''
                   UNION
                   SELECT DISTINCT year FROM attendance WHERE TRIM(course)=? AND year IS NOT NULL AND year!=''
                   ORDER BY 1""",
                (course, course),
            )
            years = [r[0] for r in cur.fetchall()]
            self.cmb_year["values"] = [""] + years
        finally:
            con.close()
        self.cmb_sem["values"] = [""]
        self.cmb_subject["values"] = [""]

    def _on_year(self, _e=None):
        course = self.var_course.get().strip()
        year = self.var_year.get().strip()
        self.var_sem.set("")
        self.var_subject.set("")
        if not course or not year:
            self.cmb_sem["values"] = [""]
            self.cmb_subject["values"] = [""]
            return
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT DISTINCT semester FROM course
                   WHERE TRIM(name)=? AND year=? AND semester IS NOT NULL AND semester!=''
                   UNION
                   SELECT DISTINCT sem FROM attendance
                   WHERE TRIM(course)=? AND year=? AND sem IS NOT NULL AND sem!=''
                   ORDER BY 1""",
                (course, year, course, year),
            )
            sems = [r[0] for r in cur.fetchall()]
            self.cmb_sem["values"] = [""] + sems
        finally:
            con.close()
        self.cmb_subject["values"] = [""]

    def _on_sem(self, _e=None):
        course = self.var_course.get().strip()
        year = self.var_year.get().strip()
        sem = self.var_sem.get().strip()
        self.var_subject.set("")
        subjects = [""]
        secs = ["All"]
        con = get_connection()
        cur = con.cursor()
        try:
            if course and year and sem:
                cur.execute(
                    "SELECT subjects FROM course WHERE TRIM(name)=? AND year=? AND semester=?",
                    (course, year, sem),
                )
                for r in cur.fetchall():
                    if r[0]:
                        for name in subject_names_only(r[0]):
                            if name and name not in subjects:
                                subjects.append(name)
                cur.execute(
                    """SELECT DISTINCT subject FROM attendance
                       WHERE TRIM(course)=? AND year=? AND sem=?
                         AND subject IS NOT NULL AND subject!=''
                       ORDER BY subject""",
                    (course, year, sem),
                )
                for r in cur.fetchall():
                    if r[0] not in subjects:
                        subjects.append(r[0])
                cur.execute(
                    """SELECT DISTINCT section FROM student
                       WHERE TRIM(course)=? AND CAST(year AS TEXT)=? AND CAST(sem AS TEXT)=?
                         AND section IS NOT NULL AND section!=''
                       UNION
                       SELECT DISTINCT section FROM attendance
                       WHERE TRIM(course)=? AND year=? AND sem=?
                         AND section IS NOT NULL AND section!=''
                       ORDER BY 1""",
                    (course, year, sem, course, year, sem),
                )
                secs = ["All"] + [r[0] for r in cur.fetchall()]
        finally:
            con.close()
        self.cmb_subject["values"] = subjects
        self.cmb_section["values"] = secs
        self.var_section.set("All")

    def _pick_date(self):
        """Popup calendar; writes dd/mm/yyyy into date field."""
        pick_date(self.root, textvariable=self.var_date, pattern="%d/%m/%Y")

    def _normalize_date(self, s):
        """Accept dd/mm/yyyy or mm/dd/yyyy and return variants for SQL match."""
        s = (s or "").strip()
        if not s:
            return []
        variants = {s}
        parts = s.replace("-", "/").split("/")
        if len(parts) == 3:
            a, b, c = parts
            # if looks like dd/mm/yyyy
            variants.add(f"{a}/{b}/{c}")
            variants.add(f"{b}/{a}/{c}")  # swapped
            variants.add(f"{int(a):02d}/{int(b):02d}/{c}" if a.isdigit() and b.isdigit() else s)
            try:
                variants.add(f"{int(b):02d}/{int(a):02d}/{c}")
            except Exception:
                pass
        return list(variants)

    def _student_enrollment(self, roll):
        """Return (year, sem, course) for student roll from student master."""
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT year, sem, course FROM student WHERE CAST(roll AS TEXT)=?""",
                (str(roll).strip(),),
            )
            row = cur.fetchone()
            if not row:
                return None
            return (str(row[0] or "").strip(), str(row[1] or "").strip(), str(row[2] or "").strip())
        finally:
            con.close()

    def _where(self, include_subject=True):
        """Build filter.
        Mode A — Roll (+ optional Date): only current enrolled year/sem of that student.
        Mode B — Course filters: course/year/sem/sec/subject (+ optional date/roll).
        """
        clauses, params = [], []
        roll = self.var_roll.get().strip()
        date_s = self.var_date.get().strip()
        course = self.var_course.get().strip()
        year = self.var_year.get().strip()
        sem = self.var_sem.get().strip()
        sec = self.var_section.get().strip()
        subject = self.var_subject.get().strip() if include_subject else ""

        use_roll_mode = bool(roll) and not (course or year or sem or (subject and include_subject))

        if use_roll_mode:
            clauses.append("CAST(roll AS TEXT)=?")
            params.append(roll)
            enroll = self._student_enrollment(roll)
            if enroll:
                ey, es, _ec = enroll
                if ey:
                    clauses.append("CAST(year AS TEXT)=?")
                    params.append(ey)
                if es:
                    clauses.append("CAST(sem AS TEXT)=?")
                    params.append(es)
            if date_s:
                variants = self._normalize_date(date_s)
                if len(variants) == 1:
                    clauses.append("date=?")
                    params.append(variants[0])
                else:
                    clauses.append("(" + " OR ".join(["date=?"] * len(variants)) + ")")
                    params.extend(variants)
        else:
            if course:
                clauses.append("TRIM(course)=?")
                params.append(course)
            if year:
                clauses.append("CAST(year AS TEXT)=?")
                params.append(year)
            if sem:
                clauses.append("CAST(sem AS TEXT)=?")
                params.append(sem)
            if sec and sec != "All":
                clauses.append("IFNULL(section,'')=?")
                params.append(sec)
            if include_subject and subject:
                clauses.append("IFNULL(subject,'')=?")
                params.append(subject)
            if roll:
                clauses.append("CAST(roll AS TEXT)=?")
                params.append(roll)
            if date_s:
                variants = self._normalize_date(date_s)
                if len(variants) == 1:
                    clauses.append("date=?")
                    params.append(variants[0])
                else:
                    clauses.append("(" + " OR ".join(["date=?"] * len(variants)) + ")")
                    params.extend(variants)

        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        return where, params


    def clear_filters(self):
        """Clear all filters and both tables."""
        self.var_course.set("")
        self.var_year.set("")
        self.var_sem.set("")
        self.var_section.set("All")
        self.var_subject.set("")
        self.var_roll.set("")
        self.var_date.set("")
        try:
            self.cmb_year["values"] = ()
            self.cmb_sem["values"] = ()
            self.cmb_subject["values"] = ()
            self.cmb_section["values"] = ["All"]
        except Exception:
            pass
        self.ReportTable.delete(*self.ReportTable.get_children())
        self.SumTable.delete(*self.SumTable.get_children())
        self._log_ready = False
        try:
            self.lbl_sum_mode.config(text="")
        except Exception:
            pass
        self._load_courses()

    def fetch_all(self):
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT roll, name, course, year, sem, IFNULL(section,''), IFNULL(subject,''), date, status
                   FROM attendance ORDER BY CAST(roll AS INTEGER), roll, date DESC"""
            )
            rows = cur.fetchall()
            self.ReportTable.delete(*self.ReportTable.get_children())
            for r in rows:
                self.ReportTable.insert("", END, values=r)
            self._log_ready = True
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def search_records(self):
        roll = self.var_roll.get().strip()
        course = self.var_course.get().strip()
        date_s = self.var_date.get().strip()
        if not roll and not course and not date_s and not self.var_year.get().strip():
            messagebox.showerror(
                "Error",
                "Search by:\n• Roll (+ optional Date) — current enrolled Year/Sem\n"
                "• Course / Year / Sem / Sec / Subject",
                parent=self.root,
            )
            return
        if roll and not (course or self.var_year.get().strip() or self.var_sem.get().strip()):
            enroll = self._student_enrollment(roll)
            if not enroll:
                messagebox.showerror(
                    "Error",
                    f"Roll {roll} not found in Students.\nAdd/enroll the student first.",
                    parent=self.root,
                )
                return
            ey, es, ec = enroll
            # show enrolled batch in status-ish info after search
            self._last_enroll_msg = f"Enrolled: {ec or '—'} | Year {ey} | Sem {es}"
        else:
            self._last_enroll_msg = ""

        where, params = self._where(include_subject=True)
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                f"""SELECT roll, name, course, year, sem, IFNULL(section,''), IFNULL(subject,''), date, status
                    FROM attendance{where} ORDER BY CAST(roll AS INTEGER), roll, date DESC""",
                params,
            )
            rows = cur.fetchall()
            self.ReportTable.delete(*self.ReportTable.get_children())
            for r in rows:
                self.ReportTable.insert("", END, values=r)
            extra = getattr(self, "_last_enroll_msg", "")
            msg = f"Found {len(rows)} record(s)."
            if extra:
                msg += f"\n{extra}"
            if not rows:
                msg = "No records found."
                if extra:
                    msg += f"\n{extra}"
            messagebox.showinfo("Info", msg, parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()
        self.show_summary(overall=False)

    def show_summary(self, overall=False):
        # Uses current filters (course batch or roll). Fills Student Summary.
        where, params = self._where(include_subject=not overall)
        if not where:
            messagebox.showinfo(
                "Info",
                "Set course filters or roll number first.",
                parent=self.root,
            )
            return
        self.lbl_sum_mode.config(
            text="Overall %" if overall else "Per subject %"
        )
        con = get_connection()
        cur = con.cursor()
        try:
            if overall:
                q = f"""
                    SELECT roll, name, IFNULL(section,''), 'ALL',
                           SUM(CASE WHEN LOWER(status)='present' THEN 1 ELSE 0 END),
                           COUNT(*)
                    FROM attendance{where}
                    GROUP BY roll, name, IFNULL(section,'')
                    ORDER BY CAST(roll AS INTEGER), roll
                """
            else:
                q = f"""
                    SELECT roll, name, IFNULL(section,''), IFNULL(subject,''),
                           SUM(CASE WHEN LOWER(status)='present' THEN 1 ELSE 0 END),
                           COUNT(*)
                    FROM attendance{where}
                    GROUP BY roll, name, IFNULL(section,''), IFNULL(subject,'')
                    ORDER BY CAST(roll AS INTEGER), roll, subject
                """
            cur.execute(q, params)
            rows = cur.fetchall()
            self.SumTable.delete(*self.SumTable.get_children())
            for roll, name, section, subject, present, total in rows:
                pct = f"{(present / total * 100):.1f}" if total else "0"
                self.SumTable.insert("", END, values=(roll, name, section, subject, present, total, pct))
            if not rows:
                messagebox.showinfo("Info", "No summary data.", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()


if __name__ == "__main__":
    root = Tk()
    attendanceReportClass(root)
    root.mainloop()
