"""NEXUS System Information — host profile and live resource snapshot."""
import platform
from datetime import datetime

import customtkinter as ctk
import psutil

from pages.common import (
    PANEL, PANEL_ALT, BORDER, TEXT, MUTED, ACCENT, BLUE, PURPLE, ORANGE,
    page_title, make_card, output_box, show_output, run_script,
)


class SystemInformationPage(ctk.CTkFrame):
    """Displays local host facts plus details supplied by the Bash script."""

    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.metric_values = {}

        page_title(
            self, "System Information",
            "A clear overview of your operating system, hardware and runtime environment.",
            "DEVICE  /  SYSTEM PROFILE",
        )

        # Host identity hero
        hero = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=17,
                            border_width=1, border_color=BORDER)
        hero.pack(fill="x", pady=(0, 14))
        hero_top = ctk.CTkFrame(hero, fg_color="transparent")
        hero_top.pack(fill="x", padx=19, pady=(16, 2))
        ctk.CTkLabel(hero_top, text="◉", text_color=ACCENT,
                     font=ctk.CTkFont(size=28, weight="bold")).pack(side="left", padx=(0, 12))
        name_block = ctk.CTkFrame(hero_top, fg_color="transparent")
        name_block.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(name_block, text=platform.node() or "This computer", text_color=TEXT,
                     font=ctk.CTkFont(size=21, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(name_block, text=f"{platform.system()}  {platform.release()}  ·  {platform.machine()}",
                     text_color=MUTED, font=ctk.CTkFont(size=11)).pack(anchor="w", pady=(2, 0))
        self.profile_status = ctk.CTkLabel(hero, text="●  LOCAL HOST PROFILE",
                                           text_color=ACCENT, font=ctk.CTkFont(size=9, weight="bold"))
        self.profile_status.pack(anchor="w", padx=20, pady=(5, 14))

        # Resource snapshot cards
        section = ctk.CTkFrame(self, fg_color="transparent")
        section.pack(fill="x", pady=(0, 13))
        ctk.CTkLabel(section, text="RESOURCE SNAPSHOT", text_color=TEXT,
                     font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", pady=(0, 8))
        cards = ctk.CTkFrame(section, fg_color="transparent")
        cards.pack(fill="x")
        for column in range(3):
            cards.grid_columnconfigure(column, weight=1, uniform="infocards")
        metrics = [
            ("LOGICAL CPUs", str(psutil.cpu_count(logical=True) or "—"), BLUE, "PROCESSING"),
            ("MEMORY USAGE", "—", ACCENT, "RAM UTILIZATION"),
            ("ROOT DISK", "—", PURPLE, "STORAGE UTILIZATION"),
        ]
        for index, (title, value, color, note) in enumerate(metrics):
            card, value_label = make_card(cards, title, value, color, note)
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 6, 6 if index < 2 else 0))
            self.metric_values[title] = value_label

        # Runtime facts
        facts = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=15,
                             border_width=1, border_color=BORDER)
        facts.pack(fill="x", pady=(0, 13))
        ctk.CTkLabel(facts, text="RUNTIME DETAILS", text_color=TEXT,
                     font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=17, pady=(13, 8))
        self.runtime_label = ctk.CTkLabel(
            facts,
            text=f"Python {platform.python_version()}    ·    {platform.architecture()[0]}    ·    "
                 f"Boot time {datetime.fromtimestamp(psutil.boot_time()):%Y-%m-%d %H:%M}",
            text_color=MUTED, font=ctk.CTkFont(size=10), justify="left", anchor="w",
        )
        self.runtime_label.pack(fill="x", padx=17, pady=(0, 13))

        # Detail report toolbar and output
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", pady=(0, 7))
        ctk.CTkLabel(toolbar, text="DETAILED SYSTEM REPORT", text_color=TEXT,
                     font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        ctk.CTkButton(toolbar, text="↻  Refresh profile", width=135, height=31,
                      fg_color="#24446b", hover_color="#315985",
                      command=self.refresh).pack(side="right")
        self.output = output_box(self, 11)
        self.output.pack(fill="both", expand=True)
        self.refresh()

    def refresh(self):
        """Refresh local metrics and request the detailed Bash report."""
        try:
            cpu_count = psutil.cpu_count(logical=True) or 0
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage("/")
            self.metric_values["LOGICAL CPUs"].configure(text=str(cpu_count))
            self.metric_values["MEMORY USAGE"].configure(text=f"{memory.percent:.0f}%")
            self.metric_values["ROOT DISK"].configure(text=f"{disk.percent:.0f}%")
            self.profile_status.configure(text=f"●  UPDATED {datetime.now():%H:%M:%S}", text_color=ACCENT)

            result = run_script("system_information.sh")
            report = result.stdout.strip() or result.stderr.strip() or "No system information returned."
            if result.returncode:
                report += f"\n\nScript exit code: {result.returncode}"
            header = (
                f"NEXUS  /  SYSTEM INFORMATION\n"
                f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}\n"
                f"{'─' * 66}\n"
            )
            show_output(self.output, header + report)
        except Exception as exc:
            self.profile_status.configure(text="●  REFRESH FAILED", text_color=ORANGE)
            show_output(self.output, f"Unable to refresh system information.\n\n{exc}")

    def on_show(self):
        pass
