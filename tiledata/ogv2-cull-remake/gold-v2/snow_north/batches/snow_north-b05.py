#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch snow_north-b05 (10 items).

All 10 Nordic winter / snow_north sprites are individually hand-authored with custom
pixel geometry, clear 3/4 top-down depth, directional upper-left lighting, grounded
contact shadows, and locked snow-north.json palette colors (pv=0, av=0, pure_black=0).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "snow_north-b05_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    """Pixel buffer wrapper enforcing in-bounds binary-alpha palette writes."""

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

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if y < 0 or y >= self.h:
            return
        for x in range(max(0, x0), min(self.w - 1, x1) + 1):
            self.px[x, y] = c

    def vspan(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x < 0 or x >= self.w:
            return
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            self.px[x, y] = c

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


def _draw_spruce_tree(
    cv: Canvas,
    cx: int,
    top_y: int,
    tiers: list[tuple[int, int, int, int]],
    trunk_y0: int,
    trunk_y1: int,
    trunk_half: int,
    seed_shift: int = 0,
    shade_right_bias: int = 0,
) -> None:
    """Sculpt a layered Nordic snow-laden spruce tree with lush snow blankets & needle fringes.

    tiers: list of (y_start, y_end, r_top, r_bot) from top spire down to lowest bough skirt.
    """
    fol = P["foliage"]
    mid = P["midori"]
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]
    dw = P["darkwood"]
    ch = P["cha"]

    # Sturdy timber trunk
    for y in range(trunk_y0, trunk_y1 + 1):
        for dx in range(-trunk_half - 1, trunk_half + 2):
            x = cx + dx
            if dx == -trunk_half - 1 or dx == trunk_half + 1:
                cv.set(x, y, ku[0])
            elif dx < 0:
                cv.set(x, y, ch[4] if (y + dx) % 3 == 0 else ch[3])
            elif dx == 0:
                cv.set(x, y, ch[2] if y % 2 == 0 else dw[3])
            else:
                cv.set(x, y, dw[1])

    # Render bough tiers bottom-to-top so upper tiers naturally overhang lower tiers
    for t_idx in range(len(tiers) - 1, -1, -1):
        y0, y1, r_top, r_bot = tiers[t_idx]
        span_h = max(1, y1 - y0)

        max_r = r_bot + 3
        lobe_drop: dict[int, int] = {}
        snow_drop: dict[int, int] = {}
        for dx in range(-max_r, max_r + 1):
            wave = (
                math.sin((dx + seed_shift) * 0.95 + t_idx * 1.65) * 1.25
                + math.cos((dx - seed_shift) * 1.7 - t_idx * 1.1) * 0.7
            )
            norm = abs(dx) / max(1.0, float(r_bot))
            center_droop = (1.0 - min(1.0, norm * norm)) * 1.65
            lobe_drop[dx] = int(round(wave * 0.65 + center_droop))
            snow_wave = math.sin((dx + seed_shift * 2) * 0.9 + t_idx * 1.9) * 0.85
            snow_drop[dx] = int(round(snow_wave * 0.75 + center_droop * 0.85))

        for y in range(y0, y1 + 4):
            t = min(1.0, max(0.0, (y - y0) / float(span_h)))
            half_w = int(round(r_top + (r_bot - r_top) * (t ** 0.85)))
            for dx in range(-half_w - 1, half_w + 2):
                x = cx + dx
                edge_dist = half_w - abs(dx)
                bot_needle = y1 + lobe_drop.get(dx, 0) - (1 if abs(dx) >= half_w else 0)
                if y > bot_needle:
                    continue
                if abs(dx) > half_w:
                    if y in (bot_needle - 1, bot_needle) and (abs(dx) + t_idx + seed_shift) % 3 == 0:
                        cv.set(x, y, ku[0] if dx > 0 else fol[0])
                    continue

                # Lush snow blanket spans all the way across both left & right shoulders of the bough
                base_snow = int(round(span_h * (0.56 if dx <= 1 else 0.50))) + snow_drop.get(dx, 0)
                snow_thick = max(2, base_snow - (1 if edge_dist == 0 else 0))
                snow_bot = min(bot_needle - 1, y0 + snow_thick)

                if y == y0:
                    if abs(dx) > r_top + 1:
                        continue
                    cv.set(x, y, wh[6] if dx <= 0 else cw[4])
                elif y <= snow_bot:
                    rel_sy = y - y0
                    light = -dx + shade_right_bias + (2 if rel_sy <= 1 else 0)
                    if edge_dist == 0 and dx > 1:
                        c = cw[1] if rel_sy >= 2 else cw[2]
                    elif edge_dist == 0 and dx < -1:
                        c = wh[5]
                    elif y == snow_bot:
                        c = cw[3] if dx < -1 else (cw[2] if dx <= 2 else cw[1])
                    elif rel_sy <= 1 and dx <= 1:
                        c = wh[6]
                    elif light >= 2:
                        c = wh[6] if (x + y) % 4 != 0 else wh[5]
                    elif light >= -1:
                        c = wh[5] if rel_sy <= 2 else cw[4]
                    elif light >= -4:
                        c = cw[3]
                    else:
                        c = cw[2]
                    cv.set(x, y, c)
                else:
                    rel_ny = y - snow_bot
                    if y == bot_needle or edge_dist == 0:
                        if dx > 2:
                            c = ku[0]
                        elif (x + y) % 2 == 0:
                            c = fol[0]
                        else:
                            c = mid[0]
                    elif rel_ny == 1:
                        c = fol[0] if dx >= 1 else fol[1]
                    else:
                        needle_pat = (x * 3 + y * 5 + t_idx) % 5
                        if dx < -1:
                            c = fol[3] if needle_pat in (0, 1) else (mid[3] if needle_pat == 2 else fol[2])
                        elif dx <= 2:
                            c = fol[2] if needle_pat in (0, 2) else (fol[3] if needle_pat == 1 else fol[1])
                        else:
                            c = fol[1] if needle_pat in (0, 1) else fol[0]
                    cv.set(x, y, c)

    # Crisp snow-tipped leader spire
    cv.set(cx, top_y, wh[6])
    cv.set(cx, top_y + 1, wh[6])
    cv.set(cx - 1, top_y + 2, wh[6])
    cv.set(cx, top_y + 2, wh[5])
    cv.set(cx + 1, top_y + 2, cw[3])


def gen_sn_pine_pair() -> None:
    """1. sn-pine-pair (3x4 = 48x64): Overlapping twin snow-laden Nordic spruces."""
    cv = Canvas(48, 64)
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]
    pv = P["pavement"]
    fol = P["foliage"]

    # Ground contact shadow & shared snowdrift mounds
    for y in range(51, 63):
        for x in range(2, 46):
            d_back = ((x - 16.0) / 11.8) ** 2 + ((y - 55.0) / 3.4) ** 2
            d_front = ((x - 31.5) / 13.0) ** 2 + ((y - 58.0) / 3.8) ** 2
            s_back = ((x - 17.5) / 12.2) ** 2 + ((y - 56.2) / 3.3) ** 2
            s_front = ((x - 33.0) / 13.4) ** 2 + ((y - 59.3) / 3.6) ** 2

            if d_front <= 1.0:
                if y >= 60 or (x > 36 and y >= 59):
                    cv.set(x, y, cw[1])
                elif y == 59 or x > 38:
                    cv.set(x, y, cw[2])
                elif y <= 56 and x <= 32:
                    cv.set(x, y, wh[6])
                else:
                    cv.set(x, y, wh[5] if x < 33 else cw[3])
            elif d_back <= 1.0:
                if y >= 57 or x > 21:
                    cv.set(x, y, cw[2])
                elif y <= 54 and x <= 17:
                    cv.set(x, y, wh[6])
                else:
                    cv.set(x, y, wh[4] if x < 18 else cw[3])
            elif s_front <= 1.0 or s_back <= 1.0:
                cv.set(x, y, ku[1] if y >= 60 else pv[1])

    # Back-left taller spruce (cx=16, peak y=2)
    back_tiers = [
        (4, 10, 1, 4),
        (9, 17, 2, 7),
        (15, 24, 4, 10),
        (22, 32, 5, 12),
        (30, 41, 7, 14),
        (38, 50, 8, 15),
    ]
    _draw_spruce_tree(
        cv,
        cx=16,
        top_y=2,
        tiers=back_tiers,
        trunk_y0=47,
        trunk_y1=55,
        trunk_half=2,
        seed_shift=1,
        shade_right_bias=-1,
    )

    # Occlusion shadow cast by front-right tree onto back-left tree's overlapping zone
    for y in range(17, 51):
        for x in range(21, 31):
            cur = cv.get(x, y)
            if cur[3] == 255:
                if cur in (wh[6], wh[5], wh[4], cw[4]):
                    cv.set(x, y, cw[2])
                elif cur in (cw[3], cw[2]):
                    cv.set(x, y, cw[1])
                elif cur in (fol[3], fol[2]):
                    cv.set(x, y, fol[0])

    # Front-right fuller spruce (cx=32, peak y=11)
    front_tiers = [
        (13, 19, 1, 4),
        (18, 26, 2, 7),
        (24, 34, 4, 10),
        (32, 43, 6, 12),
        (40, 53, 7, 14),
    ]
    _draw_spruce_tree(
        cv,
        cx=32,
        top_y=11,
        tiers=front_tiers,
        trunk_y0=50,
        trunk_y1=58,
        trunk_half=2,
        seed_shift=4,
        shade_right_bias=0,
    )

    cv.save("sn-pine-pair")


def gen_sn_pine_s() -> None:
    """2. sn-pine-s (1x2 = 16x32): Bespoke 16x32 conical young snow-laden Nordic spruce sapling."""
    cv = Canvas(16, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    fol = P["foliage"]
    mid = P["midori"]
    ch = P["cha"]
    dw = P["darkwood"]
    ku = P["kuro"]
    pv = P["pavement"]

    # Plump snowdrift mound & grounded contact shadow at y=26..30
    cv.hspan(3, 13, 30, ku[1])
    cv.hspan(2, 13, 29, cw[2])
    cv.set(13, 29, cw[1])
    cv.hspan(2, 12, 28, wh[5])
    cv.hspan(10, 12, 28, cw[3])
    cv.hspan(3, 9, 27, wh[6])
    cv.hspan(10, 11, 27, cw[4])
    cv.set(1, 29, pv[1])

    # Short sturdy sapling trunk (x=6..9, y=23..27)
    for y in range(23, 28):
        cv.set(6, y, ku[0])
        cv.set(7, y, ch[4] if y % 2 == 0 else ch[3])
        cv.set(8, y, dw[2])
        cv.set(9, y, ku[0])

    # === Tier 3 (Bottom full flared bough skirt: y=16..25, x=1..14) ===
    t3_rows = {
        16: (4, 11, "snow_top"),
        17: (3, 12, "snow_hi"),
        18: (2, 13, "snow_mid"),
        19: (2, 13, "snow_low"),
        20: (1, 14, "needle_top"),
        21: (1, 14, "needle_mid"),
        22: (1, 14, "needle_fringe"),
    }
    for y, (x0, x1, kind) in t3_rows.items():
        for x in range(x0, x1 + 1):
            if kind == "snow_top":
                c = wh[6] if x <= 8 else cw[4]
            elif kind == "snow_hi":
                c = wh[6] if x <= 8 else (wh[5] if x <= 10 else cw[3])
            elif kind == "snow_mid":
                # Scalloped snow cushion dipping deeper in center-left
                c = wh[6] if x <= 6 else (wh[5] if x <= 9 else (cw[3] if x <= 11 else cw[2]))
            elif kind == "snow_low":
                if x in (2, 13):
                    c = fol[1] if x == 2 else ku[0]
                elif x in (4, 5, 6, 8, 9):
                    c = cw[3] if x <= 6 else cw[2]
                else:
                    c = fol[2] if x < 8 else fol[1]
            elif kind == "needle_top":
                if x == 1:
                    c = fol[1]
                elif x == 14:
                    c = ku[0]
                elif x in (5, 6):
                    c = cw[2]  # low snow lobe tip
                else:
                    c = fol[3] if x <= 4 else (fol[2] if x <= 9 else fol[0])
            elif kind == "needle_mid":
                if x in (1, 14):
                    c = fol[0] if x == 1 else ku[0]
                elif x <= 5:
                    c = mid[3] if x % 2 == 1 else fol[3]
                elif x <= 10:
                    c = fol[2] if x % 2 == 0 else fol[1]
                else:
                    c = fol[1] if x == 11 else fol[0]
            else:
                # Jagged drooping spruce needle tufts along bottom skirt (y=22..24)
                c = fol[2] if x <= 5 else (fol[1] if x <= 9 else fol[0])
                if x in (1, 14):
                    c = fol[0] if x == 1 else ku[0]
            cv.set(x, y, c)
    # Drooping scalloped needle clusters at y=23..24
    for x, c in [(2, fol[0]), (3, fol[2]), (4, fol[1]), (6, fol[2]), (7, fol[1]), (8, fol[0]), (10, fol[1]), (11, fol[0]), (12, ku[0])]:
        cv.set(x, 23, c)
    for x, c in [(3, fol[0]), (6, fol[0]), (7, fol[0]), (10, ku[0])]:
        cv.set(x, 24, c)

    # === Tier 2 (Middle plump snow-draped bough: y=10..17, x=2..13) ===
    t2_rows = {
        10: (5, 10, "snow_top"),
        11: (4, 11, "snow_hi"),
        12: (3, 12, "snow_mid"),
        13: (3, 12, "snow_low"),
        14: (2, 13, "needle_mid"),
        15: (2, 13, "needle_low"),
    }
    for y, (x0, x1, kind) in t2_rows.items():
        for x in range(x0, x1 + 1):
            if kind == "snow_top":
                c = wh[6] if x <= 8 else cw[4]
            elif kind == "snow_hi":
                c = wh[6] if x <= 8 else (wh[5] if x == 9 else cw[3])
            elif kind == "snow_mid":
                c = wh[6] if x <= 6 else (wh[5] if x <= 9 else (cw[3] if x == 10 else cw[2]))
            elif kind == "snow_low":
                if x in (3, 12):
                    c = fol[2] if x == 3 else ku[0]
                elif x in (5, 6, 8, 9):
                    c = cw[3] if x <= 6 else cw[2]
                else:
                    c = fol[2] if x < 8 else fol[1]
            elif kind == "needle_mid":
                if x == 2:
                    c = fol[1]
                elif x == 13:
                    c = ku[0]
                elif x <= 6:
                    c = fol[3] if x % 2 == 0 else mid[3]
                elif x <= 9:
                    c = fol[2]
                else:
                    c = fol[1] if x == 10 else fol[0]
            else:
                if x in (2, 13):
                    c = fol[0] if x == 2 else ku[0]
                else:
                    c = fol[2] if x <= 5 else (fol[1] if x <= 9 else fol[0])
            cv.set(x, y, c)
    # Jagged needle tips overhanging Tier 3's snow top at y=16
    for x, c in [(3, fol[0]), (5, fol[1]), (6, fol[0]), (8, fol[0]), (9, fol[1]), (11, ku[0])]:
        cv.set(x, 16, c)

    # === Tier 1 (Upper conical crown + snow spire: y=2..10, x=4..11) ===
    cv.set(7, 2, wh[6])
    cv.set(7, 3, wh[6])
    cv.set(8, 3, cw[4])
    cv.hspan(6, 8, 4, wh[6])
    cv.set(9, 4, cw[3])
    cv.hspan(6, 8, 5, wh[6])
    cv.set(9, 5, cw[3])
    cv.hspan(5, 8, 6, wh[6])
    cv.set(9, 6, wh[5])
    cv.set(10, 6, cw[2])
    # Snow underside & needle crown skirt at y=7..9
    for x, c in [(5, wh[5]), (6, cw[3]), (7, cw[3]), (8, fol[2]), (9, cw[2]), (10, fol[0])]:
        cv.set(x, 7, c)
    for x, c in [(4, fol[1]), (5, fol[3]), (6, mid[3]), (7, fol[2]), (8, fol[2]), (9, fol[1]), (10, fol[0]), (11, ku[0])]:
        cv.set(x, 8, c)
    for x, c in [(4, fol[0]), (6, fol[1]), (7, fol[0]), (9, fol[0]), (10, ku[0])]:
        cv.set(x, 9, c)

    cv.save("sn-pine-s")


def gen_sn_reeds() -> None:
    """3. sn-reeds (1x1 = 16x16): Frozen lakeside reeds & frost-capped cattails on ice bank."""
    cv = Canvas(16, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    st = P["straw"]
    yl = P["yellow"]
    ch = P["cha"]
    wd = P["wood"]
    ku = P["kuro"]

    # Frozen lake ice rim & snow bank at bottom (y=11..15)
    cv.hspan(2, 14, 15, ku[1])
    cv.hspan(2, 13, 14, gl[3])
    cv.hspan(3, 11, 14, gl[5])
    cv.set(4, 14, gl[6])
    cv.set(10, 14, gl[6])
    cv.hspan(2, 13, 13, cw[3])
    cv.hspan(3, 10, 13, cw[5])
    cv.hspan(3, 11, 12, wh[5])
    cv.hspan(4, 9, 12, wh[6])
    cv.hspan(5, 8, 11, wh[5])

    # Graceful arching dry golden-straw reed blades (left, center, right)
    # Left arching reed blade
    for x, y, c in [(4, 11, st[2]), (3, 10, st[3]), (3, 9, st[4]), (2, 8, yl[4]), (1, 7, wh[6])]:
        cv.set(x, y, c)
    # Center-back tall golden stalk
    for y in range(2, 12):
        x = 8 if y >= 5 else 9
        cv.set(x, y, yl[3] if y < 7 else st[3])
    cv.set(9, 1, wh[6])
    # Right arching frost-tipped blade
    for x, y, c in [(11, 12, st[2]), (12, 11, st[3]), (12, 9, st[4]), (13, 8, st[4]), (14, 7, cw[5]), (13, 10, st[3])]:
        cv.set(x, y, c)

    # Left tall cattail stalk + rich dark-velvet seed cylinder (x=5..6, y=3..8)
    cv.vspan(5, 8, 12, st[3])
    cv.set(5, 1, yl[4])
    cv.set(5, 2, wh[6])
    cv.set(6, 2, cw[4])
    for y in range(3, 8):
        cv.set(5, y, ch[3] if y <= 5 else wd[2])
        cv.set(6, y, wd[1] if y <= 6 else ku[0])
    # Little snow tuft clinging to left shoulder of cattail
    cv.set(4, 3, wh[6])
    cv.set(5, 3, wh[5])

    # Right lower cattail stalk + seed cylinder (x=10..11, y=5..10)
    cv.vspan(10, 10, 12, st[2])
    cv.set(10, 3, yl[3])
    cv.set(10, 4, wh[6])
    cv.set(11, 4, cw[3])
    for y in range(5, 10):
        cv.set(10, y, ch[3] if y <= 7 else wd[2])
        cv.set(11, y, wd[1])

    # Foreground short bent reed shoot at center (x=7, y=7..11)
    cv.set(7, 11, st[2])
    cv.set(7, 10, yl[3])
    cv.set(7, 9, yl[4])
    cv.set(6, 8, wh[5])

    cv.save("sn-reeds")


def gen_sn_rug_fur() -> None:
    """4. sn-rug-fur (2x2 = 32x32): Headless splayed winter animal pelt floor rug with shaggy fur locks."""
    cv = Canvas(32, 32)
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["straw"]
    ki = P["kinari"]
    ku = P["kuro"]

    # Organic splayed headless hide silhouette
    inside = [[False] * 32 for _ in range(32)]
    for y in range(2, 30):
        for x in range(2, 30):
            nx = (x - 15.5) / 10.3
            ny = (y - 15.5) / 10.6
            waist = 1.0 - 0.17 * math.exp(-((ny * 2.1) ** 2))
            # Subtle organic edge waviness so fur border feels natural
            wobble = 0.03 * math.sin(x * 1.4 + y * 0.9)
            body_val = (nx / waist) ** 2 + (ny ** 2) + wobble

            ul_leg = (((x - 6.2) * 0.78 + (y - 6.8) * 0.62) / 5.2) ** 2 + (
                (-(x - 6.2) * 0.62 + (y - 6.8) * 0.78) / 2.3
            ) ** 2
            ur_leg = (((x - 24.8) * 0.78 - (y - 6.8) * 0.62) / 5.2) ** 2 + (
                ((x - 24.8) * 0.62 + (y - 6.8) * 0.78) / 2.3
            ) ** 2
            ll_leg = (((x - 5.8) * 0.76 - (y - 24.2) * 0.65) / 5.6) ** 2 + (
                ((x - 5.8) * 0.65 + (y - 24.2) * 0.76) / 2.5
            ) ** 2
            lr_leg = (((x - 25.2) * 0.76 + (y - 24.2) * 0.65) / 5.6) ** 2 + (
                (-(x - 25.2) * 0.65 + (y - 24.2) * 0.76) / 2.5
            ) ** 2

            ok = body_val <= 0.92 or min(ul_leg, ur_leg, ll_leg, lr_leg) <= 1.0

            # Explicit headless concave neck scoop at top center
            neck_scoop = ((x - 15.5) / 4.3) ** 2 + ((y - 4.0) / 3.0) ** 2
            if neck_scoop < 1.0:
                ok = False

            # Small natural tail stub at bottom center
            if 14 <= x <= 17 and y in (26, 27):
                ok = True
            if y >= 28 and 11 <= x <= 20:
                ok = False

            inside[y][x] = ok

    # 3/4 leather hide thickness & grounded contact shadow along south/east edges
    for y in range(2, 30):
        for x in range(2, 30):
            if inside[y][x]:
                if not inside[min(31, y + 1)][x]:
                    cv.set(x, y + 1, wd[1])
                    if y + 2 < 31:
                        cv.set(x + 1, y + 2, ku[0])
                if not inside[y][min(31, x + 1)]:
                    cv.set(x + 1, y, dw[1])

    # Shaggy, feathered multi-clump winter fur texture (no ruler-straight vertical stripes!)
    for y in range(2, 30):
        for x in range(2, 30):
            if not inside[y][x]:
                continue
            is_top = not inside[y - 1][x]
            is_bot = not inside[y + 1][x]
            is_left = not inside[y][x - 1]
            is_right = not inside[y][x + 1]
            is_border = is_top or is_bot or is_left or is_right

            # Feathered organic wave along dorsal spine so fur tufts interlock naturally
            spine_wobble = math.sin(y * 0.85) * 0.95 + math.cos(y * 1.7 + x * 0.5) * 0.65
            dist_spine = abs((x - 15.5) - spine_wobble * 0.55) + 0.35 * math.sin(y * 1.3 + x * 0.9)

            # Diagonal V-chevron fur clump grain (pointing slightly downward like natural animal coat)
            chevron_y = y - int(abs(x - 15.5) * 0.35)
            clump = ((x // 2) * 5 + (chevron_y // 2) * 3) % 7

            if is_border:
                if is_bot or is_right:
                    c = cd[3] if (x + y) % 2 == 0 else fw[2]
                else:
                    c = ki[5] if (x + y) % 3 == 0 else cd[6]
            elif dist_spine <= 1.8 and 7 <= y <= 24:
                # Organic feathered dark dorsal fur ridge
                if dist_spine <= 0.85 and y % 4 != 1:
                    c = wd[2] if clump % 2 == 0 else wd[3]
                else:
                    c = cd[2] if clump in (0, 2, 4) else fw[2]
            elif dist_spine <= 5.4 and 6 <= y <= 25:
                # Shaggy mid-coat fur tufts with soft highlights and deep undercoat pockets
                if clump in (0, 1):
                    c = cd[5] if x < 16 else cd[4]
                elif clump in (2, 3):
                    c = fw[3] if x < 17 else cd[3]
                elif clump == 4:
                    c = st[3]
                elif clump == 5:
                    c = cd[2] if y > 14 else cd[3]
                else:
                    c = fw[4] if x < 16 else cd[4]
            else:
                # Plush creamy outer belly fur & splayed leg hides
                light_bias = (16 - x) + (16 - y)
                if light_bias > 5:
                    c = ki[5] if clump in (0, 1, 3) else cd[6]
                elif light_bias > -5:
                    c = cd[6] if clump in (0, 2) else (cd[5] if clump in (1, 4) else fw[4])
                else:
                    c = cd[4] if clump in (0, 1, 3) else fw[3]
            cv.set(x, y, c)

    cv.save("sn-rug-fur")


def gen_sn_rune_stone() -> None:
    """5. sn-rune-stone (1x2 = 16x32): Hewn Viking monolith with abstract interlaced band carving (NO letters)."""
    cv = Canvas(16, 32)
    st = P["stone"]
    co = P["concrete"]
    pv = P["pavement"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]

    # Ground snowdrift mound & contact shadow (y=26..30)
    cv.hspan(3, 14, 30, ku[1])
    cv.hspan(2, 13, 29, cw[2])
    cv.set(14, 29, ku[0])
    cv.hspan(2, 13, 28, wh[5])
    cv.hspan(9, 13, 28, cw[3])
    cv.hspan(3, 8, 27, wh[6])
    cv.hspan(9, 12, 27, cw[4])

    # Organic rough-hewn standing granite menhir profile (asymmetric natural rock taper, y=2..27)
    profile: dict[int, tuple[int, int]] = {
        2: (6, 9),
        3: (5, 10),
        4: (4, 11),
        5: (4, 11),
        6: (3, 12),
        7: (3, 12),
    }
    for y in range(8, 20):
        profile[y] = (3, 12)
    for y in range(20, 28):
        profile[y] = (2, 13)

    for y, (x0, x1) in profile.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                cv.set(x, y, cw[3] if y <= 6 else st[1])
            elif x == x1:
                cv.set(x, y, ku[0])
            elif y <= 6:
                # 3/4 slanted top rock facet + thick asymmetric snow cap on upper-left
                if x <= 9 - (y - 2) // 2:
                    cv.set(x, y, wh[6] if (y <= 4 or x <= 6) else wh[5])
                elif y == 6 and x <= 9:
                    cv.set(x, y, cw[3])
                else:
                    cv.set(x, y, st[5] if x <= 9 else st[3])
            elif y == 7:
                # 1px chiseled front brow edge between top plane and south face
                cv.set(x, y, st[6] if x <= 7 else (st[4] if x <= 10 else st[2]))
            else:
                # South-facing weathered granite slab with faceted left highlight & right shadow
                if x == x0 + 1:
                    c = st[5] if y < 14 else st[4]
                elif x >= x1 - 1:
                    c = st[1] if y > 11 else st[2]
                else:
                    tex = (x * 7 + y * 3) % 9
                    c = st[3] if tex not in (0, 4) else (pv[3] if tex == 0 else st[4])
                cv.set(x, y, c)

    # Fresh snow overhang & little icy icicle dripping on upper-left shoulder (x=3..6, y=6..10)
    cv.hspan(4, 7, 6, wh[5])
    cv.set(4, 7, wh[6])
    cv.set(5, 7, cw[4])
    cv.set(4, 8, cw[4])
    cv.set(3, 7, wh[6])
    cv.set(3, 8, gl[6])
    cv.set(3, 9, gl[5])

    # === Abstract Nordic Figure-8 / Continuous Braided Knot Relief (ZERO letters/glyphs!) ===
    # Carved dark groove pixels + crisp sunlit lower/right bevel highlights
    knot_groove = [
        # Upper loop of continuous figure-8 band
        (7, 10), (8, 10),
        (6, 11), (9, 11),
        (5, 12), (10, 12),
        (5, 13), (10, 13),
        (6, 14), (9, 14),
        # Crossing braid X in middle
        (7, 15), (8, 15),
        (7, 16), (8, 16),
        # Lower loop of figure-8 band
        (6, 17), (9, 17),
        (5, 18), (10, 18),
        (5, 19), (10, 19),
        (6, 20), (9, 20),
        (7, 21), (8, 21),
        # Subtle framing border dots at corners
        (5, 23), (6, 23), (7, 23), (8, 23), (9, 23), (10, 23),
    ]
    groove_set = set(knot_groove)
    for gx, gy in knot_groove:
        # Chiseled frost-tinted groove
        cv.set(gx, gy, st[1] if gy == 23 else (gl[3] if gx <= 7 else st[1]))
        # Sunlit chiseled bevel lip 1px below groove
        if (gx, gy + 1) not in groove_set and gy + 1 <= 25:
            cv.set(gx, gy + 1, co[5] if gx <= 8 else st[4])

    # Raised stone bosses inside the two figure-8 eyes (pure geometric symmetry)
    cv.set(7, 12, st[5])
    cv.set(8, 12, st[4])
    cv.set(7, 18, st[5])
    cv.set(8, 18, st[4])

    # Snowdrift overlapping base of monolith (y=26..27)
    cv.hspan(4, 8, 26, wh[6])
    cv.hspan(9, 11, 26, cw[4])

    cv.save("sn-rune-stone")


def gen_sn_sacks() -> None:
    """6. sn-sacks (1x1 = 16x16): Snow-topped plump burlap grain sack + staggered leaning pouch."""
    cv = Canvas(16, 16)
    st = P["straw"]
    ea = P["earth"]
    ch = P["cha"]
    ak = P["aka"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    wd = P["wood"]
    ku = P["kuro"]

    # Contoured, staggered ground contact shadows (no flat ruler line!)
    cv.hspan(2, 9, 14, ku[0])
    cv.hspan(9, 14, 15, ku[0])
    cv.set(1, 13, ku[1])
    cv.set(14, 14, ku[1])

    # Main plump burlap grain sack on left (x=1..10, y=4..13, rounded bottom)
    sack_rows = {
        4: (4, 8),
        5: (2, 9),
        6: (2, 10),
        7: (1, 10),
        8: (1, 10),
        9: (1, 10),
        10: (1, 10),
        11: (1, 10),
        12: (2, 10),
        13: (3, 9),
    }
    for y, (x0, x1) in sack_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 13:
                cv.set(x, y, wd[1] if (x == x0 and y < 12) else ku[0])
            else:
                weave = (x + y) % 3
                if x <= 4 and y <= 9:
                    c = yl[4] if weave == 0 else ea[4]
                elif x <= 7 and y <= 11:
                    c = ea[3] if weave != 1 else st[3]
                else:
                    c = ea[1] if weave == 0 else ch[3]
                cv.set(x, y, c)

    # Ruffled pleated sack mouth tuft (center-filled so it looks like folded cloth, NEVER cat ears!)
    cv.hspan(5, 7, 1, yl[4])
    cv.set(4, 2, yl[5])
    cv.set(5, 2, ea[4])
    cv.set(6, 2, ch[3])  # inner pleat fold shadow
    cv.set(7, 2, ea[4])
    cv.set(8, 2, ea[2])
    # Distinct dark red-brown hemp rope cinch at neck (y=3)
    cv.hspan(4, 8, 3, ak[4])
    cv.set(5, 3, ak[6])
    cv.set(6, 4, ak[5])  # rope knot tail

    # Plump cushion of snow resting on upper-left shoulder of main sack
    cv.hspan(3, 5, 4, wh[6])
    cv.hspan(2, 6, 5, wh[6])
    cv.set(7, 5, cw[4])
    cv.hspan(2, 5, 6, wh[5])
    cv.set(6, 6, cw[3])
    cv.hspan(2, 4, 7, cw[3])

    # Staggered smaller secondary grain pouch nestled lower-right (x=8..14, y=7..14)
    pouch_rows = {
        8: (10, 13),
        9: (9, 14),
        10: (8, 14),
        11: (8, 14),
        12: (8, 14),
        13: (9, 14),
        14: (10, 13),
    }
    for y, (x0, x1) in pouch_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 14:
                cv.set(x, y, wd[1] if (x == x0 and y < 13) else ku[0])
            else:
                c = ch[6] if (x <= 10 and y <= 11) else (ch[5] if x <= 12 else ch[3])
                cv.set(x, y, c)
    # Pouch pleated neck + rope tie + snow dollop
    cv.hspan(11, 12, 6, yl[4])
    cv.hspan(10, 13, 7, ak[4])
    cv.set(10, 7, wh[6])
    cv.set(11, 7, wh[5])
    cv.set(9, 8, wh[6])
    cv.set(10, 8, cw[4])

    cv.save("sn-sacks")


def gen_sn_sauna_bench() -> None:
    """7. sn-sauna-bench (3x2 = 48x32): Stepped 2-tier Nordic pale wood sauna slat bench."""
    cv = Canvas(48, 32)
    ch = P["cha"]
    ak = P["aka"]
    yl = P["yellow"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]

    # === 3/4 Depth Architecture ===
    # Upper bench sits at back: x=2..45, top plane y=2..9 (8px deep), front apron y=10..11,
    # supported by visible rear corner posts at x=3..6 and x=41..44 ending at y=24 (higher Y = further back!).
    # Lower foot bench (옅은 나무 발판) steps FORWARD in front: x=6..41, top plane y=14..20 (7px deep),
    # front apron y=21..22, front legs at x=7..10, x=22..25, x=37..40 ending at y=29 (lower Y = closer!).

    # Ground contact shadow for rear posts (y=24..25) and stepped-forward front bench (y=29..30)
    cv.hspan(3, 45, 25, ku[1])
    cv.hspan(6, 42, 29, ku[1])
    cv.hspan(7, 41, 30, ku[0])

    # Dark recessed cavity under upper bench (between rear corner posts, x=6..41, y=12..24)
    for y in range(12, 24):
        cv.hspan(6, 41, y, dw[1] if y < 18 else dw[0])

    # Rear left & right timber posts supporting upper bench (x=3..6 and x=41..44, y=11..24)
    for lx in (3, 41):
        for y in range(11, 25):
            cv.set(lx - 1 if lx == 3 else lx, y, dw[1])
            cv.set(lx, y, ch[4] if y > 13 else ch[2])
            cv.set(lx + 1, y, ch[3] if y > 13 else ch[2])
            cv.set(lx + 2, y, ch[2])
            cv.set(lx + 3, y, ku[0])
        cv.hspan(lx, lx + 2, 24, dw[2])

    # === UPPER TIER (high sauna bench): x=2..45, top plane y=2..9, front skirt y=10..11 ===
    cv.hspan(2, 45, 1, dw[2])
    cv.vspan(2, 2, 12, dw[1])
    cv.vspan(45, 2, 12, ku[0])

    # 3 crisp pale aspen/cedar horizontal slats: (2..3), gap 4, (5..6), gap 7, (8..9)
    for s_idx, (sy0, sy1) in enumerate([(2, 3), (5, 6), (8, 9)]):
        for y in range(sy0, sy1 + 1):
            for x in range(3, 45):
                if x in (3, 4):
                    cv.set(x, y, ak[6] if y == sy0 else ch[5])
                elif x in (43, 44):
                    cv.set(x, y, ch[5] if y == sy0 else ch[4])
                else:
                    grain = (x + s_idx * 11) % 13
                    if x in (16, 31) and y == sy1:
                        c = ch[5]
                    elif y == sy0:
                        c = ak[7] if (x < 35 and grain != 0) else yl[4]
                    else:
                        c = ch[7] if grain not in (0, 6) else ch[6]
                    cv.set(x, y, c)

    # 1px steam ventilation gaps between upper slats (y=4 and y=7)
    for gy in (4, 7):
        cv.hspan(3, 44, gy, ch[3])
        for gx in range(5, 43):
            if gx not in (16, 23, 24, 31):
                cv.set(gx, gy, dw[2])

    # Upper bench front apron fascia (y=10..11) + under-shadow (y=12)
    cv.hspan(3, 44, 10, ch[6])
    cv.hspan(28, 44, 10, ch[5])
    cv.hspan(3, 44, 11, ch[3])
    for px_x in (5, 23, 42):
        cv.set(px_x, 10, yl[5])
        cv.set(px_x, 11, ch[2])
    cv.hspan(3, 44, 12, dw[0])

    # === STEPPED-FORWARD LOWER TIER (pale wood foot bench: 옅은 나무 발판) ===
    # Positioned forward at x=6..41, top plane y=14..20 (7px deep!), front apron y=21..22
    cv.hspan(6, 41, 13, dw[2])
    cv.vspan(6, 14, 22, dw[1])
    cv.vspan(41, 14, 22, ku[0])

    # 2 wide pale slats on lower foot bench: Slat A (14..16), gap (17), Slat B (18..20)
    for s_idx, (sy0, sy1) in enumerate([(14, 16), (18, 20)]):
        for y in range(sy0, sy1 + 1):
            for x in range(7, 41):
                if y == 14:
                    # Subtle top edge bevel catching warm light
                    c = ak[7] if x < 32 else ch[6]
                elif x in (7, 8):
                    c = ak[6] if y == sy0 else ch[5]
                elif x in (39, 40):
                    c = ch[5] if y < sy1 else ch[4]
                elif y == 20:
                    # Bright 1px front lip highlight on stepped-out foot bench
                    c = ak[7] if x < 33 else ch[7]
                else:
                    grain = (x + s_idx * 9) % 11
                    c = yl[5] if (y == 18 and x < 28 and grain % 4 == 0) else (ch[7] if grain != 3 else ch[6])
                cv.set(x, y, c)

    # Ventilation gap between lower slats (y=17)
    cv.hspan(7, 40, 17, ch[3])
    for gx in range(9, 39):
        if gx not in (17, 23, 24, 30):
            cv.set(gx, 17, dw[2])

    # Lower foot bench front skirt (y=21..22)
    cv.hspan(7, 40, 21, ch[5])
    cv.hspan(7, 24, 21, ch[6])
    cv.hspan(7, 40, 22, ch[3])
    for px_x in (9, 23, 38):
        cv.set(px_x, 21, yl[5])

    # Horizontal stretcher rail recessed behind front legs (x=10..37, y=25..26)
    cv.hspan(10, 37, 23, dw[0])
    cv.hspan(10, 37, 25, dw[2])
    cv.hspan(10, 37, 26, ch[3])
    cv.hspan(10, 37, 27, dw[1])

    # 3 bright sturdy front legs of stepped-out foot bench (x=7..10, x=22..25, x=37..40, y=23..29)
    for lx in (7, 22, 37):
        for y in range(23, 29):
            cv.set(lx - 1, y, dw[1])
            cv.set(lx, y, ch[7] if y > 23 else ch[4])
            cv.set(lx + 1, y, ch[6] if y > 23 else ch[3])
            cv.set(lx + 2, y, ch[4])
            cv.set(lx + 3, y, ku[0])
        cv.hspan(lx, lx + 2, 29, dw[2])

    # Neatly folded white linen sauna towel with woven blue stripe on upper-right slats (x=32..39, y=3..11)
    for y in range(3, 9):
        for x in range(32, 40):
            if x == 32 or y == 3:
                cv.set(x, y, wh[6])
            elif x == 39:
                cv.set(x, y, cw[2])
            else:
                cv.set(x, y, wh[5] if x < 37 else cw[4])
    cv.hspan(33, 38, 7, P["tile"][4])
    cv.hspan(33, 38, 9, wh[6])
    cv.hspan(33, 38, 10, cw[4])
    cv.hspan(33, 38, 11, cw[2])
    cv.set(39, 10, dw[1])
    cv.set(39, 11, dw[1])

    cv.save("sn-sauna-bench")


def gen_sn_sauna_stove() -> None:
    """8. sn-sauna-stove (2x2 = 32x32): Cylindrical cast-iron sauna stove + curved open stone basket + ember door."""
    cv = Canvas(32, 32)
    sl = P["steel"]
    asph = P["asphalt"]
    st = P["stone"]
    pv = P["pavement"]
    ku = P["kuro"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]

    # Slate hearth floor pad under stove (x=3..28, y=25..30)
    for y in range(25, 31):
        x0 = 4 if y in (25, 30) else 3
        x1 = 27 if y in (25, 30) else 28
        for x in range(x0, x1 + 1):
            if y == 30:
                cv.set(x, y, ku[0])
            elif x == x0 or x == x1 or y == 29:
                cv.set(x, y, ku[1] if x == x0 else ku[0])
            elif y <= 27:
                cv.set(x, y, st[3] if x < 16 else st[2])
            else:
                cv.set(x, y, pv[2] if x < 20 else pv[1])
    # Warm ember glow cast onto hearth stone directly in front of firebox door
    cv.hspan(11, 20, 27, og[2])
    cv.hspan(13, 18, 27, og[3])
    cv.hspan(12, 19, 28, rd[1])

    # === Cylindrical Cast-Iron Drum Body (x=6..25, y=9..27) ===
    for y in range(9, 28):
        if y == 27:
            x0, x1 = 9, 22
        elif y == 26:
            x0, x1 = 7, 24
        else:
            x0, x1 = 6, 25

        for x in range(x0, x1 + 1):
            if x == x0:
                cv.set(x, y, sl[0])
            elif x == x1 or y == 27:
                cv.set(x, y, ku[0])
            else:
                if 8 <= x <= 10:
                    c = sl[3] if x == 9 else sl[2]
                elif 11 <= x <= 15:
                    c = asph[3] if x <= 13 else asph[2]
                elif 16 <= x <= 20:
                    c = sl[1]
                else:
                    c = asph[0]
                cv.set(x, y, c)

    # Lower riveted iron hoop band curving gently around cylinder (base_y=24)
    for x in range(7, 25):
        curve = 1 if 10 <= x <= 21 else 0
        hy = 24 + curve
        if hy < 27:
            cv.set(x, hy, sl[4] if 8 <= x <= 12 else (sl[2] if x <= 18 else ku[1]))
    for rx in (8, 12, 19, 23):
        ry = 24 + (1 if 10 <= rx <= 21 else 0)
        cv.set(rx, ry, sl[5] if rx < 15 else sl[3])

    # === Open-Top Cast-Iron Stone Basket & Heaped River Cobbles (3/4 Ellipse y=3..13) ===
    # Back iron rim arc (y=4..8)
    for y in range(4, 9):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.3
            dy = (y - 8.2) / 3.8
            d = dx * dx + dy * dy
            if d <= 1.08:
                if d >= 0.78:
                    cv.set(x, y, sl[4] if x < 14 else (sl[2] if x < 21 else ku[0]))
                else:
                    cv.set(x, y, ku[0])

    # Heaped rounded sauna river cobbles piled high inside open basket (y=2..11)
    cobbles = [
        (12, 4, 2, 1),
        (16, 3, 2, 1),
        (20, 4, 2, 1),
        (9, 6, 2, 2),
        (14, 5, 3, 2),
        (19, 6, 2, 2),
        (22, 7, 2, 1),
        (8, 8, 2, 1),
        (11, 8, 2, 2),
        (16, 8, 3, 2),
        (20, 8, 2, 2),
        (23, 8, 2, 1),
        (13, 10, 2, 1),
        (18, 10, 2, 1),
    ]
    for cx, cy, rx, ry in cobbles:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                nd = ((x - cx) / (rx + 0.45)) ** 2 + ((y - cy) / (ry + 0.45)) ** 2
                if nd <= 1.0:
                    if x == cx + rx or y == cy + ry:
                        c = ku[1]
                    elif x <= cx and y <= cy:
                        c = st[5] if (cx + cy) % 2 == 0 else pv[5]
                    else:
                        c = st[3] if (x + y) % 2 == 0 else pv[3]
                    cv.set(x, y, c)

    # Subtle glowing red-orange heat crevices peeking organically between stones
    for gx, gy, gc in [
        (11, 9, rd[2]),
        (14, 7, og[4]),
        (15, 8, rd[3]),
        (17, 6, og[3]),
        (16, 10, og[4]),
        (19, 9, rd[3]),
    ]:
        cv.set(gx, gy, gc)

    # Curved 3/4 FRONT Cast-Iron Basket Cage Rim wrapping IN FRONT of the stones! (x=5..26, y=8..13)
    for x in range(5, 27):
        dx_n = (x - 15.5) / 10.5
        if abs(dx_n) > 1.0:
            continue
        # Smooth elliptical front arc: y=8 at sides (x=5,26), curving down to y=12 at center (x=15..16)
        rim_y = int(round(8.2 + 3.8 * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
        # Upper lip of iron basket collar + vertical cage teeth holding the stones
        lip_col = sl[5] if 7 <= x <= 13 else (sl[3] if x <= 20 else sl[1])
        body_col = sl[3] if 7 <= x <= 13 else (sl[2] if x <= 20 else ku[1])
        cv.set(x, rim_y, lip_col)
        cv.set(x, rim_y + 1, body_col)
        cv.set(x, rim_y + 2, ku[0])
        # Upward iron basket cage prongs every 3px gripping the stone pile
        if x in (7, 10, 13, 16, 19, 22, 24) and rim_y >= 10:
            cv.set(x, rim_y - 1, lip_col)
            cv.set(x, rim_y - 2, body_col)

    # === South-Facing Ember Firebox Door (숯불 문): x=10..21, y=16..24 ===
    for y in range(16, 25):
        for x in range(10, 22):
            if y == 16 and x in (10, 21):
                continue
            if x in (10, 21) or y in (16, 24) or (y == 17 and x in (11, 20)):
                cv.set(x, y, sl[4] if (x == 10 or y == 16) else ku[0])
            else:
                dist_c = abs(x - 15.5) + abs(y - 21.0) * 0.8
                if dist_c < 2.2:
                    c = yl[5] if (x + y) % 2 == 0 else og[5]
                elif dist_c < 3.8:
                    c = og[4] if y >= 19 else og[3]
                elif dist_c < 5.2:
                    c = rd[3]
                else:
                    c = rd[1]
                cv.set(x, y, c)

    # Cast-iron grate bars + hinges & latch
    for bx in (13, 16, 18):
        for y in range(18, 24):
            cv.set(bx, y, ku[0] if y % 2 == 0 else rd[0])
    cv.set(9, 18, sl[3])
    cv.set(9, 22, sl[3])
    cv.set(22, 20, sl[5])
    cv.set(22, 21, ku[0])

    cv.save("sn-sauna-stove")


def gen_sn_shelf() -> None:
    """9. sn-shelf (2x1 = 32x16): Wall-mounted pine shelf with earthenware crocks & pleated grain sack."""
    cv = Canvas(32, 16)
    ch = P["cha"]
    ak = P["aka"]
    dw = P["darkwood"]
    wd = P["wood"]
    br = P["brick"]
    tl = P["tile"]
    st = P["straw"]
    yl = P["yellow"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]

    # Wall shadow & carved wooden corbel brackets beneath shelf (y=12..15)
    cv.hspan(3, 29, 12, dw[0])
    cv.hspan(4, 28, 13, ku[0])
    for bx in (5, 24):
        for y in range(12, 16):
            w_b = 3 if y <= 13 else (2 if y == 14 else 1)
            for dx in range(w_b):
                x = bx + dx
                if dx == 0:
                    cv.set(x, y, ch[5] if y == 12 else ch[4])
                elif dx == w_b - 1:
                    cv.set(x, y, dw[1])
                else:
                    cv.set(x, y, ch[3])
            cv.set(bx + w_b, y, ku[0])

    # === 3/4 Pine Shelf Plank + Back Wall Ledger (x=2..29, top plane y=6..9, front lip y=10, fascia y=11) ===
    cv.hspan(2, 29, 5, dw[2])
    cv.hspan(3, 28, 6, ch[4])  # subtle raised back wall ledger rail
    cv.vspan(2, 6, 11, dw[1])
    cv.vspan(29, 6, 11, ku[0])
    for y in range(7, 10):
        for x in range(3, 29):
            cv.set(x, y, ch[6] if (y == 7 and x < 24) else ch[5])
    for x in range(3, 29):
        cv.set(x, 10, ch[7] if x < 22 else ch[6])
        cv.set(x, 11, ch[3] if x % 7 != 0 else ch[2])

    # Contact shadows of props seated cleanly inside the 3/4 shelf top plane
    cv.hspan(4, 11, 9, dw[1])
    cv.hspan(12, 19, 9, dw[1])
    cv.hspan(20, 28, 9, dw[1])

    # --- Prop 1 (Left, x=4..10, y=1..8): Glazed terracotta earthenware crock with wooden lid ---
    for y in range(4, 9):
        x0 = 5 if y in (4, 8) else 4
        x1 = 9 if y in (4, 8) else 10
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 8:
                cv.set(x, y, br[0] if x == x0 else ku[0])
            elif x <= 6:
                cv.set(x, y, br[6] if y == 5 and x == 5 else br[5])
            elif x <= 8:
                cv.set(x, y, br[4] if y < 7 else br[3])
            else:
                cv.set(x, y, br[2])
    cv.set(5, 6, yl[5])
    cv.set(6, 6, yl[4])
    cv.set(7, 6, yl[3])
    cv.set(8, 6, ch[3])
    cv.hspan(5, 9, 3, br[6])
    cv.set(9, 3, br[3])
    cv.hspan(6, 8, 2, ch[7])
    cv.set(7, 1, ch[6])

    # --- Prop 2 (Center, x=12..18, y=1..8): Nordic blue-gray stoneware jar with tied linen cloth top ---
    for y in range(4, 9):
        x0 = 13 if y in (4, 8) else 12
        x1 = 17 if y in (4, 8) else 18
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 8:
                cv.set(x, y, tl[0] if x == x0 else ku[0])
            elif x <= 14:
                cv.set(x, y, tl[6] if (x == 13 and y == 5) else tl[5])
            elif x <= 16:
                cv.set(x, y, tl[4])
            else:
                cv.set(x, y, tl[2])
    cv.hspan(13, 17, 2, wh[5])
    cv.hspan(14, 16, 1, wh[6])
    cv.set(17, 2, cw[3])
    cv.hspan(13, 17, 3, yl[4])
    cv.set(17, 3, ch[3])

    # --- Prop 3 (Right, x=20..27, y=1..8): Plump tied grain/herb burlap sack (ruffled cloth knot, no cat ears!) ---
    for y in range(4, 9):
        x0 = 21 if y == 4 else 20
        x1 = 26 if y in (4, 8) else 27
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 8:
                cv.set(x, y, wd[1] if x == x0 else ku[0])
            elif x <= 22:
                cv.set(x, y, st[5] if y <= 6 else st[4])
            elif x <= 24:
                cv.set(x, y, st[3] if (x + y) % 2 == 0 else ch[5])
            else:
                cv.set(x, y, ch[3])
    # Center-gathered ruffled sack tuft + crimson twine tie
    cv.hspan(22, 24, 1, st[5])
    cv.set(24, 1, st[3])
    cv.set(21, 2, st[5])
    cv.set(22, 2, st[4])
    cv.set(23, 2, ch[3])
    cv.set(24, 2, st[4])
    cv.set(25, 2, ch[3])
    cv.hspan(21, 25, 3, ak[5])
    cv.set(22, 3, ak[6])

    cv.save("sn-shelf")


def gen_sn_signpost() -> None:
    """10. sn-signpost (1x2 = 16x32): Crossroads wooden arrow signpost (NO letters), snow-topped."""
    cv = Canvas(16, 32)
    ch = P["cha"]
    ak = P["aka"]
    dw = P["darkwood"]
    sl = P["steel"]
    st = P["stone"]
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]

    # Snowdrift mound, bracing stone, and ground contact shadow at base (y=26..30)
    cv.hspan(3, 13, 30, ku[1])
    cv.hspan(2, 12, 29, cw[2])
    cv.set(13, 29, ku[0])
    cv.hspan(2, 12, 28, wh[5])
    cv.hspan(9, 12, 28, cw[3])
    cv.hspan(3, 8, 27, wh[6])
    cv.hspan(9, 11, 27, cw[4])
    # Grey bracing cobble at post foot
    cv.set(10, 26, st[4])
    cv.set(11, 26, st[2])
    cv.set(10, 27, st[3])
    cv.set(11, 27, ku[0])

    # Vertical square timber post (x=6..9, y=3..27) — visible gap of wood between post cap and upper board!
    for y in range(3, 28):
        cv.set(6, y, dw[1])
        cv.set(7, y, ch[5] if y % 4 != 0 else ch[4])
        cv.set(8, y, ch[3])
        cv.set(9, y, ku[0])

    # Compact rounded snow cap perched cleanly on post top (y=1..3), leaving y=4..5 wood post visible!
    cv.hspan(7, 8, 1, wh[6])
    cv.hspan(6, 8, 2, wh[6])
    cv.set(9, 2, cw[3])
    cv.set(6, 3, wh[5])
    cv.set(7, 3, cw[3])

    # === Upper Arrow Board pointing RIGHT (x=2..14, y=7..12) — NO letters! ===
    # Snow ridge along top thickness of upper board (y=6)
    cv.hspan(3, 10, 6, wh[6])
    cv.hspan(11, 12, 6, cw[3])

    for y in range(7, 13):
        dist_mid = min(abs(y - 9), abs(y - 10))
        # Subtle chevron tail notch on left (x0=2..3) + sharp arrow point on right (x1=14..12)
        x0 = 3 if y in (9, 10) else 2
        x1 = 14 - dist_mid
        for x in range(x0, x1 + 1):
            if x == x0 or y == 12 or x == x1:
                cv.set(x, y, dw[1] if (x == x0 and y < 12) else ku[0])
            else:
                if y == 7:
                    c = ch[7] if x <= 10 else ch[6]
                elif y == 10 and 5 <= x <= 11 and x != 8:
                    c = ch[4]
                else:
                    c = ch[6] if x <= 9 else ch[5]
                cv.set(x, y, c)
    # Iron nail head on post
    cv.set(7, 9, sl[4])
    cv.set(8, 9, ku[1])

    # Post shadow directly under upper board (y=13..14)
    cv.set(7, 13, dw[1])
    cv.set(8, 13, dw[0])

    # === Lower Arrow Board pointing LEFT (x=1..13, y=16..21) — NO letters! ===
    # Crisp snow/frost lip along top edge of lower board (y=15)
    cv.hspan(3, 9, 15, wh[6])
    cv.hspan(10, 12, 15, cw[3])

    for y in range(16, 22):
        dist_mid = min(abs(y - 18), abs(y - 19))
        x0 = 1 + dist_mid
        x1 = 12 if y in (18, 19) else 13
        for x in range(x0, x1 + 1):
            if x == x1 or y == 21 or x == x0:
                cv.set(x, y, dw[1] if (x == x0 and y <= 19) else ku[0])
            else:
                if y == 16:
                    c = ak[6] if x <= 8 else ak[5]
                elif y == 19 and 4 <= x <= 10 and x != 7:
                    c = ak[3]
                else:
                    c = ak[5] if x <= 8 else ak[4]
                cv.set(x, y, c)
    # Iron nail head on post
    cv.set(7, 18, sl[4])
    cv.set(8, 18, ku[1])

    # Cast shadow of lower board onto lower post (y=22)
    cv.set(7, 22, dw[2])
    cv.set(8, 22, dw[1])

    cv.save("sn-signpost")


def main() -> None:
    gen_sn_pine_pair()
    gen_sn_pine_s()
    gen_sn_reeds()
    gen_sn_rug_fur()
    gen_sn_rune_stone()
    gen_sn_sacks()
    gen_sn_sauna_bench()
    gen_sn_sauna_stove()
    gen_sn_shelf()
    gen_sn_signpost()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
