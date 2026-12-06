import customtkinter as ctk
import platform
import psutil
import socket
import subprocess
from datetime import datetime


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

    def get_size(self, bytes_val, suffix="B"):
        factor = 1024
        for unit in ["", "K", "M", "G", "T", "P"]:
            if bytes_val < factor:
                return f"{bytes_val:.2f} {unit}{suffix}"
            bytes_val /= factor
        return f"{bytes_val:.2f} P{suffix}"

    def get_cpu_model(self):
        try:
            if platform.system() == "Linux":
                with open("/proc/cpuinfo", "r") as f:
                    for line in f:
                        if "model name" in line:
                            return line.split(":")[1].strip()
            elif platform.system() == "Windows":
                output = subprocess.check_output(
                    "wmic cpu get name", shell=True
                ).decode().split("\n")
                if len(output) > 1 and output[1].strip():
                    return output[1].strip()
        except Exception:
            pass
        return platform.processor() or "Unknown Processor"

    def get_gpu_and_board_info(self):
        gpu_info = "N/A"
        board_info = "N/A"
        try:
            if platform.system() == "Linux":
                lspci = subprocess.check_output("lspci | grep -iE 'vga|3d|display'", shell=True).decode().strip()
                if lspci:
                    gpu_info = lspci.split(":")[-1].strip()
                with open("/sys/devices/virtual/dmi/id/product_name", "r") as f:
                    board_info = f.read().strip()
            elif platform.system() == "Windows":
                gpu_out = subprocess.check_output(
                    "wmic path win32_VideoController get name", shell=True
                ).decode().split("\n")
                if len(gpu_out) > 1 and gpu_out[1].strip():
                    gpu_info = gpu_out[1].strip()

                board_out = subprocess.check_output(
                    "wmic baseboard get product", shell=True
                ).decode().split("\n")
                if len(board_out) > 1 and board_out[1].strip():
                    board_info = board_out[1].strip()
        except Exception:
            pass
        return gpu_info, board_info

    def get_ip_address(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    def get_all_info(self):
        uname = platform.uname()
        svmem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        cpufreq = psutil.cpu_freq()
        boot_time = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")
        gpu_info, board_info = self.get_gpu_and_board_info()

        os_details = {
            "OS Name": f"{uname.system} {uname.release}",
            "OS Version": uname.version[:45] + "..." if len(uname.version) > 45 else uname.version,
            "Architecture": uname.machine,
            "Host Name": uname.node,
            "IP Address": self.get_ip_address(),
            "Boot Time": boot_time
        }

        cpu_details = {
            "Processor Model": self.get_cpu_model(),
            "Physical Cores": psutil.cpu_count(logical=False) or "N/A",
            "Logical Threads": psutil.cpu_count(logical=True) or "N/A",
            "Current Frequency": f"{cpufreq.current:.2f} MHz" if cpufreq else "N/A",
            "Max Frequency": f"{cpufreq.max:.2f} MHz" if (cpufreq and cpufreq.max) else "N/A",
            "CPU Usage": f"{psutil.cpu_percent(interval=0.2)}%"
        }

        ram_details = {
            "Total RAM": self.get_size(svmem.total),
            "Available RAM": self.get_size(svmem.available),
            "Used RAM": f"{self.get_size(svmem.used)} ({svmem.percent}%)",
            "Swap Memory Total": self.get_size(swap.total),
            "Swap Memory Used": f"{self.get_size(swap.used)} ({swap.percent}%)"
        }

        disk_details = {}
        for partition in psutil.disk_partitions():
            if "loop" in partition.device or "/snap" in partition.mountpoint:
                continue
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                label = f"Drive ({partition.mountpoint})"
                disk_details[label] = (
                    f"Total: {self.get_size(usage.total)} | "
                    f"Used: {self.get_size(usage.used)} ({usage.percent}%) | "
                    f"Free: {self.get_size(usage.free)} [{partition.fstype}]"
                )
            except PermissionError:
                continue

        hardware_details = {
            "System / Motherboard": board_info,
            "Graphics (GPU)": gpu_info,
            "Python Version": platform.python_version()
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

            cat_label = ctk.CTkLabel(
                card,
                text=category,
                font=("Arial", 16, "bold"),
                text_color="#3B8ED0"
            )
            cat_label.pack(anchor="w", padx=15, pady=(10, 5))

            for key, value in details.items():
                row = ctk.CTkFrame(card, fg_color="transparent")
                row.pack(fill="x", padx=15, pady=3)

                ctk.CTkLabel(
                    row,
                    text=f"{key}:",
                    font=("Arial", 13, "bold"),
                    width=180,
                    anchor="w"
                ).pack(side="left")

                ctk.CTkLabel(
                    row,
                    text=str(value),
                    font=("Arial", 13),
                    anchor="w",
                    wraplength=450,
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
    app.title("Module 5: System Information")

    frame = SystemInfoFrame(app)
    frame.pack(fill="both", expand=True)

    app.mainloop()
