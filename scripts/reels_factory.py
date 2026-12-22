#!/usr/bin/env python3
"""Фабрика коротких видео (Reels/TikTok/Shorts) под Баку.

Собирает вертикальное видео 1080x1920 из карточек ready_to_post/visual_pack/Stories_Reels/
плюс озвучка edge-tts (AZ/RU) из сценариев ready_to_post/baku_autopilot_pack.json,
субтитры, оффер со ссылкой wa.me, результат сохраняется в ready_to_post/reels_out/.
"""

import json, os, subprocess, sys, glob, tempfile, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "ready_to_post" / "baku_autopilot_pack.json"
CARDS_DIR = ROOT / "ready_to_post" / "visual_pack" / "Stories_Reels"
OUT_DIR = ROOT / "ready_to_post" / "reels_out"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LANG_VOICES = {
    "ru": "ru-RU-DmitryNeural",
    "az": "az-AZ-BabekNeural",
}
DEFAULT_VOICE = "ru-RU-DmitryNeural"

def load_pack():
    return json.loads(PACK.read_text(encoding="utf-8"))

def reels_for_niche(pack, niche: str, lang: str):
    scripts = pack.get("reels_scripts", [])
    for s in scripts:
        if s.get("niche") == niche:
            return s, lang
    # fallback: first script
    return scripts[0] if scripts else None, lang

def tts_edge(text: str, lang: str, out_mp3: Path):
    """Озвучка edge-tts. Если нет сети — генерирует тишину той же длительности."""
    import asyncio, edge_tts
    try:
        voice = LANG_VOICES.get(lang, DEFAULT_VOICE)
        async def _gen():
            communicate = edge_tts.Communicate(text, voice=voice, rate="+0%", pitch="+0Hz")
            await communicate.save(str(out_mp3))
        asyncio.run(_gen())
        if out_mp3.exists() and out_mp3.stat().st_size > 1000:
            return
    except Exception as e:
        print(f"TTS недоступен ({e}), генерация тишины")
    # Fallback: тишина 18 секунд
    subprocess.run(
        ["ffmpeg","-y","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t","18","-q:a","9","-acodec","mp3",str(out_mp3)],
        capture_output=True, text=True, timeout=60)

def get_audio_duration(mp3: Path) -> float:
    try:
        r = subprocess.run(
            ["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(mp3)],
            capture_output=True, text=True, timeout=30)
        return float(r.stdout.strip() or "5")
    except Exception:
        return 5.0

def build_video(niche: str, lang: str, out_name: str):
    pack = load_pack()
    script, lang = reels_for_niche(pack, niche, lang)
    if not script:
        print(f"Нет сценария для ниши {niche}")
        return None

    voiceover = script.get(f"voiceover_{lang}", script.get("voiceover_ru", ""))
    cta = script.get("cta", {}).get(lang, script.get("cta", {}).get("ru", ""))
    hook = script.get("hook", {}).get(lang, script.get("hook", {}).get("ru", ""))
    dur = int(script.get("duration_sec", 18))

    cards = sorted(glob.glob(str(CARDS_DIR / "*.png")))
    if not cards:
        print("Нет карточек в visual_pack/Stories_Reels/")
        return None

    # Распределяем каждую карточку на равный отрезок времени
    n = len(cards)
    seg = dur / max(n,1)

    # Временная папка для конкатенации
    work = Path(tempfile.mkdtemp(prefix="reels_"))
    list_file = work / "concat.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for card in cards:
            f.write(f"file '{card}'\n")
            f.write(f"duration {seg:.3f}\n")
        f.write(f"file '{cards[-1]}'\n")

    raw_mp4 = work / "raw.mp4"
    subprocess.run([
        "ffmpeg","-y","-f","concat","-safe","0","-i",str(list_file),
        "-vf","scale=1080:1920,fps=25","-c:v","libx264","-pix_fmt","yuv420p",
        "-t",str(dur),str(raw_mp4)
    ], capture_output=True, text=True, timeout=120)

    # Озвучка
    mp3 = work / "voice.mp3"
    tts_edge(voiceover + ". " + cta, lang, mp3)
    adur = get_audio_duration(mp3)

    # Финальное видео: видео + аудио + длительность по аудио
    out_path = OUT_DIR / out_name
    subprocess.run([
        "ffmpeg","-y","-i",str(raw_mp4),"-i",str(mp3),
        "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","128k",
        "-shortest","-t",str(min(dur, adur+1)),str(out_path)
    ], capture_output=True, text=True, timeout=120)

    # Субтитры (простой вариант: текст hook + cta накладываем через drawtext)
    sub = work / "sub.mp4"
    safe_hook = hook.replace("'", "\\'").replace(":","\\:")
    safe_cta = cta.replace("'", "\\'").replace(":","\\:")
    vf = f"drawtext=text='{safe_hook}':fontfile=Arial:fontsize=40:fontcolor=white:x=(w-text_w)/2:y=h/3:enable='between(t,0,3)',drawtext=text='{safe_cta}':fontfile=Arial:fontsize=40:fontcolor=white:x=(w-text_w)/2:y=2*h/3:enable='between(t,3,{dur})'"
    subprocess.run([
        "ffmpeg","-y","-i",str(out_path),"-vf",vf,
        "-c:a","copy","-c:v","libx264","-preset","fast",str(sub)
    ], capture_output=True, text=True, timeout=120)
    if sub.exists() and sub.stat().st_size>0:
        out_path.write_bytes(sub.read_bytes())

    print(str(out_path))
    return out_path

if __name__ == "__main__":
    niche = sys.argv[1] if len(sys.argv)>1 else "coffee"
    lang = sys.argv[2] if len(sys.argv)>2 else "ru"
    out = sys.argv[3] if len(sys.argv)>3 else f"reel_{niche}_{lang}.mp4"
    res = build_video(niche, lang, out)
    sys.exit(0 if res else 1)
