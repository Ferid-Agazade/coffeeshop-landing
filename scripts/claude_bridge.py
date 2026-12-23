#!/usr/bin/env python3
"""
Claude Code bridge for headless invocation via `claude -p`.

Provides:
- Automatic FreeLLMAPI / local proxy check on port 8089
- Runtime timeout enforcement
- Parallel launch blocking via lock file .claude_bridge.lock
- Brief log written to logs/claude_bridge.log

Usage:
    python scripts/claude_bridge.py --prompt "your prompt here" --dry-run
    python scripts/claude_bridge.py --prompt "your prompt here"
"""

import argparse
import asyncio
import json
import os
import signal
import subprocess
import sys
import time
import threading
import msvcrt
from pathlib import Path
from typing import Optional


# --- Project root ---
ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = ROOT / "logs" / "claude_bridge.log"
LOCK_FILE = ROOT / ".claude_bridge.lock"
FREELLLMAPI_EXE = "FreeLLMAPI.exe"
FREELLLMAPI_PROXY_PORT = 8089
MAX_RUNTIME_SECONDS = 300  # 5 minute timeout


def _log(msg: str) -> None:
    """Write a timestamped message to the bridge log."""
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass


def _acquire_lock() -> bool:
    """Acquire exclusive lock to prevent parallel Claude Code windows.
    Returns True if lock acquired, False if another instance is running."""
    try:
        LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
        # Remove stale lock if the process that held it is dead
        if LOCK_FILE.exists():
            try:
                pid_str = LOCK_FILE.read_text(encoding="utf-8").strip()
                if pid_str:
                    stale_pid = int(pid_str)
                    # On Windows, check process existence
                    import ctypes
                    handle = ctypes.windll.kernel32.OpenProcess(1, False, stale_pid)
                    if handle:
                        ctypes.windll.kernel32.CloseHandle(handle)
                        return False  # still running
            except Exception:
                try:
                    LOCK_FILE.unlink()
                except Exception:
                    pass

        # Create lock file with current PID
        fd = os.open(str(LOCK_FILE), os.O_CREAT | os.O_RDWR | os.O_TRUNC, 0o644)
        os.write(fd, str(os.getpid()).encode("utf-8"))
        # Use msvcrt.locking on Windows
        if hasattr(msvcrt, "locking"):
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except (OSError, IOError) as e:
        _log(f"Could not acquire lock: {e}")
        return False


def _release_lock() -> None:
    """Release the lock file."""
    try:
        if LOCK_FILE.exists():
            fd = os.open(str(LOCK_FILE), os.O_RDONLY)
            try:
                if hasattr(msvcrt, "locking"):
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fd, fcntl.LOCK_UN)
            except Exception:
                pass
            os.close(fd)
            try:
                LOCK_FILE.unlink()
            except Exception:
                pass
    except Exception as e:
        _log(f"Could not release lock: {e}")


def _check_freellmapi() -> bool:
    """Check if FreeLLMAPI.exe is available or local proxy on port 8089 is reachable."""
    # Check if proxy is reachable on port 8089
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.5)
        result = s.connect_ex(("127.0.0.1", FREELLLMAPI_PROXY_PORT))
        s.close()
        if result == 0:
            return True
    except Exception:
        pass

    return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Claude Code headless bridge - invoke claude -p with safety features"
    )
    parser.add_argument(
        "--prompt", "-p",
        required=True,
        help="Prompt text to pass to Claude Code"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Check availability, do not actually run Claude Code"
    )
    parser.add_argument(
        "--timeout", "-t",
        type=int,
        default=MAX_RUNTIME_SECONDS,
        help=f"Maximum runtime in seconds (default: {MAX_RUNTIME_SECONDS})"
    )
    parser.add_argument(
        "--no-check-freellmapi",
        action="store_true",
        help="Skip FreeLLMAPI/proxy availability check"
    )
    args = parser.parse_args()

    prompt_text = args.prompt
    dry_run = args.dry_run
    timeout = args.timeout
    skip_freellmapi = args.no_check_freellmapi

    _log(f"Claude Bridge starting. Prompt length: {len(prompt_text)} chars")

    # 1. Check FreeLLMAPI / proxy availability
    if not skip_freellmapi:
        if not _check_freellmapi():
            _log("WARNING: No proxy on port 8089")
            print("ERROR: No local proxy on port 8089 available.")
            return 1

    # 2. Acquire lock
    if not _acquire_lock():
        _log("ERROR: Another Claude Code instance is already running")
        print("ERROR: Another Claude Code instance is already running.")
        return 1

    try:
        if dry_run:
            _log("DRY RUN: Success")
            print("DRY RUN: Success")
            _release_lock()
            return 0

        # 3. Run Claude
        cmd = ["claude", "-p", prompt_text]
        _log(f"Running: {' '.join(cmd)}")

        start_time = time.time()
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(ROOT)
        )

        _log(f"Finished in {time.time() - start_time:.1f}s, rc={result.returncode}")
        print(result.stdout)
        print(result.stderr, file=sys.stderr)

        _release_lock()
        return result.returncode

    except subprocess.TimeoutExpired:
        _log("TIMEOUT")
        print("TIMEOUT")
        _release_lock()
        return 1
    except Exception as e:
        _log(f"ERROR: {e}")
        print(f"ERROR: {e}")
        _release_lock()
        return 1


if __name__ == "__main__":
    sys.exit(main())