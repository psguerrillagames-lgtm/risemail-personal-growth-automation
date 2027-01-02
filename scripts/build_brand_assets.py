"""Generate permanent, reusable RiseMail brand assets and Gmail-compatible GIFs.

Run once whenever updating master brand artwork:
    .venv/Scripts/python.exe scripts/build_brand_assets.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_RISI = PROJECT_ROOT / "assets" / "daily_mascot.png"
BRAND_DIR = PROJECT_ROOT / "assets" / "brand"
AMBIENT_DIR = PROJECT_ROOT / "assets" / "ambient"

CANVAS_SIZE = 320
FRAME_COUNT = 18
FRAME_DURATION_MS = 95


def _rounded_mask(size: int, radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def _draw_four_point_star(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    outer: float,
    inner: float,
    fill: tuple[int, int, int, int],
) -> None:
    points = []
    for i in range(8):
        angle = i * (math.pi / 4) - (math.pi / 2)
        radius = outer if i % 2 == 0 else inner
        points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
    draw.polygon(points, fill=fill)


def build_logo_icon_png() -> Path:
    """Render the signature RiseMail envelope + golden rising star symbol as a PNG."""
    size = 192
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded envelope outline (twilight lavender)
    env_color = (196, 181, 253, 255)
    draw.rounded_rectangle((18, 60, 174, 168), radius=24, outline=env_color, width=12)
    draw.line([(24, 72), (96, 124), (168, 72)], fill=env_color, width=12, joint="curve")

    # Rising golden star emerging from the top flap
    _draw_four_point_star(draw, 96, 54, outer=42, inner=14, fill=(253, 224, 71, 255))
    _draw_four_point_star(draw, 96, 54, outer=24, inner=9, fill=(254, 249, 195, 255))

    out_path = BRAND_DIR / "risemail_icon.png"
    img.save(out_path, optimize=True)
    return out_path


def _load_master_risi() -> Image.Image:
    if not SOURCE_RISI.exists():
        raise FileNotFoundError(f"Master Risi artwork not found at {SOURCE_RISI}")
    base = Image.open(SOURCE_RISI).convert("RGBA").resize((CANVAS_SIZE, CANVAS_SIZE), Image.Resampling.LANCZOS)
    return base


def build_static_risi(base: Image.Image) -> Path:
    """Save the crisp rounded static fallback image of Risi."""
    out = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
    out.paste(base, (0, 0), _rounded_mask(CANVAS_SIZE, 42))
    out_path = BRAND_DIR / "risi_static.png"
    out.save(out_path, optimize=True)
    return out_path


def _save_gif(frames: list[Image.Image], out_path: Path) -> None:
    palette_frames = [frame.convert("RGB").quantize(colors=128, method=Image.Quantize.FASTOCTREE) for frame in frames]
    palette_frames[0].save(
        out_path,
        save_all=True,
        append_images=palette_frames[1:],
        duration=FRAME_DURATION_MS,
        loop=0,
        optimize=True,
    )


def build_floating_stars_gif(base: Image.Image) -> Path:
    rng = random.Random(42)
    stars = [
        (rng.randint(20, CANVAS_SIZE - 20), rng.randint(18, CANVAS_SIZE - 70), rng.uniform(5, 11), rng.uniform(0, 2 * math.pi))
        for _ in range(16)
    ]
    streaks = [(rng.randint(25, CANVAS_SIZE - 25), rng.uniform(0, 1.0)) for _ in range(4)]
    frames: list[Image.Image] = []

    for f in range(FRAME_COUNT):
        t = f / FRAME_COUNT
        overlay = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        for sx, start_t in streaks:
            p = (t + start_t) % 1.0
            y = -20 + p * (CANVAS_SIZE - 40)
            alpha = int(200 * math.sin(p * math.pi))
            draw.line([(sx, y - 28), (sx, y)], fill=(253, 224, 71, alpha // 2), width=2)
            _draw_four_point_star(draw, sx, y, outer=6, inner=2.2, fill=(254, 240, 138, alpha))

        for x, y, r, phase in stars:
            pulse = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(2 * math.pi * t + phase))
            alpha = int(255 * pulse)
            _draw_four_point_star(draw, x, y, outer=r * pulse, inner=r * 0.32 * pulse, fill=(254, 240, 138, alpha))

        comp = Image.alpha_composite(base, overlay)
        framed = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (18, 14, 46, 255))
        framed.paste(comp, (0, 0), _rounded_mask(CANVAS_SIZE, 42))
        frames.append(framed)

    out_path = AMBIENT_DIR / "risi_floating_stars.gif"
    _save_gif(frames, out_path)
    return out_path


def build_snowfall_gif(base: Image.Image) -> Path:
    rng = random.Random(7)
    flakes = [
        (rng.randint(0, CANVAS_SIZE), rng.uniform(0, 1.0), rng.uniform(2.5, 5.5), rng.uniform(0, 2 * math.pi))
        for _ in range(28)
    ]
    tint = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (56, 114, 180, 42))
    tinted_base = Image.alpha_composite(base, tint)
    frames: list[Image.Image] = []

    for f in range(FRAME_COUNT):
        t = f / FRAME_COUNT
        overlay = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        for bx, offset, r, phase in flakes:
            p = (t + offset) % 1.0
            y = p * CANVAS_SIZE
            x = (bx + math.sin(2 * math.pi * t + phase) * 10) % CANVAS_SIZE
            alpha = int(235 * (0.55 + 0.45 * math.sin(p * math.pi)))
            draw.ellipse((x - r, y - r, x + r, y + r), fill=(224, 242, 254, alpha))
        comp = Image.alpha_composite(tinted_base, overlay)
        framed = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (15, 29, 58, 255))
        framed.paste(comp, (0, 0), _rounded_mask(CANVAS_SIZE, 42))
        frames.append(framed)

    out_path = AMBIENT_DIR / "risi_snowfall.gif"
    _save_gif(frames, out_path)
    return out_path


def build_rain_droplets_gif(base: Image.Image) -> Path:
    rng = random.Random(19)
    drops = [(rng.randint(-30, CANVAS_SIZE), rng.uniform(0, 1.0), rng.randint(14, 24)) for _ in range(30)]
    tint = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (14, 48, 80, 55))
    tinted_base = Image.alpha_composite(base, tint)
    frames: list[Image.Image] = []

    for f in range(FRAME_COUNT):
        t = f / FRAME_COUNT
        overlay = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        for bx, offset, length in drops:
            p = (t + offset) % 1.0
            y = p * (CANVAS_SIZE + 30) - 15
            x = (bx + p * 36) % (CANVAS_SIZE + 20)
            draw.line([(x, y), (x + 4, y + length)], fill=(125, 211, 252, 185), width=2)
        comp = Image.alpha_composite(tinted_base, overlay)
        framed = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (15, 32, 48, 255))
        framed.paste(comp, (0, 0), _rounded_mask(CANVAS_SIZE, 42))
        frames.append(framed)

    out_path = AMBIENT_DIR / "risi_rain_droplets.gif"
    _save_gif(frames, out_path)
    return out_path


def build_sunshine_sparkles_gif(base: Image.Image) -> Path:
    rng = random.Random(23)
    motes = [
        (rng.randint(18, CANVAS_SIZE - 18), rng.uniform(0, 1.0), rng.uniform(3, 8), rng.uniform(0, 2 * math.pi))
        for _ in range(20)
    ]
    tint = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (251, 191, 36, 30))
    tinted_base = Image.alpha_composite(base, tint)
    frames: list[Image.Image] = []

    for f in range(FRAME_COUNT):
        t = f / FRAME_COUNT
        overlay = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        for bx, offset, r, phase in motes:
            p = (t + offset) % 1.0
            y = CANVAS_SIZE - p * CANVAS_SIZE
            x = bx + math.sin(2 * math.pi * t + phase) * 8
            alpha = int(220 * math.sin(p * math.pi))
            _draw_four_point_star(draw, x, y, outer=r, inner=r * 0.35, fill=(253, 224, 71, alpha))
        comp = Image.alpha_composite(tinted_base, overlay)
        framed = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (42, 29, 61, 255))
        framed.paste(comp, (0, 0), _rounded_mask(CANVAS_SIZE, 42))
        frames.append(framed)

    out_path = AMBIENT_DIR / "risi_sunshine_sparkles.gif"
    _save_gif(frames, out_path)
    return out_path


def build_spring_petals_gif(base: Image.Image) -> Path:
    rng = random.Random(31)
    petals = [
        (rng.randint(0, CANVAS_SIZE), rng.uniform(0, 1.0), rng.uniform(5, 9), rng.uniform(0, 2 * math.pi))
        for _ in range(22)
    ]
    tint = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (244, 114, 182, 26))
    tinted_base = Image.alpha_composite(base, tint)
    frames: list[Image.Image] = []

    for f in range(FRAME_COUNT):
        t = f / FRAME_COUNT
        overlay = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        for bx, offset, r, phase in petals:
            p = (t + offset) % 1.0
            y = p * CANVAS_SIZE
            x = (bx + math.sin(2 * math.pi * t + phase) * 18) % CANVAS_SIZE
            alpha = int(225 * (0.5 + 0.5 * math.sin(p * math.pi)))
            draw.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(249, 168, 212, alpha))
        comp = Image.alpha_composite(tinted_base, overlay)
        framed = Image.new("RGBA", (CANVAS_SIZE, CANVAS_SIZE), (41, 21, 59, 255))
        framed.paste(comp, (0, 0), _rounded_mask(CANVAS_SIZE, 42))
        frames.append(framed)

    out_path = AMBIENT_DIR / "risi_spring_petals.gif"
    _save_gif(frames, out_path)
    return out_path


def main() -> None:
    BRAND_DIR.mkdir(parents=True, exist_ok=True)
    AMBIENT_DIR.mkdir(parents=True, exist_ok=True)

    outputs: list[Path] = []
    outputs.append(build_logo_icon_png())

    base = _load_master_risi()
    outputs.append(build_static_risi(base))
    outputs.append(build_floating_stars_gif(base))
    outputs.append(build_snowfall_gif(base))
    outputs.append(build_rain_droplets_gif(base))
    outputs.append(build_sunshine_sparkles_gif(base))
    outputs.append(build_spring_petals_gif(base))

    for path in outputs:
        size_kb = path.stat().st_size / 1024
        print(f"Built {path.relative_to(PROJECT_ROOT)} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
