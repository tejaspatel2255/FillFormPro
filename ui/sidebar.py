import datetime
import customtkinter as ctk
import ui.theme as theme

class SidebarNavButton(ctk.CTkFrame):
    """Custom sidebar button with a left-border teal highlight effect."""
    def __init__(self, parent, text, icon, command):
        super().__init__(parent, fg_color="transparent", height=45)
        self.pack_propagate(False)
        
        # Left border highlight indicator
        self.indicator = ctk.CTkFrame(
            self, 
            width=4, 
            fg_color="transparent", 
            corner_radius=0
        )
        self.indicator.pack(side="left", fill="y")
        
        # Button component
        self.btn = ctk.CTkButton(
            self,
            text=f"  {icon}  {text}",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            fg_color="transparent",
            text_color=theme.COLOR_TEXT_PRIMARY,
            hover_color=theme.COLOR_BG_HOVER,
            anchor="w",
            corner_radius=0,
            command=command
        )
        self.btn.pack(side="left", fill="both", expand=True)

    def set_active(self, is_active):
        if is_active:
            self.indicator.configure(fg_color=theme.COLOR_ACCENT)
            self.configure(fg_color=theme.COLOR_BG_HOVER)
            self.btn.configure(fg_color=theme.COLOR_BG_HOVER, text_color=theme.COLOR_TEXT_WHITE)
        else:
            self.indicator.configure(fg_color="transparent")
            self.configure(fg_color="transparent")
            self.btn.configure(fg_color="transparent", text_color=theme.COLOR_TEXT_PRIMARY)


class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, on_navigate_callback):
        super().__init__(
            parent, 
            width=200, 
            fg_color=theme.COLOR_BG_SIDEBAR, 
            corner_radius=0
        )
        self.grid_propagate(False)
        self.on_navigate = on_navigate_callback
        
        # Configure layout rows
        self.grid_rowconfigure(0, minsize=80)    # Logo / Title
        self.grid_rowconfigure(1, minsize=50)    # Fill Form
        self.grid_rowconfigure(2, minsize=50)    # Records
        self.grid_rowconfigure(3, minsize=50)    # Settings
        self.grid_rowconfigure(4, minsize=50)    # About
        self.grid_rowconfigure(5, weight=1)      # Spacing gap
        self.grid_rowconfigure(6, minsize=70)    # Time & Date display
        self.grid_columnconfigure(0, weight=1)

        # 1. Branding Header
        self.brand_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.brand_frame.grid(row=0, column=0, sticky="nsew", padx=10)
        
        self.logo_label = ctk.CTkLabel(
            self.brand_frame,
            text="⚡ FORMFILL PRO",
            font=ctk.CTkFont(family="Helvetica", size=18, weight="bold"),
            text_color=theme.COLOR_ACCENT
        )
        self.logo_label.pack(side="left", padx=10, fill="y")

        # 2. Navigation items
        self.nav_items = {}
        
        self.nav_items["fill_form"] = SidebarNavButton(
            self, "Fill Form", "📋", lambda: self._handle_click("fill_form")
        )
        self.nav_items["fill_form"].grid(row=1, column=0, sticky="ew")
        
        self.nav_items["records"] = SidebarNavButton(
            self, "Records", "📁", lambda: self._handle_click("records")
        )
        self.nav_items["records"].grid(row=2, column=0, sticky="ew")
        
        self.nav_items["settings"] = SidebarNavButton(
            self, "Settings", "⚙️", lambda: self._handle_click("settings")
        )
        self.nav_items["settings"].grid(row=3, column=0, sticky="ew")
        
        self.nav_items["about"] = SidebarNavButton(
            self, "About", "ℹ️", lambda: self._handle_click("about")
        )
        self.nav_items["about"].grid(row=4, column=0, sticky="ew")

        # Set default active view
        self.active_key = None
        self.set_active_tab("fill_form")

        # 3. Dynamic Date/Time Widget
        self.time_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.time_frame.grid(row=6, column=0, sticky="nsew", padx=15, pady=10)
        
        self.time_lbl = ctk.CTkLabel(
            self.time_frame,
            text="",
            font=ctk.CTkFont(family="Consolas", size=15, weight="bold"),
            text_color=theme.COLOR_TEXT_PRIMARY
        )
        self.time_lbl.pack(anchor="w")
        
        self.date_lbl = ctk.CTkLabel(
            self.time_frame,
            text="",
            font=ctk.CTkFont(family="Helvetica", size=11),
            text_color=theme.COLOR_TEXT_SECONDARY
        )
        self.date_lbl.pack(anchor="w")
        
        # Start clock tick loop
        self._update_clock()

    def set_active_tab(self, key):
        if key == self.active_key:
            return
        
        # Reset old active
        if self.active_key and self.active_key in self.nav_items:
            self.nav_items[self.active_key].set_active(False)
            
        # Activate new
        self.active_key = key
        if key in self.nav_items:
            self.nav_items[key].set_active(True)

    def _handle_click(self, key):
        self.set_active_tab(key)
        self.on_navigate(key)

    def _update_clock(self):
        now = datetime.datetime.now()
        # Format: HH:MM:SS
        self.time_lbl.configure(text=now.strftime("%H:%M:%S"))
        # Format: DD-MM-YYYY
        self.date_lbl.configure(text=now.strftime("%d-%b-%Y").upper())
        # Schedule update in 1 second (1000ms)
        self.after(1000, self._update_clock)
