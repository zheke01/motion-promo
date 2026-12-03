"""Assemble a silent 60 FPS blockout from the Blender plates and SVG assets."""
import json
import os
from functools import lru_cache
from pathlib import Path
from subprocess import Popen

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent.parent
FRAGMENTS = ROOT / "fragments"
OUT = ROOT / "preview"
SPEC = json.loads((ROOT / "timeline.json").read_text(encoding="utf-8"))
W, H = SPEC["width"] // 2, SPEC["height"] // 2
FPS = SPEC["fps"]
IVORY = "#eeefe9"
LIME = "#d9f626"
INK = "#172522"
DARK = "#15211f"
WHITE = "#f1f4ef"
FONT_DIR = Path(os.environ.get("MOTION_FONT_DIR", "/usr/share/fonts/truetype/noto"))
BICUBIC = Image.Resampling.BICUBIC
LANCZOS = Image.Resampling.LANCZOS


@lru_cache
def typeface(size, bold=True):
    variant = "Bold" if bold else "Regular"
    return ImageFont.truetype(str(FONT_DIR / f"NotoSans-{variant}.ttf"), size)


@lru_cache
def plate(shot, name):
    path = FRAGMENTS / shot / f"{name}.png"
    with Image.open(path) as asset:
        return asset.convert("RGB").resize((W, H), LANCZOS)


@lru_cache
def layer(shot, name):
    path = FRAGMENTS / shot / f"{name}.png"
    with Image.open(path) as asset:
        return asset.convert("RGBA").resize((W, H), LANCZOS)


def smooth(value):
    value = min(1.0, max(0.0, value))
    return value * value * (3.0 - 2.0 * value)


def text(draw, xy, value, size, color, *, anchor="la", bold=True):
    draw.text(xy, value, fill=color, font=typeface(size, bold), anchor=anchor)


def overlay(frame, image, dx=0, dy=0):
    frame.paste(image, (dx, dy), image)


def clip_overlay(frame, image, bounds):
    cut = image.crop(bounds)
    frame.paste(cut, bounds[:2], cut)


def clean_background():
    frame = Image.new("RGB", (W, H), IVORY)
    draw = ImageDraw.Draw(frame)
    for x, y, dx, dy in ((44, 228, 1, 1), (496, 228, -1, 1), (44, 681, 1, -1), (496, 681, -1, -1)):
        draw.line((x, y + 12 * dy, x, y, x + 12 * dx, y), fill="#b9c6ba", width=1)
    return frame


def push(plate_image, amount, center_x=.5, center_y=.5):
    if amount <= 1.0001:
        return plate_image.copy()
    half_width, half_height = W / amount / 2, H / amount / 2
    x = max(half_width, min(W - half_width, W * center_x))
    y = max(half_height, min(H - half_height, H * center_y))
    return plate_image.transform(
        (W, H), Image.Transform.EXTENT,
        (x - half_width, y - half_height, x + half_width, y + half_height),
        resample=BICUBIC,
    )


def thumbnail(frame, image, bounds, radius=10):
    x, y, width, height = bounds
    fitted = ImageOps.fit(image, (width, height), method=BICUBIC)
    stencil = Image.new("L", (width, height))
    ImageDraw.Draw(stencil).rounded_rectangle((0, 0, width - 1, height - 1), radius, fill=255)
    frame.paste(fitted, (x, y), stencil)


def offer(t):
    frame = clean_background()
    draw = ImageDraw.Draw(frame)
    end = round(45 + 442 * smooth(t / .68))
    draw.line((45, 538, end, 538), fill=INK, width=2)
    draw.ellipse((end - 11, 527, end + 11, 549), fill=LIME)
    if t > .16:
        edge = round(W * smooth((t - .16) / .76))
        clip_overlay(frame, layer("01-offer", "headline"), (0, 0, edge, H))
    if t > 1.2:
        text(draw, (48, 569), "ОТ ИДЕИ ДО ГОТОВОГО РОЛИКА", 17, INK)
    return frame


def idea(t):
    frame = clean_background()
    drop = round(72 * (1 - smooth(t / .65)))
    overlay(frame, layer("02-idea", "sketch-cards"), 0, drop)
    if t >= .62:
        shift = round(-86 * smooth((t - .62) / 1.15))
        overlay(frame, layer("02-idea", "cursor"), shift, -shift // 5)
    if t >= .48:
        draw = ImageDraw.Draw(frame)
        text(draw, (270, 610), "ИДЕЯ И СЦЕНАРИЙ", 31, INK, anchor="mm")
        text(draw, (270, 650), "Claude", 20, INK, anchor="mm", bold=False)
    return push(frame, 1.11 + .36 * smooth((t - 4.42) / .58), .5, .47) if t > 4.42 else frame


def visual(t):
    if t < 3.25:
        frame = push(plate("03-visual", "hero"), 1.01 + .10 * smooth(t / 3.25))
        if t > .43:
            overlay(frame, layer("03-visual", "visual-tag"))
        return frame
    frame = push(plate("03-visual", "macro"), 1.04 + .12 * smooth((t - 3.25) / 1.25), .47, .47)
    overlay(frame, layer("03-visual", "visual-tag"))
    return frame


def studio(t):
    if t < 155 / FPS:
        frame = push(plate("04-studio", "studio-proxy"), 1.01 + .055 * smooth(t / 2.58))
        if t < .2:
            incoming = frame
            frame = visual((270 - 1) / FPS)
            for n, (top, bottom) in enumerate(((0, 315), (315, 620), (620, 960))):
                visible = round((bottom - top) * smooth((t - .018*n) / (.20 - .018*n)))
                if visible:
                    frame.paste(incoming.crop((0, top, W, top + visible)), (0, top))
            return frame
        offset = round(32 * (1 - smooth((t - .2) / .27)))
        overlay(frame, layer("04-studio", "role-idea"), 0, offset)
        if t >= 28 / FPS:
            offset = round(32 * (1 - smooth((t - 28 / FPS) / .27)))
            overlay(frame, layer("04-studio", "role-post"), 0, offset)
        return frame

    frame = Image.new("RGB", (W, H), DARK)
    if t < 4.0:
        thumbnail(frame, plate("03-visual", "hero"), (35, 218, 470, 208))
        thumbnail(frame, plate("03-visual", "macro"), (35, 447, 470, 207))
        overlay(frame, layer("04-studio", "cutaway-frames"))
        return frame

    overlay(frame, layer("04-studio", "timeline-proxy"))
    thumbnail(frame, plate("03-visual", "hero"), (60, 311, 271, 158), radius=5)
    overlay(frame, layer("04-studio", "resolve-tag"))
    if t >= 255 / FPS:
        x = round(66 + 385 * smooth((t - 4.25) / 1.54))
        draw = ImageDraw.Draw(frame)
        draw.line((x, 486, x, 596), fill=LIME, width=2)
        draw.ellipse((x - 4, 483, x + 4, 491), fill=LIME)
    return frame


@lru_cache
def before_grade():
    source = plate("03-visual", "hero")
    gray = ImageEnhance.Color(source).enhance(.28)
    return ImageEnhance.Contrast(gray).enhance(.66)


def finish(t):
    if t < 3.05:
        frame = plate("03-visual", "hero").copy()
        edge = round(415 - 415 * smooth((t - .48) / 2.38))
        if edge > 0:
            frame.paste(before_grade().crop((0, 0, edge, H)), (0, 0))
            dr = ImageDraw.Draw(frame)
            dr.line((edge, 220, edge, 725), width=3, fill=LIME)
            dr.ellipse((edge - 7, 473, edge + 7, 487), fill=LIME)
            overlay(frame, layer("05-finish", "grade-labels"))
        return frame
    if t < 5.04:
        return push(plate("03-visual", "macro"), 1.08 + .11 * smooth((t - 3.05) / 1.99), .46, .48)
    return push(plate("03-visual", "hero"), 1.16 - .10 * smooth((t - 5.04) / 2.46))


def contact(t):
    frame = clean_background()
    overlay(frame, layer("06-contact", "title"), 0, round(27 * (1 - smooth(t / .34))))
    if t > .16:
        image = layer("06-contact", "contact-chip")
        half = round((W / 2) * smooth((t - .16) / .32))
        clip_overlay(frame, image, (W // 2 - half, 0, W // 2 + half, H))
    return frame


RENDERERS = {
    "01-offer": offer,
    "02-idea": idea,
    "03-visual": visual,
    "04-studio": studio,
    "05-finish": finish,
    "06-contact": contact,
}


def render_frame(shot, index):
    return RENDERERS[shot["id"]](index / FPS)


def save_board():
    labels = ("Оффер", "Идея", "Визуал", "Студия", "Цвет", "Контакт")
    samples = (111, 132, 90, 87, 72, 132)
    tile = (168, 298)
    gap = 15
    margin = 24
    board = Image.new("RGB", (2*margin+3*tile[0]+2*gap, 744), "#f7f8f3")
    draw = ImageDraw.Draw(board)
    text(draw, (margin, 24), "Видео под ключ", 29, INK)
    for n, (shot, sample, title) in enumerate(zip(SPEC["shots"], samples, labels)):
        x = margin + n % 3 * (tile[0] + gap)
        y = 80 + n // 3 * (tile[1] + 34)
        frame = render_frame(shot, sample).resize(tile, LANCZOS)
        board.paste(frame, (x, y))
        text(draw, (x, y + tile[1] + 2), title, 15, INK)
    board.save(OUT / "shot-board.png", optimize=True)


def main():
    OUT.mkdir(exist_ok=True)
    save_board()
    temporary = OUT / ".animatic.tmp.mp4"
    target = OUT / "motion-promo-blockout.mp4"
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
        "-pixel_format", "rgb24", "-video_size", f"{W}x{H}", "-framerate", str(FPS),
        "-i", "pipe:0", "-c:v", "libx264", "-crf", "20", "-preset", "fast",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporary),
    ]
    try:
        with Popen(command, stdin=-1) as encoder:
            assert encoder.stdin is not None
            try:
                for shot in SPEC["shots"]:
                    for index in range(shot["out"] - shot["in"]):
                        encoder.stdin.write(render_frame(shot, index).tobytes())
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("ffmpeg could not encode the animatic")
        temporary.replace(target)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    main()
