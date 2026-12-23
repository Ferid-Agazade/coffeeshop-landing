import base64, json, pathlib, subprocess, sys, time

ROOT = pathlib.Path(".")
ARMY_DIR = ROOT / "agent_army"
OUT_DIR = ARMY_DIR / "reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)

RUNNER_SNIPPET = """
import importlib, inspect, pathlib, sys
sys.path.insert(0, ".")
mod_name = sys.argv[1]
m = importlib.import_module(f"agent_army.{mod_name}")
ctx = {
    "root": str(pathlib.Path(".").resolve()),
    "sites_dir": str(pathlib.Path("sites_workspace").resolve()),
    "dry_run": True,
    "act": False,
    "notify": False,
    "data": {},
}
# Compatibility for agents expecting C.Ctx dataclass with .act() / .notify()
class RunnerCtx:
    def __init__(self, **kwargs):
        for k, v in kwargs.items(): setattr(self, k, v)
    def __getitem__(self, key): return getattr(self, key, None)
    def get(self, key, default=None): return getattr(self, key, default)
    def act(self, text=""):
        return bool(getattr(self, "act", False))
    def notify(self, text=""):
        return bool(getattr(self, "notify", False))

actual_ctx = RunnerCtx(**ctx)
fn = getattr(m, "run", None)
if callable(fn):
    sig = inspect.signature(fn)
    res = fn(actual_ctx) if len(sig.parameters) > 0 else fn()
else:
    fn = getattr(m, "main", None)
    res = fn([]) if callable(fn) else "NO_ENTRYPOINT"
print(res if res is not None else "OK")
""".strip()

def run_agent_module(mod_name: str, timeout_sec: int = 60):
    t0 = time.time()
    b64 = base64.b64encode(RUNNER_SNIPPET.encode("utf-8")).decode("ascii")
    cmd = [
        sys.executable, "-X", "utf8", "-c",
        f"import base64, sys; exec(base64.b64decode('{b64}').decode('utf-8'))",
        mod_name,
    ]
    try:
        p = subprocess.run(
            cmd,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
        out = (p.stdout or p.stderr or "").strip().splitlines()
        tail = out[-1][:200] if out else ("OK" if p.returncode == 0 else f"EXIT_{p.returncode}")
        status = "PASS" if p.returncode == 0 else "FAIL"
        return {
            "agent": mod_name,
            "status": status,
            "rc": p.returncode,
            "ms": int((time.time() - t0) * 1000),
            "note": tail,
        }
    except subprocess.TimeoutExpired:
        return {"agent": mod_name, "status": "TIMEOUT", "rc": 124, "ms": timeout_sec * 1000, "note": f">{timeout_sec}s"}
    except Exception as e:
        return {"agent": mod_name, "status": "ERR", "rc": 1, "ms": int((time.time() - t0) * 1000), "note": str(e)[:200]}

def main():
    skip = {"__init__", "orchestrator", "selftest", "common", "antiai", "setup_relay", "run_army", "legacy_orchestrator", "specialists", "roles1329"}
    mods = sorted(
        p.stem for p in ARMY_DIR.glob("*.py")
        if p.stem not in skip and not p.stem.startswith("test_")
    )
    results = [run_agent_module(m) for m in mods]
    ok = sum(1 for r in results if r["status"] == "PASS")
    stamp = time.strftime("%Y%m%d_%H%M%S")
    report_path = OUT_DIR / f"army_31_run_{stamp}.json"
    report_path.write_text(
        json.dumps({"total": len(results), "pass": ok, "results": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"AGENTS: {ok}/{len(results)} PASS | report={report_path.name}")
    for r in results:
        if r["status"] != "PASS":
            print(f"  [{r['status']}] {r['agent']}: {r['note']}")

if __name__ == "__main__":
    main()
