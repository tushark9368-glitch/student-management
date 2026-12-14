from tkinter import *
from tkinter import ttk, messagebox
from db_config import get_connection, ensure_tables
from ui_theme import (
    bind_mousewheel, polish_inputs,
    apply_theme, PRIMARY, ACCENT, BG, SUCCESS, INPUT_BG,
    FONT_TITLE, FONT_LABEL, FONT_BODY, FONT_BUTTON
)


def parse_subjects(raw):
    """Return list of (sid, name) from stored subjects string."""
    out = []
    if not raw:
        return out
    s = str(raw).strip()
    # JSON list?
    if s.startswith("["):
        try:
            import json
            data = json.loads(s)
            for item in data:
                if isinstance(item, dict):
                    out.append((str(item.get("id", "")).strip(), str(item.get("name", "")).strip()))
                else:
                    out.append(("", str(item).strip()))
            return out
        except Exception:
            pass
    for part in s.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" in part:
            sid, name = part.split(":", 1)
            out.append((sid.strip(), name.strip()))
        else:
            out.append(("", part))
    return out


def subjects_to_string(pairs):
    """Store as id:name, id:name"""
    parts = []
    for sid, name in pairs:
        sid, name = sid.strip(), name.strip()
        if not name:
            continue
        if sid:
            parts.append(f"{sid}:{name}")
        else:
            parts.append(name)
    return ", ".join(parts)


def subject_names_only(raw):
    return [name for sid, name in parse_subjects(raw) if name]


class CourseClass:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Courses")
        self.root.geometry("1280x700+30+25")
        self.root.minsize(1100, 600)
        self.root.config(bg=BG)
        apply_theme(self.root)
        polish_inputs(self.root)
        self.root.focus_force()
        ensure_tables()

        Label(
            self.root, text="  CampusERP — Courses", font=FONT_TITLE,
            bg=PRIMARY, fg="white", anchor="w"
        ).place(x=0, y=0, relwidth=1, height=48)

        self.var_course_id = StringVar()  # manual course ID
        self.var_course = StringVar()
        self.var_year = StringVar()
        self.var_semester = StringVar()
        self.var_search = StringVar()
        self.var_subjects = []  # list of (id_var, name_var)
        self.subject_rows = []
        self._internal_cid = None  # sqlite row id when editing

        Label(self.root, text="Course ID *", font=FONT_LABEL, bg=BG).place(x=20, y=60)
        self.txt_course_id = Entry(
            self.root, textvariable=self.var_course_id, font=FONT_LABEL, bg=INPUT_BG
        )
        self.txt_course_id.place(x=160, y=60, width=220, height=30)

        Label(self.root, text="Course Name *", font=FONT_LABEL, bg=BG).place(x=20, y=100)
        self.txt_courseName = Entry(
            self.root, textvariable=self.var_course, font=FONT_LABEL, bg=INPUT_BG
        )
        self.txt_courseName.place(x=160, y=100, width=220, height=30)

        Label(self.root, text="Year *", font=FONT_LABEL, bg=BG).place(x=20, y=140)
        self.txt_year = ttk.Combobox(
            self.root, textvariable=self.var_year, values=("1", "2", "3", "4"),
            font=FONT_BODY, state="readonly", justify=CENTER
        )
        self.txt_year.place(x=160, y=140, width=220, height=30)
        self.txt_year.set("Select")

        Label(self.root, text="Semester *", font=FONT_LABEL, bg=BG).place(x=20, y=180)
        self.txt_semester = ttk.Combobox(
            self.root, textvariable=self.var_semester,
            values=("1", "2", "3", "4", "5", "6", "7", "8"),
            font=FONT_BODY, state="readonly", justify=CENTER
        )
        self.txt_semester.place(x=160, y=180, width=220, height=30)
        self.txt_semester.set("Select")

        Label(self.root, text="Subjects *", font=FONT_LABEL, bg=BG).place(x=20, y=220)
        Label(
            self.root, text="", font=FONT_BODY, bg=BG, fg="#64748b"
        ).place(x=160, y=222)

        frame_container = Frame(self.root, bg=BG, bd=1, relief=RIDGE)
        frame_container.place(x=20, y=250, width=560, height=200)

        canvas = Canvas(frame_container, bg=BG, highlightthickness=0)
        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar = Scrollbar(frame_container, orient=VERTICAL, command=canvas.yview)
        scrollbar.pack(side=RIGHT, fill=Y)
        canvas.configure(yscrollcommand=scrollbar.set)
        self.subject_frame = Frame(canvas, bg=BG)
        canvas.create_window((0, 0), window=self.subject_frame, anchor="nw")
        self.subject_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        self.subject_canvas = canvas
        bind_mousewheel(canvas)

        # header
        Label(self.subject_frame, text="Sub ID", font=FONT_LABEL, bg=BG).grid(row=0, column=1, padx=4)
        Label(self.subject_frame, text="Subject Name", font=FONT_LABEL, bg=BG).grid(row=0, column=2, padx=4)

        for _ in range(3):
            self._add_subject_row()

        Button(
            self.root, text="➕  Add Subject", command=self._add_subject_row,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2"
        ).place(x=20, y=460, width=150, height=34)

        Button(
            self.root, text="💾  Save", font=FONT_BUTTON, bg=SUCCESS, fg="white",
            relief="flat", bd=0, cursor="hand2", command=self.add
        ).place(x=20, y=520, width=120, height=40)
        Button(
            self.root, text="✏️  Update", font=FONT_BUTTON, bg=ACCENT, fg="white",
            relief="flat", bd=0, cursor="hand2", command=self.update
        ).place(x=150, y=520, width=120, height=40)
        Button(
            self.root, text="🗑  Delete", font=FONT_BUTTON, bg=ACCENT, fg="white",
            relief="flat", bd=0, cursor="hand2", command=self.delete
        ).place(x=280, y=520, width=120, height=40)
        Button(
            self.root, text="🧹  Clear", font=FONT_BUTTON, bg=ACCENT, fg="white",
            relief="flat", bd=0, cursor="hand2", command=self.clear
        ).place(x=410, y=520, width=120, height=40)

        Label(self.root, text="Search", font=FONT_LABEL, bg=BG).place(x=620, y=60)
        Entry(
            self.root, textvariable=self.var_search, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=620, y=90, width=280, height=30)
        Button(
            self.root, text="🔍 Search", font=FONT_BUTTON, bg=ACCENT, fg="white",
            relief="flat", bd=0, cursor="hand2", command=self.search
        ).place(x=910, y=88, width=100, height=34)
        Button(
            self.root, text="📋 All", font=FONT_BUTTON, bg=ACCENT, fg="white",
            relief="flat", bd=0, cursor="hand2", command=self.show
        ).place(x=1020, y=88, width=80, height=34)

        self.C_Frame = Frame(self.root, bd=2, relief=RIDGE)
        self.C_Frame.place(x=600, y=140, width=660, height=500)
        scrolly = Scrollbar(self.C_Frame, orient=VERTICAL)
        scrollx = Scrollbar(self.C_Frame, orient=HORIZONTAL)
        self.CourseTable = ttk.Treeview(
            self.C_Frame,
            columns=("course_id", "name", "year", "semester", "subjects"),
            xscrollcommand=scrollx.set, yscrollcommand=scrolly.set
        )
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.CourseTable.xview)
        scrolly.config(command=self.CourseTable.yview)
        for c, h, w in [
            ("course_id", "Course ID", 120), ("name", "Name", 100),
            ("year", "Year", 50), ("semester", "Sem", 50), ("subjects", "Subjects", 280),
        ]:
            self.CourseTable.heading(c, text=h)
            self.CourseTable.column(c, width=w, minwidth=70 if c=="course_id" else 40)
        self.CourseTable["show"] = "headings"
        self.CourseTable.pack(fill=BOTH, expand=1)
        bind_mousewheel(self.CourseTable)
        self.CourseTable.bind("<ButtonRelease-1>", self.get_data)

        # blank until search / All
        self.CourseTable.delete(*self.CourseTable.get_children())
        try:
            self.root.after_idle(lambda: polish_inputs(self.root))
        except Exception:
            pass

    def _add_subject_row(self):
        i = len(self.var_subjects) + 1
        id_var, name_var = StringVar(), StringVar()
        self.var_subjects.append((id_var, name_var))
        lbl = Label(self.subject_frame, text=f"Sub {i}", font=FONT_BODY, bg=BG)
        ent_id = Entry(self.subject_frame, textvariable=id_var, font=FONT_BODY, bg=INPUT_BG, width=10)
        ent_name = Entry(self.subject_frame, textvariable=name_var, font=FONT_BODY, bg=INPUT_BG, width=22)
        r = len(self.subject_rows) + 1
        lbl.grid(row=r, column=0, padx=4, pady=3, sticky=W)
        ent_id.grid(row=r, column=1, padx=4, pady=3)
        ent_name.grid(row=r, column=2, padx=4, pady=3)
        self.subject_rows.append((lbl, ent_id, ent_name))
        self.subject_canvas.configure(scrollregion=self.subject_canvas.bbox("all"))

    def _reset_subjects(self, pairs=None):
        for widgets in self.subject_rows:
            for w in widgets:
                w.destroy()
        self.subject_rows.clear()
        self.var_subjects.clear()
        pairs = pairs or []
        count = max(3, len(pairs))
        for i in range(count):
            self._add_subject_row()
            if i < len(pairs):
                self.var_subjects[i][0].set(pairs[i][0])
                self.var_subjects[i][1].set(pairs[i][1])

    def get_subjects_pairs(self):
        pairs = []
        for id_var, name_var in self.var_subjects:
            sid, name = id_var.get().strip(), name_var.get().strip()
            if name:
                pairs.append((sid, name))
        return pairs

    def clear(self, keep_table=False):
        self.var_course_id.set("")
        self.var_course.set("")
        self.var_year.set("Select")
        self.var_semester.set("Select")
        self.var_search.set("")
        self._internal_cid = None
        self._reset_subjects()
        self.txt_course_id.config(state=NORMAL)
        if not keep_table:
            self.CourseTable.delete(*self.CourseTable.get_children())

    def add(self):
        course_id = self.var_course_id.get().strip()
        name = self.var_course.get().strip()
        year = self.var_year.get()
        sem = self.var_semester.get()
        pairs = self.get_subjects_pairs()
        if not course_id:
            messagebox.showerror("Error", "Course ID is required", parent=self.root)
            return
        if not name:
            messagebox.showerror("Error", "Course Name is required", parent=self.root)
            return
        if year in ("", "Select") or sem in ("", "Select"):
            messagebox.showerror("Error", "Year and Semester are required", parent=self.root)
            return
        if not pairs:
            messagebox.showerror("Error", "At least one subject (with name) is required", parent=self.root)
            return
        for sid, sname in pairs:
            if not sid:
                messagebox.showerror("Error", f"Subject ID required for '{sname}'", parent=self.root)
                return
        # unique subject ids within course
        sids = [s for s, _ in pairs]
        if len(sids) != len(set(sids)):
            messagebox.showerror("Error", "Subject IDs must be unique within a course", parent=self.root)
            return

        subjects = subjects_to_string(pairs)
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT cid FROM course WHERE course_id=?", (course_id,))
            if cur.fetchone():
                messagebox.showerror("Error", "Course ID already exists", parent=self.root)
                return
            cur.execute(
                "SELECT cid FROM course WHERE TRIM(name)=? AND year=? AND semester=?",
                (name, year, sem),
            )
            if cur.fetchone():
                messagebox.showerror(
                    "Error",
                    "This course already exists for that year and semester.",
                    parent=self.root,
                )
                return
            cur.execute(
                "INSERT INTO course (course_id, name, year, semester, subjects) VALUES (?, ?, ?, ?, ?)",
                (course_id, name, year, sem, subjects),
            )
            con.commit()
            messagebox.showinfo("Success", "Course saved.", parent=self.root)
            self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def update(self):
        course_id = self.var_course_id.get().strip()
        name = self.var_course.get().strip()
        year = self.var_year.get()
        sem = self.var_semester.get()
        pairs = self.get_subjects_pairs()
        if not self._internal_cid and not course_id:
            messagebox.showerror("Error", "Select a course from search results first", parent=self.root)
            return
        if not pairs or any(not s for s, n in pairs):
            messagebox.showerror("Error", "Each subject needs Subject ID and Name", parent=self.root)
            return
        subjects = subjects_to_string(pairs)
        con = get_connection()
        cur = con.cursor()
        try:
            if self._internal_cid:
                cur.execute("SELECT cid FROM course WHERE cid=?", (self._internal_cid,))
            else:
                cur.execute("SELECT cid FROM course WHERE course_id=?", (course_id,))
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error", "Course not found", parent=self.root)
                return
            cid = row[0]
            cur.execute(
                "SELECT cid FROM course WHERE course_id=? AND cid<>?",
                (course_id, cid),
            )
            if cur.fetchone():
                messagebox.showerror("Error", "Another course already uses this Course ID", parent=self.root)
                return
            cur.execute(
                "SELECT cid FROM course WHERE TRIM(name)=? AND year=? AND semester=? AND cid<>?",
                (name, year, sem, cid),
            )
            if cur.fetchone():
                messagebox.showerror("Error", "Name + Year + Sem conflict with another course", parent=self.root)
                return
            cur.execute(
                "UPDATE course SET course_id=?, name=?, year=?, semester=?, subjects=? WHERE cid=?",
                (course_id, name, year, sem, subjects, cid),
            )
            con.commit()
            messagebox.showinfo("Success", "Updated.", parent=self.root)
            self.clear()
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def delete(self):
        course_id = self.var_course_id.get().strip()
        if not self._internal_cid and not course_id:
            messagebox.showerror("Error", "Select a course first", parent=self.root)
            return
        con = get_connection()
        cur = con.cursor()
        try:
            if self._internal_cid:
                cur.execute("SELECT cid, name FROM course WHERE cid=?", (self._internal_cid,))
            else:
                cur.execute("SELECT cid, name FROM course WHERE course_id=?", (course_id,))
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error", "Course not found", parent=self.root)
                return
            if messagebox.askyesno("Confirm", f"Delete course '{row[1]}'?", parent=self.root):
                cur.execute("DELETE FROM course WHERE cid=?", (row[0],))
                con.commit()
                messagebox.showinfo("Deleted", "Deleted.", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def get_data(self, _ev=None):
        r = self.CourseTable.focus()
        content = self.CourseTable.item(r)
        row = content["values"]
        if not row or len(row) < 5:
            return
        # values: course_id, name, year, semester, subjects  — need cid from DB
        course_id = str(row[0])
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT cid, course_id, name, year, semester, subjects FROM course WHERE course_id=?", (course_id,))
            full = cur.fetchone()
        finally:
            con.close()
        if not full:
            return
        self._internal_cid = full[0]
        self.var_course_id.set(str(full[1] or ""))
        self.var_course.set(str(full[2] or ""))
        self.var_year.set(str(full[3] or "Select"))
        self.var_semester.set(str(full[4] or "Select"))
        pairs = parse_subjects(full[5])
        self._reset_subjects(pairs)

    def _fill_table(self, rows):
        self.CourseTable.delete(*self.CourseTable.get_children())
        for r in rows:
            # r may be full row with cid
            if len(r) >= 6:
                # cid, course_id, name, year, semester, subjects
                self.CourseTable.insert("", END, values=(r[1] or r[0], r[2], r[3], r[4], r[5]))
            elif len(r) >= 5:
                self.CourseTable.insert("", END, values=r[:5])

    def show(self):
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                "SELECT cid, course_id, name, year, semester, subjects FROM course ORDER BY course_id COLLATE NOCASE, name"
            )
            self._fill_table(cur.fetchall())
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def search(self):
        term = self.var_search.get().strip()
        if not term:
            messagebox.showerror("Error", "Enter ID or name", parent=self.root)
            return
        con = get_connection()
        cur = con.cursor()
        try:
            # 1) exact Course ID match (preferred)
            cur.execute(
                """SELECT cid, course_id, name, year, semester, subjects FROM course
                   WHERE course_id = ? OR CAST(cid AS TEXT) = ?
                   ORDER BY course_id COLLATE NOCASE""",
                (term, term),
            )
            rows = cur.fetchall()
            # 2) if no exact ID, match name or subject id/name (not loose course_id LIKE)
            if not rows:
                like = f"%{term}%"
                cur.execute(
                    """SELECT cid, course_id, name, year, semester, subjects FROM course
                       WHERE name LIKE ? OR subjects LIKE ?
                       ORDER BY course_id COLLATE NOCASE""",
                    (like, like),
                )
                rows = cur.fetchall()
            self._fill_table(rows)
            if not rows:
                messagebox.showinfo("Info", "Nothing found.", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()


if __name__ == "__main__":
    root = Tk()
    CourseClass(root)
    root.mainloop()
