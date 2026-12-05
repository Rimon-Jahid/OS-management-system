
"""
Process Control GUI
Dark-themed process manager built with CustomTkinter.
"""

import threading
import customtkinter as ctk
from tkinter import messagebox

from . import (
    get_all_processes,
    find_processes,
    stop_process,
    get_process_info,
    monitor_process_usage,
    suspend_process_by_id,
    resume_process_by_id,
)


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ProcessControlApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Ubuntu System Manager - Process Control")
        self.geometry("1150x720")
        self.minsize(950, 600)

        self.selected_pid = None
        self.processes = []
        self.monitoring = False
        self.monitor_pid = None
        self.monitor_thread_running = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.create_header()
        self.create_toolbar()
        self.create_process_table()
        self.create_action_panel()

        self.protocol("WM_DELETE_WINDOW", self.close_application)

        self.refresh_processes()

    # ---------------- HEADER ----------------

    def create_header(self):
        header = ctk.CTkFrame(self, corner_radius=12)
        header.grid(
            row=0, column=0, padx=18, pady=(18, 10),
            sticky="ew"
        )
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="PROCESS CONTROL",
            font=ctk.CTkFont(size=25, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(15, 3), sticky="w")

        ctk.CTkLabel(
            header,
            text="Monitor and manage running Ubuntu processes",
            text_color="gray70",
            font=ctk.CTkFont(size=13)
        ).grid(row=1, column=0, padx=20, pady=(0, 15), sticky="w")

    # ---------------- TOOLBAR ----------------

    def create_toolbar(self):
        toolbar = ctk.CTkFrame(self, corner_radius=12)
        toolbar.grid(
            row=1, column=0, padx=18, pady=8, sticky="ew"
        )
        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="Search process by name...",
            height=38
        )
        self.search_entry.grid(
            row=0, column=0, padx=(15, 8), pady=12, sticky="ew"
        )
        self.search_entry.bind(
            "<Return>", lambda event: self.search_processes()
        )

        ctk.CTkButton(
            toolbar,
            text="Search",
            width=100,
            command=self.search_processes
        ).grid(row=0, column=1, padx=5, pady=12)

        ctk.CTkButton(
            toolbar,
            text="Show All",
            width=100,
            command=self.clear_search
        ).grid(row=0, column=2, padx=5, pady=12)

        ctk.CTkButton(
            toolbar,
            text="Refresh",
            width=100,
            command=self.refresh_processes
        ).grid(row=0, column=3, padx=(5, 15), pady=12)

    # ---------------- PROCESS TABLE ----------------

    def create_process_table(self):
        container = ctk.CTkFrame(self, corner_radius=12)
        container.grid(
            row=2, column=0, padx=18, pady=8, sticky="nsew"
        )
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            container,
            text="Running Processes",
            font=ctk.CTkFont(size=17, weight="bold")
        ).grid(row=0, column=0, padx=15, pady=12, sticky="w")

        self.table = ctk.CTkScrollableFrame(
            container,
            corner_radius=8
        )
        self.table.grid(
            row=1, column=0, padx=10, pady=(0, 10), sticky="nsew"
        )

        self.table.grid_columnconfigure(0, weight=1)

        self.columns = [
            ("PID", 0.7),
            ("Process Name", 2.0),
            ("User", 1.3),
            ("Status", 0.8),
            ("CPU %", 0.8),
            ("Memory %", 0.9),
        ]

        for index, (name, weight) in enumerate(self.columns):
            self.table.grid_columnconfigure(index, weight=int(weight * 10))

        for index, (name, _) in enumerate(self.columns):
            ctk.CTkLabel(
                self.table,
                text=name,
                font=ctk.CTkFont(weight="bold"),
                text_color="#60A5FA"
            ).grid(
                row=0, column=index, padx=7, pady=10, sticky="w"
            )

        self.status_label = ctk.CTkLabel(
            container,
            text="Ready",
            text_color="gray70"
        )
        self.status_label.grid(
            row=2, column=0, padx=15, pady=(0, 10), sticky="w"
        )

    def render_processes(self):
        for widget in self.table.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

        for row_index, process in enumerate(self.processes, start=1):
            pid = process["pid"]

            values = [
                str(pid),
                str(process.get("command", "Unknown")),
                str(process.get("user", "Unknown")),
                str(process.get("status", "Unknown")),
                f'{process.get("cpu_percent", 0):.2f}',
                f'{process.get("memory_percent", 0):.2f}',
            ]

            background = (
                "#24476A" if pid == self.selected_pid else
                ("#292929" if row_index % 2 else "#202020")
            )

            for column, value in enumerate(values):
                label = ctk.CTkLabel(
                    self.table,
                    text=value,
                    anchor="w",
                    fg_color=background,
                    corner_radius=4
                )
                label.grid(
                    row=row_index,
                    column=column,
                    padx=3,
                    pady=3,
                    sticky="ew"
                )
                label.bind(
                    "<Button-1>",
                    lambda event, selected_pid=pid:
                    self.select_process(selected_pid)
                )

        self.status_label.configure(
            text=f"{len(self.processes)} processes displayed"
        )

    def select_process(self, pid):
        self.selected_pid = pid
        self.render_processes()

    # ---------------- SEARCH AND REFRESH ----------------

    def refresh_processes(self):
        try:
            self.processes = get_all_processes()
            self.selected_pid = None
            self.render_processes()
        except Exception as error:
            messagebox.showerror("Process Error", str(error))

    def search_processes(self):
        name = self.search_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Search", "Enter a process name."
            )
            return

        try:
            self.processes = find_processes(name)
            self.selected_pid = None
            self.render_processes()
        except Exception as error:
            messagebox.showerror("Search Error", str(error))

    def clear_search(self):
        self.search_entry.delete(0, "end")
        self.refresh_processes()

    # ---------------- PROCESS ACTIONS ----------------

    def require_selection(self):
        if self.selected_pid is None:
            messagebox.showwarning(
                "No Selection",
                "Please select a process from the table first."
            )
            return False
        return True

    def terminate_selected(self):
        if not self.require_selection():
            return

        pid = self.selected_pid

        if not messagebox.askyesno(
            "Confirm Termination",
            f"Are you sure you want to terminate process {pid}?"
        ):
            return

        self.run_process_action(
            lambda: stop_process(pid),
            "Termination"
        )

    def suspend_selected(self):
        if not self.require_selection():
            return

        pid = self.selected_pid

        self.run_process_action(
            lambda: suspend_process_by_id(pid),
            "Suspension"
        )

    def resume_selected(self):
        if not self.require_selection():
            return

        pid = self.selected_pid

        self.run_process_action(
            lambda: resume_process_by_id(pid),
            "Resumption"
        )

    def run_process_action(self, action, title):
        try:
            result = action()
            message = (
                result.get("message", str(result))
                if isinstance(result, dict) else str(result)
            )
            messagebox.showinfo(title, message)
            self.refresh_processes()
        except Exception as error:
            messagebox.showerror(f"{title} Error", str(error))

    # ---------------- PROCESS DETAILS ----------------

    def show_details(self):
        if not self.require_selection():
            return

        try:
            details = get_process_info(self.selected_pid)
        except Exception as error:
            messagebox.showerror("Details Error", str(error))
            return

        window = ctk.CTkToplevel(self)
        window.title(f"Process Details - PID {self.selected_pid}")
        window.geometry("520x470")
        window.transient(self)

        ctk.CTkLabel(
            window,
            text="PROCESS DETAILS",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=20, pady=15)

        text_box = ctk.CTkTextbox(window, width=470, height=370)
        text_box.pack(padx=20, pady=10, fill="both", expand=True)

        for key, value in details.items():
            text_box.insert(
                "end",
                f"{key.replace('_', ' ').title()}: {value}\n\n"
            )

        text_box.configure(state="disabled")

    # ---------------- CPU AND MEMORY MONITOR ----------------

    def toggle_monitoring(self):
        if self.monitoring:
            self.monitoring = False
            self.monitor_button.configure(text="Start Monitoring")
            self.monitor_label.configure(text="Monitoring stopped")
            return

        if not self.require_selection():
            return

        self.monitor_pid = self.selected_pid
        self.monitoring = True
        self.monitor_button.configure(text="Stop Monitoring")
        self.monitor_label.configure(
            text=f"Monitoring PID {self.monitor_pid}..."
        )
        self.monitor_once()

    def monitor_once(self):
        if not self.monitoring or self.monitor_thread_running:
            return

        pid = self.monitor_pid
        self.monitor_thread_running = True

        def worker():
            try:
                result = monitor_process_usage(pid, interval=1)
                error = None
            except Exception as exception:
                result = None
                error = str(exception)

            self.after(
                0,
                lambda: self.handle_monitor_result(pid, result, error)
            )

        threading.Thread(target=worker, daemon=True).start()

    def handle_monitor_result(self, pid, result, error):
        self.monitor_thread_running = False

        if not self.monitoring or pid != self.monitor_pid:
            return

        if error:
            self.monitoring = False
            self.monitor_button.configure(text="Start Monitoring")
            self.monitor_label.configure(text="Monitoring failed")
            messagebox.showerror("Monitoring Error", error)
            return

        self.monitor_label.configure(
            text=(
                f"PID: {result['pid']}   |   "
                f"CPU: {result['cpu_percent']:.2f}%   |   "
                f"Memory: {result['memory_percent']:.2f}%   |   "
                f"RSS: {result['resident_memory_kb']} KB"
            )
        )

        self.after(500, self.monitor_once)

    # ---------------- ACTION PANEL ----------------

    def create_action_panel(self):
        panel = ctk.CTkFrame(self, corner_radius=12)
        panel.grid(
            row=3, column=0, padx=18, pady=(8, 18), sticky="ew"
        )

        buttons = [
            ("Details", self.show_details),
            ("Terminate", self.terminate_selected),
            ("Suspend", self.suspend_selected),
            ("Resume", self.resume_selected),
        ]

        for index, (text, command) in enumerate(buttons):
            ctk.CTkButton(
                panel,
                text=text,
                width=125,
                height=36,
                command=command
            ).grid(
                row=0, column=index, padx=8, pady=12
            )

        self.monitor_button = ctk.CTkButton(
            panel,
            text="Start Monitoring",
            width=150,
            command=self.toggle_monitoring
        )
        self.monitor_button.grid(
            row=0, column=4, padx=8, pady=12
        )

        self.monitor_label = ctk.CTkLabel(
            panel,
            text="Select a process to monitor",
            text_color="gray70"
        )
        self.monitor_label.grid(
            row=1, column=0, columnspan=5,
            padx=12, pady=(0, 12), sticky="w"
        )

    # ---------------- APPLICATION CLOSE ----------------

    def close_application(self):
        self.monitoring = False
        self.destroy()


def main():
    app = ProcessControlApp()
    app.mainloop()


if __name__ == "__main__":
    main()
