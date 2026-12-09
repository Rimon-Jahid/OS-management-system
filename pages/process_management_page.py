import heapq
import customtkinter as ctk
import psutil


# =========================================================
# PROJECT THEME — kept consistent with the original module
# =========================================================

BG = "#080f1d"
PANEL = "#101d30"
ROW_ALT = "#14243a"
BORDER = "#263951"

TEXT = "#e8f0fb"
MUTED = "#91a3bb"

ACCENT = "#55dfce"
ACCENT_HOVER = "#35c7b8"

BLUE = "#24446b"
BLUE_HOVER = "#315b88"

PURPLE = "#c39aff"
ORANGE = "#ffbf70"
RED = "#ff7185"

SELECTED = "#174653"

MAX_PROCESSES = 20
REFRESH_INTERVAL = 5000


# =========================================================
# PROCESS DATA
# =========================================================

def numeric_value(value):
    """Convert a displayed value safely into a number."""
    try:
        return float(str(value).replace("%", "").strip())
    except (ValueError, TypeError):
        return 0.0


def get_processes():
    """
    Return the 20 most recently started running processes.

    psutil reads process information directly. This avoids starting
    a Bash subprocess and parsing a potentially very large CSV output.
    """
    latest_processes = []
    total_running = 0

    attributes = [
        "pid", "name", "username", "status",
        "cpu_percent", "memory_percent", "create_time"
    ]

    for process in psutil.process_iter(attrs=attributes, ad_value="Unknown"):
        info = process.info

        if info.get("status") != psutil.STATUS_RUNNING:
            continue

        total_running += 1

        try:
            started = float(info.get("create_time", 0))
        except (TypeError, ValueError):
            started = 0.0

        item = {
            "pid": str(info.get("pid", "")),
            "name": str(info.get("name") or "Unknown"),
            "user": str(info.get("username") or "Unknown"),
            "cpu": f"{numeric_value(info.get('cpu_percent', 0)):.1f}",
            "memory": f"{numeric_value(info.get('memory_percent', 0)):.1f}",
            "status": "Running",
            "_started": started,
        }

        # Keep only the newest 20 instead of storing every process.
        if len(latest_processes) < MAX_PROCESSES:
            heapq.heappush(
                latest_processes,
                (started, int(item["pid"]), item)
            )
        elif started > latest_processes[0][0]:
            heapq.heapreplace(
                latest_processes,
                (started, int(item["pid"]), item)
            )

    processes = [
        item for _, _, item in
        sorted(latest_processes, key=lambda entry: entry[0], reverse=True)
    ]

    for process in processes:
        process.pop("_started", None)

    return processes, total_running


# =========================================================
# PROCESS MANAGEMENT PAGE
# =========================================================

class ProcessManagementFrame(ctk.CTkFrame):

    def __init__(self, parent, controller=None):
        self.controller = controller

        super().__init__(
            parent,
            fg_color=BG,
            corner_radius=0
        )

        self.processes = []
        self.total_running = 0
        self.selected_process = None
        self.current_sort = "Sort by CPU"
        self.refresh_job = None
        self.row_labels = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self.create_header()
        self.create_toolbar()
        self.create_process_table()
        self.create_details_panel()

        self.refresh_processes()
        self.schedule_refresh()

    # =====================================================
    # HEADER
    # =====================================================

    def create_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(
            row=0, column=0,
            padx=22, pady=(20, 8),
            sticky="ew"
        )

        ctk.CTkLabel(
            header,
            text="Process Management",
            font=("Arial", 26, "bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Monitor, search and organize running system processes",
            font=("Arial", 12),
            text_color=MUTED
        ).pack(anchor="w", pady=(4, 0))

        stats = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        stats.grid(
            row=1, column=0,
            padx=22, pady=10,
            sticky="ew"
        )
        stats.grid_columnconfigure((0, 1, 2), weight=1)

        self.counter = self.create_stat(
            stats, "TOTAL PROCESSES", "0", 0, ACCENT
        )
        self.cpu_counter = self.create_stat(
            stats, "HIGHEST CPU", "0%", 1, ORANGE
        )
        self.memory_counter = self.create_stat(
            stats, "HIGHEST MEMORY", "0%", 2, PURPLE
        )

    def create_stat(self, parent, title, value, column, color):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(
            row=0, column=column,
            padx=15, pady=12,
            sticky="ew"
        )

        ctk.CTkLabel(
            frame,
            text=title,
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w")

        label = ctk.CTkLabel(
            frame,
            text=value,
            font=("Arial", 22, "bold"),
            text_color=color
        )
        label.pack(anchor="w", pady=(3, 0))
        return label

    # =====================================================
    # TOOLBAR
    # =====================================================

    def create_toolbar(self):
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(
            row=2, column=0,
            padx=22, pady=(8, 5),
            sticky="ew"
        )
        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            height=38,
            placeholder_text="Search by PID, process name or user...",
            fg_color=PANEL,
            border_color=BORDER,
            text_color=TEXT,
            placeholder_text_color=MUTED,
            corner_radius=8
        )
        self.search_entry.grid(
            row=0, column=0,
            padx=(0, 10),
            sticky="ew"
        )
        self.search_entry.bind("<KeyRelease>", self.search_process)

        self.refresh_button = ctk.CTkButton(
            toolbar,
            text="Refresh",
            width=95,
            height=38,
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            text_color=TEXT,
            command=self.refresh_processes
        )
        self.refresh_button.grid(row=0, column=1, padx=5)

        self.sort_option = ctk.CTkOptionMenu(
            toolbar,
            values=["Sort by CPU", "Sort by Memory", "Sort by PID"],
            width=145,
            height=38,
            fg_color=PANEL,
            button_color=BLUE,
            button_hover_color=BLUE_HOVER,
            dropdown_fg_color=PANEL,
            dropdown_hover_color=SELECTED,
            text_color=TEXT,
            command=self.sort_processes
        )
        self.sort_option.grid(row=0, column=2, padx=5)
        self.sort_option.set("Sort by CPU")

    # =====================================================
    # PROCESS TABLE
    # =====================================================

    def create_process_table(self):
        self.table_frame = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        self.table_frame.grid(
            row=3, column=0,
            padx=22, pady=10,
            sticky="nsew"
        )
        self.table_frame.grid_columnconfigure(0, weight=1)
        self.table_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self.table_frame,
            text="Running Processes",
            font=("Arial", 15, "bold"),
            text_color=TEXT
        ).grid(
            row=0, column=0,
            padx=15, pady=12,
            sticky="w"
        )

        self.process_list = ctk.CTkScrollableFrame(
            self.table_frame,
            fg_color=PANEL,
            corner_radius=8
        )
        self.process_list.grid(
            row=1, column=0,
            padx=10, pady=(0, 10),
            sticky="nsew"
        )

        widths = [0, 4, 2, 1, 1, 1]
        for column, weight in enumerate(widths):
            self.process_list.grid_columnconfigure(
                column,
                weight=weight,
                minsize=65 if column == 0 else 0
            )

        headings = [
            "PID", "PROCESS NAME", "USER",
            "CPU %", "MEMORY %", "STATUS"
        ]

        for column, heading in enumerate(headings):
            ctk.CTkLabel(
                self.process_list,
                text=heading,
                font=("Arial", 10, "bold"),
                text_color=ACCENT,
                anchor="w"
            ).grid(
                row=0, column=column,
                padx=8, pady=10,
                sticky="ew"
            )

        # Create exactly 20 rows once. Refreshes update existing labels
        # instead of destroying and recreating up to 120 widgets.
        for row_number in range(MAX_PROCESSES):
            background = ROW_ALT if row_number % 2 == 1 else PANEL
            labels = []

            for column in range(6):
                color = (
                    ORANGE if column == 3 else
                    PURPLE if column == 4 else
                    ACCENT if column == 5 else
                    TEXT
                )

                label = ctk.CTkLabel(
                    self.process_list,
                    text="",
                    font=("Arial", 11),
                    text_color=color,
                    fg_color=background,
                    anchor="w",
                    corner_radius=4
                )
                label.grid(
                    row=row_number + 1,
                    column=column,
                    padx=3, pady=3,
                    sticky="ew"
                )
                label.bind(
                    "<Button-1>",
                    lambda event, index=row_number: self.select_row(index)
                )
                label.bind(
                    "<Enter>",
                    lambda event, index=row_number: self.highlight_row(index, True)
                )
                label.bind(
                    "<Leave>",
                    lambda event, index=row_number: self.highlight_row(index, False)
                )
                labels.append(label)

            self.row_labels.append(labels)

    def highlight_row(self, index, hovered):
        if index >= len(self.visible_processes):
            return

        background = SELECTED if hovered else (
            ROW_ALT if index % 2 == 1 else PANEL
        )
        for label in self.row_labels[index]:
            label.configure(fg_color=background)

    def select_row(self, index):
        if index < len(self.visible_processes):
            self.show_details(self.visible_processes[index])

    def display_processes(self, processes):
        self.visible_processes = processes

        for index, labels in enumerate(self.row_labels):
            if index < len(processes):
                process = processes[index]
                values = [
                    process["pid"], process["name"], process["user"],
                    process["cpu"], process["memory"], process["status"]
                ]
                background = ROW_ALT if index % 2 == 1 else PANEL

                for label, value in zip(labels, values):
                    label.configure(text=str(value), fg_color=background)
            else:
                for label in labels:
                    label.configure(text="", fg_color=PANEL)

    # =====================================================
    # DETAILS PANEL
    # =====================================================

    def create_details_panel(self):
        self.details_frame = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        self.details_frame.grid(
            row=4, column=0,
            padx=22, pady=(5, 18),
            sticky="ew"
        )
        self.details_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.details_frame,
            text="Selected Process Details",
            font=("Arial", 14, "bold"),
            text_color=ACCENT
        ).grid(
            row=0, column=0,
            padx=15, pady=(12, 5),
            sticky="w"
        )

        self.details_label = ctk.CTkLabel(
            self.details_frame,
            text="Select a process from the table to view its details.",
            font=("Arial", 12),
            text_color=MUTED,
            justify="left",
            anchor="w",
            wraplength=1000
        )
        self.details_label.grid(
            row=1, column=0,
            padx=15, pady=(5, 14),
            sticky="ew"
        )

    def show_details(self, process):
        self.selected_process = process

        details = (
            f"PID: {process['pid']}     |     "
            f"Name: {process['name']}     |     "
            f"User: {process['user']}\n"
            f"CPU Usage: {process['cpu']}%     |     "
            f"Memory Usage: {process['memory']}%     |     "
            f"Status: {process['status']}"
        )
        self.details_label.configure(text=details, text_color=TEXT)

    # =====================================================
    # SEARCH
    # =====================================================

    def search_process(self, event=None):
        search_text = self.search_entry.get().lower().strip()

        filtered = [
            process for process in self.processes
            if search_text in process["pid"].lower()
            or search_text in process["name"].lower()
            or search_text in process["user"].lower()
        ]

        self.display_processes(self.apply_sorting(filtered))

    # =====================================================
    # SORTING
    # =====================================================

    def apply_sorting(self, processes):
        if self.current_sort == "Sort by CPU":
            return sorted(
                processes,
                key=lambda process: numeric_value(process["cpu"]),
                reverse=True
            )

        if self.current_sort == "Sort by Memory":
            return sorted(
                processes,
                key=lambda process: numeric_value(process["memory"]),
                reverse=True
            )

        if self.current_sort == "Sort by PID":
            return sorted(
                processes,
                key=lambda process: numeric_value(process["pid"])
            )

        return processes

    def sort_processes(self, choice):
        self.current_sort = choice
        self.search_process()

    # =====================================================
    # REFRESH
    # =====================================================

    def refresh_processes(self):
        try:
            self.processes, self.total_running = get_processes()
        except (psutil.Error, OSError) as error:
            print("Process refresh error:", error)
            return

        self.counter.configure(text=str(self.total_running))

        highest_cpu = max(
            (numeric_value(p["cpu"]) for p in self.processes),
            default=0
        )
        highest_memory = max(
            (numeric_value(p["memory"]) for p in self.processes),
            default=0
        )

        self.cpu_counter.configure(text=f"{highest_cpu:.1f}%")
        self.memory_counter.configure(text=f"{highest_memory:.1f}%")

        if self.selected_process:
            selected_pid = self.selected_process["pid"]
            updated = next(
                (p for p in self.processes if p["pid"] == selected_pid),
                None
            )

            if updated:
                self.show_details(updated)
            else:
                self.selected_process = None
                self.details_label.configure(
                    text="Selected process is no longer in the latest 20 running processes.",
                    text_color=ORANGE
                )

        self.search_process()

    def schedule_refresh(self):
        self.refresh_job = self.after(
            REFRESH_INTERVAL,
            self.auto_refresh
        )

    def auto_refresh(self):
        self.refresh_job = None
        if not self.winfo_exists():
            return

        self.refresh_processes()
        self.schedule_refresh()

    # =====================================================
    # CLEANUP
    # =====================================================

    def destroy(self):
        if self.refresh_job is not None:
            try:
                self.after_cancel(self.refresh_job)
            except Exception:
                pass
            self.refresh_job = None

        super().destroy()


# =========================================================
# COMPATIBILITY ALIASES — keep main.py imports working
# =========================================================

ProcessManagementPage = ProcessManagementFrame
