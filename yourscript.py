import time
import os
import sys
import threading
import shutil
import win32com.client  # for creating .lnk shortcut
import win32api
import win32con
from PIL import ImageGrab
import win32gui
import psutil

# ==================== CONFIG ====================
BASE_FOLDER = r"C:\Program Files\MyLogger"
save_path     = os.path.join(BASE_FOLDER, "Screenshots")
log_file      = os.path.join(BASE_FOLDER, "activity_log.txt")
key_log_file  = os.path.join(BASE_FOLDER, "key_log.txt")

SCRIPT_NAME   = "my_personal_logger.py"           # <--- CHANGE THIS to your actual filename
SCRIPT_PATH   = os.path.abspath(sys.argv[0])      # full path to this running script

# Windows that are "the desktop" and should never count as fullscreen apps
SHELL_CLASSES = {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd"}

# Numpad virtual-key codes (only sent while NumLock is ON)
NUMPAD_DIGITS = {
    96: '0', 97: '1', 98: '2', 99: '3', 100: '4',
    101: '5', 102: '6', 103: '7', 104: '8', 105: '9',
}
NUMPAD_SYMBOLS = {
    106: 'numpad*', 107: 'numpad+', 109: 'numpad-',
    110: 'numpad.', 111: 'numpad/',
}

# ==================== AUTO-START SETUP ====================
def setup_auto_start():
    """One-time: create .bat + shortcut in Startup folder"""
    try:
        startup_folder = os.path.join(
            os.getenv('APPDATA'),
            r"Microsoft\Windows\Start Menu\Programs\Startup"
        )

        bat_file = os.path.join(BASE_FOLDER, "run_logger.bat")
        shortcut_file = os.path.join(startup_folder, "MyLogger.lnk")

        # Skip if shortcut already exists
        if os.path.exists(shortcut_file):
            return

        # 1. Create .bat file (runs with pythonw → no console window)
        pythonw_path = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        if not os.path.exists(pythonw_path):
            pythonw_path = "pythonw"  # fallback - assume in PATH

        bat_content = f'''@echo off
"{pythonw_path}" "{SCRIPT_PATH}"
'''

        with open(bat_file, "w", encoding="utf-8") as f:
            f.write(bat_content)

        # 2. Create shortcut to the .bat
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(shortcut_file)
        shortcut.Targetpath = bat_file
        shortcut.WorkingDirectory = BASE_FOLDER
        shortcut.Description = "Personal Activity Logger"
        shortcut.save()

        print("→ Auto-start with Windows has been ENABLED (shortcut created in Startup folder)")
        print(f"  Location: {shortcut_file}")

    except Exception as e:
        print("Could not setup auto-start:", e)
        print("→ You can do it manually: Win+R → shell:startup → put shortcut there")

# ==================== Create folders & files ====================
for path in [BASE_FOLDER, save_path]:
    if not os.path.exists(path):
        os.makedirs(path)

for file in [log_file, key_log_file]:
    if not os.path.exists(file):
        with open(file, "w", encoding="utf-8") as f:
            f.write("=== Logger Started ===\n")

# ==================== AUTO-START (runs only once / when missing) ====================
setup_auto_start()

# ==================== WINDOW / SCREENSHOT FUNCTIONS ====================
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

def is_fullscreen(hwnd):
    """True if hwnd is a real app window covering its whole monitor."""
    try:
        if not hwnd or not win32gui.IsWindow(hwnd):
            return False
        if not win32gui.IsWindowVisible(hwnd):
            return False
        if win32gui.IsIconic(hwnd):
            return False

        # Desktop / shell surfaces are not "games"
        if win32gui.GetClassName(hwnd) in SHELL_CLASSES:
            return False

        # Must actually be the foreground window
        if hwnd != win32gui.GetForegroundWindow():
            return False

        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
        if right - left <= 0 or bottom - top <= 0:
            return False

        # Does it cover the entire monitor it sits on?
        hmon = win32api.MonitorFromWindow(hwnd, win32con.MONITOR_DEFAULTTONEAREST)
        mleft, mtop, mright, mbottom = win32api.GetMonitorInfo(hmon)["Monitor"]

        return (left <= mleft and top <= mtop and right >= mright and bottom >= mbottom)
    except:
        return False

def take_screenshot():
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(save_path, f"{timestamp}.jpg")
    
    screenshot = ImageGrab.grab(all_screens=True)
    screenshot = screenshot.resize((1366, 768))
    screenshot.save(filename, "JPEG", quality=60)
    
    return timestamp, filename

# ==================== KEYLOGGER ====================
key_buffer   = ""            # holds the current sentence / word being typed
buffer_lock  = threading.Lock()
last_flush   = time.time()
MAX_BUFFER   = 120           # flush anyway if a "sentence" gets this long
IDLE_FLUSH   = 15            # seconds of typing inactivity → flush
paused       = False         # True while a fullscreen app (game) is in front

def flush_key_buffer():
    """Write the accumulated text as ONE line, then clear the buffer."""
    global key_buffer, last_flush

    with buffer_lock:
        text = key_buffer.strip()
        key_buffer = ""
        last_flush = time.time()

    if not text:
        return

    try:
        hwnd = get_active_window()
        title = get_window_title(hwnd)
        process = get_process_name(hwnd)

        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

        with open(key_log_file, "a", encoding="utf-8") as f:
            f.write(f"{timestamp} | {process} | {title} | {text}\n")

    except:
        pass

def on_press(key):
    global key_buffer, last_flush

    # Fullscreen app (game) in front → ignore keystrokes entirely
    if paused:
        return

    try:
        # Virtual-key code of the key (works for KeyCode and Key objects)
        vk = getattr(key, 'vk', None)
        if vk is None:
            try:
                vk = key.value.vk
            except:
                vk = None

        # Numpad digits → log them as plain numbers
        if vk in NUMPAD_DIGITS:
            with buffer_lock:
                key_buffer += NUMPAD_DIGITS[vk]
                too_long = len(key_buffer) >= MAX_BUFFER

            if too_long:
                flush_key_buffer()
            elif time.time() - last_flush > IDLE_FLUSH:
                flush_key_buffer()
            return

        # Numpad operators / decimal point → inline marker
        if vk in NUMPAD_SYMBOLS:
            with buffer_lock:
                key_buffer += f"[{NUMPAD_SYMBOLS[vk]}]"
            flush_key_buffer()
            return

        name = getattr(key, 'name', None)

        # Word / sentence boundaries
        if name == 'space':
            with buffer_lock:
                key_buffer += " "
            flush_key_buffer()
            return

        if name in ('enter', 'tab'):
            flush_key_buffer()
            return

        # Editing
        if name == 'backspace':
            with buffer_lock:
                key_buffer = key_buffer[:-1]
            return

        # Modifiers & arrows: ignore silently
        if name in ('shift', 'shift_r', 'ctrl', 'ctrl_r', 'alt', 'alt_r', 'alt_gr',
                    'caps_lock', 'cmd', 'cmd_r', 'up', 'down', 'left', 'right',
                    'home', 'end'):
            return

        # Other special keys → flush and mark them inline
        if name:
            with buffer_lock:
                key_buffer += f"[{name}]"
            flush_key_buffer()
            return

        # Normal characters
        ch = getattr(key, 'char', None)
        if not ch:
            return

        with buffer_lock:
            key_buffer += ch
            too_long = len(key_buffer) >= MAX_BUFFER

        if too_long:
            flush_key_buffer()
        elif time.time() - last_flush > IDLE_FLUSH:
            flush_key_buffer()

    except:
        pass

def start_keylogger():
    from pynput.keyboard import Listener
    with Listener(on_press=on_press) as listener:
        listener.join()

# ==================== MAIN ====================
if __name__ == "__main__":
    print("✅ Personal logger started (keys + screenshots on window change)")
    
    # Start keylogger in background
    key_thread = threading.Thread(target=start_keylogger, daemon=True)
    key_thread.start()

    last_window = None
    last_title = ""

    while True:
        try:
            hwnd = get_active_window()
            title = get_window_title(hwnd)
            process = get_process_name(hwnd)

            # ---- fullscreen / game detection ----
            full = is_fullscreen(hwnd)

            if full != paused:
                if full:
                    flush_key_buffer()   # close off the sentence before pausing
                    print(f"⏸ Keyboard logging PAUSED (fullscreen: {process} | {title})")
                else:
                    print("▶ Keyboard logging RESUMED")
                paused = full

            if hwnd != last_window or title != last_title:
                last_window = hwnd
                last_title = title

                if not paused:
                    flush_key_buffer()  # close off the sentence before switching context

                timestamp, filename = take_screenshot()
                
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(f"{timestamp} | {process} | {title} | SCREENSHOT: {os.path.basename(filename)}\n")
                
                print(f"📸 Captured: {process} | {title}")

            time.sleep(0.8)

        except Exception as e:
            time.sleep(2)
