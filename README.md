# free-Keylogger-and-screen-activity-tracker-for-windows
A lightweight Windows tool that automatically captures screenshots whenever the active window or browser URL changes.
# 🖥️ Windows Activity Screenshot Logger

A lightweight Windows tool that automatically captures screenshots whenever the active window or browser URL changes.

This project is designed for personal productivity tracking, workflow monitoring, and activity logging on your own system.

---

## 🚀 Features

* 📸 Automatic screenshot on window change
* 🌐 Detects browser URL/title changes
* 🖥️ Captures all monitors (multi-display support)
* 📉 Optimized medium-quality screenshots (balanced size & clarity)
* 🧾 Logs active application and window title
* ⚡ Lightweight and runs in background

---

## 📁 Output

* Screenshots saved in:

  ```
  C:\Program Files\MyLogger\Screenshots
  ```
* Activity logs:

  ```
  C:\Program Files\MyLogger\activity_log.txt
  ```

---

## 🛠️ Requirements

* Python 3.x
* Windows OS

### Install dependencies:

```
pip install pillow pywin32 psutil
```

---

## ▶️ How to Run

1. Clone the repository
2. Install dependencies
3. Run the script:

```
python yourscript.py
```

---

## 📦 Build EXE

```
pip install pyinstaller
pyinstaller --onefile --noconsole --hidden-import=psutil yourscript.py
```

---

## ⚙️ How It Works

* Detects active window using Windows API
* Compares current and previous window/title
* Triggers screenshot when change is detected
* Saves compressed image and logs activity

---

## ⚠️ Disclaimer

This tool is intended for **personal use only**.
Do not use it to monitor others without their knowledge or consent.

---

## 💡 Future Improvements

* System tray UI
* Start/Stop controls
* Auto-delete old screenshots
* Activity dashboard
* Cloud backup integration

---

## 📄 License

MIT License
