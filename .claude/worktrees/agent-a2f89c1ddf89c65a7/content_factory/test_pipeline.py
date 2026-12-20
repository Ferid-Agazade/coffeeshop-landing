import asyncio, os, subprocess, sys, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts
import imageio_ffmpeg

OUT_DIR = Path("content_factory/output")
OUT_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_PATH = OUT_DIR / "test_release.mp4"
AUDIO_PATH = OUT_DIR / "test_voice.mp3"

SCRIPT = (
    "Stop trusting AI summaries without checking the footnote. "
    "When researching technical specs or pricing, generic answers often hallucinate old dates. "
    "Use Perplexity with primary source citations, open the top two links, and verify manually. "
    "Full prompt checklist is pinned in AI Flow Lab on Telegram. Link in bio."
)

SLIDES = [
    ("STOP TRUSTING", "AI SUMMARIES BLINDLY", "#0F172A", "#38BDF8"),
    ("ALWAYS CHECK", "PRIMARY FOOTNOTES", "#111827", "#A855F7"),
    ("VERIFY DATES &", "PRICING IN 20 SEC", "#090D16", "#34D399"),
    ("FULL WORKFLOW IN", "TELEGRAM @AIFLOWLAB101", "#0F172A", "#FBBF24"),
]

# Add logo to final slide
LOGO_PATH = Path("content_factory/assets/youtube_cats_avatar.png")

async def generate_voice_with_retry(script: str, voice: str = "en-US-ChristopherNeural",
                                     rate: str = "+8%", max_retries: int = 3, min_size_kb: int = 30) -> str:
    """Generate voiceover with retries and size validation."""
    for attempt in range(1, max_retries + 1):
        print(f"🎙 Генерация озвучки (попытка {attempt}/{max_retries})...")
        communicate = edge_tts.Communicate(script, voice=voice, rate=rate)
        await communicate.save(str(AUDIO_PATH))

        # Validate file size
        size_kb = AUDIO_PATH.stat().st_size // 1024
        print(f"   Размер MP3: {size_kb} KB")

        if size_kb >= min_size_kb:
            print(f"✅ Озвучка прошла валидацию: {size_kb} KB >= {min_size_kb} KB")
            return str(AUDIO_PATH)
        else:
            print(f"⚠️ Файл слишком мал ({size_kb} KB < {min_size_kb} KB), повтор...")
            if attempt < max_retries:
                await asyncio.sleep(2)

    raise RuntimeError(f"Failed to generate valid audio after {max_retries} attempts (min {min_size_kb} KB)")

async def build_video():
    # Generate voiceover with validation
    await generate_voice_with_retry(SCRIPT)

    print("🎨 Генерация вертикальных слайдов 1080x1920...")
    slide_paths = []
    for i, (line1, line2, bg, accent) in enumerate(SLIDES):
        img = Image.new("RGB", (1080, 1920), bg)
        draw = ImageDraw.Draw(img)
        draw.rectangle([80, 620, 1000, 1300], outline=accent, width=6)
        try:
            font_big = ImageFont.truetype("arialbd.ttf", 74)
            font_sub = ImageFont.truetype("arial.ttf", 44)
        except Exception:
            font_big = ImageFont.load_default()
            font_sub = ImageFont.load_default()
        draw.text((130, 760), line1, fill="#FFFFFF", font=font_big)
        draw.text((130, 880), line2, fill=accent, font=font_big)
        draw.text((130, 1140), "AI FLOW LAB  |  @aiflowlab101", fill="#94A3B8", font=font_sub)

        # Add logo to last slide
        if i == len(SLIDES) - 1 and LOGO_PATH.exists():
            try:
                logo_img = Image.open(LOGO_PATH).convert("RGBA")
                logo_size = 180
                logo_img = logo_img.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
                logo_x = (1080 - logo_size) // 2
                logo_y = 1400
                img.paste(logo_img, (logo_x, logo_y), logo_img)
            except Exception as e:
                print(f"   Warning: Could not add logo: {e}")

        p = OUT_DIR / f"slide_{i}.png"
        img.save(p)
        slide_paths.append(p)

    concat_txt = OUT_DIR / "slides.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in slide_paths:
            f.write(f"file '{p.name}'\nduration 4.2\n")
        f.write(f"file '{slide_paths[-1].name}'\n")

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    print("🎬 Сборка финального MP4 через FFmpeg...")
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(AUDIO_PATH),
        "-vf", "scale=1080:1920,format=yuv420p",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        str(VIDEO_PATH)
    ]
    result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    print(f"✅ Видео готово: {VIDEO_PATH} ({VIDEO_PATH.stat().st_size // 1024} KB)")

async def send_to_telegram():
    """Send the generated video to Telegram for quality check."""
    try:
        import requests
        from dotenv import load_dotenv
        load_dotenv()

        bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        chat_id = os.getenv("TELEGRAM_CHAT_ID", "1646307627")

        if not bot_token:
            print("⚠️ TELEGRAM_BOT_TOKEN not set in .env")
            return

        print(f"📤 Отправка видео в Telegram (chat_id={chat_id})...")
        url = f"https://api.telegram.org/bot{bot_token}/sendVideo"

        with open(VIDEO_PATH, "rb") as f:
            files = {"video": f}
            data = {
                "chat_id": chat_id,
                "caption": "🧪 Test release video - AI Flow Lab\n\nVoice: en-US-ChristopherNeural +8%\nSlides: 4 dynamic scenes + logo\nQuality check for pipeline",
                "parse_mode": "Markdown"
            }
            resp = requests.post(url, files=files, data=data, timeout=120)
            result = resp.json()

            if result.get("ok"):
                print("✅ Видео успешно отправлено в Telegram!")
            else:
                print(f"❌ Ошибка отправки: {result}")
    except Exception as e:
        print(f"❌ Ошибка отправки в Telegram: {e}")

if __name__ == "__main__":
    asyncio.run(build_video())
    asyncio.run(send_to_telegram())
