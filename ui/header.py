import customtkinter as ctk
import ui.theme as theme

class Header(ctk.CTkFrame):
    def __init__(self, parent, on_export_callback=None):
        super().__init__(
            parent, 
            height=60, 
            fg_color=theme.COLOR_BG_BASE, 
            corner_radius=0
        )
        self.pack_propagate(False)
        self.on_export = on_export_callback

        # Inner container for padding
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        # 1. Left side: Form Title
        self.title_label = ctk.CTkLabel(
            self.container,
            text="Health Intake Form",
            font=ctk.CTkFont(family="Helvetica", size=16, weight="bold"),
            text_color=theme.COLOR_TEXT_PRIMARY
        )
        self.title_label.pack(side="left", anchor="w")

        # 2. Right side: Complete & Export Button
        self.export_btn = ctk.CTkButton(
            self.container,
            text="Complete & Export",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
            fg_color=theme.COLOR_ACCENT,
            text_color=theme.COLOR_BG_DARK, # Dark text on bright background
            hover_color=theme.COLOR_ACCENT_HOVER,
            corner_radius=6,
            height=34,
            command=self._handle_export
        )
        self.export_btn.pack(side="right", anchor="e")

        # 3. Middle: Progress Indicator Label
        self.progress_label = ctk.CTkLabel(
            self.container,
            text="Question 3 of 10",
            font=ctk.CTkFont(family="Helvetica", size=13, weight="normal"),
            text_color=theme.COLOR_TEXT_SECONDARY
        )
        self.progress_label.pack(side="right", padx=(0, 20), anchor="e")

    def set_form_name(self, name):
        self.title_label.configure(text=name)

    def set_progress(self, current, total):
        if total > 0:
            self.progress_label.configure(text=f"Question {current} of {total}")
            self.progress_label.pack(side="right", padx=(0, 20), anchor="e")
        else:
            self.progress_label.pack_forget()

    def set_progress_text(self, text):
        if text:
            self.progress_label.configure(text=text)
            self.progress_label.pack(side="right", padx=(0, 20), anchor="e")
        else:
            self.progress_label.pack_forget()

    def set_export_active(self, is_active):
        if is_active:
            self.export_btn.pack(side="right", anchor="e")
        else:
            self.export_btn.pack_forget()

    def _handle_export(self):
        if self.on_export:
            self.on_export()
