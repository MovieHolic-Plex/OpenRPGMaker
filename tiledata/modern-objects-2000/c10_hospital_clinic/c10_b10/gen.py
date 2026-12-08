#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c10_b10
(병원 편의·소품·재활·구급 잡화 10종)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def set_under(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int], under: bool = False) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.01)
                dy = (y - cy) / max(ry, 0.01)
                if dx * dx + dy * dy <= 1.0:
                    if under:
                        self.set_under(x, y, c)
                    else:
                        self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, out_path: Path) -> Image.Image:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}) in {out_path.name}: {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}) in {out_path.name}: {(r,g,b)}"
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y}) in {out_path.name}"
        self.img.save(out_path)
        return self.img


# ---------------------------------------------------------------------------
# 1. mo2k-c10-crutches-walker (32x32, Class C)
# Neat aluminum hospital mobility-aid grouping: folding 4-leg walker,
# pair of underarm crutches, and quad cane
# ---------------------------------------------------------------------------
def gen_crutches_walker() -> Image.Image:
    c = Canvas(32, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    pv = R["pavement"]
    cr = R["cream"]
    cd = R["cedar"]
    yl = R["yellow"]
    bl = R["blue"]
    ch = R["cha"]

    # Soft opaque ground contact shadows (offset down-right)
    c.ellipse(7.5, 28.5, 6.8, 2.1, pv[1], under=True)
    c.ellipse(18.5, 28.5, 5.2, 1.9, pv[1], under=True)
    c.ellipse(27.5, 28.5, 3.6, 1.8, pv[1], under=True)
    c.hline(3, 29, 29, pv[0])

    # --- A. Left: Folding 4-leg Aluminum Walker (x=1..12, y=8..29) ---
    # Rear legs (darker, shifted up by 3px for 3/4 depth)
    c.vline(3, 10, 25, st[2])
    c.vline(4, 10, 25, st[3])
    c.vline(10, 10, 25, st[2])
    c.vline(11, 10, 25, st[3])
    c.rect(3, 25, 4, 26, kr[1])
    c.rect(10, 25, 11, 26, kr[1])
    # Rear crossbars
    c.hline(4, 10, 11, st[3])
    c.hline(4, 10, 18, st[2])

    # Side U-bars + dark ergonomic rubber handgrips (3/4 depth)
    c.rect(1, 8, 4, 9, kr[2])
    c.hline(1, 3, 8, kr[3])
    c.rect(9, 8, 12, 9, kr[2])
    c.hline(9, 11, 8, kr[3])
    c.hline(2, 4, 16, st[3])
    c.hline(10, 12, 16, st[3])

    # Front legs (brighter brushed aluminum, extending lower to y=29)
    for lx in (1, 11):
        c.vline(lx, 10, 28, st[1])
        c.vline(lx + 1, 10, 28, cw[4])
        c.set(lx + 1, 11, cw[5])
        c.set(lx + 1, 17, cw[5])

    # Front H-frame crossbars + blue folding release latch
    c.hline(2, 11, 13, cw[5])
    c.hline(2, 11, 14, st[4])
    c.set(6, 13, bl[3])
    c.set(7, 13, bl[4])
    c.hline(2, 11, 20, st[5])
    c.hline(2, 11, 21, st[3])

    # Iconic yellow tennis-ball glides on front walker legs
    for gx in (1, 11):
        c.rect(gx, 27, gx + 1, 29, yl[3])
        c.set(gx, 27, yl[5])
        c.set(gx + 1, 29, yl[1])

    # --- B. Center: Pair of Underarm Crutches with Clear 1px Separation (x=14..22, y=3..29) ---
    # Weighted hospital floor holder base (x=14..23, y=26..28)
    c.rect(14, 26, 23, 28, st[2])
    c.hline(15, 22, 26, st[4])
    c.box_outline(14, 26, 23, 28, st[1])

    # Crutch 1 (x=14..17, dy=0) & Crutch 2 (x=19..22, dy=1) — 1px gap at x=18!
    for idx, (cx, dy) in enumerate([(14, 0), (19, 1)]):
        # Cushioned beige foam underarm pad
        c.rect(cx, 3 + dy, cx + 3, 4 + dy, cr[4])
        c.hline(cx, cx + 2, 3 + dy, cr[6])
        c.set(cx + 3, 4 + dy, cd[3])
        # Split side aluminum tubes
        c.vline(cx, 5 + dy, 18 + dy, cw[4] if idx == 0 else st[4])
        c.vline(cx + 3, 5 + dy, 18 + dy, st[2])
        c.set(cx, 7 + dy, cw[5])
        # Padded foam handgrip in center
        c.hline(cx + 1, cx + 2, 12 + dy, kr[3])
        c.hline(cx + 1, cx + 2, 13 + dy, kr[1])
        # Converging Y-collar
        c.rect(cx + 1, 18 + dy, cx + 2, 19 + dy, st[3])
        # Adjustable lower tube
        c.vline(cx + 1, 20 + dy, 27, cw[4])
        c.vline(cx + 2, 20 + dy, 27, st[2])
        c.set(cx + 1, 22 + dy, st[1])
        # Rubber crutch tip
        c.rect(cx + 1, 27, cx + 2, 29, cd[2] if idx == 0 else kr[1])

    # --- C. Right: Ergonomic Bronze/Chrome Quad Cane (x=25..30, y=10..29) ---
    c.hline(25, 29, 10, kr[2])
    c.hline(26, 29, 11, kr[1])
    c.set(25, 11, kr[2])
    c.set(26, 10, kr[4])
    # Anodized bronze upper shaft + chrome lower extension
    c.vline(27, 12, 19, ch[5])
    c.vline(28, 12, 19, ch[2])
    c.set(27, 14, ch[6])
    c.hline(27, 28, 20, st[5])
    c.vline(27, 21, 25, cw[4])
    c.vline(28, 21, 25, st[2])

    # 4-pronged quad base plate (2 rear feet higher, 2 front feet lower)
    c.rect(25, 25, 29, 26, st[3])
    c.hline(26, 28, 25, cw[5])
    c.set(25, 26, kr[1])
    c.set(29, 26, kr[1])
    c.rect(25, 27, 26, 29, st[4])
    c.hline(25, 26, 29, kr[1])
    c.rect(29, 27, 30, 29, st[3])
    c.hline(29, 30, 29, kr[1])

    return c.save(PIECES_DIR / "mo2k-c10-crutches-walker.png")


# ---------------------------------------------------------------------------
# 2. mo2k-c10-firstaid-kit-lg (32x16, Class A)
# Open white red-cross first-aid box surrounded by gauze bandages,
# antiseptic bottle, thermometer, and stethoscope
# ---------------------------------------------------------------------------
def gen_firstaid_kit_lg() -> Image.Image:
    c = Canvas(32, 16)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    rd = R["red"]
    kr = R["kuro"]
    pv = R["pavement"]
    gl = R["glass"]
    ch = R["cha"]
    bl = R["blue"]
    tl = R["teal"]
    cr = R["cream"]

    # Ground contact shadow
    c.rect(1, 14, 30, 15, pv[0])
    c.set(31, 14, pv[1])

    # --- Far-Left Foreground Prop: Upright Gauze Roll & Band-Aid Strip (x=1..3, y=9..13) ---
    c.hline(1, 2, 9, wh[6])
    c.rect(1, 10, 3, 13, wh[4])
    c.vline(1, 10, 13, wh[6])
    c.hline(1, 3, 11, cr[4])         # tan elastic bandage wrap band
    c.vline(3, 10, 13, cw[1])

    # --- Center-Left: Open Class A White Red-Cross First-Aid Box (x=4..18, y=1..14) ---
    # Hinged inner lid lip at rear (y=1..2)
    c.rect(5, 1, 17, 2, cw[2])
    c.hline(5, 17, 1, wh[5])
    # Strictly vertical left (x=4) & right (x=18) outer walls
    c.vline(4, 2, 13, cw[0])
    c.vline(18, 2, 13, cw[0])

    # Class A 5px-deep rectangular 3/4 open top compartment tray (y=3..7)
    c.rect(5, 3, 17, 7, wh[5])
    c.hline(5, 17, 3, wh[6])
    # Divided interior tray (x=6..16, y=4..6)
    c.rect(6, 4, 16, 6, cw[1])
    c.vline(9, 4, 6, wh[5])
    c.vline(13, 4, 6, wh[5])
    # Colorful first-aid supplies visible inside open tray
    c.rect(6, 4, 8, 5, wh[6])        # cotton pads
    c.set(7, 6, tl[3])               # ointment tube
    c.set(10, 4, rd[3])              # red vial
    c.set(10, 5, rd[4])
    c.set(12, 4, bl[3])              # blue vial
    c.set(12, 5, wh[6])
    c.set(14, 4, st[5])              # silver forceps/scissors
    c.set(15, 5, cw[5])
    c.set(16, 6, rd[3])

    # Crisp 1px bright front rim (y=7) + 1px crimson accent trim band (y=8)
    c.hline(5, 17, 7, wh[6])
    c.hline(5, 17, 8, rd[3])
    c.set(7, 7, st[5])               # left silver latch
    c.set(15, 7, st[5])              # right silver latch

    # Vertical front face of white first-aid chest (y=9..13) + base line (y=14)
    c.rect(5, 9, 17, 13, wh[5])
    c.vline(5, 9, 13, wh[6])
    c.vline(17, 9, 13, cw[2])
    c.hline(5, 17, 13, cw[3])
    c.hline(4, 18, 14, cw[0])

    # Crisp symmetric Red Cross on front vertical face (centered at x=11, y=11)
    c.hline(10, 12, 11, rd[3])
    c.vline(11, 10, 12, rd[3])
    c.set(11, 10, rd[4])
    c.set(10, 11, rd[4])
    c.set(12, 11, rd[2])
    c.set(11, 12, rd[2])

    # --- Right Side: Stainless Medical Tray with Antiseptic, Gauze, Thermometer, Stethoscope ---
    # Rectangular 3/4 stainless tray (x=19..30, y=7..13)
    c.rect(19, 7, 30, 12, st[4])
    c.hline(19, 30, 7, cw[5])
    c.rect(20, 8, 29, 11, st[3])
    c.hline(19, 30, 12, cw[5])
    c.hline(19, 30, 13, st[1])
    c.vline(19, 7, 13, st[2])
    c.vline(30, 7, 13, st[1])

    # 1) Amber glass antiseptic bottle (x=20..23, y=1..9)
    c.rect(21, 1, 22, 2, wh[6])
    c.hline(21, 22, 3, ch[2])
    c.rect(20, 4, 23, 9, ch[3])
    c.vline(20, 4, 9, ch[5])
    c.vline(23, 4, 9, ch[1])
    c.rect(20, 6, 22, 7, wh[6])
    c.set(21, 6, rd[3])

    # 2) Upright sterile white gauze roll with ellipse top (x=24..27, y=4..9)
    c.hline(25, 26, 4, wh[6])
    c.hline(24, 27, 5, wh[5])
    c.set(25, 5, cw[2])
    c.rect(24, 6, 27, 9, wh[4])
    c.vline(24, 6, 9, wh[6])
    c.vline(27, 6, 9, cw[2])
    c.hline(24, 27, 8, tl[4])

    # 3) Digital thermometer on front of tray (x=19..24, y=11)
    c.hline(20, 24, 11, wh[6])
    c.set(19, 11, st[5])
    c.set(22, 11, gl[5])
    c.set(24, 11, tl[3])

    # 4) Coiled dark stethoscope & round silver chestpiece (x=25..30, y=5..12)
    c.set(29, 5, cw[5])
    c.set(30, 6, st[4])
    for sx, sy in [(29, 7), (30, 8), (30, 9), (30, 10), (29, 11), (28, 12)]:
        c.set(sx, sy, kr[1])
    c.rect(25, 10, 27, 12, st[4])
    c.set(25, 10, cw[5])
    c.set(26, 11, st[2])
    c.set(27, 12, st[1])

    return c.save(PIECES_DIR / "mo2k-c10-firstaid-kit-lg.png")


# ---------------------------------------------------------------------------
# 3. mo2k-c10-flower-getwell (32x32, Class C)
# Cheerful get-well hospital visitor gift grouping: woven fruit basket with
# apples/oranges beside a sunny flower bouquet
# ---------------------------------------------------------------------------
def gen_flower_getwell() -> Image.Image:
    c = Canvas(32, 32)
    cd = R["cedar"]
    wd = R["wood"]
    sw = R["straw"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    fl = R["foliage"]
    pk = R["pink"]
    kn = R["kinari"]
    wh = R["white"]
    gl = R["glass"]
    pv = R["pavement"]

    # Ground contact shadows
    c.ellipse(10.0, 28.5, 8.2, 2.3, pv[1], under=True)
    c.ellipse(23.5, 27.5, 6.2, 2.2, pv[1], under=True)
    c.hline(4, 28, 29, pv[0])

    # --- B. Back-Right: Sunny Get-Well Flower Bouquet in Glass Vase (x=17..30, y=3..28) ---
    # Clear glass cylinder vase filled with water & stems (x=20..27, y=19..28)
    c.ellipse(23.5, 27.0, 3.8, 1.5, gl[2])
    c.rect(20, 20, 27, 27, gl[4])
    c.vline(20, 20, 27, gl[2])
    c.vline(27, 20, 27, gl[1])
    c.vline(21, 20, 27, gl[6])       # bright glass highlight
    c.line(22, 20, 24, 26, fl[2])
    c.line(25, 20, 23, 26, fl[3])
    c.hline(21, 26, 23, gl[5])
    c.hline(21, 26, 27, gl[5])

    # Pastel craft paper bouquet wrap cone (x=18..29, y=11..20)
    for y in range(11, 21):
        half = 5 - (y - 11) // 3
        x0 = 23 - half
        x1 = 24 + half
        c.hline(x0, x1, y, kn[4])
        c.set(x0, y, kn[5])
        c.set(x1, y, kn[2])
    # Pink ribbon bow around bouquet waist (y=19..21)
    c.hline(20, 27, 19, pk[3])
    c.set(22, 19, pk[4])
    c.set(25, 19, pk[4])
    c.set(23, 20, pk[2])
    c.set(22, 21, pk[3])
    c.set(25, 21, pk[3])
    # White "Get Well" card tag hanging on right
    c.rect(27, 17, 29, 19, wh[6])
    c.set(28, 18, pk[3])

    # Organic foliage clusters (x=17..30, y=3..15)
    c.ellipse(23.5, 10.2, 6.4, 5.2, fl[2])
    for lx, ly, col in [(17, 9, fl[3]), (18, 6, fl[4]), (29, 7, fl[3]), (29, 11, fl[4]), (20, 4, fl[4]), (27, 4, fl[3])]:
        c.rect(lx, ly, lx + 1, ly + 1, col)
    c.set(19, 13, fl[5])
    c.set(28, 13, fl[4])

    # Rounded sunny sunflower 1 (x=20..24, y=6..10)
    c.ellipse(22.0, 8.0, 2.4, 2.2, yl[4])
    c.set(21, 6, yl[5])
    c.set(22, 6, yl[5])
    c.set(20, 8, yl[5])
    c.set(22, 8, wd[2])
    c.set(21, 8, og[3])

    # Rounded rosette yellow blossom 2 (top-right x=25..28, y=3..7 — rounded petals, not a square!)
    c.hline(26, 27, 3, yl[5])
    c.rect(25, 4, 28, 5, yl[4])
    c.hline(26, 27, 6, yl[3])
    c.set(26, 4, yl[5])
    c.set(26, 5, og[3])

    # Rounded coral-pink carnations/roses
    c.hline(18, 19, 8, pk[5])
    c.rect(17, 9, 20, 10, pk[3])
    c.hline(18, 19, 11, pk[2])
    c.set(18, 9, pk[4])
    c.set(19, 10, rd[3])

    c.hline(26, 27, 10, pk[5])
    c.rect(25, 11, 28, 12, pk[3])
    c.hline(26, 27, 13, pk[2])
    c.set(26, 11, pk[4])

    # Sunny orange gerbera (center-bottom of bouquet x=21..24, y=12..14)
    c.hline(22, 23, 11, og[5])
    c.rect(21, 12, 24, 13, og[4])
    c.hline(22, 23, 14, og[3])
    c.set(23, 12, rd[3])

    # White baby's breath accents
    for bx, by in [(19, 5), (24, 4), (29, 9), (19, 12), (24, 10)]:
        c.set(bx, by, wh[6])

    # --- A. Front-Left: Woven Wicker Fruit Basket with Arched Handle (x=1..18, y=6..28) ---
    # Arched woven handle cleanly connecting left rim (x=4,y=18) to right rim (x=16,y=18)!
    for x in range(6, 15):
        hy = 6 if 8 <= x <= 12 else (7 if 7 <= x <= 13 else 8)
        c.set(x, hy, cd[5])
        c.set(x, hy + 1, cd[2])
    c.vline(4, 11, 18, cd[4])
    c.vline(5, 9, 18, cd[2])
    c.vline(15, 9, 18, cd[4])
    c.vline(16, 11, 18, wd[1])

    # Red/pink satin gift bow on top-left of handle (x=3..7, y=7..9)
    c.rect(3, 7, 4, 8, rd[4])
    c.set(3, 7, pk[4])
    c.rect(6, 7, 7, 8, rd[3])
    c.set(5, 7, rd[2])
    c.set(4, 9, rd[3])
    c.set(6, 9, rd[2])

    # Basket back rim
    c.hline(4, 16, 15, cd[2])

    # Mound of fresh colorful fruits inside basket:
    # 1) Green shine-muscat grapes (left x=3..7, y=13..18)
    for gx, gy, gc in [
        (4, 14, fl[5]), (5, 13, fl[6]), (6, 14, fl[4]),
        (3, 15, fl[5]), (5, 15, fl[6]), (6, 16, fl[4]),
        (4, 17, fl[4]), (5, 17, fl[5]),
    ]:
        c.rect(gx, gy, gx + 1, gy + 1, gc)

    # 2) Tapered golden pear / curved banana at back-center (x=8..12, y=11..15)
    c.hline(9, 10, 11, yl[5])
    c.hline(8, 11, 12, yl[4])
    c.hline(8, 12, 13, yl[4])
    c.hline(8, 11, 14, yl[3])
    c.set(9, 12, yl[5])
    c.set(10, 10, wd[3])             # tiny pear stem

    # 3) Two glossy red apples (x=7..10, y=15..18 and x=12..15, y=14..17)
    for ax, ay in [(7, 15), (12, 14)]:
        c.rect(ax, ay, ax + 3, ay + 3, rd[3])
        c.set(ax, ay, rd[4])
        c.set(ax + 1, ay + 1, wh[6])
        c.set(ax + 3, ay + 2, rd[1])
        c.set(ax + 2, ay - 1, fl[4])

    # 4) Bright sunny orange nestled front-right (x=10..13, y=16..19)
    c.rect(10, 16, 13, 19, og[3])
    c.rect(10, 16, 11, 17, og[4])
    c.set(11, 16, og[5])
    c.set(13, 18, og[2])

    # Braided front basket rim (y=18..20)
    c.hline(3, 17, 18, sw[4])
    c.hline(2, 18, 19, cd[5])
    c.hline(2, 18, 20, cd[2])
    for x in range(3, 18, 2):
        c.set(x, 19, sw[5])

    # Tapered checkerboard woven wicker basket bowl (y=21..28)
    for y in range(21, 29):
        inset = 0 if y < 24 else (1 if y < 27 else 2)
        x0 = 2 + inset
        x1 = 18 - inset
        for x in range(x0, x1 + 1):
            if x == x0:
                col = cd[1]
            elif x == x1:
                col = wd[1]
            elif y == 28:
                col = cd[1]
            else:
                checker = (x + y) % 2 == 0
                if x < 8:
                    col = cd[5] if checker else cd[3]
                elif x < 14:
                    col = cd[4] if checker else cd[2]
                else:
                    col = cd[3] if checker else wd[2]
            c.set(x, y, col)

    return c.save(PIECES_DIR / "mo2k-c10-flower-getwell.png")


# ---------------------------------------------------------------------------
# 4. mo2k-c10-hospital-meal-tr (32x32, Class A)
# Insulated stainless-and-beige hospital ward meal-delivery trolley holding
# covered warm patient food trays
# ---------------------------------------------------------------------------
def gen_hospital_meal_tr() -> Image.Image:
    c = Canvas(32, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    rd = R["red"]
    og = R["orange"]
    gn = R["green"]
    kr = R["kuro"]
    pv = R["pavement"]
    bl = R["blue"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, pv[0])
    c.rect(3, 28, 28, 29, pv[1])

    # Left vertical tubular push handle (x=1..3, y=7..17)
    c.vline(1, 7, 17, st[2])
    c.vline(2, 7, 17, cw[4])
    c.set(2, 7, cw[5])
    c.hline(2, 3, 8, st[4])
    c.hline(2, 3, 16, st[3])

    # --- Strict Class A Rectangular Trolley Body (x=4..28, vertical left & right walls!) ---
    # 7px-deep 3/4 flat top deck (y=4..10)
    c.rect(4, 4, 28, 10, st[4])
    c.hline(4, 28, 4, st[2])
    c.hline(5, 27, 5, cw[4])
    c.vline(4, 4, 26, st[1])
    c.vline(28, 4, 26, st[1])

    # Patient Tray 1 on top-left (x=6..15, y=3..9): wide hemispherical warm plate cloche cover!
    c.rect(6, 6, 15, 9, tl[3])
    c.hline(6, 15, 9, tl[1])
    # Hemispherical stainless/warm-cream dome cloche (x=7..14, y=4..8) + silver top knob
    c.hline(10, 11, 3, st[5])        # top round cloche knob
    c.hline(9, 12, 4, wh[6])
    c.hline(8, 13, 5, cr[6])
    c.rect(7, 6, 14, 8, cr[5])
    c.vline(7, 6, 8, wh[6])
    c.vline(14, 6, 8, cr[3])
    c.hline(7, 14, 8, st[4])         # stainless cloche rim

    # Patient Tray 2 on top-right (x=17..26, y=5..9): open warm meal tray (rice, soup, greens, fruit)
    c.rect(17, 5, 26, 9, tl[3])
    c.hline(17, 26, 5, tl[4])
    c.rect(18, 6, 20, 8, wh[6])
    c.set(19, 8, cw[3])
    c.rect(21, 6, 23, 8, wh[5])
    c.rect(21, 6, 22, 7, og[4])
    c.set(25, 6, gn[4])
    c.set(25, 8, rd[4])

    # Crisp 1px bright front top edge (y=11) + 1px under-deck eave shadow (y=12)
    c.hline(5, 27, 11, cw[5])
    c.hline(5, 27, 12, st[2])

    # --- Front Vertical Insulated Cabinet Body (y=13..26) ---
    c.rect(5, 13, 27, 26, cr[4])
    c.vline(5, 13, 26, cr[5])
    c.vline(27, 13, 26, cr[2])
    c.vline(16, 13, 26, st[2])

    # Left Insulated Warmer Door (x=6..15, y=14..25)
    c.rect(6, 14, 15, 25, cr[4])
    c.box_outline(6, 14, 15, 25, cr[2])
    c.hline(7, 14, 14, cr[6])
    # Digital warm temperature controller LED
    c.rect(8, 16, 12, 18, kr[1])
    c.set(9, 17, rd[4])
    c.set(10, 17, og[4])
    c.set(11, 17, gn[4])
    c.vline(14, 18, 22, st[5])
    c.vline(13, 18, 22, st[2])
    c.hline(8, 11, 21, tl[3])
    c.hline(8, 11, 23, cr[3])

    # Right Windowed Heated Tray-Rack Compartment (x=17..26, y=14..25)
    c.rect(17, 14, 26, 25, kr[2])
    c.box_outline(17, 14, 26, 25, st[3])
    for idx, ty in enumerate([16, 19, 22]):
        c.hline(18, 25, ty + 1, st[4])
        tray_col = tl[4] if idx != 1 else og[4]
        c.hline(19, 24, ty, tray_col)
        c.hline(20, 23, ty - 1, cr[5])
    c.set(18, 15, cw[5])
    c.set(19, 16, cw[4])
    c.set(18, 17, cw[4])

    # Lower bumper base + 4 hospital swivel casters
    c.rect(4, 26, 28, 27, st[2])
    c.hline(5, 27, 26, st[4])
    c.set(4, 26, bl[3])
    c.set(28, 26, bl[2])

    c.rect(9, 28, 10, 28, kr[1])
    c.rect(21, 28, 22, 28, kr[1])
    for wx in (6, 24):
        c.hline(wx, wx + 2, 28, st[4])
        c.rect(wx, 29, wx + 2, 30, kr[2])
        c.set(wx + 1, 29, st[5])

    return c.save(PIECES_DIR / "mo2k-c10-hospital-meal-tr.png")


# ---------------------------------------------------------------------------
# 5. mo2k-c10-wheelchair-park (48x32, Class C)
# Pair of neatly parked blue hospital loaner wheelchairs beside a crisp blue
# wheelchair-borrow sign post
# ---------------------------------------------------------------------------
def draw_wheelchair_34(c: Canvas, ox: int, oy: int) -> None:
    """Draws one modern blue hospital loaner wheelchair in true 3/4 front-facing view (16px wide)."""
    st = R["steel"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    kr = R["kuro"]
    wh = R["white"]

    # Twin push handles behind backrest
    c.rect(ox + 3, oy, ox + 4, oy + 1, kr[2])
    c.set(ox + 3, oy, kr[3])
    c.vline(ox + 4, oy + 2, oy + 4, st[4])

    c.rect(ox + 11, oy, ox + 12, oy + 1, kr[2])
    c.set(ox + 11, oy, kr[3])
    c.vline(ox + 11, oy + 2, oy + 4, st[3])

    # Chrome backrest side tubes
    c.vline(ox + 3, oy + 3, oy + 11, st[5])
    c.vline(ox + 12, oy + 3, oy + 11, st[3])

    # Padded royal-blue hospital vinyl backrest (ox+4..ox+11, oy+2..oy+9)
    c.rect(ox + 4, oy + 2, ox + 11, oy + 9, bl[3])
    c.hline(ox + 4, ox + 11, oy + 2, bl[5])
    c.vline(ox + 4, oy + 3, oy + 9, bl[4])
    c.vline(ox + 11, oy + 3, oy + 9, bl[2])
    c.hline(ox + 4, ox + 11, oy + 9, nv[2])
    # Crisp white hospital loaner cross printed on backrest
    c.hline(ox + 7, ox + 8, oy + 5, wh[6])
    c.hline(ox + 6, ox + 9, oy + 6, wh[6])
    c.hline(ox + 7, ox + 8, oy + 7, wh[5])

    # Large spoked rear wheels flanking left (ox..ox+2) and right (ox+13..ox+15)
    for side, wx in [("L", ox), ("R", ox + 13)]:
        c.vline(wx if side == "L" else wx + 2, oy + 8, oy + 19, kr[1])
        c.vline(wx + 1, oy + 7, oy + 20, kr[2])
        c.set(wx + 1, oy + 11, st[4])
        c.set(wx + 1, oy + 16, st[4])
        rim_x = wx + 2 if side == "L" else wx
        c.vline(rim_x, oy + 8, oy + 19, st[4] if side == "L" else st[3])
        c.set(rim_x, oy + 9, cw[5])
        c.set(rim_x, oy + 13, wh[6])
        c.set(rim_x, oy + 17, cw[4])

    # Padded armrests showing 3/4 top surface (oy+8..oy+10)
    c.rect(ox + 2, oy + 8, ox + 3, oy + 10, nv[2])
    c.hline(ox + 2, ox + 3, oy + 8, bl[4])
    c.rect(ox + 12, oy + 8, ox + 13, oy + 10, nv[1])
    c.hline(ox + 12, ox + 13, oy + 8, bl[3])

    # 3/4 horizontal padded blue seat cushion (4px deep top surface oy+10..oy+13 + 1px front apron)
    c.rect(ox + 4, oy + 10, ox + 11, oy + 13, bl[4])
    c.hline(ox + 4, ox + 11, oy + 10, bl[2])
    c.hline(ox + 4, ox + 11, oy + 13, bl[5])
    c.hline(ox + 3, ox + 12, oy + 14, nv[1])

    # Chrome folding X-brace under seat + front frame legs
    c.line(ox + 5, oy + 15, ox + 10, oy + 19, st[3])
    c.line(ox + 10, oy + 15, ox + 5, oy + 19, st[4])
    c.vline(ox + 3, oy + 11, oy + 20, cw[4])
    c.vline(ox + 12, oy + 11, oy + 20, st[3])

    # Twin flip-up footrest plates (oy+18..oy+19)
    c.rect(ox + 4, oy + 18, ox + 7, oy + 19, kr[2])
    c.hline(ox + 4, ox + 7, oy + 18, st[4])
    c.rect(ox + 8, oy + 18, ox + 11, oy + 19, kr[2])
    c.hline(ox + 8, ox + 11, oy + 18, st[4])

    # Front swivel caster wheels
    for cx in (ox + 3, ox + 11):
        c.hline(cx, cx + 1, oy + 20, st[5])
        c.rect(cx, oy + 21, cx + 1, oy + 23, kr[1])
        c.set(cx, oy + 21, kr[3])


def gen_wheelchair_park() -> Image.Image:
    c = Canvas(48, 32)
    bl = R["blue"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    pv = R["pavement"]
    gn = R["green"]

    # Painted blue hospital wheelchair-parking bay markings + contact shadows (y=25..30)
    c.rect(12, 25, 46, 30, pv[1])
    c.rect(13, 26, 45, 29, pv[0])
    c.hline(12, 16, 25, bl[4])
    c.vline(12, 25, 29, bl[4])
    c.hline(12, 16, 30, bl[3])
    c.hline(42, 46, 25, bl[4])
    c.vline(46, 25, 29, bl[3])
    c.hline(42, 46, 30, bl[3])
    c.vline(29, 26, 29, bl[2])

    # Signpost ground contact shadow
    c.ellipse(6.5, 28.5, 4.5, 1.8, pv[0], under=True)

    # --- Left: Crisp Blue Wheelchair-Borrow Sign Post (x=1..11, y=2..29) ---
    c.rect(3, 27, 10, 29, st[2])
    c.rect(4, 26, 9, 28, st[4])
    c.hline(4, 8, 26, cw[5])

    c.vline(6, 14, 26, cw[5])
    c.vline(7, 14, 26, st[2])

    c.rect(1, 2, 11, 14, bl[1])
    c.rect(2, 3, 10, 13, bl[3])
    c.hline(1, 11, 2, cw[5])         # slim 1px top bevel
    c.box_outline(2, 3, 10, 13, wh[5])

    # Ultra-crisp ISA white wheelchair emblem inside blue sign (x=4..8, y=4..10)
    c.set(6, 4, wh[6])               # rider head
    c.vline(6, 6, 8, wh[6])          # rider back
    c.hline(6, 8, 8, wh[6])          # seat
    c.set(7, 7, wh[5])               # arm
    c.vline(8, 9, 10, wh[6])         # leg forward
    # Round wheel arc on bottom-left
    for wx, wy in [(4, 8), (4, 9), (5, 10), (6, 10), (7, 9)]:
        c.set(wx, wy, wh[6])

    # Green "LOAN OK" status strip at bottom of sign
    c.hline(3, 9, 12, tl[4])
    c.set(4, 12, gn[5])

    # --- Center & Right: Pair of Neatly Parked Blue Loaner Wheelchairs ---
    draw_wheelchair_34(c, 13, 6)
    draw_wheelchair_34(c, 30, 6)

    return c.save(PIECES_DIR / "mo2k-c10-wheelchair-park.png")


# ---------------------------------------------------------------------------
# 6. mo2k-c10-med-waste-chute (32x32, Class A)
# Compact stainless hospital utility room sluice sink and drying rack for
# bedpans and stainless trays
# ---------------------------------------------------------------------------
def gen_med_waste_chute() -> Image.Image:
    c = Canvas(32, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    yl = R["yellow"]
    wh = R["white"]
    pv = R["pavement"]
    kr = R["kuro"]
    cr = R["cream"]

    # Ground contact shadow
    c.rect(3, 29, 30, 30, pv[0])
    c.set(2, 29, pv[1])

    # --- Upper Stainless Backsplash & Drying Rack (x=2..29, y=2..10) ---
    c.rect(2, 2, 29, 10, st[3])
    c.hline(2, 29, 2, cw[5])
    c.vline(2, 2, 28, st[1])         # strictly vertical left outer silhouette
    c.vline(29, 2, 28, st[1])        # strictly vertical right outer silhouette
    c.rect(3, 3, 28, 9, st[1])
    # Horizontal stainless rack wire bars
    c.hline(4, 27, 6, st[3])
    c.hline(4, 27, 9, st[4])

    # Distinct items slotted on drying rack:
    # 1) Contoured oval stainless/warm-gold hospital bedpan upright (x=4..10, y=3..8)
    c.rect(5, 3, 9, 8, cr[4])
    c.vline(4, 4, 7, cr[5])
    c.vline(10, 4, 7, cr[2])
    c.hline(5, 9, 3, cr[6])
    c.rect(6, 5, 8, 7, st[2])        # oval inner cavity of bedpan

    # 2) Curved stainless kidney dish & round surgical basin (x=12..16 & x=18..21, y=3..8)
    # Kidney dish (curved crescent)
    c.hline(13, 15, 3, wh[6])
    c.rect(12, 4, 16, 7, cw[4])
    c.rect(13, 5, 15, 6, st[3])
    c.hline(13, 15, 8, st[4])
    # Round surgical bowl
    c.hline(19, 20, 4, wh[6])
    c.rect(18, 5, 21, 7, cw[4])
    c.hline(19, 20, 8, st[4])
    c.set(19, 6, st[3])

    # 3) Blue clinical disinfectant spray bottle on right (x=23..26, y=3..8)
    c.rect(24, 3, 25, 4, wh[6])
    c.set(23, 3, wh[5])
    c.rect(23, 5, 26, 8, bl[4])
    c.vline(23, 5, 8, bl[5])
    c.set(24, 6, wh[6])

    # --- Class A Main Stainless Sluice Sink & Drainboard Counter (x=2..29, y=10..28) ---
    # 7px-deep flat 3/4 rectangular brushed stainless counter deck (y=10..16)
    c.rect(3, 10, 28, 16, st[5])
    c.hline(3, 28, 10, cw[4])

    # Left: Deep recessed sluice flushing basin (x=4..16, y=11..15)
    c.rect(4, 11, 16, 15, st[1])
    c.rect(5, 12, 15, 15, st[2])
    c.hline(5, 15, 15, st[3])
    c.set(10, 14, kr[1])
    c.set(8, 13, gl[5])
    c.set(12, 14, gl[6])

    # High-arc chrome gooseneck hospital faucet over basin (x=9..11, y=7..11)
    c.vline(9, 8, 11, cw[5])
    c.hline(9, 11, 7, wh[6])
    c.vline(11, 8, 10, st[4])
    c.set(11, 11, gl[6])
    c.set(6, 10, bl[4])
    c.set(14, 10, R["red"][3])

    # Right: Ribbed stainless drainboard holding stacked surgical tray (x=18..27, y=11..15)
    c.rect(18, 11, 27, 15, st[4])
    for rx in range(19, 27, 2):
        c.vline(rx, 11, 15, cw[4])
    c.rect(20, 11, 26, 14, cw[4])
    c.hline(20, 26, 11, wh[6])
    c.rect(21, 12, 25, 13, st[3])

    # Crisp 1px specular front counter edge (y=17) + 1px under-lip eave shadow (y=18)
    c.hline(3, 28, 17, wh[6])
    c.hline(3, 28, 18, st[2])

    # --- Front Vertical Brushed-Stainless Utility Cabinet & Chute Hopper (y=19..28) ---
    c.rect(3, 19, 28, 27, st[4])
    c.vline(3, 19, 27, cw[4])
    c.vline(28, 19, 27, st[2])
    c.vline(16, 19, 27, st[1])

    c.box_outline(4, 20, 15, 26, st[2])
    c.vline(14, 22, 24, cw[5])
    c.rect(6, 21, 8, 22, tl[3])

    c.rect(17, 20, 27, 26, st[3])
    c.box_outline(17, 20, 27, 26, st[1])
    c.hline(19, 25, 21, cw[5])
    c.rect(21, 23, 23, 24, yl[4])
    c.set(22, 23, kr[1])

    c.hline(2, 29, 28, st[1])
    c.hline(19, 24, 28, cw[4])

    return c.save(PIECES_DIR / "mo2k-c10-med-waste-chute.png")


# ---------------------------------------------------------------------------
# 7. mo2k-c10-doctor-coat-rack (32x32, Class C)
# Clinic staff wall coat rail hanging a crisp white doctor coat,
# teal scrubs top, and black stethoscope
# ---------------------------------------------------------------------------
def gen_doctor_coat_rack() -> Image.Image:
    c = Canvas(32, 32)
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["teal"]
    kr = R["kuro"]
    bl = R["blue"]
    rd = R["red"]
    nv = R["navy"]
    pv = R["pavement"]

    # Low staff floor shoe mat + rounded medical clogs on floor (y=26..30)
    c.rect(3, 27, 29, 30, pv[0])
    c.rect(4, 26, 28, 29, pv[2])
    c.hline(4, 28, 26, pv[3])
    # Pair 1: rounded white doctor clogs (x=6..8 & x=10..12)
    for sx in (6, 10):
        c.hline(sx, sx + 1, 26, wh[6])
        c.hline(sx, sx + 2, 27, cw[4])
        c.hline(sx, sx + 2, 28, nv[1])
    # Pair 2: rounded teal scrub clogs (x=20..22 & x=24..26)
    for sx in (20, 24):
        c.hline(sx, sx + 1, 26, tl[4])
        c.hline(sx, sx + 2, 27, tl[3])
        c.hline(sx, sx + 2, 28, tl[1])

    # --- Top Wall Coat Rail with Slim 3px Oak Top Ledge (x=2..29, y=1..7) ---
    c.rect(5, 1, 9, 2, tl[4])        # folded teal surgical scrub cap
    c.hline(5, 8, 1, tl[5])
    c.rect(21, 1, 26, 2, bl[4])      # nitrile glove dispenser box
    c.hline(22, 25, 1, wh[6])

    c.rect(2, 3, 29, 4, cd[5])
    c.hline(2, 29, 3, cd[6])
    c.rect(2, 5, 29, 7, cd[3])
    c.hline(2, 29, 7, wd[2])
    c.vline(2, 3, 7, wd[2])
    c.vline(29, 3, 7, wd[1])

    for hx in (8, 15, 24):
        c.set(hx, 5, cw[5])
        c.set(hx, 6, st[4])

    # --- 1. Left Hook: Crisp White Doctor's Lab Coat (x=3..12, y=7..24) ---
    c.hline(6, 10, 7, wh[5])
    c.rect(4, 8, 12, 24, wh[5])
    c.vline(3, 9, 21, cw[2])
    c.vline(4, 8, 23, wh[6])
    c.vline(12, 9, 23, cw[3])
    c.hline(4, 12, 24, cw[2])
    c.set(8, 24, pv[2])

    # Notched collar lapels, shirt/tie hint, buttons
    c.set(8, 8, tl[3])
    c.set(8, 9, bl[3])
    c.line(6, 8, 8, 12, cw[3])
    c.line(10, 8, 8, 12, cw[2])
    c.vline(8, 13, 23, cw[3])
    c.set(8, 15, cw[1])
    c.set(8, 18, cw[1])

    # Breast pocket with red & blue pens + clip-on staff ID card
    c.rect(9, 12, 11, 14, cw[4])
    c.set(9, 11, rd[3])
    c.set(10, 11, bl[3])
    c.rect(5, 13, 6, 14, bl[4])
    c.set(5, 14, wh[6])
    c.hline(5, 7, 19, cw[3])
    c.hline(9, 11, 19, cw[3])

    # --- 2. Middle Hook: Black Clinical Stethoscope with Clear Open U-Loop (x=14..17, y=6..20) ---
    c.set(14, 6, cw[5])
    c.set(16, 6, st[5])
    c.vline(14, 7, 10, st[4])
    c.vline(16, 7, 10, st[3])
    c.set(15, 11, cw[5])             # chrome Y-yoke
    # Open black tubing loop (left tube x=14, right tube x=17, clear gap at x=15..16!)
    c.vline(14, 12, 17, kr[1])
    c.vline(17, 12, 17, kr[0])
    c.set(14, 13, kr[2])
    # Round silver chestpiece bell at bottom (x=15..17, y=18..20)
    c.rect(15, 18, 17, 20, st[4])
    c.set(15, 18, cw[5])
    c.set(16, 19, kr[2])
    c.set(17, 20, st[1])

    # --- 3. Right Hook: Teal Clinical Scrubs Top (x=19..29, y=7..21) ---
    c.hline(22, 26, 7, tl[3])
    c.rect(20, 8, 28, 21, tl[3])
    c.rect(19, 9, 20, 13, tl[4])
    c.vline(19, 9, 13, tl[2])
    c.rect(28, 9, 29, 13, tl[2])
    c.vline(29, 9, 13, tl[1])
    # V-neck scrub collar
    c.set(23, 8, tl[1])
    c.set(24, 8, tl[0])
    c.set(25, 8, tl[1])
    c.set(24, 9, tl[1])
    c.set(24, 10, tl[2])
    # Fabric highlights & folds
    c.vline(21, 8, 20, tl[4])
    c.vline(22, 9, 18, tl[4])
    c.vline(26, 10, 21, tl[2])
    c.vline(28, 14, 21, tl[1])
    c.hline(20, 28, 21, tl[1])
    # Chest pocket + stainless scissor tip
    c.rect(25, 12, 27, 14, tl[2])
    c.hline(25, 27, 12, tl[4])
    c.set(26, 11, cw[5])

    return c.save(PIECES_DIR / "mo2k-c10-doctor-coat-rack.png")


# ---------------------------------------------------------------------------
# 8. mo2k-c10-kids-play-clinic (32x32, Class A)
# Colorful pediatric clinic waiting-room wooden bead-maze play table with
# two tiny yellow & sky-blue toddler stools
# ---------------------------------------------------------------------------
def gen_kids_play_clinic() -> Image.Image:
    c = Canvas(32, 32)
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    bl = R["blue"]
    gl = R["glass"]
    rd = R["red"]
    gn = R["green"]
    tl = R["teal"]
    og = R["orange"]
    pk = R["pink"]
    wh = R["white"]
    pv = R["pavement"]

    # Ground contact shadows
    c.rect(2, 27, 30, 29, pv[1])
    c.rect(7, 26, 25, 28, pv[0])
    c.rect(2, 28, 8, 29, pv[0])
    c.rect(24, 28, 30, 29, pv[0])

    # --- Left Tiny Sunny-Yellow Toddler Stool (x=1..7, y=17..28, true 3/4 seat + legs) ---
    c.vline(3, 22, 26, cd[2])
    c.vline(5, 22, 26, cd[2])
    c.vline(2, 22, 28, cd[4])
    c.vline(6, 22, 28, cd[3])
    c.set(2, 28, wd[2])
    c.set(6, 28, wd[2])
    # 5px-deep 3/4 padded yellow seat top with crisp colored rim (y=17..21)
    c.hline(2, 6, 17, yl[2])
    c.rect(1, 18, 7, 21, yl[4])
    c.hline(2, 6, 18, yl[5])
    c.vline(1, 18, 21, yl[2])
    c.hline(1, 7, 21, yl[1])

    # --- Right Tiny Sky-Blue Toddler Stool (x=24..30, y=18..29, true 3/4 seat + legs) ---
    c.vline(26, 23, 27, cd[2])
    c.vline(28, 23, 27, cd[2])
    c.vline(25, 23, 29, cd[4])
    c.vline(29, 23, 29, cd[3])
    c.set(25, 29, wd[2])
    c.set(29, 29, wd[2])
    # 5px-deep 3/4 padded sky-blue seat top with crisp colored rim (y=18..22)
    c.hline(25, 29, 18, bl[2])
    c.rect(24, 19, 30, 22, bl[4])
    c.hline(25, 29, 19, gl[5])
    c.vline(30, 19, 22, bl[1])
    c.hline(24, 30, 22, bl[1])

    # --- Center Class A Wooden Pediatric Bead-Maze Play Table (x=6..25, y=10..27) ---
    c.rect(9, 20, 10, 25, cd[2])
    c.rect(21, 20, 22, 25, cd[1])
    c.rect(7, 20, 8, 27, cd[4])
    c.vline(7, 20, 27, cr[5])
    c.rect(23, 20, 24, 27, cd[3])
    c.vline(24, 20, 27, wd[2])

    # 8px-deep 3/4 rectangular birch tabletop (y=10..17, vertical left x=6 & right x=25)
    c.rect(6, 10, 25, 17, cr[5])
    c.hline(6, 25, 10, cd[3])
    c.vline(6, 10, 20, cd[2])
    c.vline(25, 10, 20, wd[2])
    c.vline(7, 11, 17, cr[6])

    # Recessed pastel play landscape board (x=8..23, y=11..16)
    c.rect(8, 11, 23, 16, tl[5])
    c.rect(9, 12, 15, 15, gn[5])
    c.rect(17, 13, 22, 15, gl[5])
    c.rect(10, 14, 11, 15, rd[4])
    c.rect(19, 14, 20, 15, yl[4])

    # Crisp 1px front tabletop edge (y=18) + 2px front wooden apron (y=19..20)
    c.hline(7, 24, 18, cr[6])
    c.rect(7, 19, 24, 20, cd[4])
    c.set(11, 19, rd[4])
    c.set(15, 19, yl[4])
    c.set(19, 19, bl[4])
    c.hline(6, 25, 20, wd[2])

    # --- Continuous Connected Wire Bead-Maze Rollercoaster Arches (y=2..14) ---
    # Wire 1: Tall Red Arch (continuous curve!)
    red_pts = [(9, 13), (9, 10), (10, 7), (12, 4), (14, 3), (16, 3), (18, 5), (20, 8), (21, 11), (21, 13)]
    for (x0, y0), (x1, y1) in zip(red_pts, red_pts[1:]):
        c.line(x0, y0, x1, y1, rd[3])

    # Wire 2: Swooping Double-Hump Blue Loop
    blue_pts = [(11, 14), (11, 11), (13, 7), (15, 6), (17, 8), (19, 5), (21, 6), (23, 10), (23, 14)]
    for (x0, y0), (x1, y1) in zip(blue_pts, blue_pts[1:]):
        c.line(x0, y0, x1, y1, bl[3])

    # Wire 3: Sunny Yellow Foreground Wave
    yel_pts = [(8, 14), (9, 10), (11, 8), (13, 10), (15, 8), (17, 11), (18, 14)]
    for (x0, y0), (x1, y1) in zip(yel_pts, yel_pts[1:]):
        c.line(x0, y0, x1, y1, yl[3])

    # Chunky 2x2 colorful wooden beads threaded on the arches
    beads = [
        (10, 6, yl[4], yl[5]),
        (14, 2, gn[4], gn[5]),
        (18, 4, og[4], og[5]),
        (13, 6, pk[4], pk[5]),
        (20, 4, yl[4], wh[6]),
        (8, 10, bl[4], gl[6]),
        (15, 8, rd[4], pk[5]),
        (22, 9, gn[4], gn[5]),
    ]
    for bx, by, bcol, bhi in beads:
        c.rect(bx, by, bx + 1, by + 1, bcol)
        c.set(bx, by, bhi)

    return c.save(PIECES_DIR / "mo2k-c10-kids-play-clinic.png")


# ---------------------------------------------------------------------------
# 9. mo2k-c10-hosp-pneumatic (16x48, Class A)
# Futuristic hospital wall pneumatic-tube dispatch station with clear
# cylindrical tube and arriving red sample capsule
# ---------------------------------------------------------------------------
def gen_hosp_pneumatic() -> Image.Image:
    c = Canvas(16, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gl = R["glass"]
    rd = R["red"]
    tl = R["teal"]
    gn = R["green"]
    nv = R["navy"]
    kr = R["kuro"]
    pv = R["pavement"]

    # Ground contact shadow
    c.rect(2, 46, 14, 47, pv[0])
    c.set(1, 46, pv[1])

    # --- Top Cylindrical Pneumatic Collar with Clean 5px Ellipse Cap (y=1..7) ---
    c.hline(5, 10, 1, st[2])
    c.hline(4, 11, 2, wh[6])
    c.hline(3, 12, 3, cw[5])
    c.hline(3, 12, 4, cw[4])
    c.hline(4, 11, 5, cw[3])
    # Cylindrical sleeve sides + lower ring flange (y=5..7)
    c.vline(3, 3, 6, st[2])
    c.vline(12, 3, 6, st[1])
    c.hline(4, 11, 6, st[4])
    c.hline(4, 11, 7, st[2])

    # Subtle rear wall mounting spine behind clear tube (x=6..9, y=8..20)
    c.rect(6, 8, 9, 20, cw[1])

    # --- Clear Cylindrical Vertical Pneumatic Tube (x=4..11, y=8..22) ---
    c.rect(4, 8, 11, 22, gl[4])
    c.vline(4, 8, 22, gl[2])
    c.vline(11, 8, 22, gl[1])
    c.vline(5, 8, 22, gl[6])
    c.vline(10, 8, 22, gl[3])

    # Air-stream motion streaks above arriving capsule
    c.vline(7, 8, 9, wh[6])
    c.set(9, 9, gl[6])

    # --- Arriving Crimson-Red Sample Capsule inside Clear Tube (x=6..9, y=10..18) ---
    c.hline(7, 8, 10, rd[4])         # rounded capsule dome nose
    c.hline(6, 9, 11, kr[3])         # top rubber air-seal ring
    c.hline(6, 9, 12, st[5])
    c.rect(6, 13, 9, 16, rd[3])
    c.vline(6, 13, 16, rd[4])
    c.vline(9, 13, 16, rd[1])
    c.hline(7, 8, 14, wh[6])         # white specimen barcode band
    c.set(6, 13, rd[5])
    c.hline(6, 9, 17, st[4])         # bottom seal ring
    c.hline(6, 9, 18, kr[2])
    # Glass specular highlight passing in front of capsule
    c.set(5, 13, wh[6])
    c.set(5, 14, wh[6])
    c.set(5, 15, gl[6])

    # --- Lower Class A Dispatch Station Terminal Cabinet (x=1..14, y=20..45) ---
    # 6px-deep 3/4 rectangular top deck (y=20..25)
    c.rect(1, 20, 14, 25, cw[4])
    c.hline(1, 14, 20, cw[1])
    c.rect(2, 21, 13, 25, wh[5])
    c.vline(1, 20, 45, cw[0])        # strictly vertical left silhouette
    c.vline(14, 20, 45, cw[0])       # strictly vertical right silhouette

    # Elliptical tube socket gasket on top deck
    c.rect(4, 21, 11, 24, st[2])
    c.rect(5, 21, 10, 23, gl[3])
    c.set(5, 22, gl[6])
    c.hline(5, 10, 24, st[4])

    # Crisp 1px bright front top edge (y=26) + 1px teal LED status eave (y=27)
    c.hline(2, 13, 26, wh[6])
    c.hline(2, 13, 27, tl[4])
    c.set(3, 27, gn[5])
    c.set(4, 27, gn[4])

    # Front vertical sleek white-and-steel station housing (y=28..45)
    c.rect(2, 28, 13, 44, wh[5])
    c.vline(2, 28, 44, wh[6])
    c.vline(13, 28, 44, cw[2])

    # Dark-tinted receiving chamber door (x=3..12, y=29..36)
    c.rect(3, 29, 12, 36, gl[0])
    c.box_outline(3, 29, 12, 36, st[3])
    c.rect(4, 30, 11, 35, gl[1])
    c.hline(5, 10, 35, tl[4])
    c.vline(4, 30, 33, gl[5])
    c.vline(11, 31, 34, st[5])

    # Futuristic Touch Keypad & STAT Dispatch Button (x=3..12, y=38..41)
    c.rect(3, 38, 8, 41, nv[1])
    c.hline(4, 7, 39, gl[5])
    c.set(4, 40, wh[5])
    c.set(6, 40, tl[4])
    c.rect(10, 38, 11, 39, rd[3])
    c.set(10, 38, rd[4])
    c.rect(10, 40, 11, 41, st[3])

    # Recessed dark steel plinth base (y=43..45)
    c.rect(2, 43, 13, 45, st[2])
    c.hline(2, 13, 43, st[4])
    c.hline(1, 14, 45, st[0])

    return c.save(PIECES_DIR / "mo2k-c10-hosp-pneumatic.png")


# ---------------------------------------------------------------------------
# 10. mo2k-c10-hosp-wall-cross (32x16, Class B)
# Clean hospital hallway signage cluster: glowing red cross plaque,
# no-smoking emblem, and quiet-zone notice
# ---------------------------------------------------------------------------
def gen_hosp_wall_cross() -> Image.Image:
    c = Canvas(32, 16)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    rd = R["red"]
    pk = R["pink"]
    tl = R["teal"]
    bl = R["blue"]
    og = R["orange"]
    kr = R["kuro"]
    pv = R["pavement"]

    # Unified aluminum hallway mounting rail behind the 3 slim Class B plaques
    c.hline(2, 29, 7, cw[2])
    c.hline(2, 29, 8, st[2])

    # --- Plaque 1 (Left, x=1..9, y=2..13): Glowing Backlit Red Cross Plaque ---
    c.rect(2, 13, 10, 14, pv[1])
    c.rect(1, 2, 9, 13, st[2])
    c.hline(1, 9, 2, cw[5])          # slim 1px top bevel
    c.rect(2, 3, 8, 12, wh[6])
    # Soft warm-pink backlit glow halo around Red Cross
    for gx, gy in [(5, 4), (3, 7), (7, 7), (5, 10), (4, 5), (6, 5), (4, 9), (6, 9)]:
        c.set(gx, gy, pk[5])
    # Crisp centered 5x5 Red Cross (centered at x=5, y=7)
    c.vline(5, 5, 9, rd[3])
    c.hline(3, 7, 7, rd[3])
    c.set(5, 5, rd[4])
    c.set(3, 7, rd[4])
    c.set(5, 7, rd[4])
    c.set(5, 9, rd[2])
    c.set(7, 7, rd[2])

    # --- Plaque 2 (Center, x=11..20, y=2..13): Crisp No-Smoking Emblem Plaque ---
    # 10px wide outer frame -> 8px wide white interior (x=12..19) so 6x6 red circle breathes cleanly!
    c.rect(12, 13, 21, 14, pv[1])
    c.rect(11, 2, 20, 13, cw[1])
    c.hline(11, 20, 2, cw[5])
    c.rect(12, 3, 19, 12, wh[5])
    c.hline(12, 19, 3, rd[3])        # crimson top header stripe

    # Tiny cigarette inside circle (y=8, x=14..17)
    c.hline(14, 17, 8, kr[3])
    c.set(14, 8, og[3])              # tan filter
    c.set(17, 8, og[4])              # glowing ember

    # Clean 6x6 Red Prohibition Circle (x=13..18, y=5..10) + Diagonal Slash
    ring_pts = [
        (15, 5), (16, 5),
        (14, 6), (17, 6),
        (13, 7), (18, 7),
        (13, 8), (18, 8),
        (14, 9), (17, 9),
        (15, 10), (16, 10),
    ]
    for rx, ry in ring_pts:
        c.set(rx, ry, rd[3])
    for sx, sy in [(14, 6), (15, 7), (16, 8), (17, 9)]:
        c.set(sx, sy, rd[2])

    # --- Plaque 3 (Right, x=22..30, y=2..13): Teal & White Quiet-Zone Ward Notice ---
    c.rect(23, 13, 31, 14, pv[1])
    c.rect(22, 2, 30, 13, tl[1])
    c.hline(22, 30, 2, cw[5])
    c.rect(23, 3, 29, 12, wh[5])
    c.rect(23, 3, 29, 5, tl[3])
    c.hline(23, 28, 3, tl[4])
    c.set(24, 4, wh[6])
    c.hline(26, 28, 4, tl[5])

    c.rect(24, 7, 25, 9, bl[3])
    c.set(24, 7, bl[4])
    c.set(25, 8, wh[6])
    c.hline(27, 28, 7, cw[1])
    c.hline(27, 28, 9, cw[2])
    c.hline(24, 28, 11, tl[3])

    return c.save(PIECES_DIR / "mo2k-c10-hosp-wall-cross.png")


# ---------------------------------------------------------------------------
# Labeled 4x QA Contact Sheet Generator
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c10-crutches-walker", "2x2 Class C", gen_crutches_walker),
    ("mo2k-c10-firstaid-kit-lg", "2x1 Class A", gen_firstaid_kit_lg),
    ("mo2k-c10-flower-getwell", "2x2 Class C", gen_flower_getwell),
    ("mo2k-c10-hospital-meal-tr", "2x2 Class A", gen_hospital_meal_tr),
    ("mo2k-c10-wheelchair-park", "3x2 Class C", gen_wheelchair_park),
    ("mo2k-c10-med-waste-chute", "2x2 Class A", gen_med_waste_chute),
    ("mo2k-c10-doctor-coat-rack", "2x2 Class C", gen_doctor_coat_rack),
    ("mo2k-c10-kids-play-clinic", "2x2 Class A", gen_kids_play_clinic),
    ("mo2k-c10-hosp-pneumatic", "1x3 Class A", gen_hosp_pneumatic),
    ("mo2k-c10-hosp-wall-cross", "2x1 Class B", gen_hosp_wall_cross),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> Path:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 236
    cell_h = 256
    pad = 16
    header_h = 42
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c10_b10 (Hospital Props, Mobility, Rehab & First-Aid) - 4x QA Sheet [fable-city locked]",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + row * cell_h

        draw.rounded_rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            radius=8,
            fill=(46, 49, 64, 255),
            outline=(84, 90, 112, 255),
            width=1,
        )

        up_w, up_h = img.width * scale, img.height * scale
        stage_x = cx + (cell_w - up_w) // 2
        stage_y = cy + 28 + (176 - up_h) // 2

        tile_px = 16 * scale
        for ty in range(0, up_h, 16):
            for tx in range(0, up_w, 16):
                chk = ((tx // 16) + (ty // 16)) % 2 == 0
                bg = (64, 68, 86, 255) if chk else (56, 60, 76, 255)
                draw.rectangle([stage_x + tx, stage_y + ty, stage_x + tx + 15, stage_y + ty + 15], fill=bg)

        for gx in range(0, up_w + 1, tile_px):
            draw.line([(stage_x + gx, stage_y), (stage_x + gx, stage_y + up_h)], fill=(92, 98, 120, 255), width=1)
        for gy in range(0, up_h + 1, tile_px):
            draw.line([(stage_x, stage_y + gy), (stage_x + up_w, stage_y + gy)], fill=(92, 98, 120, 255), width=1)

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (stage_x, stage_y))

        # 1x actual size inset in top-right of card
        sheet.alpha_composite(img, (cx + cell_w - img.width - 14, cy + 12))

        short_id = item_id.replace("mo2k-c10-", "")
        draw.text((cx + 12, cy + 10), f"{idx + 1}. {short_id}", fill=(246, 234, 216, 255), font=font)
        draw.text(
            (cx + 12, cy + cell_h - 26),
            f"{meta} ({img.width}x{img.height}px)",
            fill=(164, 220, 192, 255),
            font=font,
        )

    out = BATCH_DIR / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for item_id, meta, fn in ITEMS:
        img = fn()
        rendered.append((item_id, meta, img))
        print(f"Generated {item_id}.png ({img.width}x{img.height})")
    sheet_path = build_preview_4x(rendered)
    print(f"Generated 4x QA sheet: {sheet_path}")


if __name__ == "__main__":
    main()
