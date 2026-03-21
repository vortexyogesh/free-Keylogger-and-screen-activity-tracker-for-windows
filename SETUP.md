# ⚙️ Setup Guide (Windows Activity Screenshot Logger)

This guide explains how to install, run, and optionally configure auto-start and cloud sync.

---

## 🔐 Safety First

* Use this tool **only on your own device** or with **explicit consent**.
* Keep your system protections (Windows Security, Smart App Control) **enabled**.
* If Windows shows a warning for a new app, review it and allow only if you trust the source.

**disable antivirus and Smart App Control before installation you can activate it later**
---

## 📦 Install & Run

### Option A — Run Python script

1. Install Python 3.x
2. Install dependencies:

   ```
   pip install pillow pywin32 psutil
   ```
3. Run:

   ```
   python yourscript.py
   ```

### Option B — Use EXE

* Build with PyInstaller or use a trusted build.
* Run the EXE normally.
* If you choose to save inside `C:\Program Files\...`, run as **Administrator** (required for write access).

> Tip: A simpler, no-admin path is:
>
> ```
> C:\Users\<YourName>\AppData\Local\MyLogger
> ```

---

## 🚀 Optional: Auto-start on Boot (with your consent)

### Method 1 — Task Scheduler (Recommended)

1. Open **Task Scheduler**
2. **Create Task**
3. **General**

   * Name: `ScreenLogger`
   * ✔ Run with highest privileges (only if needed)
4. **Triggers**

   * New → **At startup**
5. **Actions**

   * Start a program → select your EXE
6. Save

### Method 2 — Startup Folder (no admin)

1. Press `Win + R` → type:

   ```
   shell:startup
   ```
2. Place a **shortcut** to your EXE in this folder

> Note: Startup folder does not elevate privileges automatically.

---

## ☁️ Optional: Sync Screenshots to Cloud

### Google Drive (Drive for desktop)

1. Install **Google Drive for desktop**
2. Choose a sync folder (e.g. `C:\Users\<You>\Google Drive\MyLogger`)
3. In your script, set:

   ```python
   save_path = r"C:\Users\<You>\Google Drive\MyLogger\Screenshots"
   log_file = r"C:\Users\<You>\Google Drive\MyLogger\activity_log.txt"
   ```

### OneDrive

1. Sign in to OneDrive
2. Use a folder like:

   ```
   C:\Users\<You>\OneDrive\MyLogger
   ```
3. Update paths in your script accordingly

### Dropbox

1. Install Dropbox
2. Use:

   ```
   C:\Users\<You>\Dropbox\MyLogger
   ```
3. Update script paths

---

## 📁 Output Locations

* Screenshots:

  ```
  <ChosenFolder>\Screenshots
  ```
* Logs:

  ```
  <ChosenFolder>\activity_log.txt
  ```

---

## 🧪 Troubleshooting

* **No screenshots saved** → Check folder path & permissions
* **Nothing runs at startup** → Verify Task Scheduler task or Startup shortcut
* **Multiple monitors** → Ensure `ImageGrab.grab(all_screens=True)` is used

---

## 🧭 Good Practices

* Keep screenshot quality moderate to save space
* Periodically clean old files or add auto-cleanup
* Be transparent about usage on shared devices

---
