"""
Standalone Process Control application.
The reusable interface lives in process_view.py.
"""

import customtkinter as ctk

from .process_view import ProcessControlView


class ProcessControlApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Ubuntu System Manager - Process Control")
        self.geometry("1150x720")
        self.minsize(950, 600)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.process_view = ProcessControlView(self)
        self.process_view.pack(fill="both", expand=True, padx=10, pady=10)

        self.protocol("WM_DELETE_WINDOW", self.close_application)

    def close_application(self):
        self.process_view.stop_monitoring()
        self.destroy()


def main():
    app = ProcessControlApp()
    app.mainloop()


if __name__ == "__main__":
    main()
