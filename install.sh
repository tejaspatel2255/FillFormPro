#!/usr/bin/env bash

# FormFill Pro - Linux / macOS Installation Script
# Make sure to run this script as: chmod +x install.sh && ./install.sh

echo "================================================================="
echo "             FormFill Pro - Offline Installation Wizard          "
echo "================================================================="
echo

# Detect OS
OS_TYPE="$(uname -s)"

# Check Python 3 installation
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 could not be found. Please install Python 3.10+."
    exit 1
fi

# Print system dependency warnings/tips (for PyAudio)
echo "[INFO] PyAudio requires the 'PortAudio' system library to compile."
if [ "$OS_TYPE" = "Linux" ]; then
    echo "[TIP] On Ubuntu/Debian, install dependencies by running:"
    echo "      sudo apt-get update && sudo apt-get install -y portaudio19-dev python3-pyaudio python3-dev build-essential"
    echo
elif [ "$OS_TYPE" = "Darwin" ]; then
    echo "[TIP] On macOS, install dependencies using Homebrew:"
    echo "      brew install portaudio"
    echo
fi

read -p "Do you have these system dependencies installed? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "[WARN] Continuing, but PyAudio installation might fail if dependencies are missing."
fi

# Create Virtual Environment
echo "[INFO] Creating virtual environment (.venv)..."
python3 -m venv .venv
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to create virtual environment."
    exit 1
fi

# Activate Virtual Environment
echo "[INFO] Activating virtual environment..."
source .venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to activate virtual environment."
    exit 1
fi

# Upgrade Pip
echo "[INFO] Upgrading pip..."
python3 -m pip install --upgrade pip

# Install Requirements
echo "[INFO] Installing required dependencies..."
python3 -m pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install Python dependencies from requirements.txt."
    exit 1
fi

# Create Directories
echo "[INFO] Creating application directories..."
mkdir -p data/exports data/receipts data/models data/schemas

# Create run.sh for convenience
echo "[INFO] Creating run.sh script..."
cat << 'EOF' > run.sh
#!/usr/bin/env bash
source .venv/bin/activate
python3 app.py
EOF
chmod +x run.sh

echo "================================================================="
echo "          FormFill Pro Setup Completed Successfully!"
echo "================================================================="
echo
echo "To run the application:"
echo "  1. Activate virtual environment:  source .venv/bin/activate"
echo "  2. Start FormFill Pro:            python3 app.py"
echo
echo "Alternatively, you can run: ./run.sh"
echo
