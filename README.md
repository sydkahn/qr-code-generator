# QR Code Generator

A desktop application that creates QR codes from plain text, website URLs, Wi-Fi network credentials, and contact details. The generated QR code is shown in a live preview window and can be saved as a PNG image.

## Features

| Content type | What it encodes |
|--------------|-----------------|
| **Plain text** | Any free-form text |
| **Website URL** | Web link (adds `https://` automatically if missing) |
| **Wi-Fi network** | SSID, password, and security type (WPA/WEP/no password) using the standard `WIFI:` format recognized by iOS and Android |
| **Contact** | Name, street address, city, state, ZIP, phone, and email encoded as a standard **vCard 3.0** (`BEGIN:VCARD ... END:VCARD`) that phones can import directly |

## Screenshots

| Main window | Wi-Fi setup | Contact setup |
|-------------|-------------|---------------|
| ![Main window](Screenshots/Screenshot%202026-12-02%20065111.png) | ![Wi-Fi screen](Screenshots/WiFi%20screen.png) | ![Contact screen](Screenshots/Address%20Screen.png) |

## Download

A pre-built standalone Windows executable is available:

**`dist/QR Code Generator.exe`** (~27 MB)

No Python installation is required — just double-click and run.

> **Note:** Because this repository contains a large binary, you may want to use [Git LFS](https://git-lfs.github.com/) for the `.exe` file, or attach it as a [GitHub Release](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) asset instead of committing it directly to the repo.

## Usage

### From source (Python)

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/qr-code-generator.git
cd qr-code-generator

# Install dependencies
pip install -r requirements.txt

# Run the GUI
python qr_gui.py
```

### Standalone executable

1. Download `QR Code Generator.exe` from the `dist/` folder (or GitHub Releases).
2. Double-click to launch.
3. Select a content type with the radio buttons.
4. Fill in the fields.
5. Click **Generate QR code** to preview it.
6. Click **Save PNG...** to export the QR code image.

## Project structure

```
qr-code-generator/
├── qr_gui.py              # Python GUI application (Tkinter)
├── requirements.txt       # Python dependencies
├── QR Code Generator.spec # PyInstaller build configuration
├── README.md              # This file
├── .gitignore             # Git ignore rules
├── dist/                  # Built standalone executable
│   └── QR Code Generator.exe
├── build/                 # PyInstaller temporary build files
└── node_modules/          # (legacy Node.js CLI files, optional)
```

## Building the executable yourself

If you want to rebuild the standalone `.exe` from source:

```bash
# Install PyInstaller
pip install pyinstaller

# Build a single-file, windowed executable
python -m PyInstaller --onefile --windowed --name "QR Code Generator" qr_gui.py --clean

# The output is in dist/QR Code Generator.exe
```

## Requirements

- **Python:** 3.10 or newer
- **Python packages:** `qrcode[pil]`, `Pillow`
- **To build the exe:** `pyinstaller`

Install all Python dependencies with:

```bash
pip install -r requirements.txt
```

## License

This project is provided as-is. Feel free to modify and distribute it.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m "Add your feature"`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

## Contact

Questions or suggestions? Open an issue on GitHub.
