from tkinter import *
from tkinter import ttk, messagebox
import os
import sys
import subprocess
from db_config import get_connection, ensure_tables, BASE_DIR
from session import save_session, clear_session
from ui_theme import (
    attach_password_toggle,
    apply_theme, polish_inputs, PRIMARY, ACCENT, BG, CARD, TEXT, TEXT_MUTED, INPUT_BG,
    FONT_TITLE, FONT_LABEL, FONT_BODY, FONT_BUTTON, FONT_SMALL,
    theme_button_text, toggle_mode, refresh_module_colors
)


class Login_window:
    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Login")
        self.root.geometry("1000x620+80+40")
        self.root.config(bg=BG)
        try:
            self.root.resizable(False, False)
        except Exception:
            pass

        ensure_tables()
        clear_session()
        apply_theme(self.root)
        polish_inputs(self.root)
        try:
            self.root.after_idle(lambda: polish_inputs(self.root))
        except Exception:
            pass

        left = Frame(self.root, bg=PRIMARY, width=380)
        left.place(x=0, y=0, relheight=1, width=380)

        Label(
            left, text="CampusERP", font=FONT_TITLE,
            bg=PRIMARY, fg="white", justify=LEFT
        ).place(x=40, y=150)
        Label(
            left,
            text="Faculty — manage courses, students,\nresults & attendance.\n\n"
                 "Student — view your results &\nattendance only.",
            font=FONT_BODY, bg=PRIMARY, fg="#94a3b8", justify=LEFT
        ).place(x=40, y=210)

        card = Frame(self.root, bg=CARD, highlightbackground="#e2e8f0", highlightthickness=1)
        card.place(x=460, y=80, width=460, height=460)

        Label(card, text="Sign in", font=FONT_TITLE, bg=CARD, fg=TEXT).place(x=40, y=40)
        Button(
            card, text=theme_button_text(), command=self.toggle_theme,
            font=FONT_SMALL, bg=CARD, fg=ACCENT, relief="flat", bd=0, cursor="hand2"
        ).place(x=340, y=42)
        Label(
            card, text="Email or roll number",
            font=FONT_BODY, bg=CARD, fg=TEXT_MUTED
        ).place(x=40, y=80)

        Label(card, text="Email / Roll No", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=40, y=130)
        self.txt_email = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
        self.txt_email.place(x=40, y=158, width=380, height=36)

        Label(card, text="Password", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=40, y=210)
        self.txt_pass_ = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1, show="*")
        self.txt_pass_.place(x=40, y=238, width=340, height=36)
        attach_password_toggle(card, self.txt_pass_, x=385, y=238, width=36, height=36)

        Button(
            card, text="Forgot Password?", command=self.forgot_password_window,
            font=FONT_SMALL, bg=CARD, fg=ACCENT, bd=0, cursor="hand2", activeforeground=PRIMARY
        ).place(x=300, y=280)

        Button(
            card, text="Login", command=self.login,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat",
            cursor="hand2", activebackground="#1d4ed8", activeforeground="white", bd=0
        ).place(x=40, y=320, width=380, height=42)

        Label(
            card, text="Don't have an account?", font=FONT_BODY, bg=CARD, fg=TEXT_MUTED
        ).place(x=40, y=390)
        Button(
            card, text="Register", command=self.register_window,
            font=FONT_BUTTON, bg=CARD, fg=ACCENT, bd=0, cursor="hand2"
        ).place(x=210, y=386)

    def _launch(self, script_name):
        path = os.path.join(BASE_DIR, script_name)
        if not os.path.isfile(path):
            messagebox.showerror("Error", f"File not found:\n{path}", parent=self.root)
            return False
        try:
            subprocess.Popen([sys.executable, path], cwd=BASE_DIR)
            return True
        except Exception as ex:
            messagebox.showerror("Error", f"Could not open {script_name}:\n{ex}", parent=self.root)
            return False

    def toggle_theme(self):
        toggle_mode()
        refresh_module_colors(globals())
        path = os.path.join(BASE_DIR, "login.py")
        try:
            subprocess.Popen([sys.executable, path], cwd=BASE_DIR)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self.root)
            return
        self.root.destroy()

    def register_window(self):

        if self._launch("register.py"):
            self.root.destroy()

    def forgot_password(self):
        """Faculty: security Q. Student: roll + registered email."""
        mode = getattr(self, "_forgot_mode", "faculty")
        if mode == "student":
            roll = self.txt_stu_roll.get().strip()
            email = self.txt_stu_email.get().strip()
            new_pw = self.txt_new_password.get()
            conf = self.txt_new_password2.get()
            if not roll or not email or not new_pw or not conf:
                messagebox.showerror("Error", "All fields are required", parent=self.new_win)
                return
            if new_pw != conf:
                messagebox.showerror("Error", "Passwords do not match", parent=self.new_win)
                return
            if len(new_pw) < 4:
                messagebox.showerror("Error", "Password must be at least 4 characters", parent=self.new_win)
                return
            try:
                con = get_connection()
                cur = con.cursor()
                cur.execute(
                    "SELECT roll, email FROM student WHERE CAST(roll AS TEXT)=?",
                    (roll,),
                )
                row = cur.fetchone()
                if row is None:
                    messagebox.showerror("Error", "Roll number not found in database", parent=self.new_win)
                    con.close()
                    return
                if (row[1] or "").strip().lower() != email.lower():
                    messagebox.showerror("Error", "Email does not match student record", parent=self.new_win)
                    con.close()
                    return
                cur.execute("UPDATE student SET password=? WHERE CAST(roll AS TEXT)=?", (new_pw, roll))
                con.commit()
                con.close()
                messagebox.showinfo("Done", "Password updated. Login with the new password.", parent=self.new_win)
                self.new_win.destroy()
            except Exception as es:
                messagebox.showerror("Error", f"Error due to: {str(es)}", parent=self.root)
            return

        # Faculty flow
        if (
            self.cmb_quest.get() == "Select"
            or self.txt_answer.get() == ""
            or self.txt_new_password.get() == ""
        ):
            messagebox.showerror("Error", "All fields are required", parent=self.new_win)
            return
        try:
            con = get_connection()
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM employee WHERE email=? AND question=? AND answer=?",
                (self.txt_email.get().strip(), self.cmb_quest.get(), self.txt_answer.get()),
            )
            row = cur.fetchone()
            if row is None:
                messagebox.showerror(
                    "Error", "Incorrect security question or answer", parent=self.new_win
                )
            else:
                cur.execute(
                    "UPDATE employee SET password=? WHERE email=? AND question=?",
                    (self.txt_new_password.get(), self.txt_email.get().strip(), self.cmb_quest.get()),
                )
                con.commit()
                messagebox.showinfo("Done", "Password updated.", parent=self.new_win)
                self.new_win.destroy()
            con.close()
        except Exception as es:
            messagebox.showerror("Error", f"Error due to: {str(es)}", parent=self.root)

    def forgot_password_window(self):
        self.new_win = Toplevel(self.root)
        self.new_win.title("Reset Password")
        self.new_win.geometry("460x480")
        self.new_win.config(bg=CARD)
        self.new_win.grab_set()

        Label(self.new_win, text="Reset Password", font=FONT_TITLE, bg=CARD, fg=TEXT).pack(pady=16)
        Label(
            self.new_win, text="Choose account type", font=FONT_BODY, bg=CARD, fg=TEXT_MUTED
        ).pack()

        self._forgot_mode = "student"
        mode_var = StringVar(value="student")
        frm = Frame(self.new_win, bg=CARD)
        frm.pack(pady=8)

        body = Frame(self.new_win, bg=CARD)
        body.pack(fill=BOTH, expand=1, padx=30)

        def build_student():
            for w in body.winfo_children():
                w.destroy()
            self._forgot_mode = "student"
            Label(body, text="Roll No", font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor=W, pady=(8, 0))
            self.txt_stu_roll = Entry(body, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
            self.txt_stu_roll.pack(fill=X, ipady=6)
            # prefill from main login field if looks like roll
            uid = self.txt_email.get().strip()
            if uid:
                self.txt_stu_roll.insert(0, uid)
            Label(body, text="Registered Email", font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor=W, pady=(10, 0))
            self.txt_stu_email = Entry(body, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
            self.txt_stu_email.pack(fill=X, ipady=6)
            Label(body, text="New Password", font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor=W, pady=(10, 0))
            self.txt_new_password = Entry(body, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1, show="*")
            self.txt_new_password.pack(fill=X, ipady=6)
            Label(body, text="Confirm Password", font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor=W, pady=(10, 0))
            self.txt_new_password2 = Entry(body, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1, show="*")
            self.txt_new_password2.pack(fill=X, ipady=6)

        def build_faculty():
            for w in body.winfo_children():
                w.destroy()
            self._forgot_mode = "faculty"
            if not self.txt_email.get().strip():
                Label(body, text="Enter your email on the login screen first.", font=FONT_BODY, bg=CARD, fg=TEXT_MUTED).pack(anchor=W)
                return
            Label(body, text="Security Question", font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor=W, pady=(8, 0))
            self.cmb_quest = ttk.Combobox(body, font=FONT_BODY, state="readonly", justify=CENTER)
            self.cmb_quest["values"] = (
                "Select", "Your First Pet Name", "Your Birth Place", "Your Best Friend Name"
            )
            self.cmb_quest.pack(fill=X)
            self.cmb_quest.current(0)
            Label(body, text="Answer", font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor=W, pady=(10, 0))
            self.txt_answer = Entry(body, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
            self.txt_answer.pack(fill=X, ipady=6)
            Label(body, text="New Password", font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor=W, pady=(10, 0))
            self.txt_new_password = Entry(body, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1, show="*")
            self.txt_new_password.pack(fill=X, ipady=6)

        Radiobutton(
            frm, text="Student", variable=mode_var, value="student",
            font=FONT_BODY, bg=CARD, command=build_student
        ).pack(side=LEFT, padx=8)
        Radiobutton(
            frm, text="Faculty", variable=mode_var, value="faculty",
            font=FONT_BODY, bg=CARD, command=build_faculty
        ).pack(side=LEFT, padx=8)

        build_student()

        Button(
            self.new_win, text="Reset Password", command=self.forgot_password,
            font=FONT_BUTTON, bg=ACCENT, fg="white", relief="flat", cursor="hand2", bd=0
        ).pack(pady=16, ipadx=20, ipady=8)

    def login(self):
        user_id = self.txt_email.get().strip()
        password = self.txt_pass_.get()
        if not user_id or not password:
            messagebox.showerror("Error", "All fields are required", parent=self.root)
            return
        try:
            con = get_connection()
            cur = con.cursor()

            cur.execute(
                """SELECT eid, f_name, l_name, email, role, faculty_id, roll
                   FROM employee WHERE email=? AND password=?""",
                (user_id, password),
            )
            row = cur.fetchone()
            if row:
                user = {
                    "eid": row[0], "f_name": row[1], "l_name": row[2], "email": row[3],
                    "role": "faculty", "faculty_id": row[5] or "", "roll": row[6] or "",
                }
                save_session(user)
                con.close()
                messagebox.showinfo("Welcome", f"Welcome {user['f_name']}", parent=self.root)
                if self._launch("Dashboard.py"):
                    self.root.destroy()
                return

            cur.execute(
                """SELECT roll, name, email, course, year, sem, section, password
                   FROM student WHERE CAST(roll AS TEXT)=?""",
                (user_id,),
            )
            srow = cur.fetchone()
            con.close()
            if srow is None:
                messagebox.showerror(
                    "Error",
                    "Invalid login.\nFaculty: registered email.\nStudent: roll must exist in database.",
                    parent=self.root,
                )
                return
            stored_pw = (srow[7] or "student123").strip()
            if password != stored_pw:
                messagebox.showerror("Error", "Invalid roll number or password", parent=self.root)
                return
            parts = (srow[1] or "Student").strip().split(None, 1)
            user = {
                "eid": None,
                "f_name": parts[0],
                "l_name": parts[1] if len(parts) > 1 else "",
                "email": srow[2] or "",
                "role": "student",
                "faculty_id": "",
                "roll": str(srow[0]),
            }
            save_session(user)
            messagebox.showinfo("Welcome", f"Welcome {user['f_name']}", parent=self.root)
            if self._launch("student_dashboard.py"):
                self.root.destroy()
        except Exception as es:
            messagebox.showerror("Error", f"Error due to: {str(es)}", parent=self.root)



if __name__ == "__main__":
    try:
        root = Tk()
        Login_window(root)
        root.mainloop()
    except Exception as ex:
        try:
            err = Tk()
            err.withdraw()
            messagebox.showerror("Login Error", f"{type(ex).__name__}: {ex}")
            err.destroy()
        except Exception:
            print("Login Error:", type(ex).__name__, ex)
