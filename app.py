import sys
import os
import configparser
import customtkinter as ctk

# Import UI components
import ui.theme as theme
from ui.sidebar import Sidebar
from ui.header import Header
from ui.footer import Footer
from ui.form_renderer import FormRenderer

class SplashFrame(ctk.CTkFrame):
    """Fades in the logo and title on startup using color interpolation."""
    def __init__(self, parent, on_complete_callback):
        super().__init__(parent, fg_color=theme.COLOR_BG_DARK, corner_radius=0)
        self.on_complete = on_complete_callback
        
        # Enable grid expansion
        self.grid_rowconfigure((0, 1, 2, 3), weight=1)
        self.grid_columnconfigure(0, weight=1)

        # 1. Large Logo Label
        self.logo_lbl = ctk.CTkLabel(
            self,
            text="⚡",
            font=ctk.CTkFont(family="Helvetica", size=72),
            text_color=theme.COLOR_BG_DARK # Start invisible
        )
        self.logo_lbl.grid(row=1, column=0, sticky="s", pady=10)

        # 2. Main Title Label
        self.title_lbl = ctk.CTkLabel(
            self,
            text="FORMFILL PRO",
            font=ctk.CTkFont(family="Helvetica", size=32, weight="bold"),
            text_color=theme.COLOR_BG_DARK # Start invisible
        )
        self.title_lbl.grid(row=2, column=0, sticky="n", pady=5)

        # 3. Subtitle Label
        self.subtitle_lbl = ctk.CTkLabel(
            self,
            text="OCR-Free Offline Field Data Utility",
            font=ctk.CTkFont(family="Helvetica", size=13),
            text_color=theme.COLOR_BG_DARK # Start invisible
        )
        self.subtitle_lbl.grid(row=2, column=0, sticky="n", pady=50)

        # Animation parameters
        self.steps = 25
        self.delay_ms = 40  # 25 steps * 40ms = 1000ms (1 second) fade-in
        self.current_step = 0

        # Start animation
        self.after(100, self._animate_fade)
        # Schedule transition to main app after 2.5 seconds (2500ms)
        self.after(2500, self.on_complete)

    def _interpolate_color(self, color_start, color_end, factor):
        c1 = [int(color_start[i:i+2], 16) for i in (1, 3, 5)]
        c2 = [int(color_end[i:i+2], 16) for i in (1, 3, 5)]
        res = [int(c1[j] + (c2[j] - c1[j]) * factor) for j in range(3)]
        return f"#{res[0]:02x}{res[1]:02x}{res[2]:02x}"

    def _animate_fade(self):
        if self.current_step <= self.steps:
            factor = self.current_step / self.steps
            
            # Interpolate towards final theme colors
            current_logo_color = self._interpolate_color(theme.COLOR_BG_DARK, theme.COLOR_ACCENT, factor)
            current_title_color = self._interpolate_color(theme.COLOR_BG_DARK, theme.COLOR_TEXT_PRIMARY, factor)
            current_sub_color = self._interpolate_color(theme.COLOR_BG_DARK, theme.COLOR_TEXT_SECONDARY, factor)

            self.logo_lbl.configure(text_color=current_logo_color)
            self.title_lbl.configure(text_color=current_title_color)
            self.subtitle_lbl.configure(text_color=current_sub_color)

            self.current_step += 1
            self.after(self.delay_ms, self._animate_fade)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Read config details (fallback if config.ini missing)
        self.app_name = "FormFill Pro"
        self.app_version = "1.0.0"
        self._load_config()

        # Window properties
        self.title(self.app_name)
        self.geometry("900x650") # Roomy layout for modern shell
        self.minsize(850, 600)
        self.configure(fg_color=theme.COLOR_BG_DARK)

        # Initially start with Splash Screen covering the window
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.splash = SplashFrame(self, self._transition_to_main)
        self.splash.grid(row=0, column=0, sticky="nsew")

    def _load_config(self):
        config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.ini")
        if os.path.exists(config_file):
            try:
                config = configparser.ConfigParser()
                config.read(config_file)
                self.app_name = config.get("APP", "name", fallback=self.app_name)
                self.app_version = config.get("APP", "version", fallback=self.app_version)
            except Exception as e:
                print(f"[WARN] Failed to read config.ini in app shell: {e}")

    def _transition_to_main(self):
        # Destroy splash frame
        self.splash.destroy()
        
        # Configure layout grids for the main interface
        # Col 0: Sidebar (200px), Col 1: Main content & header (expands)
        self.grid_columnconfigure(0, minsize=200, weight=0)
        self.grid_columnconfigure(1, weight=1)
        
        # Row 0: Header (60px), Row 1: Content (expands), Row 2: Footer (30px)
        self.grid_rowconfigure(0, minsize=60, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, minsize=30, weight=0)

        # 1. Sidebar (Grid spans all rows in Column 0)
        self.sidebar = Sidebar(self, on_navigate_callback=self._handle_navigation)
        self.sidebar.grid(row=0, column=0, rowspan=3, sticky="nsew")

        # 2. Header (Column 1, Row 0)
        self.header = Header(self, on_export_callback=self._handle_export)
        self.header.grid(row=0, column=1, sticky="ew")

        # 3. Footer (Column 1, Row 2)
        self.footer = Footer(self)
        self.footer.grid(row=2, column=1, sticky="ew")

        # 4. Main Scrollable Content Area (Column 1, Row 1)
        self.content_frame = ctk.CTkScrollableFrame(
            self, 
            fg_color=theme.COLOR_BG_BASE,
            corner_radius=0
        )
        self.content_frame.grid(row=1, column=1, sticky="nsew", padx=2, pady=2)
        self.content_frame.grid_columnconfigure(0, weight=1)

        # Render default page
        self._handle_navigation("fill_form")

    def _handle_navigation(self, page_key):
        # Clear previous page contents
        for child in self.content_frame.winfo_children():
            child.destroy()

        if page_key == "fill_form":
            self.header.set_form_name("Health Intake Form")
            self.header.set_progress(3, 12)
            self.header.set_export_active(True)
            self._render_fill_form_placeholder()

        elif page_key == "records":
            self.header.set_form_name("Offline Record Archives")
            self.header.set_progress_text(None)
            self.header.set_export_active(False)
            self._render_records_placeholder()

        elif page_key == "settings":
            self.header.set_form_name("System & Configuration Settings")
            self.header.set_progress_text(None)
            self.header.set_export_active(False)
            self._render_settings_placeholder()

        elif page_key == "about":
            self.header.set_form_name("About FormFill Pro")
            self.header.set_progress_text("Info & Support")
            self.header.set_export_active(False)
            self._render_about_placeholder()

    def _handle_export(self):
        if hasattr(self, 'form_renderer'):
            errors = self.form_renderer.validate_all()
            if errors:
                print(f"[WARN] Export failed: {len(errors)} validation errors present.")
                
                # Show modular modal dialogue
                err_win = ctk.CTkToplevel(self)
                err_win.title("Validation Errors")
                err_win.geometry("450x300")
                err_win.resizable(False, False)
                err_win.configure(fg_color=theme.COLOR_BG_DARK)
                err_win.transient(self)
                err_win.grab_set() # Make modal
                
                lbl = ctk.CTkLabel(
                    err_win, 
                    text="Please correct the following fields:", 
                    font=theme.FONT_BODY_BOLD, 
                    text_color="#e74c3c"
                )
                lbl.pack(pady=(15, 10))
                
                scroll = ctk.CTkScrollableFrame(err_win, fg_color=theme.COLOR_BG_CARD, height=180)
                scroll.pack(fill="both", expand=True, padx=20, pady=(0, 15))
                
                for err in errors:
                    ctk.CTkLabel(
                        scroll, 
                        text=f"• {err}", 
                        font=theme.FONT_BODY, 
                        text_color=theme.COLOR_TEXT_PRIMARY, 
                        anchor="w"
                    ).pack(fill="x", padx=10, pady=2)
            else:
                form_data = self.form_renderer.get_form_data()
                print(f"[INFO] Export requested for data: {form_data}")
                
                toast = ctk.CTkLabel(
                    self.content_frame,
                    text="✓ VALIDATION SUCCESS: Form data compiled and verified!",
                    text_color=theme.COLOR_ACCENT,
                    font=theme.FONT_BODY_BOLD
                )
                toast.pack(pady=10)
                self.after(3000, toast.destroy)

    # --- Sample Page Rendering Methods ---

    def _render_fill_form_placeholder(self):
        schema_path = os.path.join("data", "schemas", "health_intake.json")
        
        # Load and render dynamic form
        self.form_renderer = FormRenderer(self.content_frame, schema_path)
        self.form_renderer.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Dynamic link between form_renderer progress and the top header progress label
        original_update_progress = self.form_renderer.update_progress
        
        def hooked_update_progress():
            original_update_progress()
            req_fields = [f for f in self.form_renderer.schema if f.get("required", False)]
            filled = 0
            for f in req_fields:
                fid = f.get("id")
                val = self.form_renderer.get_field_value(fid)
                if f.get("type") == "checkbox":
                    if len(val) > 0:
                        filled += 1
                else:
                    if val != "":
                        filled += 1
            self.header.set_progress(filled, len(req_fields))
            
        self.form_renderer.update_progress = hooked_update_progress
        # Trigger initial sync
        self.form_renderer.update_progress()

    def _render_records_placeholder(self):
        # Records Card
        card = ctk.CTkFrame(self.content_frame, fg_color=theme.COLOR_BG_CARD, corner_radius=8)
        card.pack(fill="x", padx=20, pady=20)
        
        lbl = ctk.CTkLabel(
            card,
            text="📁 OFFLINE RECORDS DATABASE",
            font=theme.FONT_TITLE_MED,
            text_color=theme.COLOR_TEXT_PRIMARY
        )
        lbl.pack(pady=(15, 5), padx=20, anchor="w")

        desc = ctk.CTkLabel(
            card,
            text="Archive of all local receipts and exported CSV tables. Working fully offline.",
            font=theme.FONT_BODY,
            text_color=theme.COLOR_TEXT_SECONDARY
        )
        desc.pack(pady=(0, 15), padx=20, anchor="w")

        # Mock list
        mock_headers = ctk.CTkFrame(card, fg_color="transparent")
        mock_headers.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(mock_headers, text="RECORD ID", font=theme.FONT_BODY_BOLD, text_color=theme.COLOR_ACCENT).pack(side="left")
        ctk.CTkLabel(mock_headers, text="STATUS", font=theme.FONT_BODY_BOLD, text_color=theme.COLOR_TEXT_SECONDARY).pack(side="right")

        for idx, rec_id in enumerate(["REC-908234-A", "REC-908235-B", "REC-908236-C"]):
            row = ctk.CTkFrame(card, fg_color=theme.COLOR_BG_DARK, height=35)
            row.pack(fill="x", padx=20, pady=5)
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"  {rec_id}", font=theme.FONT_MONO).pack(side="left", fill="y")
            ctk.CTkLabel(row, text="EXPORTED  ✓  ", font=theme.FONT_BODY_BOLD, text_color="#2ecc71").pack(side="right", fill="y")

    def _render_settings_placeholder(self):
        card = ctk.CTkFrame(self.content_frame, fg_color=theme.COLOR_BG_CARD, corner_radius=8)
        card.pack(fill="x", padx=20, pady=20)
        
        lbl = ctk.CTkLabel(
            card,
            text="⚙️ SYSTEM CONFIGURATION",
            font=theme.FONT_TITLE_MED,
            text_color=theme.COLOR_TEXT_PRIMARY
        )
        lbl.pack(pady=(15, 15), padx=20, anchor="w")

        # Switches
        sw_voice = ctk.CTkSwitch(card, text="Enable Offline Dictation Overlay (Vosk)", progress_color=theme.COLOR_ACCENT)
        sw_voice.pack(padx=20, pady=10, anchor="w")
        sw_voice.select()

        sw_receipt = ctk.CTkSwitch(card, text="Auto-Print Physical QR Code Receipts on Submit", progress_color=theme.COLOR_ACCENT)
        sw_receipt.pack(padx=20, pady=10, anchor="w")
        sw_receipt.select()

    def _render_about_placeholder(self):
        card = ctk.CTkFrame(self.content_frame, fg_color=theme.COLOR_BG_CARD, corner_radius=8)
        card.pack(fill="x", padx=20, pady=20)
        
        lbl = ctk.CTkLabel(
            card,
            text="ℹ️ SYSTEM SPECIFICATIONS",
            font=theme.FONT_TITLE_MED,
            text_color=theme.COLOR_TEXT_PRIMARY
        )
        lbl.pack(pady=(15, 5), padx=20, anchor="w")

        specs = [
            ("Application Version", self.app_version),
            ("Python Interpreter", sys.version.split()[0]),
            ("Platform Engine", sys.platform.upper()),
            ("Speech-to-Text Model", "Vosk Offline Core (v0.3.45)"),
            ("Hardware Connector", "PyAudio Sound Driver"),
        ]

        for label, val in specs:
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=5)
            ctk.CTkLabel(row, text=label, font=theme.FONT_BODY_BOLD, text_color=theme.COLOR_TEXT_SECONDARY).pack(side="left")
            ctk.CTkLabel(row, text=val, font=theme.FONT_MONO, text_color=theme.COLOR_TEXT_PRIMARY).pack(side="right")

if __name__ == "__main__":
    app = App()
    app.mainloop()
