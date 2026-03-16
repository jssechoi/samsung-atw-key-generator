# 🔐 Certificate Manager – Standalone Build

## 🎯 **What This Build Is**

✅ **No Python required** – Run the app without installing Python  
✅ **No package install** – All dependencies are bundled  
✅ **Single file** – One `CertificateManager.exe` for all features  
✅ **Windows** – Runs on Windows 10/11  

## 🚀 **How to Run**

### **Option 1: Double-click (easiest)**
1. Double-click `CertificateManager.exe`
2. The app will start

### **Option 2: From command prompt**
```cmd
cd "path_to_program_folder"
CertificateManager.exe
```

## 📁 **File Layout**

```
📦 CertificateManager/
├── 🎯 CertificateManager.exe     ← Main executable (~48MB)
├── 📖 DEPLOYMENT_README.md       ← This file
├── 📋 LICENSE.txt                ← License
└── 📁 certificates/              ← Generated certs (created on first run)
    ├── 📁 private_keys/          ← Private keys
    ├── 📁 csr_requests/          ← CSR requests
    ├── 📁 self_signed_certs/     ← Self-signed certificates
    └── 📁 combined_keys_csr/     ← Key + CSR combined output
```

## 🔧 **System Requirements**

- **OS**: Windows 10/11 (64-bit)
- **RAM**: 4GB minimum (8GB recommended)
- **Disk**: At least 100MB free
- **Other**: OpenSSL must be installed for some certificate operations

## ⚠️ **Notes**

1. **Windows Defender** may warn on first run. This is common for unsigned executables. Use "More info" → "Run anyway" if you trust the build.

2. **OpenSSL**: Some features (e.g. CSR, self-signed cert) may require OpenSSL:
   - [OpenSSL for Windows](https://slproweb.com/products/Win32OpenSSL.html), or
   - Chocolatey: `choco install openssl`

3. **Admin rights**: You may need administrator rights to write to certain folders.

## 🆚 **Standalone vs Source Version**

| Item           | Source version   | Standalone build   |
|----------------|------------------|---------------------|
| **Python**     | Required         | Not required        |
| **Packages**   | Required         | Bundled             |
| **Size**       | Small            | ~48MB               |
| **Speed**      | Faster           | Slightly slower     |
| **Editable**   | Yes              | No                  |
| **Portable**   | No               | Yes                 |

## 🎉 **Benefits**

- **Run immediately** – No install steps
- **Portable** – Copy to USB or another PC
- **Stable** – No dependency conflicts

## 📞 **Troubleshooting**

### **App does not start**
1. If blocked by Windows Defender → "More info" → "Run anyway"
2. Try "Run as administrator"
3. Add an exception in your antivirus if needed

### **Certificate generation errors**
1. Confirm OpenSSL is installed and on PATH
2. Check write permissions for the output folder
3. Try running as administrator

## 📄 **License**

This program is for educational and development use. For commercial use, comply with applicable laws.

---

**🎯 For the source/developer version, use `certificate_manager.py`.**
