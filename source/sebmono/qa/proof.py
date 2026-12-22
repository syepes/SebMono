"""Render a repeatable small-size comparison using FreeType via Pillow."""

from PIL import Image, ImageDraw, ImageFont

from sebmono.engine import metadata
from sebmono.engine.model import Face

SAMPLES = (
    "O0Q 1lI|! 8B rn m .,:; {}[]() /\\",
    "if (i != 0 && l <= 1) x -> f(a.g);",
    "ÁÉëç ñæ  0x00FF  │┌─┤│ █ ▕▌",
)
SIZES = (13, 14, 15, 16, 17)


def render(reference, out, style, code, save):
    # Use integer pixel coordinates, with no interpolation or screenshot scaling.
    image = Image.new("RGB", (1150, len(metadata.SIZES) * 245), "#f6f7f4")
    draw = ImageDraw.Draw(image)
    for index, family in enumerate(metadata.SIZES):
        face = Face(family, style, code)
        for column, root in enumerate((reference, out)):
            file = root / face.path("TTF")
            x = column * 575
            y = index * 245
            bg, fg = (
                ("#f6f7f4", "#172523") if index % 2 == 0 else ("#132625", "#eff7f5")
            )
            draw.rectangle((x, y, x + 574, y + 244), fill=bg)
            draw.text(
                (x + 15, y + 9),
                family
                + "   /   "
                + ("Candidate" if column else "Reference")
                + "   /   "
                + style,
                fill=fg,
            )
            for i, size in enumerate(SIZES):
                font = ImageFont.truetype(str(file), size)
                line = SAMPLES[i % len(SAMPLES)]
                draw.text((x + 15, y + 34 + 40 * i), str(size), fill=fg)
                draw.text((x + 55, y + 29 + 40 * i), line, fill=fg, font=font)
                advance = font.getlength(line)
                expected = len(line) * font.getlength("0")
                if abs(advance - expected) > len(line) / 64:
                    raise ValueError(
                        f"{face.stem}: advance {advance} expected {expected}"
                    )
    save.parent.mkdir(exist_ok=True, parents=True)
    image.save(save)
