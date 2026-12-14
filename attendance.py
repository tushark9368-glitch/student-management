from course import subject_names_only, parse_subjects
from tkinter import *
from tkinter import ttk, messagebox
from db_config import get_connection, ensure_tables
from ui_theme import (
    attach_date_picker, pick_date,
    bind_mousewheel, polish_inputs,
    apply_theme, PRIMARY, ACCENT, BG, SUCCESS, INPUT_BG,
    FONT_TITLE, FONT_LABEL, FONT_BODY, FONT_BUTTON
)
try:
    from tkcalendar import DateEntry # type: ignore
    HAS_TKCALENDAR = True
except ImportError:
    HAS_TKCALENDAR = False


class attendanceClass:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Attendance")
        self.root.geometry("1280x700+30+25")
        self.root.minsize(1100, 600)
        self.root.config(bg=BG)
        apply_theme(self.root)
        polish_inputs(self.root)
        self.root.focus_force()
        ensure_tables()

        Label(
            self.root,
            text="  Attendance",
            font=FONT_TITLE, bg=PRIMARY, fg="white", anchor="w"
        ).place(x=0, y=0, relwidth=1, height=48)

        self.var_date = StringVar()
        self.var_course = StringVar()
        self.var_year = StringVar()
        self.var_sem = StringVar()
        self.var_section = StringVar()
        self.var_subject = StringVar()

        y = 60
        Label(self.root, text="Date", font=FONT_LABEL, bg=BG).place(x=12, y=y)
        from datetime import date
        self.var_date.set(date.today().strftime("%d/%m/%Y"))
        Entry(self.root, textvariable=self.var_date, font=FONT_BODY, bg=INPUT_BG).place(
            x=55, y=y, width=95, height=28
        )
        attach_date_picker(self.root, self.var_date, x=155, y=y - 1)

        Label(self.root, text="Course", font=FONT_LABEL, bg=BG).place(x=210, y=y)
        self.cmb_course = ttk.Combobox(
            self.root, textvariable=self.var_course, font=FONT_BODY,
            state="readonly", justify=CENTER
        )
        self.cmb_course.place(x=275, y=y, width=130)
        self.cmb_course.bind("<<ComboboxSelected>>", self._on_course)

        Label(self.root, text="Year", font=FONT_LABEL, bg=BG).place(x=415, y=y)
        self.cmb_year = ttk.Combobox(
            self.root, textvariable=self.var_year, font=FONT_BODY,
            state="readonly", justify=CENTER
        )
        self.cmb_year.place(x=460, y=y, width=55)
        self.cmb_year.bind("<<ComboboxSelected>>", self._on_year)

        Label(self.root, text="Sem", font=FONT_LABEL, bg=BG).place(x=530, y=y)
        self.cmb_sem = ttk.Combobox(
            self.root, textvariable=self.var_sem, font=FONT_BODY,
            state="readonly", justify=CENTER
        )
        self.cmb_sem.place(x=575, y=y, width=55)
        self.cmb_sem.bind("<<ComboboxSelected>>", self._on_sem)

        Label(self.root, text="Sec", font=FONT_LABEL, bg=BG).place(x=645, y=y)
        self.cmb_section = ttk.Combobox(
            self.root, textvariable=self.var_section, font=FONT_BODY,
            state="readonly", justify=CENTER
        )
        self.cmb_section.place(x=685, y=y, width=55)

        Label(self.root, text="Subject", font=FONT_LABEL, bg=BG).place(x=755, y=y)
        self.cmb_subject = ttk.Combobox(
            self.root, textvariable=self.var_subject, font=FONT_BODY,
            state="readonly", justify=CENTER
        )
        self.cmb_subject.place(x=825, y=y, width=160)

        Button(
            self.root, text="🔍 Load Students", command=self.fetch_students,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=1010, y=y - 2, width=140, height=32)
        Button(
            self.root, text="💾 Save", command=self.save_attendance,
            font=FONT_BUTTON, bg=SUCCESS, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=1160, y=y - 2, width=90, height=32)

        Label(
            self.root,
            text=""
                 "",
            font=FONT_BODY, bg=BG, fg="#64748b"
        ).place(x=12, y=98)

        frame = Frame(self.root, bd=2, relief=RIDGE)
        frame.place(x=12, y=125, width=1255, height=500)
        scrollx = Scrollbar(frame, orient=HORIZONTAL)
        scrolly = Scrollbar(frame, orient=VERTICAL)
        self.AttendanceTable = ttk.Treeview(
            frame,
            columns=("roll", "name", "course", "year", "sem", "section", "subject", "status"),
            xscrollcommand=scrollx.set, yscrollcommand=scrolly.set,
        )
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.AttendanceTable.xview)
        scrolly.config(command=self.AttendanceTable.yview)
        for c, h in [
            ("roll", "Roll"), ("name", "Name"), ("course", "Course"), ("year", "Year"),
            ("sem", "Sem"), ("section", "Sec"), ("subject", "Subject"), ("status", "Status"),
        ]:
            self.AttendanceTable.heading(c, text=h)
            self.AttendanceTable.column(c, width=110 if c != "name" else 150)
        self.AttendanceTable["show"] = "headings"
        self.AttendanceTable.pack(fill=BOTH, expand=1)
        bind_mousewheel(self.AttendanceTable)
        self.AttendanceTable.bind("<Double-1>", self.toggle_status)

        Button(
            self.root, text="👁 Attendance Log", command=self.view_attendance,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=12, y=640, width=160, height=36)
        Button(
            self.root, text="🧹 Clear Table", command=self.clear,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=185, y=640, width=130, height=36)

        self._load_courses()

    # ----- cascading filters -----
    def _load_courses(self):
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT DISTINCT TRIM(name) FROM course
                   WHERE name IS NOT NULL AND TRIM(name) != ''
                   ORDER BY 1"""
            )
            courses = [r[0] for r in cur.fetchall()]
            self.cmb_course["values"] = courses
            self.var_course.set("")
            self.cmb_year["values"] = []
            self.cmb_sem["values"] = []
            self.cmb_subject["values"] = []
            self.cmb_section["values"] = ["All"]
            self.var_year.set("")
            self.var_sem.set("")
            self.var_subject.set("")
            self.var_section.set("All")
        finally:
            con.close()

    def _on_course(self, _e=None):
        course = self.var_course.get().strip()
        self.var_year.set("")
        self.var_sem.set("")
        self.var_subject.set("")
        self.cmb_sem["values"] = []
        self.cmb_subject["values"] = []
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT DISTINCT year FROM course
                   WHERE TRIM(name)=? AND year IS NOT NULL AND year != ''
                   ORDER BY year""",
                (course,),
            )
            years = [r[0] for r in cur.fetchall()]
            self.cmb_year["values"] = years
            if years:
                self.cmb_year.current(0)
                self._on_year()
            else:
                self.cmb_year["values"] = []
                self.cmb_section["values"] = ["All"]
                self.var_section.set("All")
        finally:
            con.close()

    def _on_year(self, _e=None):
        course = self.var_course.get().strip()
        year = self.var_year.get().strip()
        self.var_sem.set("")
        self.var_subject.set("")
        self.cmb_subject["values"] = []
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT DISTINCT semester FROM course
                   WHERE TRIM(name)=? AND year=? AND semester IS NOT NULL AND semester != ''
                   ORDER BY semester""",
                (course, year),
            )
            sems = [r[0] for r in cur.fetchall()]
            self.cmb_sem["values"] = sems
            if sems:
                self.cmb_sem.current(0)
                self._on_sem()
            else:
                self.cmb_sem["values"] = []
                self.cmb_section["values"] = ["All"]
                self.var_section.set("All")
        finally:
            con.close()

    def _on_sem(self, _e=None):
        """Load subjects from course master + sections from students of this batch."""
        course = self.var_course.get().strip()
        year = self.var_year.get().strip()
        sem = self.var_sem.get().strip()
        self.var_subject.set("")
        subjects = []
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT subjects FROM course
                   WHERE TRIM(name)=? AND year=? AND semester=?""",
                (course, year, sem),
            )
            for r in cur.fetchall():
                if r[0]:
                    for name in subject_names_only(r[0]):
                        if name and name not in subjects:
                            subjects.append(name)
            self.cmb_subject["values"] = subjects
            if subjects:
                self.cmb_subject.current(0)

            # sections of enrolled students
            cur.execute(
                """SELECT DISTINCT section FROM student
                   WHERE TRIM(course)=? AND CAST(year AS TEXT)=? AND CAST(sem AS TEXT)=?
                     AND section IS NOT NULL AND section != ''
                   ORDER BY section""",
                (course, year, sem),
            )
            secs = [r[0] for r in cur.fetchall()]
            self.cmb_section["values"] = ["All"] + secs
            self.var_section.set("All")
        finally:
            con.close()

    def fetch_students(self):
        date = self.var_date.get().strip()
        course = self.var_course.get().strip()
        year = self.var_year.get().strip()
        sem = self.var_sem.get().strip()
        sec = self.var_section.get().strip()
        subject = self.var_subject.get().strip()

        if not date:
            messagebox.showerror("Error", "Pick a date", parent=self.root)
            return
        if not course or not year or not sem:
            messagebox.showerror("Error", "Course, year and semester required", parent=self.root)
            return
        if not subject:
            messagebox.showerror(
                "Error",
                "Select Subject.\nSubjects are taken from Course for this Year & Sem.",
                parent=self.root,
            )
            return

        self.AttendanceTable.delete(*self.AttendanceTable.get_children())
        con = get_connection()
        cur = con.cursor()
        try:
            # Already saved attendance for this date+subject+batch?
            if sec and sec != "All":
                cur.execute(
                    """SELECT roll, name, course, year, sem, IFNULL(section,''), IFNULL(subject,''), status
                       FROM attendance
                       WHERE date=? AND TRIM(course)=? AND year=? AND sem=?
                         AND IFNULL(section,'')=? AND IFNULL(subject,'')=?
                       ORDER BY CAST(roll AS INTEGER), roll""",
                    (date, course, year, sem, sec, subject),
                )
            else:
                cur.execute(
                    """SELECT roll, name, course, year, sem, IFNULL(section,''), IFNULL(subject,''), status
                       FROM attendance
                       WHERE date=? AND TRIM(course)=? AND year=? AND sem=?
                         AND IFNULL(subject,'')=?
                       ORDER BY CAST(roll AS INTEGER), roll""",
                    (date, course, year, sem, subject),
                )
            existing = cur.fetchall()
            status_map = {}
            for row in existing:
                # roll -> status
                status_map[str(row[0])] = row[7] if len(row) > 7 else "Present"

            # Always load ALL enrolled students for this course + year + sem (+ sec)
            if sec and sec != "All":
                cur.execute(
                    """SELECT roll, name, course, year, sem, IFNULL(section,'')
                       FROM student
                       WHERE LOWER(TRIM(course))=LOWER(TRIM(?))
                         AND CAST(year AS TEXT)=CAST(? AS TEXT)
                         AND CAST(sem AS TEXT)=CAST(? AS TEXT)
                         AND IFNULL(section,'')=?
                       ORDER BY CAST(roll AS INTEGER), roll""",
                    (course, year, sem, sec),
                )
            else:
                cur.execute(
                    """SELECT roll, name, course, year, sem, IFNULL(section,'')
                       FROM student
                       WHERE LOWER(TRIM(course))=LOWER(TRIM(?))
                         AND CAST(year AS TEXT)=CAST(? AS TEXT)
                         AND CAST(sem AS TEXT)=CAST(? AS TEXT)
                       ORDER BY CAST(roll AS INTEGER), roll""",
                    (course, year, sem),
                )
            students = cur.fetchall()
            if not students:
                messagebox.showinfo("Info", "No students in this batch.", parent=self.root)
                return
            for st in students:
                roll_key = str(st[0])
                status = status_map.get(roll_key, "Present")
                self.AttendanceTable.insert(
                    "", END,
                    values=(st[0], st[1], st[2], st[3], st[4], st[5], subject, status),
                )
            saved = sum(1 for st in students if str(st[0]) in status_map)
            messagebox.showinfo("Info", f"{len(students)} students loaded.", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def toggle_status(self, _event=None):
        sel = self.AttendanceTable.focus()
        if not sel:
            return
        vals = list(self.AttendanceTable.item(sel, "values"))
        if not vals:
            return
        vals[-1] = "Absent" if str(vals[-1]).lower() == "present" else "Present"
        self.AttendanceTable.item(sel, values=vals)

    def save_attendance(self):
        rows = self.AttendanceTable.get_children()
        if not rows:
            messagebox.showerror("Error", "Load students first", parent=self.root)
            return
        subject = self.var_subject.get().strip()
        date = self.var_date.get().strip()
        if not subject or not date:
            messagebox.showerror("Error", "Date and Subject required", parent=self.root)
            return

        con = get_connection()
        cur = con.cursor()
        try:
            count = 0
            for item in rows:
                vals = self.AttendanceTable.item(item, "values")
                roll, name, course, year, sem, section, subj, status = vals
                status = "Absent" if str(status).strip() in ("", "--") else str(status)
                section = section or ""
                subj = subject
                cur.execute(
                    """SELECT aid FROM attendance
                       WHERE roll=? AND date=? AND TRIM(course)=? AND year=? AND sem=?
                         AND IFNULL(section,'')=? AND IFNULL(subject,'')=?""",
                    (str(roll), date, str(course).strip(), str(year), str(sem), section, subj),
                )
                if cur.fetchone():
                    cur.execute(
                        """UPDATE attendance SET status=?, name=?
                           WHERE roll=? AND date=? AND TRIM(course)=? AND year=? AND sem=?
                             AND IFNULL(section,'')=? AND IFNULL(subject,'')=?""",
                        (status, name, str(roll), date, str(course).strip(), str(year), str(sem), section, subj),
                    )
                else:
                    cur.execute(
                        """INSERT INTO attendance
                           (roll, name, course, year, sem, date, status, section, subject)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (str(roll), name, str(course).strip(), str(year), str(sem), date, status, section, subj),
                    )
                count += 1
            con.commit()
            messagebox.showinfo("Success", f"Attendance saved for {count} student(s) — {subject}", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def clear(self):
        self.AttendanceTable.delete(*self.AttendanceTable.get_children())

    def view_attendance(self):
        from view_attendance import attendanceReportClass
        win = Toplevel(self.root)
        attendanceReportClass(win)


if __name__ == "__main__":
    root = Tk()
    attendanceClass(root)
    root.mainloop()
