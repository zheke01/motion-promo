"""Export a restrained display-referred Rec.709 creative LUT for the studio plates."""
from pathlib import Path


DESTINATION = Path(__file__).resolve().parents[1] / "fragments/04-studio/reference-cut/studio-rec709.cube"
SIZE = 17


def limit(value):
    return min(1, max(0, value))


def grade(red, green, blue):
    luma = .2126 * red + .7152 * green + .0722 * blue
    skin = limit((red - green) * 6) * limit((green - blue) * 9)
    saturation = .86 + .13 * skin
    shadow = (1 - luma) ** 2 * min(1, luma * 12)
    highlight = luma ** 2 * min(1, (1 - luma) * 10)
    warmth = ((-.013, .011), (.002, .004), (.011, -.010))
    result = []
    for channel, (cool, warm) in zip((red, green, blue), warmth):
        value = luma + saturation * (channel - luma)
        value += .19 * value * (1 - value) * (2 * value - 1)
        value += cool * shadow + warm * highlight
        result.append(limit(value))
    return result


with DESTINATION.open("w", encoding="ascii") as output:
    output.write('TITLE "Motion Promo Studio - Rec709"\n')
    output.write(f"LUT_3D_SIZE {SIZE}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n")
    for b in range(SIZE):
        for g in range(SIZE):
            for r in range(SIZE):
                values = grade(r / (SIZE - 1), g / (SIZE - 1), b / (SIZE - 1))
                output.write(" ".join(f"{value:.6f}" for value in values) + "\n")
