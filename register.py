from tkinter import *
from tkinter import ttk, messagebox
import os
import sys
import subprocess
from db_config import get_connection, ensure_tables, BASE_DIR
from ui_theme import (
    attach_password_toggle,
    apply_theme, polish_inputs, PRIMARY, ACCENT, BG, CARD, TEXT, TEXT_MUTED, INPUT_BG, SUCCESS,
    FONT_TITLE, FONT_LABEL, FONT_BODY, FONT_BUTTON, FONT_SMALL
)


class Register:
    """Faculty-only signup. Students cannot self-register."""

    def __init__(self, root):
        self.root = root
        self.root.title("CampusERP — Faculty Register")
        self.root.geometry("1100x680+60+30")
        self.root.config(bg=BG)
        try:
            self.root.resizable(False, False)
        except Exception:
            pass

        ensure_tables()
        apply_theme(self.root)
        polish_inputs(self.root)
        try:
            self.root.after_idle(lambda: polish_inputs(self.root))
        except Exception:
            pass

        left = Frame(self.root, bg=PRIMARY, width=360)
        left.place(x=0, y=0, relheight=1, width=360)
        Label(left, text="Faculty\nSignup", font=FONT_TITLE, bg=PRIMARY, fg="white", justify=LEFT).place(x=36, y=160)
        Label(
            left,
            text="Only faculty can create accounts here.\n\n"
                 "Students are added by faculty in\n"
                 "Students module, then login with\n"
                 "Roll No + password.",
            font=FONT_BODY, bg=PRIMARY, fg="#94a3b8", justify=LEFT
        ).place(x=36, y=260)

        card = Frame(self.root, bg=CARD, highlightbackground="#e2e8f0", highlightthickness=1)
        card.place(x=400, y=40, width=650, height=600)

        Label(card, text="Faculty Registration", font=FONT_TITLE, bg=CARD, fg=TEXT).place(x=30, y=20)
        Label(card, text="Faculty ID card number is required", font=FONT_BODY, bg=CARD, fg=TEXT_MUTED).place(x=30, y=55)

        Label(card, text="First Name", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=30, y=100)
        self.txt_f_name = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
        self.txt_f_name.place(x=30, y=125, width=280, height=34)

        Label(card, text="Last Name", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=340, y=100)
        self.txt_l_name = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
        self.txt_l_name.place(x=340, y=125, width=280, height=34)

        Label(card, text="Contact No.", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=30, y=175)
        self.txt_contact = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
        self.txt_contact.place(x=30, y=200, width=280, height=34)

        Label(card, text="Email", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=340, y=175)
        self.txt_email = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
        self.txt_email.place(x=340, y=200, width=280, height=34)

        Label(card, text="Faculty ID Card No. *", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=30, y=250)
        self.txt_faculty_id = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
        self.txt_faculty_id.place(x=30, y=275, width=280, height=34)
        Label(card, text="Unique ID printed on faculty card", font=FONT_SMALL, bg=CARD, fg=TEXT_MUTED).place(x=340, y=280)

        Label(card, text="Security Question", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=30, y=320)
        self.cmb_quest = ttk.Combobox(card, font=FONT_BODY, state="readonly", justify=CENTER)
        self.cmb_quest["values"] = (
            "Select", "Your First Pet Name", "Your Birth Place", "Your Best Friend Name"
        )
        self.cmb_quest.place(x=30, y=345, width=280)
        self.cmb_quest.current(0)

        Label(card, text="Answer", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=340, y=320)
        self.txt_answer = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1)
        self.txt_answer.place(x=340, y=345, width=280, height=34)

        Label(card, text="Password", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=30, y=390)
        self.txt_password = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1, show="*")
        self.txt_password.place(x=30, y=415, width=240, height=34)
        attach_password_toggle(card, self.txt_password, x=275, y=415, width=34, height=34)

        Label(card, text="Confirm Password", font=FONT_LABEL, bg=CARD, fg=TEXT).place(x=340, y=390)
        self.txt_c_pass = Entry(card, font=FONT_BODY, bg=INPUT_BG, relief="solid", bd=1, show="*")
        self.txt_c_pass.place(x=340, y=415, width=240, height=34)
        attach_password_toggle(card, self.txt_c_pass, x=585, y=415, width=34, height=34)

        self.var_chk = IntVar()
        Checkbutton(
            card, text="I agree to the Terms & Conditions",
            variable=self.var_chk, onvalue=1, offvalue=0,
            bg=CARD, font=FONT_BODY, fg=TEXT, activebackground=CARD
        ).place(x=30, y=465)

        Button(
            card, text="Create Faculty Account", command=self.register_data,
            font=FONT_BUTTON, bg=SUCCESS, fg="white", relief="flat",
            cursor="hand2", bd=0, activebackground="#15803d", activeforeground="white"
        ).place(x=30, y=515, width=280, height=42)

        Label(card, text="Already registered?", font=FONT_BODY, bg=CARD, fg=TEXT_MUTED).place(x=30, y=575)
        Button(
            card, text="Sign In", command=self.login_window,
            font=FONT_BUTTON, bg=CARD, fg=ACCENT, bd=0, cursor="hand2"
        ).place(x=180, y=571)

    def login_window(self):
        path = os.path.join(BASE_DIR, "login.py")
        try:
            subprocess.Popen([sys.executable, path], cwd=BASE_DIR)
        except Exception as ex:
            messagebox.showerror("Error", f"Could not open Login:\n{ex}", parent=self.root)
            return
        self.root.destroy()

    def clear(self):
        for e in (
            self.txt_f_name, self.txt_l_name, self.txt_contact, self.txt_email,
            self.txt_faculty_id, self.txt_answer, self.txt_password, self.txt_c_pass,
        ):
            e.delete(0, END)
        self.cmb_quest.current(0)
        self.var_chk.set(0)

    def register_data(self):
        if (
            not self.txt_f_name.get().strip()
            or not self.txt_contact.get().strip()
            or not self.txt_email.get().strip()
            or not self.txt_faculty_id.get().strip()
            or self.cmb_quest.get() == "Select"
            or not self.txt_answer.get().strip()
            or not self.txt_password.get()
            or not self.txt_c_pass.get()
        ):
            messagebox.showerror("Error", "Fill all fields.", parent=self.root)
            return
        if self.txt_password.get() != self.txt_c_pass.get():
            messagebox.showerror("Error", "Password and Confirm Password should be same", parent=self.root)
            return
        if self.var_chk.get() == 0:
            messagebox.showerror("Error", "Please agree to the Terms & Conditions", parent=self.root)
            return
        try:
            con = get_connection()
            cur = con.cursor()
            email = self.txt_email.get().strip()
            fid = self.txt_faculty_id.get().strip()
            cur.execute("SELECT * FROM employee WHERE email=?", (email,))
            if cur.fetchone():
                messagebox.showerror("Error", "User already exists with this email", parent=self.root)
                con.close()
                return
            cur.execute("SELECT * FROM employee WHERE faculty_id=? AND role='faculty'", (fid,))
            if cur.fetchone():
                messagebox.showerror("Error", "This Faculty ID is already registered", parent=self.root)
                con.close()
                return
            cur.execute(
                """INSERT INTO employee
                   (f_name, l_name, contact, email, question, answer, password, role, faculty_id, roll)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 'faculty', ?, '')""",
                (
                    self.txt_f_name.get().strip(),
                    self.txt_l_name.get().strip(),
                    self.txt_contact.get().strip(),
                    email,
                    self.cmb_quest.get(),
                    self.txt_answer.get().strip(),
                    self.txt_password.get(),
                    fid,
                ),
            )
            con.commit()
            con.close()
            messagebox.showinfo("Success", "Account created. You can sign in now.", parent=self.root)
            self.clear()
            self.login_window()
        except Exception as es:
            messagebox.showerror("Error", f"Error due to {str(es)}", parent=self.root)


if __name__ == "__main__":
    try:
        root = Tk()
        Register(root)
        root.mainloop()
    except Exception as ex:
        print(ex)
