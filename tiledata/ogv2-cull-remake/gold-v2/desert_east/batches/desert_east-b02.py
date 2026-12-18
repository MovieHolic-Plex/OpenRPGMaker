#!/usr/bin/env python3
"""Bespoke object-gen-v2 generator for micro-batch desert_east-b02 (10 items).

Hand-crafted 3/4 top-down pixel art using ONLY the locked fable-city.json palette,
binary alpha (0 or 255), zero pure black (#000000), and zero shared box templates.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "desert_east-b02_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if c is None else c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png", "PNG")


# ---------------------------------------------------------------------------
# 1. de-fountain-indoor (32x32) - 대리석 실내 분수
# ---------------------------------------------------------------------------
def make_fountain_indoor(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    cr = R["cream"]
    st = R["stone"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    yl = R["yellow"]
    ink = R["ink"]

    # Octagonal horizontal spans (x0, x1) for y = 5..21 (top 3/4 octagonal basin)
    oct_top: dict[int, tuple[int, int]] = {
        5: (10, 21),
        6: (8, 23),
        7: (6, 25),
        8: (5, 26),
        9: (4, 27),
        10: (3, 28),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (3, 28),
        17: (4, 27),
        18: (5, 26),
        19: (6, 25),
        20: (8, 23),
        21: (10, 21),
    }

    # Ground contact shadow following octagonal footprint (shifted slightly lower-right)
    for x in range(3, 30):
        ys_at_x = [y for y, (x0, x1) in oct_top.items() if x0 <= x <= x1]
        if not ys_at_x:
            continue
        yb = max(ys_at_x) + 8
        c.set(x + 1, min(31, yb), ink[0])
        c.set(x + 1, min(31, yb + 1), ink[0])

    # Front vertical carved marble basin walls + integrated stepped base moulding (8px tall)
    # Left angled facet: x = 3..9, Center south facet: x = 10..21, Right angled facet: x = 22..28
    for x in range(2, 30):
        ys_at_x = [y for y, (x0, x1) in oct_top.items() if x0 <= x <= x1]
        if not ys_at_x:
            continue
        y_rim_bot = max(ys_at_x)
        y_wall_bot = min(30, y_rim_bot + 8)
        for y in range(y_rim_bot + 1, y_wall_bot + 1):
            dy = y - y_rim_bot
            if x in (2, 29) or y == y_wall_bot:
                c.set(x, y, st[0])
                continue
            # Moulded base plinth band on bottom 2 rows (dy == 6, 7)
            if dy == 6:
                c.set(x, y, cr[5] if x <= 9 else (cr[4] if x <= 21 else st[3]))
                continue
            if dy == 7:
                c.set(x, y, cr[3] if x <= 9 else (cr[2] if x <= 21 else st[1]))
                continue
            # Main wall facets
            if x <= 9:  # Left angled facet (sunlit)
                col = cr[1] if dy == 1 else (cr[4] if dy < 5 else cr[3])
                if x == 9:
                    col = cr[2]
            elif x <= 21:  # Center south facet (mid)
                col = cr[0] if dy == 1 else (cr[3] if dy < 5 else cr[2])
                if x == 21:
                    col = st[2]
            else:  # Right angled facet (shaded)
                col = st[1] if dy == 1 else (st[3] if dy < 5 else st[2])
            c.set(x, y, col)

    # Moorish turquoise & gold tile inlay panels on the three front facets
    for x in range(12, 20):
        for y in range(23, 27):
            if (x in (12, 19)) or (y in (23, 26)):
                c.set(x, y, cr[1] if y == 23 else cr[4])
            else:
                c.set(x, y, tl[3] if (x + y) % 2 == 0 else bl[2])
    c.set(15, 24, yl[4])
    c.set(16, 24, yl[3])
    c.set(15, 25, yl[3])
    c.set(16, 25, tl[4])

    # Left facet diamond tile inlay
    c.set(6, 21, tl[3])
    c.set(5, 22, tl[4])
    c.set(6, 22, yl[4])
    c.set(7, 22, tl[2])
    c.set(6, 23, tl[2])

    # Right facet diamond tile inlay
    c.set(25, 21, tl[2])
    c.set(24, 22, tl[2])
    c.set(25, 22, yl[2])
    c.set(26, 22, tl[1])
    c.set(25, 23, bl[1])

    # Top 3/4 octagonal marble coping rim (y = 5..21)
    for y, (x0, x1) in oct_top.items():
        for x in range(x0, x1 + 1):
            is_outer = (
                x == x0
                or x == x1
                or y == 5
                or y == 21
                or (y - 1 in oct_top and (x < oct_top[y - 1][0] or x > oct_top[y - 1][1]))
                or (y + 1 in oct_top and (x < oct_top[y + 1][0] or x > oct_top[y + 1][1]))
            )
            if is_outer:
                if y >= 18 or x >= 27:
                    c.set(x, y, st[1])
                elif y <= 7 and x <= 21:
                    c.set(x, y, cr[1])
                else:
                    c.set(x, y, cr[0])
            else:
                if x + y < 24:
                    c.set(x, y, wh[5] if (x + y) < 18 else cr[6])
                elif x + y < 35:
                    c.set(x, y, cr[5])
                else:
                    c.set(x, y, cr[4])

    # Crisp south front marble lip highlight along the bottom edge of the coping
    c.hline(11, 20, 20, wh[5])
    c.hline(10, 21, 21, cr[3])
    for y in range(16, 21):
        x0, x1 = oct_top[y]
        c.set(x0 + 1, y - 1, cr[6])

    # Inner octagonal water pool (y = 8..18)
    pool_spans: dict[int, tuple[int, int]] = {
        8: (10, 21),
        9: (8, 23),
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (6, 25),
        17: (8, 23),
        18: (10, 21),
    }
    for y, (x0, x1) in pool_spans.items():
        for x in range(x0, x1 + 1):
            if y == 8 or (y == 9 and (x <= 10 or x >= 21)):
                c.set(x, y, cr[2] if x < 18 else st[2])  # 3/4 north interior rim wall
            elif y == 9 or (y == 10 and (x <= 8 or x >= 23)):
                c.set(x, y, tl[1])  # wet shadow line
            else:
                dx = x - 15.5
                dy = (y - 13.5) * 1.45
                dist = math.hypot(dx, dy)
                if 5.3 <= dist <= 6.2 and (x + y) % 2 == 0:
                    c.set(x, y, gl[6])
                elif 3.0 <= dist <= 3.8:
                    c.set(x, y, gl[5] if x < 17 else tl[4])
                elif dist < 3.0:
                    c.set(x, y, tl[3])
                else:
                    c.set(x, y, tl[3] if (x + y < 30) else gl[3])

    c.set(9, 12, wh[6])
    c.set(10, 12, gl[6])
    c.set(21, 15, gl[6])
    c.set(12, 17, gl[5])
    c.set(19, 11, gl[5])

    # Central sculpted marble column & hammered-brass lotus chalice (x = 12..19, y = 3..15)
    c.hline(14, 17, 15, tl[4])
    c.hline(14, 17, 14, st[2])
    c.set(14, 13, cr[5])
    c.set(15, 13, cr[4])
    c.set(16, 13, cr[3])
    c.set(17, 13, st[2])
    c.hline(14, 17, 12, cr[1])

    # Upper scalloped brass lotus bowl (x = 12..19, y = 7..11)
    c.hline(13, 18, 11, yl[0])
    c.set(12, 10, yl[1])
    c.set(13, 10, yl[4])
    c.set(14, 10, yl[3])
    c.set(15, 10, yl[3])
    c.set(16, 10, yl[2])
    c.set(17, 10, yl[1])
    c.set(18, 10, yl[1])
    c.set(19, 10, yl[0])

    c.hline(13, 18, 7, yl[3])
    c.set(12, 8, yl[2])
    c.set(13, 8, yl[5])
    c.set(14, 8, gl[5])
    c.set(15, 8, tl[3])
    c.set(16, 8, tl[3])
    c.set(17, 8, gl[4])
    c.set(18, 8, yl[3])
    c.set(19, 8, yl[1])
    c.set(12, 9, yl[1])
    c.hline(13, 18, 9, yl[4])
    c.set(17, 9, yl[2])
    c.set(18, 9, yl[2])
    c.set(19, 9, yl[0])

    # Brass finial spout & crisp bubbling water crown (no basket-handle arc!)
    c.set(15, 7, yl[4])
    c.set(16, 7, yl[2])
    c.set(15, 6, yl[5])
    c.set(16, 6, yl[3])
    c.set(15, 5, yl[4])
    c.set(16, 5, yl[2])
    # Sparkling fountain plume cresting at y = 3..4 + falling droplets
    c.set(15, 3, wh[6])
    c.set(16, 3, gl[6])
    c.set(14, 4, wh[6])
    c.set(17, 4, gl[5])
    c.set(13, 5, gl[6])
    c.set(18, 5, gl[5])
    c.set(11, 7, gl[6])
    c.set(20, 7, gl[5])
    c.set(10, 10, wh[6])
    c.set(21, 10, gl[6])

    # Overflowing water threads spilling over the upper brass chalice into the lower pool
    c.set(13, 11, wh[6])
    c.set(13, 12, gl[5])
    c.set(18, 11, gl[6])
    c.set(18, 12, gl[4])

    c.save("de-fountain-indoor")


# ---------------------------------------------------------------------------
# 2. de-jars-rack (32x16) - 물항아리 시렁
# ---------------------------------------------------------------------------
def make_jars_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 16)
    cd = R["cedar"]
    wd = R["wood"]
    br = R["brick"]
    ak = R["aka"]
    rt = R["rooftile"]
    cr = R["cream"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["straw"]
    yl = R["yellow"]
    ink = R["ink"]

    # Ground contact shadow beneath open rack legs (y = 14..15, open air gaps between legs!)
    c.hline(2, 30, 14, ink[0])
    c.hline(2, 30, 15, ink[0])
    for x in (6, 7, 8, 15, 16, 17, 24, 25):
        c.set(x, 15, None)

    # Lower wooden stretcher rail connecting legs (y = 12..13)
    c.hline(3, 28, 12, cd[2])
    c.hline(3, 28, 13, wd[1])

    # 3/4 Slotted Wooden Rack Top Deck (y = 6..10: 4px visible top plank surface + 1px front face!)
    # Back edge of rack deck at y = 6, top deck plane y = 7..8, front lip y = 9, front beam y = 10
    c.hline(2, 29, 6, wd[1])
    for y in (7, 8):
        c.hline(2, 29, y, cd[4] if y == 7 else cd[3])
    # Side & divider cross-bars visible on the 3/4 top deck between jar cutouts
    for dx in (2, 3, 10, 11, 19, 20, 28, 29):
        c.set(dx, 7, cd[5])
        c.set(dx, 8, cd[4])

    # Four sturdy carved acacia/cedar rack legs descending to y = 14
    for lx in (2, 10, 20, 28):
        for y in range(9, 15):
            c.set(lx, y, wd[0] if y == 14 else cd[4])
            c.set(lx + 1, y, wd[0] if y == 14 else wd[2])

    # --- JAR 1 (Left, x = 3..9, y = 1..13): Plump sun-baked terracotta water amphora ---
    j1_spans = {
        1: (5, 7),
        2: (4, 8),
        3: (4, 8),
        4: (5, 7),
        5: (4, 8),
        6: (3, 9),
        7: (3, 9),
        8: (3, 9),
        9: (3, 9),
        10: (3, 9),
        11: (4, 8),
        12: (5, 7),
    }
    for y, (x0, x1) in j1_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, br[1] if y > 4 else br[2])
            elif x == x1:
                c.set(x, y, br[0])
            else:
                t = (x - x0) / max(1, (x1 - x0))
                if y == 7:
                    c.set(x, y, cr[4] if (x % 2 == 1) else br[2])
                elif t < 0.4:
                    c.set(x, y, ak[6] if y in (5, 6, 8) else br[5])
                elif t < 0.72:
                    c.set(x, y, br[4])
                else:
                    c.set(x, y, br[2])
    # Jar 1 3/4 elliptical open rim filled with cool oasis water
    c.hline(5, 7, 1, ak[6])
    c.set(4, 2, ak[7])
    c.set(5, 2, gl[5])
    c.set(6, 2, gl[2])
    c.set(7, 2, br[3])
    c.set(8, 2, br[1])
    c.set(4, 3, br[4])
    c.hline(5, 7, 3, ak[6])
    c.set(8, 3, br[1])

    # --- JAR 2 (Center, x = 12..19, y = 1..13): Glazed turquoise-shoulder cooling jar with brass dome lid ---
    j2_spans = {
        3: (14, 17),
        4: (14, 17),
        5: (13, 18),
        6: (12, 19),
        7: (12, 19),
        8: (12, 19),
        9: (12, 19),
        10: (12, 19),
        11: (13, 18),
        12: (14, 17),
    }
    for y, (x0, x1) in j2_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, cr[1] if y >= 8 else tl[1])
            elif x == x1:
                c.set(x, y, wd[1] if y >= 8 else tl[0])
            else:
                t = (x - x0) / max(1, (x1 - x0))
                if y <= 7:  # Rich turquoise glaze on upper belly & neck
                    c.set(x, y, tl[4] if t < 0.4 else (tl[3] if t < 0.75 else tl[1]))
                else:  # Porous unglazed sandstone lower body
                    c.set(x, y, cr[5] if t < 0.4 else (cr[4] if t < 0.75 else cr[2]))
    # Snug 3/4 hammered-brass domed stopper lid with tiny finial knob (y = 1..3 — zero hat silhouette!)
    c.hline(15, 16, 1, yl[5])
    c.set(14, 2, yl[4])
    c.set(15, 2, yl[5])
    c.set(16, 2, yl[3])
    c.set(17, 2, yl[2])
    c.set(13, 3, tl[3])
    c.hline(14, 17, 3, yl[3])
    c.set(14, 3, yl[4])
    c.set(18, 3, tl[1])

    # --- JAR 3 (Right, x = 21..28, y = 1..13): Ochre-terracotta handled water ewer ---
    j3_spans = {
        2: (23, 26),
        3: (22, 27),
        4: (23, 26),
        5: (23, 26),
        6: (22, 27),
        7: (21, 27),
        8: (21, 28),
        9: (21, 28),
        10: (21, 28),
        11: (22, 27),
        12: (23, 26),
    }
    for y, (x0, x1) in j3_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, rt[2])
            elif x == x1:
                c.set(x, y, rt[0])
            else:
                t = (x - x0) / max(1, (x1 - x0))
                c.set(
                    x,
                    y,
                    rt[6]
                    if (t < 0.35 and y in (6, 7))
                    else (rt[5] if t < 0.45 else (rt[4] if t < 0.75 else rt[2])),
                )
    c.hline(23, 26, 1, rt[5])
    c.set(22, 2, rt[6])
    c.set(23, 2, gl[4])
    c.set(24, 2, gl[2])
    c.set(25, 2, rt[1])
    c.set(26, 2, rt[3])
    c.set(22, 3, rt[4])
    c.hline(23, 26, 3, rt[5])
    c.set(27, 3, rt[2])
    # Curved clay handle on right shoulder (x = 27..29, y = 4..8)
    c.set(27, 4, rt[4])
    c.set(28, 4, rt[5])
    c.set(29, 5, rt[4])
    c.set(29, 6, rt[3])
    c.set(29, 7, rt[2])
    c.set(28, 8, rt[1])

    # Front wooden rack collar beam wrapping IN FRONT of the three jar bellies (y = 9..10)!
    c.hline(1, 29, 9, cd[5])
    c.hline(1, 29, 10, wd[3])
    c.set(1, 7, wd[2])
    c.set(1, 8, cd[4])
    c.set(1, 9, wd[1])
    c.set(1, 10, wd[0])
    c.set(29, 9, wd[1])
    c.set(29, 10, wd[0])
    # Hemp rope lashings at each leg joint
    for lx in (2, 10, 20, 28):
        c.set(lx, 9, st[4])
        c.set(lx + 1, 9, st[3])
        c.set(lx, 10, st[2])
        c.set(lx + 1, 10, wd[1])

    c.save("de-jars-rack")


# ---------------------------------------------------------------------------
# 3. de-parasol-reed (32x32) - 갈대 차양(그늘막)
# ---------------------------------------------------------------------------
def make_parasol_reed(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    st = R["straw"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    sn = R["stone"]
    rd = R["red"]
    ink = R["ink"]

    # Cool oasis ground cast shadow ellipse (shifted slightly down-right for upper-left sun)
    for y in range(24, 31):
        for x in range(4, 30):
            dx = (x - 16.8) / 11.8
            dy = (y - 27.2) / 3.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.82 and (x * 3 + y) % 2 == 1:
                    continue
                c.set(x, y, ink[0])

    # Weighted carved sandstone umbrella collar base centered at x = 11..20, y = 24..29
    c.hline(13, 18, 24, sn[1])
    c.set(12, 25, sn[1])
    c.hline(13, 18, 25, cr[5])
    c.set(17, 25, cr[4])
    c.set(18, 25, cr[3])
    c.set(19, 25, sn[1])

    c.set(11, 26, sn[1])
    c.hline(12, 19, 26, cr[4])
    c.set(12, 26, cr[5])
    c.set(18, 26, sn[4])
    c.set(19, 26, sn[2])
    c.set(20, 26, sn[0])

    for y in (27, 28):
        c.set(11, y, sn[0])
        c.set(12, y, cr[3])
        c.set(13, y, cr[3])
        c.set(14, y, sn[4])
        c.set(15, y, sn[4])
        c.set(16, y, sn[3])
        c.set(17, y, sn[2])
        c.set(18, y, sn[2])
        c.set(19, y, sn[1])
        c.set(20, y, sn[0])
    c.hline(12, 19, 27, st[3])
    c.set(13, 27, st[4])
    c.set(18, 27, st[1])
    c.hline(12, 19, 29, sn[0])

    # Sturdy cedar central pole dead-centered in the stone socket (x = 14..17, y = 16..25)
    c.hline(14, 17, 25, wd[0])  # snug dark pole socket inside stone collar top
    for y in range(16, 25):
        if y <= 19:
            c.set(14, y, wd[0])
            c.set(15, y, wd[1])
            c.set(16, y, wd[0])
            c.set(17, y, wd[0])
        else:
            c.set(14, y, wd[1])
            c.set(15, y, cd[4])
            c.set(16, y, cd[2])
            c.set(17, y, wd[0])

    # Under-canopy dark interior rim & radial wooden ribs visible beneath south eaves (y = 15..18)
    for y in range(15, 19):
        for x in range(4, 28):
            dx = (x - 15.5) / 12.5
            dy = (y - 14.5) / 3.8
            if dx * dx + dy * dy <= 1.0:
                c.set(x, y, wd[0] if y >= 17 else st[0])
    for rx in (8, 12, 19, 23):
        c.set(rx, 16, wd[2])
        c.set(rx, 17, wd[1])

    # Broad 3/4 conical woven-reed & palm-thatch canopy (x = 1..30, y = 3..17)
    apex_x, apex_y = 15.5, 6.8
    for y in range(3, 18):
        for x in range(1, 31):
            nx = (x - 15.5) / 14.5
            ny = (y - 10.2) / 7.2
            r2 = nx * nx + ny * ny
            if r2 > 1.03:
                continue
            ang = math.atan2((y - apex_y) * 1.55, x - apex_x)
            dist_apex = math.hypot(x - apex_x, (y - apex_y) * 1.55)
            spoke = int(round((ang + math.pi) / (math.pi / 9))) % 18

            light = -(x - 15.5) * 0.045 - (y - 9.5) * 0.065
            # Natural braided hemp binding hoops (clean organic brown twine, no noisy red dots)
            is_twine = (5.0 <= dist_apex <= 5.7) or (9.5 <= dist_apex <= 10.2)

            if r2 > 0.88:
                if y < 9:
                    c.set(x, y, st[1] if x > 16 else st[2])
                else:
                    c.set(x, y, st[4] if (spoke % 2 == 0 and x < 20) else st[2])
            elif is_twine:
                c.set(x, y, cd[2] if (light > 0 and spoke % 2 == 0) else cd[1])
            else:
                rib_bump = 0.16 if (spoke % 2 == 0) else -0.14
                grain = 0.08 if ((x + y) % 3 == 0) else 0.0
                v = 0.52 + light + rib_bump + grain
                if v > 0.82:
                    col = cr[5] if (x + y) % 2 == 0 else st[5]
                elif v > 0.62:
                    col = st[4]
                elif v > 0.44:
                    col = st[3]
                elif v > 0.28:
                    col = st[2]
                else:
                    col = st[1]
                c.set(x, y, col)

    # Hand-sculpted ragged reed fringe hanging down along the south front eave
    fringe_x = [
        (3, 14), (4, 15), (5, 16), (6, 15), (7, 17), (8, 16), (9, 18),
        (10, 17), (11, 18), (12, 17), (13, 19), (14, 18), (15, 19),
        (16, 18), (17, 19), (18, 17), (19, 18), (20, 17), (21, 18),
        (22, 16), (23, 17), (24, 16), (25, 17), (26, 15), (27, 16), (28, 14),
    ]
    for fx, fy in fringe_x:
        c.set(fx, fy - 1, st[4] if fx < 17 else st[3])
        c.set(fx, fy, st[3] if fx < 15 else st[1])
        if fy >= 17:
            c.set(fx, fy + 1, wd[0])

    # Bundled reed crown knot & crimson-cord collar at top apex (x = 13..18, y = 1..5)
    c.hline(14, 17, 1, st[2])
    c.set(14, 2, st[5])
    c.set(15, 2, cr[5])
    c.set(16, 2, st[4])
    c.set(17, 2, st[2])
    c.set(13, 3, st[2])
    c.set(14, 3, st[5])
    c.set(15, 3, st[4])
    c.set(16, 3, st[3])
    c.set(17, 3, st[2])
    c.set(18, 3, st[1])
    c.hline(13, 18, 4, rd[3])
    c.set(14, 4, rd[4])
    c.set(17, 4, rd[1])
    c.hline(14, 17, 5, st[4])

    c.save("de-parasol-reed")


# ---------------------------------------------------------------------------
# 4. de-rug-blue (32x32) - 펼친 청색 메달리온 양탄자
# ---------------------------------------------------------------------------
def make_rug_blue(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    yl = R["yellow"]
    cr = R["cream"]
    st = R["straw"]
    rd = R["red"]
    ink = R["ink"]

    # Foreshortened 3/4 palace carpet body: x = 3..28 (26px wide), y = 4..27 (24px tall)
    # 1px dark wool pile thickness at south edge y = 28 + subtle ground contact shadow
    c.hline(3, 28, 28, nv[0])
    for x in range(4, 28, 2):
        c.set(x, 28, ink[0])

    # Knotted ivory wool tassel fringes on left (x = 1..2) and right (x = 29..30) loom ends
    for y in range(5, 27):
        if y % 2 == 1:
            c.set(1, y, cr[5])
            c.set(2, y, cr[4])
            c.set(29, y, cr[4])
            c.set(30, y, cr[3])
        else:
            c.set(2, y, st[2])
            c.set(29, y, st[2])

    # Base woven royal-blue wool field with subtle directional wool sheen
    for y in range(4, 28):
        for x in range(3, 29):
            sheen = (x + y) < 29
            weave = (x * 3 + y * 5) % 5 == 0
            if sheen:
                c.set(x, y, bl[3] if not weave else bl[2])
            else:
                c.set(x, y, bl[2] if not weave else nv[2])

    # Outer deep-lapis selvedge (x = 3,28 and y = 4,27)
    c.hline(3, 28, 4, nv[2])
    c.hline(3, 28, 27, nv[1])
    c.vline(3, 4, 27, nv[2])
    c.vline(28, 4, 27, nv[1])

    # Smooth golden-ochre outer guard line (x = 4,27 and y = 5,26)
    c.hline(4, 27, 5, yl[3])
    c.hline(4, 27, 26, yl[2])
    c.vline(4, 5, 26, yl[3])
    c.vline(27, 5, 26, yl[2])

    # Calm, authentic midnight-navy Persian floral border band (inset 2: y = 6..7 / 24..25, x = 5..6 / 25..26)
    for y in range(6, 26):
        for x in range(5, 27):
            if 7 <= x <= 24 and 8 <= y <= 23:
                continue
            c.set(x, y, nv[1])
    # Delicate spaced turquoise & ivory rosette knots every 4px along the navy border
    for bx in range(8, 25, 4):
        c.set(bx, 6, tl[3])
        c.set(bx + 1, 6, cr[4])
        c.set(bx, 7, cr[4])
        c.set(bx + 1, 7, tl[2])

        c.set(bx, 24, tl[3])
        c.set(bx + 1, 24, cr[4])
        c.set(bx, 25, cr[3])
        c.set(bx + 1, 25, tl[2])
    for by in range(9, 23, 4):
        c.set(5, by, tl[3])
        c.set(6, by, cr[4])
        c.set(5, by + 1, cr[4])
        c.set(6, by + 1, tl[2])

        c.set(25, by, cr[4])
        c.set(26, by, tl[2])
        c.set(25, by + 1, tl[2])
        c.set(26, by + 1, cr[3])

    # Four corner ruby-and-gold rosette squares in the border
    for cx, cy in ((5, 6), (25, 6), (5, 24), (25, 24)):
        c.set(cx, cy, yl[4])
        c.set(cx + 1, cy, rd[3])
        c.set(cx, cy + 1, rd[3])
        c.set(cx + 1, cy + 1, yl[3])

    # Soft inner turquoise-blue guard piping framing the royal-blue field (x = 7,24 and y = 8,23)
    c.hline(7, 24, 8, tl[2])
    c.hline(7, 24, 23, tl[2])
    c.vline(7, 8, 23, tl[2])
    c.vline(24, 8, 23, tl[2])

    # Four ivory & gold corner spandrels inside the royal-blue field
    for ox, oy in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2)):
        col_nw = cr[5] if (ox + oy <= 1) else yl[3]
        col_se = cr[4] if (ox + oy <= 1) else yl[2]
        c.set(8 + ox, 9 + oy, col_nw)
        c.set(23 - ox, 9 + oy, col_nw)
        c.set(8 + ox, 22 - oy, col_se)
        c.set(23 - ox, 22 - oy, col_se)

    # Grand symmetric 8-pointed Arabesque star medallion in center (cx = 15.5, cy = 15.5)
    for dy in range(0, 6):
        for dx in range(0, 7):
            m = dx + dy
            mx = max(dx, dy)
            col = None
            if m <= 1:
                col = rd[4] if m == 0 else yl[5]
            elif m == 2:
                col = cr[6]
            elif m <= 4 and mx <= 3:
                col = tl[4] if (dx == dy or dx == 0 or dy == 0) else tl[2]
            elif (m == 5 and mx <= 4) or (dx == 0 and dy == 5) or (dy == 0 and dx == 5):
                col = yl[4]
            elif dy == 0 and dx == 6:
                col = cr[5]  # east/west pendant pearls
            if col is not None:
                c.set(15 - dx, 15 - dy, col)
                c.set(16 + dx, 15 - dy, col)
                c_se = yl[3] if col == yl[4] else (tl[3] if col == tl[4] else col)
                c.set(15 - dx, 16 + dy, c_se)
                c.set(16 + dx, 16 + dy, c_se)

    c.save("de-rug-blue")


# ---------------------------------------------------------------------------
# 5. de-rug-red (32x16) - 펼친 붉은 양탄자
# ---------------------------------------------------------------------------
def make_rug_red(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 16)
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]
    yl = R["yellow"]
    tl = R["teal"]
    cr = R["cream"]
    st = R["straw"]
    ink = R["ink"]

    # Runner body x = 3..28, y = 2..13, with 1px dark woven front thickness at y = 14
    c.hline(3, 28, 14, mp[0])
    for x in range(4, 28, 2):
        c.set(x, 14, ink[0])

    # Knotted cream/straw fringe tassels on left (x = 0..2) and right (x = 29..31) ends
    for y in range(3, 14):
        if y % 2 == 1:
            c.set(0, y, cr[5])
            c.set(1, y, cr[5])
            c.set(2, y, st[4])
            c.set(29, y, st[4])
            c.set(30, y, cr[4])
            c.set(31, y, cr[3])
        else:
            c.set(2, y, st[2])
            c.set(29, y, st[2])

    # Rich crimson / madder wool field (x = 3..28, y = 2..13)
    for y in range(2, 14):
        for x in range(3, 29):
            lit = (x + y * 2) < 36
            slub = (x * 5 + y * 3) % 5 == 0
            if lit:
                c.set(x, y, rd[3] if not slub else rd[2])
            else:
                c.set(x, y, mp[3] if not slub else mp[2])

    # Outer dark madder selvedge (y = 2, 13 and x = 3, 28)
    c.hline(3, 28, 2, mp[1])
    c.hline(3, 28, 13, mp[0])
    c.vline(3, 2, 13, mp[1])
    c.vline(28, 2, 13, mp[0])

    # Cohesive warm golden-ochre guard frame with spaced indigo corner/interval knots (no zipper noise!)
    c.hline(4, 27, 3, yl[3])
    c.hline(4, 27, 12, yl[2])
    c.vline(4, 3, 12, yl[3])
    c.vline(27, 3, 12, yl[2])
    for kx in range(6, 27, 4):
        c.set(kx, 3, nv[1])
        c.set(kx, 12, nv[1])

    # Three linked tribal kilim diamond medallions across runner (y = 4..11)
    def draw_kilim_lozenge(cx_l: int, cx_r: int, core_col, ring_col, rim_col) -> None:
        for dy in range(0, 4):
            max_dx = 3 - dy
            for dx in range(0, max_dx + 1):
                if dx == 0 and dy == 0:
                    col = core_col
                elif dx + dy <= 1:
                    col = ring_col
                elif dx + dy == 2:
                    col = cr[5]
                else:
                    col = rim_col
                c.set(cx_l - dx, 7 - dy, col)
                c.set(cx_r + dx, 7 - dy, col)
                c.set(cx_l - dx, 8 + dy, col)
                c.set(cx_r + dx, 8 + dy, col)

    draw_kilim_lozenge(9, 9, yl[5], tl[3], nv[1])
    draw_kilim_lozenge(22, 22, yl[5], tl[3], nv[1])
    draw_kilim_lozenge(15, 16, rd[4], yl[4], tl[3])

    # Golden links & subtle ivory weavers' stars
    for lx in (12, 19):
        c.set(lx, 7, yl[4])
        c.set(lx, 8, yl[3])
    for sx in (6, 25):
        c.set(sx, 5, cr[4])
        c.set(sx, 10, cr[4])

    c.save("de-rug-red")


# ---------------------------------------------------------------------------
# 6. de-sacks-spice (16x16) - 열린 향신료 자루
# ---------------------------------------------------------------------------
def make_sacks_spice(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 16)
    st = R["straw"]
    so = R["soil"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    ink = R["ink"]

    # Ground contact shadow under double-sack cluster
    c.hline(2, 14, 14, ink[0])
    c.hline(6, 14, 15, ink[0])

    # --- SACK 1 (Back-left taller open burlap sack: x = 1..10, y = 1..13) ---
    s1_belly = {
        5: (2, 9),
        6: (1, 10),
        7: (1, 10),
        8: (1, 10),
        9: (1, 10),
        10: (1, 10),
        11: (1, 10),
        12: (2, 9),
        13: (2, 8),
    }
    for y, (x0, x1) in s1_belly.items():
        for x in range(x0, x1 + 1):
            if x == x0 and y == 13:
                c.set(x, y, st[3])  # tied/folded bottom burlap ear!
            elif x == x0:
                c.set(x, y, so[1])
            elif x == x1 or y == 13:
                c.set(x, y, so[0])
            else:
                if x <= 4 and y <= 10:
                    c.set(x, y, st[4])
                elif x <= 6:
                    c.set(x, y, st[3])
                else:
                    c.set(x, y, so[3])
    # Natural diagonal burlap fold shadow on Sack 1
    c.set(3, 10, st[2])
    c.set(4, 11, so[3])
    c.set(5, 11, so[3])

    # Rolled-down thick burlap cuff on Sack 1 (y = 3..6)
    c.hline(2, 9, 3, so[2])
    c.set(1, 4, so[2])
    c.set(2, 4, st[5])
    c.set(8, 4, st[3])
    c.set(9, 4, so[2])
    c.set(1, 5, so[1])
    c.hline(2, 8, 5, st[4])
    c.set(7, 5, st[3])
    c.set(8, 5, so[3])
    c.set(9, 5, so[1])
    c.hline(2, 8, 6, so[2])

    # Conical mound of golden turmeric / saffron + tiny wooden spice scoop (y = 1..4)
    c.hline(5, 6, 1, yl[5])
    c.set(4, 2, yl[5])
    c.set(5, 2, yl[4])
    c.set(6, 2, yl[3])
    c.set(7, 2, og[3])
    c.set(3, 3, yl[4])
    c.set(4, 3, yl[4])
    c.set(5, 3, yl[3])
    c.set(6, 3, og[4])
    c.set(7, 3, og[3])
    c.set(8, 3, og[2])
    c.hline(3, 8, 4, og[3])
    c.set(4, 4, yl[4])
    c.set(5, 4, yl[3])
    c.set(2, 1, cd[6])
    c.set(3, 2, cd[4])

    # --- SACK 2 (Front-right lower overlapping spice sack with crimson sumac/paprika: x = 6..14, y = 5..14) ---
    s2_belly = {
        8: (7, 13),
        9: (6, 14),
        10: (6, 14),
        11: (6, 14),
        12: (6, 14),
        13: (7, 14),
        14: (8, 13),
    }
    for y, (x0, x1) in s2_belly.items():
        for x in range(x0, x1 + 1):
            if x == 14 and y == 13:
                c.set(x, y, so[2])  # plump burlap corner ear
            elif x == x0 or x == x1 or y == 14:
                c.set(x, y, so[0])
            else:
                # Smooth plump spherical burlap shading (no isolated eye-dot in center!)
                if x + y <= 18:
                    c.set(x, y, st[4])
                elif x + y <= 21:
                    c.set(x, y, st[3])
                elif x <= 11:
                    c.set(x, y, st[2])
                else:
                    c.set(x, y, so[2])

    # Rolled burlap collar on Sack 2 (y = 7..9)
    c.set(6, 7, so[1])
    c.set(7, 7, st[4])
    c.set(13, 7, st[2])
    c.set(14, 7, so[0])
    c.set(6, 8, so[1])
    c.hline(7, 13, 8, st[4])
    c.set(11, 8, st[3])
    c.set(12, 8, so[3])
    c.set(13, 8, so[2])
    c.hline(7, 13, 9, so[2])

    # Vivid crimson sumac / paprika cone heaped in Sack 2 (x = 8..12, y = 5..7)
    c.hline(9, 11, 5, rd[4])
    c.set(11, 5, rd[3])
    c.set(8, 6, rd[4])
    c.set(9, 6, rd[3])
    c.set(10, 6, rd[3])
    c.set(11, 6, mp[3])
    c.set(12, 6, mp[2])
    c.set(8, 7, rd[3])
    c.set(9, 7, rd[3])
    c.set(10, 7, mp[3])
    c.set(11, 7, mp[2])
    c.set(12, 7, mp[1])

    c.save("de-sacks-spice")


# ---------------------------------------------------------------------------
# 7. de-shaduf (32x48) - 두레박 장대(샤두프)
# ---------------------------------------------------------------------------
def make_shaduf(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 48)
    cd = R["cedar"]
    wd = R["wood"]
    so = R["soil"]
    cr = R["cream"]
    sn = R["stone"]
    st = R["straw"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    yl = R["yellow"]
    ms = R["moss"]
    ink = R["ink"]

    # 1. Ground contact shadows
    for x in range(4, 17):
        c.set(x, 45, ink[0])
        if 5 <= x <= 16:
            c.set(x, 46, ink[0])
    # Projected small drop-shadow directly beneath the suspended left counterweight boulder
    c.hline(2, 6, 43, ink[0])
    c.hline(3, 5, 44, ink[0])
    # Right well-basin ground shadow
    c.hline(18, 30, 45, ink[0])
    c.hline(19, 29, 46, ink[0])

    # 2. Left Mud-Brick & Sandstone Fulcrum Plinth (x = 5..16, y = 35..45)
    for y in range(35, 39):
        x0 = 6 if y == 35 else 5
        x1 = 15 if y == 35 else 16
        for x in range(x0, x1 + 1):
            if y == 35 or x == x0 or x == x1:
                c.set(x, y, so[1] if x > 11 else so[2])
            else:
                c.set(x, y, cr[4] if (x + y < 47) else so[5])
    c.hline(5, 16, 39, cr[5])
    c.set(5, 39, so[1])
    c.set(16, 39, so[0])
    for y in range(40, 45):
        for x in range(5, 17):
            if x == 5:
                c.set(x, y, so[1])
            elif x == 16 or y == 44:
                c.set(x, y, so[0])
            elif y == 42:
                c.set(x, y, so[1])
            elif (y < 42 and x == 10) or (y > 42 and x in (8, 13)):
                c.set(x, y, so[1])
            else:
                c.set(x, y, so[4] if x < 11 else so[3])
    c.set(16, 43, ms[2])
    c.set(17, 44, ms[3])

    # 3. Right Oasis Sandstone Well-Head / Irrigation Catch-Basin (x = 17..30, y = 35..45)
    well_top = {
        35: (20, 27),
        36: (18, 29),
        37: (17, 30),
        38: (17, 30),
        39: (17, 30),
        40: (18, 29),
        41: (20, 27),
    }
    for x in range(17, 31):
        ys = [y for y, (x0, x1) in well_top.items() if x0 <= x <= x1]
        if not ys:
            continue
        yb = max(ys)
        for y in range(yb + 1, min(46, yb + 5)):
            if x in (17, 30) or y == min(45, yb + 4):
                c.set(x, y, sn[0])
            elif x in (21, 26) and y < 44:
                c.set(x, y, sn[1])
            elif x < 23:
                c.set(x, y, cr[3] if y == yb + 1 else sn[4])
            else:
                c.set(x, y, sn[3] if y == yb + 1 else sn[2])

    for y, (x0, x1) in well_top.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (35, 41):
                if y == 41 and 21 <= x <= 26:
                    c.set(x, y, cr[5])
                else:
                    c.set(x, y, sn[1] if (x > 24 or y >= 40) else cr[1])
            else:
                in_water = (20 <= x <= 27 and 37 <= y <= 39) or (21 <= x <= 26 and y == 40)
                if not in_water:
                    c.set(x, y, cr[5] if x < 24 else cr[3])
                else:
                    if y == 37:
                        c.set(x, y, sn[2])
                    else:
                        c.set(x, y, gl[5] if (x, y) in ((23, 38), (25, 39)) else tl[3])
    c.set(24, 38, wh[6])
    c.set(23, 39, gl[6])
    c.set(25, 38, gl[6])

    # 4. Twin Forked Cedar Timber Uprights on Plinth (3/4 depth pair)
    for y in range(14, 37):
        c.set(12, y, cd[3])
        c.set(13, y, wd[1])
    c.hline(12, 13, 13, cd[4])

    for i in range(5):
        c.set(7 + i, 36 - i, cd[3])
        c.set(7 + i, 37 - i, wd[1])

    c.hline(9, 13, 26, cd[4])
    c.hline(9, 13, 27, wd[2])

    # 5. Long Diagonal Cedar Sweep Pole / Boom from tail (x = 3, y = 21) through Pivot (11, 16) to High Tip (27, 3)
    for x in range(3, 28):
        yf = 21.0 - (x - 3) * (18.0 / 24.0)
        y0 = int(round(yf))
        c.set(x, y0 - 1, wd[1] if x > 14 else wd[2])
        c.set(x, y0, cd[6] if x < 18 else cd[5])
        c.set(x, y0 + 1, cd[3])
        c.set(x, y0 + 2, wd[0])
    c.set(27, 2, cd[5])
    c.set(28, 3, cd[4])
    c.set(28, 4, wd[1])

    # Taut rope sling hanging DOWN from the lower-left pole tail (x = 3..5, y = 21..25) to counterweight!
    c.set(3, 20, st[5])
    c.set(4, 20, st[4])
    for ry in range(21, 26):
        c.set(3, ry, st[4])
        c.set(4, ry, so[1])

    # Heavy Mud-and-Stone Counterweight Boulder suspended clearly below the pole tail (x = 1..6, y = 25..32)
    cw_spans = {
        25: (2, 5),
        26: (1, 6),
        27: (1, 6),
        28: (1, 6),
        29: (1, 6),
        30: (2, 5),
    }
    for y, (x0, x1) in cw_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (25, 30):
                c.set(x, y, so[0] if (x >= 4 or y >= 29) else so[1])
            else:
                c.set(x, y, so[4] if (x + y < 31) else (so[3] if x < 4 else so[2]))
    # Crisscrossed hemp rope harness binding the counterweight stone
    for rx, ry in ((2, 26), (3, 27), (4, 28), (2, 29), (3, 28), (4, 27)):
        c.set(rx, ry, st[4] if rx <= 3 else st[2])

    # Front-left post rising IN FRONT of the sweep pole at the Y-fork (x = 9..11, y = 15..38)
    for y in range(15, 39):
        c.set(9, y, wd[1])
        c.set(10, y, cd[5] if y < 34 else cd[4])
        c.set(11, y, wd[2])
    c.hline(9, 11, 14, cd[6])
    c.set(9, 14, wd[2])

    # Hemp rope lashing & pivot axle pin at the fulcrum fork (x = 10..13, y = 16..18)
    for y in range(16, 19):
        for x in range(10, 13):
            c.set(x, y, st[4] if (x + y) % 2 == 0 else st[2])
    c.set(11, 17, yl[4])

    # 6. Taut Braided Rope & Suspended Brimming Water Bucket (x = 21..28, y = 4..34)
    c.set(24, 4, st[5])
    c.set(25, 4, st[4])
    c.set(25, 5, st[3])
    c.set(24, 5, st[4])
    for y in range(6, 25):
        c.set(24, y, st[4] if y % 2 == 0 else st[3])
        c.set(25, y, so[1])

    c.set(23, 25, st[4])
    c.set(22, 26, st[3])
    c.set(26, 25, st[2])
    c.set(27, 26, so[1])

    # Wooden stave water bucket ("두레박", x = 21..28, y = 26..33)
    c.hline(22, 27, 26, wd[2])
    c.set(21, 27, wd[2])
    c.set(22, 27, cd[5])
    c.set(23, 27, gl[6])
    c.set(24, 27, gl[5])
    c.set(25, 27, tl[3])
    c.set(26, 27, gl[4])
    c.set(27, 27, cd[3])
    c.set(28, 27, wd[0])

    c.set(21, 28, wd[1])
    c.hline(22, 27, 28, cd[5])
    c.set(26, 28, cd[3])
    c.set(27, 28, wd[2])
    c.set(28, 28, wd[0])

    for y in range(29, 34):
        x0 = 21 if y <= 31 else 22
        x1 = 28 if y <= 31 else 27
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, wd[1])
            elif x == x1 or y == 33:
                c.set(x, y, wd[0])
            elif y in (29, 32):
                c.set(x, y, yl[4] if x <= 24 else yl[2])
            else:
                c.set(
                    x,
                    y,
                    cd[5] if x == 22 else (cd[4] if x <= 24 else (cd[2] if x == 25 else wd[2])),
                )

    c.set(23, 35, wh[6])
    c.set(25, 34, gl[5])
    c.set(24, 36, gl[6])

    c.save("de-shaduf")


# ---------------------------------------------------------------------------
# 8. de-signpost (16x32) - 이정표(무늬 없는 판)
# ---------------------------------------------------------------------------
def make_signpost(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 32)
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    sn = R["stone"]
    ms = R["moss"]
    ink = R["ink"]

    # Ground contact shadow beneath desert stone cairn (y = 29..30)
    c.hline(3, 14, 29, ink[0])
    c.hline(4, 13, 30, ink[0])

    # Back-side desert stones behind post base (y = 23..27)
    for y in range(23, 28):
        for x in range(3, 13):
            if (x - 7.5) ** 2 / 22.0 + (y - 25.5) ** 2 / 7.0 <= 1.0:
                c.set(x, y, sn[2] if x > 7 else cr[3])

    # Vertical hand-hewn cedar signpost pillar (x = 5..8, y = 2..27)
    for y in range(4, 28):
        c.set(5, y, wd[1])
        c.set(6, y, cd[5])
        c.set(7, y, cd[3])
        c.set(8, y, wd[0])
    # 3/4 bevelled square wood end-grain cap on top of post (y = 2..4)
    c.hline(6, 7, 2, wd[2])
    c.set(5, 3, wd[2])
    c.set(6, 3, cr[5])
    c.set(7, 3, cd[6])
    c.set(8, 3, wd[1])
    c.set(6, 4, cd[6])
    c.set(7, 4, cd[5])

    # Front wedged sandstone boulders & cobbles anchoring the post base (y = 24..29)
    c.hline(3, 5, 25, cr[5])
    c.set(2, 26, sn[2])
    c.set(3, 26, cr[4])
    c.set(4, 26, cr[4])
    c.set(5, 26, sn[4])
    c.set(6, 26, sn[2])
    c.set(2, 27, sn[1])
    c.set(3, 27, cr[3])
    c.set(4, 27, sn[4])
    c.set(5, 27, sn[3])
    c.set(6, 27, sn[1])
    c.hline(3, 6, 28, sn[1])

    c.hline(8, 11, 24, cr[5])
    c.set(7, 25, sn[2])
    c.hline(8, 11, 25, cr[4])
    c.set(12, 25, sn[3])
    for y in (26, 27, 28):
        c.set(7, y, sn[1])
        c.set(8, y, cr[3] if y == 26 else sn[4])
        c.set(9, y, sn[4] if y == 26 else sn[3])
        c.set(10, y, sn[3])
        c.set(11, y, sn[2])
        c.set(12, y, sn[1])
        if y >= 27:
            c.set(13, y, sn[0])
    c.set(2, 28, ms[2])
    c.set(1, 27, ms[3])

    # Cast shadow of directional board onto vertical post below it (y = 15..16)
    c.set(6, 15, wd[1])
    c.set(7, 15, wd[0])
    c.set(6, 16, cd[3])
    c.set(7, 16, wd[1])

    # Blank Directional Arrow Plank ("무늬 없는 판": 100% unpatterned smooth sun-bleached cedar!)
    # 3/4 Top thickness plane of the wooden plank (y = 7..8: crisp sunlit 2px top ledge)
    c.hline(2, 11, 7, wd[2])
    c.set(1, 8, wd[2])
    c.hline(2, 11, 8, cd[6])
    c.set(10, 8, cd[5])
    c.set(11, 8, cd[5])
    c.set(12, 8, wd[2])

    # Clean blank wooden arrow-plank front face (y = 9..14: zero marks, dots, or letters!)
    board_spans = {
        9: (1, 12),
        10: (2, 13),
        11: (1, 14),
        12: (1, 13),
        13: (1, 12),
        14: (2, 11),
    }
    for y, (x0, x1) in board_spans.items():
        for x in range(x0, x1 + 1):
            if y == 14:
                c.set(x, y, wd[0])
            elif x == x0:
                c.set(x, y, wd[1])
            elif x == x1:
                c.set(x, y, wd[0] if y >= 11 else cd[5])
            else:
                if y == 9:
                    c.set(x, y, cd[5] if x < 9 else cd[4])
                elif y <= 11:
                    c.set(x, y, cd[4] if x < 11 else cd[3])
                else:
                    c.set(x, y, cd[3] if x < 10 else cd[2])

    c.save("de-signpost")


# ---------------------------------------------------------------------------
# 9. de-stele (16x32) - 비석(무늬 띠, 글자 없음)
# ---------------------------------------------------------------------------
def make_stele(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 32)
    cr = R["cream"]
    sn = R["stone"]
    tl = R["teal"]
    yl = R["yellow"]
    rt = R["rooftile"]
    ink = R["ink"]

    # Ground contact shadow (y = 29..30)
    c.hline(2, 14, 29, ink[0])
    c.hline(3, 14, 30, ink[0])

    # Stepped Carved Sandstone Pedestal Base (x = 1..14, y = 22..29)
    ped_top = {
        22: (3, 12),
        23: (2, 13),
        24: (1, 14),
        25: (1, 14),
    }
    for y, (x0, x1) in ped_top.items():
        for x in range(x0, x1 + 1):
            if y == 22 or x == x0:
                c.set(x, y, cr[1])
            elif x == x1:
                c.set(x, y, sn[1])
            else:
                c.set(x, y, cr[5] if x < 10 else cr[4])
    c.hline(2, 13, 25, cr[6])
    c.set(11, 25, cr[4])
    c.set(12, 25, cr[4])
    c.set(13, 25, sn[4])
    for y in range(26, 30):
        for x in range(1, 15):
            if x == 1:
                c.set(x, y, sn[1])
            elif x == 14 or y == 29:
                c.set(x, y, sn[0])
            elif y == 26:
                c.set(x, y, cr[1] if x < 10 else sn[2])
            elif x in (5, 10):
                c.set(x, y, sn[2])
            else:
                c.set(x, y, cr[3] if x < 9 else sn[3])

    # Ancient Stepped-Crown Sandstone Monolith (x = 2..13, y = 2..24)
    # Unmistakable 3/4 stone depth: 4px deep sunlit top crown (y = 2..5) + front brow edge (y = 6) + front slab (y = 7..24)
    slab_spans: dict[int, tuple[int, int]] = {
        2: (5, 10),
        3: (3, 12),
        4: (3, 12),
        5: (3, 12),
        6: (3, 12),
    }
    for y in range(7, 25):
        if y in (16, 17):
            slab_spans[y] = (3, 11)  # ancient weathered notch on right edge
        else:
            slab_spans[y] = (3, 12)

    for y, (x0, x1) in slab_spans.items():
        for x in range(x0, x1 + 1):
            if y == 2 or (y == 3 and x in (3, 12)):
                c.set(x, y, cr[1] if x <= 9 else sn[1])
            elif x == x0:
                c.set(x, y, cr[1])
            elif x == x1:
                c.set(x, y, sn[0] if y >= 14 else sn[1])
            elif y == 24:
                c.set(x, y, sn[1])
            elif y <= 5:
                # 3/4 Sunlit horizontal/arched stone top thickness plane!
                c.set(x, y, cr[6] if x <= 8 else cr[5])
            elif y == 6:
                # Crisp 1px front brow highlight separating top surface from vertical front face
                c.set(x, y, cr[6] if x <= 9 else cr[4])
            elif y == 7:
                # Subtle 1px brow cornice shadow on vertical stone face
                c.set(x, y, cr[2] if x <= 9 else sn[3])
            else:
                if x == 4 and y < 23:
                    c.set(x, y, cr[4])  # lit left chamfer
                elif x == 11 and y not in (16, 17):
                    c.set(x, y, sn[3])  # shaded right chamfer
                else:
                    # Warm mid-sandstone uninscribed slab face (NO glyphs/text!)
                    c.set(x, y, cr[3] if (x + y < 23) else cr[2])

    c.set(11, 18, cr[5])  # sunlit bottom lip of the weathered stone chip

    # Two Ornamental Carved Relief Bands ONLY ("무늬 띠, 글자 없음" — clean blank field between bands)
    # Upper ornamental turquoise & gold chevron band (y = 9..11, x = 4..11)
    c.hline(4, 11, 9, cr[1])
    for x in range(4, 12):
        c.set(x, 10, yl[4] if x % 2 == 0 else tl[3])
    c.set(11, 10, tl[2])
    c.hline(4, 11, 11, cr[5])

    # Lower ornamental terracotta-gold & turquoise geometric band (y = 19..21, x = 4..11)
    c.hline(4, 11, 19, cr[1])
    for x in range(4, 12):
        c.set(x, 20, rt[4] if x % 2 == 0 else yl[4])
    c.set(11, 20, yl[2])
    c.hline(4, 11, 21, cr[5])

    c.save("de-stele")


# ---------------------------------------------------------------------------
# 10. de-towel-rack (16x16) - 수건걸이
# ---------------------------------------------------------------------------
def make_towel_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 16)
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Ground contact shadow under left & right sleigh feet + open air gap in center
    c.hline(1, 5, 14, ink[0])
    c.hline(11, 15, 14, ink[0])
    c.hline(2, 14, 15, ink[0])
    for x in (6, 7, 8, 9):
        c.set(x, 15, None)

    # Sleigh wooden base feet connecting front & back uprights in 3/4 view
    c.set(2, 12, cd[4])
    c.set(3, 12, wd[2])
    c.set(1, 13, cd[5])
    c.set(2, 13, cd[3])
    c.set(3, 13, wd[1])

    c.set(12, 12, cd[3])
    c.set(13, 12, wd[1])
    c.set(12, 13, cd[4])
    c.set(13, 13, wd[2])
    c.set(14, 13, wd[0])
    c.hline(3, 12, 12, wd[2])

    # --- BACK RAIL ASSEMBLY (y = 1..10, higher & slightly recessed for 3/4 depth) ---
    for y in range(2, 13):
        c.set(2, y, cd[3])
        c.set(13, y, wd[1])
    c.set(2, 1, yl[4])
    c.set(13, 1, yl[3])
    c.hline(3, 12, 2, cd[4])
    c.hline(3, 12, 3, wd[2])

    # Turquoise hammam towel draped over the BACK-RIGHT rail (x = 8..12, y = 2..10)
    c.hline(8, 11, 2, tl[5])
    c.set(12, 2, tl[4])
    c.hline(8, 12, 3, tl[4])
    for y in range(4, 10):
        c.set(8, y, tl[3])
        c.set(9, y, tl[4] if y < 8 else tl[3])
        c.set(10, y, tl[2])
        c.set(11, y, tl[3])
        c.set(12, y, tl[1])
    # Cast shadow from front wooden bar onto back turquoise towel at y = 7!
    c.hline(9, 12, 7, tl[1])
    c.hline(8, 11, 8, yl[4])
    c.set(12, 8, yl[2])
    for x in (8, 10, 12):
        c.set(x, 10, cr[4])
    c.set(9, 10, tl[1])
    c.set(11, 10, tl[1])

    # --- FRONT RAIL ASSEMBLY (y = 4..13, stepped 3px forward/down in 3/4 view) ---
    for y in range(5, 14):
        c.set(1, y, cd[5] if y < 11 else cd[4])
        if y >= 6:
            c.set(2, y, wd[2])
        c.set(14, y, wd[1])
    c.set(1, 4, yl[5])
    c.set(1, 5, yl[3])
    c.set(14, 4, yl[4])
    c.set(14, 5, yl[2])

    c.hline(2, 13, 5, cd[6])
    c.hline(2, 13, 6, wd[2])

    # Plush Ivory/Cream Hammam Bath Towel draped over FRONT-LEFT rail (x = 3..9, y = 4..13)
    c.hline(4, 8, 4, cr[2])
    c.set(3, 5, cr[3])
    c.hline(4, 8, 5, wh[6])
    c.set(8, 5, cr[5])
    c.set(9, 5, cr[2])
    c.set(3, 6, cr[2])
    c.hline(4, 8, 6, cr[5])
    c.set(9, 6, cr[1])

    for y in range(7, 13):
        c.set(3, y, cr[2])
        c.set(4, y, wh[5])
        c.set(5, y, cr[5])
        c.set(6, y, cr[3])
        c.set(7, y, cr[5])
        c.set(8, y, cr[4])
        c.set(9, y, cr[1])

    c.hline(4, 8, 10, rd[3])
    c.set(6, 10, rd[2])
    c.set(4, 11, yl[4])
    c.set(5, 11, cr[5])
    c.set(6, 11, yl[3])
    c.set(7, 11, cr[5])
    c.set(8, 11, yl[3])

    for x in (4, 6, 8):
        c.set(x, 13, wh[5])
    for x in (5, 7):
        c.set(x, 13, cr[2])

    c.save("de-towel-rack")


def main() -> None:
    ramps = load_ramps()
    make_fountain_indoor(ramps)
    make_jars_rack(ramps)
    make_parasol_reed(ramps)
    make_rug_blue(ramps)
    make_rug_red(ramps)
    make_sacks_spice(ramps)
    make_shaduf(ramps)
    make_signpost(ramps)
    make_stele(ramps)
    make_towel_rack(ramps)
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
