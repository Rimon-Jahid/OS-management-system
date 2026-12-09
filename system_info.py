import customtkinter as ctk
import psutil
import platform
import subprocess
import os


class SystemInfoFrame(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)

        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(15, 5))

        self.title_label = ctk.CTkLabel(
            header_frame,
            text="System Information",
            font=("Arial", 22, "bold")
        )
        self.title_label.pack(side="left")

        self.refresh_btn = ctk.CTkButton(
            header_frame,
            text="Refresh",
            width=90,
            command=self.refresh_info
        )
        self.refresh_btn.pack(side="right")

        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.display_system_info()

    def get_size(self, bytes_val):
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if bytes_val < 1024:
                return f"{bytes_val:.2f} {unit}"
            bytes_val /= 1024
        return f"{bytes_val:.2f} PB"

    def run_bash_script(self):
        sh_data = {}
        script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "system_info.sh")
        try:
            output = subprocess.check_output(["bash", script_path], text=True)
            for line in output.strip().split("\n"):
                if "=" in line:
                    key, value = line.split("=", 1)
                    sh_data[key.strip()] = value.strip()
        except Exception as e:
            sh_data["ERROR"] = str(e)
        return sh_data

    def get_all_info(self):
        sh = self.run_bash_script()
        svmem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        cpufreq = psutil.cpu_freq()

        os_details = {
            "OS Name (from .sh)": sh.get("OS_NAME", platform.system()),
            "Architecture (from .sh)": sh.get("ARCHITECTURE", platform.machine()),
            "Host Name (from .sh)": sh.get("HOST_NAME", platform.node()),
            "IP Address (from .sh)": sh.get("IP_ADDRESS", "127.0.0.1"),
            "Boot Time (from .sh)": sh.get("BOOT_TIME", "N/A")
        }

        cpu_details = {
            "Processor Model (from .sh)": sh.get("CPU_MODEL", "Unknown"),
            "Total Cores (from .sh)": sh.get("CPU_CORES", "N/A"),
            "Physical Cores (psutil)": psutil.cpu_count(logical=False) or "N/A",
            "Current Frequency (psutil)": f"{cpufreq.current:.2f} MHz" if cpufreq else "N/A",
            "Live CPU Usage (psutil)": f"{psutil.cpu_percent(interval=0.2)}%"
        }

        ram_details = {
            "Total RAM (psutil)": self.get_size(svmem.total),
            "Available RAM (psutil)": self.get_size(svmem.available),
            "Used RAM (psutil)": f"{self.get_size(svmem.used)} ({svmem.percent}%)",
            "Swap Total (psutil)": self.get_size(swap.total),
            "Swap Used (psutil)": f"{self.get_size(swap.used)} ({swap.percent}%)"
        }

        disk_usage = psutil.disk_usage("/")
        disk_details = {
            "Root Disk via Bash (.sh)": sh.get("ROOT_DISK", "N/A"),
            "Root Disk via psutil": f"Total: {self.get_size(disk_usage.total)} | Free: {self.get_size(disk_usage.free)}"
        }

        hardware_details = {
            "System / Board (from .sh)": sh.get("MOTHERBOARD", "N/A"),
            "Graphics / GPU (from .sh)": sh.get("GPU", "N/A"),
            "Python Version (platform)": platform.python_version()
        }

        return {
            "Operating System Details": os_details,
            "Processor Information": cpu_details,
            "Installed RAM Details": ram_details,
            "Disk & Storage Information": disk_details,
            "Basic Hardware Specifications": hardware_details
        }

    def display_system_info(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        data = self.get_all_info()

        for category, details in data.items():
            card = ctk.CTkFrame(self.scroll_frame, corner_radius=10)
            card.pack(fill="x", pady=8, padx=5)

            ctk.CTkLabel(
                card,
                text=category,
                font=("Arial", 16, "bold"),
                text_color="#3B8ED0"
            ).pack(anchor="w", padx=15, pady=(10, 5))

            for key, value in details.items():
                row = ctk.CTkFrame(card, fg_color="transparent")
                row.pack(fill="x", padx=15, pady=3)

                ctk.CTkLabel(
                    row,
                    text=f"{key}:",
                    font=("Arial", 13, "bold"),
                    width=210,
                    anchor="w"
                ).pack(side="left")

                ctk.CTkLabel(
                    row,
                    text=str(value),
                    font=("Arial", 13),
                    anchor="w",
                    wraplength=430,
                    justify="left"
                ).pack(side="left", padx=10)

            ctk.CTkLabel(card, text="", height=4).pack()

    def refresh_info(self):
        self.display_system_info()


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.geometry("780x600")
    app.title("Module 5: System Information (Bash + psutil)")

    frame = SystemInfoFrame(app)
    frame.pack(fill="both", expand=True)

    app.mainloop()

