"""Render deterministic title overlays over generated release artwork."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        Path(r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"),
        Path(
            r"C:\Windows\Fonts\arialbd.ttf"
            if bold
            else r"C:\Windows\Fonts\arial.ttf"
        ),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def cover_aspect(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    target_ratio = size[0] / size[1]
    source_ratio = image.width / image.height
    if abs(target_ratio - source_ratio) < 0.01:
        return image.resize(size, Image.Resampling.LANCZOS)
    if source_ratio > target_ratio:
        width = round(image.height * target_ratio)
        left = max(0, (image.width - width) // 2)
        image = image.crop((left, 0, left + width, image.height))
    else:
        height = round(image.width / target_ratio)
        top = max(0, (image.height - height) // 2)
        image = image.crop((0, top, image.width, top + height))
    return image.resize(size, Image.Resampling.LANCZOS)


def wrap(draw: ImageDraw.ImageDraw, text: str, draw_font, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for character in text:
        candidate = current + character
        if draw.textbbox((0, 0), candidate, font=draw_font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = character
    if current:
        lines.append(current)
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--title", default="MolHands")
    parser.add_argument("--subtitle", default="可验证的分子操作 · 可复现的 Agent 评测")
    parser.add_argument("--eyebrow", default="DEVELOPER PREVIEW")
    parser.add_argument("--width", type=int, default=1536)
    parser.add_argument("--height", type=int, default=1024)
    parser.add_argument("--theme", choices=["dark", "light"], default="dark")
    args = parser.parse_args()

    image = Image.open(args.input).convert("RGB")
    image = cover_aspect(image, (args.width, args.height))
    draw = ImageDraw.Draw(image)

    margin = round(args.width * 0.065)
    title_font = font(round(args.height * 0.095), bold=True)
    subtitle_font = font(round(args.height * 0.031), bold=False)
    eyebrow_font = font(round(args.height * 0.019), bold=True)
    ink = (246, 249, 247) if args.theme == "dark" else (24, 54, 57)
    muted = (181, 209, 199) if args.theme == "dark" else (72, 99, 100)
    accent = (118, 203, 181) if args.theme == "dark" else (18, 111, 96)

    y = round(args.height * 0.12)
    draw.text((margin, y), args.eyebrow, font=eyebrow_font, fill=accent)
    y += round(args.height * 0.045)
    draw.text((margin, y), args.title, font=title_font, fill=ink)
    y += round(args.height * 0.13)

    max_width = round(args.width * 0.40)
    for line in wrap(draw, args.subtitle, subtitle_font, max_width):
        draw.text((margin, y), line, font=subtitle_font, fill=muted)
        y += round(args.height * 0.047)

    footer_font = font(round(args.height * 0.018))
    footer = "Typed operations  ·  candidate lineage  ·  provenance  ·  atomic batches"
    draw.text(
        (margin, args.height - round(args.height * 0.09)),
        footer,
        font=footer_font,
        fill=muted,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.output, optimize=True)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
