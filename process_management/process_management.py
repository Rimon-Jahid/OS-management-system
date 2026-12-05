
import subprocess
import csv
import io
from pathlib import Path

import customtkinter as ctk


SCRIPT_PATH = Path(__file__).parent / "process_management.sh"


def get_processes():

    try:
        result = subprocess.run(
            ["bash", str(SCRIPT_PATH)],
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        )

        reader = csv.DictReader(
            io.StringIO(result.stdout),
            delimiter="\t"
        )

        processes = []

        for row in reader:

            if not row.get("PID"):
                continue

            processes.append({
                "pid": row["PID"].strip(),
                "name": row["NAME"].strip(),
                "user": row["USER"].strip(),
                "cpu": row["CPU"].strip(),
                "memory": row["MEMORY"].strip(),
                "status": row["STATUS"].strip()
            })

        return processes

    except subprocess.TimeoutExpired:
        print("Error: Process script took too long.")
        return []

    except subprocess.CalledProcessError as error:
        print("Bash script error:", error.stderr)
        return []

    except Exception as error:
        print("Error:", error)
        return []

class ProcessManagementFrame(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.processes = []
        self.selected_process = None
        self.current_sort = "Sort by CPU"

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Title
        self.title = ctk.CTkLabel(
            self,
            text="Process Management",
            font=("Arial", 26, "bold")
        )
        self.title.grid(
            row=0, column=0,
            padx=20, pady=15, sticky="w"
        )

        # Process counter
        self.counter = ctk.CTkLabel(
            self,
            text="Total Processes: 0",
            font=("Arial", 15)
        )
        self.counter.grid(
            row=1, column=0,
            padx=20, pady=5, sticky="w"
        )

        # Control frame
        self.control_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.control_frame.grid(
            row=2, column=0,
            padx=20, pady=10, sticky="ew"
        )

        self.control_frame.grid_columnconfigure(0, weight=1)

        # Search
        self.search_entry = ctk.CTkEntry(
            self.control_frame,
            placeholder_text="Search by PID or process name..."
        )
        self.search_entry.grid(
            row=0, column=0,
            padx=(0, 10), sticky="ew"
        )

        self.search_entry.bind(
            "<KeyRelease>",
            self.search_process
        )

        # Refresh button
        self.refresh_button = ctk.CTkButton(
            self.control_frame,
            text="Refresh",
            width=100,
            command=self.refresh_processes
        )
        self.refresh_button.grid(
            row=0, column=1, padx=5
        )

        # Sorting dropdown
        self.sort_option = ctk.CTkOptionMenu(
            self.control_frame,
            values=[
                "Sort by CPU",
                "Sort by Memory",
                "Sort by PID"
            ],
            command=self.sort_processes
        )
        self.sort_option.grid(
            row=0, column=2, padx=5
        )

        self.sort_option.set("Sort by CPU")

        # Process table
        self.table_frame = ctk.CTkScrollableFrame(
            self,
            label_text="Running Processes"
        )
        self.table_frame.grid(
            row=3, column=0,
            padx=20, pady=10,
            sticky="nsew"
        )

        self.table_frame.grid_columnconfigure(
            (0, 1, 2, 3, 4, 5),
            weight=1
        )

        # Process details
        self.details_label = ctk.CTkLabel(
            self,
            text="Select a process to view its details.",
            font=("Arial", 13),
            wraplength=900
        )
        self.details_label.grid(
            row=4, column=0,
            padx=20, pady=15,
            sticky="w"
        )

        # Initial process loading
        self.refresh_processes()

        # Automatic refresh
        self.after(5000, self.auto_refresh)

    # Refresh process information
    def refresh_processes(self):

        self.processes = get_processes()

        self.counter.configure(
            text=f"Total Processes: {len(self.processes)}"
        )

        self.search_process()

    # Display process list
    def display_processes(self, processes):

        for widget in self.table_frame.winfo_children():
            widget.destroy()

        headings = [
            "PID", "NAME", "USER",
            "CPU %", "MEMORY %", "STATUS"
        ]

        for column, heading in enumerate(headings):

            label = ctk.CTkLabel(
                self.table_frame,
                text=heading,
                font=("Arial", 12, "bold")
            )

            label.grid(
                row=0, column=column,
                padx=8, pady=10, sticky="w"
            )

        for row_number, process in enumerate(processes, start=1):

            values = [
                process["pid"],
                process["name"],
                process["user"],
                process["cpu"],
                process["memory"],
                process["status"]
            ]

            for column, value in enumerate(values):

                label = ctk.CTkLabel(
                    self.table_frame,
                    text=str(value),
                    font=("Arial", 11)
                )

                label.grid(
                    row=row_number, column=column,
                    padx=8, pady=6, sticky="w"
                )

                label.bind(
                    "<Button-1>",
                    lambda event, p=process: self.show_details(p)
                )

    # Search process by PID or name
    def search_process(self, event=None):

        search_text = self.search_entry.get().lower().strip()

        filtered_processes = [
            process for process in self.processes
            if search_text in process["pid"].lower()
            or search_text in process["name"].lower()
        ]

        sorted_processes = self.apply_sorting(filtered_processes)

        self.display_processes(sorted_processes)

    # Show selected process details
    def show_details(self, process):

        self.selected_process = process

        details = (
            f"PID: {process['pid']} | "
            f"Name: {process['name']} | "
            f"User: {process['user']} | "
            f"CPU: {process['cpu']}% | "
            f"Memory: {process['memory']}% | "
            f"Status: {process['status']}"
        )

        self.details_label.configure(text=details)

    # Apply selected sorting
    def apply_sorting(self, processes):

        if self.current_sort == "Sort by CPU":

            return sorted(
                processes,
                key=lambda p: float(p["cpu"]),
                reverse=True
            )

        elif self.current_sort == "Sort by Memory":

            return sorted(
                processes,
                key=lambda p: float(p["memory"]),
                reverse=True
            )

        elif self.current_sort == "Sort by PID":

            return sorted(
                processes,
                key=lambda p: int(p["pid"])
            )

        return processes

    # Sort processes
    def sort_processes(self, choice):

        self.current_sort = choice
        self.search_process()

    # Automatic refresh every 5 seconds
    def auto_refresh(self):

        self.refresh_processes()
        self.after(5000, self.auto_refresh)
