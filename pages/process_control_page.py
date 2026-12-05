
"""
Process Control Page
Integrated module for the System Manager application.

Python GUI/API module. It calls the existing scripts/process_control.sh.
Supported shell environments: macOS and Linux / Ubuntu.

IMPORTANT:
- Save this file as pages/process_control_page.py
- Keep the Bash script separately at scripts/process_control.sh
- Do not paste this Python code into the .sh file.
"""

import os
import queue
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk


# ---------------------------------------------------------------------
# SHELL SCRIPT DISCOVERY
# ---------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent


def _find_shell_script():
    """Find the existing process_control.sh without creating/modifying it."""
    candidates = []

    env_path = os.environ.get("PROCESS_CONTROL_SCRIPT", "").strip()
    if env_path:
        candidates.append(Path(env_path).expanduser())

    roots = [BASE_DIR, BASE_DIR.parent, Path.cwd()]
    for root in roots:
        candidates.extend([
            root / "scripts" / "process_control.sh",
            root / "process_control.sh",
            root / "pages" / "process_control.sh",
        ])

    checked = set()
    for candidate in candidates:
        try:
            candidate = candidate.resolve()
        except OSError:
            continue

        if candidate in checked:
            continue
        checked.add(candidate)

        if candidate.is_file():
            return candidate

    excluded = {
        ".git", ".venv", "venv", "__pycache__",
        "node_modules", ".idea", ".vscode"
    }
    searched = set()

    for root in roots[:2]:
        try:
            root = root.resolve()
        except OSError:
            continue

        if root in searched or not root.is_dir():
            continue
        searched.add(root)

        try:
            for candidate in root.rglob("process_control.sh"):
                if any(part in excluded for part in candidate.parts):
                    continue
                if candidate.is_file():
                    return candidate.resolve()
        except OSError:
            pass

    return None


SHELL_FILE = _find_shell_script()


# ---------------------------------------------------------------------
# PYTHON <-> BASH COMMUNICATION
# ---------------------------------------------------------------------

def _run_shell(operation, *args, timeout=15):
    """Run an operation from process_control.sh and return stdout."""
    global SHELL_FILE

    if SHELL_FILE is None or not SHELL_FILE.is_file():
        SHELL_FILE = _find_shell_script()

    if SHELL_FILE is None:
        raise RuntimeError(
            "process_control.sh was not found.\n\n"
            "Expected location:\n"
            f"{BASE_DIR.parent / 'scripts' / 'process_control.sh'}\n\n"
            "You can also set PROCESS_CONTROL_SCRIPT to its full path."
        )

    try:
        result = subprocess.run(
            ["bash", str(SHELL_FILE), operation, *map(str, args)],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )

        if result.returncode != 0:
            error = result.stderr.strip() or result.stdout.strip()
            raise RuntimeError(
                error or f"{operation} operation failed."
            )

        return result.stdout.strip()

    except subprocess.TimeoutExpired:
        raise RuntimeError(f"The {operation} operation timed out.")
    except FileNotFoundError:
        raise RuntimeError(
            "Bash could not be found. Install Bash and ensure it is in PATH."
        )
    except OSError as error:
        raise RuntimeError(f"Unable to run process-control script: {error}")


def _validate_pid(pid):
    if isinstance(pid, bool):
        raise ValueError("Invalid PID.")

    try:
        value = int(pid)
    except (ValueError, TypeError):
        raise ValueError("PID must be a positive integer.")

    if value <= 0:
        raise ValueError("PID must be a positive integer.")

    return value


def _parse_process_list(output):
    """
    Expected shell output per row:
    PID PPID USER STATUS CPU MEMORY COMMAND
    The command field may contain spaces.
    """
    processes = []

    for line in output.splitlines():
        fields = line.split(maxsplit=6)
        if len(fields) != 7:
            continue

        try:
            pid, ppid, user, status, cpu, memory, command = fields
            processes.append({
                "pid": int(pid),
                "ppid": int(ppid),
                "user": user,
                "status": status,
                "cpu_percent": float(cpu),
                "memory_percent": float(memory),
                "command": command,
            })
        except (TypeError, ValueError):
            continue

    return processes


# ---------------------------------------------------------------------
# PUBLIC PROCESS-CONTROL API
# ---------------------------------------------------------------------

def get_processes():
    return _parse_process_list(_run_shell("list"))


def search_processes(process_name):
    if not isinstance(process_name, str) or not process_name.strip():
        raise ValueError("Enter a process name.")

    return _parse_process_list(
        _run_shell("search", process_name.strip())
    )


def get_process_details(pid):
    output = _run_shell("details", _validate_pid(pid))
    fields = output.split("|", 10)

    if len(fields) != 11:
        raise RuntimeError(
            "The shell script returned incomplete process details."
        )

    try:
        return {
            "pid": int(fields[0]),
            "ppid": int(fields[1]),
            "user": fields[2],
            "status": fields[3],
            "cpu_percent": float(fields[4]),
            "memory_percent": float(fields[5]),
            "virtual_memory_kb": int(fields[6]),
            "resident_memory_kb": int(fields[7]),
            "start_time": fields[8],
            "elapsed_time": fields[9],
            "command": fields[10],
        }
    except ValueError as error:
        raise RuntimeError(f"Unable to parse process details: {error}")


def monitor_process(pid, interval=1):
    pid = _validate_pid(pid)

    if isinstance(interval, bool) or not isinstance(interval, int):
        raise ValueError("Monitoring interval must be an integer.")

    if not 1 <= interval <= 10:
        raise ValueError(
            "Monitoring interval must be between 1 and 10 seconds."
        )

    output = _run_shell(
        "monitor", pid, interval, timeout=interval + 10
    )
    fields = output.split("|")

    if len(fields) != 5:
        raise RuntimeError(
            "The shell script returned invalid monitoring information."
        )

    try:
        return {
            "pid": int(fields[0]),
            "cpu_percent": float(fields[1]),
            "memory_percent": float(fields[2]),
            "resident_memory_kb": int(fields[3]),
            "virtual_memory_kb": int(fields[4]),
        }
    except ValueError as error:
        raise RuntimeError(
            f"Unable to parse monitoring information: {error}"
        )


def terminate_process(pid):
    pid = _validate_pid(pid)
    return {
        "pid": pid,
        "success": True,
        "message": _run_shell("terminate", pid),
    }


def suspend_process(pid):
    pid = _validate_pid(pid)
    return {
        "pid": pid,
        "message": _run_shell("suspend", pid),
    }


def resume_process(pid):
    pid = _validate_pid(pid)
    return {
        "pid": pid,
        "message": _run_shell("resume", pid),
    }


# Backward compatibility with existing project modules.
get_all_processes = get_processes
find_processes = search_processes
stop_process = terminate_process
get_process_info = get_process_details
monitor_process_usage = monitor_process
suspend_process_by_id = suspend_process
resume_process_by_id = resume_process


# ---------------------------------------------------------------------
# PROCESS CONTROL PAGE
# ---------------------------------------------------------------------

class ProcessControlPage(ctk.CTkFrame):
    """Embeddable Process Control page for the System Manager application."""

    # System Manager Navy / Teal Theme
    BG = "#080f1d"
    PANEL = "#101d30"
    ROW_ALT = "#14243a"
    BORDER = "#263951"

    TEXT = "#e8f0fb"
    MUTED = "#91a3bb"

    HEADER_BLUE = "#83aaff"

    ACCENT = "#55dfce"
    ACCENT_HOVER = "#35c7b8"

    SELECTED = "#174653"

    DANGER = "#ff7185"
    DANGER_HOVER = "#e85d72"

    BLUE = "#24446b"
    BLUE_HOVER = "#315b88"

    PURPLE = "#c39aff"
    ORANGE = "#ffbf70"

    BUTTON_GREEN = "#17665f"
    BUTTON_GREEN_HOVER = "#1d8075"

    def __init__(self, master, app=None, **kwargs):
        self.app = app
        kwargs.setdefault("fg_color", self.BG)
        super().__init__(master, **kwargs)

        self.processes = []
        self.selected_pid = None

        self.monitoring = False
        self.monitor_pid = None
        self.worker_running = False
        self.destroyed = False
        self.generation = 0

        self.results = queue.Queue()
        self.poll_id = None
        self.cycle_id = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._create_header()
        self._create_toolbar()
        self._create_process_table()
        self._create_action_panel()

        self.refresh_processes()

    # --------------------------- HEADER ---------------------------

    def _create_header(self):
        header = ctk.CTkFrame(
            self, fg_color=self.PANEL,
            border_width=1, border_color=self.BORDER,
            corner_radius=14
        )
        header.grid(
            row=0, column=0, padx=16, pady=(14, 8), sticky="ew"
        )
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="PROCESS CONTROL",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.TEXT,
        ).grid(row=0, column=0, padx=20, pady=(15, 3), sticky="w")

        ctk.CTkLabel(
            header,
            text="Monitor, inspect and manage running system processes",
            font=ctk.CTkFont(size=12),
            text_color=self.MUTED,
        ).grid(row=1, column=0, padx=20, pady=(0, 15), sticky="w")

    # --------------------------- TOOLBAR ---------------------------

    def _create_toolbar(self):
        toolbar = ctk.CTkFrame(
            self, fg_color=self.PANEL,
            border_width=1, border_color=self.BORDER,
            corner_radius=12
        )
        toolbar.grid(
            row=1, column=0, padx=16, pady=7, sticky="ew"
        )
        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            height=38,
            placeholder_text="Search by process name...",
            placeholder_text_color=self.MUTED,
            fg_color=self.ROW_ALT,
            border_color=self.BORDER,
            text_color=self.TEXT,
            corner_radius=8,
        )
        self.search_entry.grid(
            row=0, column=0, padx=(12, 8), pady=12, sticky="ew"
        )
        self.search_entry.bind(
            "<Return>", lambda event: self.search_processes()
        )

        self._make_button(
            toolbar, "Search", self.search_processes, width=85
        ).grid(row=0, column=1, padx=4, pady=12)

        self._make_button(
            toolbar, "Show All", self.clear_search,
            width=85, secondary=True
        ).grid(row=0, column=2, padx=4, pady=12)

        self._make_button(
            toolbar, "Refresh", self.refresh_processes, width=85
        ).grid(row=0, column=3, padx=(4, 12), pady=12)

    # ----------------------- PROCESS TABLE -------------------------

    def _create_process_table(self):
        panel = ctk.CTkFrame(
            self, fg_color=self.PANEL,
            border_width=1, border_color=self.BORDER,
            corner_radius=12
        )
        panel.grid(
            row=2, column=0, padx=16, pady=8, sticky="nsew"
        )
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            panel,
            text="Running Processes",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0, column=0, padx=16, pady=(12, 14), sticky="w"
        )

        # Separate fixed header keeps column titles visible while scrolling.
        header = ctk.CTkFrame(
            panel, fg_color=self.PANEL, corner_radius=0
        )
        header.grid(
            row=1, column=0, padx=10, pady=(0, 5), sticky="ew"
        )

        self.column_weights = [1, 3, 2, 1, 1, 1]

        for column, weight in enumerate(self.column_weights):
            header.grid_columnconfigure(
                column, weight=weight, uniform="process_columns"
            )

        headings = [
            "PID", "Process Name", "User",
            "Status", "CPU %", "Memory %",
        ]

        for column, heading in enumerate(headings):
            ctk.CTkLabel(
                header,
                text=heading,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=self.HEADER_BLUE,
                anchor="w",
            ).grid(
                row=0, column=column,
                padx=9, pady=10, sticky="ew"
            )

        self.table = ctk.CTkScrollableFrame(
            panel,
            fg_color=self.PANEL,
            corner_radius=0,
            scrollbar_button_color=self.BORDER,
            scrollbar_button_hover_color=self.MUTED,
        )
        self.table.grid(
            row=2, column=0, padx=10, pady=(0, 5), sticky="nsew"
        )

        for column, weight in enumerate(self.column_weights):
            self.table.grid_columnconfigure(
                column, weight=weight, uniform="process_columns"
            )

        self.status_label = ctk.CTkLabel(
            panel,
            text="Ready",
            text_color=self.MUTED,
            font=ctk.CTkFont(size=11),
        )
        self.status_label.grid(
            row=3, column=0, padx=16, pady=(5, 10), sticky="w"
        )

    def render_processes(self):
        """Redraw process rows using the System Manager theme."""
        for widget in self.table.winfo_children():
            widget.destroy()

        if not self.processes:
            ctk.CTkLabel(
                self.table,
                text="No processes found.",
                text_color=self.MUTED,
                font=ctk.CTkFont(size=13),
            ).grid(
                row=0, column=0,
                columnspan=6, padx=12, pady=20
            )

        for row, process in enumerate(self.processes):
            pid = process["pid"]

            values = [
                str(pid),
                process["command"],
                process["user"],
                process["status"],
                f'{process["cpu_percent"]:.2f}',
                f'{process["memory_percent"]:.2f}',
            ]

            if pid == self.selected_pid:
                row_color = self.SELECTED
            elif row % 2 == 0:
                row_color = self.PANEL
            else:
                row_color = self.ROW_ALT

            for column, value in enumerate(values):
                cell = ctk.CTkLabel(
                    self.table,
                    text=value,
                    anchor="w",
                    font=ctk.CTkFont(size=12),
                    text_color=self.TEXT,
                    fg_color=row_color,
                    corner_radius=3,
                    height=32,
                )
                cell.grid(
                    row=row,
                    column=column,
                    padx=3,
                    pady=2,
                    sticky="ew",
                )
                cell.bind(
                    "<Button-1>",
                    lambda event, selected_pid=pid:
                        self.select_process(selected_pid),
                )

        self.status_label.configure(
            text=(
                f"{len(self.processes)} processes displayed"
                + (
                    f"  |  Selected PID: {self.selected_pid}"
                    if self.selected_pid is not None else ""
                )
            )
        )

    def select_process(self, pid):
        self.selected_pid = pid
        self.render_processes()

    # ------------------------ DATA ACTIONS ------------------------

    def refresh_processes(self):
        try:
            self.processes = get_processes()
            self.selected_pid = None
            self.render_processes()
        except Exception as error:
            if hasattr(self, "status_label"):
                self.status_label.configure(
                    text="Unable to load processes"
                )
            messagebox.showerror(
                "Process Control Error",
                str(error),
                parent=self.winfo_toplevel(),
            )

    def search_processes(self):
        name = self.search_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Search",
                "Enter a process name.",
                parent=self.winfo_toplevel(),
            )
            return

        try:
            self.processes = search_processes(name)
            self.selected_pid = None
            self.render_processes()
        except Exception as error:
            messagebox.showerror(
                "Search Error",
                str(error),
                parent=self.winfo_toplevel(),
            )

    def clear_search(self):
        self.search_entry.delete(0, "end")
        self.refresh_processes()

    def _require_selection(self):
        if self.selected_pid is None:
            messagebox.showwarning(
                "Process Selection",
                "Select a process from the table first.",
                parent=self.winfo_toplevel(),
            )
            return False
        return True

    def _run_action(self, function, title):
        try:
            result = function()
            messagebox.showinfo(
                title,
                result.get("message") or "Operation completed.",
                parent=self.winfo_toplevel(),
            )
            self.refresh_processes()
        except Exception as error:
            messagebox.showerror(
                f"{title} Error",
                str(error),
                parent=self.winfo_toplevel(),
            )

    def terminate_selected(self):
        if not self._require_selection():
            return

        pid = self.selected_pid
        confirmed = messagebox.askyesno(
            "Confirm Termination",
            f"Are you sure you want to terminate process {pid}?\n\n"
            "This may cause the associated application to close.",
            parent=self.winfo_toplevel(),
        )

        if confirmed:
            self._run_action(
                lambda: terminate_process(pid),
                "Process Termination",
            )

    def suspend_selected(self):
        if not self._require_selection():
            return

        pid = self.selected_pid
        self._run_action(
            lambda: suspend_process(pid),
            "Process Suspension",
        )

    def resume_selected(self):
        if not self._require_selection():
            return

        pid = self.selected_pid
        self._run_action(
            lambda: resume_process(pid),
            "Process Resumption",
        )

    def show_details(self):
        if not self._require_selection():
            return

        pid = self.selected_pid

        try:
            details = get_process_details(pid)
        except Exception as error:
            messagebox.showerror(
                "Process Details Error",
                str(error),
                parent=self.winfo_toplevel(),
            )
            return

        window = ctk.CTkToplevel(self.winfo_toplevel())
        window.title(f"Process Details - PID {pid}")
        window.geometry("620x520")
        window.minsize(500, 400)
        window.configure(fg_color=self.BG)
        window.transient(self.winfo_toplevel())

        ctk.CTkLabel(
            window,
            text=f"PROCESS DETAILS  |  PID {pid}",
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color=self.TEXT,
        ).pack(anchor="w", padx=18, pady=(18, 10))

        details_box = ctk.CTkTextbox(
            window,
            fg_color=self.ROW_ALT,
            text_color=self.TEXT,
            border_width=1,
            border_color=self.BORDER,
            corner_radius=10,
            font=ctk.CTkFont(size=12),
        )
        details_box.pack(
            fill="both", expand=True, padx=18, pady=(0, 18)
        )

        for key, value in details.items():
            label = key.replace("_", " ").title()
            details_box.insert("end", f"{label}:  {value}\n\n")

        details_box.configure(state="disabled")
        window.focus()

    # -------------------------- MONITORING ------------------------

    def toggle_monitoring(self):
        if self.monitoring:
            self.stop_monitoring()
            self.monitor_button.configure(
                text="Start Monitoring",
                fg_color=self.BLUE,
                hover_color=self.BLUE_HOVER,
            )
            self.monitor_label.configure(
                text="Monitoring stopped",
                text_color=self.ORANGE,
            )
            return

        if not self._require_selection():
            return

        self.monitor_pid = self.selected_pid
        self.monitoring = True

        self.monitor_button.configure(
            text="Stop Monitoring",
            fg_color=self.DANGER,
            hover_color=self.DANGER_HOVER,
        )

        self.monitor_label.configure(
            text=f"Collecting metrics for PID {self.monitor_pid}...",
            text_color=self.ACCENT,
        )
        self.monitor_once()

    def monitor_once(self):
        if self.destroyed or not self.monitoring or self.worker_running:
            return

        pid = self.monitor_pid
        generation = self.generation
        self.worker_running = True

        def worker():
            try:
                result = monitor_process(pid, 1)
                error = None
            except Exception as exc:
                result, error = None, str(exc)

            self.results.put((generation, result, error))

        self.poll_id = self.after(100, self._poll_monitor)
        threading.Thread(target=worker, daemon=True).start()

    def _poll_monitor(self):
        self.poll_id = None

        if self.destroyed:
            return

        try:
            generation, result, error = self.results.get_nowait()
        except queue.Empty:
            if self.worker_running:
                self.poll_id = self.after(100, self._poll_monitor)
            return

        self.worker_running = False

        # Ignore a result belonging to a previous monitoring session.
        if generation != self.generation:
            if self.monitoring:
                self.cycle_id = self.after(100, self.monitor_once)
            return

        if not self.monitoring:
            return

        if error:
            self.stop_monitoring()
            self.monitor_button.configure(
                text="Start Monitoring",
                fg_color=self.BLUE,
                hover_color=self.BLUE_HOVER,
            )
            self.monitor_label.configure(
                text="Monitoring failed",
                text_color=self.DANGER,
            )
            messagebox.showerror(
                "Monitoring Error",
                error,
                parent=self.winfo_toplevel(),
            )
            return

        self.monitor_label.configure(
            text=(
                f"PID: {result['pid']}   |   "
                f"CPU: {result['cpu_percent']:.2f}%   |   "
                f"Memory: {result['memory_percent']:.2f}%   |   "
                f"RSS: {result['resident_memory_kb']} KB   |   "
                f"Virtual: {result['virtual_memory_kb']} KB"
            ),
            text_color=self.ACCENT,
        )

        self.cycle_id = self.after(500, self.monitor_once)

    def stop_monitoring(self):
        self.monitoring = False
        self.generation += 1

        if self.cycle_id is not None:
            try:
                self.after_cancel(self.cycle_id)
            except (tk.TclError, RuntimeError):
                pass
            self.cycle_id = None

        # If a worker is running, keep the polling callback alive so its
        # completion is collected and worker_running can be reset.
        if self.poll_id is not None and not self.worker_running:
            try:
                self.after_cancel(self.poll_id)
            except (tk.TclError, RuntimeError):
                pass
            self.poll_id = None

    # ------------------------ ACTION PANEL ------------------------

    def _create_action_panel(self):
        panel = ctk.CTkFrame(
            self, fg_color=self.PANEL,
            border_width=1, border_color=self.BORDER,
            corner_radius=12
        )
        panel.grid(
            row=3, column=0, padx=16, pady=(8, 14), sticky="ew"
        )

        actions = [
            ("Details", self.show_details, False),
            ("Terminate", self.terminate_selected, True),
            ("Suspend", self.suspend_selected, False),
            ("Resume", self.resume_selected, False),
        ]

        for column, (label, command, danger) in enumerate(actions):
            button = ctk.CTkButton(
                panel,
                text=label,
                width=105,
                height=36,
                corner_radius=8,
                command=command,
                fg_color=self.DANGER if danger else self.BUTTON_GREEN,
                hover_color=(
                    self.DANGER_HOVER
                    if danger else self.BUTTON_GREEN_HOVER
                ),
                text_color=self.TEXT,
            )
            button.grid(
                row=0, column=column, padx=7, pady=(12, 8)
            )

        self.monitor_button = ctk.CTkButton(
            panel,
            text="Start Monitoring",
            width=145,
            height=36,
            corner_radius=8,
            command=self.toggle_monitoring,
            fg_color=self.BLUE,
            hover_color=self.BLUE_HOVER,
            text_color=self.TEXT,
        )
        self.monitor_button.grid(
            row=0, column=4, padx=7, pady=(12, 8)
        )

        self.monitor_label = ctk.CTkLabel(
            panel,
            text="Select a process to monitor",
            text_color=self.MUTED,
            font=ctk.CTkFont(size=11),
            anchor="w",
            justify="left",
            wraplength=950,
        )
        self.monitor_label.grid(
            row=1, column=0, columnspan=5,
            padx=14, pady=(3, 12), sticky="ew",
        )

    @staticmethod
    def _make_button(parent, text, command, width=90, secondary=False):
        return ctk.CTkButton(
            parent,
            text=text,
            width=width,
            height=36,
            corner_radius=8,
            command=command,
            fg_color="#24446b" if secondary else "#17665f",
            hover_color="#315b88" if secondary else "#1d8075",
            text_color="#e8f0fb",
        )

    # --------------------------- NAVIGATION -----------------------

    def on_hide(self):
        """Call this when the application navigates away from this page."""
        if self.monitoring:
            self.stop_monitoring()
            self.monitor_button.configure(
                text="Start Monitoring",
                fg_color=self.BLUE,
                hover_color=self.BLUE_HOVER,
            )
            self.monitor_label.configure(
                text="Monitoring stopped",
                text_color=self.ORANGE,
            )

    def on_show(self):
        """Refresh the page when it becomes visible."""
        if not self.destroyed:
            self.refresh_processes()

    # ---------------------------- CLEANUP -------------------------

    def destroy(self):
        if not self.destroyed:
            self.destroyed = True
            self.stop_monitoring()
        super().destroy()


# Compatibility with code using the previous class name.
ProcessControlView = ProcessControlPage
