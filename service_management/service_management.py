
import subprocess
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def main():

    app = ctk.CTk()
    app.title("Service Management System")
    app.geometry("1100x720")
    app.minsize(950, 650)

    # Demo services
    demo_services = {
        "Demo Web Server": {"status": "Running", "enabled": True},
        "Demo Database": {"status": "Stopped", "enabled": False},
        "Demo Background Task": {"status": "Running", "enabled": True}
    }

    selected_demo = ctk.StringVar(value="Demo Web Server")

    # Colors
    panel_color = "#252A35"
    muted_color = "#A0A8B5"

    # Output function
    def show_output(message):
        output.delete("1.0", "end")
        output.insert("end", message)

    # View real services
    def view_services():
        result = subprocess.run(
            ["bash", "service_management.sh"],
            capture_output=True,
            text=True
        )
        show_output(result.stdout + result.stderr)

    # Check real service status
    def check_status():
        name = service_input.get().strip()

        if not name:
            show_output("Please enter a service name.")
            return

        result = subprocess.run(
            ["bash", "service_management.sh", "status", name],
            capture_output=True,
            text=True
        )
        show_output(result.stdout + result.stderr)

    # Update demo information
    def update_demo_display(choice=None):
        name = selected_demo.get()
        status = demo_services[name]["status"]
        enabled = demo_services[name]["enabled"]

        message = (
            "SAFE DEMO MODE\n"
            "====================================\n\n"
            f"Service       : {name}\n"
            f"Status        : {status}\n"
            f"Startup       : {'Enabled' if enabled else 'Disabled'}\n\n"
            "No real system service was changed."
        )

        show_output(message)

        if status == "Running":
            demo_status.configure(
                text="● Running",
                text_color="#34D399"
            )
        else:
            demo_status.configure(
                text="● Stopped",
                text_color="#F87171"
            )

    # Start, Stop, Restart
    def demo_action(action):
        name = selected_demo.get()

        if action == "Start":
            demo_services[name]["status"] = "Running"

        elif action == "Stop":
            demo_services[name]["status"] = "Stopped"

        elif action == "Restart":
            demo_services[name]["status"] = "Running"

        update_demo_display()
        output.insert("end", f"\n\nAction: {action} completed (Demo).")

    # Enable startup
    def demo_enable():
        name = selected_demo.get()
        demo_services[name]["enabled"] = True

        update_demo_display()
        output.insert("end", "\n\nStartup enabled (Demo).")

    # Disable startup
    def demo_disable():
        name = selected_demo.get()
        demo_services[name]["enabled"] = False

        update_demo_display()
        output.insert("end", "\n\nStartup disabled (Demo).")

    # Main container
    main_frame = ctk.CTkFrame(
        app,
        fg_color="transparent"
    )
    main_frame.pack(
        fill="both",
        expand=True,
        padx=28,
        pady=22
    )

    # Header
    header = ctk.CTkFrame(
        main_frame,
        fg_color="transparent"
    )
    header.pack(fill="x", pady=(0, 8))

    title = ctk.CTkLabel(
        header,
        text="Service Management",
        font=("Arial", 30, "bold")
    )
    title.pack(side="left")

    mode_label = ctk.CTkLabel(
        header,
        text="● SAFE DEMO MODE",
        text_color="#34D399",
        font=("Arial", 12, "bold")
    )
    mode_label.pack(side="right", padx=8)

    subtitle = ctk.CTkLabel(
        main_frame,
        text="Monitor and manage your system services",
        font=("Arial", 14),
        text_color=muted_color
    )
    subtitle.pack(anchor="w", pady=(0, 22))

    # Panels container
    panel_frame = ctk.CTkFrame(
        main_frame,
        fg_color="transparent"
    )
    panel_frame.pack(fill="x")

    panel_frame.grid_columnconfigure(0, weight=1)
    panel_frame.grid_columnconfigure(1, weight=1)

    # Real monitoring panel
    real_panel = ctk.CTkFrame(
        panel_frame,
        fg_color=panel_color,
        corner_radius=14
    )
    real_panel.grid(
        row=0,
        column=0,
        padx=(0, 10),
        sticky="nsew"
    )

    ctk.CTkLabel(
        real_panel,
        text="Real Service Monitoring",
        font=("Arial", 20, "bold")
    ).pack(anchor="w", padx=22, pady=(22, 6))

    ctk.CTkLabel(
        real_panel,
        text="View actual services and check their status.",
        font=("Arial", 12),
        text_color=muted_color
    ).pack(anchor="w", padx=22, pady=(0, 18))

    service_input = ctk.CTkEntry(
        real_panel,
        height=44,
        corner_radius=8,
        font=("Arial", 13),
        placeholder_text="Enter service name (e.g. cron)"
    )
    service_input.pack(
        fill="x",
        padx=22,
        pady=7
    )

    ctk.CTkButton(
        real_panel,
        text="View All Services",
        height=43,
        corner_radius=8,
        font=("Arial", 13, "bold"),
        command=view_services
    ).pack(fill="x", padx=22, pady=7)

    ctk.CTkButton(
        real_panel,
        text="Check Service Status",
        height=43,
        corner_radius=8,
        font=("Arial", 13, "bold"),
        command=check_status
    ).pack(fill="x", padx=22, pady=(7, 22))

    # Demo control panel
    demo_panel = ctk.CTkFrame(
        panel_frame,
        fg_color=panel_color,
        corner_radius=14
    )
    demo_panel.grid(
        row=0,
        column=1,
        padx=(10, 0),
        sticky="nsew"
    )

    ctk.CTkLabel(
        demo_panel,
        text="Demo Service Controls",
        font=("Arial", 20, "bold")
    ).pack(anchor="w", padx=22, pady=(22, 6))

    ctk.CTkLabel(
        demo_panel,
        text="Simulate service operations safely.",
        font=("Arial", 12),
        text_color=muted_color
    ).pack(anchor="w", padx=22, pady=(0, 18))

    demo_menu = ctk.CTkOptionMenu(
        demo_panel,
        values=list(demo_services.keys()),
        variable=selected_demo,
        command=update_demo_display,
        height=44,
        corner_radius=8,
        font=("Arial", 13)
    )
    demo_menu.pack(fill="x", padx=22, pady=7)

    demo_status = ctk.CTkLabel(
        demo_panel,
        text="● Running",
        font=("Arial", 15, "bold")
    )
    demo_status.pack(anchor="w", padx=22, pady=12)

    # Action buttons
    action_frame = ctk.CTkFrame(
        demo_panel,
        fg_color="transparent"
    )
    action_frame.pack(fill="x", padx=16, pady=5)

    action_frame.grid_columnconfigure(
        (0, 1, 2),
        weight=1
    )

    ctk.CTkButton(
        action_frame,
        text="Start",
        height=40,
        corner_radius=8,
        font=("Arial", 12, "bold"),
        command=lambda: demo_action("Start")
    ).grid(row=0, column=0, padx=5, sticky="ew")

    ctk.CTkButton(
        action_frame,
        text="Stop",
        height=40,
        corner_radius=8,
        fg_color="#B91C1C",
        hover_color="#991B1B",
        font=("Arial", 12, "bold"),
        command=lambda: demo_action("Stop")
    ).grid(row=0, column=1, padx=5, sticky="ew")

    ctk.CTkButton(
        action_frame,
        text="Restart",
        height=40,
        corner_radius=8,
        font=("Arial", 12, "bold"),
        command=lambda: demo_action("Restart")
    ).grid(row=0, column=2, padx=5, sticky="ew")

    # Startup buttons
    setting_frame = ctk.CTkFrame(
        demo_panel,
        fg_color="transparent"
    )
    setting_frame.pack(fill="x", padx=16, pady=(7, 22))

    setting_frame.grid_columnconfigure(
        (0, 1),
        weight=1
    )

    ctk.CTkButton(
        setting_frame,
        text="Enable Startup",
        height=40,
        corner_radius=8,
        font=("Arial", 12, "bold"),
        command=demo_enable
    ).grid(row=0, column=0, padx=5, sticky="ew")

    ctk.CTkButton(
        setting_frame,
        text="Disable Startup",
        height=40,
        corner_radius=8,
        fg_color="#525B6B",
        hover_color="#414957",
        font=("Arial", 12, "bold"),
        command=demo_disable
    ).grid(row=0, column=1, padx=5, sticky="ew")

    # Output section
    output_header = ctk.CTkFrame(
        main_frame,
        fg_color="transparent"
    )
    output_header.pack(fill="x", pady=(22, 8))

    ctk.CTkLabel(
        output_header,
        text="Command Output",
        font=("Arial", 19, "bold")
    ).pack(side="left")

    ctk.CTkLabel(
        output_header,
        text="LIVE OUTPUT",
        font=("Arial", 10, "bold"),
        text_color="#60A5FA"
    ).pack(side="right")

    output = ctk.CTkTextbox(
        main_frame,
        height=205,
        corner_radius=10,
        font=("DejaVu Sans Mono", 12),
        wrap="word"
    )
    output.pack(fill="both", expand=True)

    show_output(
        "Welcome to Service Management.\n\n"
        "Select an option to view services or manage demo services.\n\n"
        "Real system services are read-only."
    )

    app.mainloop()


if __name__ == "__main__":
    main()
