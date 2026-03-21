import time
import os
from PIL import ImageGrab
import win32gui
import psutil

# Save paths
save_path = r"C:\Program Files\MyLogger\Screenshots"
log_file = r"C:\Program Files\MyLogger\activity_log.txt"

# Create folder if not exists
if not os.path.exists(save_path):
    os.makedirs(save_path)

last_window = None
last_title = ""

def get_active_window():
    return win32gui.GetForegroundWindow()

def get_window_title(hwnd):
    return win32gui.GetWindowText(hwnd)

def get_process_name(hwnd):
    try:
        _, pid = win32gui.GetWindowThreadProcessId(hwnd)
        return psutil.Process(pid).name()
    except:
        return "Unknown"

while True:
    try:
        hwnd = get_active_window()
        title = get_window_title(hwnd)
        process = get_process_name(hwnd)

        # Detect change (window OR title/URL)
        if hwnd != last_window or title != last_title:
            last_window = hwnd
            last_title = title

            timestamp = time.strftime("%Y%m%d_%H%M%S")

            # File path
            filename = os.path.join(save_path, f"{timestamp}.jpg")

            # 📸 Capture ALL monitors
            screenshot = ImageGrab.grab(all_screens=True)

            # Medium quality (balanced)
            screenshot = screenshot.resize((1366, 768))
            screenshot.save(filename, "JPEG", quality=60)

            # 🧾 Log activity
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(f"{timestamp} | {process} | {title}\n")

            print(f"Captured: {process} | {title}")

        time.sleep(1)

    except Exception as e:
        print("Error:", e)
        time.sleep(2)