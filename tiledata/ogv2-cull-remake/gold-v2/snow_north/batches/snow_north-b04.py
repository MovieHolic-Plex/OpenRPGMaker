#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for snow_north-b04 (10 Nordic winter items).

Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, 0 pure black).
Each sprite is individually sculpted for authentic 3/4 top-down orthographic projection.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "snow_north-b04_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Tiny direct-pixel helper (no generic box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def span_fill(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.im.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. sn-hearth (32x32) — 돌 벽난로(넓은 선반 + 화덕 석판 + 장작불)
# ---------------------------------------------------------------------------
def build_sn_hearth() -> None:
    c = Canvas(32, 32)
    st = R["stone"]
    ib = R["ibushi"]
    kr = R["kuro"]
    ch = R["cha"]
    ak = R["aka"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]

    # Grounded contact shadow beneath protruding hearth slab (shifted down-right)
    c.hline(3, 30, 31, kr[0])
    c.hline(2, 30, 30, kr[0])
    c.vline(30, 12, 30, kr[0])

    # Rear stone chimney flue base rising behind mantel (stepped upper silhouette)
    c.hline(6, 25, 0, kr[1])
    c.hline(5, 26, 1, st[3])
    c.hline(6, 15, 1, st[4])
    c.set(5, 1, kr[1])
    c.set(26, 1, kr[1])
    c.set(12, 1, st[1])
    c.set(19, 1, st[1])

    # Wide timber mantelpiece: 6px deep parallel 3/4 top plane (y=2..7) + 2px front beam (y=8..9)
    c.hline(2, 29, 2, ch[1])
    c.span_fill(2, 3, 29, 7, ch[5])
    # Directional upper-left sunlight & wood plank grain on mantel top
    c.hline(2, 28, 3, ch[6])
    c.hline(3, 18, 4, ch[6])
    c.hline(4, 11, 3, ch[7])
    for gx, gy in [(8, 5), (9, 5), (14, 4), (15, 4), (19, 6), (20, 6)]:
        c.set(gx, gy, ch[4])
    c.hline(10, 13, 6, ch[4])
    # Crisp 1px front bevel highlight + 2px carved front fascia of mantel
    c.hline(2, 29, 8, ch[7])
    c.hline(20, 29, 8, ch[6])
    c.hline(2, 29, 9, ch[3])
    c.hline(3, 14, 9, ch[4])
    # Carved Nordic diamond studs along mantel fascia
    for rx in (6, 15, 24):
        c.set(rx, 9, yl[4])
        c.set(rx + 1, 9, ch[2])
    c.vline(1, 3, 9, ch[0])
    c.vline(30, 3, 9, ch[0])
    c.set(2, 2, ch[0])
    c.set(29, 2, ch[0])

    # Dark wrought-iron candlestick holder + glowing candle on left of mantel (high contrast!)
    c.hline(4, 7, 6, ch[2])  # contact shadow on wood
    c.hline(4, 6, 5, kr[1])  # iron saucer base
    c.set(4, 5, st[4])
    c.vline(5, 3, 4, yl[5])  # pale tallow candle body
    c.set(6, 4, yl[3])
    c.set(5, 2, og[5])       # bright flame
    c.set(5, 1, og[4])

    # Cast-iron kettle with arched handle & copper lid knob on right of mantel
    c.hline(24, 28, 7, ch[2])  # shadow on mantel
    c.span_fill(24, 4, 27, 6, kr[2])
    c.hline(24, 26, 4, kr[4])
    c.set(25, 4, kr[6])        # metallic sheen
    c.hline(25, 26, 3, kr[3])
    c.set(25, 3, og[4])        # copper lid knob
    c.hline(24, 27, 2, kr[1])  # arched bail handle
    c.set(23, 5, kr[1])        # kettle spout

    # Main stone hearth body (x=3..28, y=10..25)
    c.span_fill(3, 10, 28, 25, st[2])
    c.vline(2, 10, 25, kr[0])
    c.vline(29, 10, 25, kr[0])
    # Deep eave shadow directly under overhanging mantel
    c.hline(3, 28, 10, kr[0])
    c.hline(3, 28, 11, st[0])

    # Ashlar fjord-stone courses & mortar lines
    for y_m in (14, 18, 22):
        c.hline(3, 28, y_m, st[0])
    for bx0, bx1, by in [
        (3, 7, 12), (9, 14, 12), (16, 21, 12), (23, 27, 12),
        (3, 6, 15), (24, 27, 15),
        (3, 7, 19), (23, 27, 19),
        (3, 6, 23), (24, 27, 23),
    ]:
        c.hline(bx0, bx1, by, st[4])
        c.hline(bx0, bx1, by + 1, st[3])
    for vx, vy0, vy1 in [
        (8, 11, 14), (15, 11, 14), (22, 11, 14),
        (6, 15, 18), (25, 15, 18),
        (7, 19, 22), (24, 19, 22),
        (6, 23, 25), (25, 23, 25),
    ]:
        c.vline(vx, vy0, vy1, st[0])

    # Keystone lintel arch framing the firebox (x=8..23, y=12..14)
    c.hline(8, 23, 12, ib[5])
    c.hline(8, 23, 13, ib[3])
    c.span_fill(14, 11, 17, 13, ib[5])
    c.vline(14, 11, 13, ib[6])
    c.vline(17, 11, 13, st[1])
    c.hline(8, 23, 14, kr[0])

    # Deep recessed firebox interior (x=8..23, y=15..25)
    c.span_fill(8, 15, 23, 25, kr[0])
    c.vline(8, 15, 24, st[0])
    c.vline(9, 16, 24, ak[1])
    c.vline(22, 16, 24, ak[2])
    c.vline(23, 15, 24, st[1])
    c.hline(10, 21, 16, R["ink"][1])
    c.hline(11, 20, 18, ak[0])

    # Charred crossed logs & glowing ember bed inside firebox (y=22..25)
    c.hline(10, 21, 24, ak[1])
    c.hline(11, 20, 25, rd[2])
    c.vline(10, 22, 25, kr[2])
    c.vline(21, 22, 25, kr[2])
    c.set(10, 22, og[3])
    c.set(21, 22, og[3])
    c.hline(11, 19, 23, ch[2])
    c.hline(12, 20, 22, ch[3])
    c.set(11, 23, ch[5])
    c.set(20, 22, ch[6])
    for ex in (13, 15, 17, 18):
        c.set(ex, 24, og[4])
        c.set(ex, 23, rd[4])

    # Lively multi-tongue hearth fire (y=15..22)
    for fx, fy in [
        (12, 21), (11, 20), (12, 19), (13, 17), (15, 16), (16, 15),
        (18, 17), (19, 18), (20, 20), (19, 21), (14, 15), (17, 16),
    ]:
        c.set(fx, fy, rd[3])
    c.hline(12, 19, 21, og[3])
    c.hline(12, 19, 20, og[4])
    c.hline(13, 18, 19, og[4])
    c.hline(13, 17, 18, og[4])
    c.hline(14, 17, 17, og[3])
    c.set(15, 16, og[4])
    c.set(18, 18, og[3])
    c.hline(13, 18, 21, og[5])
    c.hline(14, 17, 20, og[5])
    c.hline(14, 16, 19, og[5])
    c.set(15, 18, og[5])
    c.set(17, 19, og[5])
    c.hline(14, 16, 21, yl[5])
    c.hline(15, 16, 20, yl[5])
    c.set(15, 19, yl[5])
    c.set(13, 16, og[5])
    c.set(18, 15, rd[4])

    # Protruding wide hearthstone slab / apron (x=1..30, y=26..30)
    c.vline(1, 26, 29, kr[0])
    c.vline(30, 26, 29, kr[0])
    c.span_fill(2, 26, 29, 28, st[4])
    c.hline(2, 29, 26, st[5])
    c.hline(2, 29, 28, st[5])
    c.hline(2, 29, 29, st[2])
    # Stone slab seams placed cleanly outside central glow core
    for sx in (7, 24):
        c.vline(sx, 26, 29, st[1])
    c.vline(16, 28, 29, ch[3])  # subtle warm-lit center joint on front edge

    # Smooth radial warm golden firelight pooled on hearthstone slab!
    c.hline(9, 22, 26, ch[6])
    c.hline(11, 20, 26, ak[6])
    c.hline(13, 18, 26, og[5])
    c.hline(10, 21, 27, ch[5])
    c.hline(12, 19, 27, ak[6])
    c.hline(11, 20, 28, ch[6])
    c.hline(13, 18, 28, ak[7])
    c.hline(11, 20, 29, ch[3])

    # Wrought-iron fire poker leaning against right stone jamb (x=26..28, y=17..28)
    c.set(26, 17, og[4])
    c.vline(26, 18, 22, kr[1])
    c.vline(27, 22, 27, kr[1])
    c.set(28, 27, kr[3])

    c.save("sn-hearth")


# ---------------------------------------------------------------------------
# 2. sn-hide-rack (32x32) — 모피 펴 말리는 틀
# ---------------------------------------------------------------------------
def build_sn_hide_rack() -> None:
    c = Canvas(32, 32)
    kr = R["kuro"]
    ch = R["cha"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]

    # Rear A-frame brace struts splayed slightly OUTWARD-BACK (y=9..24) so they give unmistakable
    # Class-C 3/4 depth WITHOUT cluttering the transparent lacing gap inside the frame!
    for side in ("L", "R"):
        for dy in range(15):
            ry = 10 + dy
            rx = (3 - (dy + 2) // 5) if side == "L" else (27 + (dy + 2) // 5)
            c.set(rx, ry, wd[0])
            c.set(rx + 1, ry, wd[2])
            if side == "L":
                c.set(rx + 2, ry, wd[1])
            else:
                c.set(rx - 1, ry, wd[0])
    # Snow-dusted rear brace feet & shadow at y=24..25 (clearly higher than front feet y=29!)
    c.hline(0, 3, 25, kr[0])
    c.hline(1, 3, 24, cw[3])
    c.set(1, 23, wh[5])
    c.hline(28, 31, 25, kr[0])
    c.hline(28, 30, 24, cw[2])
    c.set(29, 23, wh[5])

    # Lower horizontal cross-pole (y=24..26, x=5..26)
    c.hline(6, 25, 24, ch[4])
    c.hline(6, 25, 25, ch[2])
    c.hline(6, 25, 26, wd[0])

    # Upper horizontal cross-pole (y=4..7, x=2..29) with thick snow drift along top!
    c.hline(3, 28, 3, wh[5])
    c.hline(4, 17, 3, wh[6])
    c.hline(21, 27, 3, wh[6])
    c.hline(2, 29, 4, wh[4])
    c.hline(18, 20, 4, ch[5])
    c.hline(2, 29, 5, ch[4])
    c.hline(2, 29, 6, ch[2])
    c.hline(2, 29, 7, ch[0])
    c.set(1, 5, ch[0])
    c.set(30, 5, ch[0])

    # Front upright timber poles (left x=3..6, right x=25..28, y=2..29)
    for px0 in (3, 25):
        c.hline(px0 + 1, px0 + 2, 1, wh[6])
        c.hline(px0, px0 + 3, 2, wh[5])
        c.set(px0, 2, wh[6])
        c.hline(px0, px0 + 3, 3, cw[3])
        for py in range(4, 29):
            c.set(px0, py, ch[0])
            c.set(px0 + 1, py, ch[5] if py % 5 != 0 else ch[6])
            c.set(px0 + 2, py, ch[3])
            c.set(px0 + 3, py, ch[1])
        # Rawhide cross-lashing knots at upper & lower joints
        for ly in (5, 6, 24, 25):
            c.set(px0 + 1, ly, sw[4])
            c.set(px0 + 2, ly, sw[3])
        c.set(px0 + 2, 6, sw[5])

    # Ground snow mounds & contact shadows around front pole bases (y=27..30)
    for bx in (2, 24):
        c.hline(bx, bx + 6, 30, kr[0])
        c.hline(bx - 1, bx + 5, 29, cw[2])
        c.hline(bx, bx + 4, 28, wh[5])
        c.hline(bx + 1, bx + 3, 27, wh[6])

    # Stretched broad Nordic wolf/bear pelt inside clean open frame (x=8..23, y=8..23)
    pelt_rows: dict[int, list[tuple[int, int]]] = {
        8:  [(8, 10), (14, 17), (21, 23)],       # stretched foreleg paws + head/neck crown
        9:  [(8, 11), (13, 18), (20, 23)],
        10: [(9, 22)],
        11: [(10, 21)],
        12: [(11, 20)],
        13: [(11, 20)],                          # waist taper
        14: [(11, 20)],
        15: [(10, 21)],
        16: [(10, 21)],
        17: [(9, 22)],
        18: [(9, 22)],
        19: [(8, 23)],
        20: [(8, 12), (14, 17), (19, 23)],       # splayed hind-leg tabs + tail base
        21: [(8, 10), (15, 16), (21, 23)],
        22: [(15, 16)],                          # bushy tail tip
    }

    # Crisp diagonal & horizontal rawhide lacing cords pulling hide taut against timber frame!
    cord_pixels = [
        (7, 7), (8, 8), (24, 7), (23, 8),
        (14, 7), (17, 7),
        (7, 11), (8, 11), (9, 11), (24, 11), (23, 11), (22, 11),
        (7, 14), (8, 14), (9, 14), (10, 14), (24, 14), (23, 14), (22, 14), (21, 14),
        (7, 18), (8, 18), (24, 18), (23, 18),
        (7, 23), (8, 22), (24, 23), (23, 22),
        (15, 23), (16, 23),
    ]
    for lx, ly in cord_pixels:
        c.set(lx, ly, sw[4] if (lx + ly) % 2 == 0 else sw[3])

    # Sculpt thick mottled winter fur pelt with dark dorsal stripe & shaggy cream belly tufts
    for py, spans in pelt_rows.items():
        for sx0, sx1 in spans:
            for px in range(sx0, sx1 + 1):
                is_edge = (px == sx0 or px == sx1)
                dist_mid = abs(px - 15.5)
                if is_edge:
                    col = wd[1] if px > 15 else wd[2]
                elif dist_mid <= 1.3 and 9 <= py <= 21:
                    col = cd[1] if (px + py) % 2 == 0 else wd[2]
                elif dist_mid <= 3.3:
                    col = cd[3] if (px * 3 + py) % 3 != 0 else cd[4]
                else:
                    col = cd[5] if (px + py) % 2 == 0 else cd[6]
                c.set(px, py, col)

    for hx, hy in [(11, 10), (13, 12), (12, 16), (13, 18), (18, 11), (19, 16), (15, 21)]:
        c.set(hx, hy, sw[5])
    for ex, ey in [(9, 8), (22, 8), (11, 14), (20, 14), (9, 21), (22, 21)]:
        c.set(ex, ey, ch[0])

    # Hunter's fleshing knife hanging on cord from right post (x=28..29, y=13..18)
    c.set(28, 13, og[4])
    c.set(29, 14, ch[5])
    c.vline(29, 15, 17, R["steel"][5])
    c.set(29, 18, R["steel"][3])

    c.save("sn-hide-rack")


# ---------------------------------------------------------------------------
# 3. sn-keg-rack (32x32) — 술통 받침대(받침 판 위 세운 통 둘 + 꼭지)
# ---------------------------------------------------------------------------
def build_sn_keg_rack() -> None:
    c = Canvas(32, 32)
    kr = R["kuro"]
    ch = R["cha"]
    ak = R["aka"]
    wd = R["wood"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]

    # Ground contact shadow beneath trestle stand feet & drip bowls
    c.hline(2, 30, 30, kr[0])
    c.hline(3, 29, 31, kr[0])

    # Sturdy raised wooden stand platform ("받침 판", x=1..30, y=19..29)
    c.hline(2, 29, 19, ch[1])
    c.span_fill(2, 20, 29, 22, ch[5])
    c.hline(2, 28, 20, ch[6])
    c.vline(15, 20, 22, ch[3])
    c.vline(1, 20, 24, ch[0])
    c.vline(30, 20, 24, ch[0])
    c.hline(2, 29, 23, ch[7])
    c.hline(17, 29, 23, ch[6])
    c.hline(2, 29, 24, ch[3])
    c.hline(2, 29, 25, ch[0])
    for bx in (4, 15, 27):
        c.set(bx, 24, st[4])

    # Three heavy trestle feet (left x=3..6, center x=14..17, right x=25..28, y=26..29)
    c.span_fill(3, 26, 28, 29, kr[0])
    for lx0 in (3, 14, 25):
        c.vline(lx0, 26, 29, ch[0])
        c.vline(lx0 + 1, 26, 29, ch[4])
        c.vline(lx0 + 2, 26, 29, ch[3])
        c.vline(lx0 + 3, 26, 29, ch[1])
        c.hline(lx0 + 1, lx0 + 2, 26, ch[2])

    # Wooden drip bowls on floor beneath spigots (x=8..11 and x=20..23, y=27..29)
    for dx in (8, 20):
        c.hline(dx, dx + 3, 27, wd[4])
        c.hline(dx + 1, dx + 2, 27, og[3])
        c.hline(dx, dx + 3, 28, wd[2])
        c.hline(dx + 1, dx + 2, 29, wd[0])

    # Helper to sculpt an individual upright cask with crisp 6px 3/4 elliptical top head + hoops + brass spigot
    def draw_upright_keg(cx0: int, top_y: int, ramp: list[tuple[int, int, int, int]], hoop_hi: int, foam_drop: bool) -> None:
        bot_y = 21
        for py in range(top_y + 3, bot_y + 1):
            bulge = 1 if (top_y + 6 <= py <= bot_y - 3) else 0
            x_l = cx0 - bulge
            x_r = cx0 + 11 + bulge
            c.set(x_l, py, ramp[0])
            c.set(x_r, py, ramp[0])
            for px in range(x_l + 1, x_r):
                rel = px - x_l
                if rel in (1, 2):
                    col = ramp[5]
                elif rel in (3, 4, 5):
                    col = ramp[6] if rel == 3 else ramp[5]
                elif rel in (6, 7, 8):
                    col = ramp[4]
                else:
                    col = ramp[2]
                if (px - cx0) in (3, 6, 9) and py not in (top_y + 7, top_y + 8, bot_y - 4, bot_y - 3):
                    col = ramp[2] if rel < 7 else ramp[1]
                c.set(px, py, col)

        # Curved iron hoops
        for hy in (top_y + 7, bot_y - 4):
            bulge = 1 if (top_y + 6 <= hy <= bot_y - 3) else 0
            x_l = cx0 - bulge
            x_r = cx0 + 11 + bulge
            for px in range(x_l + 1, x_r):
                rel = px - x_l
                drop = 1 if (3 <= rel <= 9) else 0
                hcol = st[hoop_hi] if rel in (2, 3, 4) else (st[3] if rel < 8 else st[1])
                c.set(px, hy + drop, hcol)
                if px == cx0 + 5:
                    c.set(px, hy + drop, st[5])

        # Clean, unobstructed 6px 3/4 elliptical top head ("barrel: ellipse top"!)
        c.hline(cx0 + 2, cx0 + 9, top_y, ramp[0])
        c.hline(cx0 + 1, cx0 + 10, top_y + 1, ramp[0])
        c.hline(cx0, cx0 + 11, top_y + 2, ramp[0])
        c.hline(cx0, cx0 + 11, top_y + 3, ramp[0])
        c.hline(cx0 + 1, cx0 + 10, top_y + 4, ramp[0])
        c.hline(cx0 + 2, cx0 + 9, top_y + 5, ramp[1])

        c.hline(cx0 + 2, cx0 + 9, top_y + 1, ramp[4])
        c.hline(cx0 + 1, cx0 + 10, top_y + 2, ramp[6])
        c.hline(cx0 + 1, cx0 + 10, top_y + 3, ramp[5])
        c.hline(cx0 + 2, cx0 + 9, top_y + 4, ramp[5])
        c.set(cx0 + 3, top_y + 2, ramp[7])
        c.set(cx0 + 4, top_y + 2, ramp[7])
        # Wooden bung plug on lid
        c.set(cx0 + 7, top_y + 3, ramp[2])
        c.set(cx0 + 7, top_y + 2, yl[3])

        c.hline(cx0 + 1, cx0 + 10, bot_y + 1, ch[2])

        # Brass spigot tap ("꼭지") jutting out from lower front face!
        sx = cx0 + 5
        c.hline(sx, sx + 1, bot_y - 2, ch[1])
        c.hline(sx, sx + 1, bot_y - 1, og[4])
        c.set(sx, bot_y - 2, yl[5])
        c.set(sx + 1, bot_y - 2, og[5])
        c.set(sx, bot_y, og[3])
        if foam_drop:
            c.set(sx, bot_y + 1, wh[6])

    # Left cask: dark-roasted oak stout barrel (x=3..14, top_y=4)
    draw_upright_keg(3, 4, ak, 4, foam_drop=True)
    # Right cask: honey-pine mead barrel (x=17..28, top_y=3)
    draw_upright_keg(17, 3, ch, 5, foam_drop=False)

    # Frothy dark-pewter/iron stein mug resting on the left cask's flat lid (high-contrast steel + white foam!)
    c.hline(5, 8, 6, ak[2])        # contact shadow on oak lid
    c.span_fill(5, 2, 7, 5, st[3]) # pewter mug body (distinct from brown barrel!)
    c.vline(4, 2, 5, kr[0])
    c.vline(8, 2, 5, kr[0])
    c.vline(5, 2, 5, st[5])        # metallic sheen
    c.set(9, 3, st[4])             # mug handle
    c.set(9, 4, st[2])
    c.hline(5, 7, 1, wh[6])        # thick frothy ale head!
    c.set(4, 2, wh[5])

    c.save("sn-keg-rack")


# ---------------------------------------------------------------------------
# 4. sn-lamp-post (16x32) — 불바구니 기둥(통나무 기둥 위 쇠 불바구니, 위에서 보이는 숯불)
# ---------------------------------------------------------------------------
def build_sn_lamp_post() -> None:
    c = Canvas(16, 32)
    kr = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Ground contact shadow & snow mound packed around post footing (y=26..31)
    c.hline(3, 14, 30, kr[0])
    c.hline(4, 13, 31, kr[0])
    c.hline(2, 13, 29, cw[2])
    c.hline(3, 12, 28, wh[4])
    c.hline(4, 11, 27, wh[5])
    c.hline(4, 8, 27, wh[6])
    c.set(3, 28, wh[6])

    # Rugged debarked timber post (x=5..10, y=15..28) warmed near top by brazier glow
    for py in range(15, 28):
        warm = py < 19
        c.set(5, py, ch[0])
        c.set(6, py, og[3] if py == 15 else (ch[6] if warm else ch[4]))
        c.set(7, py, ch[5] if warm else ch[3])
        c.set(8, py, ch[3] if warm else ch[2])
        c.set(9, py, ch[2] if warm else ch[1])
        c.set(10, py, ch[0])
    c.set(7, 20, ch[1])
    c.set(8, 24, ch[4])
    c.set(6, 26, cw[4])

    # Iron socket collar & forged scroll brackets (y=13..15)
    c.hline(5, 10, 14, st[2])
    c.hline(6, 9, 14, st[4])
    c.hline(5, 10, 15, kr[0])
    c.set(3, 12, kr[0])
    c.set(4, 13, st[3])
    c.set(4, 14, kr[1])
    c.set(12, 12, kr[0])
    c.set(11, 13, st[2])
    c.set(11, 14, kr[1])

    # Wrought-iron cresset fire-basket (x=2..13, y=3..13)
    # 3/4 open elliptical iron rim (y=4..9) looking DOWN onto glowing charcoal bed!
    c.hline(4, 11, 4, kr[1])
    c.hline(3, 12, 5, kr[2])
    c.hline(2, 13, 6, kr[1])
    c.hline(2, 13, 7, kr[1])

    # Heaped glowing charcoal embers inside the open top ellipse (x=3..12, y=5..8)
    c.span_fill(4, 5, 11, 8, rd[2])
    c.span_fill(3, 6, 12, 7, rd[3])
    coals = [
        (4, 6, og[4]), (5, 5, og[3]), (6, 5, og[5]), (7, 5, yl[5]),
        (8, 5, rd[4]), (9, 5, og[4]), (10, 6, og[5]), (11, 6, rd[4]),
        (4, 7, ch[1]), (5, 6, yl[5]), (6, 6, og[4]), (7, 6, ch[1]),
        (8, 6, og[5]), (9, 6, yl[5]), (10, 7, ch[1]),
        (5, 7, og[4]), (6, 7, og[5]), (7, 7, yl[5]), (8, 7, og[4]),
        (9, 7, rd[4]), (6, 8, og[4]), (8, 8, og[5]), (9, 8, og[3]),
    ]
    for cx_p, cy_p, col in coals:
        c.set(cx_p, cy_p, col)

    # Flickering small ember flame licking up from center of coals (y=2..4)
    c.set(7, 4, yl[5])
    c.set(7, 3, og[5])
    c.set(8, 4, og[5])
    c.set(8, 3, og[4])
    c.set(7, 2, rd[4])
    c.set(9, 1, og[4])  # tiny spark

    # Dark wrought-iron front rim hoop (y=8..9) + 4 spiky iron basket prongs rising around rim!
    c.hline(3, 12, 8, kr[1])
    c.hline(4, 11, 9, st[3])
    c.hline(5, 8, 9, st[4])
    # Bold wrought-iron corner prongs framing the fire-basket silhouette!
    c.vline(2, 4, 7, kr[0])
    c.set(2, 3, st[4])
    c.vline(13, 4, 7, kr[0])
    c.set(13, 3, st[2])
    c.set(5, 3, kr[1])
    c.set(10, 3, kr[1])
    c.vline(5, 8, 9, kr[0])
    c.vline(10, 8, 9, kr[0])

    # Tapered iron cage ribs on front of basket (y=10..13) with glowing red-orange coals between bars!
    for py, x0, x1 in [(10, 3, 12), (11, 4, 11), (12, 4, 11), (13, 5, 10)]:
        for px in range(x0, x1 + 1):
            if px in (x0, x1):
                c.set(px, py, kr[0])
            elif px in (5, 8, 10):
                c.set(px, py, st[3] if px == 5 else kr[2])
            else:
                c.set(px, py, og[4] if py == 10 else (rd[4] if py == 11 else rd[2]))
    c.hline(4, 11, 12, kr[0])

    c.save("sn-lamp-post")


# ---------------------------------------------------------------------------
# 5. sn-lantern (16x16) — 벽 등(쇠 까치발 + 호박색 등)
# ---------------------------------------------------------------------------
def build_sn_lantern() -> None:
    c = Canvas(16, 16)
    kr = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]

    # Bold wrought-iron wall backplate (x=2..4, y=1..9) with warm amber glint on lower half
    c.vline(2, 1, 9, kr[0])
    c.vline(3, 1, 9, st[3])
    c.set(3, 1, st[5])   # upper rivet
    c.set(3, 8, og[3])   # warm lantern glow reflecting on lower rivet!
    c.vline(4, 6, 8, ch[4])  # warm amber reflection on wall bracket edge

    # Forged iron corbel arm ("쇠 까치발") jutting forward-right (x=3..12, y=1..5)
    c.hline(3, 12, 2, st[4])
    c.hline(4, 11, 1, kr[1])
    c.set(6, 0, kr[2])   # decorative top iron scroll curl
    c.set(7, 0, st[4])
    c.set(12, 1, st[5])  # front scroll hook tip
    c.set(13, 2, st[3])
    c.set(13, 3, kr[1])
    # Curved diagonal brace strut ("까치발") under bracket arm
    c.set(4, 6, st[2])
    c.set(5, 5, st[3])
    c.set(6, 4, st[3])
    c.set(7, 3, st[2])

    # Chain/ring link at x=9, y=3
    c.set(8, 3, kr[1])
    c.set(9, 3, st[4])

    # Hanging lantern 3/4 pitched pyramidal iron hood (x=5..13, y=4..7)
    c.hline(8, 10, 4, st[5])
    c.hline(6, 12, 5, st[4])
    c.hline(7, 9, 5, st[6])   # crisp upper-left metallic highlight
    c.hline(5, 13, 6, st[3])
    c.hline(6, 8, 6, st[5])
    c.hline(5, 13, 7, kr[0])  # overhanging hood eave
    c.set(4, 7, kr[0])
    c.set(14, 7, kr[0])

    # Glowing 3/4 faceted amber glass body (x=5..13, y=8..12)
    for py in range(8, 13):
        c.set(5, py, kr[0])
        c.set(13, py, kr[0])
        c.set(10, py, kr[1])  # 3/4 front-right corner mullion!
    c.span_fill(6, 8, 9, 12, og[4])
    c.span_fill(11, 8, 12, 12, og[3])
    # Bright white-gold candle flame inside front & side panes
    c.span_fill(7, 9, 8, 11, yl[5])
    c.set(7, 8, og[5])
    c.set(8, 8, og[5])
    c.set(9, 10, og[5])
    c.set(11, 9, og[4])
    c.set(11, 10, og[5])
    c.hline(6, 9, 12, rd[4])
    c.hline(11, 12, 12, rd[3])

    # Stepped iron bottom base & finial drop (y=13..15)
    c.hline(5, 13, 13, st[3])
    c.hline(6, 9, 13, og[4])
    c.hline(7, 11, 14, kr[0])
    c.set(9, 15, kr[0])

    c.save("sn-lantern")


# ---------------------------------------------------------------------------
# 6. sn-logs (16x16) — 장작 한 무더기(눈 얹힘)
# ---------------------------------------------------------------------------
def build_sn_logs() -> None:
    c = Canvas(16, 16)
    kr = R["kuro"]
    ch = R["cha"]
    wd = R["wood"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Ground contact shadow & snow tuft on left base (y=12..15)
    c.hline(2, 14, 14, kr[0])
    c.hline(4, 13, 15, kr[0])
    c.hline(1, 5, 13, cw[3])
    c.hline(2, 4, 12, wh[5])
    c.set(2, 12, wh[6])

    # Helper to draw a distinct 3/4 angled firewood log with crisp dark-rimmed round cut end!
    def draw_log(x0: int, y0: int, length: int, bark_hi, bark_lo, end_hi) -> None:
        for dx in range(length):
            lx = x0 + dx
            ly = y0 + (1 if dx >= length // 2 else 0)
            c.set(lx, ly, ch[0])
            c.set(lx, ly + 1, bark_hi)
            c.set(lx, ly + 2, bark_lo)
            c.set(lx, ly + 3, ch[0])
        ex = x0 + length
        ey = y0 + 1
        # Complete dark bark ring separating this cut end from neighboring logs!
        c.span_fill(ex - 2, ey - 1, ex + 1, ey + 2, ch[0])
        # 2x2 / 3x2 bright split heartwood cross-section
        c.set(ex - 1, ey, end_hi)
        c.set(ex, ey, yl[4])
        c.set(ex - 1, ey + 1, yl[3])
        c.set(ex, ey + 1, ch[5])  # growth-ring center

    # Bottom tier: back-left log, front-left log, front-right birch log (3 clearly separated cut ends!)
    draw_log(1, 8, 6, ch[3], ch[1], yl[4])
    draw_log(3, 10, 6, ch[4], ch[2], yl[5])
    draw_log(8, 9, 5, wd[5], wd[3], yl[5])
    c.set(9, 10, wh[5])  # white birch bark fleck

    # Upper tier: 2 logs resting in the saddle (cut ends at x=9 and x=12, y=6..8)
    draw_log(2, 5, 6, ch[4], ch[2], yl[4])
    draw_log(5, 6, 6, ch[5], ch[3], yl[5])

    # Plump, natural snow drift blanketing the top of the firewood pile (y=3..7, x=2..12)
    c.hline(4, 9, 3, wh[6])
    c.hline(3, 11, 4, wh[6])
    c.hline(2, 10, 5, wh[5])
    c.hline(3, 7, 5, wh[6])
    c.hline(2, 6, 6, cw[3])
    c.hline(8, 10, 5, cw[4])
    c.set(11, 5, cw[3])
    c.set(2, 4, cw[3])
    c.set(10, 3, cw[3])
    for sx, sy in [(2, 7), (5, 7), (9, 6), (11, 6)]:
        c.set(sx, sy, cw[1])

    c.save("sn-logs")


# ---------------------------------------------------------------------------
# 7. sn-long-table (48x32) — 긴 잔칫상(가대 다리, 나무 그릇·빵·뿔잔)
# ---------------------------------------------------------------------------
def build_sn_long_table() -> None:
    c = Canvas(48, 32)
    kr = R["kuro"]
    ch = R["cha"]
    ak = R["aka"]
    wd = R["wood"]
    st = R["steel"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]

    # Ground contact shadow beneath trestle feet & central stretcher
    c.hline(4, 44, 29, kr[0])
    c.hline(5, 15, 30, kr[0])
    c.hline(33, 43, 30, kr[0])

    # Symmetric 3/4 rear trestle leg posts (tucked 2px inward & ending higher at y=26, darker tone!)
    for rx0 in (11, 34):
        c.span_fill(rx0, 20, rx0 + 2, 26, ch[1])
        c.vline(rx0 - 1, 20, 26, ch[0])
        c.vline(rx0 + 3, 20, 26, ch[0])
        c.hline(rx0 - 1, rx0 + 3, 27, kr[0])

    # Heavy horizontal stretcher beam joining left & right trestles (x=8..39, y=23..25)
    c.hline(8, 39, 23, ch[4])
    c.hline(8, 39, 24, ch[2])
    c.hline(8, 39, 25, ch[0])

    # Front A-frame splayed trestle legs ("가대 다리", left tx=9, right tx=38, y=20..29)
    for tx in (9, 38):
        c.span_fill(tx - 1, 20, tx + 1, 27, ch[3])
        c.vline(tx - 1, 21, 27, ch[4])
        for dy in range(5):
            py = 25 + dy
            lx = tx - 2 - (dy // 2)
            c.set(lx - 1, py, ch[0])
            c.set(lx, py, ch[5])
            c.set(lx + 1, py, ch[3])
            c.set(lx + 2, py, ch[0])
            rx = tx + 1 + (dy // 2)
            c.set(rx - 1, py, ch[0])
            c.set(rx, py, ch[4])
            c.set(rx + 1, py, ch[2])
            c.set(rx + 2, py, ch[0])
        c.hline(tx - 1, tx + 1, 24, yl[4])  # mortise tusk tenon peg

    # Parallel rectangular 3/4 plank tabletop (x=2..45, y=4..16 = 13px deep top plane! NO trapezoid!)
    c.hline(2, 45, 4, ch[0])
    c.vline(1, 5, 19, ch[0])
    c.vline(46, 5, 19, ch[0])
    c.span_fill(2, 5, 45, 16, ch[5])

    c.hline(2, 44, 5, ch[6])
    c.hline(3, 25, 6, ch[6])
    for sy in (8, 12):
        c.hline(2, 45, sy, ch[3])
        c.hline(3, 44, sy + 1, ch[6])
    for gx, gy in [(6, 6), (19, 7), (33, 6), (14, 10), (27, 11), (41, 10), (9, 14), (24, 15), (37, 14)]:
        c.set(gx, gy, ch[4])
        c.set(gx + 1, gy, ch[4])

    # Wrought-iron end Cleat straps & rivets binding planks (x=2..3 and x=44..45)
    for ix in (2, 44):
        c.vline(ix, 5, 16, st[2])
        c.vline(ix + 1, 5, 16, st[3])
        for ry in (6, 10, 14):
            c.set(ix + 1, ry, st[5])

    # Front tabletop edge: 1px bright bevel (y=17) + 2px carved Nordic fascia (y=18..19) + 1px overhang shadow (y=20)
    c.hline(2, 45, 17, ch[7])
    c.hline(30, 45, 17, ch[6])
    c.hline(2, 45, 18, ch[3])
    c.hline(2, 45, 19, ch[2])
    c.hline(2, 45, 20, kr[0])
    for rx in range(6, 43, 6):
        c.set(rx, 18, yl[4])
        c.set(rx + 1, 18, ch[4])

    # --- Feast spread on tabletop (나무 그릇 · 빵 · 뿔잔) ---

    # 1) Turned wooden stew bowl (x=5..12, y=8..14) + wooden ladle spoon
    c.hline(7, 10, 14, ch[2])
    c.ellipse_fill(8.5, 11.0, 3.8, 2.6, wd[0])
    c.ellipse_fill(8.5, 10.5, 3.1, 1.9, ak[3])
    c.hline(7, 10, 10, og[4])
    c.hline(7, 9, 9, og[5])
    c.set(8, 10, yl[5])
    c.set(9, 10, rd[4])
    c.hline(6, 10, 12, ak[5])
    c.set(11, 9, yl[4])
    c.set(12, 8, yl[5])

    # 2) Wrought-iron candlestick & glowing tallow candle (x=14..16, y=3..9)
    c.hline(14, 16, 9, kr[0])
    c.hline(14, 16, 8, st[3])
    c.vline(15, 5, 7, yl[4])
    c.set(15, 4, yl[5])
    c.set(15, 3, og[4])

    # 3) Dark oak trencher board with crusty braided Nordic bread loaf & sliced round (x=18..28, y=7..14)
    c.hline(18, 28, 14, ch[2])
    c.span_fill(18, 10, 28, 13, wd[1])
    c.span_fill(19, 10, 27, 12, wd[3])
    # Plump golden loaf
    c.ellipse_fill(22.0, 9.8, 3.5, 2.4, ak[1])
    c.ellipse_fill(22.0, 9.3, 2.9, 1.9, og[4])
    c.hline(20, 23, 8, og[5])
    c.set(20, 9, yl[5])
    c.set(22, 9, yl[5])
    c.set(24, 9, og[5])
    # Cut slice showing pale crumb
    c.span_fill(25, 10, 27, 12, yl[5])
    c.set(26, 11, yl[4])
    c.set(27, 12, og[3])

    # 4) Curved Viking drinking horn ("뿔잔") on iron cradle stand (x=30..38, y=5..13)
    # Crisp dark ch[0] silhouette border around pale ivory curve so it pops at 1x!
    c.hline(32, 36, 12, ch[2])  # shadow on table
    c.set(32, 11, kr[1])        # iron stand leg
    c.set(35, 11, kr[1])        # iron stand leg
    # Dark outline around curved horn
    for ox, oy in [
        (30, 5), (30, 6), (34, 5), (34, 6), (31, 7), (35, 7),
        (31, 8), (36, 8), (32, 9), (37, 9), (33, 10), (38, 10),
        (35, 11), (36, 11), (37, 11), (38, 9),
    ]:
        c.set(ox, oy, ch[0])
    # Brass-rimmed horn mouth (31..33, 5..6) curving down-right to pointed dark tip (37, 10)!
    c.hline(31, 33, 5, og[5])
    c.set(32, 5, ak[1])         # dark mead inside open oval mouth
    c.hline(31, 33, 6, og[4])
    c.hline(32, 34, 7, yl[5])
    c.hline(32, 35, 8, yl[5])
    c.hline(33, 36, 9, yl[4])
    c.hline(34, 36, 10, yl[3])
    c.set(37, 10, ch[2])        # dark horn tip
    # Decorative brass band mid-horn
    c.set(34, 8, og[4])
    c.set(34, 9, og[3])

    # 5) Frothy pewter/steel ale tankard at right end (x=39..43, y=8..14) + small wooden berry/cheese saucer (x=13..16, y=12..15)
    c.hline(40, 42, 14, ch[2])
    c.span_fill(40, 9, 42, 13, st[3])
    c.vline(39, 9, 13, kr[0])
    c.vline(43, 9, 13, kr[0])
    c.vline(40, 9, 13, st[5])
    c.set(43, 10, st[4])
    c.set(43, 11, st[2])
    c.hline(40, 42, 8, wh[6])
    c.set(39, 9, wh[5])

    # Small wooden saucer with cheese wedge at front-left center (x=13..16, y=12..15)
    c.hline(13, 16, 14, wd[1])
    c.hline(13, 16, 13, wd[3])
    c.hline(14, 15, 12, yl[5])
    c.set(15, 13, og[4])

    c.save("sn-long-table")


# ---------------------------------------------------------------------------
# 8. sn-millstones (32x16) — 맷돌 두 짝(눕혀 쌓음)
# ---------------------------------------------------------------------------
def build_sn_millstones() -> None:
    c = Canvas(32, 16)
    kr = R["kuro"]
    st = R["stone"]
    ib = R["ibushi"]
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]

    def draw_millstone(cx: float, cy: float, rx: float, ry: float, thick: int, shade_shift: int) -> None:
        c.ellipse_fill(cx + 0.8, cy + thick + 0.6, rx + 0.4, ry, kr[0])

        for dy in range(thick, 0, -1):
            c.ellipse_fill(cx, cy + dy, rx + 0.3, ry + 0.2, kr[0])
            ix0 = int(math.floor(cx - rx))
            ix1 = int(math.ceil(cx + rx))
            iy0 = int(math.floor(cy + dy - ry))
            iy1 = int(math.ceil(cy + dy + ry))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    dxn = (px - cx) / rx
                    dyn = (py - (cy + dy)) / ry
                    if dxn * dxn + dyn * dyn <= 0.96:
                        base_idx = 3 + shade_shift if px < cx - 1 else (2 + shade_shift if px < cx + 3 else 1 + shade_shift)
                        if px % 2 == 0 and py >= int(cy + dy):
                            base_idx = max(1, base_idx - 1)
                        c.set(px, py, st[min(5, max(0, base_idx))])

        c.ellipse_fill(cx, cy, rx + 0.3, ry + 0.25, kr[1])
        ix0 = int(math.floor(cx - rx))
        ix1 = int(math.ceil(cx + rx))
        iy0 = int(math.floor(cy - ry))
        iy1 = int(math.ceil(cy + ry))
        for py in range(iy0, iy1 + 1):
            for px in range(ix0, ix1 + 1):
                dxn = (px - cx) / rx
                dyn = (py - cy) / ry
                if dxn * dxn + dyn * dyn <= 0.92:
                    if dxn + dyn < -0.35:
                        col = st[min(6, 5 + shade_shift)]
                    elif dxn + dyn < 0.35:
                        col = st[min(5, 4 + shade_shift)]
                    else:
                        col = ib[min(6, 4 + shade_shift)]
                    c.set(px, py, col)

        for px in range(int(cx - rx + 2), int(cx + rx - 1)):
            dxn = (px - cx) / rx
            if abs(dxn) < 0.88:
                rim_y = int(round(cy + ry * math.sqrt(max(0.0, 0.86 - dxn * dxn))))
                c.set(px, rim_y, st[min(6, 5 + shade_shift)] if px < cx + 2 else st[4])

        icx, icy = int(round(cx)), int(round(cy))
        for gx, gy in [
            (icx - 5, icy - 1), (icx - 4, icy - 1),
            (icx + 4, icy + 1), (icx + 5, icy + 1),
            (icx - 3, icy + 2), (icx + 3, icy - 2),
            (icx, icy - 3), (icx, icy + 2),
        ]:
            c.set(gx, gy, st[2])

        # Sunken square central axle eye hole ("맷돌 구멍")
        c.span_fill(icx - 1, icy - 1, icx + 1, icy, kr[0])
        c.hline(icx - 1, icx + 1, icy - 1, st[1])
        c.set(icx, icy, kr[0])
        c.hline(icx - 1, icx + 1, icy + 1, st[5])

    # Lower millstone shifted slightly right (center=(21.0, 7.3)) so its central eye hole peeks out!
    draw_millstone(21.0, 7.3, 8.6, 4.0, thick=3, shade_shift=-1)

    # Cast drop shadow of upper stone across lower stone
    c.ellipse_fill(11.8, 6.8, 8.2, 3.8, st[0])

    # Upper millstone stacked flat on top-left (center=(10.5, 5.2))
    draw_millstone(10.5, 5.2, 8.5, 3.9, thick=3, shade_shift=0)

    # Stout oak turning peg socketed into upper millstone margin (x=15..16, y=2..5 — clean warm wood knob)
    c.set(15, 5, kr[0])
    c.set(16, 5, kr[0])
    c.vline(15, 2, 4, ch[5])
    c.vline(16, 2, 4, ch[2])
    c.set(15, 2, ch[6])

    # Winter snow drifts resting naturally on upper-left rim & lower-right stone crevice
    snow_pts = [
        (3, 3, wh[6]), (4, 2, wh[6]), (5, 2, wh[6]), (6, 1, wh[6]), (7, 1, wh[5]),
        (2, 4, wh[5]), (3, 4, wh[6]), (4, 3, wh[5]), (5, 3, cw[4]), (6, 2, cw[4]),
        (2, 5, cw[3]), (3, 5, cw[3]), (8, 2, cw[3]),
        (26, 5, wh[6]), (27, 5, wh[5]), (28, 6, cw[4]), (27, 6, cw[3]),
        (20, 13, wh[5]), (21, 13, wh[6]), (22, 13, cw[4]), (23, 14, cw[2]),
    ]
    for sx, sy, scol in snow_pts:
        c.set(sx, sy, scol)

    c.save("sn-millstones")


# ---------------------------------------------------------------------------
# Bespoke 3D cluster sculptor for snow-laden boreal spruces (sn-pine-l & sn-pine-m)
# ---------------------------------------------------------------------------
def paint_bough_cluster(
    c: Canvas,
    cx_b: int,
    cy_b: int,
    rx: int,
    ry_foliage: int,
    snow_h: int,
    lit_side: int,
) -> None:
    """Paint one drooping 3/4 spruce branch cluster with ragged dark evergreen needles underneath
    and a thick, pillowy snow cushion resting on top (avoiding flat horizontal zebra bands!).

    lit_side: -1 = sunlit upper-left bough, 0 = center-front bough, +1 = shadowed right bough.
    """
    fo = R["foliage"]
    md = R["midori"]
    wh = R["white"]
    cw = R["coolwhite"]

    # 1. Drooping evergreen needle cluster underneath
    for px in range(cx_b - rx - 1, cx_b + rx + 2):
        dist = abs(px - cx_b)
        if dist > rx + 1:
            continue
        # Irregular drooping jagged needle tips at bottom, flaring outward at outer tips
        flare = 1 if dist == rx else 0
        jag = ((px * 5 + cy_b * 3) % 3) - 1
        taper = (dist * dist) // max(1, rx * 2)
        y0 = cy_b - 1 + taper
        y1 = cy_b + ry_foliage - taper + flare + (1 if jag > 0 and dist < rx else 0)
        for py in range(y0, y1 + 1):
            if py == y1 or dist >= rx:
                col = fo[0] if lit_side >= 0 else fo[1]
            elif py <= y0 + 1:
                # Deep under-snow shadow groove
                col = fo[0]
            else:
                if lit_side < 0:
                    col = fo[3] if (px + py) % 2 == 0 else md[3]
                elif lit_side == 0:
                    col = fo[2] if px <= cx_b else fo[1]
                else:
                    col = fo[1] if (px + py) % 3 == 0 else fo[0]
            c.set(px, py, col)

    # 2. Plump rounded snow pillow cap draped over top of this bough cluster (if snow_h > 0)
    if snow_h <= 0:
        return
    srx = rx
    for px in range(cx_b - srx, cx_b + srx + 1):
        dist = abs(px - cx_b)
        dome = (dist * dist) // max(1, srx + 1)
        sy_top = cy_b - snow_h + dome
        sy_bot = cy_b + ((px * 3 + cy_b) % 2) - (1 if dist == srx else 0)
        if sy_top > sy_bot:
            continue
        for py in range(sy_top, sy_bot + 1):
            local_left = (px <= cx_b)
            if lit_side < 0:
                if py == sy_top:
                    col = wh[6]
                elif py == sy_bot:
                    col = cw[3] if local_left else cw[2]
                else:
                    col = wh[6] if local_left else wh[5]
            elif lit_side == 0:
                if py == sy_top:
                    col = wh[6] if local_left else wh[5]
                elif py == sy_bot:
                    col = cw[2] if local_left else cw[1]
                else:
                    col = wh[5] if local_left else cw[4]
            else:
                # Shadowed right side of tree: cooler blue-grey snow cushions!
                if py == sy_top:
                    col = wh[5] if local_left else cw[4]
                elif py == sy_bot:
                    col = cw[1] if local_left else cw[0]
                else:
                    col = cw[3] if local_left else cw[2]
            c.set(px, py, col)


def paint_spruce_base_and_trunk(c: Canvas, trunk_y0: int, trunk_y1: int, base_rx: float) -> None:
    kr = R["kuro"]
    ch = R["cha"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    cx = c.w // 2

    # Grounded contact shadow & sculpted snow drift mound around roots
    c.hline(int(cx - base_rx), int(cx + base_rx + 1), trunk_y1 + 2, kr[0])
    c.hline(int(cx - base_rx + 2), int(cx + base_rx), trunk_y1 + 3, kr[0])
    c.ellipse_fill(cx + 0.3, trunk_y1 + 1.0, base_rx, 2.2, cw[2])
    c.ellipse_fill(cx - 0.8, trunk_y1 + 0.5, base_rx - 1.6, 1.8, wh[5])
    c.hline(cx - 6, cx + 2, trunk_y1, wh[6])
    c.hline(cx - 5, cx + 1, trunk_y1 - 1, wh[6])

    # Sturdy rough-barked spruce trunk
    for py in range(trunk_y0, trunk_y1 + 1):
        c.set(cx - 3, py, ch[0])
        c.set(cx - 2, py, ch[4] if py % 3 != 0 else ch[3])
        c.set(cx - 1, py, ch[3])
        c.set(cx, py, ch[2])
        c.set(cx + 1, py, wd[1])
        c.set(cx + 2, py, ch[0])
    c.hline(cx - 2, cx + 1, trunk_y0, kr[0])
    c.hline(cx - 2, cx + 1, trunk_y0 + 1, ch[1])


# ---------------------------------------------------------------------------
# 9. sn-pine-l (32x64) — 큰 가문비(눈 덮임)
# ---------------------------------------------------------------------------
def build_sn_pine_l() -> None:
    c = Canvas(32, 64)
    fo = R["foliage"]
    md = R["midori"]
    wh = R["white"]
    cw = R["coolwhite"]

    paint_spruce_base_and_trunk(c, trunk_y0=51, trunk_y1=59, base_rx=10.5)

    # Dark interior evergreen core spine so zero background holes ever peek between clusters
    for py in range(8, 52):
        hw = max(1, (py - 6) * 9 // 46)
        for px in range(16 - hw, 16 + hw + 1):
            c.set(px, py, fo[1] if px < 16 else fo[0])

    # Sculpted 3/4 bough clusters painted bottom-to-top, back-outer-to-front-center!
    # Notice how outer boughs sweep higher & flare out irregularly while front-center boughs droop 3-4px lower in U-arcs,
    # and dark evergreen gaps separate distinct snow pillows so there are ZERO horizontal zebra stripes!
    clusters = [
        # --- Lowest sweeping skirt (y=45..54) ---
        (5, 48, 4, 4, 3, -1),    # far-left sweeping bough (juts out to x=1!)
        (26, 48, 4, 4, 3, 1),    # far-right sweeping bough (juts out to x=30!)
        (10, 50, 4, 4, 3, -1),   # mid-left bough
        (22, 50, 4, 4, 2, 1),    # mid-right bough (less snow, more dark needles showing!)
        (16, 51, 5, 4, 3, 0),    # low-hanging center-front bough (droops to y=55)

        # --- Tier 2 (y=37..47) ---
        (6, 40, 3, 4, 3, -1),    # outer-left jutting branch
        (25, 41, 4, 4, 2, 1),    # outer-right branch (asymmetric height!)
        (12, 42, 4, 4, 4, -1),   # plump sunlit snow pillow on left-front
        (20, 43, 4, 3, 2, 1),    # shadowed right-front bough
        (16, 44, 4, 3, 3, 0),    # center-front droop

        # --- Tier 3 (y=29..39) ---
        (8, 32, 3, 4, 3, -1),
        (24, 33, 3, 4, 2, 1),
        (19, 35, 3, 3, 2, 1),
        (13, 35, 4, 4, 4, -1),   # big sunlit left-center snow pillow

        # --- Tier 4 (y=22..31) ---
        (9, 25, 3, 3, 3, -1),
        (22, 26, 3, 3, 2, 1),
        (14, 28, 3, 3, 3, -1),
        (18, 28, 3, 3, 2, 1),

        # --- Tier 5 (y=15..23) ---
        (11, 19, 3, 3, 3, -1),
        (20, 19, 3, 3, 2, 1),
        (16, 21, 3, 3, 3, 0),

        # --- Tier 6 (y=10..17) ---
        (13, 13, 2, 3, 2, -1),
        (19, 14, 2, 3, 2, 1),
        (16, 15, 3, 2, 3, 0),
    ]
    for cx_b, cy_b, rx, ry_f, sh, side in clusters:
        paint_bough_cluster(c, cx_b, cy_b, rx, ry_f, sh, side)

    # Ragged evergreen needle sprigs jutting out past snow rims & breaking between pillows!
    sprigs = [
        # Outer ragged branch tips breaking any straight triangle edge
        (1, 49, fo[2]), (0, 50, fo[1]), (30, 49, fo[0]), (31, 50, fo[0]),
        (2, 41, fo[2]), (3, 41, md[3]), (29, 42, fo[0]), (28, 42, fo[1]),
        (5, 33, fo[2]), (4, 34, fo[1]), (27, 34, fo[0]), (28, 35, fo[0]),
        (6, 26, fo[2]), (25, 27, fo[0]),
        (8, 19, fo[2]), (23, 20, fo[0]),
        # Dark evergreen V-clefts & needle tufts poking between snow pillows inside the crown
        (15, 47, fo[1]), (16, 47, fo[2]), (18, 40, fo[1]), (19, 40, fo[0]),
        (16, 33, fo[2]), (17, 33, fo[1]), (15, 25, fo[2]), (16, 25, fo[1]),
        (11, 46, md[3]), (13, 39, md[3]), (12, 31, md[3]),
    ]
    for sx, sy, scol in sprigs:
        c.set(sx, sy, scol)

    # Tapered snow-tufted boreal crown spire (y=1..11, x=13..18)
    c.set(16, 1, fo[2])
    c.set(16, 2, fo[3])
    c.set(15, 3, wh[6])
    c.set(16, 3, fo[2])
    c.hline(15, 16, 4, wh[6])
    c.set(17, 4, cw[3])
    c.hline(14, 17, 5, fo[2])
    c.hline(15, 16, 5, wh[5])
    c.set(14, 6, fo[3])
    c.hline(15, 17, 6, fo[1])
    c.hline(14, 16, 7, wh[6])
    c.set(17, 7, cw[3])
    c.set(18, 8, fo[0])
    c.hline(13, 17, 8, wh[5])
    c.set(13, 8, wh[6])
    c.hline(13, 18, 9, fo[2])
    c.set(17, 9, fo[0])
    c.set(18, 9, fo[0])

    c.save("sn-pine-l")


# ---------------------------------------------------------------------------
# 10. sn-pine-m (32x48) — 가문비(눈 덮임, 중간)
# ---------------------------------------------------------------------------
def build_sn_pine_m() -> None:
    c = Canvas(32, 48)
    fo = R["foliage"]
    md = R["midori"]
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]

    paint_spruce_base_and_trunk(c, trunk_y0=36, trunk_y1=43, base_rx=9.5)

    # Dark evergreen interior core
    for py in range(7, 37):
        hw = max(1, (py - 5) * 9 // 32)
        for px in range(16 - hw, 16 + hw + 1):
            c.set(px, py, fo[1] if px < 16 else fo[0])

    # Plumper, bushier 4-whorl young Nordic spruce with big chunky snow pillows & U-drooping boughs
    clusters = [
        # --- Lowest bushy skirt (y=30..39) ---
        (5, 33, 4, 4, 3, -1),
        (26, 33, 4, 4, 2, 1),
        (10, 35, 4, 4, 4, -1),
        (21, 35, 4, 4, 2, 1),
        (16, 36, 4, 4, 3, 0),

        # --- Tier 2 (y=22..31) ---
        (7, 25, 3, 4, 3, -1),
        (24, 26, 3, 4, 2, 1),
        (19, 28, 3, 3, 2, 1),
        (13, 27, 4, 4, 4, -1),

        # --- Tier 3 (y=15..23) ---
        (10, 18, 3, 3, 3, -1),
        (21, 19, 3, 3, 2, 1),
        (15, 20, 4, 3, 3, 0),

        # --- Tier 4 (y=10..16) ---
        (12, 12, 2, 3, 2, -1),
        (19, 13, 2, 3, 2, 1),
        (16, 14, 3, 2, 3, 0),
    ]
    for cx_b, cy_b, rx, ry_f, sh, side in clusters:
        paint_bough_cluster(c, cx_b, cy_b, rx, ry_f, sh, side)

    # Ragged outer spruce twigs, dark V-clefts, and hanging brown spruce cones!
    sprigs = [
        (1, 34, fo[2]), (0, 35, fo[1]), (30, 34, fo[0]), (31, 35, fo[0]),
        (3, 26, fo[2]), (4, 26, md[3]), (28, 27, fo[0]), (27, 27, fo[1]),
        (6, 19, fo[2]), (25, 20, fo[0]),
        (16, 31, fo[1]), (17, 31, fo[0]), (16, 24, fo[2]), (17, 24, fo[1]),
        # Hanging brown cones under boughs
        (11, 37, ch[3]), (11, 38, ch[1]),
        (20, 30, ch[3]), (20, 31, ch[1]),
        (13, 22, ch[4]), (13, 23, ch[2]),
    ]
    for sx, sy, scol in sprigs:
        c.set(sx, sy, scol)

    # Young slightly left-tilted crown spire (y=2..9, x=13..18)
    c.set(15, 2, fo[2])
    c.set(15, 3, wh[6])
    c.hline(15, 16, 4, wh[6])
    c.set(14, 5, wh[6])
    c.hline(15, 17, 5, fo[2])
    c.hline(14, 16, 6, wh[5])
    c.set(14, 6, wh[6])
    c.set(17, 6, cw[2])
    c.hline(13, 18, 7, fo[2])
    c.set(17, 7, fo[0])
    c.hline(14, 16, 8, wh[6])

    c.save("sn-pine-m")


def main() -> None:
    build_sn_hearth()
    build_sn_hide_rack()
    build_sn_keg_rack()
    build_sn_lamp_post()
    build_sn_lantern()
    build_sn_logs()
    build_sn_long_table()
    build_sn_millstones()
    build_sn_pine_l()
    build_sn_pine_m()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
