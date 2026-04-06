#!/usr/bin/env python3
"""Generate MVP social image assets for Meridian Journal day2 packs.

Outputs:
  - IG portrait slides: 1080x1350
  - Pinterest pins:     1000x1500
"""

from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

IG_SIZE = (1080, 1350)
PIN_SIZE = (1000, 1500)

BG = (7, 7, 8)
FG = (245, 245, 245)
MUTED = (150, 150, 150)
ACCENT = (220, 220, 220)


def load_font(size: int, serif: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    # Prioritize common macOS serif/sans fonts, fallback to PIL default.
    candidates = []
    if serif:
        candidates = [
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
            "/Library/Fonts/Times New Roman.ttf",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Helvetica.ttc",
            "/System/Library/Fonts/SFNS.ttf",
        ]

    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            pass
    return ImageFont.load_default()


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines = []
    current = words[0]
    for w in words[1:]:
        trial = f"{current} {w}"
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] <= max_width:
            current = trial
        else:
            lines.append(current)
            current = w
    lines.append(current)
    return lines


def render_card(path: Path, size: tuple[int, int], title: str, body: str, footer: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", size, BG)
    draw = ImageDraw.Draw(image)

    title_font = load_font(72, serif=True)
    body_font = load_font(42, serif=False)
    footer_font = load_font(28, serif=False)

    width, height = size
    pad_x = int(width * 0.09)
    top_y = int(height * 0.10)
    max_w = width - 2 * pad_x

    # Top brand rule
    draw.line((pad_x, top_y - 28, width - pad_x, top_y - 28), fill=ACCENT, width=3)
    draw.text((pad_x, top_y - 72), "MERIDIAN JOURNAL", font=footer_font, fill=MUTED)

    y = top_y
    for line in wrap_lines(draw, title, title_font, max_w):
        draw.text((pad_x, y), line, font=title_font, fill=FG)
        y += int(title_font.size * 1.2)

    y += 26
    for line in wrap_lines(draw, body, body_font, max_w):
        draw.text((pad_x, y), line, font=body_font, fill=FG)
        y += int(body_font.size * 1.35)

    # Footer
    foot_y = height - int(height * 0.10)
    draw.line((pad_x, foot_y - 18, width - pad_x, foot_y - 18), fill=(70, 70, 70), width=2)
    draw.text((pad_x, foot_y), footer, font=footer_font, fill=MUTED)

    image.save(path, "PNG", optimize=True)


def generate_ig_series(day: str, post_id: str, slides: list[str]) -> list[Path]:
    out = []
    for idx, text in enumerate(slides, start=1):
        title = f"Slide {idx}"
        body = text
        footer = f"{post_id}  |  {day}"
        p = ASSETS / day / f"{post_id}_slide_{idx:02d}.png"
        render_card(p, IG_SIZE, title, body, footer)
        out.append(p)
    return out


def generate_pins(day: str, pins: list[tuple[str, str]]) -> list[Path]:
    out = []
    for content_id, title in pins:
        p = ASSETS / day / f"{content_id}.png"
        render_card(
            p,
            PIN_SIZE,
            title=title,
            body="Research-led city lens for travelers who want context, not just coordinates.",
            footer=f"{content_id}  |  {day}",
        )
        out.append(p)
    return out


def main() -> None:
    # 2026-04-06
    ig2_slides = [
        "A city is a system, not a checklist.",
        "Top lists tell you where to go. They rarely tell you why places matter.",
        "In Shanghai, atmosphere is an economic signal.",
        "Old streets are not background; they are cultural infrastructure.",
        "When you notice small systems, the city becomes legible.",
        "From Alleys to Aesthetics — link in bio.",
    ]
    generate_ig_series("2026-04-06", "ig_post_02", ig2_slides)
    generate_pins(
        "2026-04-06",
        [
            ("pin_05", "A City Is a System, Not a Checklist"),
            ("pin_06", "How to Read Shanghai Before You Land"),
            ("pin_07", "Travel Better by Reading Local Logic"),
            ("pin_08", "Shanghai Playbook for Cultural Travelers"),
        ],
    )

    # 2026-04-07
    ig3_slides = [
        "Good trips start before the flight.",
        "Pre-trip research changes what you notice on the street.",
        "In Shanghai, consumption is often social signaling.",
        "City texture comes from everyday systems, not just flagship stores.",
        "The more legible a city becomes, the less random your choices feel.",
        "Read the Shanghai playbook — link in bio.",
    ]
    generate_ig_series("2026-04-07", "ig_post_03", ig3_slides)
    generate_pins(
        "2026-04-07",
        [
            ("pin_09", "Good Trips Start Before the Flight"),
            ("pin_10", "How to Build a City Lens Before You Travel"),
            ("pin_11", "Interpretive Travel in Shanghai"),
            ("pin_12", "Meridian Journal: Research-Led Travel"),
        ],
    )

    print(f"Generated assets under: {ASSETS}")


if __name__ == "__main__":
    main()

