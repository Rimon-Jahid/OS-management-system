import customtkinter as ctk
import psutil
import platform
import socket
import subprocess
import shutil
import os
import time
import threading


class SystemInformationPage(ctk.CTkFrame):

    BG = "#0B1220"
    CARD = "#111C2E"
    BLUE = "#3B82F6"
    GREEN = "#22C55E"
    ORANGE = "#F59E0B"
    TEXT = "#F1F5F9"
    MUTED = "#94A3B8"

    def __init__(self, parent, controller=None, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)

        self.controller = controller
        self.loading = False
        self.alive = True

        psutil.cpu_percent(interval=None)
        self.build_ui()
        self.refresh_info()

    # ---------------- UI ----------------

    def build_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=22, pady=15)

        ctk.CTkLabel(
            header, text="SYSTEM INFORMATION",
            font=("Arial", 24, "bold"),
            text_color=self.TEXT
        ).pack(side="left")

        self.refresh_btn = ctk.CTkButton(
            header, text="↻ Refresh",
            width=110, command=self.refresh_info
        )
        self.refresh_btn.pack(side="right")

        self.status = ctk.CTkLabel(
            self, text="Initializing...",
            text_color=self.MUTED, font=("Arial", 11)
        )
        self.status.pack(anchor="w", padx=25)

        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent"
        )
        self.scroll.pack(fill="both", expand=True, padx=18, pady=10)

        self.overview = self.section(
            "System Overview", "Live system summary"
        )

        self.metrics = {}
        grid = ctk.CTkFrame(self.overview, fg_color="transparent")
        grid.pack(fill="x", padx=10, pady=10)

        for i in range(4):
            grid.grid_columnconfigure(i, weight=1)

        for i, (name, color) in enumerate([
            ("CPU", self.BLUE),
            ("RAM", self.GREEN),
            ("DISK", self.ORANGE),
            ("UPTIME", "#A78BFA")
        ]):
            card = ctk.CTkFrame(grid, fg_color="#172438")
            card.grid(row=0, column=i, padx=4, sticky="ew")

            ctk.CTkLabel(
                card, text=name, text_color=self.MUTED
            ).pack(padx=10, pady=(8, 2))

            label = ctk.CTkLabel(
                card, text="--",
                font=("Arial", 19, "bold"),
                text_color=color
            )
            label.pack(padx=10, pady=(2, 8))
            self.metrics[name] = label

        self.rows = {}

        for title, keys in [
            ("Processor Information", [
                "Processor", "Physical Cores",
                "Logical Cores", "Frequency", "CPU Usage"
            ]),
            ("Memory Management", [
                "Total RAM", "Used RAM", "Available RAM",
                "Total Swap", "Used Swap", "RAM Usage"
            ]),
            ("Operating System", [
                "OS Name", "OS Version", "Architecture",
                "Hostname", "IP Address", "Boot Time",
                "Python Version"
            ]),
            ("Hardware Information", [
                "Motherboard", "GPU", "Machine Type"
            ])
        ]:
            section = self.section(title, "System specifications")
            self.rows.update({
                key: self.add_row(section, key) for key in keys
            })

        self.storage = self.section(
            "Disk & Storage", "Available disk partitions"
        )
        self.storage_content = ctk.CTkFrame(
            self.storage, fg_color="transparent"
        )
        self.storage_content.pack(fill="x", padx=12, pady=8)

        self.bars = {}
        for name, color in [
            ("CPU", self.BLUE),
            ("RAM", self.GREEN),
            ("SWAP", self.ORANGE)
        ]:
            section = (
                self.rows["CPU Usage"].master
                if name == "CPU" else
                self.rows["RAM Usage"].master
            )

            if name == "CPU":
                parent = section
            elif name == "RAM":
                parent = section
            else:
                parent = section

            bar = ctk.CTkProgressBar(
                parent, height=8, progress_color=color
            )
            bar.pack(fill="x", padx=18, pady=(0, 8))
            bar.set(0)
            self.bars[name] = bar

    def section(self, title, subtitle):

        frame = ctk.CTkFrame(
            self.scroll, fg_color=self.CARD,
            corner_radius=12, border_width=1,
            border_color="#263449"
        )
        frame.pack(fill="x", padx=5, pady=8)

        ctk.CTkLabel(
            frame, text=title,
            font=("Arial", 16, "bold"),
            text_color=self.TEXT
        ).pack(anchor="w", padx=15, pady=(12, 2))

        ctk.CTkLabel(
            frame, text=subtitle,
            font=("Arial", 11),
            text_color=self.MUTED
        ).pack(anchor="w", padx=15, pady=(0, 8))

        return frame

    def add_row(self, parent, title):

        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=15, pady=3)

        ctk.CTkLabel(
            row, text=title,
            width=165, anchor="w",
            font=("Arial", 12, "bold"),
            text_color=self.MUTED
        ).pack(side="left")

        value = ctk.CTkLabel(
            row, text="Loading...",
            anchor="w", justify="left",
            wraplength=550,
            text_color=self.TEXT
        )
        value.pack(side="left", fill="x", expand=True, padx=8)

        return value

  

    @staticmethod
    def size(value):
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024:
                return f"{value:.1f} {unit}"
            value /= 1024
        return f"{value:.1f} PB"

    def bash_info(self):

        root = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
        script = os.path.join(
            root, "scripts", "system_information.sh"
        )

        if not os.path.isfile(script) or not shutil.which("bash"):
            return {}

        try:
            output = subprocess.check_output(
                ["bash", script],
                text=True, stderr=subprocess.DEVNULL,
                timeout=3
            )
            return dict(
                line.split("=", 1)
                for line in output.splitlines() if "=" in line
            )
        except (OSError, subprocess.SubprocessError):
            return {}

    def collect_data(self):

        sh = self.bash_info()
        ram = psutil.virtual_memory()
        swap = psutil.swap_memory()
        freq = psutil.cpu_freq()

        try:
            ip = socket.gethostbyname(socket.gethostname())
        except OSError:
            ip = "Unavailable"

        partitions = []
        for p in psutil.disk_partitions():
            try:
                d = psutil.disk_usage(p.mountpoint)
                partitions.append({
                    "name": f"{p.device} ({p.mountpoint})",
                    "total": self.size(d.total),
                    "used": self.size(d.used),
                    "free": self.size(d.free),
                    "percent": d.percent
                })
            except (OSError, PermissionError):
                continue

        cpu = psutil.cpu_percent(interval=None)

        return {
            "cpu": {
                "Processor": sh.get(
                    "CPU_MODEL", platform.processor() or "Unknown"
                ),
                "Physical Cores": psutil.cpu_count(logical=False),
                "Logical Cores": psutil.cpu_count(),
                "Frequency": (
                    f"{freq.current:.0f} MHz" if freq else "N/A"
                ),
                "CPU Usage": f"{cpu:.1f}%"
            },
            "ram": {
                "Total RAM": self.size(ram.total),
                "Used RAM": self.size(ram.used),
                "Available RAM": self.size(ram.available),
                "Total Swap": self.size(swap.total),
                "Used Swap": self.size(swap.used),
                "RAM Usage": f"{ram.percent:.1f}%"
            },
            "os": {
                "OS Name": sh.get("OS_NAME", platform.system()),
                "OS Version": platform.version(),
                "Architecture": platform.architecture()[0],
                "Hostname": sh.get("HOST_NAME", socket.gethostname()),
                "IP Address": sh.get("IP_ADDRESS", ip),
                "Boot Time": time.strftime(
                    "%Y-%m-%d %H:%M:%S",
                    time.localtime(psutil.boot_time())
                ),
                "Python Version": platform.python_version()
            },
            "hardware": {
                "Motherboard": sh.get("MOTHERBOARD", "Unavailable"),
                "GPU": sh.get("GPU", "Unavailable"),
                "Machine Type": platform.machine()
            },
            "partitions": partitions,
            "cpu_percent": cpu,
            "ram_percent": ram.percent,
            "swap_percent": swap.percent
        }

  

    def refresh_info(self):

        if self.loading:
            return

        self.loading = True
        self.refresh_btn.configure(
            state="disabled", text="Loading..."
        )

        def worker():
            try:
                data = self.collect_data()
                self.after(
                    0, lambda d=data: self.display_data(d)
                    if self.alive else None
                )
            except Exception as e:
                self.after(
                    0, lambda error=str(e): self.status.configure(
                        text=f"Error: {error}"
                    ) if self.alive else None
                )
            finally:
                if self.alive:
                    self.after(0, self.finish_refresh)

        threading.Thread(target=worker, daemon=True).start()

    def display_data(self, data):

        cpu = data["cpu_percent"]
        ram = data["ram_percent"]
        swap = data["swap_percent"]
        partitions = data["partitions"]

        disk = (
            sum(p["percent"] for p in partitions) / len(partitions)
            if partitions else 0
        )

        uptime = int((time.time() - psutil.boot_time()) / 3600)

        for key, value in {
            "CPU": f"{cpu:.1f}%",
            "RAM": f"{ram:.1f}%",
            "DISK": f"{disk:.1f}%",
            "UPTIME": f"{uptime // 24}d {uptime % 24}h"
        }.items():
            self.metrics[key].configure(text=value)

        for group in ("cpu", "ram", "os", "hardware"):
            for key, value in data[group].items():
                self.rows[key].configure(text=str(value))

        for key, value in [
            ("CPU", cpu), ("RAM", ram), ("SWAP", swap)
        ]:
            self.bars[key].set(value / 100)

        for widget in self.storage_content.winfo_children():
            widget.destroy()

        for p in partitions:
            card = ctk.CTkFrame(
                self.storage_content,
                fg_color="#172438", corner_radius=8
            )
            card.pack(fill="x", pady=4)

            ctk.CTkLabel(
                card, text=p["name"],
                font=("Arial", 12, "bold"),
                text_color=self.TEXT
            ).pack(anchor="w", padx=10, pady=(8, 2))

            ctk.CTkLabel(
                card,
                text=f"Total: {p['total']} | Used: {p['used']} | Free: {p['free']}",
                text_color=self.MUTED
            ).pack(anchor="w", padx=10)

            bar = ctk.CTkProgressBar(card, height=7)
            bar.pack(fill="x", padx=10, pady=8)
            bar.set(p["percent"] / 100)

        self.status.configure(
            text=f"Last updated: {time.strftime('%H:%M:%S')}"
        )

    def finish_refresh(self):

        self.loading = False
        self.refresh_btn.configure(
            state="normal", text="↻ Refresh"
        )

    def destroy(self):
        self.alive = False
        super().destroy()
