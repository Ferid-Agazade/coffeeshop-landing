import subprocess, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

bg = "content_factory/output/test_frame.png"
audio = "content_factory/output/test_voice.mp3"
video = "content_factory/output/test_release.mp4"

img = Image.new("RGB", (1080, 1920), (11, 15, 25))
draw = ImageDraw.Draw(img)
draw.rounded_rectangle([70, 260, 1010, 1660], radius=48, fill=(20, 27, 45), outline=(56, 189, 248), width=4)
try:
    f1 = ImageFont.truetype("arialbd.ttf", 44)
    f2 = ImageFont.truetype("arialbd.ttf", 74)
    f3 = ImageFont.truetype("arial.ttf", 50)
except Exception:
    f1 = f2 = f3 = ImageFont.load_default()

draw.text((130, 340), "AI FLOW LAB  |  @AIFLOWLAB101", fill=(56, 189, 248), font=f1)
draw.text((130, 460), "Stop Trusting AI\nWithout Footnotes.", fill=(255, 255, 255), font=f2)
draw.text((130, 720), "1. Compare cited primary docs\n2. Verify dates & pricing manually\n3. Save 15 mins per research task", fill=(203, 213, 225), font=f3)
draw.rounded_rectangle([130, 1420, 950, 1560], radius=28, fill=(56, 189, 248))
draw.text((195, 1462), "Full Prompt -> t.me/aiflowlab101", fill=(11, 15, 25), font=f1)
img.save(bg)

subprocess.run([
    imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loop", "1", "-i", bg, "-i", audio,
    "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k",
    "-pix_fmt", "yuv420p", "-shortest", video
], check=True)
print("READY:", video)
