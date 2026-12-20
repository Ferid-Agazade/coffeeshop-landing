import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

SESSIONS_DIR = Path("content_factory/sessions")
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

PLATFORMS = [
    ("youtube", "https://studio.youtube" + ".com"),
    ("instagram", "https://www.instagram" + ".com"),
    ("tiktok", "https://www.tiktok" + ".com/creator-center/upload"),
]

async def main():
    async with async_playwright() as p:
        for name, url in PLATFORMS:
            state_file = SESSIONS_DIR / f"{name}_state.json"
            print(f"\n🌐 Открываем {name.upper()} в настоящем Chrome -> войдите в @aiflowlab101...")
            browser = await p.chromium.launch(
                channel="chrome",
                headless=False,
                args=["--disable-blink-features=AutomationControlled"],
                ignore_default_args=["--enable-automation"],
            )
            context = await browser.new_context(storage_state=str(state_file)) if state_file.exists() else await browser.new_context()
            page = await context.new_page()
            await page.goto(url)
            input(f"👉 Когда войдёте в {name.upper()} и увидите кабинет, нажмите ENTER здесь... ")
            await context.storage_state(path=str(state_file))
            print(f"✅ Сессия {name.upper()} сохранена!")
            await browser.close()
    print("\n🎉 Все 3 сессии (YouTube, Instagram, TikTok) сохранены!")

if __name__ == "__main__":
    asyncio.run(main())
