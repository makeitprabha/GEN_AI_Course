import os
import subprocess
import time
from datetime import datetime

import pyautogui
import pyperclip

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.6

NEWS_URL = "https://news.google.com"
COMMENT = "Daily Google News check"


def get_output_dir() -> str:
    """Return the 'output' subfolder inside the current script/working folder."""
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        base_dir = os.getcwd()

    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    return output_dir


def shortcut(key1: str, key2: str) -> None:
    """Press key1 + key2 reliably."""
    pyautogui.keyDown(key1)
    time.sleep(0.15)
    pyautogui.press(key2)
    time.sleep(0.15)
    pyautogui.keyUp(key1)


def open_single_excel_sheet() -> None:
    """Open Excel and focus a single blank sheet."""
    subprocess.Popen(["cmd", "/c", "start", "excel"])
    time.sleep(7)

    pyautogui.press("esc")
    time.sleep(0.5)

    w, h = pyautogui.size()
    pyautogui.click(int(w * 0.25), int(h * 0.35))
    time.sleep(0.4)


def open_chrome_and_copy() -> str:
    """Open new Chrome, go to https://news.google.com, and copy content."""
    subprocess.Popen(["cmd", "/c", "start", "chrome"])
    time.sleep(5)

    shortcut("ctrl", "l")
    time.sleep(0.3)
    pyautogui.write(NEWS_URL, interval=0.03)
    pyautogui.press("enter")
    time.sleep(6)

    pyperclip.copy("")
    w, h = pyautogui.size()
    pyautogui.click(int(w * 0.5), int(h * 0.45))
    time.sleep(0.5)

    shortcut("ctrl", "a")
    time.sleep(0.5)
    shortcut("ctrl", "c")
    time.sleep(0.8)

    text = " ".join(pyperclip.paste().split())
    if len(text) > 30000:
        text = text[:30000]

    print(f"Copied characters: {len(text)}")
    return text if text else "No content copied"


def replace_text_in_focused_field(text: str) -> None:
    """Clear the active box and enter `text` via clipboard + direct typing fallback."""
    shortcut("ctrl", "a")
    time.sleep(0.2)
    pyautogui.press("backspace")
    time.sleep(0.2)

    pyperclip.copy(text)
    time.sleep(0.25)
    shortcut("ctrl", "v")
    time.sleep(0.35)

    if pyperclip.paste() != text:
        pyautogui.write(text, interval=0.02)
        time.sleep(0.25)


def click_save_button() -> None:
    """Trigger Save via Alt+S and click the Save button in the Save As dialog."""
    shortcut("alt", "s")
    time.sleep(0.4)

    # Fallback click on the Save button (lower-right area of the Save As dialog)
    w, h = pyautogui.size()
    pyautogui.click(int(w * 0.77), int(h * 0.94))
    time.sleep(0.5)


def save_in_folder_via_save_as(folder_path: str, excel_filename: str) -> None:
    """Change file name first, open `output` via address bar, then click Save."""
    os.makedirs(folder_path, exist_ok=True)
    abs_folder = os.path.abspath(folder_path)
    target_excel = os.path.join(abs_folder, excel_filename)
    if os.path.exists(target_excel):
        os.remove(target_excel)

    # Open Save As dialog
    pyautogui.press("f12")
    time.sleep(2.5)

    # 1. Change file name first (where initial focus usually sits)
    replace_text_in_focused_field(excel_filename)
    time.sleep(0.3)

    # 2. Move to the address bar (Alt+D), enter path up to 'output', and open it
    shortcut("alt", "d")
    time.sleep(0.4)
    replace_text_in_focused_field(abs_folder)
    pyautogui.press("enter")
    time.sleep(2.2)

    pyautogui.press("esc")
    time.sleep(0.25)

    # 3. Click Save to save the file inside the opened `output` folder
    click_save_button()
    time.sleep(2.5)


def close_excel() -> None:
    """Close the active Excel window cleanly after saving and taking the screenshot."""
    time.sleep(0.8)
    shortcut("alt", "f4")
    time.sleep(1.0)
    pyautogui.press("enter")
    time.sleep(1.0)


def open_excel_and_save(
    timestamp_str: str,
    fetched_data: str,
    comment: str,
    output_dir: str,
    excel_filename: str,
    screenshot_path: str,
) -> None:
    """Enter one row in Excel, save xlsx, capture screenshot, and close Excel."""
    open_single_excel_sheet()

    values = [timestamp_str, fetched_data, comment]
    for idx, val in enumerate(values):
        pyperclip.copy(val)
        time.sleep(0.2)
        shortcut("ctrl", "v")
        time.sleep(0.4)
        if idx < len(values) - 1:
            pyautogui.press("tab")
        else:
            pyautogui.press("enter")
        time.sleep(0.3)

    time.sleep(1)
    save_in_folder_via_save_as(output_dir, excel_filename)

    if os.path.exists(screenshot_path):
        os.remove(screenshot_path)

    # Capture screenshot of the saved Excel sheet before closing
    pyautogui.screenshot().save(screenshot_path)
    time.sleep(1)
    close_excel()


def main() -> None:
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S")

    output_dir = get_output_dir()
    excel_filename = f"daily_report_{date_str}.xlsx"
    excel_path = os.path.join(output_dir, excel_filename)
    screenshot_path = os.path.join(output_dir, f"daily_report_{date_str}.png")

    print("Output folder:", output_dir)
    print("Starting in 3 seconds... Move mouse to any corner to stop.")
    time.sleep(3)

    fetched_data = open_chrome_and_copy()
    open_excel_and_save(
        timestamp_str,
        fetched_data,
        COMMENT,
        output_dir,
        excel_filename,
        screenshot_path,
    )

    print("Excel path:", excel_path)
    print("Excel exists?:", os.path.exists(excel_path))
    print("Screenshot path:", screenshot_path)
    print("Screenshot exists?:", os.path.exists(screenshot_path))


if __name__ == "__main__":
    main()