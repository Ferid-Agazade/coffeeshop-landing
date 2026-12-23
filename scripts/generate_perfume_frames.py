import os
from PIL import Image, ImageDraw, ImageFilter
import math
import random

def generate_frames():
    output_dir = "sites_workspace/niche-perfume-baku/frames"
    os.makedirs(output_dir, exist_ok=True)

    width, height = 1280, 720
    num_frames = 60

    for i in range(1, num_frames + 1):
        # Progress 0.0 to 1.0
        t = (i - 1) / (num_frames - 1)

        # Create background (Basalt)
        img = Image.new("RGB", (width, height), (15, 15, 18))
        draw = ImageDraw.Draw(img)

        # Simple grain for basalt
        for _ in range(2000):
            x = random.randint(0, width-1)
            y = random.randint(0, height-1)
            c = random.randint(10, 25)
            draw.point((x, y), fill=(c, c, c+2))

        # Central Bottle logic
        # Scale and rotation effect
        bottle_w = 200
        bottle_h = 350
        cx, cy = width // 2, height // 2

        # Animation: bottle slowly rises and rotates
        curr_y = cy + (1.0 - t) * 100 - 50
        angle = math.sin(t * math.pi) * 5 # slight wobble

        # Create a layer for the bottle to rotate
        bottle_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        b_draw = ImageDraw.Draw(bottle_layer)

        # Bottle Body (Dark Glass)
        bx1, by1 = cx - bottle_w//2, curr_y - bottle_h//2
        bx2, by2 = cx + bottle_w//2, curr_y + bottle_h//2

        # Draw glass with gradient-like highlights
        b_draw.rounded_rectangle([bx1, by1, bx2, by2], radius=20, fill=(30, 30, 35, 230), outline=(60, 60, 70, 255), width=2)

        # Glossy highlight
        b_draw.line([bx1+30, by1+20, bx1+30, by2-20], fill=(100, 100, 120, 100), width=5)

        # Gold Cap
        cap_w = 120
        cap_h = 60
        cx1, cy1 = cx - cap_w//2, by1 - cap_h + 5
        cx2, cy2 = cx + cap_w//2, by1 + 5
        b_draw.rounded_rectangle([cx1, cy1, cx2, cy2], radius=5, fill=(212, 175, 55, 255)) # Gold color

        # Cap highlight
        b_draw.line([cx1+10, cy1+5, cx1+10, cy2-5], fill=(255, 240, 150, 150), width=3)

        # Flying drops (Amber/Saffron)
        for d in range(15):
            # Deterministic seed for each drop but animated
            random.seed(d * 100)
            orig_x = random.randint(cx - 300, cx + 300)
            orig_y = random.randint(cy - 300, cy + 300)

            # Move drops based on t
            dx = orig_x + math.cos(t * 2 + d) * 50
            dy = orig_y + math.sin(t * 2 + d) * 50 - (t * 150)

            size = random.randint(4, 8)
            # Amber color
            drop_color = (255, 120, 0, 200) if d % 2 == 0 else (200, 50, 0, 200)
            b_draw.ellipse([dx, dy, dx+size, dy+size], fill=drop_color)

        # Rotate layer
        rotated_bottle = bottle_layer.rotate(angle, resample=Image.BICUBIC, center=(cx, cy))
        img.paste(rotated_bottle, (0, 0), rotated_bottle)

        # Save as WEBP
        frame_path = os.path.join(output_dir, f"frame_{i:04d}.webp")
        img.save(frame_path, "WEBP", quality=85)

    print(f"Generated {num_frames} frames in {output_dir}")

if __name__ == "__main__":
    generate_frames()
