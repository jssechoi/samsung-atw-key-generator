# Samsung ATW Key Generator

A desktop GUI for creating X.509-related assets used with **Samsung ATW** (Authorized Testing Workshop): RSA private keys, certificate signing requests (CSRs), and self-signed certificates. Built with **Python**, **PySide6**, and **cryptography**—RSA key generation works without OpenSSL.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)

---

## Features

- **Private Key** – Generate RSA private keys (2048/4096 bit), optional AES-256 encryption
- **CSR** – Create certificate signing requests from an existing private key
- **Self-Signed Certificate** – Issue self-signed certificates (with or without CSR)
- **Key + CSR** – Generate a new key and CSR in one step

Output is organized under a `certificates/` folder (private keys, CSRs, self-signed certs, and combined key+CSR).

---

## Requirements

- **Python** 3.8 or later  
- **Windows** (primary; launcher script is `.bat`)

No OpenSSL installation is required for **private key generation**; other operations may call OpenSSL if available.

---

## Quick Start

### Option 1: Batch launcher (Windows, recommended)

1. Install [Python](https://www.python.org/downloads/) and ensure **“Add Python to PATH”** is checked.
2. Double‑click **`certificate_manager.bat`**.  
   - It will install dependencies (PySide6, cryptography) if needed, then start the app.

### Option 2: Command line

```bash
# Clone or download the repo, then:
cd samsung_atw_key_generator

# Install dependencies
pip install -r requirements.txt

# Run the app
python certificate_manager.py
```

On Windows you can also use the **Python Launcher**:

```cmd
py -m pip install -r requirements.txt
py certificate_manager.py
```

---

## Project structure

```
samsung_atw_key_generator/
├── certificate_manager.py   # Main GUI application
├── certificate_manager.bat  # Windows launcher (installs deps + runs app)
├── requirements.txt        # Python dependencies
├── README.md                # This file
├── CertificateManager.spec  # PyInstaller spec (optional standalone build)
└── certificates/            # Created at first run
    ├── private_keys/
    ├── csr_requests/
    ├── self_signed_certs/
    └── combined_keys_csr/
```

---

## Dependencies

| Package      | Purpose           |
|-------------|-------------------|
| PySide6     | Qt GUI            |
| cryptography| Keys, CSR, X.509  |

Install manually:

```bash
pip install -r requirements.txt
```

---

## Building a standalone executable (optional)

To build a single `.exe` with PyInstaller:

```bash
pip install pyinstaller
pyinstaller CertificateManager.spec
```

The executable will be under `dist/CertificateManager.exe`. No Python installation is required on the target machine; some features may still expect OpenSSL to be installed.

---

## Troubleshooting

| Issue | What to try |
|-------|-------------|
| **“Python not found”** when using the `.bat` | Install Python and check “Add Python to PATH”, or run `py certificate_manager.py` from a terminal. |
| **“No module named 'PySide6'”** | Run `pip install -r requirements.txt` or run the `.bat` once so it can install dependencies. |
| **CSR or certificate generation fails** | Ensure OpenSSL is installed and on `PATH` if the app uses it for those steps. |
| **Windows Defender / SmartScreen** | For the built `.exe`, you may need to use “More info” → “Run anyway” on first run. |

---

## License

See [LICENSE.txt](LICENSE.txt). For educational and development use; comply with applicable laws when using in production or commercial contexts.
