"""prepare_reels_9x16.py

Utility to convert raw vertical video files to Instagram/TikTok/Youtube Shorts ready format.
Requirements: ffmpeg (must be in PATH) and opencv-python installed.
Usage example:
    python -m scripts.prepare_reels_9x16 <input_dir> <output_dir>

The script:
- Scans input directory for *.mp4 files.
- For each file:
    * Uses ffmpeg to resize/crop to 1080x1920 (9:16), 60fps.
    * Normalizes audio to -14 LUFS using ffmpeg loudnorm.
    * Saves to output directory preserving filename.
- Prints a summary.
"""

import sys
import os
import subprocess
from pathlib import Path

def process_video(input_path: Path, output_path: Path):
    """Run ffmpeg to convert video to 1080x1920 9:16, 60fps, audio -14 LUFS."""
    cmd = [
        "ffmpeg",
        "-y",  # overwrite output
        "-i", str(input_path),
        # Scale and crop to 1080x1920 while preserving aspect ratio
        "-vf", "scale=w=1080:h=1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
        "-r", "60",  # set frame rate
        # Audio loudness normalization to -14 LUFS
        "-af", "loudnorm=I=-14:TP=-1:LRA=11",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "192k",
        str(output_path),
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        print(f"Processed {input_path.name} -> {output_path.name}")
    except subprocess.CalledProcessError as e:
        print(f"Error processing {input_path.name}: {e}")

def main():
    if len(sys.argv) != 3:
        print("Usage: python -m scripts.prepare_reels_9x16 <input_dir> <output_dir>")
        sys.exit(1)
    input_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(parents=True, exist_ok=True)
    for video_file in input_dir.glob("*.mp4"):
        output_file = output_dir / video_file.name
        process_video(video_file, output_file)
    print("All videos processed.")

if __name__ == "__main__":
    main()
