"""Render both builds at native pixel sizes in light and dark themes."""

from PIL import Image, ImageDraw, ImageFont

from sebmono.engine import metadata
from sebmono.engine.model import Face

SAMPLES = (
    "0OQ 1Il|! 8B rn m .,:; {}[]() /\\ │┌─┤│ █ ▕▌",
    "if (i != 0 && l <= 1) x -> f(a.g); // Áëç ñæ",
    "Hello, let’s review observability across services.",
    "Components, alerts and notifications. Éé Åå",
)
SIZES = (12, 14, 16, 18)
THEMES = (("#fafaf8", "#182125", "#196b60"), ("#172126", "#f2f6f7", "#87dccc"))


def render(reference, out, style, code, save):
    # Draw without resizing so the 12 px samples can expose missing strokes.
    width, height = 530, 174
    image = Image.new("RGB", (width, 2 * len(metadata.SIZES) * len(THEMES) * height))
    draw = ImageDraw.Draw(image)
    for index, family in enumerate(metadata.SIZES):
        face = Face(family, style, code)
        for column, root in enumerate((reference, out)):
            file = root / face.path("TTF")
            x = 0
            label = "Candidate" if column else "Reference"
            edition = "Code" if code else "Standard"
            for theme, (bg, fg, accent) in enumerate(THEMES):
                y = (2 * (len(THEMES) * index + theme) + column) * height
                draw.rectangle((x, y, x + width - 1, y + height - 1), fill=bg)
                draw.text(
                    (x + 16, y + 11),
                    f"{family}   /   {edition} {style}   /   {label}",
                    fill=accent,
                    font_size=14,
                )
                for i, (size, line) in enumerate(zip(SIZES, SAMPLES, strict=True)):
                    font = ImageFont.truetype(str(file), size)
                    baseline = y + 53 + 32 * i
                    draw.text((x + 16, baseline), f"{size}px", fill=accent, anchor="ls")
                    draw.text((x + 57, baseline), line, fill=fg, font=font, anchor="ls")
                    advance = font.getlength(line)
                    expected = len(line) * font.getlength("0")
                    if abs(advance - expected) > len(line) / 64:
                        raise ValueError(
                            f"{face.stem}: advance {advance} expected {expected}"
                        )
    save.parent.mkdir(exist_ok=True, parents=True)
    image.save(save)
