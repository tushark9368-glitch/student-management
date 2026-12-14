from ui_theme import bind_mousewheel, polish_inputs, attach_password_toggle, attach_date_picker, validate_min_age
from tkinter import *
from tkinter import ttk, messagebox
try:
    from tkcalendar import DateEntry # type: ignore
    HAS_CAL = True
except ImportError:
    HAS_CAL = False
from db_config import get_connection, ensure_tables
from ui_theme import apply_theme, PRIMARY, ACCENT, BG, CARD, SUCCESS, INPUT_BG, FONT_TITLE, FONT_LABEL, FONT_BODY, FONT_BUTTON, TEXT


class studentClass:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Students")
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

        # Title
        Label(
            self.root,
            text="  CampusERP — Students",
            font=FONT_TITLE,
            bg=PRIMARY,
            fg="white",
            anchor="w",
        ).place(x=0, y=0, relwidth=1, height=48)

        # Variables
        self.var_roll = StringVar()
        self.var_name = StringVar()
        self.var_email = StringVar()
        self.var_gender = StringVar()
        self.var_dob = StringVar()
        self.var_contact = StringVar()
        self.var_course = StringVar()
        self.var_course_id = StringVar()
        self.var_a_date = StringVar()
        self.var_state = StringVar()
        self.var_city = StringVar()
        self.var_pin = StringVar()
        self.var_year = StringVar()
        self.var_sem = StringVar()
        self.var_section = StringVar()
        self.var_password = StringVar()
        self.var_search = StringVar()

        # ===== Column 1 =====
        Label(self.root, text="Roll No", font=FONT_LABEL, bg=BG).place(x=10, y=60)
        Label(self.root, text="Name", font=FONT_LABEL, bg=BG).place(x=10, y=100)
        Label(self.root, text="Email", font=FONT_LABEL, bg=BG).place(x=10, y=140)
        Label(self.root, text="Gender", font=FONT_LABEL, bg=BG).place(x=10, y=180)
        Label(self.root, text="State", font=FONT_LABEL, bg=BG).place(x=10, y=220)
        Label(self.root, text="Address", font=FONT_LABEL, bg=BG).place(x=10, y=260)

        self.txt_roll = Entry(
            self.root, textvariable=self.var_roll, font=FONT_LABEL, bg=INPUT_BG
        )
        self.txt_roll.place(x=150, y=60, width=200)

        Entry(
            self.root, textvariable=self.var_name, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=150, y=100, width=200)

        Entry(
            self.root, textvariable=self.var_email, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=150, y=140, width=200)

        self.txt_gender = ttk.Combobox(
            self.root,
            textvariable=self.var_gender,
            values=("Select", "Male", "Female", "Other"),
            font=FONT_LABEL,
            state="readonly",
            justify=CENTER,
        )
        self.txt_gender.place(x=150, y=180, width=200)
        self.txt_gender.current(0)

        Entry(
            self.root, textvariable=self.var_state, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=150, y=220, width=150)

        Label(self.root, text="City", font=FONT_LABEL, bg=BG).place(x=310, y=220)
        Entry(
            self.root, textvariable=self.var_city, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=360, y=220, width=100)

        Label(self.root, text="Pin", font=FONT_LABEL, bg=BG).place(x=470, y=220)
        Entry(
            self.root, textvariable=self.var_pin, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=510, y=220, width=120)

        self.txt_address = Text(self.root, font=FONT_LABEL, bg=INPUT_BG)
        self.txt_address.place(x=150, y=260, width=540, height=100)

        # ===== Column 2 =====
        Label(self.root, text="D.O.B", font=FONT_LABEL, bg=BG).place(x=360, y=60)
        Label(self.root, text="Contact", font=FONT_LABEL, bg=BG).place(x=360, y=100)
        Label(self.root, text="Session", font=FONT_LABEL, bg=BG).place(x=360, y=140)
        Label(self.root, text="Course ID", font=FONT_LABEL, bg=BG).place(x=360, y=180)
        Label(self.root, text="Year", font=FONT_LABEL, bg=BG).place(x=700, y=60)
        Label(self.root, text="Semester", font=FONT_LABEL, bg=BG).place(x=700, y=100)

        self.course_list = []
        self.fetch_course()

        Entry(
            self.root, textvariable=self.var_dob, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=480, y=60, width=160, height=28)
        attach_date_picker(self.root, self.var_dob, x=650, y=58)

        Entry(
            self.root, textvariable=self.var_contact, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=480, y=100, width=200)

        Entry(
            self.root, textvariable=self.var_a_date, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=480, y=140, width=200)
        # session e.g. 2024-25

        Entry(
            self.root, textvariable=self.var_course_id, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=480, y=180, width=70, height=28)
        Button(
            self.root, text="Load", font=FONT_BUTTON, bg=ACCENT, fg="white",
            relief="flat", bd=0, cursor="hand2", command=self.load_course_by_id
        ).place(x=555, y=178, width=55, height=30)
        self.txt_course = Entry(
            self.root, textvariable=self.var_course, font=FONT_LABEL, bg=INPUT_BG, state="readonly"
        )
        self.txt_course.place(x=620, y=180, width=140, height=28)

        # Year & Sem auto-filled from Course ID (not manual)
        self.txt_year = Entry(
            self.root, textvariable=self.var_year, font=FONT_LABEL, bg=INPUT_BG, state="readonly"
        )
        self.txt_year.place(x=820, y=60, width=150, height=28)

        self.txt_sem = Entry(
            self.root, textvariable=self.var_sem, font=FONT_LABEL, bg=INPUT_BG, state="readonly"
        )
        self.txt_sem.place(x=820, y=100, width=150, height=28)

        Label(self.root, text="Section", font=FONT_LABEL, bg=BG).place(x=700, y=140)
        self.txt_section = ttk.Combobox(
            self.root, textvariable=self.var_section,
            values=("A", "B", "C", "D", "E", "F"),
            font=FONT_LABEL, state="readonly", justify=CENTER,
        )
        self.txt_section.place(x=820, y=140, width=150)
        self.txt_section.set("Select")

        Label(self.root, text="Login Password", font=FONT_LABEL, bg=BG).place(x=700, y=180)
        self.txt_password = Entry(
            self.root, textvariable=self.var_password, font=FONT_LABEL, bg=INPUT_BG, show="*"
        )
        self.txt_password.place(x=820, y=180, width=120)
        attach_password_toggle(self.root, self.txt_password, x=945, y=180, width=30, height=28)
        Label(
            self.root, text="",
            font=("Segoe UI", 9), bg=BG, fg="#64748b"
        ).place(x=700, y=208)

        # Buttons
        Button(
            self.root, text="➕  Add", font=FONT_LABEL, bg=ACCENT, fg="white", relief="flat", bd=0,
            cursor="hand2", command=self.add
        ).place(x=150, y=380, width=110, height=40)
        Button(
            self.root, text="✏️  Update", font=FONT_LABEL, bg=ACCENT, fg="white", relief="flat", bd=0,
            cursor="hand2", command=self.update
        ).place(x=270, y=380, width=110, height=40)
        Button(
            self.root, text="🗑  Delete", font=FONT_LABEL, bg=ACCENT, fg="white", relief="flat", bd=0,
            cursor="hand2", command=self.delete
        ).place(x=390, y=380, width=110, height=40)
        Button(
            self.root, text="🧹  Clear", font=FONT_LABEL, bg=ACCENT, fg="white", relief="flat", bd=0,
            cursor="hand2", command=self.clear
        ).place(x=510, y=380, width=110, height=40)

        # Search (placed above the table — not over password fields)
        Label(self.root, text="Search Roll", font=FONT_LABEL, bg=BG).place(x=700, y=230)
        Entry(
            self.root, textvariable=self.var_search, font=FONT_LABEL, bg=INPUT_BG
        ).place(x=820, y=230, width=140, height=28)
        Button(
            self.root, text="🔍 Search", font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", bd=0,
            cursor="hand2", command=self.search
        ).place(x=970, y=228, width=100, height=32)

        # Table
        self.C_Frame = Frame(self.root, bd=2, relief=RIDGE)
        self.C_Frame.place(x=700, y=270, width=550, height=380)

        scrollx = Scrollbar(self.C_Frame, orient=HORIZONTAL)
        scrolly = Scrollbar(self.C_Frame, orient=VERTICAL)
        self.StudentTable = ttk.Treeview(
            self.C_Frame,
            columns=(
                "roll", "name", "email", "gender", "dob", "contact", "admission",
                "course", "year", "sem", "section", "state", "city", "pin", "address",
            ),
            xscrollcommand=scrollx.set,
            yscrollcommand=scrolly.set,
        )
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.StudentTable.xview)
        scrolly.config(command=self.StudentTable.yview)

        headings = {
            "roll": "Roll", "name": "Name", "email": "Email", "gender": "Gender",
            "dob": "D.O.B", "contact": "Contact", "admission": "Session",
            "course": "Course", "year": "Year", "sem": "Sem", "section": "Sec", "state": "State",
            "city": "City", "pin": "Pin", "address": "Address",
        }
        for col, text in headings.items():
            self.StudentTable.heading(col, text=text)
            self.StudentTable.column(col, width=100)
        self.StudentTable["show"] = "headings"
        self.StudentTable.pack(fill=BOTH, expand=1)
        bind_mousewheel(self.StudentTable)
        self.StudentTable.bind("<ButtonRelease-1>", self.get_data)

        # table blank until Search
        self.StudentTable.delete(*self.StudentTable.get_children())
        try:
            self.root.after_idle(lambda: polish_inputs(self.root))
        except Exception:
            pass

    def clear(self):
        self.var_roll.set("")
        self.var_name.set("")
        self.var_email.set("")
        self.txt_gender.set("Select")
        self.var_dob.set("")
        self.var_contact.set("")
        self.var_a_date.set("")
        self.var_course_id.set("")
        self._set_readonly_fields("", "", "")
        self.var_section.set("Select")
        self.var_password.set("")
        self.var_state.set("")
        self.var_city.set("")
        self.var_pin.set("")
        self.txt_address.delete("1.0", END)
        self.txt_roll.config(state=NORMAL)
        self.var_search.set("")
        self.StudentTable.delete(*self.StudentTable.get_children())

    def delete(self):
        if self.var_roll.get().strip() == "":
            messagebox.showerror("Error", "Roll No. is required", parent=self.root)
            return
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT * FROM student WHERE roll=?", (self.var_roll.get(),))
            row = cur.fetchone()
            if row is None:
                messagebox.showerror("Error", "Select a student first.", parent=self.root)
                return
            op = messagebox.askyesno("Confirm", "Delete this student?", parent=self.root)
            if op:
                cur.execute("DELETE FROM student WHERE roll=?", (self.var_roll.get(),))
                con.commit()
                messagebox.showinfo("Deleted", "Deleted.", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def get_data(self, ev):
        r = self.StudentTable.focus()
        content = self.StudentTable.item(r)
        row = content["values"]
        if not row or len(row) < 10:
            return
        self.txt_roll.config(state="readonly")
        self.var_roll.set(row[0])
        self.var_name.set(row[1])
        self.var_email.set(row[2])
        self.txt_gender.set(row[3] if row[3] else "Select")
        self.var_dob.set(row[4])
        self.var_contact.set(row[5])
        self.var_a_date.set(row[6])
        # resolve course id for this name+year+sem
        try:
            con = get_connection()
            cur = con.cursor()
            cur.execute(
                """SELECT course_id, cid FROM course
                   WHERE TRIM(name)=? AND CAST(year AS TEXT)=? AND CAST(semester AS TEXT)=?""",
                (str(row[7] or "").strip(), str(row[8] or ""), str(row[9] or "")),
            )
            crow = cur.fetchone()
            con.close()
            if crow:
                # prefer manual course_id; fall back to cid only if empty
                cid_val = (crow[0] if crow[0] not in (None, "") else crow[1])
                self.var_course_id.set(str(cid_val))
            else:
                self.var_course_id.set("")
        except Exception:
            self.var_course_id.set("")
        self._set_readonly_fields(
            str(row[7] or ""),
            str(row[8] or ""),
            str(row[9] or ""),
        )
        self.var_section.set(str(row[10]) if len(row) > 10 and row[10] else "Select")
        self.var_state.set(row[11] if len(row) > 11 else "")
        self.var_city.set(row[12] if len(row) > 12 else "")
        self.var_pin.set(row[13] if len(row) > 13 else "")
        self.txt_address.delete("1.0", END)
        self.txt_address.insert("1.0", row[14] if len(row) > 14 and row[14] else "")
        # load password from DB for edit
        try:
            con = get_connection()
            cur = con.cursor()
            cur.execute("SELECT password FROM student WHERE roll=?", (row[0],))
            pw = cur.fetchone()
            con.close()
            self.var_password.set(pw[0] if pw and pw[0] else "")
        except Exception:
            self.var_password.set("")

    def add(self):
        roll = self.var_roll.get().strip()
        name = self.var_name.get().strip()
        email = self.var_email.get().strip()
        gender = self.var_gender.get()
        dob = self.var_dob.get().strip()
        contact = self.var_contact.get().strip()
        session = self.var_a_date.get().strip()
        course_id = self.var_course_id.get().strip()
        course = self.var_course.get().strip()
        year = self.var_year.get().strip()
        sem = self.var_sem.get().strip()
        section = self.var_section.get()
        state = self.var_state.get().strip()
        city = self.var_city.get().strip()
        pin = self.var_pin.get().strip()
        address = self.txt_address.get("1.0", END).strip()
        password = self.var_password.get().strip()

        if not roll:
            messagebox.showerror("Error", "Roll No is required (number)", parent=self.root)
            return
        if not roll.isdigit():
            messagebox.showerror("Error", "Roll No must be a number", parent=self.root)
            return
        if not name:
            messagebox.showerror("Error", "Name is required", parent=self.root)
            return
        if not email or "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showerror("Error", "Valid Email is required", parent=self.root)
            return
        if gender in ("", "Select"):
            messagebox.showerror("Error", "Gender is required", parent=self.root)
            return
        if not dob:
            messagebox.showerror("Error", "Date of Birth is required", parent=self.root)
            return
        ok_age, age_msg = validate_min_age(dob, 16)
        if not ok_age:
            messagebox.showerror("Error", age_msg, parent=self.root)
            return
        if not contact or not contact.isdigit() or len(contact) < 10:
            messagebox.showerror("Error", "Contact must be at least 10 digits", parent=self.root)
            return
        if not session:
            messagebox.showerror("Error", "Session is required (e.g. 2024-25)", parent=self.root)
            return
        if not course_id or not course:
            messagebox.showerror("Error", "Enter course ID and load it.", parent=self.root)
            return
        if not year or not sem:
            messagebox.showerror("Error", "Year/Sem missing — Load Course ID", parent=self.root)
            return
        if section in ("", "Select"):
            messagebox.showerror("Error", "Section is required", parent=self.root)
            return
        if not state:
            messagebox.showerror("Error", "State is required", parent=self.root)
            return
        if not city:
            messagebox.showerror("Error", "City is required", parent=self.root)
            return
        if not pin or not pin.isdigit() or len(pin) < 4:
            messagebox.showerror("Error", "PIN must be numeric (min 4 digits)", parent=self.root)
            return
        if not address:
            messagebox.showerror("Error", "Address is required", parent=self.root)
            return
        if not password or len(password) < 4:
            messagebox.showerror("Error", "Login Password required (min 4 characters)", parent=self.root)
            return

        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT * FROM student WHERE roll=?", (roll,))
            if cur.fetchone() is not None:
                messagebox.showerror("Error", "Roll number already exists.", parent=self.root)
                return
            cur.execute(
                """INSERT INTO student
                   (roll, name, email, gender, dob, contact, admission, course, year, sem, state, city, pin, address, section, password)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    roll, name, email, gender, dob, contact, session,
                    course, year, sem, state, city, pin, address, section, password,
                ),
            )
            con.commit()
            messagebox.showinfo(
                "Success",
                f"Student added.\\nLogin: Roll {roll} + your password.",
                parent=self.root,
            )
            self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def update(self):
        if self.var_roll.get().strip() == "":
            messagebox.showerror("Error", "Roll No. is required", parent=self.root)
            return
        ok_age, age_msg = validate_min_age(self.var_dob.get().strip(), 16)
        if not ok_age:
            messagebox.showerror("Error", age_msg, parent=self.root)
            return
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT * FROM student WHERE roll=?", (self.var_roll.get(),))
            if cur.fetchone() is None:
                messagebox.showerror("Error", "Select student from list", parent=self.root)
                return
            cur.execute(
                """UPDATE student SET
                   name=?, email=?, gender=?, dob=?, contact=?, admission=?, course=?,
                   year=?, sem=?, state=?, city=?, pin=?, address=?, section=?, password=? WHERE roll=?""",
                (
                    self.var_name.get().strip(),
                    self.var_email.get().strip(),
                    self.var_gender.get(),
                    self.var_dob.get().strip(),
                    self.var_contact.get().strip(),
                    self.var_a_date.get().strip(),
                    self.var_course.get(),
                    self.var_year.get(),
                    self.var_sem.get(),
                    self.var_state.get().strip(),
                    self.var_city.get().strip(),
                    self.var_pin.get().strip(),
                    self.txt_address.get("1.0", END).strip(),
                    self.var_section.get() if self.var_section.get() != "Select" else "",
                    self.var_password.get().strip() or "student123",
                    self.var_roll.get(),
                ),
            )
            con.commit()
            messagebox.showinfo(
                "Success",
                f"Student updated.\nCourse: {self.var_course.get()} | Year: {self.var_year.get()} | Sem: {self.var_sem.get()}",
                parent=self.root,
            )
            self.show()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def show(self):
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("""SELECT roll, name, email, gender, dob, contact, admission, course, year, sem,
                          section, state, city, pin, address FROM student ORDER BY CAST(roll AS INTEGER), roll""")
            rows = cur.fetchall()
            self.StudentTable.delete(*self.StudentTable.get_children())
            for row in rows:
                self.StudentTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()


    def _set_readonly_fields(self, course="", year="", sem=""):
        for w, val, var in (
            (self.txt_course, course, self.var_course),
            (self.txt_year, year, self.var_year),
            (self.txt_sem, sem, self.var_sem),
        ):
            try:
                w.config(state=NORMAL)
            except Exception:
                pass
            var.set(val)
            try:
                w.config(state="readonly")
            except Exception:
                pass

    def load_course_by_id(self):
        """Load course name, year, semester from course master by Course ID."""
        cid = self.var_course_id.get().strip()
        if not cid:
            messagebox.showerror("Error", "Enter Course ID", parent=self.root)
            return
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT cid, name, year, semester, subjects, course_id FROM course
                   WHERE course_id=?""",
                (cid,),
            )
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error", f"No course found with ID {cid}", parent=self.root)
                return
            display_id = row[5] if len(row) > 5 and row[5] not in (None, "") else cid
            self.var_course_id.set(str(display_id))
            self._set_readonly_fields(str(row[1] or ""), str(row[2] or ""), str(row[3] or ""))
            messagebox.showinfo(
                "Course loaded",
                f"Course ID: {display_id}\nName: {row[1]}\nYear: {row[2]}\nSemester: {row[3]}",
                parent=self.root,
            )
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
        finally:
            con.close()

    def fetch_course(self):
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT name FROM course ORDER BY name")
            rows = cur.fetchall()
            self.course_list = [row[0] for row in rows if row[0]]
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
            self.course_list = []
        finally:
            con.close()

    def search(self):
        if self.var_search.get().strip() == "":
            messagebox.showerror("Error", "Please enter Roll Number to search", parent=self.root)
            return
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                """SELECT roll, name, email, gender, dob, contact, admission, course, year, sem,
                          section, state, city, pin, address FROM student WHERE roll=?""",
                (self.var_search.get().strip(),),
            )
            row = cur.fetchone()
            self.StudentTable.delete(*self.StudentTable.get_children())
            if row is not None:
                self.StudentTable.insert("", END, values=row)
            else:
                messagebox.showerror("Error", "No Record Found", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()


if __name__ == "__main__":
    root = Tk()
    obj = studentClass(root)
    root.mainloop()
