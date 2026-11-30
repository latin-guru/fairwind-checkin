#!/usr/bin/env python3
"""Regenerate the LinkedIn / Open Graph preview card.

Writes static/og-preview.png (1200×627). The running app only serves that
file; Pillow is not an application dependency.

    pip install pillow
    python scripts/generate_og_preview.py

Prefers Inter, then Liberation Sans, then DejaVu Sans. The committed PNG is
what the demo serves, so a missing font does not change the deployed card
until this script is run again.
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    from PIL.PngImagePlugin import PngInfo
except ImportError:
    sys.exit("Pillow is required to regenerate the card: pip install pillow")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "og-preview.png"

W, H = 1200, 627

# Brand colors from static/style.css.
INK = (18, 49, 46)
MUTED = (92, 112, 109)
PAPER = (246, 244, 239)
BRAND = (15, 118, 110)
BRAND_DEEP = (10, 61, 58)
ACCENT = (232, 163, 61)
CREAM = (255, 252, 246)
MINT = (230, 244, 241)
# Names as they appear in the README and the app. The agency is never shortened.
AGENCY = "Fairwind Travel Advisors"
TITLE = "Fairwind Travel Guest Check-in"
TAGLINE = (
    "Consent-based travel guest check-in for Fairwind Travel Advisors, a fictional agency, "
    "flowing into HubSpot contact properties and traveler segments. Sample data."
)
TAGS = ("FastAPI", "HubSpot", "SQLite", "Python")
FOOTER = "Built by Kevin Gaviria"
WATERMARK = "Sample data · © Kevin Gaviria"

FONT_CANDIDATES = {
    "regular": (
        "/usr/share/fonts/truetype/macos/Inter-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ),
    "medium": (
        "/usr/share/fonts/truetype/macos/Inter-Medium.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ),
    "semibold": (
        "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ),
    "bold": (
        "/usr/share/fonts/truetype/macos/Inter-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ),
}


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES[weight]:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    sys.exit(f"No font found for weight {weight}. Install Inter, Liberation Sans, or DejaVu.")


def tracked(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, face, fill, tracking: float) -> None:
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=face, fill=fill)
        x += face.getlength(ch) + tracking


def wrap(text: str, face, max_width: float, keep: str | None = None) -> list[str]:
    """Wrap on spaces. `keep` is a phrase that must stay on one line."""
    sentinel = "\u0000"
    if keep:
        if keep not in text:
            raise SystemExit(f"protected phrase {keep!r} is missing from the text")
        text = text.replace(keep, keep.replace(" ", sentinel))
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = word if not current else f"{current} {word}"
        if face.getlength(trial.replace(sentinel, " ")) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return [line.replace(sentinel, " ") for line in lines]


def rounded(draw: ImageDraw.ImageDraw, box, radius: int, fill) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def main() -> None:
    scale = 2
    sw, sh = W * scale, H * scale
    img = Image.new("RGB", (sw, sh), PAPER)
    draw = ImageDraw.Draw(img)

    def s(n: float) -> int:
        return int(round(n * scale))

    # Deep teal panel on the right. Abstract wind marks only — not the app UI.
    panel_x = s(812)
    draw.rectangle((panel_x, 0, sw, sh), fill=BRAND_DEEP)
    draw.rectangle((0, 0, sw, s(8)), fill=ACCENT)

    agency_face = font("semibold", s(22))
    title = font("bold", s(44))
    body = font("regular", s(22))
    pill_face = font("semibold", s(16))
    footer_face = font("semibold", s(20))
    tiny = font("medium", s(13))

    left = s(64)
    text_width = s(700)
    if agency_face.getlength(AGENCY) > text_width or title.getlength(TITLE) > text_width:
        sys.exit("agency or project name does not fit on one line")

    # The fictional agency, in the exact form used by the README and the app.
    draw.text((left, s(56)), AGENCY, font=agency_face, fill=BRAND)
    # README title. Kept on one line so it is not shortened to "Fairwind Travel".
    draw.text((left, s(96)), TITLE, font=title, fill=INK)
    draw.rectangle((left, s(168), left + s(72), s(172)), fill=ACCENT)

    y = s(196)
    for line in wrap(TAGLINE, body, text_width, keep=AGENCY):
        draw.text((left, y), line, font=body, fill=MUTED)
        y += s(32)

    # Tech tags actually used by the demo.
    y = s(330)
    x = left
    for tag in TAGS:
        tw = pill_face.getlength(tag)
        pad_x, pill_h = s(16), s(36)
        box = (x, y, x + tw + pad_x * 2, y + pill_h)
        rounded(draw, box, s(18), MINT)
        draw.text((x + pad_x, y + s(7)), tag, font=pill_face, fill=BRAND)
        x = box[2] + s(10)

    # Attribution sits on the paper, clear of the teal panel.
    draw.rectangle((left, s(520), panel_x - s(48), s(521)), fill=(227, 222, 212))
    draw.text((left, s(544)), FOOTER, font=footer_face, fill=INK)
    draw.text((left, s(576)), WATERMARK, font=tiny, fill=MUTED)

    # Abstract mark: concentric arcs (a breeze), not a screenshot of the product.
    cx, cy = s(1006), s(250)
    arc_color = (186, 214, 208)
    for radius, width in ((s(132), s(3)), (s(96), s(3)), (s(60), s(4))):
        box = (cx - radius, cy - radius, cx + radius, cy + radius)
        draw.arc(box, start=200, end=340, fill=arc_color, width=width)
    # A short gold stroke so the mark has a focal point without becoming a logo lockup.
    draw.arc((cx - s(28), cy - s(28), cx + s(28), cy + s(28)), start=210, end=20, fill=ACCENT, width=s(5))

    panel_label = font("semibold", s(14))
    label = "SAMPLE DATA"
    label_w = sum(panel_label.getlength(ch) + s(1.4) for ch in label)
    tracked(draw, (cx - label_w / 2, s(430)), label, panel_label, ACCENT, s(1.4))

    wm = font("medium", s(18))
    wm_w = wm.getlength(WATERMARK)
    draw.text((cx - wm_w / 2, s(468)), WATERMARK, font=wm, fill=CREAM)

    # Second, smaller watermark high on the panel so a crop of the footer still shows authorship.
    corner = font("medium", s(13))
    corner_text = WATERMARK
    corner_w = corner.getlength(corner_text)
    draw.text((sw - corner_w - s(28), s(28)), corner_text, font=corner, fill=(176, 204, 198))

    img = img.resize((W, H), Image.Resampling.LANCZOS)
    meta = PngInfo()
    meta.add_text("Title", TITLE)
    meta.add_text("Company", AGENCY)
    meta.add_text("Author", "Kevin Gaviria")
    meta.add_text("Copyright", "Sample data. © Kevin Gaviria. Not for reuse as someone else's work.")
    meta.add_text("Description", TAGLINE)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True, pnginfo=meta)
    size = OUT.stat().st_size
    print(f"wrote {OUT.relative_to(ROOT)} ({W}x{H}, {size} bytes)")
    if size > 300 * 1024:
        sys.exit(f"preview is {size} bytes; keep it under 300 KB")


if __name__ == "__main__":
    main()
