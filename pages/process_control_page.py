
"""
Process Control Page
Optimized version for DIU Windows System Manager.

- Displays only the latest 20 active processes.
- Runs shell operations in background threads.
- Keeps the GUI responsive.
- Preserves existing features and UI design.
- Compatible with macOS and Linux / Ubuntu.

Save as: pages/process_control_page.py
Bash file: scripts/process_control.sh
"""

import os
import queue
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk


# ================================================================
# CONFIGURATION
# ================================================================

BASE_DIR = Path(__file__).resolve().parent
MAX_PROCESSES = 20


# ================================================================
# SHELL SCRIPT DISCOVERY
# ================================================================

def _find_shell_script():
    """Find the Bash script using common project locations."""

    env_path = os.environ.get("PROCESS_CONTROL_SCRIPT", "").strip()

    candidates = []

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

            if candidate in checked:
                continue

            checked.add(candidate)

            if candidate.is_file():
                return candidate

        except OSError:
            continue

    return None


SHELL_FILE = _find_shell_script()


# ================================================================
# PYTHON - BASH COMMUNICATION
# ================================================================

def _run_shell(operation, *args, timeout=15):
    """Execute a Bash operation."""

    global SHELL_FILE

    if SHELL_FILE is None or not SHELL_FILE.is_file():
        SHELL_FILE = _find_shell_script()

    if SHELL_FILE is None:
        raise RuntimeError(
            "process_control.sh was not found.\n\n"
            f"Expected location:\n"
            f"{BASE_DIR.parent / 'scripts' / 'process_control.sh'}"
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
            raise RuntimeError(
                result.stderr.strip()
                or result.stdout.strip()
                or f"{operation} operation failed."
            )

        return result.stdout.strip()

    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{operation} operation timed out.")

    except FileNotFoundError:
        raise RuntimeError("Bash could not be found in PATH.")

    except OSError as error:
        raise RuntimeError(str(error))


# ================================================================
# PROCESS DATA HELPERS
# ================================================================

def _validate_pid(pid):

    if isinstance(pid, bool):
        raise ValueError("Invalid PID.")

    try:
        pid = int(pid)
    except (ValueError, TypeError):
        raise ValueError("PID must be a positive integer.")

    if pid <= 0:
        raise ValueError("PID must be a positive integer.")

    return pid


def _parse_process_list(output):
    """Convert Bash output into Python dictionaries."""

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

        except (ValueError, TypeError):
            continue

    return processes


def _latest_running(processes):
    """
    Keep only active processes and display the latest 20.

    Zombie, dead and stopped processes are excluded.
    The shell output order is preserved.
    """

    inactive = {
        "Z", "Z+", "ZOMBIE",
        "DEAD", "STOPPED", "T", "T+"
    }

    active = [
        process
        for process in processes
        if process["status"].strip().upper() not in inactive
    ]

    return active[-MAX_PROCESSES:]


# ================================================================
# PUBLIC PROCESS CONTROL API
# ================================================================

def get_processes():

    output = _run_shell("list")

    return _latest_running(
        _parse_process_list(output)
    )


def search_processes(process_name):

    if not isinstance(process_name, str) or not process_name.strip():
        raise ValueError("Enter a process name.")

    output = _run_shell("search", process_name.strip())

    return _latest_running(
        _parse_process_list(output)
    )


def get_process_details(pid):

    output = _run_shell("details", _validate_pid(pid))
    fields = output.split("|", 10)

    if len(fields) != 11:
        raise RuntimeError("Incomplete process details.")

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
        raise RuntimeError(f"Unable to parse details: {error}")


def monitor_process(pid, interval=1):

    pid = _validate_pid(pid)

    if isinstance(interval, bool) or not isinstance(interval, int):
        raise ValueError("Interval must be an integer.")

    if not 1 <= interval <= 10:
        raise ValueError("Interval must be between 1 and 10 seconds.")

    output = _run_shell(
        "monitor",
        pid,
        interval,
        timeout=interval + 10,
    )

    fields = output.split("|")

    if len(fields) != 5:
        raise RuntimeError("Invalid monitoring information.")

    try:
        return {
            "pid": int(fields[0]),
            "cpu_percent": float(fields[1]),
            "memory_percent": float(fields[2]),
            "resident_memory_kb": int(fields[3]),
            "virtual_memory_kb": int(fields[4]),
        }

    except ValueError as error:
        raise RuntimeError(str(error))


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


# Backward compatibility

get_all_processes = get_processes
find_processes = search_processes
stop_process = terminate_process
get_process_info = get_process_details
monitor_process_usage = monitor_process
suspend_process_by_id = suspend_process
resume_process_by_id = resume_process


# ================================================================
# PROCESS CONTROL GUI
# ================================================================

class ProcessControlPage(ctk.CTkFrame):

    # Original theme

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
        self.monitor_token = 0

        self.destroyed = False

        # Background task communication
        self.results = queue.Queue()
        self.active_tasks = set()

        self.poll_id = None
        self.cycle_id = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._create_header()
        self._create_toolbar()
        self._create_process_table()
        self._create_action_panel()

        # Start background result checking
        self._schedule_poll()

        # Load processes without freezing the GUI
        self.refresh_processes()

    # ============================================================
    # BACKGROUND TASK MANAGER
    # ============================================================

    def _start_task(self, key, function, callback):

        if self.destroyed or key in self.active_tasks:
            return

        self.active_tasks.add(key)

        def worker():

            try:
                result = function()
                error = None

            except Exception as exc:
                result = None
                error = str(exc)

            self.results.put((key, result, error, callback))

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    def _schedule_poll(self):

        if self.destroyed:
            return

        self.poll_id = self.after(100, self._poll_results)

    def _poll_results(self):

        self.poll_id = None

        if self.destroyed:
            return

        while True:

            try:
                key, result, error, callback = self.results.get_nowait()

            except queue.Empty:
                break

            self.active_tasks.discard(key)

            if self.destroyed:
                break

            try:
                callback(result, error)
            except tk.TclError:
                pass

        self._schedule_poll()

    # ============================================================
    # HEADER
    # ============================================================

    def _create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color=self.PANEL,
            border_width=1,
            border_color=self.BORDER,
            corner_radius=14,
        )

        header.grid(
            row=0,
            column=0,
            padx=16,
            pady=(14, 8),
            sticky="ew",
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="PROCESS CONTROL",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            padx=20,
            pady=(15, 3),
            sticky="w",
        )

        ctk.CTkLabel(
            header,
            text="Monitor, inspect and manage running system processes",
            font=ctk.CTkFont(size=12),
            text_color=self.MUTED,
        ).grid(
            row=1,
            column=0,
            padx=20,
            pady=(0, 15),
            sticky="w",
        )

    # ============================================================
    # TOOLBAR
    # ============================================================

    def _create_toolbar(self):

        toolbar = ctk.CTkFrame(
            self,
            fg_color=self.PANEL,
            border_width=1,
            border_color=self.BORDER,
            corner_radius=12,
        )

        toolbar.grid(
            row=1,
            column=0,
            padx=16,
            pady=7,
            sticky="ew",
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
            row=0,
            column=0,
            padx=(12, 8),
            pady=12,
            sticky="ew",
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_processes(),
        )

        self._make_button(
            toolbar, "Search", self.search_processes, 85
        ).grid(row=0, column=1, padx=4, pady=12)

        self._make_button(
            toolbar, "Show All", self.clear_search, 85, True
        ).grid(row=0, column=2, padx=4, pady=12)

        self._make_button(
            toolbar, "Refresh", self.refresh_processes, 85
        ).grid(row=0, column=3, padx=(4, 12), pady=12)

    # ============================================================
    # PROCESS TABLE
    # ============================================================

    def _create_process_table(self):

        panel = ctk.CTkFrame(
            self,
            fg_color=self.PANEL,
            border_width=1,
            border_color=self.BORDER,
            corner_radius=12,
        )

        panel.grid(
            row=2,
            column=0,
            padx=16,
            pady=8,
            sticky="nsew",
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            panel,
            text="Running Processes",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=self.TEXT,
        ).grid(
            row=0,
            column=0,
            padx=16,
            pady=(12, 14),
            sticky="w",
        )

        header = ctk.CTkFrame(
            panel,
            fg_color=self.PANEL,
            corner_radius=0,
        )

        header.grid(
            row=1,
            column=0,
            padx=10,
            pady=(0, 5),
            sticky="ew",
        )

        self.column_weights = [1, 3, 2, 1, 1, 1]

        for column, weight in enumerate(self.column_weights):

            header.grid_columnconfigure(
                column,
                weight=weight,
                uniform="process_columns",
            )

        headings = [
            "PID",
            "Process Name",
            "User",
            "Status",
            "CPU %",
            "Memory %",
        ]

        for column, heading in enumerate(headings):

            ctk.CTkLabel(
                header,
                text=heading,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=self.HEADER_BLUE,
                anchor="w",
            ).grid(
                row=0,
                column=column,
                padx=9,
                pady=10,
                sticky="ew",
            )

        self.table = ctk.CTkScrollableFrame(
            panel,
            fg_color=self.PANEL,
            corner_radius=0,
            scrollbar_button_color=self.BORDER,
            scrollbar_button_hover_color=self.MUTED,
        )

        self.table.grid(
            row=2,
            column=0,
            padx=10,
            pady=(0, 5),
            sticky="nsew",
        )

        for column, weight in enumerate(self.column_weights):

            self.table.grid_columnconfigure(
                column,
                weight=weight,
                uniform="process_columns",
            )

        self.status_label = ctk.CTkLabel(
            panel,
            text="Loading processes...",
            text_color=self.MUTED,
            font=ctk.CTkFont(size=11),
        )

        self.status_label.grid(
            row=3,
            column=0,
            padx=16,
            pady=(5, 10),
            sticky="w",
        )

        # Reuse existing table widgets instead of recreating them
        self.row_widgets = []

    def render_processes(self):

        # Remove old rows only when the number of rows changes
        if len(self.row_widgets) != len(self.processes):

            for row in self.row_widgets:
                for widget in row:
                    widget.destroy()

            self.row_widgets = []

            for index in range(len(self.processes)):

                widgets = []

                for column in range(6):

                    cell = ctk.CTkLabel(
                        self.table,
                        text="",
                        anchor="w",
                        font=ctk.CTkFont(size=12),
                        text_color=self.TEXT,
                        corner_radius=3,
                        height=32,
                    )

                    cell.grid(
                        row=index,
                        column=column,
                        padx=3,
                        pady=2,
                        sticky="ew",
                    )

                    cell.bind(
                        "<Button-1>",
                        lambda event, i=index:
                            self._select_row(i),
                    )

                    widgets.append(cell)

                self.row_widgets.append(widgets)

        if not self.processes:

            for row in self.row_widgets:
                for cell in row:
                    cell.destroy()

            self.row_widgets = []

            empty = ctk.CTkLabel(
                self.table,
                text="No active processes found.",
                text_color=self.MUTED,
                font=ctk.CTkFont(size=13),
            )

            empty.grid(
                row=0,
                column=0,
                columnspan=6,
                padx=12,
                pady=20,
            )

            self.empty_label = empty

        else:

            if hasattr(self, "empty_label"):
                try:
                    self.empty_label.destroy()
                except tk.TclError:
                    pass

                del self.empty_label

        for index, process in enumerate(self.processes):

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

            elif index % 2 == 0:
                row_color = self.PANEL

            else:
                row_color = self.ROW_ALT

            for column, value in enumerate(values):

                cell = self.row_widgets[index][column]

                cell.configure(
                    text=value,
                    fg_color=row_color,
                )

        self.status_label.configure(
            text=(
                f"{len(self.processes)} of {MAX_PROCESSES} "
                f"active processes displayed"
                + (
                    f"  |  Selected PID: {self.selected_pid}"
                    if self.selected_pid is not None else ""
                )
            )
        )

    def _select_row(self, index):

        if index < len(self.processes):
            self.select_process(
                self.processes[index]["pid"]
            )

    def select_process(self, pid):

        self.selected_pid = pid
        self.render_processes()

    # ============================================================
    # REFRESH AND SEARCH
    # ============================================================

    def refresh_processes(self):

        if self.destroyed:
            return

        self.status_label.configure(
            text="Loading latest 20 active processes..."
        )

        self._start_task(
            "refresh",
            get_processes,
            self._refresh_complete,
        )

    def _refresh_complete(self, result, error):

        if error:

            self.status_label.configure(
                text="Unable to load processes"
            )

            messagebox.showerror(
                "Process Control Error",
                error,
                parent=self.winfo_toplevel(),
            )

            return

        self.processes = result
        self.selected_pid = None

        self.render_processes()

    def search_processes(self):

        name = self.search_entry.get().strip()

        if not name:

            messagebox.showwarning(
                "Search",
                "Enter a process name.",
                parent=self.winfo_toplevel(),
            )

            return

        self.status_label.configure(
            text=f"Searching for {name}..."
        )

        self._start_task(
            "search",
            lambda: search_processes(name),
            self._search_complete,
        )

    def _search_complete(self, result, error):

        if error:

            messagebox.showerror(
                "Search Error",
                error,
                parent=self.winfo_toplevel(),
            )

            return

        self.processes = result
        self.selected_pid = None

        self.render_processes()

    def clear_search(self):

        self.search_entry.delete(0, "end")
        self.refresh_processes()

    # ============================================================
    # PROCESS SELECTION
    # ============================================================

    def _require_selection(self):

        if self.selected_pid is None:

            messagebox.showwarning(
                "Process Selection",
                "Select a process from the table first.",
                parent=self.winfo_toplevel(),
            )

            return False

        return True

    # ============================================================
    # PROCESS ACTIONS
    # ============================================================

    def _run_action(self, function, title):

        self.status_label.configure(
            text=f"{title} in progress..."
        )

        self._start_task(
            "action",
            function,
            lambda result, error:
                self._action_complete(result, error, title),
        )

    def _action_complete(self, result, error, title):

        if error:

            messagebox.showerror(
                f"{title} Error",
                error,
                parent=self.winfo_toplevel(),
            )

            return

        messagebox.showinfo(
            title,
            result.get("message") or "Operation completed.",
            parent=self.winfo_toplevel(),
        )

        self.refresh_processes()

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

    # ============================================================
    # PROCESS DETAILS
    # ============================================================

    def show_details(self):

        if not self._require_selection():
            return

        pid = self.selected_pid

        self._start_task(
            "details",
            lambda: get_process_details(pid),
            lambda result, error:
                self._show_details_result(result, error, pid),
        )

    def _show_details_result(self, details, error, pid):

        if error:

            messagebox.showerror(
                "Process Details Error",
                error,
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
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 10),
        )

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
            fill="both",
            expand=True,
            padx=18,
            pady=(0, 18),
        )

        for key, value in details.items():

            label = key.replace("_", " ").title()

            details_box.insert(
                "end",
                f"{label}:  {value}\n\n",
            )

        details_box.configure(state="disabled")
        window.focus()

    # ============================================================
    # PROCESS MONITORING
    # ============================================================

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
        self.monitor_token += 1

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

        if self.destroyed or not self.monitoring:
            return

        pid = self.monitor_pid
        token = self.monitor_token

        self._start_task(
            "monitor",
            lambda: monitor_process(pid, 1),
            lambda result, error:
                self._monitor_complete(result, error, token),
        )

    def _monitor_complete(self, result, error, token):

        if self.destroyed:
            return

        if token != self.monitor_token or not self.monitoring:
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

        self.cycle_id = self.after(
            500,
            self.monitor_once,
        )

    def stop_monitoring(self):

        self.monitoring = False
        self.monitor_token += 1

        if self.cycle_id is not None:

            try:
                self.after_cancel(self.cycle_id)
            except (tk.TclError, RuntimeError):
                pass

            self.cycle_id = None

    # ============================================================
    # ACTION PANEL
    # ============================================================

    def _create_action_panel(self):

        panel = ctk.CTkFrame(
            self,
            fg_color=self.PANEL,
            border_width=1,
            border_color=self.BORDER,
            corner_radius=12,
        )

        panel.grid(
            row=3,
            column=0,
            padx=16,
            pady=(8, 14),
            sticky="ew",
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
                row=0,
                column=column,
                padx=7,
                pady=(12, 8),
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
            row=0,
            column=4,
            padx=7,
            pady=(12, 8),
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
            row=1,
            column=0,
            columnspan=5,
            padx=14,
            pady=(3, 12),
            sticky="ew",
        )

    @staticmethod
    def _make_button(
        parent,
        text,
        command,
        width=90,
        secondary=False,
    ):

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

    # ============================================================
    # NAVIGATION
    # ============================================================

    def on_hide(self):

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

        if not self.destroyed:
            self.refresh_processes()

    # ============================================================
    # CLEANUP
    # ============================================================

    def destroy(self):

        if not self.destroyed:

            self.destroyed = True

            self.stop_monitoring()

            if self.poll_id is not None:

                try:
                    self.after_cancel(self.poll_id)
                except (tk.TclError, RuntimeError):
                    pass

                self.poll_id = None

        super().destroy()


# Backward compatibility

ProcessControlView = ProcessControlPage
