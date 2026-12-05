
import os
import time
import subprocess
import customtkinter as ctk
import psutil
from pages.common import *

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    CHARTS_AVAILABLE = True
except ImportError:
    CHARTS_AVAILABLE = False


class DashboardPage(ctk.CTkFrame):
    REFRESH_MS = 2500
    HISTORY_LIMIT = 36

    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app, self.active, self.after_id = app, True, None
        self.labels = []
        self.history = {k: [] for k in ("CPU", "Memory", "Disk")}
        psutil.cpu_percent(None)

        page_title(self, "System Dashboard",
                   "Live system performance and activity.", "SYSTEM OVERVIEW")

        self.cards = ctk.CTkFrame(self, fg_color="transparent")
        self.cards.pack(fill="x", pady=(0, 14))
        self.cards.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.metrics = {}
        for i, (name, color, note) in enumerate([
            ("CPU Usage", ACCENT, "PROCESSOR LOAD"),
            ("Memory Usage", BLUE, "RAM UTILIZATION"),
            ("Disk Usage", PURPLE, "ROOT VOLUME"),
            ("Processes", ORANGE, "ACTIVE PROCESSES")
        ]):
            card, value = make_card(self.cards, name, "—", color, note)
            card.grid(row=0, column=i, padx=(0 if i == 0 else 7, 0), sticky="ew")
            self.metrics[name] = value

        self.status = ctk.CTkLabel(
            self, text="● CONNECTING...", text_color=ACCENT,
            font=ctk.CTkFont(size=10, weight="bold"))
        self.status.pack(anchor="w", pady=(0, 8))

        # Shell script output
        box = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=14,
                           border_width=1, border_color=BORDER)
        box.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(box, text="SYSTEM SNAPSHOT",
                     text_color=ACCENT,
                     font=ctk.CTkFont(size=12, weight="bold")
                     ).pack(anchor="w", padx=14, pady=(10, 4))

        self.snapshot = ctk.CTkTextbox(
            box, height=105, fg_color=PANEL, text_color="#e8f0fb",
            font=ctk.CTkFont(size=11), border_width=0)
        self.snapshot.pack(fill="x", padx=10, pady=(0, 10))

        if CHARTS_AVAILABLE:
            self.create_charts()

        self.update_dashboard()

    def run_script(self):
        path = os.path.join(os.path.dirname(__file__), "..",
                            "scripts", "dashboard.sh")
        try:
            result = subprocess.run(
                ["bash", path], capture_output=True,
                text=True, timeout=5)
            output = result.stdout.strip() or result.stderr.strip()
        except Exception as e:
            output = f"Script error: {e}"

        self.snapshot.delete("1.0", "end")
        self.snapshot.insert("1.0", output or "No information available.")

    def create_charts(self):
        self.chart_area = ctk.CTkFrame(self, fg_color="transparent")
        self.chart_area.pack(fill="both", expand=True)
        self.chart_area.grid_columnconfigure((0, 1), weight=1, uniform="chart")
        self.chart_area.grid_rowconfigure((0, 1), weight=1)

        sizes = [(7.4, 3), (5.2, 3), (7.4, 2.4), (5.2, 2.4)]
        self.charts = []
        for i, size in enumerate(sizes):
            holder = ctk.CTkFrame(self.chart_area, fg_color=PANEL,
                                  corner_radius=14, border_width=1,
                                  border_color=BORDER)
            holder.grid(row=i//2, column=i%2,
                        padx=(0 if i%2 == 0 else 7, 0),
                        pady=(0, 8), sticky="nsew")
            fig = Figure(figsize=size, dpi=100, facecolor=PANEL,
                         layout="constrained")
            ax = fig.add_subplot(111)
            canvas = FigureCanvasTkAgg(fig, master=holder)
            canvas.get_tk_widget().configure(bg=PANEL, highlightthickness=0)
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=7, pady=7)
            self.charts.append((ax, canvas))

    def style(self, ax, title):
        ax.clear()
        ax.set_facecolor(PANEL)
        ax.set_title(title, color="#e8f0fb", fontsize=10,
                     loc="left", pad=10, weight="bold")
        ax.tick_params(colors=MUTED, labelsize=8)
        for spine in ax.spines.values():
            spine.set_color(BORDER)
        ax.grid(axis="y", color="#293a52", alpha=.55, linewidth=.6)

    def draw_charts(self, mem, disk, count):
        x = range(len(self.labels))
        (a, c), (b, d), (e, f), (g, h) = self.charts

        self.style(a, "RESOURCE PERFORMANCE / LIVE HISTORY")
        for key, color in [("CPU", ACCENT), ("Memory", BLUE), ("Disk", PURPLE)]:
            a.plot(x, self.history[key], color=color, linewidth=2, label=key)
        a.set_ylim(0, 100)
        a.legend(facecolor=PANEL, edgecolor=BORDER, labelcolor="#dce8f8", fontsize=8)
        c.draw_idle()

        self.style(b, "MEMORY CAPACITY")
        b.pie([mem.used, mem.available], labels=["Used", "Available"],
              colors=[BLUE, "#293a52"], startangle=90,
              wedgeprops={"width": .34, "edgecolor": PANEL},
              autopct="%1.0f%%", textprops={"color": "#e8f0fb", "fontsize": 8})
        b.text(0, 0, f"{mem.percent:.0f}%\nused", ha="center",
               va="center", color="#e8f0fb", fontsize=12, weight="bold")
        d.draw_idle()

        self.style(e, "RESOURCE UTILIZATION / CURRENT")
        values = [self.history["CPU"][-1], mem.percent, disk.percent]
        bars = e.bar(["CPU", "Memory", "Disk"], values,
                     color=[ACCENT, BLUE, PURPLE], width=.52)
        e.set_ylim(0, 100)
        for bar, val in zip(bars, values):
            e.text(bar.get_x()+bar.get_width()/2, val+2, f"{val:.0f}%",
                   ha="center", color="#e8f0fb", fontsize=8)
        f.draw_idle()

        self.style(g, "PROCESS SNAPSHOT")
        g.barh(["Processes"], [count], color=ORANGE, height=.38)
        g.text(count, 0, f"  {count:,}", color="#e8f0fb", va="center")
        g.set_xlim(0, max(10, count*1.22))
        g.set_xticks([])
        h.draw_idle()

    def update_dashboard(self):
        if not self.active or not self.winfo_exists():
            return
        try:
            cpu = psutil.cpu_percent(None)
            mem, disk = psutil.virtual_memory(), psutil.disk_usage("/")
            count = len(psutil.pids())

            values = [cpu, mem.percent, disk.percent]
            for name, value in zip(self.metrics, values + [count]):
                self.metrics[name].configure(text=f"{value:.1f}%" if name != "Processes" else f"{count:,}")

            self.status.configure(
                text=f"● LIVE · UPDATED {time.strftime('%H:%M:%S')}",
                text_color=ACCENT)

            self.run_script()
            self.labels.append(time.strftime("%H:%M:%S"))
            for key, value in zip(self.history, values):
                self.history[key] = (self.history[key] + [value])[-self.HISTORY_LIMIT:]
            self.labels = self.labels[-self.HISTORY_LIMIT:]

            if CHARTS_AVAILABLE:
                self.draw_charts(mem, disk, count)

        except Exception as e:
            self.status.configure(text=f"● ERROR · {e}", text_color=ORANGE)

        self.after_id = self.after(self.REFRESH_MS, self.update_dashboard)

    def on_show(self):
        self.active = True
        if self.after_id is None:
            self.update_dashboard()

    def on_hide(self):
        self.active = False
        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
