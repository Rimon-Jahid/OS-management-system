"""Process inventory: inspect, filter and sort processes (no control actions here)."""
import psutil
import customtkinter as ctk
from pages.common import page_title, PANEL, BORDER, MUTED, ACCENT


class ProcessManagementPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        page_title(self, "Process Management", "Explore running processes, filter by name or PID, and compare resource usage.", "PROCESS WORKSPACE")
        toolbar = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=13, border_width=1, border_color=BORDER)
        toolbar.pack(fill="x", pady=(0, 12))
        self.search = ctk.CTkEntry(toolbar, placeholder_text="Search process name or PID…", width=300, height=38)
        self.search.pack(side="left", padx=13, pady=12)
        self.search.bind("<Return>", lambda _event: self.refresh())
        ctk.CTkButton(toolbar, text="Search", width=86, command=self.refresh).pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="↻ Refresh", width=100, fg_color="#17665f", hover_color="#1d8075", command=self.refresh).pack(side="left", padx=4)
        self.sort = ctk.CTkOptionMenu(toolbar, values=["CPU", "Memory", "Name", "PID"], width=125,
                                      command=lambda _value: self.refresh())
        self.sort.pack(side="right", padx=13)
        ctk.CTkLabel(toolbar, text="SORT BY", text_color=MUTED, font=ctk.CTkFont(size=10, weight="bold")).pack(side="right", padx=5)
        self.summary = ctk.CTkLabel(self, text="Loading process list…", text_color=ACCENT,
                                    font=ctk.CTkFont(size=11, weight="bold"))
        self.summary.pack(anchor="w", pady=(0, 8))
        self.table = ctk.CTkTextbox(self, fg_color="#0b1626", text_color="#dce8f8",
                                    border_color=BORDER, border_width=1, corner_radius=12,
                                    font=ctk.CTkFont(family="Menlo", size=11), wrap="none")
        self.table.pack(fill="both", expand=True)
        self.refresh()

    def refresh(self):
        keyword = self.search.get().strip().lower()
        rows = []
        for proc in psutil.process_iter(["pid", "ppid", "name", "username", "status", "memory_percent", "cpu_percent"]):
            try:
                info = proc.info
                name = str(info.get("name") or "")
                pid = str(info.get("pid") or "")
                if keyword and keyword not in name.lower() and keyword not in pid: continue
                rows.append(info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        key = self.sort.get()
        getters = {"CPU": lambda r: r.get("cpu_percent") or 0,
                   "Memory": lambda r: r.get("memory_percent") or 0,
                   "Name": lambda r: str(r.get("name") or "").lower(),
                   "PID": lambda r: r.get("pid") or 0}
        rows.sort(key=getters[key], reverse=key in ("CPU", "Memory", "PID"))
        self.table.configure(state="normal")
        self.table.delete("1.0", "end")
        header = f"{'PID':<9}{'PPID':<9}{'PROCESS NAME':<29}{'CPU %':>9}{'MEM %':>9}   STATUS\n"
        self.table.insert("end", header + "─" * 83 + "\n")
        for item in rows[:600]:
            self.table.insert("end", f"{item.get('pid', 0):<9}{item.get('ppid') or 0:<9}{str(item.get('name') or 'Unknown')[:27]:<29}"
                              f"{(item.get('cpu_percent') or 0):>8.1f}{(item.get('memory_percent') or 0):>9.1f}   {item.get('status', '—')}\n")
        self.table.insert("end", "\nTip: Process Management is read-only. Use Process Control for actions.\n")
        self.table.configure(state="disabled")
        self.summary.configure(text=f"{len(rows):,} MATCHING PROCESSES  ·  DISPLAYING {min(len(rows), 600):,}")

    def on_show(self): self.refresh()
