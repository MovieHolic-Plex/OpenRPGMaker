"""object-gate 3/4 실제 픽셀아트 WRONG vs RIGHT 비교 쌍 시트 생성기.

    python3 src/harnesses/object-gate/tools/build_view34_pairs.py

출력:
  - harness-data/object-gate/pairs-v2/*.png      (Row 2 1x WRONG/RIGHT 스프라이트 8종, fable-city.json pv=0/av=0)
  - harness-data/object-gate/view34-pairs.png    (2행 × 4쌍 = 8쌍, 5× 확대)
  - public/assets/harnesses/object-gate/view34-pairs.png  (공방 브라우저용 바이트 동일 사본)

Row 1 (기존 실제 칩셋 쌍 4종, row1-originals.png): bookshelf · fireplace · lectern · sarcophagus
Row 2 (실제 도트 4종 쌍, 구 view34-guide 합성 도형 대체): cabinet · column · chair · barrel
"""
import json
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[4]
GATE_DATA = REPO / "harness-data" / "object-gate"
PAIRS_DIR = GATE_DATA / "pairs-v2"
OUT_MAIN = GATE_DATA / "view34-pairs.png"
OUT_PUBLIC = REPO / "public" / "assets" / "harnesses" / "object-gate" / "view34-pairs.png"

PAL_DATA = json.loads((REPO / "harness" / "object-gen-v2" / "palettes" / "fable-city.json").read_text())
RAMPS = {
    k: [tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) + (255,) for h in vals]
    for k, vals in PAL_DATA["ramps"].items()
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[min(idx, len(arr) - 1)]


def new_img(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def p(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p(img, x, y, col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        p(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        p(img, x, y, col)


# ------------------------------------------------------------------
# Pair 5: Cabinet (32x48) — WRONG (flat front elevation) vs RIGHT (3/4 top 6px + props)
# ------------------------------------------------------------------
def _draw_cabinet_lower(img: Image.Image) -> None:
    """Shared cabinet vertical body (y=16..47) so ONLY the top perspective differs."""
    rect(img, 3, 45, 29, 46, C("ink", 0))
    hline(img, 4, 29, 47, C("ink", 1))
    rect(img, 29, 43, 30, 46, C("ink", 1))

    rect(img, 3, 16, 28, 42, C("wood", 3))
    vline(img, 3, 14, 44, C("darkwood", 1))
    vline(img, 28, 14, 44, C("darkwood", 1))
    vline(img, 4, 16, 42, C("wood", 5))
    vline(img, 5, 16, 42, C("wood", 4))
    vline(img, 27, 16, 42, C("wood", 2))
    vline(img, 26, 16, 42, C("wood", 3))

    vline(img, 15, 16, 33, C("darkwood", 2))
    vline(img, 16, 16, 33, C("darkwood", 1))
    for (dx0, dx1, is_left) in ((6, 14, True), (17, 25, False)):
        rect(img, dx0, 16, dx1, 33, C("wood", 4 if is_left else 3))
        hline(img, dx0, dx1, 16, C("wood", 5 if is_left else 4))
        hline(img, dx0, dx1, 33, C("darkwood", 3))
        px0, px1, py0, py1 = dx0 + 1, dx1 - 1, 18, 31
        rect(img, px0, py0, px1, py1, C("wood", 3 if is_left else 2))
        hline(img, px0, px1, py0, C("darkwood", 2))
        vline(img, px0, py0, py1, C("darkwood", 2))
        hline(img, px0 + 1, px1, py1, C("wood", 5 if is_left else 4))
        vline(img, px1, py0 + 1, py1, C("wood", 4))
        rect(img, px0 + 2, py0 + 2, px1 - 2, py1 - 2, C("wood", 4 if is_left else 3))
        vline(img, px0 + 2, py0 + 2, py1 - 2, C("cedar", 4 if is_left else 3))
        hline(img, px0 + 2, px1 - 2, py0 + 2, C("cedar", 4 if is_left else 3))
        vline(img, px0 + 3, py0 + 4, py0 + 6, C("wood", 3 if is_left else 2))
        vline(img, px0 + 4, py0 + 7, py0 + 9, C("wood", 2))

    for bx in (13, 18):
        p(img, bx, 23, C("yellow", 1))
        p(img, bx, 24, C("yellow", 5))
        p(img, bx, 25, C("yellow", 3))
        p(img, bx, 26, C("yellow", 1))

    hline(img, 4, 27, 34, C("darkwood", 1))
    hline(img, 4, 27, 35, C("cedar", 4))
    hline(img, 20, 27, 35, C("wood", 4))

    rect(img, 5, 36, 26, 41, C("wood", 3))
    hline(img, 5, 26, 36, C("darkwood", 2))
    hline(img, 6, 25, 37, C("wood", 5))
    hline(img, 6, 25, 38, C("wood", 4))
    hline(img, 6, 25, 39, C("wood", 3))
    hline(img, 6, 25, 40, C("wood", 3))
    hline(img, 5, 26, 41, C("darkwood", 2))
    for hx in (10, 20):
        hline(img, hx, hx + 2, 38, C("yellow", 5))
        hline(img, hx, hx + 2, 39, C("yellow", 2))
        p(img, hx, 38, C("yellow", 3))

    hline(img, 3, 28, 42, C("darkwood", 1))
    hline(img, 2, 29, 43, C("wood", 4))
    hline(img, 18, 29, 43, C("wood", 2))
    p(img, 2, 43, C("darkwood", 1))
    p(img, 29, 43, C("darkwood", 1))
    rect(img, 2, 44, 6, 45, C("darkwood", 2))
    rect(img, 25, 44, 29, 45, C("darkwood", 1))
    hline(img, 7, 24, 44, C("darkwood", 1))
    p(img, 3, 44, C("wood", 3))
    p(img, 26, 44, C("wood", 2))


def make_cabinet_right() -> Image.Image:
    img = new_img(32, 48)
    _draw_cabinet_lower(img)
    hline(img, 3, 28, 5, C("darkwood", 1))
    for y in range(6, 12):
        for x in range(3, 29):
            col = C("cedar", 5) if x < 12 else (C("cedar", 4) if x < 22 else C("cedar", 3))
            p(img, x, y, col)
    hline(img, 4, 27, 8, C("cedar", 3))
    hline(img, 14, 20, 7, C("cedar", 5))
    hline(img, 5, 16, 9, C("cedar", 5))
    hline(img, 17, 25, 10, C("cedar", 3))
    hline(img, 4, 12, 11, C("cedar", 5))
    vline(img, 2, 6, 12, C("darkwood", 1))
    vline(img, 29, 6, 12, C("darkwood", 1))
    vline(img, 3, 6, 11, C("cedar", 6))

    hline(img, 3, 28, 12, C("cedar", 6))
    hline(img, 22, 28, 12, C("cedar", 5))
    hline(img, 2, 29, 13, C("wood", 3))
    hline(img, 3, 18, 13, C("wood", 4))
    p(img, 2, 13, C("darkwood", 1))
    p(img, 29, 13, C("darkwood", 1))
    hline(img, 3, 28, 14, C("darkwood", 1))
    hline(img, 3, 28, 15, C("darkwood", 2))

    # Props resting on the 3/4 horizontal top surface
    hline(img, 6, 11, 3, C("cream", 2))
    rect(img, 5, 4, 12, 6, C("cream", 5))
    hline(img, 6, 11, 4, C("cream", 6))
    hline(img, 5, 12, 7, C("cream", 3))
    hline(img, 5, 12, 8, C("cream", 4))
    vline(img, 5, 4, 8, C("cream", 3))
    vline(img, 12, 4, 8, C("cream", 2))
    hline(img, 6, 13, 9, C("cedar", 2))

    p(img, 23, 2, C("wood", 4))
    p(img, 23, 3, C("teal", 2))
    rect(img, 22, 4, 24, 8, C("teal", 3))
    vline(img, 22, 5, 7, C("teal", 4))
    p(img, 22, 5, C("teal", 5))
    vline(img, 24, 5, 8, C("teal", 1))
    hline(img, 22, 25, 9, C("cedar", 2))
    return img


def make_cabinet_wrong() -> Image.Image:
    """WRONG: flat front elevation — only a 1px cornice rim, zero foreshortened top plane."""
    img = new_img(32, 48)
    _draw_cabinet_lower(img)
    hline(img, 2, 29, 11, C("darkwood", 1))
    hline(img, 3, 28, 12, C("cedar", 4))
    hline(img, 20, 28, 12, C("cedar", 3))
    p(img, 2, 12, C("darkwood", 1))
    p(img, 29, 12, C("darkwood", 1))
    hline(img, 2, 29, 13, C("wood", 3))
    hline(img, 3, 18, 13, C("wood", 4))
    p(img, 2, 13, C("darkwood", 1))
    p(img, 29, 13, C("darkwood", 1))
    hline(img, 3, 28, 14, C("darkwood", 1))
    hline(img, 3, 28, 15, C("darkwood", 2))
    return img


# ------------------------------------------------------------------
# Pair 6: Column (16x48) — WRONG (flat 2px cornice bar) vs RIGHT (3/4 stone abacus top 5px + bevel)
# ------------------------------------------------------------------
def _draw_column_lower(img: Image.Image) -> None:
    """Shared stately 16x48 fluted limestone column shaft & 3/4 stepped plinth (y=11..47)."""
    # Soft grounded shadow
    hline(img, 2, 14, 46, C("ink", 0))
    hline(img, 3, 14, 47, C("ink", 1))

    # Carved necking collar ring (y=10..12)
    hline(img, 3, 12, 10, C("stone", 1))
    hline(img, 3, 12, 11, C("stone", 4))
    hline(img, 4, 8, 11, C("stone", 6))
    hline(img, 10, 12, 11, C("stone", 2))
    p(img, 2, 11, C("stone", 1)); p(img, 13, 11, C("stone", 0))
    hline(img, 3, 12, 12, C("stone", 1))

    # Sturdy 10px cylindrical fluted limestone shaft (x=3..12, y=13..39)
    # 3 subtle carved flutes with warm cylindrical light falloff (left->right)
    shaft_row = [
        C("stone", 1),  # x=2 left contour
        C("stone", 5),  # x=3 left rim catchlight
        C("stone", 6),  # x=4 bright ridge 1
        C("stone", 4),  # x=5 flute 1 valley
        C("stone", 6),  # x=6 sunlit ridge 2
        C("stone", 5),  # x=7 mid ridge
        C("stone", 3),  # x=8 flute 2 valley
        C("stone", 4),  # x=9 center-right ridge
        C("stone", 2),  # x=10 flute 3 dark valley
        C("stone", 3),  # x=11 right rim bounce
        C("stone", 2),  # x=12 right shadow
        C("stone", 0),  # x=13 right contour
    ]
    for y in range(13, 40):
        for dx, col in enumerate(shaft_row):
            p(img, 2 + dx, y, col)
        # Cast shadow right under necking collar (y=13..14)
        if y == 13:
            hline(img, 3, 12, y, C("stone", 2))
            hline(img, 4, 7, y, C("stone", 3))
        elif y == 14:
            p(img, 5, y, C("stone", 3)); p(img, 8, y, C("stone", 2)); p(img, 10, y, C("stone", 1))
        # Subtle masonry drum joints (y=22 and y=31)
        elif y in (22, 31):
            hline(img, 3, 12, y, C("stone", 2))
            p(img, 4, y, C("stone", 4)); p(img, 6, y, C("stone", 4)); p(img, 7, y, C("stone", 3))
        # Subtle weathering chip on right mid-shaft
        if y == 27:
            p(img, 9, y, C("stone", 2)); p(img, 10, y, C("stone", 1))

    # Subtle moss accent tucked at base left
    p(img, 3, 39, C("moss", 3)); p(img, 4, 39, C("moss", 2)); p(img, 3, 40, C("moss", 1))

    # Molded Base Torus & 3/4 Square Plinth (y=40..45)
    hline(img, 3, 12, 40, C("stone", 5)); hline(img, 4, 8, 40, C("stone", 6)); hline(img, 10, 12, 40, C("stone", 3))
    p(img, 2, 40, C("stone", 1)); p(img, 13, 40, C("stone", 0))

    # Plinth 3/4 visible top ledge (y=41..42)
    hline(img, 2, 13, 41, C("stone", 5)); hline(img, 3, 8, 41, C("stone", 6)); hline(img, 10, 13, 41, C("stone", 3))
    p(img, 1, 41, C("stone", 1)); p(img, 14, 41, C("stone", 0))
    hline(img, 2, 13, 42, C("stone", 6)); hline(img, 9, 13, 42, C("stone", 4))
    p(img, 1, 42, C("stone", 1)); p(img, 14, 42, C("stone", 0))

    # Plinth vertical front face (y=43..45)
    hline(img, 2, 13, 43, C("stone", 4)); hline(img, 2, 6, 43, C("stone", 5)); hline(img, 10, 13, 43, C("stone", 3))
    p(img, 1, 43, C("stone", 1)); p(img, 14, 43, C("stone", 0))
    hline(img, 2, 13, 44, C("stone", 3)); hline(img, 2, 5, 44, C("stone", 4)); hline(img, 10, 13, 44, C("stone", 2))
    p(img, 1, 44, C("stone", 1)); p(img, 14, 44, C("stone", 0))
    hline(img, 2, 13, 45, C("stone", 1))
    p(img, 1, 45, C("stone", 0)); p(img, 14, 45, C("stone", 0))


def make_column_right() -> Image.Image:
    """RIGHT: crisp 3/4 beveled stone capital slab (5px deep top surface + front lip + carved echinus)."""
    img = new_img(16, 48)
    _draw_column_lower(img)

    # Back top edge of chamfered stone abacus slab (y=1)
    hline(img, 3, 12, 1, C("stone", 1))
    # Sunlit 3/4 horizontal top stone plane (y=2..5, 4px + front bevel y=6 = 5px deep!)
    # Gently chamfered corners (x=2..13 on y=2, x=1..14 on y=3..6, tapering back at y=7..9)
    p(img, 2, 2, C("stone", 1)); hline(img, 3, 12, 2, C("stone", 5)); hline(img, 3, 8, 2, C("stone", 6)); p(img, 13, 2, C("stone", 1))

    # Top plane with subtle recessed square/octagonal carved stone bezel so it reads FLAT, not spherical!
    p(img, 1, 3, C("stone", 1)); hline(img, 2, 13, 3, C("stone", 5)); hline(img, 2, 6, 3, C("stone", 6))
    hline(img, 5, 10, 3, C("stone", 4))  # subtle carved inner recess top edge
    p(img, 14, 3, C("stone", 0))

    p(img, 1, 4, C("stone", 1)); hline(img, 2, 13, 4, C("stone", 5)); hline(img, 2, 4, 4, C("stone", 6))
    hline(img, 5, 10, 4, C("stone", 5)); p(img, 5, 4, C("stone", 4)); p(img, 11, 4, C("stone", 4))
    hline(img, 12, 13, 4, C("stone", 4)); p(img, 14, 4, C("stone", 0))

    p(img, 1, 5, C("stone", 1)); hline(img, 2, 13, 5, C("stone", 5)); hline(img, 2, 9, 5, C("stone", 6))
    hline(img, 11, 13, 5, C("stone", 4)); p(img, 14, 5, C("stone", 0))

    # Crisp 1px sunlit front bevel lip of the capital slab (y=6)
    p(img, 1, 6, C("stone", 1)); hline(img, 2, 13, 6, C("white", 5)); hline(img, 9, 13, 6, C("stone", 5)); p(img, 14, 6, C("stone", 0))

    # Vertical front edge of abacus slab (y=7..8) + carved echinus shadow flare (y=9)
    p(img, 1, 7, C("stone", 1)); hline(img, 2, 13, 7, C("stone", 3)); hline(img, 2, 6, 7, C("stone", 4)); hline(img, 10, 13, 7, C("stone", 2)); p(img, 14, 7, C("stone", 0))
    p(img, 2, 8, C("stone", 1)); hline(img, 3, 12, 8, C("stone", 2)); hline(img, 3, 6, 8, C("stone", 3)); p(img, 13, 8, C("stone", 0))
    p(img, 2, 9, C("stone", 0)); hline(img, 3, 12, 9, C("stone", 2)); hline(img, 4, 7, 9, C("stone", 3)); p(img, 13, 9, C("stone", 0))
    return img


def make_column_wrong() -> Image.Image:
    """WRONG: flat front-elevation capital — only a 2px vertical bar at top, zero 3/4 top surface."""
    img = new_img(16, 48)
    _draw_column_lower(img)
    hline(img, 1, 14, 6, C("stone", 1))
    p(img, 1, 7, C("stone", 1)); hline(img, 2, 13, 7, C("stone", 5)); hline(img, 2, 7, 7, C("stone", 6)); hline(img, 10, 13, 7, C("stone", 4)); p(img, 14, 7, C("stone", 0))
    p(img, 1, 8, C("stone", 1)); hline(img, 2, 13, 8, C("stone", 3)); hline(img, 2, 6, 8, C("stone", 4)); hline(img, 10, 13, 8, C("stone", 2)); p(img, 14, 8, C("stone", 0))
    p(img, 2, 9, C("stone", 0)); hline(img, 3, 12, 9, C("stone", 2)); hline(img, 4, 7, 9, C("stone", 3)); p(img, 13, 9, C("stone", 0))
    return img


# ------------------------------------------------------------------
# Pair 7: Chair (16x32) — WRONG (flat 2px seat strip, no sitting plane) vs RIGHT (6px 3/4 seat + offset legs)
# ------------------------------------------------------------------
def make_chair_right() -> Image.Image:
    img = new_img(16, 32)
    hline(img, 3, 13, 29, C("ink", 0))
    hline(img, 4, 13, 30, C("ink", 1))
    hline(img, 4, 11, 28, C("ink", 1))

    hline(img, 4, 11, 6, C("darkwood", 1))
    hline(img, 4, 11, 7, C("cedar", 5)); hline(img, 9, 11, 7, C("cedar", 3))
    hline(img, 4, 11, 8, C("wood", 4)); hline(img, 9, 11, 8, C("wood", 3))
    hline(img, 4, 11, 9, C("darkwood", 2))
    p(img, 3, 5, C("darkwood", 1)); p(img, 12, 5, C("darkwood", 1))
    for y in range(6, 17):
        p(img, 2, y, C("darkwood", 1)); p(img, 3, y, C("cedar", 4 if y < 11 else 3)); p(img, 4, y, C("wood", 3))
        p(img, 11, y, C("wood", 2)); p(img, 12, y, C("wood", 3 if y < 11 else 2)); p(img, 13, y, C("darkwood", 1))
    for sx in (6, 9):
        for y in range(10, 16):
            p(img, sx, y, C("wood", 4 if sx == 6 else 3)); p(img, sx + 1, y, C("darkwood", 2))

    hline(img, 3, 12, 16, C("darkwood", 2))
    for y in range(17, 21):
        for x in range(2, 14):
            col = C("cedar", 5) if x < 6 else (C("cedar", 4) if x < 11 else C("cedar", 3))
            p(img, x, y, col)
    rect(img, 4, 17, 11, 20, C("red", 3))
    hline(img, 4, 9, 17, C("red", 4)); hline(img, 5, 9, 18, C("red", 5))
    hline(img, 4, 11, 19, C("red", 3)); hline(img, 4, 11, 20, C("red", 2))
    p(img, 11, 17, C("red", 2)); p(img, 11, 18, C("red", 2))
    vline(img, 1, 17, 22, C("darkwood", 1)); vline(img, 14, 17, 22, C("darkwood", 1))
    hline(img, 2, 13, 21, C("cedar", 6)); hline(img, 10, 13, 21, C("cedar", 4))
    hline(img, 2, 13, 22, C("wood", 3)); hline(img, 2, 6, 22, C("wood", 4))
    hline(img, 2, 13, 23, C("darkwood", 2))

    for rx in (5, 10):
        vline(img, rx, 24, 27, C("darkwood", 2)); p(img, rx, 24, C("darkwood", 1))
    hline(img, 6, 9, 26, C("darkwood", 2))

    for (fx, is_left) in ((2, True), (12, False)):
        vline(img, fx, 23, 29, C("wood", 4 if is_left else 3))
        vline(img, fx + 1, 23, 29, C("darkwood", 2 if is_left else 1))
        p(img, fx, 23, C("wood", 3)); p(img, fx, 29, C("darkwood", 1))
    hline(img, 4, 11, 27, C("wood", 3)); hline(img, 4, 7, 27, C("wood", 4))
    return img


def make_chair_wrong() -> Image.Image:
    """WRONG: flat front elevation — backrest goes straight into a 2px thin seat band, no sitting plane."""
    img = new_img(16, 32)
    hline(img, 3, 13, 29, C("ink", 0))
    hline(img, 4, 13, 30, C("ink", 1))

    hline(img, 4, 11, 6, C("darkwood", 1))
    hline(img, 4, 11, 7, C("cedar", 5)); hline(img, 9, 11, 7, C("cedar", 3))
    hline(img, 4, 11, 8, C("wood", 4)); hline(img, 9, 11, 8, C("wood", 3))
    hline(img, 4, 11, 9, C("darkwood", 2))
    p(img, 3, 5, C("darkwood", 1)); p(img, 12, 5, C("darkwood", 1))
    for y in range(6, 20):
        p(img, 2, y, C("darkwood", 1)); p(img, 3, y, C("cedar", 4 if y < 12 else 3)); p(img, 4, y, C("wood", 3))
        p(img, 11, y, C("wood", 2)); p(img, 12, y, C("wood", 3 if y < 12 else 2)); p(img, 13, y, C("darkwood", 1))
    for sx in (6, 9):
        for y in range(10, 20):
            p(img, sx, y, C("wood", 4 if sx == 6 else 3)); p(img, sx + 1, y, C("darkwood", 2))

    # Flat 2px seat strip only (no 3/4 horizontal seat plane!)
    hline(img, 2, 13, 20, C("darkwood", 2))
    hline(img, 2, 13, 21, C("red", 3)); hline(img, 3, 8, 21, C("red", 4))
    p(img, 1, 21, C("darkwood", 1)); p(img, 14, 21, C("darkwood", 1))
    hline(img, 2, 13, 22, C("wood", 3)); hline(img, 2, 6, 22, C("wood", 4))
    p(img, 1, 22, C("darkwood", 1)); p(img, 14, 22, C("darkwood", 1))
    hline(img, 2, 13, 23, C("darkwood", 2))

    # Flat 2-leg elevation (no rear depth-offset legs)
    for (fx, is_left) in ((2, True), (12, False)):
        vline(img, fx, 23, 29, C("wood", 4 if is_left else 3))
        vline(img, fx + 1, 23, 29, C("darkwood", 2 if is_left else 1))
        p(img, fx, 29, C("darkwood", 1))
    hline(img, 4, 11, 27, C("wood", 3)); hline(img, 4, 7, 27, C("wood", 4))
    return img


# ------------------------------------------------------------------
# Pair 8: Barrel (16x32) — WRONG (flat 2px straight top band) vs RIGHT (3/4 elliptical lid)
# ------------------------------------------------------------------
def _draw_barrel_lower(img: Image.Image) -> None:
    hline(img, 3, 13, 29, C("ink", 0))
    hline(img, 4, 13, 30, C("ink", 1))

    stave_cols = {
        2: C("wood", 3), 3: C("wood", 5), 4: C("cedar", 5), 5: C("wood", 4),
        6: C("wood", 2), 7: C("wood", 5), 8: C("wood", 4), 9: C("wood", 3),
        10: C("darkwood", 3), 11: C("wood", 3), 12: C("wood", 2), 13: C("darkwood", 2),
    }
    for y in range(14, 29):
        bulge = 17 <= y <= 24
        x0, x1 = (1, 14) if bulge else (2, 13)
        if y == 28:
            x0, x1 = 3, 12
        p(img, x0, y, C("darkwood", 1)); p(img, x1, y, C("darkwood", 1))
        for x in range(x0 + 1, x1):
            col = stave_cols.get(x, C("wood", 3))
            if y >= 26 and col in (C("cedar", 5), C("wood", 5)):
                col = C("wood", 4)
            elif y >= 27 and col == C("wood", 4):
                col = C("wood", 3)
            p(img, x, y, col)
        if y == 14:
            hline(img, 3, 12, y, C("wood", 2))
            hline(img, 4, 8, y, C("wood", 3))

    for hy in (16, 24):
        for x in range(1, 15):
            dy = 1 if 4 <= x <= 11 else 0
            yy = hy + dy
            in_bulge = 17 <= yy <= 24
            if x in (1, 14) and not in_bulge:
                continue
            if x in (1, 14):
                top_c, bot_c = C("kuro", 1), C("kuro", 1)
            elif x in (4, 5):
                top_c, bot_c = C("steel", 5), C("steel", 3)
            elif x in (2, 3, 6, 7):
                top_c, bot_c = C("steel", 4), C("steel", 2)
            elif x in (8, 9, 10):
                top_c, bot_c = C("steel", 3), C("steel", 1)
            else:
                top_c, bot_c = C("steel", 2), C("kuro", 1)
            p(img, x, yy, top_c)
            if yy + 1 <= 27:
                p(img, x, yy + 1, bot_c)
            if yy + 2 <= 27 and 2 <= x <= 13:
                p(img, x, yy + 2, C("darkwood", 2))
        p(img, 5, hy + 1, C("steel", 6)); p(img, 10, hy + 1, C("steel", 4))

    hline(img, 4, 11, 28, C("darkwood", 1))


def make_barrel_right() -> Image.Image:
    img = new_img(16, 32)
    _draw_barrel_lower(img)
    hline(img, 5, 10, 8, C("darkwood", 1))
    hline(img, 4, 11, 9, C("cedar", 4))
    p(img, 3, 9, C("darkwood", 1)); p(img, 12, 9, C("darkwood", 1))

    p(img, 2, 10, C("darkwood", 1)); p(img, 3, 10, C("cedar", 5))
    hline(img, 4, 11, 10, C("wood", 3)); hline(img, 4, 8, 10, C("wood", 4))
    p(img, 12, 10, C("cedar", 3)); p(img, 13, 10, C("darkwood", 1))

    p(img, 2, 11, C("darkwood", 1)); p(img, 3, 11, C("cedar", 5))
    hline(img, 4, 11, 11, C("cedar", 4)); hline(img, 4, 8, 11, C("cedar", 5)); hline(img, 10, 11, 11, C("cedar", 3))
    p(img, 12, 11, C("cedar", 3)); p(img, 13, 11, C("darkwood", 1))

    p(img, 2, 12, C("darkwood", 1)); p(img, 3, 12, C("cedar", 5))
    hline(img, 4, 11, 12, C("wood", 4)); hline(img, 4, 7, 12, C("cedar", 4))
    p(img, 12, 12, C("wood", 3)); p(img, 13, 12, C("darkwood", 1))

    p(img, 2, 13, C("darkwood", 1))
    hline(img, 3, 12, 13, C("cedar", 5)); hline(img, 4, 9, 13, C("cedar", 6)); hline(img, 11, 12, 13, C("cedar", 3))
    p(img, 13, 13, C("darkwood", 1))
    return img


def make_barrel_wrong() -> Image.Image:
    """WRONG: flat 2px straight top rim band — no 3/4 elliptical lid."""
    img = new_img(16, 32)
    _draw_barrel_lower(img)
    hline(img, 3, 12, 11, C("darkwood", 1))
    p(img, 2, 12, C("darkwood", 1)); hline(img, 3, 12, 12, C("cedar", 4)); hline(img, 4, 8, 12, C("cedar", 5)); p(img, 13, 12, C("darkwood", 1))
    p(img, 2, 13, C("darkwood", 1)); hline(img, 3, 12, 13, C("wood", 4)); hline(img, 10, 12, 13, C("wood", 3)); p(img, 13, 13, C("darkwood", 1))
    return img


def load_font(size: int):
    for pth in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ):
        if Path(pth).exists():
            return ImageFont.truetype(pth, size)
    return ImageFont.load_default()


def main() -> None:
    PAIRS_DIR.mkdir(parents=True, exist_ok=True)
    pairs_row2 = [
        ("cabinet", make_cabinet_wrong(), make_cabinet_right()),
        ("column", make_column_wrong(), make_column_right()),
        ("chair", make_chair_wrong(), make_chair_right()),
        ("barrel", make_barrel_wrong(), make_barrel_right()),
    ]
    for name, w_img, r_img in pairs_row2:
        w_img.save(PAIRS_DIR / f"{name}_wrong.png")
        r_img.save(PAIRS_DIR / f"{name}_right.png")

    row1 = Image.open(PAIRS_DIR / "row1-originals.png").convert("RGB")
    W = row1.width  # 1118
    ROW1_H = 280
    ROW2_H = 290
    GAP_Y = 12
    BG = (70, 72, 82)
    RED = (210, 56, 56)
    GREEN = (56, 185, 76)
    DIV = (92, 95, 108)

    sheet = Image.new("RGB", (W, ROW1_H + GAP_Y + ROW2_H), BG)
    sheet.paste(row1, (0, 0))

    d = ImageDraw.Draw(sheet)
    # Subtle horizontal divider between Row 1 and Row 2
    d.line((5, ROW1_H + GAP_Y // 2, W - 11, ROW1_H + GAP_Y // 2), fill=DIV, width=1)

    font_title = load_font(12)
    font_tag = load_font(11)

    S = 5
    y_base = ROW1_H + GAP_Y
    y_bottom = y_base + ROW2_H - 4

    # Align left edge (x=5) and right edge (x=1107) with Row 1!
    pair_widths = [w_img.width * S + 7 + 10 + r_img.width * S + 7 for _, w_img, r_img in pairs_row2]
    total_w = sum(pair_widths)
    left_x = 5
    right_x = 1108
    gap_x = (right_x - left_x - total_w) // (len(pairs_row2) - 1)

    cur_x = left_x
    for idx, (title, w_img, r_img) in enumerate(pairs_row2):
        d.text((cur_x + 2, y_base + 4), title, fill=(235, 238, 245), font=font_title)
        for j, (tag, im, col) in enumerate((("WRONG", w_img, RED), ("RIGHT", r_img, GREEN))):
            bw = im.width * S + 7
            bh = im.height * S + 7
            bx = cur_x if j == 0 else cur_x + (w_img.width * S + 7) + 10
            by = y_bottom - bh + 1
            d.text((bx + 1, by - 14), tag, fill=col, font=font_tag)
            d.rectangle((bx, by, bx + bw - 1, by + bh - 1), outline=col, width=2)
            big = im.resize((im.width * S, im.height * S), Image.NEAREST)
            patch = sheet.crop((bx + 3, by + 3, bx + 3 + big.width, by + 3 + big.height)).convert("RGBA")
            patch.alpha_composite(big)
            sheet.paste(patch.convert("RGB"), (bx + 3, by + 3))
        cur_x += pair_widths[idx] + gap_x

    OUT_MAIN.parent.mkdir(parents=True, exist_ok=True)
    OUT_PUBLIC.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_MAIN)
    shutil.copyfile(OUT_MAIN, OUT_PUBLIC)
    print(f"Wrote {OUT_MAIN} and {OUT_PUBLIC}: {sheet.size}")


if __name__ == "__main__":
    main()
