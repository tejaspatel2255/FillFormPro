import uuid
import customtkinter as ctk
import ui.theme as theme

class Footer(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(
            parent, 
            height=30, 
            fg_color=theme.COLOR_BG_DARK, 
            corner_radius=0
        )
        self.pack_propagate(False)

        # Generate a unique Session ID for the session
        self.session_id = f"FF-{uuid.uuid4().hex[:8].upper()}"

        # 1. Left side: Status Indicator (Green dot + Offline Mode)
        self.status_container = ctk.CTkFrame(self, fg_color="transparent")
        self.status_container.pack(side="left", padx=15, fill="y")

        # Green dot
        self.status_dot = ctk.CTkFrame(
            self.status_container,
            width=8,
            height=8,
            fg_color="#2ecc71", # Emerald green
            corner_radius=4
        )
        self.status_dot.pack(side="left", padx=(0, 6), pady=11)

        self.status_lbl = ctk.CTkLabel(
            self.status_container,
            text="Offline Mode",
            font=ctk.CTkFont(family="Helvetica", size=11, weight="bold"),
            text_color="#2ecc71"
        )
        self.status_lbl.pack(side="left")

        # 2. Right side: Session ID Label
        self.session_lbl = ctk.CTkLabel(
            self,
            text=f"SESSION ID: {self.session_id}",
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color=theme.COLOR_TEXT_SECONDARY
        )
        self.session_lbl.pack(side="right", padx=15)
