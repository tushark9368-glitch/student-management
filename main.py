"""CampusERP entry point."""
from db_config import ensure_tables

if __name__ == "__main__":
    ensure_tables()
    from tkinter import Tk, messagebox
    try:
        from login import Login_window
        root = Tk()
        Login_window(root)
        root.mainloop()
    except Exception as ex:
        try:
            err = Tk()
            err.withdraw()
            messagebox.showerror("Startup Error", f"{type(ex).__name__}: {ex}")
            err.destroy()
        except Exception:
            print("Startup Error:", type(ex).__name__, ex)
