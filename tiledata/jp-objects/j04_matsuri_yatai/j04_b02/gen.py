#!/usr/bin/env python3
"""
J04 (j04_matsuri_yatai) — Batch j04_b02
마츠리 놀이·게임 야타이 10종 (1-Pass Carbon Medium object-gen-v2)

Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Pure black #000000 = 0px (uses deep material darks: kuro[0], navy[0], darkwood[0], wood[0], glass[0])
- NO baked-in people / shopkeepers
- Crisp 3/4 top-down orthographic RPG perspective (Form-Class A stalls + Form-Class C bare skeleton frame)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert rgb != (0, 0, 0), "Pure black #000000 is forbidden"
    return (rgb[0], rgb[1], rgb[2], 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_rgba(col) for col in colors] for ramp, colors in RAW_PAL.items()
}
ALLOWED_RGBA = {col for cols in PAL.values() for col in cols}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-yatai-kingyo", 4, 3, "A"),
    ("jp-j04-yatai-yoyo", 4, 3, "A"),
    ("jp-j04-yatai-shateki", 4, 3, "A"),
    ("jp-j04-yatai-omen", 4, 3, "A"),
    ("jp-j04-yatai-wanage", 4, 3, "A"),
    ("jp-j04-yatai-superball", 4, 3, "A"),
    ("jp-j04-yatai-kuji", 4, 3, "A"),
    ("jp-j04-yatai-katanuki", 3, 3, "A"),
    ("jp-j04-yatai-closed-day", 4, 3, "A"),
    ("jp-j04-yatai-empty-frame", 4, 3, "C"),
]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                assert col in ALLOWED_RGBA, f"Color {col} not in fable-city.json"
                assert col[:3] != (0, 0, 0), "Pure black forbidden"
                self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        key: dict[str, tuple[int, int, int, int]],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    self.set(ox + dx, oy + dy, key[ch])

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# Shared Festival Architectural & Prop Micro-Helpers (3/4 Orthographic)
# ---------------------------------------------------------------------------
def draw_contact_shadow_box(cv: Canvas, x0: int, x1: int, y_base: int) -> None:
    """Opaque right-bottom 3/4 ground contact shadow (no pure black, no alpha)."""
    sh_dark = c("kuro", 0)
    sh_mid = c("asphalt", 0)
    cv.hline(x0 + 1, x1 + 1, y_base, sh_dark)
    cv.hline(x0 + 2, x1 + 2, y_base + 1, sh_mid)
    cv.vline(x1 + 1, y_base - 4, y_base, sh_dark)
    cv.vline(x1 + 2, y_base - 2, y_base + 1, sh_mid)


def draw_striped_canopy_34(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    stripe_w: int,
    ramp_a: str,
    ramp_b: str,
    idx_a: tuple[int, int, int, int],  # (outline, shade, mid, lit)
    idx_b: tuple[int, int, int, int],
    scallop: bool = True,
) -> None:
    """
    Orthographic 3/4 festival awning canopy:
    - Strictly rectangular vertical sides [x0..x1] (zero trapezoid / zero isometric side face)
    - 9px deep pitched top plane (y0..y0+8) with wooden ridge bar + seam ribs
    - 1px crisp front eave fold (y0+9)
    - 2-3px front valance / scalloped fringe (y0+10..y0+12)
    """
    # Wooden ridge pole across top edge
    cv.hline(x0, x1, y0, c("darkwood", 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, c("cedar", 4))
    cv.set(x0, y0 + 1, c("wood", 1))
    cv.set(x1, y0 + 1, c("wood", 1))

    for x in range(x0, x1 + 1):
        is_border = x == x0 or x == x1
        stripe_idx = ((x - x0) // stripe_w) % 2
        ramp = ramp_a if stripe_idx == 0 else ramp_b
        o_i, s_i, m_i, l_i = idx_a if stripe_idx == 0 else idx_b
        is_seam = ((x - x0) % stripe_w == 0) and not is_border

        for dy in range(2, 9):
            y = y0 + dy
            if is_border:
                cv.set(x, y, c(ramp, o_i))
            elif dy == 2:
                # Shadow just under ridge pole
                cv.set(x, y, c(ramp, s_i))
            elif dy in (3, 4, 5):
                # Upper sunlit 3/4 roof plane
                col = c(ramp, m_i) if is_seam else c(ramp, l_i)
                # Subtle fabric weave highlight near top-left light source
                if dy == 3 and not is_seam and (x % 2 == 0):
                    col = c(ramp, min(len(PAL[ramp]) - 1, l_i + 1)) if l_i + 1 < len(PAL[ramp]) else col
                cv.set(x, y, col)
            elif dy in (6, 7):
                # Mid slope plane
                cv.set(x, y, c(ramp, s_i if is_seam else m_i))
            else:
                # dy == 8: pre-eave dip
                cv.set(x, y, c(ramp, s_i))

        # y0 + 9: Crisp 1px front eave lip highlight
        cv.set(x, y0 + 9, c(ramp, o_i if is_border else l_i))

        # y0 + 10..12: Front valance flap
        cv.set(x, y0 + 10, c(ramp, o_i if is_border else m_i))
        cv.set(x, y0 + 11, c(ramp, o_i if is_border else s_i))
        if scallop:
            pos_in_stripe = (x - x0) % stripe_w
            if not is_border and 1 <= pos_in_stripe <= stripe_w - 2:
                cv.set(x, y0 + 12, c(ramp, o_i))
        else:
            cv.set(x, y0 + 12, c(ramp, o_i))


def draw_wood_posts(cv: Canvas, xl: int, xr: int, y_top: int, y_bot: int) -> None:
    """3px vertical cedar support pillars on left and right sides."""
    for px in (xl, xr):
        for y in range(y_top, y_bot + 1):
            sh = y < y_top + 2
            cv.set(px, y, c("darkwood", 0))
            cv.set(px + 1, y, c("wood", 2) if sh else c("cedar", 4))
            cv.set(px + 2, y, c("wood", 1) if sh else c("wood", 3))


def draw_glowing_bulb(cv: Canvas, cx: int, cy: int) -> None:
    """Warm tungsten festival bare bulb with crisp socket and warm 1px glow."""
    cv.set(cx, cy - 1, c("kuro", 2))
    cv.set(cx, cy, c("cream", 6))
    cv.set(cx, cy + 1, c("yellow", 5))
    for dx, dy in ((-1, 0), (1, 0), (-1, 1), (1, 1), (0, 2)):
        old = cv.get(cx + dx, cy + dy)
        if old[3] == 255 and old not in (c("cream", 6), c("yellow", 5)):
            # Warm highlight accent on nearby dark background
            if old in (c("darkwood", 0), c("darkwood", 1), c("kuro", 0), c("kuro", 1), c("navy", 0), c("navy", 1)):
                cv.set(cx + dx, cy + dy, c("orange", 2))
        elif old[3] == 0:
            cv.set(cx + dx, cy + dy, c("yellow", 4))


def draw_chochin(cv: Canvas, cx: int, y_top: int, body_ramp: str = "red") -> None:
    """5x7 hanging festival paper lantern (chochin) with warm lit band."""
    k = {
        "k": c("kuro", 1),
        "r": c(body_ramp, 2),
        "R": c(body_ramp, 4),
        "L": c(body_ramp, 5),
        "w": c("cream", 5),
        "W": c("cream", 6),
        "y": c("yellow", 4),
    }
    rows = [
        ".kkk.",
        "krRrk",
        "kWwWk",
        "kRLRk",
        "kWwWk",
        ".krk.",
        "..y..",
    ]
    cv.stamp(cx - 2, y_top, rows, k)


def draw_kohaku_skirt(cv: Canvas, x0: int, x1: int, y0: int, y1: int, stripe_w: int = 5) -> None:
    """Classic pleated red-and-white Japanese festival apron curtain (紅白幕)."""
    cv.hline(x0, x1, y0, c("darkwood", 1))
    for x in range(x0, x1 + 1):
        is_edge = x == x0 or x == x1
        idx = ((x - x0) // stripe_w) % 2
        fold = (x - x0) % stripe_w
        ramp = "red" if idx == 0 else "white"
        for y in range(y0 + 1, y1):
            if is_edge:
                cv.set(x, y, c("darkwood", 0))
                continue
            if y == y0 + 1:
                # Shadow directly under counter lip
                col = c("red", 1) if idx == 0 else c("white", 2)
            elif fold == 0:
                col = c("red", 2) if idx == 0 else c("white", 3)
            elif fold == 2:
                col = c("red", 4) if idx == 0 else c("white", 6)
            else:
                col = c("red", 3) if idx == 0 else c("white", 5)
            cv.set(x, y, col)
        cv.set(x, y1, c("darkwood", 0))


# ---------------------------------------------------------------------------
# 1. jp-j04-yatai-kingyo (64x48, 4x3, Class A)
# Goldfish-scooping stall with glowing turquoise rectangular pool dotted with
# tiny bright-orange goldfish, white paper poi scoops, and small bowls.
# ---------------------------------------------------------------------------
def gen_yatai_kingyo() -> None:
    cv = Canvas(64, 48)
    draw_contact_shadow_box(cv, 4, 59, 45)

    # Interior dark wooden backdrop & back equipment rail (NO person!)
    cv.rect(6, 13, 57, 24, c("darkwood", 1))
    cv.hline(6, 57, 14, c("darkwood", 0))
    for gx in range(10, 55, 8):
        cv.vline(gx, 14, 22, c("darkwood", 0))
    # Back utility shelf holding takeaway water bags & nested plastic bowls
    cv.hline(8, 55, 20, c("wood", 3))
    cv.hline(8, 55, 21, c("wood", 1))
    # Clear takeaway bags hanging on back bar (x=11, 16, 46, 51)
    bag_k = {
        "r": c("red", 3),
        "g": c("glass", 5),
        "w": c("white", 6),
        "t": c("teal", 4),
        "o": c("orange", 4),
    }
    bag_pat = [
        ".r.",
        "gwg",
        "gtg",
        "gog",
    ]
    for bx in (11, 16, 46, 51):
        cv.stamp(bx, 15, bag_pat, bag_k)

    # Neatly nested colorful takeaway bowls & spare white poi stack on back shelf
    for sx, sr in ((22, "yellow"), (27, "white"), (36, "pink"), (41, "blue")):
        cv.hline(sx, sx + 2, 18, c(sr, 5))
        cv.hline(sx, sx + 2, 19, c(sr, 3))

    # Cedar support pillars
    draw_wood_posts(cv, 4, 57, 12, 44)

    # Red-and-white classic matsuri awning canopy (y=2..14)
    draw_striped_canopy_34(
        cv, 2, 61, 2, stripe_w=6,
        ramp_a="red", ramp_b="white",
        idx_a=(0, 2, 3, 4), idx_b=(1, 3, 5, 6),
        scallop=True,
    )

    # Small traditional kingyo sign plaque hung under top-center eave
    cv.rect(24, 12, 39, 16, c("cream", 6))
    cv.frame(24, 12, 39, 16, c("red", 2))
    # Tiny red pixel goldfish + kanji strokes on plaque
    cv.set(27, 14, c("red", 3))
    cv.set(28, 14, c("orange", 4))
    cv.set(26, 13, c("red", 4))
    cv.set(26, 15, c("red", 4))
    for sx in (31, 33, 36, 37):
        cv.set(sx, 14, c("kuro", 1))
    cv.set(32, 13, c("kuro", 1))
    cv.set(35, 13, c("red", 3))

    # Glowing lanterns at left & right eaves + warm bulbs
    draw_chochin(cv, 8, 13, "red")
    draw_chochin(cv, 55, 13, "red")
    draw_glowing_bulb(cv, 19, 13)
    draw_glowing_bulb(cv, 44, 13)

    # 3/4 Rectangular Turquoise Goldfish Pool Basin (y=23..36, 14px deep top plane!)
    # Outer wooden & blue-vinyl tank rim
    cv.rect(4, 23, 59, 36, c("blue", 1))
    cv.hline(4, 59, 23, c("navy", 0))
    cv.hline(5, 58, 24, c("blue", 4))  # top back rim highlight
    cv.hline(5, 58, 35, c("blue", 5))  # front rim highlight
    cv.hline(4, 59, 36, c("navy", 1))  # front lip edge
    cv.vline(5, 24, 35, c("blue", 3))
    cv.vline(58, 24, 35, c("blue", 3))
    # Side wood tray ledges on left (x=6..11) and right (x=52..57) for poi & bowls
    cv.rect(6, 25, 11, 34, c("cedar", 4))
    cv.hline(6, 11, 25, c("cedar", 6))
    cv.vline(11, 25, 34, c("wood", 2))
    cv.rect(52, 25, 57, 34, c("cedar", 4))
    cv.hline(52, 57, 25, c("cedar", 6))
    cv.vline(52, 25, 34, c("wood", 2))

    # Glowing turquoise water surface (x=12..51, y=25..34)
    cv.rect(12, 25, 51, 34, c("teal", 3))
    # Inner tank wall shadow at north edge of pool (3/4 depth inside basin!)
    cv.hline(12, 51, 25, c("teal", 1))
    cv.hline(12, 51, 26, c("teal", 2))
    cv.vline(12, 25, 34, c("teal", 1))
    cv.vline(51, 25, 34, c("teal", 2))
    # Bright turquoise caustics & glowing bulb reflections on water
    for rx, ry in ((15, 28), (22, 27), (31, 29), (39, 27), (46, 30), (19, 32), (35, 33), (44, 33)):
        cv.hline(rx, rx + 2, ry, c("teal", 4))
    for sx, sy in ((18, 27), (29, 28), (43, 28), (25, 33), (40, 32)):
        cv.set(sx, sy, c("teal", 5))
        cv.set(sx + 1, sy, c("glass", 6))

    # Small underwater oxygen bubbler stone at x=14, y=31
    cv.set(14, 32, c("blue", 2))
    cv.set(14, 31, c("glass", 6))
    cv.set(15, 30, c("white", 6))
    cv.set(14, 29, c("teal", 5))

    # Tiny bright-orange & crimson goldfish swimming across the glowing turquoise water!
    # Right-swimming fish: head orange[4]/red[3], body orange[3], fluttering white/orange tail
    fish_r = [
        (17, 29, "orange"),
        (26, 27, "red"),
        (34, 31, "orange"),
        (45, 29, "orange"),
        (29, 33, "red"),
    ]
    for fx, fy, fr in fish_r:
        cv.set(fx, fy, c("white", 6))          # tail fin tip
        cv.set(fx + 1, fy, c(fr, 4))           # body mid
        cv.set(fx + 2, fy, c(fr, 3))           # head
        if (fx + fy) % 2 == 0:
            cv.set(fx, fy - 1, c("orange", 5)) # forked tail fin

    # Left-swimming & diagonal goldfish
    fish_l = [
        (21, 31, "red"),
        (31, 28, "orange"),
        (39, 30, "red"),
        (47, 32, "orange"),
        (23, 29, "kuro"),  # classic black demekin telescope goldfish accent!
    ]
    for fx, fy, fr in fish_l:
        if fr == "kuro":
            cv.set(fx, fy, c("kuro", 1))
            cv.set(fx + 1, fy, c("kuro", 2))
            cv.set(fx + 2, fy, c("kuro", 3))
        else:
            cv.set(fx, fy, c(fr, 3))           # head
            cv.set(fx + 1, fy, c(fr, 4))       # body
            cv.set(fx + 2, fy, c("white", 6))  # tail fin

    # White paper poi scoops on left & front ledges (round white disk + colored handle)
    for px, py, hcol in ((7, 27, c("pink", 4)), (8, 31, c("blue", 4)), (53, 27, c("red", 4))):
        cv.rect(px, py, px + 2, py + 1, c("white", 6))
        cv.set(px + 3, py + 1, hcol)
    # Floating poi scoop on water edge + small yellow & pink bowls (owankko) on right tray
    cv.rect(53, 30, 56, 32, c("yellow", 4))
    cv.hline(54, 55, 31, c("teal", 4))  # water inside small bowl with a caught goldfish!
    cv.set(54, 31, c("red", 4))
    cv.rect(19, 34, 21, 35, c("white", 6))
    cv.set(22, 35, c("pink", 4))
    cv.rect(42, 34, 45, 35, c("pink", 4))
    cv.hline(43, 44, 34, c("pink", 5))

    # Front Blue Vinyl & Kohaku Trim Festival Skirt (y=37..45)
    cv.rect(4, 37, 59, 44, c("blue", 2))
    cv.hline(4, 59, 37, c("navy", 0))
    for x in range(5, 59):
        fold = (x - 5) % 6
        col = c("blue", 3) if fold in (1, 2) else (c("blue", 4) if fold == 3 else c("blue", 2))
        for y in range(38, 44):
            cv.set(x, y, col)
    # Decorative white wave stripe across blue skirt
    for x in range(6, 58):
        wy = 41 + ((x // 3) % 2)
        cv.set(x, wy, c("coolwhite", 5))
    cv.frame(4, 37, 59, 44, c("navy", 0))

    cv.save("jp-j04-yatai-kingyo")


# ---------------------------------------------------------------------------
# 2. jp-j04-yatai-yoyo (64x48, 4x3, Class A)
# Water-balloon yoyo-fishing stall featuring a bright cyan basin packed with
# striped pink, yellow, blue, and red floating water balloons under lanterns.
# ---------------------------------------------------------------------------
def gen_yatai_yoyo() -> None:
    cv = Canvas(64, 48)
    draw_contact_shadow_box(cv, 4, 59, 45)

    # Clean open festival interior behind basin (NO person)
    cv.rect(6, 13, 57, 24, c("navy", 0))
    # Sample inflated yoyo balloons dangling from an upper horizontal twine string!
    cv.hline(12, 51, 15, c("cream", 4))
    sample_specs = [
        (16, 18, "pink"),
        (23, 19, "yellow"),
        (31, 18, "red"),
        (39, 19, "blue"),
        (47, 18, "green"),
    ]
    for sx, sy, sr in sample_specs:
        cv.vline(sx, 15, sy - 1, c("white", 4))  # elastic rubber string
        cv.rect(sx - 1, sy, sx + 1, sy + 2, c(sr, 4))
        cv.set(sx - 1, sy, c("white", 6))        # glossy stripe highlight
        cv.set(sx + 1, sy + 2, c(sr, 2))

    # Cedar corner pillars
    draw_wood_posts(cv, 4, 57, 12, 44)

    # Cheerful sky-blue and white striped canopy (y=2..14)
    draw_striped_canopy_34(
        cv, 2, 61, 2, stripe_w=5,
        ramp_a="blue", ramp_b="coolwhite",
        idx_a=(1, 2, 4, 5), idx_b=(0, 2, 4, 5),
        scallop=True,
    )

    # Hanging pastel pink & yellow festival lanterns at eaves + glowing bulbs
    draw_chochin(cv, 9, 13, "pink")
    draw_chochin(cv, 54, 13, "yellow")
    draw_glowing_bulb(cv, 20, 13)
    draw_glowing_bulb(cv, 43, 13)

    # 3/4 Bright Cyan Inflatable/Framed Water Basin (y=23..36)
    cv.rect(4, 23, 59, 36, c("yellow", 3))
    cv.frame(4, 23, 59, 36, c("navy", 0))
    # Puffed yellow/blue vinyl pool tube rim
    cv.hline(5, 58, 24, c("yellow", 5))
    cv.hline(5, 58, 35, c("yellow", 5))
    cv.vline(5, 24, 35, c("yellow", 4))
    cv.vline(58, 24, 35, c("yellow", 4))

    # Compact right-side cedar tray of twisted paper koyori hooks & red hand pump
    cv.rect(52, 25, 57, 34, c("cedar", 4))
    cv.frame(52, 25, 57, 34, c("wood", 1))
    for ky in (27, 29):
        cv.hline(53, 56, ky, c("white", 6))
        cv.set(56, ky, c("steel", 3))
    cv.rect(53, 31, 55, 33, c("red", 4))
    cv.set(54, 31, c("red", 5))

    # Bright cyan water surface (x=6..51, y=25..34)
    cv.rect(6, 25, 51, 34, c("glass", 5))
    cv.hline(6, 51, 25, c("glass", 2))
    cv.hline(6, 51, 26, c("glass", 4))
    for wx in range(8, 50, 6):
        cv.set(wx, 27, c("glass", 6))
        cv.set(wx + 2, 33, c("glass", 6))

    # Densely packed floating striped water balloons (3x3 plump spheres with diagonal white stripes!)
    balloons = [
        (8, 26, "pink"), (13, 27, "yellow"), (18, 26, "blue"), (23, 27, "red"),
        (28, 26, "green"), (33, 27, "pink"), (38, 26, "yellow"), (43, 27, "red"), (48, 26, "blue"),
        (10, 30, "blue"), (15, 31, "red"), (20, 30, "yellow"), (25, 31, "pink"),
        (30, 30, "blue"), (35, 31, "orange"), (40, 30, "green"), (45, 31, "pink"), (48, 30, "yellow"),
    ]
    for bx, by, br in balloons:
        # 3x3 rounded balloon cluster (corners softened by water or rim)
        cv.set(bx + 1, by, c(br, 4))
        cv.set(bx, by + 1, c(br, 4))
        cv.set(bx + 1, by + 1, c("white", 6))   # iconic painted white swirl stripe!
        cv.set(bx + 2, by + 1, c(br, 3))
        cv.set(bx + 1, by + 2, c(br, 2))
        cv.set(bx, by, c("white", 5))           # top-left glossy wet highlight
        cv.set(bx + 2, by + 2, c("glass", 3))   # water meniscus shadow

    # Front Festive Skirt: alternating cyan-blue, yellow, and pink panels (y=37..44)
    for x in range(4, 60):
        if x in (4, 59):
            for y in range(37, 45):
                cv.set(x, y, c("navy", 0))
            continue
        panel = ((x - 5) // 6) % 3
        pramp = ("blue", "yellow", "pink")[panel]
        for y in range(37, 45):
            if y in (37, 44):
                cv.set(x, y, c("navy", 0))
            elif y == 38:
                cv.set(x, y, c(pramp, 2))
            else:
                cv.set(x, y, c(pramp, 4 if ((x - 5) % 6 in (2, 3)) else 3))

    cv.save("jp-j04-yatai-yoyo")


# ---------------------------------------------------------------------------
# 3. jp-j04-yatai-shateki (64x48, 4x3, Class A)
# Nostalgic cork-rifle shooting gallery stall lined with tiered shelves of
# boxed toys, plush prizes, and wooden cork rifles resting on red counter.
# ---------------------------------------------------------------------------
def gen_yatai_shateki() -> None:
    cv = Canvas(64, 48)
    draw_contact_shadow_box(cv, 4, 59, 45)

    # Dark wood back gallery chamber (y=13..30) — NO shopkeeper!
    cv.rect(5, 13, 58, 30, c("darkwood", 1))
    # Vertical wainscoting plank grooves in dark wood background
    for gx in range(9, 56, 6):
        cv.vline(gx, 14, 29, c("darkwood", 0))

    # 3 Tiered Cedar Prize Shelves (y=19, y=24, y=29)
    for sy in (19, 24, 29):
        cv.hline(7, 56, sy, c("cedar", 5))
        cv.hline(7, 56, sy + 1, c("wood", 2))

    # Top Shelf Prizes (y=15..18): Boxed robots, retro snack tins, golden trophy cup
    # Box 1 (blue robot box)
    cv.rect(9, 15, 13, 18, c("blue", 4))
    cv.hline(9, 13, 15, c("blue", 5))
    cv.rect(10, 16, 12, 17, c("yellow", 5))
    # Box 2 (pink plush bear)
    cv.rect(16, 15, 19, 18, c("pink", 4))
    cv.set(16, 14, c("pink", 5))
    cv.set(19, 14, c("pink", 5))
    cv.set(17, 16, c("kuro", 1))
    cv.set(18, 16, c("white", 6))
    # Box 3 (tall red game box)
    cv.rect(22, 14, 26, 18, c("red", 3))
    cv.hline(22, 26, 14, c("red", 5))
    cv.rect(23, 16, 25, 17, c("cream", 6))
    # Center Bullseye Target Plate
    cv.rect(29, 15, 34, 18, c("white", 6))
    cv.frame(29, 15, 34, 18, c("red", 3))
    cv.rect(31, 16, 32, 17, c("red", 4))
    # Box 4 (yellow monster box)
    cv.rect(37, 15, 41, 18, c("yellow", 4))
    cv.hline(37, 41, 15, c("yellow", 5))
    cv.set(39, 16, c("red", 3))
    # Green frog plushie
    cv.rect(44, 15, 47, 18, c("foliage", 5))
    cv.set(44, 15, c("white", 6))
    cv.set(47, 15, c("white", 6))
    # White boxed model kit
    cv.rect(50, 15, 54, 18, c("coolwhite", 5))
    cv.hline(50, 54, 16, c("blue", 4))

    # Middle Shelf Prizes (y=21..23): Precariously perched snack boxes & tin cans
    mid_prizes = [
        (10, 3, "orange"), (15, 4, "teal"), (21, 3, "yellow"), (26, 4, "pink"),
        (33, 3, "blue"), (38, 4, "red"), (44, 3, "cream"), (49, 4, "green"),
    ]
    for px, pw, pr in mid_prizes:
        cv.rect(px, 21, px + pw - 1, 23, c(pr, 4))
        cv.hline(px, px + pw - 1, 21, c(pr, 5))
        cv.set(px + 1, 22, c("white", 6))

    # Lower Shelf Prizes (y=26..28): Small caramel boxes, daruma dolls, soda cans
    low_prizes = [
        (9, "red"), (13, "yellow"), (18, "white"), (23, "blue"), (28, "orange"),
        (34, "pink"), (39, "teal"), (44, "yellow"), (49, "red"), (53, "coolwhite"),
    ]
    for px, pr in low_prizes:
        cv.rect(px, 26, px + 2, 28, c(pr, 4))
        cv.hline(px, px + 2, 26, c(pr, 5))

    # Cedar corner pillars
    draw_wood_posts(cv, 4, 57, 12, 30)

    # Warm Vermilion & Cream Showa Canopy + Indigo Target Noren Valance (y=2..14)
    draw_striped_canopy_34(
        cv, 2, 61, 2, stripe_w=6,
        ramp_a="aka", ramp_b="cream",
        idx_a=(1, 3, 4, 5), idx_b=(1, 3, 5, 6),
        scallop=False,
    )
    # Indigo noren valance flap across y=11..13 with white bullseye & strokes
    cv.rect(4, 11, 59, 13, c("navy", 2))
    cv.hline(4, 59, 13, c("navy", 0))
    for split_x in (17, 31, 45):
        cv.set(split_x, 13, c("darkwood", 1))
    # Crisp white motifs on indigo noren flaps
    for mx in (10, 24, 38, 52):
        cv.hline(mx - 1, mx + 1, 12, c("white", 6))
        cv.set(mx, 11, c("red", 4))

    # 4 Warm glowing bare tungsten bulbs illuminating the prize shelves
    for bx in (13, 25, 38, 50):
        draw_glowing_bulb(cv, bx, 14)

    # Deep 3/4 Crimson Felt Shooting Counter (y=30..36 — 7px deep top plane!)
    cv.rect(4, 30, 59, 36, c("red", 3))
    cv.hline(4, 59, 30, c("red", 1))      # inner counter back edge
    cv.hline(5, 58, 31, c("red", 4))      # lit felt top plane
    cv.hline(5, 58, 35, c("red", 5))      # crisp front 3/4 counter edge highlight!
    cv.hline(4, 59, 36, c("red", 1))      # front bevel overhang
    cv.vline(4, 30, 36, c("darkwood", 0))
    cv.vline(59, 30, 36, c("darkwood", 0))

    # 3 Wooden Cork Rifles resting crisply on the crimson counter pointing toward the shelves!
    for rx in (12, 30, 46):
        # Drop shadow on red felt so rifles pop at 1x scale
        cv.vline(rx + 2, 30, 34, c("red", 1))
        cv.hline(rx + 1, rx + 3, 35, c("red", 1))
        # Gleaming steel barrel pointing inward across back counter lip (y=28..31)
        cv.vline(rx, 28, 31, c("steel", 6))
        cv.vline(rx + 1, 29, 31, c("steel", 2))
        cv.set(rx, 28, c("orange", 5))  # bright cork pellet loaded in muzzle!
        # Warm natural cedar wooden rifle stock angled toward player (y=32..35)
        cv.rect(rx, 32, rx + 1, 33, c("cedar", 5))
        cv.rect(rx + 1, 33, rx + 2, 35, c("cedar", 6))
        cv.set(rx, 34, c("wood", 2))

    # Small brass dishes of cork pellets between the rifles
    for dx in (21, 39):
        cv.rect(dx, 32, dx + 3, 34, c("yellow", 3))
        cv.set(dx + 1, 32, c("cream", 6))
        cv.set(dx + 2, 33, c("orange", 5))

    # Classic Red-and-White Pleated Kohaku-Maku Front Skirt (y=37..44)
    draw_kohaku_skirt(cv, 4, 59, 37, 44, stripe_w=5)

    cv.save("jp-j04-yatai-shateki")


# ---------------------------------------------------------------------------
# 4. jp-j04-yatai-omen (64x48, 4x3, Class A)
# Striking matsuri mask stall with its entire back wall densely hung with
# painted white fox masks (kitsune), red tengu, hyottoko, and hero masks.
# ---------------------------------------------------------------------------
def gen_yatai_omen() -> None:
    cv = Canvas(64, 48)
    draw_contact_shadow_box(cv, 4, 59, 45)

    # Dark lattice mask display wall (x=5..58, y=13..34)
    cv.rect(5, 13, 58, 34, c("darkwood", 0))
    for gx in range(7, 58, 7):
        cv.vline(gx, 13, 33, c("wood", 1))
    for gy in (19, 26, 33):
        cv.hline(6, 57, gy, c("wood", 2))

    # Helper miniature 6x6 recognizable Japanese festival masks!
    def mask_kitsune(ox: int, oy: int) -> None:
        k = {
            "r": c("red", 3),
            "R": c("red", 4),
            "w": c("white", 5),
            "W": c("white", 6),
            "k": c("kuro", 1),
        }
        cv.stamp(ox, oy, [
            "rW..Wr",
            "WWWWWW",
            "WkWWkW",
            ".WRRW.",
            "..Wk..",
        ], k)

    def mask_tengu(ox: int, oy: int) -> None:
        k = {
            "r": c("red", 3),
            "R": c("red", 4),
            "L": c("red", 5),
            "k": c("kuro", 0),
            "w": c("white", 6),
        }
        cv.stamp(ox, oy, [
            ".rRRr.",
            "rkRRkr",
            "rRLLRr",
            "rRLLRr",
            ".rwwr.",
        ], k)

    def mask_hyottoko(ox: int, oy: int) -> None:
        k = {
            "b": c("blue", 4),
            "w": c("white", 6),
            "c": c("cream", 5),
            "C": c("cream", 6),
            "k": c("kuro", 1),
            "r": c("red", 4),
        }
        cv.stamp(ox, oy, [
            "bwbbwb",
            "CCCCCC",
            "CkCCkC",
            "CCCrCC",
            ".cccc.",
        ], k)

    def mask_hero(ox: int, oy: int, ramp: str, visor: str = "yellow") -> None:
        k = {
            "m": c(ramp, 3),
            "M": c(ramp, 4),
            "L": c(ramp, 5),
            "v": c(visor, 5),
            "w": c("white", 6),
        }
        cv.stamp(ox, oy, [
            ".MLwM.",
            "MMMMMM",
            "mvvvvm",
            "mMwwMm",
            ".mmmm.",
        ], k)

    def mask_okame(ox: int, oy: int) -> None:
        k = {
            "k": c("kuro", 1),
            "w": c("white", 6),
            "W": c("white", 5),
            "p": c("pink", 4),
            "r": c("red", 4),
        }
        cv.stamp(ox, oy, [
            "kkwwkk",
            "kwwwwk",
            "wpwwpw",
            "WWrrWW",
            ".WWWW.",
        ], k)

    # Dense 3 rows x 7 columns = 21 vivid festival masks filling the entire wall!
    cols_x = [8, 15, 22, 29, 36, 43, 50]
    # Row 1 (y=14..18)
    mask_kitsune(cols_x[0], 14)
    mask_tengu(cols_x[1], 14)
    mask_hero(cols_x[2], 14, "green", "red")
    mask_kitsune(cols_x[3], 14)
    mask_hero(cols_x[4], 14, "blue", "yellow")
    mask_hyottoko(cols_x[5], 14)
    mask_kitsune(cols_x[6], 14)

    # Row 2 (y=21..25)
    mask_hero(cols_x[0], 21, "red", "teal")
    mask_kitsune(cols_x[1], 21)
    mask_okame(cols_x[2], 21)
    mask_tengu(cols_x[3], 21)
    mask_kitsune(cols_x[4], 21)
    mask_hero(cols_x[5], 21, "pink", "white")
    mask_tengu(cols_x[6], 21)

    # Row 3 (y=28..32)
    mask_hyottoko(cols_x[0], 28)
    mask_hero(cols_x[1], 28, "yellow", "blue")
    mask_kitsune(cols_x[2], 28)
    mask_hero(cols_x[3], 28, "teal", "yellow")
    mask_okame(cols_x[4], 28)
    mask_kitsune(cols_x[5], 28)
    mask_hero(cols_x[6], 28, "orange", "green")

    # Cedar side pillars framing the mask wall
    draw_wood_posts(cv, 4, 57, 12, 34)

    # Traditional Deep Indigo & Vermilion Canopy (y=2..13)
    draw_striped_canopy_34(
        cv, 2, 61, 2, stripe_w=7,
        ramp_a="navy", ramp_b="red",
        idx_a=(0, 2, 3, 4), idx_b=(0, 2, 3, 4),
        scallop=True,
    )

    # Bright string of 5 bare glowing festival bulbs illuminating the mask wall!
    for bx in (11, 21, 32, 42, 52):
        draw_glowing_bulb(cv, bx, 13)

    # 3/4 Front Display Ledge Counter (y=34..38, 5px deep top plane)
    cv.rect(4, 34, 59, 38, c("cedar", 4))
    cv.hline(4, 59, 34, c("darkwood", 0))
    cv.hline(5, 58, 35, c("cedar", 5))
    cv.hline(5, 58, 37, c("cedar", 6))  # front edge highlight
    cv.hline(4, 59, 38, c("wood", 1))
    cv.vline(4, 34, 38, c("darkwood", 0))
    cv.vline(59, 34, 38, c("darkwood", 0))

    # Stacked spare fox masks & wooden coin tray resting on counter
    cv.rect(10, 35, 14, 36, c("white", 6))
    cv.set(11, 35, c("red", 4))
    cv.set(13, 35, c("red", 4))
    cv.rect(28, 35, 34, 36, c("wood", 2))
    cv.set(30, 35, c("yellow", 5))
    cv.set(32, 35, c("yellow", 4))
    cv.rect(48, 35, 52, 36, c("red", 4))
    cv.set(50, 35, c("white", 6))

    # Deep Indigo Festival Skirt with White Diamond Crest Motif (y=39..44)
    cv.rect(4, 39, 59, 44, c("navy", 2))
    cv.frame(4, 39, 59, 44, c("navy", 0))
    for cx in (14, 26, 38, 50):
        cv.set(cx, 40, c("white", 6))
        cv.hline(cx - 1, cx + 1, 41, c("white", 5))
        cv.set(cx, 42, c("white", 6))

    cv.save("jp-j04-yatai-omen")


# ---------------------------------------------------------------------------
# 5. jp-j04-yatai-wanage (64x48, 4x3, Class A)
# Cheerful festival ring-toss booth with sloped wooden pegboard stacked with
# colorful prize bottles and braided bamboo toss rings on counter.
# ---------------------------------------------------------------------------
def gen_yatai_wanage() -> None:
    cv = Canvas(64, 48)
    draw_contact_shadow_box(cv, 4, 59, 45)

    # Interior Sloped Cedar Pegboard (x=6..57, y=14..30) — NO person!
    cv.rect(6, 14, 57, 30, c("cedar", 3))
    # Sloped board horizontal step grid lines & side wood rails
    for gy in (16, 21, 26):
        cv.hline(7, 56, gy, c("wood", 2))
        cv.hline(7, 56, gy + 1, c("cedar", 4))
    for gx in range(13, 55, 8):
        cv.vline(gx, 15, 29, c("wood", 2))

    # Upright target pegs & colorful prize bottles/boxes on the sloped pegboard
    # Row 1 (top high-score row y=15..18): Painted white score squares + sparkling prize bottles
    row1 = [
        (10, "blue"), (18, "red"), (26, "yellow"), (34, "teal"), (42, "pink"), (50, "green"),
    ]
    for px, pr in row1:
        cv.rect(px - 1, 17, px + 2, 19, c("cream", 5))
        cv.rect(px, 16, px + 1, 18, c(pr, 4))
        cv.set(px, 15, c("white", 6))  # bottle cap

    # Row 2 (mid row y=20..23): Ramune bottles & pegs — two pegs already ringed!
    row2 = [
        (11, "teal", True), (19, "orange", False), (27, "blue", False),
        (35, "red", True), (43, "yellow", False), (51, "pink", False),
    ]
    for px, pr, ringed in row2:
        cv.rect(px, 21, px + 1, 23, c(pr, 4))
        cv.set(px, 20, c(pr, 5))
        if ringed:
            # Braided bamboo ring looped around the prize base!
            cv.hline(px - 1, px + 2, 23, c("straw", 5))
            cv.set(px - 1, 22, c("straw", 4))
            cv.set(px + 2, 22, c("straw", 4))

    # Row 3 (front row y=25..28): Wooden score pegs with painted tips
    for px in range(9, 55, 6):
        cv.vline(px, 26, 28, c("cream", 5))
        cv.set(px, 26, c("red", 4))
        cv.set(px + 1, 28, c("wood", 1))

    # Cedar side posts
    draw_wood_posts(cv, 4, 57, 12, 31)

    # Cheerful Green & Cream Striped Canopy (y=2..13)
    draw_striped_canopy_34(
        cv, 2, 61, 2, stripe_w=6,
        ramp_a="green", ramp_b="cream",
        idx_a=(0, 2, 3, 4), idx_b=(1, 3, 5, 6),
        scallop=True,
    )

    # Festive triangular bunting flags strung under eave + glowing bulbs
    bunting_cols = ["red", "yellow", "blue", "pink", "orange", "teal"]
    for i, fx in enumerate(range(9, 55, 7)):
        bc = c(bunting_cols[i % len(bunting_cols)], 4)
        cv.hline(fx, fx + 2, 13, bc)
        cv.set(fx + 1, 14, bc)
    draw_glowing_bulb(cv, 17, 14)
    draw_glowing_bulb(cv, 32, 14)
    draw_glowing_bulb(cv, 46, 14)

    # 3/4 Natural Cedar Counter Top (y=31..36 — 6px deep top plane!)
    cv.rect(4, 31, 59, 36, c("floorwood", 4))
    cv.hline(4, 59, 31, c("darkwood", 0))
    cv.hline(5, 58, 32, c("floorwood", 5))
    cv.hline(5, 58, 35, c("cedar", 6))  # front lip highlight
    cv.hline(4, 59, 36, c("wood", 1))
    cv.vline(4, 31, 36, c("darkwood", 0))
    cv.vline(59, 31, 36, c("darkwood", 0))

    # Braided Bamboo Toss Rings (hollow 4x3 pixel ovals with red/blue tape binding!) on counter
    def draw_ring(rx: int, ry: int, tape_ramp: str = "red") -> None:
        cv.hline(rx + 1, rx + 2, ry, c("straw", 5))
        cv.hline(rx + 1, rx + 2, ry + 2, c("straw", 4))
        cv.set(rx, ry + 1, c("straw", 5))
        cv.set(rx + 3, ry + 1, c(tape_ramp, 4))

    draw_ring(9, 32, "red")
    draw_ring(15, 33, "blue")
    draw_ring(28, 32, "red")
    draw_ring(34, 33, "red")
    draw_ring(46, 32, "blue")
    # Small wooden basket stacked high with rings on right end (x=52..56)
    cv.rect(52, 32, 56, 35, c("wood", 3))
    cv.hline(52, 56, 31, c("straw", 5))
    cv.hline(53, 55, 30, c("straw", 4))

    # Green-and-Yellow Festive Apron Skirt (y=37..44)
    for x in range(4, 60):
        if x in (4, 59):
            for y in range(37, 45):
                cv.set(x, y, c("darkwood", 0))
            continue
        stripe = ((x - 5) // 5) % 2
        sr = "green" if stripe == 0 else "cream"
        for y in range(37, 45):
            if y in (37, 44):
                cv.set(x, y, c("darkwood", 0))
            elif y == 38:
                cv.set(x, y, c(sr, 2 if stripe == 0 else 3))
            else:
                cv.set(x, y, c(sr, 3 if stripe == 0 else 5))

    cv.save("jp-j04-yatai-wanage")


# ---------------------------------------------------------------------------
# 6. jp-j04-yatai-superball (64x48, 4x3, Class A)
# Sparkling blue-water bouncy-ball scooping trough overflowing with neon pink,
# yellow, green, and cyan rubber superballs under bright bare bulbs.
# ---------------------------------------------------------------------------
def gen_yatai_superball() -> None:
    cv = Canvas(64, 48)
    draw_contact_shadow_box(cv, 4, 59, 45)

    # Interior space behind trough (NO person!): clear jars of giant prize superballs & plastic cups
    cv.rect(6, 13, 57, 23, c("kuro", 1))
    cv.hline(8, 55, 20, c("steel", 3))
    # Display jars of jumbo sparkly superballs on back shelf (left & right)
    for jx, jr in ((10, "pink"), (15, "yellow"), (45, "foliage"), (50, "teal")):
        cv.rect(jx, 15, jx + 3, 19, c("glass", 4))
        cv.hline(jx, jx + 3, 15, c("red", 4))
        cv.set(jx + 1, 17, c(jr, 5))
        cv.set(jx + 2, 18, c("white", 6))
    # Stacked colorful plastic prize cups in center-back
    for cx, cr in ((26, "yellow"), (30, "pink"), (34, "blue")):
        cv.rect(cx, 17, cx + 2, 19, c(cr, 4))
        cv.hline(cx, cx + 2, 17, c(cr, 5))

    # Steel/wood support pillars
    draw_wood_posts(cv, 4, 57, 12, 44)

    # Pop Yellow-and-Blue Festival Awning (y=2..13)
    draw_striped_canopy_34(
        cv, 2, 61, 2, stripe_w=5,
        ramp_a="yellow", ramp_b="blue",
        idx_a=(1, 2, 4, 5), idx_b=(1, 2, 3, 5),
        scallop=True,
    )

    # Dazzling row of 5 bright bare glowing bulbs along front beam
    for bx in (10, 21, 32, 43, 53):
        draw_glowing_bulb(cv, bx, 13)

    # 3/4 Sparkling Circulating Blue-Water Trough (y=22..36, 15px deep top plane!)
    cv.rect(4, 22, 59, 36, c("steel", 3))
    cv.frame(4, 22, 59, 36, c("navy", 0))
    cv.hline(5, 58, 23, c("steel", 6))  # gleaming stainless back rim
    cv.hline(5, 58, 35, c("steel", 6))  # gleaming stainless front rim
    cv.vline(5, 23, 35, c("steel", 5))
    cv.vline(58, 23, 35, c("steel", 5))

    # Left & right scoop/cup stations
    cv.rect(6, 24, 10, 34, c("blue", 3))
    cv.rect(53, 24, 57, 34, c("blue", 3))
    # Stacked white poi scoops & pastel cups on side trays
    cv.rect(7, 25, 9, 27, c("white", 6))
    cv.rect(7, 30, 9, 32, c("pink", 5))
    cv.rect(54, 25, 56, 27, c("yellow", 5))
    cv.rect(54, 30, 56, 32, c("white", 6))

    # Sparkling blue race-track water channel (x=11..52, y=24..34)
    cv.rect(11, 24, 52, 34, c("blue", 3))
    cv.hline(11, 52, 24, c("blue", 1))
    # Central circulating island divider inside trough (2px slim rail so superballs pack densely!)
    cv.rect(25, 28, 38, 29, c("blue", 5))
    cv.hline(25, 38, 30, c("blue", 1))
    cv.hline(26, 37, 28, c("coolwhite", 5))
    # Sparkling water jet foam on left side of divider
    cv.set(23, 29, c("white", 6))
    cv.set(24, 28, c("glass", 6))
    cv.set(24, 30, c("white", 6))

    # Overflowing dense stream of neon rubber superballs (pink, yellow, lime green, cyan, orange)
    # Mix of 2x2 bouncy balls and 1px mini glitter balls flowing all around the water loop!
    big_balls = [
        (13, 25, "pink"), (17, 26, "yellow"), (21, 25, "foliage"), (26, 25, "teal"),
        (31, 26, "pink"), (36, 25, "orange"), (41, 25, "yellow"), (46, 26, "foliage"),
        (49, 28, "pink"), (48, 31, "teal"), (43, 32, "yellow"), (38, 31, "pink"),
        (33, 32, "foliage"), (28, 31, "orange"), (23, 32, "teal"), (18, 31, "pink"),
        (13, 31, "yellow"), (15, 28, "teal"),
    ]
    for bx, by, br in big_balls:
        cv.set(bx, by, c("white", 6) if (bx + by) % 3 == 0 else c(br, 5))
        cv.set(bx + 1, by, c(br, 5))
        cv.set(bx, by + 1, c(br, 4))
        cv.set(bx + 1, by + 1, c(br, 3))

    mini_balls = [
        (16, 25, "teal"), (20, 27, "pink"), (25, 27, "yellow"), (30, 25, "foliage"),
        (35, 27, "teal"), (40, 27, "pink"), (45, 25, "orange"), (50, 26, "yellow"),
        (50, 32, "foliage"), (46, 30, "orange"), (41, 33, "teal"), (36, 33, "yellow"),
        (31, 33, "pink"), (26, 33, "foliage"), (21, 30, "yellow"), (16, 33, "orange"),
        (12, 29, "foliage"),
    ]
    for mx, my, mr in mini_balls:
        cv.set(mx, my, c(mr, 5))

    # Sparkling water specular twinkles
    for wx, wy in ((19, 29), (29, 27), (44, 28), (35, 31), (14, 33)):
        cv.set(wx, wy, c("white", 6))

    # Front Pop Blue & Neon-Stripe Vinyl Apron (y=37..44)
    cv.rect(4, 37, 59, 44, c("blue", 3))
    cv.hline(5, 58, 38, c("blue", 2))
    cv.hline(5, 58, 40, c("yellow", 5))
    cv.hline(5, 58, 41, c("pink", 4))
    # Decorative bouncing ball dots on skirt
    for dx, dr in ((11, "yellow"), (22, "teal"), (32, "pink"), (42, "foliage"), (52, "yellow")):
        cv.rect(dx, 42, dx + 1, 43, c(dr, 5))
    cv.frame(4, 37, 59, 44, c("navy", 0))

    cv.save("jp-j04-yatai-superball")


# ---------------------------------------------------------------------------
# 7. jp-j04-yatai-kuji (64x48, 4x3, Class A)
# Festive red-and-gold lucky-draw lottery booth with hanging numbered prize
# ribbons, spinning ticket box, and toy display board.
# ---------------------------------------------------------------------------
def gen_yatai_kuji() -> None:
    cv = Canvas(64, 48)
    draw_contact_shadow_box(cv, 4, 59, 45)

    # Interior dark crimson-wood backdrop (NO person!)
    cv.rect(5, 13, 58, 30, c("red", 0))

    # Left & Center: Large Toy Prize Display Board (royal-blue felt backing + gold frame so prizes pop!)
    cv.rect(7, 14, 35, 29, c("navy", 2))
    cv.frame(7, 14, 35, 29, c("yellow", 4))
    # Numbered 1st/2nd/3rd prize toys mounted on display board:
    # 1st Prize (gold-crowned red/white super robot box at x=9..15, y=16..22)
    cv.rect(9, 16, 15, 22, c("white", 5))
    cv.hline(9, 15, 16, c("yellow", 5))
    cv.rect(10, 18, 14, 21, c("red", 4))
    cv.set(12, 19, c("yellow", 5))
    # Pink plush prize & white number tag below robot
    cv.rect(9, 24, 14, 27, c("pink", 4))
    cv.hline(9, 14, 24, c("pink", 5))
    cv.set(11, 25, c("white", 6))
    # 2nd Prize (glittering card packs & golden sword x=17..24)
    cv.rect(18, 16, 22, 19, c("yellow", 4))
    cv.set(20, 17, c("white", 6))
    cv.vline(19, 21, 27, c("steel", 6))
    cv.hline(18, 20, 25, c("yellow", 5))
    cv.vline(19, 26, 27, c("red", 4))
    # 3rd Prize (pastel green & blue mini toys x=25..33)
    cv.rect(25, 16, 29, 20, c("teal", 4))
    cv.set(27, 18, c("yellow", 5))
    cv.rect(31, 16, 33, 20, c("orange", 4))
    cv.rect(25, 22, 28, 27, c("red", 4))
    cv.set(26, 24, c("white", 6))
    cv.rect(30, 22, 33, 27, c("blue", 4))
    cv.set(31, 24, c("yellow", 5))

    # Center-Right: Cascading Bundle of Numbered Pull-String Prize Ribbons (x=37..47, y=14..29)
    # Top knot ring
    cv.rect(40, 14, 44, 15, c("yellow", 5))
    ribbon_specs = [
        (37, "red"), (39, "yellow"), (41, "blue"), (43, "pink"), (45, "green"), (47, "orange"),
    ]
    for rx, rr in ribbon_specs:
        cv.vline(rx, 16, 27, c(rr, 4))
        cv.set(rx, 16, c(rr, 5))
        # Numbered white paper tag tied at bottom of each ribbon!
        cv.rect(rx, 27, rx, 28, c("white", 6))

    # Cedar side posts
    draw_wood_posts(cv, 4, 57, 12, 30)

    # Festive Red-and-Gold Lucky-Draw Canopy (y=2..13)
    draw_striped_canopy_34(
        cv, 2, 61, 2, stripe_w=6,
        ramp_a="red", ramp_b="yellow",
        idx_a=(0, 2, 3, 4), idx_b=(0, 2, 4, 5),
        scallop=True,
    )
    draw_chochin(cv, 8, 13, "red")
    draw_chochin(cv, 55, 13, "yellow")
    draw_glowing_bulb(cv, 21, 13)
    draw_glowing_bulb(cv, 42, 13)

    # Deep 3/4 Red-and-Gold Draped Counter (y=30..36 — 7px deep top plane!)
    cv.rect(4, 30, 59, 36, c("red", 3))
    cv.hline(4, 59, 30, c("red", 0))
    cv.hline(5, 58, 31, c("red", 4))
    cv.hline(5, 58, 35, c("yellow", 5))  # gleaming gold front trim!
    cv.hline(4, 59, 36, c("yellow", 2))
    cv.vline(4, 30, 36, c("darkwood", 0))
    cv.vline(59, 30, 36, c("darkwood", 0))

    # Right Counter: Octagonal Garapon Spinning Lottery Drum (x=47..55, y=24..34)
    # Stand legs
    cv.vline(48, 30, 34, c("wood", 1))
    cv.vline(54, 30, 34, c("wood", 1))
    cv.hline(47, 55, 34, c("wood", 3))
    # Octagonal brass-and-red spinning drum
    garapon_k = {
        "y": c("yellow", 2),
        "Y": c("yellow", 4),
        "G": c("yellow", 5),
        "r": c("red", 3),
        "R": c("red", 4),
        "w": c("white", 6),
    }
    cv.stamp(48, 24, [
        ".yGGGy.",
        "yGRRRGy",
        "GRwwwRG",
        "GRwYwRG",
        "yGRRRGy",
        ".yYYYy.",
    ], garapon_k)
    # Crank handle on right + white ball tray
    cv.hline(55, 56, 27, c("steel", 5))
    cv.set(56, 28, c("wood", 4))
    cv.rect(44, 32, 46, 34, c("white", 5))
    cv.set(45, 33, c("yellow", 5))  # winning gold ball in tray!

    # Center Counter: Crimson-and-Gold Kuji Ticket Draw Box + Folded Ticket Packs + Brass Prize Bell
    cv.rect(27, 27, 34, 33, c("red", 2))
    cv.hline(27, 34, 27, c("yellow", 5))
    cv.hline(27, 34, 28, c("red", 4))
    cv.rect(29, 28, 32, 28, c("kuro", 0))  # hand/ticket draw slot on 3/4 top!
    cv.rect(29, 30, 32, 32, c("white", 6))  # "くじ" label front
    cv.set(30, 31, c("red", 3))
    cv.set(31, 31, c("red", 3))

    # Golden handbell (for 1st prize!) & fanned ticket sheets on left counter
    cv.set(21, 30, c("wood", 3))
    cv.rect(20, 31, 22, 33, c("yellow", 5))
    cv.hline(19, 23, 33, c("yellow", 4))
    cv.rect(10, 32, 15, 34, c("white", 6))
    cv.hline(10, 15, 32, c("blue", 4))
    cv.hline(11, 14, 33, c("pink", 4))

    # Crimson & Gold Trim Festival Skirt (y=37..44)
    cv.rect(4, 37, 59, 44, c("red", 2))
    for x in range(6, 58, 6):
        cv.vline(x, 38, 43, c("yellow", 4))
        cv.vline(x + 1, 38, 43, c("red", 3))
    cv.hline(5, 58, 42, c("yellow", 5))
    cv.frame(4, 37, 59, 44, c("darkwood", 0))

    cv.save("jp-j04-yatai-kuji")


# ---------------------------------------------------------------------------
# 8. jp-j04-yatai-katanuki (48x48, 3x3, Class A)
# Retro Showa katanuki sugar-carving wooden booth with tiny pink/cream candy
# plaques, sewing pins, and a row of small wooden stools.
# ---------------------------------------------------------------------------
def gen_yatai_katanuki() -> None:
    cv = Canvas(48, 48)
    # Main booth contact shadow (behind stools)
    draw_contact_shadow_box(cv, 3, 44, 39)

    # Nostalgic Showa wooden interior (x=5..42, y=12..22) — NO person!
    cv.rect(5, 12, 42, 22, c("darkwood", 1))
    # Back wooden shelf with tin candy canister, prize coin chart plaque, and saucer stack
    cv.hline(6, 41, 19, c("wood", 3))
    # Prize chart plaque on left back wall (100 / 500 yen chart)
    cv.rect(8, 14, 16, 18, c("cream", 5))
    cv.frame(8, 14, 16, 18, c("wood", 2))
    cv.hline(10, 14, 15, c("red", 3))
    cv.set(10, 17, c("yellow", 4))
    cv.set(13, 17, c("yellow", 5))
    # Retro square tin canister of katanuki sheets in center-back
    cv.rect(21, 14, 26, 18, c("steel", 4))
    cv.hline(21, 26, 14, c("steel", 6))
    cv.rect(22, 16, 25, 17, c("red", 3))
    # Stack of small crumb bowls & toothpick jar on right
    cv.rect(31, 16, 34, 18, c("pink", 4))
    cv.rect(36, 15, 38, 18, c("straw", 5))

    # Weathered cedar posts (x=3..5, x=42..44)
    draw_wood_posts(cv, 3, 42, 11, 38)

    # Retro Showa Canvas & Terracotta Striped Low Canopy (x=2..45, y=2..13)
    draw_striped_canopy_34(
        cv, 2, 45, 2, stripe_w=5,
        ramp_a="straw", ramp_b="brick",
        idx_a=(0, 2, 3, 4), idx_b=(0, 2, 4, 5),
        scallop=False,
    )
    # Short vintage indigo noren flaps across y=11..13
    cv.rect(4, 11, 43, 13, c("navy", 2))
    for split_x in (14, 24, 33):
        cv.vline(split_x, 12, 13, c("darkwood", 1))
    for mx in (9, 19, 28, 38):
        cv.hline(mx - 1, mx + 1, 12, c("cream", 6))

    # Two warm amber Showa tungsten bulbs
    draw_glowing_bulb(cv, 15, 14)
    draw_glowing_bulb(cv, 32, 14)

    # Low Showa Wooden Work Table with Classic Green Felt Mat (y=22..33, 12px deep 3/4 top!)
    cv.rect(3, 22, 44, 33, c("cedar", 4))
    cv.frame(3, 22, 44, 33, c("darkwood", 0))
    cv.hline(4, 43, 23, c("cedar", 5))  # top wood frame
    cv.hline(4, 43, 32, c("cedar", 6))  # front edge highlight
    # Retro green baize carving mat inset (x=6..41, y=24..31)
    cv.rect(6, 24, 41, 31, c("midori", 3))
    cv.hline(6, 41, 24, c("midori", 1))
    cv.vline(6, 24, 31, c("midori", 2))

    # Tiny pink & cream rectangular katanuki sugar candy plaques + glinting sewing pins!
    plaques = [
        (8, 26, "pink"),
        (15, 27, "cream"),
        (22, 25, "pink"),
        (28, 27, "cream"),
        (35, 26, "pink"),
    ]
    for px, py, pr in plaques:
        cv.rect(px, py, px + 3, py + 2, c(pr, 5))
        # Stamped shape dot in center of sugar plaque (umbrella/star/cherry)
        cv.set(px + 1, py + 1, c("red", 3) if pr == "pink" else c("orange", 3))
        cv.set(px + 2, py + 1, c(pr, 4))
        # Glinting silver sewing pin / needle beside each plaque!
        cv.set(px + 4, py + 2, c("coolwhite", 5))
        cv.set(px + 4, py + 1, c("steel", 4))

    # Tiny white plastic saucers for broken sugar crumbs on the green mat
    for sx in (12, 25, 39):
        cv.rect(sx, 29, sx + 1, 30, c("white", 6))

    # Front Wooden Booth Base Skirt (y=34..38)
    cv.rect(3, 34, 44, 38, c("wood", 3))
    for px in range(7, 42, 6):
        cv.vline(px, 35, 37, c("wood", 1))
    cv.frame(3, 34, 44, 38, c("darkwood", 0))

    # Row of 3 Small Retro Wooden Stools in front (y=37..45) — crisp 4px 3/4 seat top + legs!
    for sx in (6, 20, 34):
        # Contact shadow under each stool
        cv.hline(sx + 1, sx + 8, 45, c("kuro", 0))
        cv.hline(sx + 2, sx + 8, 46, c("asphalt", 0))
        # Four wooden stool legs (back legs darker, front legs brighter 3/4 depth)
        cv.vline(sx + 1, 41, 45, c("darkwood", 0))
        cv.vline(sx + 2, 41, 45, c("wood", 4))
        cv.vline(sx + 5, 41, 45, c("wood", 4))
        cv.vline(sx + 6, 41, 45, c("darkwood", 0))
        cv.hline(sx + 2, sx + 5, 43, c("wood", 2))  # cross stretcher bar
        # 4px deep 3/4 wooden/cushion stool top (y=37..40) + 1px front rim (y=41)
        cv.rect(sx, 37, sx + 7, 40, c("cedar", 5))
        cv.frame(sx, 37, sx + 7, 41, c("darkwood", 0))
        cv.hline(sx + 1, sx + 6, 38, c("cedar", 5))
        cv.hline(sx + 1, sx + 6, 39, c("cedar", 6))  # front bevel highlight
        cv.hline(sx + 1, sx + 6, 40, c("wood", 3))   # front seat thickness

    cv.save("jp-j04-yatai-katanuki")


# ---------------------------------------------------------------------------
# 9. jp-j04-yatai-closed-day (64x48, 4x3, Class A)
# Daytime festival stall frame with folded blue vinyl tarp, dark unlit bulb
# string, stacked folded crates, and closed wooden shutter panels.
# ---------------------------------------------------------------------------
def gen_yatai_closed_day() -> None:
    cv = Canvas(64, 48)
    draw_contact_shadow_box(cv, 4, 59, 45)

    # Closed Wooden Shutter Panels filling the stall body (x=5..58, y=13..31)
    cv.rect(5, 13, 58, 31, c("cedar", 3))
    # Top eave shadow under folded tarp
    cv.hline(5, 58, 13, c("wood", 1))
    cv.hline(5, 58, 14, c("wood", 2))
    # Vertical shutter board seams & wood grain variation
    for bx in range(5, 59):
        mod = (bx - 5) % 6
        if mod == 0:
            cv.vline(bx, 14, 31, c("wood", 1))
        elif mod == 1:
            cv.vline(bx, 15, 30, c("cedar", 4))
        elif mod == 4:
            cv.vline(bx, 16, 29, c("cedar", 2))

    # Horizontal locking timber bar & steel latch brackets across closed shutters (y=21..23)
    cv.rect(5, 21, 58, 23, c("wood", 4))
    cv.hline(5, 58, 21, c("cedar", 5))
    cv.hline(5, 58, 23, c("darkwood", 0))
    for lx in (11, 31, 51):
        cv.rect(lx, 20, lx + 2, 24, c("steel", 3))
        cv.set(lx + 1, 21, c("steel", 5))
    # Small paper "準備中" / closed notice slip taped on center shutter
    cv.rect(26, 16, 30, 19, c("white", 5))
    cv.set(27, 17, c("kuro", 2))
    cv.set(29, 17, c("red", 3))

    # Cedar corner pillars
    draw_wood_posts(cv, 4, 57, 11, 44)

    # Daytime Roof: Exposed Cedar Rafter Ends + Folded & Roped Blue Polyethylene Tarp (y=2..11)
    # Underlying timber roof frame visible at left & right ends
    cv.rect(2, 3, 61, 10, c("wood", 3))
    cv.frame(2, 3, 61, 10, c("darkwood", 0))
    for rx in range(4, 60, 6):
        cv.vline(rx, 4, 9, c("cedar", 4))

    # Folded, bundled blue vinyl tarp strapped across x=6..57, y=2..11 (3/4 rectangular top plane)
    cv.rect(6, 2, 57, 11, c("blue", 3))
    cv.frame(6, 2, 57, 11, c("navy", 0))
    # Layered tarp fold ridges in 3/4 view (no night glow, crisp daytime sun from top-left)
    cv.hline(7, 56, 3, c("blue", 5))
    cv.hline(7, 56, 4, c("blue", 4))
    cv.hline(7, 56, 5, c("blue", 2))
    cv.hline(7, 56, 6, c("blue", 4))
    cv.hline(7, 56, 7, c("blue", 5))
    cv.hline(7, 56, 8, c("blue", 3))
    cv.hline(7, 56, 9, c("blue", 4))
    cv.hline(7, 56, 10, c("blue", 2))
    # Tan Manila Rope Straps cinching the folded blue tarp bundle
    for tx in (14, 26, 38, 50):
        cv.vline(tx, 2, 11, c("straw", 4))
        cv.set(tx, 3, c("straw", 5))
        cv.set(tx + 1, 11, c("wood", 1))

    # Dark Unlit Bulb String hanging across y=12..15 (cool grey glass, zero yellow glow!)
    for x in range(7, 57):
        sag = 1 if (12 <= x <= 24 or 38 <= x <= 51) else 0
        cv.set(x, 12 + sag, c("kuro", 1))
    for bx in (13, 23, 32, 41, 50):
        by = 13 if bx == 32 else 14
        cv.set(bx, by - 1, c("steel", 2))
        cv.set(bx, by, c("coolwhite", 3))
        cv.set(bx, by + 1, c("glass", 4))

    # Folded Wooden Counter Ledge (y=31..35 — 5px 3/4 shelf) & Lower Base Frame (y=36..44)
    cv.rect(4, 31, 59, 35, c("cedar", 4))
    cv.hline(4, 59, 31, c("darkwood", 0))
    cv.hline(5, 58, 32, c("cedar", 5))
    cv.hline(5, 58, 34, c("cedar", 6))
    cv.hline(4, 59, 35, c("darkwood", 0))
    # Plywood lower skirt behind crates
    cv.rect(6, 36, 57, 44, c("wood", 2))
    cv.hline(6, 57, 44, c("darkwood", 0))

    # Stacked Folded Plastic Logistics Crates in front/on ledge (crisp 3/4 top rims!)
    def draw_crate_stack(ox: int, oy: int, ramp: str, layers: int) -> None:
        # 3/4 top plane of top folded crate (4px deep!)
        cv.rect(ox, oy, ox + 10, oy + 3, c(ramp, 4))
        cv.frame(ox, oy, ox + 10, oy + 3, c("navy", 0) if ramp == "blue" else c("wood", 0))
        cv.hline(ox + 1, ox + 9, oy + 1, c(ramp, 2))  # recessed folded crate interior
        cv.hline(ox + 1, ox + 9, oy + 3, c(ramp, 5))  # front top lip highlight
        # Stacked vertical folded crate layers below
        for i in range(layers):
            ly = oy + 4 + i * 2
            cv.hline(ox, ox + 10, ly, c(ramp, 3))
            cv.hline(ox, ox + 10, ly + 1, c(ramp, 1))
            cv.set(ox + 4, ly, c("kuro", 1))
            cv.set(ox + 6, ly, c("kuro", 1))

    draw_crate_stack(8, 34, "blue", 4)
    draw_crate_stack(21, 36, "yellow", 3)
    draw_crate_stack(34, 34, "blue", 4)

    # Rolled-up red-and-white kohaku tarp bundle tied on the right base (x=46..56, y=38..44)
    cv.rect(46, 38, 56, 43, c("white", 5))
    cv.frame(46, 38, 56, 43, c("darkwood", 0))
    for rx in (48, 52, 55):
        cv.vline(rx, 39, 42, c("red", 3))
    cv.hline(47, 55, 39, c("white", 6))
    cv.vline(50, 38, 43, c("straw", 4))

    cv.save("jp-j04-yatai-closed-day")


# ---------------------------------------------------------------------------
# 10. jp-j04-yatai-empty-frame (64x48, 4x3, Class C)
# Atmospheric post-festival bare wooden yatai stall skeleton frame with unlit
# dangling cord of bare bulbs and swept cardboard scraps underneath.
# Form-Class C: Open timber frame with transparent interior gaps (alpha=0),
# 3/4 front/back post depth offset, and crisp ground contact shadows!
# ---------------------------------------------------------------------------
def gen_yatai_empty_frame() -> None:
    cv = Canvas(64, 48)

    # 1) Ground Contact Shadows & Swept Post-Festival Scraps FIRST (underneath frame!)
    # Shadow lines for back posts (y=39), front posts (y=45), and diagonal shadow rails
    cv.hline(8, 57, 39, c("asphalt", 0))
    cv.hline(5, 60, 45, c("kuro", 0))
    cv.hline(6, 10, 46, c("asphalt", 0))
    cv.hline(56, 60, 46, c("asphalt", 0))

    # Swept flattened brown corrugated cardboard scraps underneath (x=14..28, y=38..44)
    cv.rect(15, 40, 27, 44, c("kuro", 0))       # cardboard contact shadow
    cv.rect(14, 39, 26, 43, c("cedar", 4))      # bottom cardboard flap
    cv.frame(14, 39, 26, 43, c("wood", 1))
    cv.hline(15, 25, 40, c("cedar", 5))
    cv.vline(20, 39, 43, c("wood", 2))          # box fold crease
    cv.hline(16, 19, 41, c("straw", 4))         # packing tape strip
    # Second overlapping angled cardboard piece (x=23..32, y=41..45)
    cv.rect(24, 42, 33, 45, c("kuro", 0))
    cv.rect(23, 41, 32, 44, c("straw", 3))
    cv.frame(23, 41, 32, 44, c("wood", 1))
    cv.hline(24, 31, 42, c("straw", 4))

    # Tiny swept festival remnants on right ground (torn red/white paper scrap & broken poi ring)
    cv.rect(41, 41, 44, 43, c("white", 5))
    cv.set(42, 42, c("red", 4))
    cv.set(43, 42, c("red", 3))
    cv.set(44, 43, c("kuro", 0))
    # Discarded pink poi plastic ring
    cv.hline(47, 48, 42, c("pink", 4))
    cv.hline(47, 48, 43, c("kuro", 0))

    # 2) Back Plane of Bare Wooden Skeleton (darker shaded wood, terminating higher at y=38!)
    # Back corner vertical posts (x=8..9 and x=54..55, y=4..38)
    for px in (8, 54):
        cv.vline(px, 4, 38, c("darkwood", 0))
        cv.vline(px + 1, 4, 38, c("wood", 2))
        cv.vline(px + 2, 4, 38, c("wood", 1))
        # Concrete/sandbag base block on back post foot
        cv.rect(px - 1, 36, px + 3, 38, c("stone", 2))
        cv.hline(px - 1, px + 3, 36, c("stone", 4))

    # Back upper horizontal ridge/plate beam (y=3..5) & back counter rail (y=25..27)
    cv.rect(7, 3, 56, 5, c("wood", 2))
    cv.hline(7, 56, 3, c("darkwood", 0))
    cv.hline(8, 55, 4, c("wood", 3))
    cv.hline(7, 56, 5, c("darkwood", 0))

    cv.rect(9, 25, 55, 27, c("wood", 2))
    cv.hline(9, 55, 25, c("wood", 3))
    cv.hline(9, 55, 27, c("darkwood", 0))

    # Diagonal corner wind-braces on back frame (leaving large open alpha=0 windows!)
    for i in range(6):
        cv.set(11 + i, 6 + i, c("wood", 2))
        cv.set(11 + i, 7 + i, c("darkwood", 0))
        cv.set(52 - i, 6 + i, c("wood", 2))
        cv.set(52 - i, 7 + i, c("darkwood", 0))

    # 3) 3/4 Depth Connector Timbers (connecting back plane forward to front plane)
    # Left & right side roof end rafters (from x=8,y=4 down-left to x=4,y=10; x=55,y=4 to x=58,y=10)
    for step in range(7):
        y = 4 + step
        lx = 8 - (step * 4) // 6
        rx = 55 + (step * 3) // 6
        cv.hline(lx, lx + 2, y, c("cedar", 4))
        cv.set(lx, y, c("darkwood", 0))
        cv.hline(rx, rx + 2, y, c("cedar", 3))
        cv.set(rx + 2, y, c("darkwood", 0))

    # Open Roof Rafter Grid across top (y=4..10): 5 spaced rafters + 1 mid purlin (gaps stay alpha=0!)
    # Mid horizontal purlin bar at y=7
    cv.hline(6, 57, 6, c("darkwood", 0))
    cv.hline(6, 57, 7, c("cedar", 4))
    cv.hline(6, 57, 8, c("wood", 1))
    # Spaced 3/4 roof rafters running back-to-front
    for rx in (18, 27, 36, 45):
        cv.vline(rx, 4, 10, c("darkwood", 0))
        cv.vline(rx + 1, 4, 10, c("cedar", 5))
        cv.vline(rx + 2, 4, 10, c("wood", 2))

    # Mid-height side depth bars connecting back counter rail (y=26) to front counter rail (y=30)
    for step in range(5):
        y = 26 + step
        lx = 8 - step
        rx = 55 + (step * 3) // 4
        cv.hline(lx, lx + 2, y, c("wood", 3))
        cv.hline(rx, rx + 2, y, c("wood", 3))

    # Two loose removable counter planks still resting on left side of skeleton (x=12..25, y=26..30)
    # Right side (x=26..53) stays completely open skeleton showing alpha=0 through the frame!
    cv.rect(12, 26, 24, 30, c("cedar", 4))
    cv.frame(12, 26, 24, 30, c("darkwood", 0))
    cv.hline(13, 23, 27, c("cedar", 5))
    cv.vline(18, 26, 30, c("wood", 1))  # seam between the 2 loose boards

    # 4) Front Plane of Bare Wooden Skeleton (brighter cedar, extending lower to y=44!)
    # Front vertical corner posts (x=4..6 and x=57..59, y=10..44)
    for px in (4, 57):
        cv.vline(px, 10, 44, c("darkwood", 0))
        cv.vline(px + 1, 10, 44, c("cedar", 5))
        cv.vline(px + 2, 10, 44, c("wood", 3))
        cv.set(px + 3 if px == 4 else px - 1, 44, c("darkwood", 0))
        # Blue sandbag / steel weight block strapped to front post foot (y=41..44)
        cv.rect(px - 1, 41, px + 3, 44, c("blue", 2))
        cv.hline(px - 1, px + 3, 41, c("blue", 4))
        cv.frame(px - 1, 41, px + 3, 44, c("navy", 0))

    # Front horizontal eave beam (y=9..11) — crisp top highlight + underside shadow
    cv.rect(3, 9, 60, 11, c("cedar", 4))
    cv.hline(3, 60, 9, c("darkwood", 0))
    cv.hline(4, 59, 10, c("cedar", 6))
    cv.hline(3, 60, 11, c("wood", 1))

    # Front horizontal counter skeleton rail (y=30..32) — open underneath!
    cv.rect(4, 30, 59, 32, c("cedar", 4))
    cv.hline(4, 59, 30, c("darkwood", 0))
    cv.hline(5, 58, 31, c("cedar", 5))
    cv.hline(4, 59, 32, c("darkwood", 0))
    # Single center slender front support leg (x=31..32, y=32..44)
    cv.vline(31, 32, 44, c("darkwood", 0))
    cv.vline(32, 32, 44, c("cedar", 4))
    cv.vline(33, 32, 44, c("wood", 2))
    cv.hline(32, 35, 45, c("kuro", 0))

    # 5) Unlit Dangling Cord of Bare Bulbs sagging loosely from front eave beam (y=11..19)
    cord_pts = [
        (7, 12), (8, 12), (9, 13), (10, 13), (11, 14), (12, 14), (13, 15), (14, 15),
        (15, 15), (16, 15), (17, 15), (18, 14), (19, 14), (20, 13), (21, 13), (22, 12),
        (23, 12), (24, 13), (25, 13), (26, 14), (27, 15), (28, 15), (29, 16), (30, 16),
        (31, 16), (32, 16), (33, 16), (34, 15), (35, 15), (36, 14), (37, 13), (38, 13),
        (39, 12), (40, 12), (41, 13), (42, 14), (43, 14), (44, 15), (45, 15), (46, 15),
        (47, 14), (48, 14), (49, 13), (50, 12), (51, 12), (52, 13), (53, 14), (54, 16),
        (55, 18), (55, 19), (55, 20),  # loose unplugged cord tail dangling on right!
    ]
    for cx, cy in cord_pts:
        cv.set(cx, cy, c("kuro", 1))
    cv.rect(54, 20, 55, 21, c("steel", 3))  # dangling unplugged 2-prong plug

    # Dark unlit bare glass bulbs along sagging cord
    for bx, by in ((15, 16), (31, 17), (45, 16)):
        cv.set(bx, by, c("steel", 3))
        cv.set(bx, by + 1, c("coolwhite", 3))
        cv.set(bx + 1, by + 1, c("glass", 3))
        cv.set(bx, by + 2, c("glass", 5))

    cv.save("jp-j04-yatai-empty-frame")


# ---------------------------------------------------------------------------
# 4x Nearest-Neighbor QA Contact Sheet Builder (with labels & 1x corner thumbnails)
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    cols = 5
    rows = 2
    scale = 4
    cell_w = 316
    cell_h = 286
    pad = 16
    header_h = 44
    stage_box_h = 210

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Batch j04_b02 - Matsuri Game Yatai Stalls 10x 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (stage_box_h - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (58, 78, 56, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (50, 68, 49, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 114, 78, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 114, 78, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail cleanly aligned in footer right
        tx = x0 + cell_w - sprite.width - 14
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 30),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_yatai_kingyo()
    gen_yatai_yoyo()
    gen_yatai_shateki()
    gen_yatai_omen()
    gen_yatai_wanage()
    gen_yatai_superball()
    gen_yatai_kuji()
    gen_yatai_katanuki()
    gen_yatai_closed_day()
    gen_yatai_empty_frame()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
