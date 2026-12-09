import os
import customtkinter as ctk
from PIL import Image

from pages.dashboard_page import DashboardPage
from pages.process_management_page import ProcessManagementPage
from pages.process_control_page import ProcessControlPage
from pages.service_management_page import ServiceManagementPage
from pages.system_information_page import SystemInformationPage


class SystemManagerApp(ctk.CTk):


    PAGES = [
        ("⌂", "Dashboard"),
        ("▤", "Process Management"),
        ("⚙", "Process Control"),
        ("▣", "Service Management"),
        ("ⓘ", "System Information"),
    ]
    

    COLORS = {
        "background": "#080F1D",
        "sidebar": "#0C1728",
        "card": "#111F33",
        "border": "#1E3048",
        "primary": "#55E6D0",
        "active": "#153B45",
        "hover": "#192B40",
        "text": "#D5DFED",
        "muted": "#71839D",
    }


    TEAM_MEMBERS = [
        ("Tilok Paul", "241-15-690"),
        ("MD. Jahidul Islam Rimon", "241-15-604"),
        ("Mst. Razia Akter Sristy", "241-15-089"),
        ("Md. Abdul Mueed Shah", "241-15-655"),
        ("Jannati Humayara Himu", "241-15-738"),
    ]

    def __init__(self):
        super().__init__()

    

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("DIU | Windows System Manager")
        self.geometry("1400x880")
        self.minsize(1100, 720)

        self.configure(fg_color=self.COLORS["background"])

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

    

        self.sidebar = ctk.CTkFrame(
            self,
            width=260,
            corner_radius=0,
            fg_color=self.COLORS["sidebar"],
            border_width=0
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)
        self.sidebar.grid_columnconfigure(0, weight=1)

        
        self.sidebar.grid_rowconfigure(8, weight=1)

        self.create_branding()
        self.create_navigation()
        self.create_team_card()

       

        self.content = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=self.COLORS["background"]
        )

        self.content.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        

        self.pages = {
            "Dashboard": DashboardPage(self.content, self),
            "Process Management": ProcessManagementPage(self.content, self),
            "Process Control": ProcessControlPage(self.content, self),
            "Service Management": ServiceManagementPage(self.content, self),
            "System Information": SystemInformationPage(self.content, self),
        }

        self.show_page("Dashboard")

   

    def create_branding(self):

        branding = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        branding.grid(
            row=0,
            column=0,
            padx=22,
            pady=(30, 24),
            sticky="ew"
        )

        ctk.CTkLabel(
            branding,
            text="DIU",
            text_color=self.COLORS["primary"],
            font=ctk.CTkFont(
                family="Arial",
                size=27,
                weight="bold"
            ),
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            branding,
            text="DIU | WINDOWS SYSTEM MANAGER",
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(
                size=9,
                weight="bold"
            ),
            anchor="w"
        ).pack(
            anchor="w",
            pady=(4, 0)
        )


        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color=self.COLORS["border"]
        ).grid(
            row=1,
            column=0,
            padx=20,
            sticky="ew"
        )



    def create_navigation(self):

        ctk.CTkLabel(
            self.sidebar,
            text="Modules",
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(
                size=10,
                weight="bold"
            ),
            anchor="w"
        ).grid(
            row=2,
            column=0,
            padx=25,
            pady=(22, 12),
            sticky="ew"
        )

        self.nav_buttons = {}

        for row, (symbol, name) in enumerate(self.PAGES, start=3):

            self.create_nav_button(
                symbol=symbol,
                name=name,
                row=row
            )

   

    def create_nav_button(self, symbol, name, row):

        button = ctk.CTkButton(
            self.sidebar,
            text=f"  {symbol}     {name}",
            anchor="w",
            height=46,
            corner_radius=9,
            border_spacing=0,
            fg_color="transparent",
            hover_color=self.COLORS["hover"],
            text_color=self.COLORS["text"],
            font=ctk.CTkFont(
                size=12,
                weight="bold"
            ),
            command=lambda page=name: self.show_page(page)
        )

        button.grid(
            row=row,
            column=0,
            padx=14,
            pady=3,
            sticky="ew"
        )

        self.nav_buttons[name] = button



    def create_team_card(self):

        self.team_card = ctk.CTkFrame(
            self.sidebar,
            fg_color=self.COLORS["card"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        self.team_card.grid(
            row=9,
            column=0,
            padx=14,
            pady=12,
            sticky="sew"
        )

        self.team_card.grid_columnconfigure(0, weight=1)

        
        ctk.CTkLabel(
            self.team_card,
            text="ABOUT THE PROJECT",
            text_color=self.COLORS["primary"],
            font=ctk.CTkFont(
                size=9,
                weight="bold"
            ),
            anchor="w"
        ).grid(
            row=0,
            column=0,
            padx=12,
            pady=(12, 6),
            sticky="ew"
        )

        ctk.CTkLabel(
            self.team_card,
            text=(
                "Windows System Manager is a Bash-based tool for efficient Windows system monitoring and management, developed for DIU OS Lab (Fall 2026)."
            ),
            text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=10),
            justify="left",
            wraplength=205,
            anchor="w"
        ).grid(
            row=1,
            column=0,
            padx=12,
            pady=(0, 12),
            sticky="ew"
        )

 

        ctk.CTkFrame(
            self.team_card,
            height=1,
            fg_color=self.COLORS["border"]
        ).grid(
            row=2,
            column=0,
            padx=12,
            pady=(0, 10),
            sticky="ew"
        )

        ctk.CTkLabel(
            self.team_card,
            text="DEVELOPED BY",
            text_color=self.COLORS["primary"],
            font=ctk.CTkFont(
                size=9,
                weight="bold"
            ),
            anchor="w"
        ).grid(
            row=3,
            column=0,
            padx=12,
            pady=(0, 8),
            sticky="ew"
        )

     

        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

        photo_path = os.path.join(
            BASE_DIR,
            "team_photo.png"
        )

        if os.path.exists(photo_path):

            original_image = Image.open(
                photo_path
            ).convert("RGB")

            self.team_photo = ctk.CTkImage(
                light_image=original_image,
                dark_image=original_image,
                size=(210, 95)
            )

            ctk.CTkLabel(
                self.team_card,
                text="",
                image=self.team_photo,
                corner_radius=8
            ).grid(
                row=4,
                column=0,
                padx=9,
                pady=(0, 10),
                sticky="ew"
            )

        else:

            ctk.CTkLabel(
                self.team_card,
                text="TEAM PHOTO",
                height=75,
                fg_color=self.COLORS["hover"],
                corner_radius=8,
                text_color=self.COLORS["muted"],
                font=ctk.CTkFont(
                    size=10,
                    weight="bold"
                )
            ).grid(
                row=4,
                column=0,
                padx=9,
                pady=(0, 10),
                sticky="ew"
            )

            print(f"Team photo not found: {photo_path}")

    

        members_frame = ctk.CTkFrame(
            self.team_card,
            fg_color="transparent"
        )

        members_frame.grid(
            row=5,
            column=0,
            padx=12,
            pady=(0, 10),
            sticky="ew"
        )

        members_frame.grid_columnconfigure(0, weight=1)

        for index, (name, student_id) in enumerate(
            self.TEAM_MEMBERS
        ):

            member_row = ctk.CTkFrame(
                members_frame,
                fg_color="transparent"
            )

            member_row.grid(
                row=index,
                column=0,
                pady=3,
                sticky="ew"
            )

            member_row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                member_row,
                text=name,
                text_color=self.COLORS["text"],
                font=ctk.CTkFont(
                    size=9,
                    weight="bold"
                ),
                anchor="w"
            ).grid(
                row=0,
                column=0,
                sticky="ew"
            )

            ctk.CTkLabel(
                member_row,
                text=f"[{student_id}]",
                text_color=self.COLORS["muted"],
                font=ctk.CTkFont(size=8),
                anchor="e"
            ).grid(
                row=0,
                column=1,
                sticky="e"
            )


    def show_page(self, name):

        if name not in self.pages:
            return

        for page in self.pages.values():

            if hasattr(page, "on_hide"):
                page.on_hide()

            page.grid_forget()

    
        self.pages[name].grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=28,
            pady=26
        )


        for page_name, button in self.nav_buttons.items():

            is_active = page_name == name

            button.configure(
                fg_color=(
                    self.COLORS["active"]
                    if is_active
                    else "transparent"
                ),
                text_color=(
                    self.COLORS["primary"]
                    if is_active
                    else self.COLORS["text"]
                )
            )


        if hasattr(self.pages[name], "on_show"):
            self.pages[name].on_show()




if __name__ == "__main__":

    app = SystemManagerApp()
    app.mainloop()
