"""NEXUS Process Control — inspect a process before sending an OS signal."""
from datetime import datetime
import tkinter.messagebox as messagebox

import customtkinter as ctk
import psutil

from pages.common import (
    PANEL, PANEL_ALT, BORDER, TEXT, MUTED, ACCENT, BLUE, ORANGE, RED,
    page_title, output_box, show_output, run_script,
)


class ProcessControlPage(ctk.CTkFrame):
    """A focused, confirmation-based interface for process signals."""

    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.target_process = None

        page_title(
            self, "Process Control",
            "Inspect a process, verify its identity, then choose a controlled action.",
            "OPERATIONS  /  PROCESS CONTROL",
        )

        # Safety banner
        warning = ctk.CTkFrame(
            self, fg_color="#291b29", corner_radius=14,
            border_width=1, border_color="#633849",
        )
        warning.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(
            warning, text="!  PROTECTED OPERATIONS", text_color="#ff9aaa",
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(anchor="w", padx=17, pady=(12, 3))
        ctk.CTkLabel(
            warning,
            text="Suspending or terminating the wrong process can interrupt applications or cause data loss. "
                 "Always inspect the PID and process owner before continuing.",
            text_color="#e7cbd2", wraplength=950, justify="left",
            font=ctk.CTkFont(size=11),
        ).pack(anchor="w", padx=17, pady=(0, 12))

        # Target selection panel
        target = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=16,
                              border_width=1, border_color=BORDER)
        target.pack(fill="x", pady=(0, 13))
        ctk.CTkLabel(target, text="TARGET PROCESS", text_color=TEXT,
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=18, pady=(15, 2))
        ctk.CTkLabel(target, text="Enter a process ID (PID) to retrieve its current identity.",
                     text_color=MUTED, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=18, pady=(0, 12))

        controls = ctk.CTkFrame(target, fg_color="transparent")
        controls.pack(fill="x", padx=14, pady=(0, 15))
        self.pid_entry = ctk.CTkEntry(
            controls, placeholder_text="e.g. 4821  ·  Process ID", height=40,
            width=250, border_color=BORDER, fg_color="#0a1525",
        )
        self.pid_entry.pack(side="left", padx=(3, 8))
        self.pid_entry.bind("<Return>", lambda _event: self.inspect_process())
        ctk.CTkButton(
            controls, text="⌕  Inspect process", height=40, width=145,
            fg_color="#24446b", hover_color="#315985",
            command=self.inspect_process,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            controls, text="Clear", height=40, width=76,
            fg_color=PANEL_ALT, hover_color="#263b55",
            command=self.clear_target,
        ).pack(side="left", padx=4)

        # Process identity card
        self.identity = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=16,
                                     border_width=1, border_color=BORDER)
        self.identity.pack(fill="x", pady=(0, 13))
        top = ctk.CTkFrame(self.identity, fg_color="transparent")
        top.pack(fill="x", padx=17, pady=(13, 5))
        ctk.CTkLabel(top, text="PROCESS IDENTITY", text_color=TEXT,
                     font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        self.identity_status = ctk.CTkLabel(top, text="NOT INSPECTED", text_color=ORANGE,
                                            font=ctk.CTkFont(size=9, weight="bold"))
        self.identity_status.pack(side="right")
        self.identity_value = ctk.CTkLabel(
            self.identity, text="No process selected", text_color=MUTED,
            font=ctk.CTkFont(size=12), anchor="w",
        )
        self.identity_value.pack(fill="x", padx=18, pady=(2, 15))

        # Actions
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", pady=(0, 13))
        ctk.CTkLabel(actions, text="AVAILABLE ACTIONS", text_color=MUTED,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", pady=(0, 7))
        action_row = ctk.CTkFrame(actions, fg_color="transparent")
        action_row.pack(fill="x")
        self.action_buttons = []
        for label, action, color, hover in (
            ("Ⅱ   Suspend", "suspend", "#72512b", "#8b6536"),
            ("▶   Resume", "resume", "#17665f", "#1d8075"),
            ("×   Terminate", "terminate", "#87384a", "#a4465b"),
        ):
            button = ctk.CTkButton(
                action_row, text=label, height=43, corner_radius=10,
                fg_color=color, hover_color=hover,
                command=lambda a=action: self.control(a),
            )
            button.pack(side="left", expand=True, fill="x", padx=(0, 8))
            self.action_buttons.append(button)

        # Activity log
        log_head = ctk.CTkFrame(self, fg_color="transparent")
        log_head.pack(fill="x", pady=(3, 7))
        ctk.CTkLabel(log_head, text="ACTIVITY CONSOLE", text_color=TEXT,
                     font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        ctk.CTkButton(log_head, text="Clear log", width=80, height=27,
                      fg_color=PANEL_ALT, hover_color="#263b55",
                      command=self.clear_log).pack(side="right")
        self.output = output_box(self, 10)
        self.output.pack(fill="both", expand=True)
        show_output(self.output, "NEXUS  /  PROCESS CONTROL CONSOLE\nReady. Enter a PID and select Inspect process to begin.")

    def inspect_process(self):
        raw_pid = self.pid_entry.get().strip()
        try:
            pid = int(raw_pid)
            if pid <= 1:
                raise ValueError("PID must be greater than 1.")
            proc = psutil.Process(pid)
            with proc.oneshot():
                name = proc.name()
                username = proc.username()
                status = proc.status()
                created = datetime.fromtimestamp(proc.create_time()).strftime("%Y-%m-%d %H:%M:%S")
                cpu = proc.cpu_percent(interval=0.1)
                memory = proc.memory_info().rss / (1024 * 1024)
            self.target_process = {"pid": pid, "name": name, "username": username}
            self.identity_status.configure(text="IDENTITY VERIFIED", text_color=ACCENT)
            self.identity_value.configure(
                text=f"{name}    •    PID {pid}    •    Owner: {username}\n"
                     f"Status: {status}    •    CPU: {cpu:.1f}%    •    Memory: {memory:.1f} MB\n"
                     f"Started: {created}", text_color=TEXT,
            )
            self._log(f"INSPECT  PID={pid}  NAME={name}  OWNER={username}  STATUS={status}")
        except (ValueError, psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess) as exc:
            self.target_process = None
            self.identity_status.configure(text="INSPECTION FAILED", text_color=RED)
            self.identity_value.configure(text=str(exc), text_color=RED)
            messagebox.showerror("Process inspection", str(exc), parent=self)

    def control(self, action):
        if not self.target_process:
            messagebox.showwarning("Inspect required", "Inspect a process successfully before choosing an action.", parent=self)
            return
        pid = self.target_process["pid"]
        try:
            proc = psutil.Process(pid)
            if proc.name() != self.target_process["name"]:
                raise psutil.NoSuchProcess(pid, msg="The process identity changed. Inspect the PID again.")
            owner = proc.username()
            verb = {"suspend": "SUSPEND", "resume": "RESUME", "terminate": "TERMINATE"}[action]
            if not messagebox.askyesno(
                f"Confirm {verb.lower()}",
                f"{verb} this process?\n\nName: {proc.name()}\nPID: {pid}\nOwner: {owner}\n\n"
                "Only continue if you understand the impact.", parent=self,
            ):
                self._log(f"CANCELLED  {verb}  PID={pid}")
                return
            result = run_script("process_control.sh", action, pid)
            output = result.stdout.strip() or result.stderr.strip() or "No output returned."
            self._log(f"{verb}  PID={pid}  EXIT={result.returncode}\n{output}")
            if result.returncode == 0 and action == "terminate":
                self.target_process = None
                self.identity_status.configure(text="PROCESS TERMINATED", text_color=ORANGE)
                self.identity_value.configure(text=f"PID {pid} — {self.target_process or 'No active target'}", text_color=MUTED)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess, KeyError) as exc:
            messagebox.showerror("Process control", str(exc), parent=self)
            self._log(f"ERROR  {action.upper()}  PID={pid}  {exc}")
        except Exception as exc:
            messagebox.showerror("Process control error", str(exc), parent=self)
            self._log(f"ERROR  {action.upper()}  PID={pid}  {exc}")

    def clear_target(self):
        self.pid_entry.delete(0, "end")
        self.target_process = None
        self.identity_status.configure(text="NOT INSPECTED", text_color=ORANGE)
        self.identity_value.configure(text="No process selected", text_color=MUTED)

    def clear_log(self):
        show_output(self.output, "NEXUS  /  PROCESS CONTROL CONSOLE\nLog cleared.")

    def _log(self, message):
        current = self.output.get("1.0", "end").strip()
        stamp = datetime.now().strftime("%H:%M:%S")
        show_output(self.output, f"{current}\n\n[{stamp}]  {message}")

    def on_show(self):
        pass
