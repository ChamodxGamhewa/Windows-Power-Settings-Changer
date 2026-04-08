# Windows Power Settings Changer

A modern, fast, and minimalist Windows desktop application that lets you easily manage your system's hardware power settings. Built using Python and the PySide6 framework.

## 🚀 Features

- **Modern UI**: Clean and minimal interface built with Qt (PySide6)
- **Easy Management**: Manage actions for your hardware buttons in one place:
  - When you press the Power button
  - When you press the Sleep button
  - When you close the Lid
- **Battery vs Plugged In Profiles**: Supports defining different behaviors depending on whether your device is on battery or plugged in.
- **Native Integration**: Applies changes instantaneously using native Windows `powercfg` backend calls. No restarting required!

## 📸 Overview
![Application Screenshot](gui.png)

## 📦 Download

If you need to find out the executable file please check the releases page. 
You can run the application directly without installing Python by downloading the standalone executable.

1. Download **`gui.exe`**
2. Run the application (Administrator privileges recommended to write hardware configurations successfully).

---

## 🛠️ Developer Setup

If you prefer to run the application from source or want to modify it, follow these steps:

### Prerequisites

- Windows Operating System
- Python 3.10+
- `pip` package manager

### 1. Installation

Clone this repository and install the dependencies.

```bash
git clone https://github.com/your-username/windows-power-settings-changer.git
cd windows-power-settings-changer

# Install dependencies
pip install PySide6
```

### 2. Running From Source

```bash
python gui.py
```

## ⚠️ Notes

- The application uses `powercfg` internally to apply power capabilities across Windows' default `SCHEME_CURRENT`. These operations require proper Windows permissions. 
- Some systems (like those supporting Modern Standby) may not natively support every sleep setting.

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
