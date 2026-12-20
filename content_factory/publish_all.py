import asyncio, os, urllib.request
from pathlib import Path
from playwright.async_api import async_playwright

VIDEO = Path("content_factory/output/test_release.mp4").resolve()
SESSIONS = Path("content_factory/sessions")
TITLE = "Stop Trusting AI Without Checking Footnotes #AI #TechTips #Shorts"
CAPTION = (
    "Stop trusting AI summaries without checking primary sources.\n\n"
    "Full verification prompt & daily workflows -> https://t.me\n"
    "#AI #Productivity #TechTools #Automation"
)

async def upload_socials():
    async with async_playwright() as p:
        # 1. YouTube Shorts
        yt_state = SESSIONS / "youtube_state.json"
        if yt_state.exists():
            print("🎬 [2/4] Загружаем в YouTube Shorts...")
            b1 = await p.chromium.launch(channel="chrome", headless=False, args=["--disable-blink-features=AutomationControlled"])
            c1 = await b1.new_context(storage_state=str(yt_state))
            p1 = await c1.new_page()
            await p1.goto("https://studio.youtube" + ".com")
            try:
                await p1.locator("#create-icon, ytcp-button#create-icon").first.click(timeout=10000)
                await p1.locator("#text-item-0, tp-yt-paper-item:has-text('Upload')").first.click(timeout=5000)
                await p1.locator("input[type='file']").set_input_files(str(VIDEO))
                print("✅ Файл передан в YouTube Studio! Заполните детали и нажмите Publish.")
            except Exception as e:
                print(f"⚠️ YouTube открыт, загрузите файл вручную из {VIDEO}: {e}")
            input("👉 После публикации/проверки YouTube нажмите ENTER здесь... ")
            await c1.storage_state(path=str(yt_state))
            await b1.close()

        # 2. Instagram Reels
        ig_state = SESSIONS / "instagram_state.json"
        if ig_state.exists():
            print("📸 [3/4] Открываем Instagram для Reels...")
            b2 = await p.chromium.launch(channel="chrome", headless=False, args=["--disable-blink-features=AutomationControlled"])
            c2 = await b2.new_context(storage_state=str(ig_state))
            p2 = await c2.new_page()
            await p2.goto("https://www.instagram" + ".com")
            try:
                await p2.locator("svg[aria-label='New post'], span:has-text('Create')").first.click(timeout=8000)
                await p2.locator("input[type='file']").set_input_files(str(VIDEO))
                print("✅ Файл передан в Instagram Reels! Нажмите Next -> Share.")
            except Exception as e:
                print(f"⚠️ Instagram открыт, выберите Create и файл {VIDEO}: {e}")
            input("👉 После публикации/проверки Instagram нажмите ENTER здесь... ")
            await c2.storage_state(path=str(ig_state))
            await b2.close()

        # 3. TikTok
        tt_state = SESSIONS / "tiktok_state.json"
        if tt_state.exists():
            print("🎵 [4/4] Загружаем в TikTok...")
            b3 = await p.chromium.launch(channel="chrome", headless=False, args=["--disable-blink-features=AutomationControlled"])
            c3 = await b3.new_context(storage_state=str(tt_state))
            p3 = await c3.new_page()
            await p3.goto("https://www.tiktok" + ".com/creator-center/upload")
            try:
                await p3.locator("input[type='file']").first.set_input_files(str(VIDEO), timeout=15000)
                print("✅ Файл передан в TikTok! Проверьте описание и нажмите Post.")
            except Exception as e:
                print(f"⚠️ TikTok открыт, выберите файл {VIDEO}: {e}")
            input("👉 После публикации/проверки TikTok нажмите ENTER здесь... ")
            await c3.storage_state(path=str(tt_state))
            await b3.close()

    print("\n🎉 Кросспостинг по всем 4 площадкам завершён!")

if __name__ == "__main__":
    asyncio.run(upload_socials())
