import os
import sys
import threading
import json
import pyaudio
import configparser
from vosk import Model, KaldiRecognizer

class VoiceHandler:
    """Handles offline speech-to-text transcription via Vosk and PyAudio."""
    def __init__(self, model_path=None, language="english"):
        self.language = language.lower()
        self.model_path = model_path
        
        # Load configuration file if present to resolve paths
        config = configparser.ConfigParser()
        config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.ini")
        has_config = os.path.exists(config_file)
        if has_config:
            try:
                config.read(config_file)
            except Exception:
                has_config = False

        # Determine active model path based on language config
        if not self.model_path:
            if self.language == "hindi" and has_config:
                self.model_path = config.get("PATHS", "hindi_model_path", fallback=None)
            
            # Default to English (scan large -> medium -> small)
            if not self.model_path:
                config_models_dir = config.get("PATHS", "models_dir", fallback="data/models") if has_config else "data/models"
                
                paths_to_check = [
                    os.path.join(config_models_dir, "vosk_model_large"),
                    os.path.join(config_models_dir, "vosk_model_medium"),
                    os.path.join(config_models_dir, "vosk_model_small"),
                    "data/models/vosk_model_large",
                    "data/models/vosk_model_medium",
                    "data/models/vosk_model_small",
                    "models/vosk_model_large",
                    "models/vosk_model_medium",
                    "models/vosk_model_small"
                ]
                for p in paths_to_check:
                    if os.path.exists(p):
                        self.model_path = p
                        break
                        
        # If still not resolved, set fallback path to medium, then small
        if not self.model_path:
            self.model_path = "data/models/vosk_model_medium"
            if not os.path.exists(self.model_path):
                self.model_path = "data/models/vosk_model_small"

        # Validate path exists on startup. If not, raise clean FileNotFoundError with download tips
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Vosk language model directory not found.\n\n"
                "Please download the English voice model and extract it to data/models.\n"
                "You can install it automatically by running:\n"
                "  python download_model.py\n\n"
                "And selecting the Medium (Recommended) or Large model for high accuracy."
            )

        # Read optional microphone device index override from config.ini
        self.device_index = None
        if has_config:
            try:
                if config.has_section("AUDIO"):
                    self.device_index = config.getint("AUDIO", "input_device_index", fallback=None)
            except Exception as e:
                print(f"[WARN] Failed to parse AUDIO section in config.ini: {e}")

        self.model = None
        self.recognizer = None
        self.listening = False
        self.thread = None
        self.pyaudio_instance = None
        self.stream = None

    def load_model(self):
        """Loads the Vosk Model into memory (lazily, to avoid freezing the app startup)."""
        if not self.model:
            try:
                self.model = Model(self.model_path)
                self.recognizer = KaldiRecognizer(self.model, 16000)
            except Exception as e:
                raise RuntimeError(f"Vosk model failed to initialize: {e}")

    def start_listening(self, callback_fn):
        """Starts capturing microphone audio in a background thread and transcribes speech."""
        if self.listening:
            return
            
        self.listening = True
        self.pyaudio_instance = pyaudio.PyAudio()

        # Log available devices to terminal for debugging
        try:
            print("\n=======================================================")
            print("[INFO] ENUMERATING MICROPHONE INPUT DEVICES:")
            info = self.pyaudio_instance.get_host_api_info_by_index(0)
            numdevices = info.get('deviceCount', 0)
            for i in range(0, numdevices):
                device_info = self.pyaudio_instance.get_device_info_by_host_api_device_index(0, i)
                if device_info.get('maxInputChannels', 0) > 0:
                    print(f"  - Device index {i}: '{device_info.get('name')}' (Channels: {device_info.get('maxInputChannels')})")
            
            # Print current selected device
            if self.device_index is not None:
                print(f"[INFO] Selected device index from config.ini: {self.device_index}")
            else:
                default_device = self.pyaudio_instance.get_default_input_device_info()
                print(f"[INFO] Selected default input device: '{default_device.get('name')}' (Index: {default_device.get('index')})")
            print(f"[INFO] Active Model: '{self.model_path}'")
            print("=======================================================\n")
        except Exception as e:
            print(f"[WARN] Failed to list audio devices: {e}")
        
        # Open audio stream
        try:
            self.stream = self.pyaudio_instance.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=self.device_index,
                frames_per_buffer=4000
            )
        except Exception as e:
            self.listening = False
            self._cleanup_audio()
            raise RuntimeError("Microphone could not be found or opened. Please check system sound inputs.") from e

        # Launch transcription in a daemon background thread so UI stays responsive
        self.thread = threading.Thread(target=self._transcribe_loop, args=(callback_fn,), daemon=True)
        self.thread.start()

    def stop_listening(self):
        """Signals the background recording thread to stop and clean up."""
        self.listening = False

    def _transcribe_loop(self, callback_fn):
        try:
            self.load_model()
            self.stream.start_stream()
            print("[INFO] Microphone listening active. Start speaking...")
            
            full_text = ""
            while self.listening:
                data = self.stream.read(4000, exception_on_overflow=False)
                if len(data) == 0:
                    break
                
                if self.recognizer.AcceptWaveform(data):
                    res = json.loads(self.recognizer.Result())
                    text = res.get("text", "")
                    if text:
                        print(f"  [Voice Recognized]: {text}")
                        full_text += " " + text
                else:
                    # Log partial results in console to verify mic is capturing active waveforms
                    partial = json.loads(self.recognizer.PartialResult())
                    p_text = partial.get("partial", "")
                    if p_text:
                        print(f"  [Hearing...]: {p_text}\r", end="")
            
            # Fetch final remaining words
            final_res = json.loads(self.recognizer.FinalResult())
            text = final_res.get("text", "")
            if text:
                print(f"  [Voice Recognized]: {text}")
                full_text += " " + text
                
            full_text = full_text.strip()
            print(f"\n[INFO] Dictation finished. Captured text: '{full_text}'")
            
            # Invoke UI callback function in the main thread (managed by UI)
            callback_fn(full_text)
            
        except Exception as e:
            print(f"\n[ERROR] Voice transcript loop crashed: {e}")
            callback_fn(None) # Return None to indicate failure
        finally:
            self._cleanup_audio()

    def _cleanup_audio(self):
        """Closes microphone streams and terminates PyAudio safely."""
        try:
            if self.stream:
                if self.stream.is_active():
                    self.stream.stop_stream()
                self.stream.close()
                self.stream = None
        except Exception:
            pass
            
        try:
            if self.pyaudio_instance:
                self.pyaudio_instance.terminate()
                self.pyaudio_instance = None
        except Exception:
            pass
