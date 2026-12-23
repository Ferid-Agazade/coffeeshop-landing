r"""Windows: python build_scroll_frames.py "C:\Video\Kling clip.mp4"
Requires ffmpeg (libwebp) and ffprobe on PATH. Output next to this script.
Use --replace to keep an existing frames directory as a timestamped backup.
"""
import argparse
import json
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

COUNT = 60
ROOT = Path(__file__).resolve().parent

def build(src, replace):
    dest = ROOT / "frames"
    if not src.is_file() or src.suffix.lower() != ".mp4":
        raise ValueError("Choose an existing MP4 file.")
    if dest.is_symlink() or getattr(dest, "is_junction", lambda: False)():
        raise ValueError("Refusing to replace a linked directory.")
    if dest.exists() and (not dest.is_dir() or (any(dest.iterdir()) and not replace)):
        raise ValueError("frames already exists. Move it or pass --replace to back it up.")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise ValueError(f"Add {tool}.exe to PATH.")
    probe = subprocess.check_output([
        "ffprobe","-v","error","-select_streams","V:0","-count_frames",
        "-show_entries","stream=nb_read_frames","-of","json",str(src)])
    streams = json.loads(probe)["streams"]
    if not streams:
        raise ValueError("No video stream found.")
    n = int(streams[0].get("nb_read_frames", "0"))
    if n < 1:
        raise ValueError("No decodable frames.")
    # Sample by decoded frame index, including both key poses, even for VFR.
    indices = [round(i*(n-1)/(COUNT-1)) for i in range(COUNT)]
    distinct = sorted(set(indices))
    select = "+".join(f"eq(n\\,{i})" for i in distinct)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        stage = Path(tmp) / "frames"
        stage.mkdir()
        subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(src),
            "-map","0:V:0","-an","-vf",f"select={select},scale=1280:-2:flags=lanczos,setsar=1,format=yuv420p",
            "-fps_mode","passthrough","-c:v","libwebp","-quality","82","-compression_level","5",
            "-start_number","1",str(Path(tmp)/"sample_%04d.webp")],check=True)
        for j,index in enumerate(indices,1):
            sample = Path(tmp)/f"sample_{distinct.index(index)+1:04d}.webp"
            with sample.open("rb") as f:
                h = f.read(12)
            if h[:4]!=b"RIFF" or h[8:]!=b"WEBP" or sample.stat().st_size<=12:
                raise ValueError(f"Bad frame {j}")
            shutil.copyfile(sample,stage/f"frame_{j:04d}.webp")
        backup = ROOT / datetime.now().strftime("frames_backup_%Y%m%d_%H%M%S_%f")
        if dest.exists():
            dest.rename(backup)
            print("Backup:",backup.name)
        try:
            stage.rename(dest)
        except OSError:
            if backup.exists() and not dest.exists():
                backup.rename(dest)
            raise
    print(f"60 WebP files, {len(distinct)} unique source positions, width 1280, quality 82")
    print('const FRAMES = {"dir":"frames/","count":60};')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video",type=Path)
    parser.add_argument("--replace",action="store_true")
    args = parser.parse_args()
    try:
        build(args.video.resolve(),args.replace)
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        parser.exit(1,f"Error: {exc}\n")
