import os
import tempfile
import time
import pyautogui
import pyperclip
from PIL import Image
import mss
from mcp.server.fastmcp import FastMCP

# Safety feature: moving mouse to top-left corner (0,0) aborts execution
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.2

mcp = FastMCP("desktop-control")

@mcp.tool()
def take_screenshot() -> str:
    """Takes a screenshot of the main screen, resizes to 1280px width, saves to temp PNG, and returns path and dimensions."""
    with mss.mss() as sct:
        monitor = sct.monitors[1] # Primary monitor
        sct_img = sct.grab(monitor)
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        
        width, height = img.size
        # Resize to 1280px width while keeping aspect ratio
        if width > 1280:
            new_height = int(height * (1280 / width))
            img = img.resize((1280, new_height), Image.Resampling.LANCZOS)
            width, height = 1280, new_height

        fd, path = tempfile.mkstemp(suffix=".png")
        os.close(fd)
        img.save(path, "PNG")
        return f"Path: {path} | Width: {width} | Height: {height}"

@mcp.tool()
def click_at(x: int, y: int, button: str = "left", double: bool = False) -> str:
    """Smoothly moves cursor to (x, y) and clicks."""
    pyautogui.moveTo(x, y, duration=0.3)
    if double:
        pyautogui.doubleClick(button=button)
    else:
        pyautogui.click(button=button)
    return f"Clicked at ({x}, {y}) with {button} button (double={double})"

@mcp.tool()
def move_cursor(x: int, y: int) -> str:
    """Moves cursor to coordinates (x, y)."""
    pyautogui.moveTo(x, y, duration=0.3)
    return f"Moved cursor to ({x}, {y})"

@mcp.tool()
def type_text(text: str, press_enter: bool = False) -> str:
    """Types text using clipboard paste (supports Cyrillic and special characters) and optionally presses Enter."""
    pyperclip.copy(text)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.1)
    if press_enter:
        pyautogui.press("enter")
    return f"Typed text via clipboard (length: {len(text)}, enter={press_enter})"

@mcp.tool()
def press_hotkey(keys: list[str]) -> str:
    """Presses a hotkey combination (e.g. ['ctrl', 'c'] or ['alt', 'tab'])."""
    pyautogui.hotkey(*keys)
    return f"Pressed hotkey: {'+'.join(keys)}"

if __name__ == "__main__":
    mcp.run()
