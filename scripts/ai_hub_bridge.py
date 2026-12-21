import json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG_PATH = ROOT / "agent_army" / "team_config.json"
OFFSET_FILE = ROOT / "agent_army" / "ai_hub_offset.txt"
SHARED_LOG = ROOT / "agent_army" / "team_shared_memory.jsonl"

def load_env():
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        s = raw.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        os.environ.setdefault(k.lstrip("\ufeff").strip(), v.strip().strip('"').strip("'"))

def get_tg_token():
    return (
        os.getenv("TELEGRAM_BOT_TOKEN")
        or os.getenv("TG_BOT_TOKEN")
        or os.getenv("BOT_TOKEN")
        or ""
    ).removeprefix("bot").strip()

def http_json(url, payload=None, headers=None, timeout=35):
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    hdrs = {"Content-Type": "application/json; charset=utf-8"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

def tg_send(token, chat_id, thread_id, text):
    for i in range(0, len(text), 3900):
        payload = {"chat_id": chat_id, "text": text[i:i+3900]}
        if thread_id:
            payload["message_thread_id"] = thread_id
        http_json(f"https://api.telegram.org/bot{token}/sendMessage", payload, timeout=20)

def pick_topic(cfg, text, thread_id):
    topics = cfg.get("topics", {})
    key_by_thread = {str(v.get("thread_id")): k for k, v in topics.items() if v.get("thread_id") is not None}
    if thread_id is not None and str(thread_id) in key_by_thread:
        return key_by_thread[str(thread_id)]
    low = text.lower()
    for k, meta in topics.items():
        if any(kw in low for kw in meta.get("keywords", [])):
            return k
    return "default"

def append_memory(entry):
    SHARED_LOG.parent.mkdir(parents=True, exist_ok=True)
    with SHARED_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def recent_memory(limit=5):
    if not SHARED_LOG.exists():
        return ""
    lines = SHARED_LOG.read_text(encoding="utf-8", errors="ignore").splitlines()[-limit:]
    return "\n".join(lines)

def call_llm(cfg, system_prompt, user_prompt):
    providers = cfg.get("providers", {})
    for name in cfg.get("provider_priority", []):
        p = providers.get(name) or {}
        if not p.get("enabled"):
            continue
        if name == "ollama_local":
            try:
                res = http_json(
                    p["base_url"],
                    {
                        "model": p.get("model", "llama3.1"),
                        "stream": False,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                    },
                    timeout=45,
                )
                content = ((res.get("message") or {}).get("content") or "").strip()
                if content:
                    return f"[{name}] {content}"
            except Exception:
                continue
        else:
            api_key = os.getenv(p.get("api_key_env", ""), "").strip()
            if not api_key:
                continue
            try:
                res = http_json(
                    p["base_url"],
                    {
                        "model": p.get("model", "gpt-4o-mini"),
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.4,
                    },
                    headers={"Authorization": f"Bearer {api_key}"},
                    timeout=45,
                )
                choices = res.get("choices") or []
                content = (((choices[0] or {}).get("message") or {}).get("content") or "").strip()
                if content:
                    return f"[{name}] {content}"
            except Exception:
                continue
    return "[offline-hub] Внешние ключи LLM не заданы в .env — задача записана в общую память команды."

def transcribe_voice_if_any(token, msg):
    voice = msg.get("voice") or msg.get("audio")
    if not voice:
        return ""
    file_id = voice.get("file_id", "")
    info = http_json(f"https://api.telegram.org/bot{token}/getFile", {"file_id": file_id}, timeout=20)
    file_path = (info.get("result") or {}).get("file_path", "")
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if not file_path or not groq_key:
        return f"[Голосовое {file_id}: для авторасшифровки добавьте GROQ_API_KEY в .env]"
    audio_url = f"https://api.telegram.org/file/bot{token}/{file_path}"
    audio_bytes = urllib.request.urlopen(audio_url, timeout=30).read()
    boundary = "----AiHubBoundary7MA4YWxkTrZu0gW"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="voice.ogg"\r\n'
        f"Content-Type: application/ogg\r\n\r\n"
    ).encode("utf-8") + audio_bytes + (
        f"\r\n--{boundary}\r\n"
        f'Content-Disposition: form-data; name="model"\r\n\r\nwhisper-large-v3-turbo\r\n'
        f"--{boundary}--\r\n"
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/audio/transcriptions",
        data=body,
        headers={
            "Authorization": f"Bearer {groq_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return (data.get("text") or "").strip()

def main():
    load_env()
    token = get_tg_token()
    if not token:
        raise SystemExit("Missing Telegram token in .env")
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    allowed = {str(x) for x in cfg.get("allowed_chat_ids", ["1646307627"])}
    offset = int(OFFSET_FILE.read_text().strip()) if OFFSET_FILE.exists() else 0

    while True:
        try:
            res = http_json(f"https://api.telegram.org/bot{token}/getUpdates", {"offset": offset, "timeout": 25}, timeout=35)
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                OFFSET_FILE.write_text(str(offset), encoding="utf-8")
                msg = upd.get("message") or {}
                chat_id = str((msg.get("chat") or {}).get("id", ""))
                if chat_id not in allowed:
                    continue
                thread_id = msg.get("message_thread_id")
                text = (msg.get("text") or "").strip() or transcribe_voice_if_any(token, msg)
                if not text:
                    continue

                topic_key = pick_topic(cfg, text, thread_id)
                topic_meta = cfg["topics"][topic_key]
                parts = [p.strip() for p in re.split(r"[.;\n]+", text) if p.strip()]
                mem = recent_memory(5)

                prompt_for_llm = (
                    f"Задачи от пользователя: {parts}\n"
                    f"Недавний контекст команды:\n{mem}\n"
                    "Дай: 1) распределение по ролям, 2) конкретные шаги в проекте, 3) 1-2 идеи от команды."
                )
                reply_text = call_llm(cfg, topic_meta["system"], prompt_for_llm)
                append_memory({"topic": topic_key, "input": text, "output": reply_text[:800]})

                if text.lower().startswith(("запусти ", "/run ")):
                    cmd_task = re.sub(r"^(запусти\s+|/run\s+)", "", text, flags=re.I).strip()
                    pipeline = ROOT / "run_pipeline.py"
                    if pipeline.exists():
                        p = subprocess.run(
                            [sys.executable, "-X", "utf8", str(pipeline), cmd_task],
                            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240
                        )
                        reply_text += f"\n\n[pipeline rc={p.returncode}] {(p.stdout or p.stderr or '').strip()[-600:]}"

                tg_send(token, chat_id, thread_id, f"[{topic_meta['role']}]\n{reply_text}")
        except Exception as e:
            print("AI hub error:", e, file=sys.stderr)
            time.sleep(5)

if __name__ == "__main__":
    main()
