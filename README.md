# 📋 FormFill Pro

FormFill Pro is a **100% offline, medical-grade census and field data collection desktop application** built in Python. Designed for field workers operating in remote or low-connectivity environments, it offers instant response times, speech-to-text dictation, and structured PDF clinical receipt generation without sending any packet over the internet.

---

## ✨ Features

- **🚀 Animated Splash Screen**: A beautiful navy-and-teal animated startup sequence that checks hardware and environment ready states.
- **🎙️ Offline Speech-to-Text**: Dictate notes directly into text area fields using the **Vosk** engine powered by **PyAudio** in background worker threads (100% offline, zero cloud API cost).
- **📦 Dynamic Form Rendering**: Custom-rendered form engines built dynamically from standard JSON schemas, supporting text validation (Aadhaar, contact numbers), range limits (Age), custom checkboxes, dropdowns, and date selectors.
- **🎨 Premium CustomTkinter Theme**: Modern clinical aesthetic featuring a Deep Navy (`#0A1628`) base theme, Electric Teal (`#00C9B1`) accents, and sleek UI micro-animations (such as pulsing borders during voice recording).
- **🔒 Offline Patient PII Safety**: Locally stored database exports (CSV/JSON) and receipt PDFs that are automatically ignored by Git to avoid accidental public health leaks.
- **⚙️ Custom Hardware Config**: Simple overrides for printer name and microphone device indexes inside a local `config.ini`.

---

## 🛠️ Tech Stack & Dependencies

- **Core**: Python 3.13
- **GUI Shell**: CustomTkinter
- **Date Inputs**: tkcalendar (uses standard Tkinter date frames)
- **Speech Decoding**: Vosk API
- **Audio Capture**: PyAudio
- **HTTP/Downloader**: requests + tqdm (only for downloading models initially)

---

## 📥 Installation & Setup

### 1. Clone & Initialize Environment
```powershell
# Clone the repository
git clone https://github.com/your-username/FormFillPro.git
cd FormFillPro

# Create and activate python virtual environment
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install Required Packages
```powershell
pip install -r requirements.txt
```
> [!NOTE]
> If you encounter compilation errors while installing `pyaudio` on Windows, make sure you have the "Desktop development with C++" workload installed via the Visual Studio Installer, or download a pre-compiled `.whl` wheel for your Python version.

### 3. Download the Speech-to-Text Model
Run the interactive model downloader to select and install your offline language model:
```powershell
python download_model.py
```
**Model Options Available:**
- **[1] Small Model (39 MB)**: Extremely fast loading, designed for low-power devices.
- **[2] Medium Model (128 MB) [Recommended]**: The perfect balance. Offers high accuracy, instant loading, and only uses ~250MB RAM.
- **[3] Large Model (1.8 GB)**: Medical-grade transcription precision. Uses ~2GB RAM and takes 5-10 seconds to load on first click.

---

## 🚀 Running the Application

Double-click `run.bat` or run the following command in your terminal:
```powershell
.\run.bat
```

---

## 🎙️ Microphone Troubleshooting (Audio Configuration)

If clicking the **"🎙️ Speak"** button results in silence or fails to type, your system's default input device may be set to a virtual or disabled driver.

1. Click **"🎙️ Speak"** once in the app.
2. Observe the terminal console output under `ENUMERATING MICROPHONE INPUT DEVICES`. It will print a list of all detected microphone drivers and their indexes.
3. Open `config.ini` in a text editor:
   ```ini
   [AUDIO]
   # Set the correct index corresponding to your hardware microphone (e.g. 1)
   input_device_index = 1
   ```
4. Save the file and restart the application.

---

## 📂 Project Structure

```text
FormFillPro/
│
├── data/
│   ├── exports/        # Captured patient data (CSV / JSON) [GIT IGNORED]
│   ├── receipts/       # Clinical PDF receipts [GIT IGNORED]
│   ├── models/         # Vosk language models [GIT IGNORED]
│   └── schemas/        # Form blueprints (health_intake.json)
│
├── ui/
│   ├── theme.py        # Color palette & font constants
│   ├── sidebar.py      # Sidebar navigation controls
│   ├── header.py       # Progress and complete workflows
│   ├── footer.py       # Offline and Session indicators
│   └── form_renderer.py# Dynamic form rendering & validation engine
│
├── app.py              # Main CustomTkinter shell & splash coordinator
├── voice_handler.py    # Multi-threaded Vosk and PyAudio controller
├── download_model.py   # Interactive model downloader
├── requirements.txt    # Project dependencies list
└── config.ini          # Device and path configurations
```
