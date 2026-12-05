"""NEXUS System Management — organized, read-only host diagnostics."""
from datetime import datetime

import customtkinter as ctk

from pages.common import (
    PANEL, PANEL_ALT, BORDER, TEXT, MUTED, ACCENT, BLUE, PURPLE, ORANGE,
    page_title, output_box, show_output, run_script,
)


class ServiceManagementPage(ctk.CTkFrame):
    """Launches the dedicated system-management Bash report actions."""

    TOOLS = [
        ("◈", "System diagnostics", "diagnostics", "Host identity, uptime and system health.", ACCENT),
        ("▤", "Storage overview", "storage", "Mounted volumes, capacity and available space.", BLUE),
        ("⌁", "Network overview", "network", "Network interfaces and configured addresses.", PURPLE),
    ]

    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.current_action = None
        self.buttons = {}

        page_title(
            self, "Service Management",
            "A practical control room for inspecting your machine and its resources.",
            "OPERATIONS  /  SYSTEM UTILITIES",
        )

        # Summary strip
        summary = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=15,
                               border_width=1, border_color=BORDER)
        summary.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(summary, text="SYSTEM TOOLKIT", text_color=TEXT,
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=18, pady=(14, 2))
        ctk.CTkLabel(summary, text="Run an individual report or collect all three reports in sequence.",
                     text_color=MUTED, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=18, pady=(0, 13))

        # Tool cards
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 14))
        for column in range(3):
            grid.grid_columnconfigure(column, weight=1, uniform="toolcards")
        for index, (symbol, title, action, description, accent) in enumerate(self.TOOLS):
            card = ctk.CTkFrame(grid, fg_color=PANEL, corner_radius=15,
                                border_width=1, border_color=BORDER)
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 6, 6 if index < 2 else 0))
            ctk.CTkLabel(card, text=symbol, text_color=accent,
                         font=ctk.CTkFont(size=27, weight="bold")).pack(anchor="w", padx=15, pady=(13, 2))
            ctk.CTkLabel(card, text=title, text_color=TEXT,
                         font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=15)
            ctk.CTkLabel(card, text=description, text_color=MUTED, wraplength=210,
                         justify="left", height=42,
                         font=ctk.CTkFont(size=10)).pack(anchor="w", padx=15, pady=(5, 11))
            button = ctk.CTkButton(
                card, text="Run report  →", height=34, corner_radius=9,
                fg_color=PANEL_ALT, hover_color="#263b55", text_color=accent,
                command=lambda a=action: self.run_action(a),
            )
            button.pack(fill="x", padx=13, pady=(0, 13))
            self.buttons[action] = button

        # Output toolbar
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", pady=(1, 7))
        ctk.CTkLabel(toolbar, text="DIAGNOSTIC OUTPUT", text_color=TEXT,
                     font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        ctk.CTkButton(toolbar, text="Run all reports", width=125, height=30,
                      fg_color="#17665f", hover_color="#1d8075",
                      command=self.run_all).pack(side="right", padx=(7, 0))
        ctk.CTkButton(toolbar, text="Clear", width=65, height=30,
                      fg_color=PANEL_ALT, hover_color="#263b55",
                      command=self.clear_output).pack(side="right")

        self.output = output_box(self, 15)
        self.output.pack(fill="both", expand=True)
        show_output(
            self.output,
            "DIU  /  SERVICE MANAGEMENT CONSOLE\n"
            "Status: Ready\n\n"
            "Select a report to inspect your system. These commands are designed for read-only diagnostics; "
            "they do not delete files or change system configuration.",
        )

    def run_action(self, action, append=False):
        labels = {"diagnostics": "SYSTEM DIAGNOSTICS", "storage": "STORAGE OVERVIEW", "network": "NETWORK OVERVIEW"}
        try:
            result = run_script("service_management.sh", action)
            body = result.stdout.strip() or result.stderr.strip() or "The script returned no output."
            status = "SUCCESS" if result.returncode == 0 else f"EXIT CODE {result.returncode}"
            block = f"[{datetime.now():%Y-%m-%d %H:%M:%S}]  {labels.get(action, action.upper())}  /  {status}\n{'─' * 66}\n{body}"
            if result.returncode:
                block += f"\n\nReport completed with exit code {result.returncode}."
            if append:
                old = self.output.get("1.0", "end").strip()
                show_output(self.output, f"{old}\n\n{block}")
            else:
                show_output(self.output, block)
            self.current_action = action
        except Exception as exc:
            show_output(self.output, f"Unable to run {action} report.\n\n{exc}")

    def run_all(self):
        show_output(self.output, "DIU  /  COLLECTING SERVICE REPORTS\n")
        for index, (_symbol, _title, action, _description, _accent) in enumerate(self.TOOLS):
            self.run_action(action, append=True)

    def clear_output(self):
        show_output(self.output, "DIU  /  SERVICE MANAGEMENT CONSOLE\nOutput cleared. Select a report to continue.")

    def on_show(self):
        pass
