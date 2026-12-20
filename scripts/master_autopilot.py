import os, re, time, json, pathlib, subprocess, urllib.request, urllib.parse

ROOT = pathlib.Path(r"C:\Users\Fuad\Desktop\Coffeeshop landing")
LOGS = ROOT / "logs"
LOGS.mkdir(exist_ok=True)

# 1. Находим токен Telegram бота из .env
bot_token = ""
env_p = ROOT / ".env"
if env_p.exists():
    m = re.search(r'(\d{8,12}:[A-Za-z0-9_-]{30,50})', env_p.read_text(encoding="utf-8", errors="ignore"))
    if m:
        bot_token = m.group(1)

def send_tg(msg):
    print(f"[TG] {msg}")
    if not bot_token:
        return
    url = "https://" + f"api.telegram.org/bot{bot_token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": "1646307627", "text": msg}).encode("utf-8")
    try:
        urllib.request.urlopen(url, data=data, timeout=10)
    except Exception as e:
        print(f"[TG-ERR] {e}")

# 2. Запрещаем сон Windows от сети
subprocess.run(["powercfg", "/change", "standby-timeout-ac", "0"], capture_output=True)

# 3. Загружаем env-переменные прокси (8089) в текущий процесс (не трогая settings.json и freeland)
env = os.environ.copy()
settings_p = pathlib.Path(os.path.expanduser("~")) / ".claude" / "settings.json"
if settings_p.exists():
    cfg = json.loads(settings_p.read_text(encoding="utf-8-sig"))
    for k, v in cfg.get("env", {}).items():
        env[k] = str(v).replace("127.0.0.1:8080", "127.0.0.1:8089").replace("localhost:8080", "127.0.0.1:8089")

# 4. Собираем все 9 задач подряд (Волна 1 + Волна 2)
tasks = sorted((ROOT / "autonomous_tasks").glob("*.txt")) + sorted((ROOT / "autonomous_tasks_wave2").glob("*.txt"))
send_tg(f"🚀 Старт единого автопилота (Python Master)! В очереди {len(tasks)} этапов (сайты, 20 лидов, 12 мини-агентов, видео). При сбое или завершении сразу напишу.")

ok_count = 0
fail_count = 0

for idx, tf in enumerate(tasks, 1):
    base_prompt = tf.read_text(encoding="utf-8")
    done = False

    for attempt in range(1, 4):
        log_f = LOGS / f"{tf.stem}_try{attempt}_{time.strftime('%H%M')}.log"
        prompt = base_prompt if attempt == 1 else (
            "ПРОДОЛЖЕНИЕ ЗАДАЧИ (предыдущая попытка оборвалась). Проверь уже созданные файлы, не переделывай готовое, а доведи до конца оставшееся:\n\n" + base_prompt
        )
        print(f"\n▶ [{idx}/{len(tasks)}] {tf.name} (попытка {attempt}/3)...")
        try:
            res = subprocess.run(
                ["cmd.exe", "/c", "claude", "-p", prompt, "--dangerously-skip-permissions", "--strict-mcp-config"],
                cwd=str(ROOT),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=1200
            )
            out = (res.stdout or "") + "\n" + (res.stderr or "")
            log_f.write_text(out, encoding="utf-8")
            tail = out[-800:]
            bad = (res.returncode != 0) or any(err in tail for err in ("Autocompact is thrashing", "Context limit reached", "Shield exhausted retries", "API Error"))
            if not bad and len(out.strip()) > 30:
                done = True
                break
            print(f"🔄 Повтор этапа {tf.name} после сбоя/лимита...")
            time.sleep(8)
        except subprocess.TimeoutExpired:
            send_tg(f"⚠️ Таймаут (20 мин) на этапе [{idx}/{len(tasks)}] {tf.name}, попытка {attempt}/3.")
        except Exception as ex:
            send_tg(f"⚠️ Ошибка запуска на этапе [{idx}/{len(tasks)}] {tf.name}: {ex}")
            time.sleep(5)

    if done:
        ok_count += 1
        send_tg(f"✅ Готов этап [{idx}/{len(tasks)}]: {tf.name}")
    else:
        fail_count += 1
        send_tg(f"❌ Этап [{idx}/{len(tasks)}] ({tf.name}) не завершился за 3 попытки. Перехожу дальше.")
    time.sleep(5)

send_tg(f"🏁 ВСЯ РАБОТА ЗАВЕРШЕНА! Успешно выполнено этапов: {ok_count} из {len(tasks)} (с ошибками: {fail_count}).")

