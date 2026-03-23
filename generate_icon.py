"""
Run this once to generate the app icon:
    python generate_icon.py
Creates: assets/icon.ico and assets/icon.png
"""

import os
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def generate_icon():
    sizes = [256, 128, 64, 48, 32, 16]
    images = []

    for size in sizes:
        img  = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Background rounded rect
        pad = max(1, size // 16)
        r   = size // 5
        bg_color = (13, 26, 46, 255)       # #0d1a2e
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=r, fill=bg_color
        )

        # Accent bar at top
        bar_h = max(2, size // 12)
        draw.rounded_rectangle(
            [pad, pad, size - pad, pad + bar_h],
            radius=r, fill=(79, 126, 247, 255)   # #4f7ef7
        )

        # "SN" text centered
        font_size = max(8, size // 3)
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except Exception:
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
            except Exception:
                font = ImageFont.load_default()

        text = "SN"
        bbox = draw.textbbox((0, 0), text, font=font)
        tw   = bbox[2] - bbox[0]
        th   = bbox[3] - bbox[1]
        tx   = (size - tw) // 2
        ty   = (size - th) // 2 + max(2, size // 20)

        # Shadow
        draw.text((tx + 1, ty + 1), text, font=font,
                  fill=(0, 0, 0, 120))
        # Main text
        draw.text((tx, ty), text, font=font,
                  fill=(255, 255, 255, 255))

        # Mic dot indicator
        dot_r = max(2, size // 14)
        dot_x = size - pad - dot_r - max(1, size // 20)
        dot_y = size - pad - dot_r - max(1, size // 20)
        draw.ellipse(
            [dot_x - dot_r, dot_y - dot_r,
             dot_x + dot_r, dot_y + dot_r],
            fill=(52, 208, 88, 255)   # #34d058 green
        )

        images.append(img)

    # Save PNG (largest)
    png_path = os.path.join(ASSETS_DIR, "icon.png")
    images[0].save(png_path)
    print(f"Saved: {png_path}")

    # Save ICO (all sizes)
    ico_path = os.path.join(ASSETS_DIR, "icon.ico")
    images[0].save(
        ico_path,
        format="ICO",
        sizes=[(s, s) for s in sizes]
    )
    print(f"Saved: {ico_path}")
    return ico_path, png_path


if __name__ == "__main__":
    ico, png = generate_icon()
    print(f"\nIcon generated successfully!")
    print(f"ICO: {ico}")
    print(f"PNG: {png}")