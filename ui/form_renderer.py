import json
import re
import datetime
import customtkinter as ctk
import ui.theme as theme
from tkcalendar import DateEntry

try:
    from voice_handler import VoiceHandler
except ImportError:
    VoiceHandler = None

class FormRenderer(ctk.CTkFrame):
    def __init__(self, parent, schema_path):
        super().__init__(parent, fg_color="transparent")
        
        # Initialize VoiceHandler
        self.voice_handler = None
        self.voice_error_msg = None
        self.is_listening_active = False
        self.active_listening_field = None
        
        if VoiceHandler:
            try:
                self.voice_handler = VoiceHandler()
            except Exception as e:
                self.voice_error_msg = str(e)
                print(f"[WARN] VoiceHandler failed to initialize on startup: {e}")
        else:
            self.voice_error_msg = "voice_handler.py could not be imported."
        
        # Load schema
        self.schema = []
        self.schema_path = schema_path
        self._load_schema(schema_path)
        
        # UI controls state mapping
        # Structure: { field_id: { 'type': str, 'widget': Widget, 'var': Var, 'error_lbl': CTkLabel, 'data': dict } }
        self.fields_state = {}
        
        # Configure layout grids
        self.grid_columnconfigure(0, weight=1)
        
        # 1. Header Progress Bar Frame
        self.progress_frame = ctk.CTkFrame(self, fg_color=theme.COLOR_BG_CARD, corner_radius=8)
        self.progress_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 20))
        self.progress_frame.grid_columnconfigure(0, weight=1)
        
        self.progress_lbl = ctk.CTkLabel(
            self.progress_frame,
            text="Form Progress: Required Fields (0% Filled)",
            font=theme.FONT_BODY_BOLD,
            text_color=theme.COLOR_TEXT_PRIMARY
        )
        self.progress_lbl.grid(row=0, column=0, sticky="w", padx=15, pady=(10, 2))
        
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame,
            height=8,
            progress_color=theme.COLOR_ACCENT,
            fg_color=theme.COLOR_BG_DARK
        )
        self.progress_bar.grid(row=1, column=0, sticky="ew", padx=15, pady=(2, 12))
        self.progress_bar.set(0.0)

        # 2. Main Form Fields Container
        self.fields_container = ctk.CTkFrame(self, fg_color="transparent")
        self.fields_container.grid(row=1, column=0, sticky="nsew")
        self.fields_container.grid_columnconfigure(0, weight=1)

        # Create forms from schema
        self._build_form()
        
        # Initial progress calc
        self.update_progress()

    def _load_schema(self, path):
        try:
            with open(path, "r") as f:
                self.schema = json.load(f)
        except Exception as e:
            print(f"[ERROR] Failed to load form schema: {e}")
            self.schema = []

    def _build_form(self):
        for index, field in enumerate(self.schema):
            field_id = field.get("id")
            field_type = field.get("type")
            label_text = field.get("label")
            required = field.get("required", False)
            
            # Field panel container
            field_card = ctk.CTkFrame(self.fields_container, fg_color=theme.COLOR_BG_CARD, corner_radius=8)
            field_card.grid(row=index, column=0, sticky="ew", padx=20, pady=8)
            field_card.grid_columnconfigure(1, weight=1)
            
            # Format index number (e.g., "01")
            idx_str = f"{index + 1:02d}"
            idx_lbl = ctk.CTkLabel(
                field_card,
                text=idx_str,
                font=ctk.CTkFont(family="Helvetica", size=14, weight="bold"),
                text_color=theme.COLOR_ACCENT
            )
            idx_lbl.grid(row=0, column=0, padx=(15, 5), pady=(12, 5), sticky="w")
            
            # Label
            asterisk = " *" if required else ""
            lbl_title = ctk.CTkLabel(
                field_card,
                text=f"{label_text}{asterisk}",
                font=theme.FONT_BODY_BOLD,
                text_color=theme.COLOR_TEXT_PRIMARY
            )
            lbl_title.grid(row=0, column=1, pady=(12, 5), sticky="w")
            
            # Error Message Label (below the input)
            error_lbl = ctk.CTkLabel(
                field_card,
                text="",
                font=theme.FONT_SMALL,
                text_color="#e74c3c"
            )
            
            # Build input widget based on type
            input_widget = None
            var = None
            
            if field_type == "text" or field_type == "number":
                var = ctk.StringVar()
                input_widget = ctk.CTkEntry(
                    field_card,
                    textvariable=var,
                    fg_color=theme.COLOR_BG_DARK,
                    border_color=theme.COLOR_BG_DARK,
                    text_color=theme.COLOR_TEXT_PRIMARY,
                    placeholder_text=f"Enter {label_text.lower()}...",
                    height=36,
                    font=theme.FONT_BODY
                )
                input_widget.grid(row=1, column=1, columnspan=2, padx=(0, 20), pady=(5, 5), sticky="ew")
                
                # Bindings for real-time progress & focus out validation
                input_widget.bind("<FocusOut>", lambda e, fid=field_id: self.validate_field(fid))
                var.trace_add("write", lambda *args: self.update_progress())
                
            elif field_type == "dropdown":
                choices = field.get("choices", [])
                var = ctk.StringVar()
                input_widget = ctk.CTkComboBox(
                    field_card,
                    variable=var,
                    values=choices,
                    fg_color=theme.COLOR_BG_DARK,
                    border_color=theme.COLOR_BG_DARK,
                    text_color=theme.COLOR_TEXT_PRIMARY,
                    button_color=theme.COLOR_BG_SIDEBAR,
                    button_hover_color=theme.COLOR_BG_HOVER,
                    dropdown_fg_color=theme.COLOR_BG_DARK,
                    dropdown_text_color=theme.COLOR_TEXT_PRIMARY,
                    dropdown_hover_color=theme.COLOR_BG_HOVER,
                    height=36,
                    font=theme.FONT_BODY,
                    command=lambda val: (self.validate_field(field_id), self.update_progress())
                )
                input_widget.grid(row=1, column=1, columnspan=2, padx=(0, 20), pady=(5, 5), sticky="ew")
                # Pre-fill with empty string selection
                var.set("")
                
            elif field_type == "radio":
                choices = field.get("choices", [])
                var = ctk.StringVar()
                radio_frame = ctk.CTkFrame(field_card, fg_color="transparent")
                radio_frame.grid(row=1, column=1, columnspan=2, padx=(0, 20), pady=(5, 5), sticky="w")
                
                for r_idx, choice in enumerate(choices):
                    rb = ctk.CTkRadioButton(
                        radio_frame,
                        text=choice,
                        value=choice,
                        variable=var,
                        border_color=theme.COLOR_BG_DARK,
                        hover_color=theme.COLOR_BG_HOVER,
                        fg_color=theme.COLOR_ACCENT,
                        font=theme.FONT_BODY,
                        command=lambda fid=field_id: (self.validate_field(fid), self.update_progress())
                    )
                    rb.pack(side="left", padx=(0, 20), pady=5)
                input_widget = radio_frame
                
            elif field_type == "checkbox":
                choices = field.get("choices", [])
                checkbox_frame = ctk.CTkFrame(field_card, fg_color="transparent")
                checkbox_frame.grid(row=1, column=1, columnspan=2, padx=(0, 20), pady=(5, 5), sticky="w")
                
                checkbox_vars = {}
                for c_idx, choice in enumerate(choices):
                    c_var = ctk.BooleanVar(value=False)
                    cb = ctk.CTkCheckBox(
                        checkbox_frame,
                        text=choice,
                        variable=c_var,
                        border_color=theme.COLOR_BG_DARK,
                        hover_color=theme.COLOR_BG_HOVER,
                        fg_color=theme.COLOR_ACCENT,
                        font=theme.FONT_BODY,
                        command=lambda fid=field_id: (self.validate_field(fid), self.update_progress())
                    )
                    cb.pack(side="left", padx=(0, 20), pady=5)
                    checkbox_vars[choice] = c_var
                input_widget = checkbox_frame
                var = checkbox_vars
                
            elif field_type == "textarea":
                # Multi-line text field
                input_widget = ctk.CTkTextbox(
                    field_card,
                    fg_color=theme.COLOR_BG_DARK,
                    border_color=theme.COLOR_BG_DARK,
                    text_color=theme.COLOR_TEXT_PRIMARY,
                    font=theme.FONT_BODY,
                    height=100
                )
                input_widget.grid(row=1, column=1, padx=(0, 10 if field.get("voice_enabled") else 20), pady=(5, 5), sticky="ew")
                
                # Check for focus out
                input_widget.bind("<FocusOut>", lambda e, fid=field_id: self.validate_field(fid))
                # Note: Track key presses for text box to update progress
                input_widget.bind("<KeyRelease>", lambda e: self.update_progress())
                
                # Voice overlay
                if field.get("voice_enabled", False):
                    # Show Speak button
                    speak_btn = ctk.CTkButton(
                        field_card,
                        text="🎙 Speak",
                        font=ctk.CTkFont(family="Helvetica", size=12, weight="bold"),
                        fg_color=theme.COLOR_BG_SIDEBAR,
                        hover_color=theme.COLOR_BG_HOVER,
                        text_color=theme.COLOR_TEXT_PRIMARY,
                        width=80,
                        height=36,
                        command=lambda fid=field_id: self._trigger_speech(fid)
                    )
                    speak_btn.grid(row=1, column=2, padx=(0, 20), pady=(5, 5), sticky="e")
                    # Track reference to speak button for animations in Phase 4
                    field["speak_button"] = speak_btn
                    
            elif field_type == "date":
                # tkcalendar DateEntry integration
                date_frame = ctk.CTkFrame(field_card, fg_color="transparent")
                date_frame.grid(row=1, column=1, columnspan=2, padx=(0, 20), pady=(5, 5), sticky="w")
                
                # We need a tk calendar, styled nicely
                date_widget = DateEntry(
                    date_frame,
                    width=14,
                    background=theme.COLOR_ACCENT_DARK,
                    foreground=theme.COLOR_TEXT_WHITE,
                    headersbackground=theme.COLOR_BG_SIDEBAR,
                    headersforeground=theme.COLOR_TEXT_PRIMARY,
                    selectbackground=theme.COLOR_ACCENT,
                    selectforeground=theme.COLOR_BG_DARK,
                    borderwidth=0,
                    font=theme.FONT_BODY,
                    date_pattern="yyyy-mm-dd"
                )
                date_widget.pack(side="left", ipady=4)
                
                # Auto fill today if required
                if field.get("auto_fill") == "today":
                    date_widget.set_date(datetime.date.today())
                    
                input_widget = date_widget
                # Trigger validation when date changes
                date_widget.bind("<<DateEntrySelected>>", lambda e, fid=field_id: (self.validate_field(fid), self.update_progress()))

            # Pack Error label in Row 2, Column 1
            error_lbl.grid(row=2, column=1, columnspan=2, padx=(0, 20), pady=(2, 8), sticky="w")
            
            # Map field state
            self.fields_state[field_id] = {
                "type": field_type,
                "widget": input_widget,
                "var": var,
                "error_lbl": error_lbl,
                "data": field
            }

    def _trigger_speech(self, field_id):
        state = self.fields_state[field_id]
        widget = state["widget"]
        speak_btn = state["data"].get("speak_button")
        
        # Check if model is missing or voice handler failed to load
        if not self.voice_handler:
            self.show_model_missing_modal()
            return
            
        # If currently listening to ANOTHER field, block new recording sessions
        if self.is_listening_active and self.active_listening_field != field_id:
            return
            
        if not self.is_listening_active:
            # Start dictating!
            self.is_listening_active = True
            self.active_listening_field = field_id
            
            # Configure button state
            speak_btn.configure(text="⏹ Stop", fg_color="#e74c3c", hover_color="#c0392b")
            
            # Add listening label below the textbox
            card = widget.master
            self.listen_indicator = ctk.CTkLabel(
                card,
                text="Listening...",
                font=theme.FONT_SMALL,
                text_color=theme.COLOR_ACCENT
            )
            self.listen_indicator.grid(row=2, column=1, columnspan=2, padx=(0, 20), pady=2, sticky="w")
            
            # Start animations
            self.pulse(speak_btn)
            self.animate_dots(self.listen_indicator)
            
            # Start Voice recognition
            try:
                self.voice_handler.start_listening(lambda text: self._on_voice_transcribed(field_id, text))
            except Exception as e:
                # Catch mic/audio failures
                self.is_listening_active = False
                self.active_listening_field = None
                speak_btn.configure(text="🎙 Speak", fg_color=theme.COLOR_BG_SIDEBAR, hover_color=theme.COLOR_BG_HOVER)
                if hasattr(self, 'listen_indicator') and self.listen_indicator.winfo_exists():
                    self.listen_indicator.destroy()
                
                # Show error dialog
                err_win = ctk.CTkToplevel(self)
                err_win.title("Audio Error")
                err_win.geometry("380x160")
                err_win.resizable(False, False)
                err_win.configure(fg_color=theme.COLOR_BG_DARK)
                err_win.transient(self.winfo_toplevel())
                err_win.grab_set()
                
                ctk.CTkLabel(err_win, text="Microphone Error", font=theme.FONT_BODY_BOLD, text_color="#e74c3c").pack(pady=(15, 10))
                ctk.CTkLabel(err_win, text=str(e), font=theme.FONT_BODY, text_color=theme.COLOR_TEXT_PRIMARY, justify="center", wraplength=340).pack(pady=5, padx=15)
                ctk.CTkButton(err_win, text="OK", command=err_win.destroy, fg_color=theme.COLOR_BG_SIDEBAR).pack(pady=10)
        else:
            # Stop dictating!
            self.is_listening_active = False
            if self.voice_handler:
                self.voice_handler.stop_listening()
            self._cleanup_listening_ui(field_id)

    def _on_voice_transcribed(self, field_id, text):
        # Force GUI execution on main thread safely
        self.after(0, lambda: self._process_transcription_result(field_id, text))

    def _process_transcription_result(self, field_id, text):
        self._cleanup_listening_ui(field_id)
        
        if text is not None and text != "":
            # Insert text into CTkTextbox
            widget = self.fields_state[field_id]["widget"]
            
            # Get current content
            current = widget.get("1.0", "end-1c").strip()
            if current:
                new_text = current + " " + text
            else:
                new_text = text
                
            widget.delete("1.0", "end")
            widget.insert("1.0", new_text)
            
            # Show toast and update form progress bar
            self.show_toast("Voice captured ✓")
            self.update_progress()
        elif text == "":
            self.show_toast("No speech detected")

    def _cleanup_listening_ui(self, field_id):
        self.is_listening_active = False
        self.active_listening_field = None
        
        state = self.fields_state.get(field_id)
        if state:
            speak_btn = state["data"].get("speak_button")
            if speak_btn:
                speak_btn.configure(
                    text="🎙 Speak",
                    fg_color=theme.COLOR_BG_SIDEBAR,
                    hover_color=theme.COLOR_BG_HOVER,
                    border_width=0,
                    border_color=theme.COLOR_BG_SIDEBAR
                )
                
        if hasattr(self, 'listen_indicator') and self.listen_indicator.winfo_exists():
            self.listen_indicator.destroy()

    def pulse(self, button):
        if not self.is_listening_active or self.fields_state[self.active_listening_field]["data"].get("speak_button") != button:
            button.configure(border_width=0, border_color=theme.COLOR_BG_SIDEBAR)
            if hasattr(button, "_pulse_state"):
                del button._pulse_state
            return
            
        # Determine next color using a robust custom toggle state property
        if not hasattr(button, "_pulse_state"):
            button._pulse_state = False
            
        button._pulse_state = not button._pulse_state
        next_color = "#e74c3c" if button._pulse_state else theme.COLOR_BG_SIDEBAR
        
        button.configure(border_width=2, border_color=next_color)
        self.after(500, lambda: self.pulse(button))

    def animate_dots(self, label, count=0):
        if not self.is_listening_active or not label.winfo_exists():
            return
            
        dots = "." * (count % 4)
        label.configure(text=f"Listening{dots}")
        self.after(400, lambda: self.animate_dots(label, count + 1))

    def show_toast(self, message):
        toast = ctk.CTkLabel(
            self,
            text=f"  {message}  ",
            font=theme.FONT_BODY_BOLD,
            text_color=theme.COLOR_BG_DARK,
            fg_color=theme.COLOR_ACCENT,
            corner_radius=8,
            height=32
        )
        toast.place(relx=0.5, rely=0.95, anchor="s")
        self.after(2000, toast.destroy)

    def show_model_missing_modal(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Vosk Voice Model Missing")
        modal.geometry("450x250")
        modal.resizable(False, False)
        modal.configure(fg_color=theme.COLOR_BG_DARK)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()
        
        lbl_title = ctk.CTkLabel(
            modal,
            text="Voice Model Not Installed",
            font=theme.FONT_TITLE_MED,
            text_color="#e74c3c"
        )
        lbl_title.pack(pady=(20, 10))
        
        msg_text = (
            "Voice model not installed.\n\n"
            "Download 'vosk-model-small-en-us' from alphacephei.com\n"
            "and place it in the 'data/models/vosk_model_small/' folder.\n\n"
            "Alternatively, run 'python download_model.py' to download it automatically."
        )
        
        lbl_msg = ctk.CTkLabel(
            modal,
            text=msg_text,
            font=theme.FONT_BODY,
            text_color=theme.COLOR_TEXT_PRIMARY,
            justify="center"
        )
        lbl_msg.pack(pady=10, padx=20)
        
        btn_close = ctk.CTkButton(
            modal,
            text="Close",
            font=theme.FONT_BODY_BOLD,
            fg_color=theme.COLOR_BG_SIDEBAR,
            hover_color=theme.COLOR_BG_HOVER,
            text_color=theme.COLOR_TEXT_PRIMARY,
            command=modal.destroy
        )
        btn_close.pack(pady=(10, 15))

    def get_field_value(self, field_id):
        state = self.fields_state.get(field_id)
        if not state:
            return ""
            
        ftype = state["type"]
        widget = state["widget"]
        var = state["var"]
        
        if ftype in ("text", "number"):
            return var.get().strip()
            
        elif ftype == "dropdown":
            return var.get().strip()
            
        elif ftype == "radio":
            return var.get()
            
        elif ftype == "checkbox":
            # Gather list of checked choices
            checked = []
            for choice, c_var in var.items():
                if c_var.get():
                    checked.append(choice)
            return checked
            
        elif ftype == "textarea":
            # Get text from index 1.0 to end (strip trailing newlines)
            return widget.get("1.0", "end-1c").strip()
            
        elif ftype == "date":
            # Returns formatted string
            return widget.get_date().strftime("%Y-%m-%d")
            
        return ""

    def validate_field(self, field_id):
        state = self.fields_state.get(field_id)
        if not state:
            return True
            
        val = self.get_field_value(field_id)
        field_data = state["data"]
        required = field_data.get("required", False)
        ftype = state["type"]
        widget = state["widget"]
        error_lbl = state["error_lbl"]
        
        # Check required validation
        # For checkbox lists, required means at least one checkbox is checked
        is_empty = False
        if ftype == "checkbox":
            is_empty = len(val) == 0
        else:
            is_empty = val == ""
            
        if required and is_empty:
            self._set_widget_validation_state(widget, ftype, is_valid=False)
            error_lbl.configure(text="This field is required.")
            return False
            
        # Specific Type Validations if not empty
        if not is_empty:
            if ftype == "number":
                try:
                    num = float(val) if "." in val else int(val)
                    # Min / Max check
                    val_min = field_data.get("min")
                    val_max = field_data.get("max")
                    if val_min is not None and num < val_min:
                        self._set_widget_validation_state(widget, ftype, is_valid=False)
                        error_lbl.configure(text=f"Must be at least {val_min}.")
                        return False
                    if val_max is not None and num > val_max:
                        self._set_widget_validation_state(widget, ftype, is_valid=False)
                        error_lbl.configure(text=f"Must be at most {val_max}.")
                        return False
                except ValueError:
                    self._set_widget_validation_state(widget, ftype, is_valid=False)
                    error_lbl.configure(text="Must be a valid number.")
                    return False
                    
            # Regex validation
            regex_pattern = field_data.get("regex")
            if regex_pattern:
                if not re.match(regex_pattern, val):
                    self._set_widget_validation_state(widget, ftype, is_valid=False)
                    err_msg = field_data.get("error_message", "Invalid format.")
                    error_lbl.configure(text=err_msg)
                    return False

        # If all checks pass
        self._set_widget_validation_state(widget, ftype, is_valid=True)
        error_lbl.configure(text="")
        return True

    def _set_widget_validation_state(self, widget, ftype, is_valid):
        """Sets the border color of entry/textbox inputs to reflect validation status."""
        border_col = theme.COLOR_BG_DARK if is_valid else "#e74c3c"
        # Only CTkEntry, CTkTextbox, CTkComboBox support border_color configuration
        if ftype in ("text", "number"):
            widget.configure(border_color=border_col)
        elif ftype == "dropdown":
            widget.configure(border_color=border_col)
        elif ftype == "textarea":
            widget.configure(border_color=border_col)

    def update_progress(self):
        """Recalculates progress based on filled required fields."""
        required_fields = [f for f in self.schema if f.get("required", False)]
        if not required_fields:
            self.progress_bar.set(0.0)
            self.progress_lbl.configure(text="Form Progress: No required fields.")
            return

        filled_count = 0
        for field in required_fields:
            fid = field.get("id")
            val = self.get_field_value(fid)
            
            # Determine if filled
            if field.get("type") == "checkbox":
                if len(val) > 0:
                    filled_count += 1
            else:
                if val != "":
                    filled_count += 1

        percent = int((filled_count / len(required_fields)) * 100)
        self.progress_bar.set(filled_count / len(required_fields))
        self.progress_lbl.configure(text=f"Form Progress: Required Fields ({percent}% Filled)")

    def get_form_data(self):
        """Returns all input variables mapped to field IDs."""
        data = {}
        for field in self.schema:
            fid = field.get("id")
            data[fid] = self.get_field_value(fid)
        return data

    def validate_all(self):
        """Validates all form fields at once. Returns list of error messages."""
        errors = []
        for field in self.schema:
            fid = field.get("id")
            label = field.get("label")
            is_valid = self.validate_field(fid)
            if not is_valid:
                # Retrieve the error text
                err_text = self.fields_state[fid]["error_lbl"].cget("text")
                errors.append(f"{label}: {err_text}")
        return errors
