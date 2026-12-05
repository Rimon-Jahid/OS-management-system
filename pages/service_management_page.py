
"""Service Management — Real service monitoring with safe demo controls."""

from datetime import datetime
import customtkinter as ctk

from pages.common import (
    PANEL, PANEL_ALT, BORDER, TEXT, MUTED, ACCENT, BLUE, PURPLE,
    page_title, output_box, show_output, run_script,
)


class ServiceManagementPage(ctk.CTkFrame):

    DEMO_SERVICES = {
        "Demo Web Server": {"status": "Running", "enabled": True},
        "Demo Database": {"status": "Stopped", "enabled": False},
        "Demo Background Task": {"status": "Running", "enabled": True},
    }

    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")

        self.app = app
        self.demo_services = {
            name: data.copy()
            for name, data in self.DEMO_SERVICES.items()
        }

        page_title(
            self,
            "Service Management",
            "Monitor actual system services and simulate service operations.",
            "OPERATIONS  /  SERVICE MANAGEMENT",
        )

        # ================= SUMMARY =================

        summary = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER,
        )
        summary.pack(fill="x", pady=(0, 15))

        summary.grid_columnconfigure((0, 1, 2), weight=1)

        self._summary_item(
            summary, 0, "REAL SERVICES",
            "System Monitoring", ACCENT
        )

        self._summary_item(
            summary, 1, "DEMO SERVICES",
            "3 Simulated Services", BLUE
        )

        self._summary_item(
            summary, 2, "OPERATION MODE",
            "Read-only + Demo", PURPLE
        )

        # ================= PANELS =================

        panels = ctk.CTkFrame(self, fg_color="transparent")
        panels.pack(fill="x", pady=(0, 14))

        panels.grid_columnconfigure((0, 1), weight=1, uniform="panels")

        # ---------- REAL SERVICE PANEL ----------

        real_panel = ctk.CTkFrame(
            panels,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER,
        )
        real_panel.grid(
            row=0, column=0,
            sticky="nsew", padx=(0, 7)
        )

        self._panel_heading(
            real_panel,
            "REAL SERVICE MONITORING",
            "View available services and inspect individual service status.",
            ACCENT,
        )

        self.service_input = ctk.CTkEntry(
            real_panel,
            height=42,
            corner_radius=9,
            placeholder_text="Service name (e.g. secd)",
            font=ctk.CTkFont(size=12),
        )
        self.service_input.pack(
            fill="x", padx=17, pady=(5, 10)
        )

        ctk.CTkButton(
            real_panel,
            text="View All Services",
            height=40,
            corner_radius=9,
            fg_color="#17665F",
            hover_color="#1D8075",
            command=self.view_services,
        ).pack(fill="x", padx=17, pady=5)

        ctk.CTkButton(
            real_panel,
            text="Check Service Status",
            height=40,
            corner_radius=9,
            fg_color=PANEL_ALT,
            hover_color="#263B55",
            text_color=TEXT,
            command=self.check_status,
        ).pack(fill="x", padx=17, pady=(5, 17))

        # ---------- DEMO SERVICE PANEL ----------

        demo_panel = ctk.CTkFrame(
            panels,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER,
        )
        demo_panel.grid(
            row=0, column=1,
            sticky="nsew", padx=(7, 0)
        )

        self._panel_heading(
            demo_panel,
            "SAFE DEMO CONTROLS",
            "Practice service operations without changing real system services.",
            BLUE,
        )

        self.demo_menu = ctk.CTkOptionMenu(
            demo_panel,
            values=list(self.demo_services.keys()),
            height=40,
            corner_radius=9,
            command=self.update_demo_display,
        )
        self.demo_menu.pack(
            fill="x", padx=17, pady=(5, 10)
        )

        self.demo_status = ctk.CTkLabel(
            demo_panel,
            text="● Running",
            text_color=ACCENT,
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.demo_status.pack(
            anchor="w", padx=19, pady=(3, 8)
        )

        action_frame = ctk.CTkFrame(
            demo_panel, fg_color="transparent"
        )
        action_frame.pack(fill="x", padx=12, pady=4)

        action_frame.grid_columnconfigure(
            (0, 1, 2), weight=1
        )

        demo_actions = [
            ("Start", "#17665F", "#1D8075"),
            ("Stop", "#B91C1C", "#991B1B"),
            ("Restart", "#245A91", "#19436D"),
        ]

        for column, (action, color, hover) in enumerate(demo_actions):
            ctk.CTkButton(
                action_frame,
                text=action,
                height=36,
                corner_radius=8,
                fg_color=color,
                hover_color=hover,
                command=lambda a=action: self.demo_action(a),
            ).grid(
                row=0, column=column,
                padx=4, sticky="ew"
            )

        startup_frame = ctk.CTkFrame(
            demo_panel, fg_color="transparent"
        )
        startup_frame.pack(
            fill="x", padx=12, pady=(7, 16)
        )

        startup_frame.grid_columnconfigure(
            (0, 1), weight=1
        )

        ctk.CTkButton(
            startup_frame,
            text="Enable Startup",
            height=35,
            fg_color=PANEL_ALT,
            hover_color="#263B55",
            command=lambda: self.demo_startup(True),
        ).grid(
            row=0, column=0, padx=4, sticky="ew"
        )

        ctk.CTkButton(
            startup_frame,
            text="Disable Startup",
            height=35,
            fg_color=PANEL_ALT,
            hover_color="#263B55",
            command=lambda: self.demo_startup(False),
        ).grid(
            row=0, column=1, padx=4, sticky="ew"
        )

        # ================= OUTPUT =================

        toolbar = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        toolbar.pack(fill="x", pady=(3, 7))

        ctk.CTkLabel(
            toolbar,
            text="SERVICE COMMAND OUTPUT",
            text_color=TEXT,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(side="left")

        ctk.CTkButton(
            toolbar,
            text="Clear Output",
            width=100,
            height=29,
            fg_color=PANEL_ALT,
            hover_color="#263B55",
            command=self.clear_output,
        ).pack(side="right")

        self.output = output_box(self, 14)
        self.output.pack(fill="both", expand=True)

        show_output(
            self.output,
            "DIU / SERVICE MANAGEMENT CONSOLE\n"
            "STATUS: READY\n"
            "============================================\n\n"
            "REAL SERVICE MONITORING\n"
            "• View all available services.\n"
            "• Check individual service status.\n\n"
            "SAFE DEMO CONTROLS\n"
            "• Start, Stop and Restart simulation.\n"
            "• Enable and Disable startup simulation.\n\n"
            "Real services are monitored using your existing Bash script.\n"
            "Demo operations do not modify system services."
        )

        self.update_demo_display()

    # ================= UI HELPERS =================

    def _summary_item(self, parent, column, heading, value, color):
        frame = ctk.CTkFrame(
            parent, fg_color="transparent"
        )
        frame.grid(
            row=0, column=column,
            sticky="ew", padx=14, pady=14
        )

        ctk.CTkLabel(
            frame,
            text=heading,
            text_color=MUTED,
            font=ctk.CTkFont(size=9, weight="bold"),
        ).pack(anchor="w")

        ctk.CTkLabel(
            frame,
            text=value,
            text_color=color,
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", pady=(4, 0))

    def _panel_heading(self, parent, title, description, color):
        ctk.CTkLabel(
            parent,
            text=title,
            text_color=color,
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", padx=17, pady=(17, 5))

        ctk.CTkLabel(
            parent,
            text=description,
            text_color=MUTED,
            font=ctk.CTkFont(size=10),
            wraplength=350,
            justify="left",
        ).pack(anchor="w", padx=17, pady=(0, 10))

    def write_output(self, message):
        show_output(self.output, message)

    def append_output(self, message):
        previous = self.output.get("1.0", "end").strip()
        self.write_output(previous + "\n\n" + message)

    # ================= REAL SERVICE FUNCTIONS =================

    def execute_script(self, action, service_name=None):
        try:
            args = [action]

            if service_name:
                args.append(service_name)

            # Uses the existing service_management.sh file.
            result = run_script("service_management.sh", *args)

            output = result.stdout.strip()

            if result.stderr.strip():
                output += "\n\n" + result.stderr.strip()

            if not output:
                output = "No output was returned."

            status = (
                "SUCCESS"
                if result.returncode == 0
                else f"EXIT CODE: {result.returncode}"
            )

            report = (
                f"[{datetime.now():%Y-%m-%d %H:%M:%S}]\n"
                f"ACTION: {action.upper()}\n"
                f"RESULT: {status}\n"
                f"{'=' * 55}\n\n"
                f"{output}"
            )

            self.write_output(report)

        except Exception as error:
            self.write_output(
                f"Unable to execute service command.\n\n{error}"
            )

    def view_services(self):
        # Original Bash behavior: no argument lists all services.
        self.execute_script("list")

    def check_status(self):
        service_name = self.service_input.get().strip()

        if not service_name:
            self.write_output(
                "INPUT REQUIRED\n"
                "--------------------------------------\n"
                "Please enter a service name."
            )
            return

        # Original Bash behavior: status + service name.
        self.execute_script("status", service_name)

    # ================= DEMO FUNCTIONS =================

    def update_demo_display(self, choice=None):
        name = self.demo_menu.get()
        service = self.demo_services[name]

        status = service["status"]
        startup = service["enabled"]

        color = ACCENT if status == "Running" else "#F87171"

        self.demo_status.configure(
            text=f"● {status}",
            text_color=color,
        )

        self.write_output(
            "SAFE DEMO MODE\n"
            "============================================\n\n"
            f"Service        : {name}\n"
            f"Current Status : {status}\n"
            f"Startup        : {'Enabled' if startup else 'Disabled'}\n\n"
            "This is simulated information.\n"
            "No real system service has been changed."
        )

    def demo_action(self, action):
        name = self.demo_menu.get()

        if action in ("Start", "Restart"):
            self.demo_services[name]["status"] = "Running"
        elif action == "Stop":
            self.demo_services[name]["status"] = "Stopped"

        self.update_demo_display()

        self.append_output(
            f"DEMO ACTION: {action.upper()}\n"
            f"Service: {name}\n"
            "Result: Simulation completed."
        )

    def demo_startup(self, enabled):
        name = self.demo_menu.get()
        self.demo_services[name]["enabled"] = enabled

        self.update_demo_display()

        state = "ENABLED" if enabled else "DISABLED"

        self.append_output(
            f"DEMO STARTUP: {state}\n"
            f"Service: {name}\n"
            "Result: Simulation completed."
        )



    def clear_output(self):
        self.write_output(
            "DIU / SERVICE MANAGEMENT CONSOLE\n"
            "Output cleared. Select an operation to continue."
        )

    def on_show(self):
        pass
