"""MCP bridge for Army of 31 agents - provides 4 tools for Claude Code integration.

This lightweight MCP server runs over stdio JSON-RPC and exposes:
- army_status(): status of all 31 agents and last errors
- army_run(targets: str, act: bool = False): run one or more agents
- army_deploy_site(site_slug: str): safe deploy via scripts/deploy_site.py
- army_notify(text: str): send report to Telegram via scripts/notify_telegram.py
"""

import json
import os
import sys
import time
import select
import msvcrt
from pathlib import Path
from typing import Any


# --- Project root ---
ROOT = Path(__file__).resolve().parents[1]
AGENT_ARMY = ROOT / "agent_army"
SCRIPTS = ROOT / "scripts"
LOGS_DIR = ROOT / "logs"


def _read_agents_status() -> dict:
    """Read current status of all agents from the army orchestrator."""
    try:
        import subprocess
        result = os.popen("python -m agent_army.orchestrator list").read()
        lines = [l.strip() for l in result.strip().split("\n") if l.strip()]
        agents = {}
        for line in lines:
            # Format: "1 agent_01_showcase.py"
            parts = line.split(" ", 1)
            if len(parts) == 2:
                idx, name = parts
                agents[name] = {"index": int(idx), "status": "unknown", "last_error": ""}
        return agents
    except Exception as e:
        return {"error": str(e)}


def _run_agents(targets: str, act: bool = False) -> dict:
    """Run specified agents and return results."""
    try:
        cmd = ["python", "-m", "agent_army.orchestrator"]
        if act:
            cmd.append("--act")
        if targets.lower() == "all":
            cmd.append("all")
        else:
            cmd.extend(targets.split(","))

        import subprocess
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=120, cwd=ROOT
        )
        output = result.stdout + result.stderr
        return {"output": output, "returncode": result.returncode}
    except subprocess.TimeoutExpired:
        return {"output": "TIMEOUT after 120s", "returncode": -1}
    except Exception as e:
        return {"output": str(e), "returncode": -1}


def _deploy_site(site_slug: str) -> dict:
    """Deploy a site via scripts/deploy_site.py."""
    try:
        project_path = SCRIPTS / ".." / "sites_workspace" / site_slug
        if not project_path.exists():
            return {"error": f"Site not found: {site_slug}", "returncode": -1}

        # Use deploy_site.py with minimal args
        cmd = [
            sys.executable, str(SCRIPTS / "deploy_site.py"),
            site_slug,
            "--github-token", os.environ.get("GITHUB_TOKEN", ""),
            "--github-username", os.environ.get("GITHUB_USERNAME", ""),
        ]
        import subprocess
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=120, cwd=ROOT
        )
        output = result.stdout + result.stderr
        return {"output": output, "returncode": result.returncode}
    except subprocess.TimeoutExpired:
        return {"output": "TIMEOUT after 120s", "returncode": -1}
    except Exception as e:
        return {"output": str(e), "returncode": -1}


def _send_notify(text: str) -> dict:
    """Send a notification to Telegram."""
    try:
        cmd = [sys.executable, str(SCRIPTS / "notify_telegram.py"), text]
        import subprocess
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=60, cwd=ROOT
        )
        output = result.stdout + result.stderr
        return {"output": output, "returncode": result.returncode}
    except subprocess.TimeoutExpired:
        return {"output": "TIMEOUT after 60s", "returncode": -1}
    except Exception as e:
        return {"output": str(e), "returncode": -1}


# --- Lock file for preventing parallel Claude Code windows ---
LOCK_FILE = ROOT / ".claude_bridge.lock"


def _acquire_lock():
    """Acquire exclusive lock to prevent parallel Claude Code windows."""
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
        pid_bytes = str(os.getpid()).encode("utf-8")
        os.write(fd, pid_bytes)
        # Windows: use msvcrt locking
        if hasattr(msvcrt, "locking"):
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fd
    except (OSError, IOError) as e:
        return None


def _release_lock(fd):
    """Release the exclusive lock."""
    try:
        if fd is not None:
            try:
                if hasattr(msvcrt, "locking"):
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fd, fcntl.LOCK_UN)
            except Exception:
                pass
            os.close(fd)
    except Exception:
        pass


def _remove_lock():
    """Remove lock file."""
    try:
        if LOCK_FILE.exists():
            LOCK_FILE.unlink()
    except Exception:
        pass


# --- MCP tools ---

def army_status() -> dict:
    """Return current status of all 31 agents and last errors."""
    agents = _read_agents_status()
    # Also try to get error logs
    import glob as _glob
    log_files = sorted(_glob.glob("army_*.log", root_dir=LOGS_DIR)) if LOGS_DIR.is_dir() else []
    last_errors = []
    for lf in log_files[-5:]:  # last 5 log files
        try:
            lf_path = LOGS_DIR / lf
            content = lf_path.read_text(encoding="utf-8", errors="ignore")[-2000:]
            if "FAIL" in content or "ERROR" in content:
                last_errors.append(f"{lf.name}: {content[-500:]}")
        except Exception:
            pass

    return {
        "agents": agents,
        "last_errors": last_errors[-3:],  # top 3 recent errors
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def army_run(targets: str, act: bool = False) -> dict:
    """Run one or more agents. targets: comma-separated list like '01,02,04' or 'all'."""
    # Convert targets to orchestrator format: "1,2,3" or "all"
    # The orchestrator expects: python -m agent_army.orchestrator run [number|all]
    if targets.lower() == "all":
        cmd_targets = "all"
    else:
        # Strip leading zeros and validate
        idx_list = [t.strip() for t in targets.split(",")]
        cmd_targets = ",".join(idx_list)

    result = _run_agents(cmd_targets, act)
    # If act=True, also send notification
    if act:
        notify_result = _send_notify(
            f"🤖 Army run completed: {targets} (act mode)\n"
            f"Return code: {result.get('returncode', 'unknown')}\n"
            f"Output: {result.get('output', '')[:500]}"
        )
        result["notification_sent"] = notify_result.get("output", "")
        result["notification_rc"] = notify_result.get("returncode", -1)
    return result


def army_deploy_site(site_slug: str) -> dict:
    """Safe deploy of one site via scripts/deploy_site.py without force-push."""
    result = _deploy_site(site_slug)
    # Always attempt notification
    notify_result = _send_notify(
        f"🚀 Site deployment: {site_slug}\n"
        f"Result: {'OK' if result.get('returncode') == 0 else 'FAIL'}\n"
        f"Output: {result.get('output', '')[:500]}"
    )
    result["notification"] = notify_result.get("output", "")
    result["notification_rc"] = notify_result.get("returncode", -1)
    return result


def army_notify(text: str) -> dict:
    """Send a report to Telegram immediately."""
    result = _send_notify(text)
    return {
        "sent": result.get("returncode", -1) == 0,
        "output": result.get("output", ""),
        "returncode": result.get("returncode", -1),
    }


# --- Tool registry for MCP discovery ---

TOOL_REGISTRY = {
    "army_status": {
        "description": "Return current status of all 31 agents and last errors",
        "output_schema": {
            "type": "object",
            "properties": {
                "agents": {"type": "object"},
                "last_errors": {"type": "array"},
                "timestamp": {"type": "string"},
            },
        },
    },
    "army_run": {
        "description": "Run one or more agents. targets: comma-separated list like '01,02,04' or 'all'",
        "parameters": {
            "type": "object",
            "properties": {
                "targets": {"type": "string", "description": "Comma-separated agent indices or 'all'"},
                "act": {"type": "boolean", "description": "Whether to run in act mode (with notifications)"},
            },
            "required": ["targets"],
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "output": {"type": "string"},
                "returncode": {"type": "integer"},
                "notification_sent": {"type": "boolean"},
                "notification_rc": {"type": "integer"},
            },
        },
    },
    "army_deploy_site": {
        "description": "Safe deploy of one site via scripts/deploy_site.py without force-push",
        "parameters": {
            "type": "object",
            "properties": {
                "site_slug": {"type": "string", "description": "Site identifier (e.g. 'baku', 'dental', 'pilates')"},
            },
            "required": ["site_slug"],
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "output": {"type": "string"},
                "returncode": {"type": "integer"},
                "notification": {"type": "string"},
                "notification_rc": {"type": "integer"},
            },
        },
    },
    "army_notify": {
        "description": "Send a report to Telegram immediately",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Message text to send to Telegram"},
            },
            "required": ["text"],
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "sent": {"type": "boolean"},
                "output": {"type": "string"},
                "returncode": {"type": "integer"},
            },
        },
    },
}


def get_tool_registry():
    """Return the tool registry for MCP discovery."""
    return TOOL_REGISTRY


# --- Main entry point for stdio MCP ---
if __name__ == "__main__":
    import sys
    import json as _json

    # Read method call from stdin
    raw = ""
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            sys.exit(1)
    except Exception:
        sys.exit(1)

    call = None
    try:
        call = _json.loads(raw)
    except json.JSONDecodeError:
        pass

    method = call.get("method") if call else None
    params = call.get("params", {}) if call else {}

    # Handle tool discovery
    if method == "tools/list":
        registry = get_tool_registry()
        tools = []
        for name, spec in registry.items():
            tool_def = {"name": name, "description": spec["description"]}
            if "parameters" in spec:
                tool_def["parameters"] = spec["parameters"]
            if "output_schema" in spec:
                tool_def["output_schema"] = spec["output_schema"]
            tools.append(tool_def)
        result = {"jsonrpc": "2.0", "result": {"tools": tools}}
        print(_json.dumps(result), flush=True)
        sys.exit(0)

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})

        # Map method to function
        funcs = {
            "army_status": army_status,
            "army_run": lambda: army_run(args.get("targets", "all"), args.get("act", False)),
            "army_deploy_site": lambda: army_deploy_site(args.get("site_slug", "")),
            "army_notify": lambda: army_notify(args.get("text", "")),
        }

        if name in funcs:
            result = funcs[name]()
            # Build response based on what the function returns
            output_data = result
            result_resp = {"jsonrpc": "2.0", "id": call.get("id") if call else None, "result": output_data}
        else:
            result_resp = {
                "jsonrpc": "2.0",
                "id": call.get("id") if call else None,
                "error": {"code": -32601, "message": f"Unknown method: {name}"},
            }
    else:
        result_resp = {"jsonrpc": "2.0", "id": call.get("id") if call else None, "error": {"code": -32600, "message": "Invalid request"}}

    print(_json.dumps(result_resp), flush=True)