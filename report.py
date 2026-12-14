from tkinter import *
from tkinter import ttk, messagebox
import json
from db_config import get_connection, ensure_tables
from ui_theme import apply_theme, polish_inputs, PRIMARY, ACCENT, BG, SUCCESS, INPUT_BG, FONT_TITLE, FONT_LABEL, FONT_BODY, FONT_BUTTON, FONT_HEADING, CARD, TEXT


class reportclass:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — View Results")
        self.root.geometry("1280x700+30+25")
        self.root.minsize(1100, 600)
        self.root.config(bg=BG)
        apply_theme(self.root)
        polish_inputs(self.root)
        self.root.focus_force()

        ensure_tables()

        Label(
            self.root, text="  CampusERP — View Results", font=FONT_TITLE,
            bg=PRIMARY, fg="white", anchor="w"
        ).place(x=0, y=0, relwidth=1, height=48)

        self.var_search = StringVar()
        self.var_exam_type = StringVar()
        self.var_year = StringVar()
        self.var_sem = StringVar()
        self.var_id = ""

        Label(self.root, text="Roll No", font=FONT_LABEL, bg=BG).place(x=100, y=100)
        Entry(
            self.root, textvariable=self.var_search, font=FONT_BODY, bg=INPUT_BG
        ).place(x=200, y=100, width=150)

        Label(self.root, text="Exam Type", font=FONT_LABEL, bg=BG).place(x=380, y=100)
        self.cmb_exam = ttk.Combobox(
            self.root, textvariable=self.var_exam_type, font=FONT_BODY,
            state="readonly", values=('CT1', 'CT2', 'PUT', 'Assignment 1', 'Assignment 2', 'Assignment 3', 'Assignment 4', 'Assignment 5', 'CT1 Lab', 'CT2 Lab')
        )
        self.cmb_exam.place(x=530, y=100, width=120)
        self.cmb_exam.current(0)

        Label(self.root, text="Year", font=FONT_LABEL, bg=BG).place(x=680, y=100)
        self.cmb_year = ttk.Combobox(
            self.root, textvariable=self.var_year, font=FONT_BODY,
            state="readonly", values=("1", "2", "3", "4")
        )
        self.cmb_year.place(x=760, y=100, width=80)
        self.cmb_year.current(0)

        Label(self.root, text="Sem", font=FONT_LABEL, bg=BG).place(x=870, y=100)
        self.cmb_sem = ttk.Combobox(
            self.root, textvariable=self.var_sem, font=FONT_BODY,
            state="readonly", values=("1", "2", "3", "4", "5", "6", "7", "8")
        )
        self.cmb_sem.place(x=930, y=100, width=80)
        self.cmb_sem.current(0)

        Button(
            self.root, text="🔍  Search", font=FONT_LABEL,
            bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2", command=self.search
        ).place(x=1030, y=100, width=100, height=35)
        Button(
            self.root, text="🧹  Clear", font=FONT_LABEL,
            bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2", command=self.clear
        ).place(x=1150, y=100, width=100, height=35)

        info_labels = [
            ("Roll No:", 180), ("Name:", 210), ("Course:", 240),
            ("Year:", 270), ("Semester:", 300), ("Exam Type:", 330), ("Status:", 360),
        ]
        for text, y in info_labels:
            Label(self.root, text=text, font=FONT_LABEL, bg=BG).place(x=150, y=y)

        self.lbl_roll = self.make_label(280, 180)
        self.lbl_name = self.make_label(280, 210)
        self.lbl_course = self.make_label(280, 240)
        self.lbl_year = self.make_label(280, 270)
        self.lbl_sem = self.make_label(280, 300)
        self.lbl_exam = self.make_label(280, 330)
        self.lbl_status = self.make_label(280, 360)

        frame_marks = Frame(self.root, bg=BG, bd=2, relief=RIDGE)
        frame_marks.place(x=150, y=400, width=700, height=230)
        Label(
            frame_marks, text="Subject-wise Marks", font=FONT_HEADING,
            bg=PRIMARY, fg="white"
        ).pack(side=TOP, fill=X)

        self.MarksTable = ttk.Treeview(frame_marks, columns=("subject", "obt", "mx"), show="headings")
        self.MarksTable.heading("subject", text="Subject")
        self.MarksTable.heading("obt", text="Obtained")
        self.MarksTable.heading("mx", text="Max")
        self.MarksTable.column("subject", width=260)
        self.MarksTable.column("obt", width=100)
        self.MarksTable.column("mx", width=100)
        self.MarksTable.pack(fill=BOTH, expand=1)
        self.MarksTable.tag_configure("fail", foreground="#f87171")
        self.MarksTable.tag_configure("pass", foreground=TEXT)
        # ensure tree body text readable in dark mode
        style = apply_theme(self.root)
        try:
            style.configure("Treeview", foreground=TEXT, fieldbackground=CARD, background=CARD)
        except Exception:
            pass


        Label(self.root, text="Marks Obtained:", font=FONT_LABEL, bg=BG).place(x=900, y=420)
        Label(self.root, text="Total Marks:", font=FONT_LABEL, bg=BG).place(x=900, y=450)
        Label(self.root, text="Percentage:", font=FONT_LABEL, bg=BG).place(x=900, y=480)
        Label(self.root, text="Failed In:", font=FONT_LABEL, bg=BG).place(x=900, y=510)

        self.lbl_obt = self.make_label(1050, 420)
        self.lbl_full = self.make_label(1050, 450)
        self.lbl_per = self.make_label(1050, 460 if False else 480)
        self.lbl_failed_in = self.make_label(1050, 510, width=250)

        Button(
            self.root, text="🗑  Delete", font=FONT_LABEL,
            bg=ACCENT, fg="white", relief="flat", bd=0, cursor="hand2", command=self.delete
        ).place(x=500, y=650, width=150, height=35)

    def make_label(self, x, y, width=200):
        lbl = Label(
            self.root, font=FONT_LABEL,
            bg=INPUT_BG, bd=2, relief=GROOVE, anchor="w"
        )
        lbl.place(x=x, y=y, width=width)
        return lbl

    def clear(self):
        self.var_id = ""
        self.var_search.set("")
        self.var_exam_type.set("CT1")
        self.var_year.set("1")
        self.var_sem.set("1")
        for lbl in [
            self.lbl_roll, self.lbl_name, self.lbl_course, self.lbl_year,
            self.lbl_sem, self.lbl_exam, self.lbl_status, self.lbl_obt,
            self.lbl_full, self.lbl_per, self.lbl_failed_in,
        ]:
            lbl.config(text="")
        for i in self.MarksTable.get_children():
            self.MarksTable.delete(i)

    def search(self):
        roll = self.var_search.get().strip()
        exam_type = self.var_exam_type.get().strip()
        year = self.var_year.get().strip()
        sem = self.var_sem.get().strip()

        if not roll or not exam_type or not year or not sem:
            messagebox.showerror(
                "Error", "Roll No, Exam Type, Year, and Semester are required.", parent=self.root
            )
            return

        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute(
                "SELECT * FROM result WHERE roll=? AND exam_type=? AND year=? AND sem=?",
                (roll, exam_type, year, sem),
            )
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error", "No Record Found for given details", parent=self.root)
                return

            self.var_id = row[0]
            self.lbl_roll.config(text=row[1])
            self.lbl_name.config(text=row[2])
            self.lbl_course.config(text=row[3])
            self.lbl_year.config(text=row[4])
            self.lbl_sem.config(text=row[5])
            self.lbl_exam.config(text=row[6])
            status = row[11] if len(row) > 11 and row[11] else ""
            self.lbl_status.config(text=status)

            try:
                marks_json = json.loads(row[7]) if row[7] else {}
            except Exception:
                marks_json = {}

            total, full, per = row[8], row[9], row[10]
            failed_subjects = []
            for i in self.MarksTable.get_children():
                self.MarksTable.delete(i)
            for sub, marks in marks_json.items():
                if isinstance(marks, dict):
                    obt = float(marks.get("obtained", 0))
                    mx = float(marks.get("max", 0))
                else:
                    obt = float(marks)
                    mx = 100.0
                pct = (obt / mx * 100) if mx else 0
                tag = "fail" if pct < 33 else "pass"
                self.MarksTable.insert("", END, values=(sub, obt, mx), tags=(tag,))
                if pct < 33:
                    failed_subjects.append(sub)

            self.lbl_obt.config(text=total)
            self.lbl_full.config(text=full)
            self.lbl_per.config(text=f"{per:.2f}%" if per is not None else "")
            self.lbl_failed_in.config(text=", ".join(failed_subjects) if failed_subjects else "None")
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def delete(self):
        if self.var_id == "":
            messagebox.showerror("Error", "Search Student Result First", parent=self.root)
            return
        con = get_connection()
        cur = con.cursor()
        try:
            cur.execute("SELECT * FROM result WHERE rid=?", (self.var_id,))
            if not cur.fetchone():
                messagebox.showerror("Error", "Invalid Student Result", parent=self.root)
                return
            op = messagebox.askyesno("Confirm", "Do you really want to delete?", parent=self.root)
            if op:
                cur.execute("DELETE FROM result WHERE rid=?", (self.var_id,))
                con.commit()
                messagebox.showinfo("Deleted", "Result Deleted Successfully", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()


if __name__ == "__main__":
    root = Tk()
    obj = reportclass(root)
    root.mainloop()
