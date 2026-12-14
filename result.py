from course import subject_names_only
from tkinter import *
from tkinter import ttk, messagebox
import json
from db_config import get_connection, ensure_tables
from ui_theme import apply_theme, polish_inputs, PRIMARY, ACCENT, BG, SUCCESS, INPUT_BG, FONT_TITLE, FONT_LABEL, FONT_BODY, FONT_BUTTON, FONT_HEADING, CARD, TEXT


class resultClass:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Enter Results")
        self.root.geometry("1280x700+30+25")
        self.root.minsize(1100, 600)
        self.root.config(bg=BG)
        apply_theme(self.root)
        polish_inputs(self.root)
        try:
            self.root.after_idle(lambda: polish_inputs(self.root))
        except Exception:
            pass
        self.root.focus_force()

        ensure_tables()

        self.var_roll = StringVar()
        self.var_name = StringVar()
        self.var_course = StringVar()
        self.var_year = StringVar()
        self.var_sem = StringVar()
        self.var_exam_type = StringVar()
        self.var_total_marks = StringVar()
        self.var_obt_marks = StringVar()
        self.var_percentage = StringVar()
        self.subject_vars = {}
        self.roll_list = []
        self.fetch_roll()

        Label(
            self.root, text="  CampusERP — Enter Results", font=FONT_TITLE,
            bg=PRIMARY, fg="white", anchor="w"
        ).place(x=0, y=0, relwidth=1, height=48)

        Label(self.root, text="Roll No", font=FONT_LABEL, bg=BG).place(x=50, y=80)
        self.txt_student = Entry(
            self.root, textvariable=self.var_roll, font=FONT_BODY, bg=INPUT_BG, fg=TEXT,
            insertbackground=TEXT
        )
        self.txt_student.place(x=220, y=80, width=200, height=30)
        Label(self.root, text="", font=FONT_BODY, bg=BG, fg="#64748b").place(x=220, y=112)

        Button(
            self.root, text="🔍  Search", font=FONT_LABEL,
            bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2", command=self.search
        ).place(x=440, y=80, width=120, height=30)

        Label(self.root, text="Name", font=FONT_LABEL, bg=BG).place(x=50, y=130)
        Entry(
            self.root, textvariable=self.var_name, font=FONT_BODY,
            bg=INPUT_BG, state="readonly"
        ).place(x=220, y=130, width=250)

        Label(self.root, text="Course", font=FONT_LABEL, bg=BG).place(x=50, y=180)
        Entry(
            self.root, textvariable=self.var_course, font=FONT_BODY,
            bg=INPUT_BG, state="readonly"
        ).place(x=220, y=180, width=250)

        Label(self.root, text="Year", font=FONT_LABEL, bg=BG).place(x=50, y=230)
        Entry(
            self.root, textvariable=self.var_year, font=FONT_BODY,
            bg=INPUT_BG, state="readonly"
        ).place(x=220, y=230, width=250)

        Label(self.root, text="Semester", font=FONT_LABEL, bg=BG).place(x=50, y=280)
        Entry(
            self.root, textvariable=self.var_sem, font=FONT_BODY,
            bg=INPUT_BG, state="readonly"
        ).place(x=220, y=280, width=250)

        Label(self.root, text="Exam Type", font=FONT_LABEL, bg=BG).place(x=50, y=330)
        self.txt_exam_type = ttk.Combobox(
            self.root, textvariable=self.var_exam_type, values=['CT1', 'CT2', 'PUT', 'Assignment 1', 'Assignment 2', 'Assignment 3', 'Assignment 4', 'Assignment 5', 'CT1 Lab', 'CT2 Lab'],
            font=FONT_BODY, state="readonly", justify=CENTER
        )
        self.txt_exam_type.place(x=220, y=330, width=250)
        self.txt_exam_type.set("Select")

        frame_container = Frame(self.root, bg=BG, bd=2, relief=RIDGE)
        frame_container.place(x=50, y=380, width=700, height=250)

        self.canvas = Canvas(frame_container, bg=BG)
        self.canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar = Scrollbar(frame_container, orient=VERTICAL, command=self.canvas.yview)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.frame_subjects = Frame(self.canvas, bg=BG)
        self.canvas.create_window((0, 0), window=self.frame_subjects, anchor="nw")

        def on_frame_configure(event):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

        self.frame_subjects.bind("<Configure>", on_frame_configure)

        frame_right = Frame(self.root, bg=BG, bd=2, relief=RIDGE)
        frame_right.place(x=800, y=80, width=370, height=220)

        Label(
            frame_right, text="Result Summary", font=FONT_HEADING,
            bg=PRIMARY, fg="white"
        ).pack(side=TOP, fill=X)

        Label(frame_right, text="Marks Obtained:", font=FONT_LABEL, bg=BG).place(x=20, y=60)
        Entry(
            frame_right, textvariable=self.var_obt_marks, font=FONT_LABEL,
            bg=INPUT_BG, state="readonly"
        ).place(x=230, y=60, width=120)

        Label(frame_right, text="Out of (Max Total):", font=FONT_LABEL, bg=BG).place(x=20, y=110)
        Entry(
            frame_right, textvariable=self.var_total_marks, font=FONT_LABEL,
            bg=INPUT_BG, state="readonly"
        ).place(x=230, y=110, width=120)

        Label(frame_right, text="Percentage:", font=FONT_LABEL, bg=BG).place(x=20, y=160)
        Entry(
            frame_right, textvariable=self.var_percentage, font=FONT_LABEL,
            bg=INPUT_BG, state="readonly"
        ).place(x=230, y=160, width=120)

        Button(
            self.root, text="💾  Submit", font=FONT_LABEL,
            bg=SUCCESS, activebackground="lightgreen", cursor="hand2", command=self.add
        ).place(x=300, y=650, width=120, height=40)
        Button(
            self.root, text="🧹  Clear", font=FONT_LABEL,
            bg="#94a3b8", cursor="hand2", command=self.clear
        ).place(x=450, y=650, width=120, height=40)

    def fetch_roll(self):
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT roll FROM student ORDER BY roll")
            rows = cur.fetchall()
            self.roll_list = [str(r[0]) for r in rows]
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
            self.roll_list = []
        finally:
            con.close()

    def search(self):
        if not self.var_roll.get().strip():
            messagebox.showerror("Error", "Enter student roll number", parent=self.root)
            return
        self.clear_subjects_frame()
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                "SELECT name, course, year, sem FROM student WHERE roll=?",
                (self.var_roll.get().strip(),),
            )
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error", "No Record Found", parent=self.root)
                return
            self.var_name.set(row[0] or "")
            self.var_course.set(row[1] or "")
            self.var_year.set(row[2] or "")
            self.var_sem.set(row[3] or "")
            cur.execute(
                "SELECT subjects FROM course WHERE TRIM(name)=? AND year=? AND semester=?",
                (str(row[1]).strip(), str(row[2]), str(row[3])),
            )
            course_row = cur.fetchone()
            if not course_row:
                cur.execute("SELECT subjects FROM course WHERE TRIM(name)=?", (str(row[1]).strip(),))
                course_row = cur.fetchone()
            if course_row and course_row[0]:
                subjects = subject_names_only(course_row[0])
                if subjects:
                    self.show_subjects(subjects)
                else:
                    messagebox.showerror("Error", "No subjects found for this course", parent=self.root)
            else:
                messagebox.showerror("Error", "No subjects found for this course", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def show_subjects(self, subjects):
        """Each subject: faculty enters obtained marks AND max marks (not fixed to 100)."""
        self.clear_subjects_frame()
        Label(
            self.frame_subjects,
            text="Enter Obtained / Max for each subject (faculty decides max marks)",
            font=FONT_LABEL, bg=BG,
        ).pack(anchor=W, padx=10, pady=5)

        header = Frame(self.frame_subjects, bg=BG)
        header.pack(fill=X, padx=10)
        Label(header, text="Subject", font=FONT_LABEL, bg=BG, width=22, anchor=W).pack(side=LEFT)
        Label(header, text="Obtained", font=FONT_LABEL, bg=BG, width=10).pack(side=LEFT, padx=4)
        Label(header, text="Max Marks", font=FONT_LABEL, bg=BG, width=10).pack(side=LEFT, padx=4)

        self.subject_vars = {}  # sub -> (obt_var, max_var)
        for sub in subjects:
            rowf = Frame(self.frame_subjects, bg=BG)
            rowf.pack(fill=X, padx=10, pady=3)
            Label(rowf, text=sub, font=FONT_BODY, bg=BG, width=22, anchor=W).pack(side=LEFT)
            obt = StringVar()
            mx = StringVar()
            e1 = Entry(rowf, textvariable=obt, font=FONT_BODY, bg=INPUT_BG, width=10)
            e1.pack(side=LEFT, padx=4)
            e2 = Entry(rowf, textvariable=mx, font=FONT_BODY, bg=INPUT_BG, width=10)
            e2.pack(side=LEFT, padx=4)
            obt.trace_add("write", lambda *_: self.update_totals())
            mx.trace_add("write", lambda *_: self.update_totals())
            self.subject_vars[sub] = (obt, mx)

    def clear_subjects_frame(self):
        for widget in self.frame_subjects.winfo_children():
            widget.destroy()
        self.subject_vars = {}

    def update_totals(self):
        total_obt = 0
        total_full = 0
        for obt_var, max_var in self.subject_vars.values():
            o = obt_var.get().strip()
            m = max_var.get().strip()
            if o.replace(".", "", 1).isdigit():
                total_obt += float(o)
            if m.replace(".", "", 1).isdigit():
                total_full += float(m)
        per = (total_obt / total_full * 100) if total_full > 0 else 0
        self.var_obt_marks.set(str(int(total_obt) if total_obt == int(total_obt) else round(total_obt, 2)))
        self.var_total_marks.set(str(int(total_full) if total_full == int(total_full) else round(total_full, 2)))
        self.var_percentage.set(f"{per:.2f}")

    def add(self):
        if self.var_name.get() == "":
            messagebox.showerror("Error", "Please first search a student", parent=self.root)
            return
        if self.var_exam_type.get() in ("", "Select"):
            messagebox.showerror("Error", "Please select Exam Type", parent=self.root)
            return
        if not self.subject_vars:
            messagebox.showerror("Error", "No subjects found", parent=self.root)
            return

        marks_data = {}
        for sub, (obt_var, max_var) in self.subject_vars.items():
            o = obt_var.get().strip()
            m = max_var.get().strip()
            if o == "" or m == "":
                messagebox.showerror("Error", f"Enter obtained and max marks for {sub}", parent=self.root)
                return
            try:
                obt = float(o)
                mx = float(m)
            except ValueError:
                messagebox.showerror("Error", f"Marks for {sub} must be numbers", parent=self.root)
                return
            if mx <= 0:
                messagebox.showerror("Error", f"Max marks for {sub} must be greater than 0", parent=self.root)
                return
            if obt < 0 or obt > mx:
                messagebox.showerror(
                    "Error",
                    f"Obtained marks for {sub} must be between 0 and {mx}",
                    parent=self.root,
                )
                return
            marks_data[sub] = {"obtained": obt, "max": mx}

        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT * FROM result
                   WHERE roll=? AND course=? AND year=? AND sem=? AND exam_type=?""",
                (
                    self.var_roll.get(),
                    self.var_course.get(),
                    self.var_year.get(),
                    self.var_sem.get(),
                    self.var_exam_type.get(),
                ),
            )
            if cur.fetchone():
                messagebox.showerror(
                    "Error", "Result already exists for this Year, Sem & Exam", parent=self.root
                )
                return

            # Pass if every subject has >= 33% of its own max
            status = "Pass"
            for sub, d in marks_data.items():
                if d["max"] > 0 and (d["obtained"] / d["max"] * 100) < 33:
                    status = "Fail"
                    break

            total_obt = sum(d["obtained"] for d in marks_data.values())
            total_full = sum(d["max"] for d in marks_data.values())
            percentage = (total_obt / total_full * 100) if total_full else 0

            cur.execute(
                """INSERT INTO result
                   (roll, name, course, year, sem, exam_type, marks_json, total_marks, full_marks, percentage, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    self.var_roll.get(),
                    self.var_name.get(),
                    self.var_course.get(),
                    self.var_year.get(),
                    self.var_sem.get(),
                    self.var_exam_type.get(),
                    json.dumps(marks_data),
                    int(round(total_obt)),
                    int(round(total_full)),
                    round(percentage, 2),
                    status,
                ),
            )
            con.commit()
            messagebox.showinfo("Success", f"Result added successfully ({status})", parent=self.root)
            self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def clear(self):
        self.var_roll.set("")
        self.var_name.set("")
        self.var_course.set("")
        self.var_year.set("")
        self.var_sem.set("")
        self.var_exam_type.set("Select")
        self.var_total_marks.set("")
        self.var_obt_marks.set("")
        self.var_percentage.set("")
        self.clear_subjects_frame()


if __name__ == "__main__":
    root = Tk()
    obj = resultClass(root)
    root.mainloop()
