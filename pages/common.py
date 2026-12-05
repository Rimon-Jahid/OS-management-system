"""Shared styling and safe Bash-script helpers for all NEXUS pages."""
import subprocess
from pathlib import Path
import customtkinter as ctk

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
BG = "#080f1d"
PANEL = "#101d30"
PANEL_ALT = "#14243a"
BORDER = "#263951"
TEXT = "#e8f0fb"
MUTED = "#91a3bb"
ACCENT = "#55dfce"
BLUE = "#83aaff"
PURPLE = "#c39aff"
ORANGE = "#ffbf70"
RED = "#ff7185"


def run_script(name, *args, timeout=20):
    """Run one project-owned shell script without invoking a shell string."""
    path = SCRIPTS / name
    if not path.is_file():
        raise FileNotFoundError(f"Required script is missing: {path}")
    return subprocess.run(["bash", str(path), *map(str, args)], capture_output=True,
                          text=True, timeout=timeout, check=False)


def page_title(parent, title, subtitle, tag="NEXUS WORKSPACE"):
    ctk.CTkLabel(parent, text=tag, text_color=ACCENT,
                 font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", pady=(0, 5))
    ctk.CTkLabel(parent, text=title, text_color=TEXT,
                 font=ctk.CTkFont(size=29, weight="bold")).pack(anchor="w")
    ctk.CTkLabel(parent, text=subtitle, text_color=MUTED,
                 font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(4, 20))


def section(parent, title, subtitle=None):
    wrap = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(wrap, text=title, text_color=TEXT,
                 font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w")
    if subtitle:
        ctk.CTkLabel(wrap, text=subtitle, text_color=MUTED,
                     font=ctk.CTkFont(size=11)).pack(anchor="w", pady=(3, 0))
    return wrap


def make_card(parent, title, value="—", accent=ACCENT, note="LIVE METRIC"):
    card = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=15,
                        border_width=1, border_color=BORDER)
    ctk.CTkLabel(card, text=title.upper(), text_color=MUTED,
                 font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=16, pady=(14, 3))
    val = ctk.CTkLabel(card, text=value, text_color=accent,
                      font=ctk.CTkFont(size=27, weight="bold"))
    val.pack(anchor="w", padx=16, pady=(0, 1))
    ctk.CTkLabel(card, text=note, text_color="#657993",
                 font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w", padx=16, pady=(0, 13))
    return card, val


def output_box(parent, height=18):
    return ctk.CTkTextbox(parent, height=height * 18, fg_color="#091321",
                          text_color="#d3deed", border_color=BORDER, border_width=1,
                          corner_radius=12, font=ctk.CTkFont(family="Menlo", size=11), wrap="none")


def show_output(widget, text):
    widget.configure(state="normal")
    widget.delete("1.0", "end")
    widget.insert("end", text.rstrip() + "\n")
    widget.configure(state="disabled")
