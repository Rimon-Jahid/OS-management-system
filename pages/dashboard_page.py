"""Live system dashboard with metric cards and Matplotlib visualizations."""
import time
import customtkinter as ctk
import psutil
from pages.common import page_title, make_card, PANEL, BORDER, MUTED, ACCENT, BLUE, PURPLE, ORANGE

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    CHARTS_AVAILABLE = True
except Exception:
    CHARTS_AVAILABLE = False


class DashboardPage(ctk.CTkFrame):
    REFRESH_MS = 2500
    HISTORY_LIMIT = 36

    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._after_id = None
        self._active = False
        self.labels = []
        self.history = {"CPU": [], "Memory": [], "Disk": []}
        psutil.cpu_percent(interval=None)
        page_title(self, "System Dashboard", "A live command center for performance, capacity and process activity.", "SYSTEM OVERVIEW")

        self.cards = ctk.CTkFrame(self, fg_color="transparent")
        self.cards.pack(fill="x", pady=(0, 16))
        for col in range(4): self.cards.grid_columnconfigure(col, weight=1)
        self.metric_labels = {}
        for col, (name, color, note) in enumerate([
            ("CPU Usage", ACCENT, "PROCESSOR LOAD"), ("Memory Usage", BLUE, "RAM UTILIZATION"),
            ("Disk Usage", PURPLE, "ROOT VOLUME"), ("Processes", ORANGE, "ACTIVE PROCESS TABLE")]):
            card, value = make_card(self.cards, name, "—", color, note)
            card.grid(row=0, column=col, padx=(0 if col == 0 else 7, 0), sticky="ew")
            self.metric_labels[name] = value

        self.status = ctk.CTkLabel(self, text="●  CONNECTING TO SYSTEM METRICS", text_color=ACCENT,
                                   font=ctk.CTkFont(size=10, weight="bold"))
        self.status.pack(anchor="w", pady=(0, 8))
        if not CHARTS_AVAILABLE:
            ctk.CTkLabel(self, text="Charts need Matplotlib. Install it with: python -m pip install matplotlib",
                         text_color=ORANGE).pack(anchor="w", pady=10)
            return

        self.chart_area = ctk.CTkFrame(self, fg_color="transparent")
        self.chart_area.pack(fill="both", expand=True)
        self.chart_area.grid_columnconfigure((0, 1), weight=1, uniform="chart")
        self.chart_area.grid_rowconfigure(0, weight=3)
        self.chart_area.grid_rowconfigure(1, weight=2)
        self.fig_trend, self.ax_trend, self.canvas_trend = self._chart(self.chart_area, 0, 0, (7.4, 3.0))
        self.fig_memory, self.ax_memory, self.canvas_memory = self._chart(self.chart_area, 0, 1, (5.2, 3.0))
        self.fig_compare, self.ax_compare, self.canvas_compare = self._chart(self.chart_area, 1, 0, (7.4, 2.4))
        self.fig_process, self.ax_process, self.canvas_process = self._chart(self.chart_area, 1, 1, (5.2, 2.4))
        self._active = True
        self.update_dashboard()

    def _chart(self, parent, row, col, size):
        holder = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=14,
                              border_width=1, border_color=BORDER)
        holder.grid(row=row, column=col, padx=(0 if col == 0 else 7, 0),
                    pady=(0, 8), sticky="nsew")
        fig = Figure(figsize=size, dpi=100, facecolor=PANEL, layout="constrained")
        ax = fig.add_subplot(111)
        canvas = FigureCanvasTkAgg(fig, master=holder)
        canvas.get_tk_widget().configure(bg=PANEL, highlightthickness=0)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=7, pady=7)
        self._style(ax)
        return fig, ax, canvas

    def _style(self, ax, title=None):
        ax.clear()
        ax.set_facecolor(PANEL)
        if title: ax.set_title(title, color="#e8f0fb", fontsize=10, loc="left", pad=10, weight="bold")
        ax.tick_params(colors=MUTED, labelsize=8)
        for spine in ax.spines.values(): spine.set_color(BORDER)
        ax.grid(axis="y", color="#293a52", alpha=.55, linewidth=.6)

    def update_dashboard(self):
        if not self._active or not self.winfo_exists(): return
        try:
            cpu = psutil.cpu_percent(interval=None)
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage("/")
            process_count = len(psutil.pids())
            values = {"CPU Usage": f"{cpu:.1f}%", "Memory Usage": f"{mem.percent:.1f}%",
                      "Disk Usage": f"{disk.percent:.1f}%", "Processes": f"{process_count:,}"}
            for key, value in values.items(): self.metric_labels[key].configure(text=value)
            self.status.configure(text=f"●  LIVE  ·  UPDATED {time.strftime('%H:%M:%S')}", text_color=ACCENT)
            self.labels.append(time.strftime("%H:%M:%S"))
            for key, value in [("CPU", cpu), ("Memory", mem.percent), ("Disk", disk.percent)]:
                self.history[key].append(value)
                self.history[key] = self.history[key][-self.HISTORY_LIMIT:]
            self.labels = self.labels[-self.HISTORY_LIMIT:]
            self.draw_charts(mem, disk, process_count)
        except Exception as exc:
            self.status.configure(text=f"●  METRIC ERROR  ·  {exc}", text_color=ORANGE)
        self._after_id = self.after(self.REFRESH_MS, self.update_dashboard)

    def draw_charts(self, mem, disk, process_count):
        x = list(range(len(self.labels)))
        self._style(self.ax_trend, "RESOURCE PERFORMANCE  /  LIVE HISTORY")
        for key, color in [("CPU", ACCENT), ("Memory", BLUE), ("Disk", PURPLE)]:
            self.ax_trend.plot(x, self.history[key], color=color, linewidth=2, label=key)
        self.ax_trend.set_ylim(0, 100)
        self.ax_trend.set_ylabel("Usage (%)", color=MUTED, fontsize=8)
        self.ax_trend.legend(facecolor=PANEL, edgecolor=BORDER, labelcolor="#dce8f8", fontsize=8, ncol=3, loc="upper left")
        if len(x) > 1: self.ax_trend.set_xticks(x[::max(1, len(x)//5)])
        self.canvas_trend.draw_idle()

        self._style(self.ax_memory, "MEMORY CAPACITY")
        used_gb = mem.used / (1024**3); free_gb = mem.available / (1024**3)
        self.ax_memory.pie([max(used_gb, .001), max(free_gb, .001)], labels=["Used", "Available"],
                           colors=[BLUE, "#293a52"], startangle=90, counterclock=False,
                           wedgeprops={"width": .34, "edgecolor": PANEL},
                           autopct="%1.0f%%", pctdistance=.78,
                           textprops={"color": "#e8f0fb", "fontsize": 8})
        self.ax_memory.text(0, 0, f"{mem.percent:.0f}%\nused", ha="center", va="center",
                            color="#e8f0fb", fontsize=12, weight="bold")
        self.canvas_memory.draw_idle()

        self._style(self.ax_compare, "RESOURCE UTILIZATION  /  CURRENT")
        bars = self.ax_compare.bar(["CPU", "Memory", "Disk"], [self.history["CPU"][-1], mem.percent, disk.percent],
                                   color=[ACCENT, BLUE, PURPLE], width=.52)
        self.ax_compare.set_ylim(0, 100)
        for bar, val in zip(bars, [self.history["CPU"][-1], mem.percent, disk.percent]):
            self.ax_compare.text(bar.get_x()+bar.get_width()/2, val+2, f"{val:.0f}%", ha="center", color="#e8f0fb", fontsize=8)
        self.canvas_compare.draw_idle()

        self._style(self.ax_process, "PROCESS SNAPSHOT")
        self.ax_process.barh(["Processes"], [process_count], color=ORANGE, height=.38)
        self.ax_process.text(process_count, 0, f"  {process_count:,}", color="#e8f0fb", va="center", fontsize=10)
        self.ax_process.set_xlim(0, max(10, process_count*1.22))
        self.ax_process.set_xticks([])
        self.canvas_process.draw_idle()

    def on_show(self):
        self._active = True
        if self._after_id is None and CHARTS_AVAILABLE:
            self.update_dashboard()

    def on_hide(self):
        self._active = False
        if self._after_id is not None:
            try: self.after_cancel(self._after_id)
            except Exception: pass
            self._after_id = None
