
import customtkinter as ctk

from process_management.process_view import ProcessManagementFrame

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.title("Linux System Management")
app.geometry("1100x650")

process_frame = ProcessManagementFrame(app)

process_frame.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=10
)

app.mainloop()
