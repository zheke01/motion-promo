"""Generate editable SVG layers and transparent plate exports for Resolve."""
from html import escape
from pathlib import Path
from subprocess import run

ROOT = Path(__file__).resolve().parent.parent / "fragments"
IVORY = "#eeefe9"
LIME = "#d9f626"
INK = "#172522"
DARK = "#15211f"
WHITE = "#f1f4ef"
GRAY = "#aabcb4"
STROKE = "#91a49a"
PROOF = "#314541"
FONT = "Noto Sans"


def rect(x, y, w, h, color, radius=0, stroke="none", stroke_width=0):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}"'
        f' fill="{color}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
    )


def label(x, y, content, size, color, *, anchor="start", weight=700):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}"'
        f' font-size="{size}" font-weight="{weight}" fill="{color}">{escape(content)}</text>'
    )


def line(x1, y1, x2, y2, color, width=2):
    return f'<path d="M{x1} {y1}H{x2}V{y2}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def dot(x, y, radius, color):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>'


def layer(fragment, name, artwork, *, export_png=False):
    path = ROOT / fragment / f"{name}.svg"
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">\n'
        + artwork + "\n</svg>\n",
        encoding="utf-8",
    )
    if export_png:
        run(["inkscape", str(path), "--export-type=png", f"--export-filename={path.with_suffix('.png')}"], check=True)


def studio_role(x, role, detail):
    return (
        rect(x, 1100, 460, 150, DARK, 21)
        + rect(x + 25, 1124, 14, 99, LIME, 7)
        + label(x + 61, 1162, role, 33, WHITE)
        + label(x + 61, 1213, detail, 23, GRAY, weight=400)
    )


offer = "01-offer"
layer(offer, "headline", label(90, 815, "ВИДЕО", 169, INK) + label(90, 993, "ПОД КЛЮЧ", 128, INK), export_png=True)
layer(offer, "signal-marker", line(90, 1075, 974, 1075, INK, 4) + dot(974, 1075, 22, LIME), export_png=True)

idea = "02-idea"
outline = '<path d="M405 802a135 141 0 0 1 270 0v54m-270-54v54" fill="none" stroke="#172522" stroke-width="10" stroke-linecap="round"/>'
outline += rect(371, 835, 78, 132, "none", 23, INK, 9) + rect(631, 835, 78, 132, "none", 23, INK, 9)
card = rect(234, 561, 612, 529, "#dce2d8", 22, STROKE, 3)
card += rect(262, 591, 612, 529, "#f4f6ee", 22, STROKE, 3)
card += line(540, 678, 540, 1001, "#ccd7ca") + line(325, 858, 789, 858, "#ccd7ca") + outline
layer(idea, "sketch-cards", card, export_png=True)
pointer = '<path d="m813 950 13 96 24-25 21 32 18-12-22-32 34-8z" fill="#d9f626" stroke="#172522" stroke-width="4"/>'
layer(idea, "cursor", pointer, export_png=True)

visual = "03-visual"
layer(visual, "visual-tag", rect(87, 1335, 245, 67, LIME, 13) + label(112, 1382, "ИИ-ВИЗУАЛ", 34, INK), export_png=True)

studio = "04-studio"
layer(studio, "role-idea", studio_role(60, "ИДЕЯ И ИИ-ВИЗУАЛ", "Концепция и сценарий с Claude"), export_png=True)
layer(studio, "role-post", studio_role(554, "МОНТАЖ И ЦВЕТ", "DaVinci Resolve"), export_png=True)
cutaway = (
    rect(67, 433, 946, 421, "none", 24, "#637b73", 5)
    + rect(67, 890, 946, 421, "none", 24, "#637b73", 5)
    + rect(86, 451, 165, 54, DARK, 9)
    + label(102, 488, "ВИЗУАЛ", 27, WHITE)
    + rect(86, 908, 165, 54, DARK, 9)
    + label(102, 945, "ДЕТАЛЬ", 27, WHITE)
)
layer(studio, "cutaway-frames", cutaway, export_png=True)
layer(studio, "resolve-tag", rect(76, 416, 640, 95, DARK, 16)
      + rect(99, 439, 11, 50, LIME, 5)
      + label(135, 477, "МОНТАЖ И ЦВЕТ В DAVINCI", 35, WHITE), export_png=True)
for name, strips in {
    "wipe-matte": rect(0, 740, 1080, 63, "#ffffff") + rect(0, 861, 1080, 115, "#ffffff") + rect(0, 1040, 1080, 73, "#ffffff"),
    "playhead": line(543, 560, 543, 1324, LIME, 5) + dot(543, 560, 18, LIME),
}.items():
    layer(studio, name, strips, export_png=True)
timeline = rect(92, 588, 896, 726, DARK, 24, "#60746c", 3)
timeline += rect(119, 620, 545, 321, PROOF, 12)
timeline += rect(690, 620, 270, 321, "#273733", 12)
for x, color in ((742, "#b47b74"), (825, "#88ae94"), (908, "#8098b1")):
    timeline += f'<circle cx="{x}" cy="774" r="29" fill="none" stroke="{color}" stroke-width="5"/>'
    timeline += dot(x, 774, 5, color)
for y, parts in (
    (995, ((119, 263), (387, 289), (683, 275))),
    (1059, ((119, 437), (564, 394))),
    (1123, ((119, 250), (378, 579))),
):
    for x, width in parts:
        timeline += rect(x, y, width, 46, PROOF, 7, "#536f62", 2)
layer(studio, "timeline-proxy", timeline, export_png=True)

finish = "05-finish"
layer(finish, "grade-labels", rect(74, 1358, 142, 60, DARK, 11) + label(98, 1401, "ДО", 31, WHITE)
      + rect(825, 1358, 181, 60, LIME, 11) + label(849, 1401, "ПОСЛЕ", 31, INK), export_png=True)
layer(finish, "split-marker", line(540, 510, 540, 1420, LIME, 6) + dot(540, 966, 15, LIME), export_png=True)

contact = "06-contact"
layer(contact, "title", label(540, 835, "ОБСУДИМ", 108, INK, anchor="middle")
      + label(540, 965, "ВАШ РОЛИК?", 105, INK, anchor="middle"), export_png=True)
layer(contact, "contact-chip", rect(245, 1108, 590, 115, LIME, 21) + label(540, 1184, "@ваш_контакт", 51, INK, anchor="middle"), export_png=True)
