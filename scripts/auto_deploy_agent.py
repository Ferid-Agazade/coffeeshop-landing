import os, shutil, subprocess, tempfile, time, urllib.request, random

ROOT = r"C:\Users\Fuad\Desktop\Coffeeshop landing"
USER = "Ferid-Agazade"

PROJECTS = [
    {
        "name": "Ember & Bloom",
        "src": os.path.join(ROOT, "sites_workspace", "ember-bloom-original"),
        "repo": "ember-bloom-baku",
        "exts": (".html", ".css", ".js", ".md", ".jpg", ".mp4")
    },
    {
        "name": "Smile & Soul Baku",
        "src": os.path.join(ROOT, "sites_workspace", "dental-baku"),
        "repo": "dental-baku",
        "exts": (".html", ".css", ".js", ".md", ".jpg", ".png", ".svg", ".webp")
    }
]

def send_tg(text):
    env_p = os.path.join(ROOT, ".env")
    if not os.path.exists(env_p): return
    tok = ""
    for line in open(env_p, encoding="utf-8"):
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            tok = line.split("=", 1)[1].strip()
    if not tok: return
    url = "https://" + f"api.telegram.org/bot{tok}/sendMessage"
    data = f"chat_id=1646307627&text={urllib.request.quote(text)}".encode("utf-8")

    # Retry on transient errors with exponential backoff + jitter
    max_retries = 3
    base_delay = 0.5  # seconds

    for attempt in range(max_retries):
        try:
            urllib.request.urlopen(url, data=data, timeout=10)
            return  # success
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503):
                if attempt < max_retries - 1:
                    jitter = random.uniform(0, 0.2 * base_delay)
                    delay = (base_delay * (2 ** attempt)) + jitter
                    print(f"  send_tg HTTP {e.code} (attempt {attempt + 1}/{max_retries}). Retrying in {delay:.2f}s...")
                    time.sleep(delay)
                    continue
                # Last attempt failed - propagate
                raise
            else:
                raise
        except Exception as e:
            if attempt < max_retries - 1:
                jitter = random.uniform(0, 0.2 * base_delay)
                delay = (base_delay * (2 ** attempt)) + jitter
                print(f"  send_tg transient error (attempt {attempt + 1}/{max_retries}): {str(e)[:60]}. Retrying in {delay:.2f}s...")
                time.sleep(delay)
                continue
            # Last attempt failed
            raise

def get_dir_hash(folder, exts):
    if not os.path.exists(folder): return ""
    items = []
    for root_d, _, files in os.walk(folder):
        for f in sorted(files):
            if f.lower().endswith(exts) and not f.startswith("cc420811"):
                fp = os.path.join(root_d, f)
                items.append(f"{fp}:{os.path.getmtime(fp)}")
    return "|".join(items)

def deploy_project(proj):
    src = proj["src"]
    repo = proj["repo"]
    if not os.path.exists(os.path.join(src, "index.html")):
        return
    tmp = os.path.join(tempfile.gettempdir(), f"auto_dep_{repo}")
    shutil.rmtree(tmp, ignore_errors=True)
    slug = f"{USER}/{repo}"
    res = subprocess.run(["gh", "repo", "clone", slug, tmp], capture_output=True, text=True)
    if res.returncode != 0:
        subprocess.run(["gh", "repo", "create", slug, "--public", "--confirm"], capture_output=True)
        os.makedirs(tmp, exist_ok=True)
        subprocess.run(["git", "init"], cwd=tmp, capture_output=True)
        subprocess.run(["git", "branch", "-M", "main"], cwd=tmp, capture_output=True)
        subprocess.run(["git", "remote", "add", "origin", "https://" + f"https://github.com{slug}.git"], cwd=tmp, capture_output=True)

    for root_d, _, files in os.walk(src):
        rel = os.path.relpath(root_d, src)
        dst_d = tmp if rel == "." else os.path.join(tmp, rel)
        os.makedirs(dst_d, exist_ok=True)
        for f in files:
            if f.lower().endswith(proj["exts"]) and not f.startswith("cc420811"):
                shutil.copy2(os.path.join(root_d, f), os.path.join(dst_d, f))

    subprocess.run(["git", "add", "-A"], cwd=tmp, capture_output=True)
    st = subprocess.run(["git", "status", "--porcelain"], cwd=tmp, capture_output=True, text=True)
    if st.stdout.strip():
        subprocess.run(["git", "commit", "-m", f"chore: auto-deploy {proj['name']}"], cwd=tmp, capture_output=True)
        push = subprocess.run(["git", "push", "-u", "origin", "main"], cwd=tmp, capture_output=True, text=True)
        if push.returncode == 0:
            live = "https://" + f"{USER.lower()}.github.io/{repo}/"
            msg = f"Агент-Деплойер обновил сайт {proj['name']}: {live}"
            print(f"[DEPLOY-AGENT] {msg}")
            send_tg(msg)
    shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    print("🚀 Агент №2 (Авто-Деплойер) запущен. Слежу за изменениями сайтов...")
    hashes = {p["repo"]: get_dir_hash(p["src"], p["exts"]) for p in PROJECTS}
    for p in PROJECTS:
        deploy_project(p)
    while True:
        time.sleep(20)
        for p in PROJECTS:
            h = get_dir_hash(p["src"], p["exts"])
            if h and h != hashes[p["repo"]]:
                hashes[p["repo"]] = h
                deploy_project(p)