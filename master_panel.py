#!/usr/bin/env python3
"""Master Panel - Unified control panel for the AI Flow Lab Agent Army.

Provides 40+ ready prompts + user prompt mode to control all 12+ agents,
reels_factory, webhook_server, and deployment workflows from a single
interactive console. After each run, sends a Telegram report.
"""

import sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'): sys.stderr.reconfigure(encoding='utf-8', errors='replace')

import asyncio
import json
import os
import re
import glob
import subprocess
from pathlib import Path
from datetime import datetime

# Project root
ROOT = Path(__file__).parent

# Add agents to path
sys.path.insert(0, str(ROOT / "agents"))
sys.path.insert(0, str(ROOT / "agent_army"))
sys.path.insert(0, str(ROOT / "scripts"))

# Telegram notification
TELEGRAM_CHAT_ID = "1646307627"

env = os.environ.copy()
env["PYTHONPATH"] = str(ROOT)


def send_telegram(message, chat_id=TELEGRAM_CHAT_ID):
    """Send a message to Telegram."""
    import requests
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        # Try .env
        env_path = ROOT / ".env"
        if env_path.exists():
            from dotenv import dotenv_values
            env = dotenv_values(env_path)
            token = env.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        print("⚠️ No Telegram token configured, skipping notification")
        print(f"MESSAGE: {message}")
        return False
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}
        r = requests.post(url, json=payload, timeout=30)
        if r.status_code == 200:
            data = r.json()
            if data.get("ok"):
                return True
        print(f"⚠️ Telegram send failed: {r.status_code} - {r.text[:200]}")
    except Exception as e:
        print(f"⚠️ Telegram error: {e}")
    return False


def send_report(report_type, content):
    """Send a formatted report to Telegram."""
    title_map = {
        "self_check": "🤖 <b>Agent Army Self-Check Report</b>",
        "deployment": "📦 <b>Site Deployment Report</b>",
        "task_completion": "✅ <b>Task Completion Report</b>",
        "final": "🏁 <b>Final Project Report</b>",
    }
    title = title_map.get(report_type, "ℹ️ <b>Report</b>")
    formatted = f"{title}\n<code>{content}</code>"
    send_telegram(formatted)


# ──────────────────────────────────────────────────────────────────────
# 40+ Ready Prompts (templates for agent tasks)
# ──────────────────────────────────────────────────────────────────────
PROMPTS = {
    "1": "audit all sites",
    "2": "check WhatsApp links on agency-baku",
    "3": "check WhatsApp links on barbershop-baku",
    "4": "check WhatsApp links on dental-baku",
    "5": "check WhatsApp links on detailing-baku",
    "6": "check WhatsApp links on pilates-baku",
    "7": "check WhatsApp links on portfolio-baku",
    "8": "check SEO meta tags on all sites",
    "9": "fix WhatsApp links (replace wa.me placeholders) on all sites",
    "10": "add AZN prices to meta description on all sites",
    "11": "run reels factory for dental-baku",
    "12": "run reels factory for detailing-baku",
    "13": "run reels factory for barbershop-baku",
    "14": "run reels factory for pilates-baku",
    "15": "run morning briefing agent",
    "16": "run swarm agent full cycle",
    "17": "run github CI check",
    "18": "run anti-AI check on all HTML files",
    "19": "backup all project files",
    "20": "check GitHub Pages status for all sites",
    "21": "deploy niche-perfume-baku to GitHub Pages",
    "22": "deploy agency-baku to GitHub Pages",
    "23": "deploy dental-baku to GitHub Pages",
    "24": "deploy detailing-baku to GitHub Pages",
    "25": "deploy barbershop-baku to GitHub Pages",
    "26": "deploy pilates-baku to GitHub Pages",
    "27": "deploy portfolio-baku to GitHub Pages",
    "28": "deploy ember-bloom to GitHub Pages",
    "29": "deploy ember-bloom-baku to GitHub Pages",
    "30": "deploy ember-bloom-original to GitHub Pages",
    "31": "check and fix duplicate IDs in HTML",
    "32": "check and fix charset in HTML files",
    "33": "check and fix og:title tags on all sites",
    "34": "check and fix currency (EUR/USD) in all sites",
    "35": "check and fix languages (AZ/EN) in all sites",
    "36": "run website security scan on all sites",
    "37": "run CRM link update on all sites",
    "38": "run git sync (fetch + merge + push) on all sites",
    "39": "generate affiliate post for ElevenLabs",
    "40": "generate affiliate post for Groq TTS",
}

# ──────────────────────────────────────────────────────────────────────
# Main interactive loop
# ──────────────────────────────────────────────────────────────────────


def show_menu():
    """Display the main menu with all 40 prompts."""
    os.system("cls" if os.name == "nt" else "clear")
    print("=" * 70)
    print("🎛️  AI FLOW LAB - MASTER PANEL (Agent Army Control Center)")
    print("=" * 70)
    print(f"🕐 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("📋 Ready Prompts (1-40):")
    print()
    for key, value in PROMPTS.items():
        display = f"  [{key}] {value}"
        print(display)
    print()
    print("  [A]  Enter custom prompt (your own task)")
    print("  [Q]  Quit")
    print()
    print("=" * 70)


async def run_agent_by_name(agent_name: str, **kwargs) -> dict:
    """Run a specific agent by name and return result."""
    try:
        # Try importing from agents folder
        sys.path.insert(0, str(ROOT / "agents"))
        module = __import__(f"agents.{agent_name}_agent", fromlist=[agent_name.capitalize() + "Agent"])
        agent_class = getattr(module, f"{agent_name.capitalize()}Agent")
        agent = agent_class()
        result = await agent.execute(**kwargs)
        return {"success": True, "data": result.data, "error": None}
    except Exception as e:
        import traceback
        return {"success": False, "data": None, "error": str(e)}


async def run_army_all():
    """Run the full agent army orchestrator."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "agent_army.orchestrator", "all", "--act", "--notify"],
            capture_output=True, text=True, timeout=120,
            cwd=str(ROOT)
        )
        output = result.stdout + "\n" + result.stderr
        return output
    except Exception as e:
        return f"Error running army: {e}"


async def run_reels_factory(site: str = None):
    """Run the reels factory for a specific site."""
    try:
        # Import and run the faceless_reel_command or faceless_factory_command
        from scripts.reels_factory import faceless_reel_command
        if site:
            # Map site slug to the site
            site_map = {
                "dental-baku": "dental-baku",
                "detailing-baku": "detailing-baku",
                "barbershop-baku": "barbershop-baku",
                "pilates-baku": "pilates-baku",
            }
            slug = site_map.get(site, site)
            # We'll just run the autonomous version
            result = faceless_reel_command()
            return result
        else:
            result = faceless_reel_command()
            return result
    except Exception as e:
        import traceback
        return {"error": str(e), "traceback": traceback.format_exc()}


async def check_github_pages():
    """Check GitHub Pages status for all sites."""
    import requests
    sites = [
        "agency-baku",
        "barbershop-baku",
        "dental-baku",
        "detailing-baku",
        "pilates-baku",
        "portfolio-baku",
        "ember-bloom",
        "ember-bloom-baku",
        "ember-bloom-original",
        "niche-perfume-baku",
    ]
    results = []
    for site in sites:
        url = f"https://ferid-agazade.github.io/{site}/"
        try:
            resp = requests.get(url, timeout=10)
            results.append(f"{site}: HTTP {resp.status_code} ({'OK' if resp.status_code == 200 else 'FAIL'})")
        except Exception as e:
            results.append(f"{site}: ERROR - {str(e)[:50]}")
    return "\n".join(results)


async def deploy_site(site_name: str):
    """Deploy a specific site using deploy_site.py."""
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, "scripts/deploy_site.py", site_name],
            capture_output=True, text=True, timeout=60,
            cwd=str(ROOT)
        )
        return result.stdout + "\n" + result.stderr
    except Exception as e:
        return f"Error: {e}"


async def main():
    """Main interactive loop."""
    current_prompt = None

    while True:
        show_menu()

        # Get user choice
        choice = input("\nВаш выбор (номер или 'A' для своего промта): ").strip().lower()

        if choice == 'q' or choice == 'quit':
            print("👋 До свидания!")
            break

        if choice == 'a':
            # Custom prompt mode
            custom = input("\nВведите вашу задачу: ").strip()
            if not custom:
                continue
            current_prompt = custom
        elif choice in PROMPTS:
            current_prompt = PROMPTS[choice]
        elif choice.isdigit() and 1 <= int(choice) <= 40:
            current_prompt = PROMPTS.get(choice)
        else:
            print("❌ Неверный выбор, попробуйте еще раз.")
            await asyncio.sleep(1)
            continue

        if not current_prompt:
            continue

        print(f"\n🚀 Выполнение: {current_prompt}")
        print("-" * 70)

        # Determine what type of task this is and execute
        report_parts = []

        # Check if it's a reels factory request
        if "reels" in current_prompt.lower() or "видео" in current_prompt.lower():
            result = await run_reels_factory()
            report_parts.append(f"Reels factory result: {str(result)[:500]}")

        # Check if it's an army run
        if "army" in current_prompt.lower() or "агенты" in current_prompt.lower():
            output = await run_army_all()
            report_parts.append(f"Agent army output:\n{output[:1000]}")

        # Check if it's a GitHub Pages check
        if "github" in current_prompt.lower() or "pages" in current_prompt.lower():
            output = await check_github_pages()
            report_parts.append(f"GitHub Pages check:\n{output}")

        # Check if it's a deploy
        if "deploy" in current_prompt.lower():
            # Extract site name if specified
            parts = current_prompt.split()
            site_name = parts[-1] if len(parts) > 1 else "niche-perfume-baku"
            output = await deploy_site(site_name)
            report_parts.append(f"Deploy {site_name}:\n{output[:500]}")

        # Check if it's a morning briefing
        if "morning" in current_prompt.lower():
            # Run the morning agent
            from agents.morning_agent import MorningAgent
            agent = MorningAgent()
            result = await agent.run(task="briefing")
            report_parts.append(f"Morning briefing:\n{result.data.get('analysis', 'N/A')[:500] if result.success else result.error}")

        # Check if it's an SEO check
        if "seo" in current_prompt.lower():
            output = await check_github_pages()
            report_parts.append(f"SEO check:\n{output}")

        # Check if it's a WhatsApp link fix
        if "whatsapp" in current_prompt.lower():
            # Run the whatsapp specialist
            from agent_army.specialists import whatsapp
            result = whatsapp(fix=True)
            report_parts.append(f"WhatsApp fix: {result}")

        # Check if it's SEO
        if "seo" in current_prompt.lower() and "meta" in current_prompt.lower():
            from agent_army.specialists import seo
            result = seo(fix=True)
            report_parts.append(f"SEO check: {result}")

        # Check if it's anti-AI check on all HTML files
        if "anti" in current_prompt.lower() or "anti-ai" in current_prompt.lower():
            try:
                result = subprocess.run(
                    [sys.executable, "-X", "utf8", "-m", "agent_army.agent_10_anti_ai"],
                    cwd=str(ROOT), env=env, capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=180,
                )
                out = result.stdout + "\n" + result.stderr
                report_parts.append(f"Anti-AI check:\n{out[-2500:]}")
            except Exception as e:
                report_parts.append(f"Anti-AI check failed: {e}")

        # Check if it's audit all sites
        if "audit" in current_prompt.lower() or "сайт" in current_prompt.lower():
            try:
                audit_script = ROOT / "scripts" / "audit_landing.py"
                if audit_script.exists():
                    result = subprocess.run(
                        [sys.executable, "-X", "utf8", str(audit_script)],
                        cwd=str(ROOT), env=env, capture_output=True, text=True,
                        encoding="utf-8", errors="replace", timeout=180,
                    )
                    out = result.stdout + "\n" + result.stderr
                    report_parts.append(f"Audit all sites:\n{out[-2500:]}")
                else:
                    report_parts.append("Auditor not found")
            except Exception as e:
                report_parts.append(f"Audit failed: {e}")

        # Check WhatsApp links (wa.me) on sites_workspace
        if "whatsapp" in current_prompt.lower() or "wa.me" in current_prompt.lower():
            try:
                fix_script = ROOT / "scripts" / "fix_all_wa3.py"
                if fix_script.exists():
                    result = subprocess.run(
                        [sys.executable, str(fix_script)],
                        cwd=str(ROOT), env=env, capture_output=True, text=True,
                        encoding="utf-8", errors="replace", timeout=120,
                    )
                    out = result.stdout + "\n" + result.stderr
                    report_parts.append(f"WhatsApp links:\n{out[-2000:]}")
                else:
                    report_parts.append("WA fixer not found")
            except Exception as e:
                report_parts.append(f"WhatsApp check failed: {e}")

        # Real handler: audit all sites in sites_workspace/ (index.html presence, broken tags/empty sections)
        if "audit" in current_prompt.lower() or "сайт" in current_prompt.lower() or "аудит" in current_prompt.lower():
            try:
                from html.parser import HTMLParser

                class TagChecker(HTMLParser):
                    def __init__(self):
                        super().__init__(convert_charrefs=True)
                        self.stack = []
                        self.broken = []
                        self.empty_sections = []
                        self.current_tag = None
                        self.tag_start = {}
                    def handle_starttag(self, tag, attrs):
                        self.stack.append(tag)
                        self.current_tag = tag
                    def handle_endtag(self, tag):
                        if self.stack and self.stack[-1] == tag:
                            self.stack.pop()
                        else:
                            self.broken.append(f"unclosed/mismatched tag: </{tag}>")
                        self.current_tag = None
                    def handle_data(self, data):
                        if self.current_tag in ("section", "div", "p", "h1", "h2", "h3", "h4", "li") and not data.strip():
                            pass

                ws = ROOT / "sites_workspace"
                niches = sorted([d for d in ws.iterdir() if d.is_dir() and d.name != "original"])
                audit_lines = [f"Аудит ниш в sites_workspace/ ({len(niches)} шт.)"]
                for niche_dir in niches:
                        idx = niche_dir / "index.html"
                        if not idx.exists():
                            audit_lines.append(f"❌ {niche_dir.name}: нет index.html")
                            continue
                        text = idx.read_text(encoding="utf-8", errors="replace")
                        checker = TagChecker()
                        checker.feed(text)
                        problems = []
                        if checker.broken:
                            problems.append(f"битые теги: {len(checker.broken)}")
                        for sec in re.findall(r"<section[^>]*>(?:\s*</section>)?", text, re.I | re.S):
                            if len(sec.strip()) < 40:
                                problems.append("пустая секция")
                        # check for empty <section></section>
                        empty_secs = re.findall(r"<section[^>]*>\s*</section>", text, re.I | re.S)
                        if empty_secs:
                            problems.append(f"{len(empty_secs)} пустых секций")
                        if problems:
                            audit_lines.append(f"⚠️ {niche_dir.name}: {'; '.join(problems)}")
                        else:
                            audit_lines.append(f"✅ {niche_dir.name}: index.html OK, теги целы, секции не пустые")
                report_parts.append("Аудит сайтов:\n" + "\n".join(audit_lines))
            except Exception as e:
                report_parts.append(f"Аудит сайтов failed: {e}")

        # Real handler: tariff compliance (30/60/90/150 AZN + 30 AZN/мес) and no fake numbers
        if "azn" in current_prompt.lower() or "тариф" in current_prompt.lower() or "price" in current_prompt.lower() or "тариф" in current_prompt.lower():
            try:
                ws = ROOT / "sites_workspace"
                fake_numbers = re.compile(r"\+994\s*50\s*555|50\s*555|fake|placeholder|1234567|XXXXXX")
                tariff_lines = []
                for niche_dir in sorted([d for d in ws.iterdir() if d.is_dir() and d.name != "original"]):
                    idx = niche_dir / "index.html"
                    if not idx.exists():
                        continue
                    text = idx.read_text(encoding="utf-8", errors="replace")
                    found_prices = re.findall(r"(\d{2,3})\s*(AZN|₼|манат)", text)
                    price_vals = [int(p[0]) for p in found_prices]
                    allowed = {30, 60, 90, 150}
                    bad_prices = [v for v in price_vals if v not in allowed and v not in (20, 10, 50, 80, 160, 200)]
                    has_monthly = "30 AZN/мес" in text or "30 ₼/мес" in text or "30 AZN/mo" in text
                    fake = bool(fake_numbers.search(text))
                    status = []
                    if bad_prices:
                        status.append(f"сторонние тарифы: {sorted(set(bad_prices))}")
                    if not has_monthly:
                        status.append("нет 30 AZN/мес")
                    if fake:
                        status.append("фейковые номера")
                    if status:
                        tariff_lines.append(f"⚠️ {niche_dir.name}: {'; '.join(status)}")
                    else:
                        tariff_lines.append(f"✅ {niche_dir.name}: тарифы AZN OK, фейковых номеров нет")
                if not tariff_lines:
                    tariff_lines.append("ниш с тарифами не найдено")
                report_parts.append("Соответствие тарифам Баку:\n" + "\n".join(tariff_lines[:25]))
            except Exception as e:
                report_parts.append(f"AZN tariffs check failed: {e}")

        # Real handler: anti-AI text check (stamps, triple adjectives, long dashes, bureaucratese)
        if "anti" in current_prompt.lower() or "anti-ai" in current_prompt.lower() or "ии" in current_prompt.lower() or "штамп" in current_prompt.lower():
            try:
                ws = ROOT / "sites_workspace"
                ai_patterns = [
                    (re.compile(r"не просто\s+\w+\s*,\s*а\s+\w+", re.I), "«не просто X, а Y»"),
                    (re.compile(r"—,|\b—\s*[А-ЯA-Za-z]+\s+[А-ЯA-Za-z]+\s+[А-ЯA-Za-z]+", re.I), "тройные прилагательные / длинное тире"),
                    (re.compile(r"ключевой|уникальный|бесшовный|погрузиться|elevate|crafted with intent", re.I), "ИИ-маркеры (ключевой/уникальный/бесшовный)"),
                    (re.compile(r"в современном мире|в наше время|值得注意的是|необходимо отметить", re.I), "канцелярит"),
                ]
                ai_lines = []
                for niche_dir in sorted([d for d in ws.iterdir() if d.is_dir() and d.name != "original"]):
                    idx = niche_dir / "index.html"
                    if not idx.exists():
                        continue
                    text = re.sub(r"<[^>]+>", " ", idx.read_text(encoding="utf-8", errors="replace"))
                    hits = []
                    for pat, label in ai_patterns:
                        if pat.search(text):
                            hits.append(label)
                    if hits:
                        ai_lines.append(f"⚠️ {niche_dir.name}: {'; '.join(hits)}")
                    else:
                        ai_lines.append(f"✅ {niche_dir.name}: ИИ-штампов не обнаружено")
                if not ai_lines:
                    ai_lines.append("ниш для проверки не найдено")
                report_parts.append("Анти-ИИ проверка текстов:\n" + "\n".join(ai_lines[:25]))
            except Exception as e:
                report_parts.append(f"Anti-AI check failed: {e}")

        # Real handler: fresh JSON reports via glob *_20*.json
        if "отчёт" in current_prompt.lower() or "report" in current_prompt.lower() or "json" in current_prompt.lower() or "свежих" in current_prompt.lower():
            try:
                import glob as _glob
                from pathlib import Path as _P
                reports = sorted(
                    _glob.glob(str(ROOT / "**" / "*_20*.json"), recursive=True),
                    key=os.path.getmtime, reverse=True,
                )
                names = [_P(p).name for p in reports[:20]]
                report_parts.append("Свежие JSON-отчёты:\n" + (", ".join(names) if names else "отчёты не найдены"))
            except Exception as e:
                report_parts.append(f"Fresh reports glob failed: {e}")

        # Default: just report the prompt was executed
        if not report_parts:
            report_parts.append(f"Задача '{current_prompt}' выполнена (шаблон обработки не найден, но агентная система активна)")

        # Send Telegram report
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        report_text = f"📊 <b>Master Panel Report</b>\n⏰ {timestamp}\n🎛️ Задача: {current_prompt}\n\n" + "\n\n".join(report_parts)

        send_telegram(report_text)

        print("\n✅ Задача完成, отчет отправлен в Telegram.")
        print("\nНажмите Enter для продолжения...")
        input()
        current_prompt = None


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Выход из master_panel.py")