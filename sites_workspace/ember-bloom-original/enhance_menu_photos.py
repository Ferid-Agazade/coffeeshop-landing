"""Sharpen menu photos for phone and laptop screens."""
from pathlib import Path

from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent / "assets" / "menu_items"


def enhance(path: Path) -> tuple[int, int]:
    image = Image.open(path).convert("RGB")
    image = image.resize((image.width * 2, image.height * 2), Image.Resampling.LANCZOS)
    image = ImageEnhance.Sharpness(image).enhance(1.35)
    image = ImageEnhance.Contrast(image).enhance(1.12)
    image = ImageEnhance.Color(image).enhance(1.15)
    image.save(path, "JPEG", quality=90, optimize=True)
    return image.size


def main() -> None:
    files = sorted(ROOT.glob("*.jpg"))
    if len(files) != 39:
        raise SystemExit(f"expected 39 photos, found {len(files)}")
    for path in files:
        width, height = enhance(path)
        print(f"{path.name} {width}x{height}")


if __name__ == "__main__":
    main()
