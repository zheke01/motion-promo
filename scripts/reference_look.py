"""Drawing and camera helpers for the reference-cut render."""
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
FRAGMENTS = ROOT / "fragments"
STUDIO = FRAGMENTS / "04-studio" / "reference-cut"
W, H, FPS = 540, 960, 60
LIME = "#d5fb2a"
DARK = "#12191a"
INK = "#191e1b"
PAPER = "#ebede6"
WHITE = "#f2f3ec"
GRAY = "#8b9389"
PALE = "#c8cfc0"
BICUBIC = Image.Resampling.BICUBIC
FONT_DIR = Path(os.environ.get("MOTION_FONT_DIR", "/usr/share/fonts/truetype/noto"))


def clamp(value):
    return max(0.0, min(1.0, value))


def ease(value):
    c = clamp(value)
    return c * c * (3.0 - 2.0 * c)


def out(value):
    return 1 - (1 - clamp(value)) ** 3


def mix(a, b, p):
    return a + (b - a) * p


@lru_cache
def font(size, style="Bold"):
    return ImageFont.truetype(str(FONT_DIR / f"NotoSans-{style}.ttf"), size)


def write(draw, x, y, value, size, color=INK, *, anchor="la", style="Bold"):
    draw.text((x, y), value, fill=color, font=font(size, style), anchor=anchor)


def bounds(draw, xy, color=PALE, size=9):
    x0, y0, x1, y1 = xy
    for x, y, sx, sy in ((x0,y0,1,1), (x1,y0,-1,1), (x0,y1,1,-1), (x1,y1,-1,-1)):
        draw.line((x, y + sy*size, x, y, x + sx*size, y), fill=color)


def streak(draw, x, y, length, color, width=1):
    draw.line((x, y, x + length, y), fill=color, width=width)


def spark(draw, x, y, radius, color=LIME):
    points = []
    for i in range(8):
        angle = i * pi/4
        r = radius if i % 2 == 0 else radius * .31
        points.append((x + cos(angle)*r, y + sin(angle)*r))
    draw.polygon(points, fill=color)


@lru_cache
def background(dark=False):
    """Soft glassy vignette around the active horizontal center of the reference."""
    base = Image.new("RGB", (270, 480))
    rgb = (22, 28, 29) if dark else (221, 225, 217)
    amount = (17, 22, 20) if dark else (26, 25, 25)
    base.putdata([
        tuple(round(c + a * max(0, 1-((x-135)/165)**2-((y-231)/211)**2)**2) for c,a in zip(rgb,amount))
        for y in range(480) for x in range(270)
    ])
    return base.resize((W,H), BICUBIC)


def paper(phase, tag=""):
    frame = background().copy()
    draw = ImageDraw.Draw(frame)
    bounds(draw, (38, 307, 502, 648), "#b6beb1", 11)
    bounds(draw, (49, 319, 491, 636), "#d4dbce", 4)
    write(draw, 51, 330, "ВИДЕО ПОД КЛЮЧ", 8, "#7b8479")
    write(draw, 490, 330, tag, 8, "#687265", anchor="ra")
    streak(draw, 48, 633, 66, "#b2bead")
    streak(draw, 426, 633, 66, "#b2bead")
    write(draw, 51, 604, "КОНЦЕПЦИЯ  /  ПОСТПРОДАКШН", 8, "#798476")
    draw.rectangle((53, 322, 54 + 47 * clamp(phase), 324), fill=LIME)
    return frame


def rounded(draw, xy, fill, radius=8, outline=None, width=1):
    draw.rounded_rectangle(xy, radius, fill=fill, outline=outline, width=width)


@lru_cache
def image_at(path):
    with Image.open(path) as im:
        return im.convert("RGB")


@lru_cache
def plate(key):
    path = {
        "hero": FRAGMENTS / "03-visual" / "hero.png",
        "macro": FRAGMENTS / "03-visual" / "macro.png",
        "studio-a": STUDIO / "camera-a.jpg",
        "studio-b": STUDIO / "camera-b.jpg",
        "studio-c": STUDIO / "camera-c.jpg",
        "studio-b2": STUDIO / "camera-b2.jpg",
    }[key]
    if key.startswith("studio-") and not path.is_file():
        path = FRAGMENTS / "04-studio" / "studio-proxy.png"
    return ImageOps.fit(image_at(path), (W,H), method=BICUBIC)


def camera(image, zoom=1.0, cx=.5, cy=.5):
    half_w, half_h = W / zoom / 2, H / zoom / 2
    x = max(half_w, min(W-half_w, cx*W))
    y = max(half_h, min(H-half_h, cy*H))
    return image.transform((W,H), Image.Transform.EXTENT,
                           (x-half_w, y-half_h, x+half_w, y+half_h), resample=BICUBIC)


@lru_cache(maxsize=90)
def crop_photo(key, width, height, focus_y=.5):
    return ImageOps.fit(plate(key), (width,height), method=BICUBIC, centering=(.5,focus_y))


@lru_cache(maxsize=70)
def mask_for(width, height, radius):
    mask = Image.new("L", (width,height))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,width-1,height-1), radius, fill=255)
    return mask


def inset(frame, image, x, y, radius=9):
    frame.paste(image, (round(x), round(y)), mask_for(*image.size, radius))


def blur_bands(frame, crop):
    """Use very soft echoes outside the graphics plane, as in the reference extraction."""
    w, h = frame.size
    top, bottom = crop
    band = frame.crop((0,top,w,bottom)).resize((162,112),BICUBIC).filter(ImageFilter.GaussianBlur(7))
    for start, end, flip in ((0,top,True), (bottom,h,False)):
        height = end-start
        if height <= 0:
            continue
        echo = band.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if flip else band
        echo = echo.resize((w,height), BICUBIC)
        frame.paste(Image.blend(frame.crop((0,start,w,end)), echo, .24), (0,start))
    return frame
