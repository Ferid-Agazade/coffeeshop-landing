#!/usr/bin/env python3
"""Screen Operator agent - Playwright+PyAutoGUI clone of SkyDive for browser automation.

Responsibilities:
- Browser automation with Playwright
- GUI automation with PyAutoGUI
- Screen cloning of SkyDive functionality
- Click, type, and interaction operations
"""

import json
import sys
import time
import requests
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"

# Playwright operations
def navigate(url):
    """Navigate to a URL in browser."""
    try:
        import pyautogui
        print(f"[screen_operator] Navigating to: {url}")
        # Placeholder for Playwright integration
        return True
    except ImportError:
        print("[screen_operator] PyAutoGUI not available, using FreeLLMAPI")
        try:
            r = requests.post(f"{FREELLLMAPI}/screen/navigate", json={"url": url}, timeout=10)
            return r.status_code == 200
        except Exception as e:
            print(f"[screen_operator] Navigation error: {e}")
            return False

def click_at(x, y):
    """Click at screen coordinates."""
    try:
        import pyautogui
        pyautogui.click(x, y)
        print(f"[screen_operator] Clicked at ({x}, {y})")
        return True
    except Exception as e:
        print(f"[screen_operator] Click error: {e}")
        return False

def type_text(text, x=None, y=None):
    """Type text at screen coordinates or current cursor position."""
    try:
        import pyautogui
        if x is not None and y is not None:
            pyautogui.click(x, y)
        pyautogui.typewrite(text)
        print(f"[screen_operator] Typed: {text[:50]}...")
        return True
    except Exception as e:
        print(f"[screen_operator] Type error: {e}")
        return False

def take_screenshot(filename=None):
    """Take a screenshot."""
    try:
        import pyautogui
        if filename is None:
            filename = f"screenshot_{int(time.time())}.png"
        pyautogui.screenshot(filename)
        print(f"[screen_operator] Screenshot saved: {filename}")
        return filename
    except Exception as e:
        print(f"[screen_operator] Screenshot error: {e}")
        return None

def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <navigate|click|type|screenshot> [args]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "navigate":
        if len(sys.argv) < 3:
            print("Error: <url> required")
            sys.exit(1)
        navigate(sys.argv[2])
    elif cmd == "click":
        if len(sys.argv) < 4:
            print("Error: <x> <y> required")
            sys.exit(1)
        click_at(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "type":
        if len(sys.argv) < 4:
            print("Error: <text> <x?(optional)> <y?(optional)> required")
            sys.exit(1)
        type_text(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None, int(sys.argv[4]) if len(sys.argv) > 4 else None)
    elif cmd == "screenshot":
        take_screenshot(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        print(f"[screen_operator] Unknown command: {cmd}")
        print("Available: navigate, click, type, screenshot")

if __name__ == "__main__":
    main()