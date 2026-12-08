#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Shrine & Temple Objects — J03 (j03_shrine_temple_jizo), Batch j03_b08
(신사 계절 행사: 하마야·치노와·칠석·단풍 벤치·돈도야키·떡메치기·헌부적함·신악·신마·연꽃 화분 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j03-hamaya-kumade-st (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def gen_hamaya_kumade_st() -> None:
    """
    Festive New Year Hatsumode shrine counter displaying lucky white-feathered
    hamaya arrows, ornate gold-and-red kumade rakes, and zodiac ema plaques.
    Strict Class A 3/4 rectangular table counter with red-and-white kohaku-maku curtain.
    """
    cv = Canvas(48, 32)
    kr = P["kuro"]
    wd = P["wood"]
    cd = P["cedar"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    st = P["straw"]
    fl = P["foliage"]
    cr = P["cream"]
    nv = P["navy"]

    # Ground shadow (top-left light -> right-bottom drop shadow)
    cv.rect(4, 29, 46, 30, kr[0])
    cv.hline(3, 45, 29, kr[1])

    # Counter wooden corner legs & base pads
    cv.rect(2, 18, 4, 29, wd[1])
    cv.vline(3, 19, 28, cd[2])
    cv.rect(43, 18, 45, 29, wd[0])
    cv.vline(44, 19, 28, cd[1])
    # Stone foot pads
    cv.hline(2, 5, 29, P["stone"][3])
    cv.hline(42, 45, 29, P["stone"][2])

    # Front vertical apron: Kohaku-maku (festive red & white striped pleated bunting, y=19..28)
    for x in range(4, 44):
        band = ((x - 4) // 4) % 2
        fold = (x - 4) % 4
        if band == 0:
            # Crimson red stripe
            col_top = rd[1]
            col_mid = rd[3] if fold in (1, 2) else rd[2]
            col_bot = rd[2] if fold == 1 else rd[1]
            hem = rd[0]
        else:
            # Festive white stripe
            col_top = wh[3]
            col_mid = wh[6] if fold == 1 else (wh[5] if fold == 2 else wh[4])
            col_bot = wh[4] if fold in (1, 2) else wh[3]
            hem = wh[1]
        cv.set(x, 19, rd[0] if band == 0 else wh[2])  # 1px under-counter eave shadow
        cv.set(x, 20, col_top)
        for y in range(21, 27):
            cv.set(x, y, col_mid if y < 25 else col_bot)
        cv.set(x, 27, col_bot)
        cv.set(x, 28, hem)

    # Golden decorative cord & white shide tassels across top of kohaku-maku (y=20..23)
    for x in range(4, 44):
        sag = 1 if (x % 8 in (3, 4, 5)) else 0
        cv.set(x, 20 + sag, yl[4] if x % 2 == 0 else yl[3])
    for sx in (11, 23, 35):
        # Small sacred white shide zigzag paper hanging on front cord
        cv.set(sx, 21, wh[6])
        cv.set(sx + 1, 22, wh[5])
        cv.set(sx, 23, wh[6])
        cv.set(sx + 1, 24, wh[4])

    # Strict Class A 3/4 Counter Top Surface (6px deep parallel rectangle: y=13..18, x=2..45)
    cv.rect(2, 12, 45, 18, mp[0])  # outer dark rim
    cv.rect(3, 13, 44, 17, rd[3])  # festive crimson felt tabletop
    cv.hline(3, 44, 13, rd[2])     # rear slightly darker border
    cv.hline(3, 44, 17, rd[4])     # bright front top bevel
    cv.hline(2, 45, 18, rd[1])     # 1px front lip thickness
    cv.vline(2, 13, 18, mp[1])
    cv.vline(45, 13, 18, mp[0])

    # Center white-and-gold ceremonial runner mat on tabletop (x=18..29, y=13..17)
    cv.rect(18, 13, 29, 17, cr[5])
    cv.vline(18, 13, 17, yl[3])
    cv.vline(29, 13, 17, yl[3])
    cv.hline(19, 28, 17, cr[6])
    cv.hline(18, 29, 18, yl[2])  # gold trim over front lip

    # --- LEFT DISPLAY (x=4..16): Lucky White-Feathered Hamaya Arrows in Cedar Stand ---
    # Compact cedar stand on counter (x=5..14, y=11..15) so red tabletop stays continuous in front
    cv.rect(5, 11, 14, 15, wd[1])
    cv.rect(6, 11, 13, 12, wd[0])  # dark open slot top
    cv.hline(5, 14, 10, cd[4])     # rear rim
    cv.hline(5, 14, 12, cd[5])     # front top edge of stand
    cv.rect(6, 13, 13, 14, cd[3])  # cedar front panel
    cv.set(9, 13, wh[6])           # tiny blessing label
    cv.set(10, 13, rd[3])
    cv.hline(6, 14, 16, mp[1])     # contact shadow on red cloth

    # Fan of 4 Hamaya (破魔矢) arrows rising from stand (y=1..12)
    # Arrow 1 (left-tilted: tip/fletching up-left x=3..5, shaft down to x=7,y=11)
    cv.line(4, 4, 7, 11, rd[3])
    cv.rect(3, 3, 5, 6, wh[5])
    cv.vline(4, 2, 5, wh[6])
    cv.set(3, 4, cw[4])
    cv.set(5, 6, yl[4])  # gold binding ring

    # Arrow 2 (center-left upright: x=8, y=1..11)
    cv.vline(8, 2, 11, cr[5])
    cv.vline(8, 8, 11, rd[3])
    cv.rect(7, 2, 9, 5, wh[6])
    cv.vline(7, 3, 5, cw[4])
    cv.set(8, 1, yl[5])  # golden sacred arrowhead tip
    cv.set(6, 8, yl[4])  # golden bell charm
    cv.rect(6, 9, 7, 10, cd[5])

    # Arrow 3 (center-right upright: x=11, y=1..11)
    cv.vline(11, 2, 11, rd[4])
    cv.rect(10, 2, 12, 5, wh[6])
    cv.vline(12, 3, 5, wh[4])
    cv.set(11, 1, yl[4])
    cv.set(12, 8, wh[6])
    cv.set(13, 9, wh[5])

    # Arrow 4 (right-tilted: x=14..12, y=4..11)
    cv.line(14, 4, 12, 11, cr[4])
    cv.rect(13, 3, 15, 6, wh[5])
    cv.vline(14, 3, 5, wh[6])
    cv.set(13, 7, rd[3])

    # --- CENTER DISPLAY (x=18..29): Ornate Gold-and-Red Engimono Kumade Lucky Rakes ---
    # Compact warm cedar holder block (x=21..26, y=13..15) preserving visible cream-gold runner!
    cv.rect(21, 13, 26, 15, wd[2])
    cv.hline(21, 26, 13, cd[5])
    cv.rect(22, 14, 25, 15, cd[3])
    # Bamboo rake handle
    cv.vline(23, 9, 14, st[4])
    cv.vline(24, 9, 14, wd[2])
    # Wide arched bamboo rake fan (x=18..29, y=2..10)
    cv.ellipse_fill(23.5, 6.5, 5.8, 4.6, wd[1])
    cv.ellipse_fill(23.5, 6.3, 5.0, 3.8, st[4])
    for tx in range(19, 29, 2):
        cv.vline(tx, 3, 9, st[2])
    # Auspicious green pine sprigs behind kumade fan
    for px, py in ((18, 5), (19, 4), (28, 4), (29, 5), (20, 2), (27, 2)):
        cv.set(px, py, fl[3])
    cv.set(19, 3, fl[5])
    cv.set(28, 3, fl[4])
    # Gleaming Gold Koban oval left (x=19..21, y=5..8)
    cv.rect(19, 5, 21, 8, yl[4])
    cv.vline(20, 5, 8, yl[5])
    cv.set(20, 6, yl[2])
    # Center auspicious Red Daruma / Tai crest (x=22..25, y=3..7)
    cv.rect(22, 3, 25, 7, rd[3])
    cv.rect(23, 3, 24, 4, rd[4])
    cv.rect(23, 4, 24, 5, wh[6])
    cv.set(23, 4, kr[1])
    cv.set(24, 4, yl[5])
    # Gold treasure mallet / coin plaque right (x=26..28, y=5..8)
    cv.rect(26, 5, 28, 8, yl[3])
    cv.set(27, 5, yl[5])
    cv.set(27, 6, yl[4])
    # Festive red & white mizuhiki bow at rake neck (y=9..11)
    cv.hline(21, 26, 9, rd[4])
    cv.hline(22, 25, 10, wh[6])
    cv.set(23, 11, rd[3])
    cv.set(24, 11, wh[5])

    # Small lucky golden mini-koban charm packet resting on front-left of runner (x=19..20, y=15..16)
    cv.rect(19, 15, 20, 16, yl[4])
    cv.set(19, 15, rd[4])
    # Small red-and-white omamori resting on front-right of runner (x=27..28, y=15..16)
    cv.rect(27, 15, 28, 16, rd[4])
    cv.set(28, 15, wh[6])

    # --- RIGHT DISPLAY (x=31..43): Zodiac Ema Plaques & Omamori Tray ---
    # 3/4 Cedar Display Rack/Tray (x=32..43, y=9..16)
    cv.rect(32, 9, 43, 15, wd[1])
    cv.rect(33, 10, 42, 14, cd[2])
    cv.hline(32, 43, 9, cd[4])

    # Two Pentagonal Zodiac Ema (干支絵馬) wooden plaques side-by-side (y=5..11)
    for ex in (33, 38):
        # Pentagon roof peak
        cv.hline(ex + 1, ex + 3, 5, rd[3])
        cv.hline(ex, ex + 4, 6, rd[2])
        # Cedar plaque body
        cv.rect(ex, 7, ex + 4, 10, cd[5])
        cv.hline(ex, ex + 4, 10, cd[4])
        # Cute zodiac white horse/animal motif painted on plaque
        cv.set(ex + 1, 8, wh[6])
        cv.set(ex + 2, 8, wh[6])
        cv.set(ex + 2, 9, wh[5])
        cv.set(ex + 3, 7, wh[6])
        cv.set(ex + 3, 9, rd[4])  # red stamp seal

    # Front row of colorful brocade Omamori amulets neatly lined on counter front (x=32..43, y=13..16)
    omamori_cols = [
        (rd[3], rd[5], yl[4]),
        (nv[3], nv[4], yl[5]),
        (P["pink"][3], P["pink"][5], wh[6]),
        (P["teal"][3], P["teal"][4], yl[4]),
    ]
    for idx, (c_dark, c_lit, c_knot) in enumerate(omamori_cols):
        ox = 32 + idx * 3
        cv.rect(ox, 13, ox + 1, 16, c_dark)
        cv.set(ox, 14, c_lit)
        cv.set(ox, 13, c_knot)

    cv.save("jp-j03-hamaya-kumade-st")


# ---------------------------------------------------------------------------
# 2. jp-j03-chinowa-ring (48x48, 3x3, Class C)
# ---------------------------------------------------------------------------

def gen_chinowa_ring() -> None:
    """
    Iconic Japanese June/summer Nagoshi-no-Harae shrine purification giant woven
    straw-reed ring (chinowa 茅の輪) mounted in a green bamboo frame with white shide.
    CRITICAL: Keep the walk-through center hole cleanly transparent (alpha = 0)!
    """
    cv = Canvas(48, 48)
    kr = P["kuro"]
    wd = P["wood"]
    cd = P["cedar"]
    st = P["straw"]
    ms = P["moss"]
    fl = P["foliage"]
    gn = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    stn = P["stone"]

    # Ground shadows under left and right bamboo support pedestals only
    # (leaving walk-through center x=13..34 clear!)
    cv.rect(3, 44, 12, 46, kr[0])
    cv.rect(36, 44, 45, 46, kr[0])
    # Subtle contact shadow directly beneath the bottom reed arc (y=44..45, x=19..28)
    cv.hline(19, 28, 44, kr[0])
    cv.hline(21, 26, 45, kr[0])

    # Left & Right 3/4 Square Wooden/Sandbag Pedestal Boxes (x=3..10 and x=37..44, y=37..44)
    for bx in (3, 37):
        # 3/4 Top surface (4px deep: y=37..40)
        cv.rect(bx, 37, bx + 7, 44, wd[0])
        cv.rect(bx + 1, 38, bx + 6, 40, cd[4])
        cv.hline(bx + 1, bx + 6, 40, cd[5])  # 1px bright front bevel
        # Gravel/soil ballast fill around bamboo pole base
        cv.rect(bx + 2, 38, bx + 5, 39, stn[3])
        # Front vertical cedar box face (y=41..44)
        cv.rect(bx + 1, 41, bx + 6, 43, cd[2])
        cv.vline(bx + 2, 41, 43, cd[3])
        cv.vline(bx + 5, 41, 43, wd[2])
        cv.hline(bx + 1, bx + 6, 42, wd[1])  # dark iron/wood hoop band

    # Vertical Green Bamboo Frame Posts (left x=5..8, right x=39..42, y=4..39)
    for px in (5, 39):
        for y in range(4, 40):
            if y % 8 == 0:
                # Bamboo node ring
                cv.set(px, y, fl[1])
                cv.set(px + 1, y, st[4])
                cv.set(px + 2, y, st[3])
                cv.set(px + 3, y, fl[0])
            else:
                cv.set(px, y, fl[1])
                cv.set(px + 1, y, gn[4])
                cv.set(px + 2, y, gn[3])
                cv.set(px + 3, y, fl[1])
        # Cut bamboo top cap ellipse
        cv.hline(px + 1, px + 2, 4, st[4])

    # Fresh green bamboo leaf sprays crowning upper corners of posts (y=1..12)
    left_leaves = [
        (3, 3, fl[4]), (2, 4, fl[5]), (1, 5, fl[4]), (4, 2, fl[5]), (3, 6, fl[3]),
        (2, 7, gn[3]), (4, 5, gn[4]), (9, 3, fl[4]), (10, 2, fl[5]), (9, 5, fl[3]),
    ]
    right_leaves = [
        (43, 3, fl[4]), (44, 4, fl[5]), (45, 5, fl[3]), (43, 2, fl[5]), (44, 6, fl[2]),
        (45, 7, gn[2]), (38, 3, fl[4]), (37, 2, fl[5]), (38, 5, fl[3]),
    ]
    for lx, ly, lc in left_leaves + right_leaves:
        cv.set(lx, ly, lc)

    # Top Horizontal Green Bamboo Crossbar (x=2..45, y=6..8) + Shimenawa Rope
    for x in range(2, 46):
        if x % 9 == 4:
            cv.set(x, 6, st[4])
            cv.set(x, 7, st[3])
            cv.set(x, 8, fl[1])
        else:
            cv.set(x, 6, gn[4])
            cv.set(x, 7, gn[3])
            cv.set(x, 8, fl[1])

    # Dark hemp rope lashings where crossbar meets posts
    for rx in (5, 39):
        cv.rect(rx, 6, rx + 3, 8, wd[1])
        cv.set(rx + 1, 6, st[3])
        cv.set(rx + 2, 7, st[2])
        cv.set(rx + 1, 8, wd[2])

    # Thin sacred shimenawa straw rope stretched below bamboo crossbar (y=9..10, x=9..38)
    for x in range(9, 39):
        twist = (x // 2) % 2
        cv.set(x, 9, st[4] if twist == 0 else st[2])
        if x % 4 in (1, 2):
            cv.set(x, 10, st[1])

    # 4 crisp white Shide zigzag streamers hanging from top shimenawa (y=10..14, high above ring!)
    for sx in (12, 18, 29, 35):
        cv.set(sx, 10, wh[6])
        cv.set(sx + 1, 11, wh[5])
        cv.set(sx, 12, wh[6])
        cv.set(sx + 1, 13, cw[4])

    # --- GIANT WOVEN KAYA-STRAW REED RING (Chinowa 茅の輪) ---
    # Center (23.5, 27.5), Outer radius = 16.5, Inner radius = 10.0
    # Inner hole r < 10.0 => 20px diameter completely open transparent hole!
    cx, cy = 23.5, 27.5
    r_out = 16.5
    r_in = 10.0
    r_mid = (r_out + r_in) / 2.0  # 13.25
    tube_r = (r_out - r_in) / 2.0  # 3.25

    for y in range(10, 46):
        for x in range(6, 42):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if r_in <= dist <= r_out:
                # Angle around the ring (0..2pi)
                ang = math.atan2(dy, dx)
                # Cross-sectional position across torus tube (-1 inner .. +1 outer)
                radial_t = (dist - r_mid) / tube_r
                # Top-left 3D directional lighting on torus cross-section:
                # Tube normal in 2D screen space points along (cos(ang)*radial_t, sin(ang)*radial_t)
                nx = math.cos(ang) * radial_t
                ny = math.sin(ang) * radial_t
                # Light vector from top-left (-0.65, -0.75) + front z lift
                nz = math.sqrt(max(0.0, 1.0 - min(1.0, radial_t * radial_t)))
                illum = (-0.55 * nx) + (-0.65 * ny) + (0.52 * nz)

                # Outer / inner 1px outline edge
                if dist >= r_out - 0.85 or dist <= r_in + 0.85:
                    # Outline shaded by top-left vs bottom-right
                    if illum > 0.35:
                        col = ms[1] if ((x + y) % 3 == 0) else st[1]
                    else:
                        col = wd[0]
                    cv.set(x, y, col)
                    continue

                # Spiral reed bundle & binding cord texture
                # 12 diagonal rope bindings around the ring
                bind_phase = ((ang + math.pi) / (2.0 * math.pi)) * 12.0 + radial_t * 0.45
                is_cord = abs(bind_phase - round(bind_phase)) < 0.11

                # Woven fresh kaya grass (mix of warm golden straw + fresh summer sage-moss reeds!)
                fiber = (int(round(ang * 18.0 + dist * 1.7))) % 4
                is_green_reed = (fiber == 0)

                if is_cord:
                    # Sacred hemp/white-red binding cord wrapping the reed bundle
                    cord_idx = int(round(bind_phase)) % 12
                    if cord_idx in (0, 3, 6, 9):
                        col = wh[6] if illum > 0.3 else cw[3]
                    else:
                        col = st[5] if illum > 0.3 else st[3]
                else:
                    if is_green_reed:
                        if illum > 0.55:
                            col = ms[4]
                        elif illum > 0.25:
                            col = ms[3]
                        elif illum > 0.0:
                            col = ms[2]
                        else:
                            col = ms[1]
                    else:
                        if illum > 0.62:
                            col = st[5]
                        elif illum > 0.35:
                            col = st[4]
                        elif illum > 0.10:
                            col = st[3]
                        elif illum > -0.15:
                            col = st[2]
                        else:
                            col = st[1]
                cv.set(x, y, col)

    # Hemp support lashings tying the giant chinowa ring to left, right, and top bamboo frame
    # Left & right horizontal ties (y=26..28)
    cv.rect(6, 26, 8, 28, st[3])
    cv.hline(6, 8, 27, st[4])
    cv.rect(39, 26, 41, 28, st[2])
    cv.hline(39, 41, 27, st[4])
    # Top vertical suspension rope from crossbar to top of chinowa (x=23..24, y=8..11)
    cv.rect(23, 8, 24, 11, st[3])
    cv.vline(23, 8, 11, st[5])

    # Three sacred white Shide paper streamers mounted ON the upper chinowa crest
    # (carefully kept at y <= 17 or outside r_in so center hole r < 9.6 remains 100% transparent!)
    # Top-center red-and-white binding knot & crisp bordered shide on upper reed bundle (x=20..27, y=12..16)
    cv.rect(22, 12, 25, 13, rd[3])
    cv.hline(23, 24, 12, rd[4])
    # Dark reed shadow under shide so bright white paper pops off golden straw!
    for sx, sy in ((21, 14), (20, 15), (26, 14), (27, 15), (22, 16), (25, 16)):
        cv.set(sx, sy, st[1])
    cv.set(22, 14, wh[6])
    cv.set(21, 15, wh[6])
    cv.set(22, 15, cw[4])
    cv.set(21, 16, wh[6])
    cv.set(25, 14, wh[6])
    cv.set(26, 15, wh[5])
    cv.set(25, 15, cw[4])
    cv.set(26, 16, wh[5])

    # Left & right shoulder shide hanging on the outer ring flanks (x=9..11 and x=36..38, y=20..25)
    for sx in (10, 36):
        cv.set(sx - 1, 21, st[1])
        cv.set(sx, 20, rd[3])
        cv.set(sx, 21, wh[6])
        cv.set(sx + 1, 22, wh[5])
        cv.set(sx, 23, wh[6])
        cv.set(sx + 1, 24, cw[4])

    # Small traditional vertical wooden instruction plaque ("茅の輪くぐり" figure-8 diagram board)
    # mounted neatly on left bamboo post (x=3..9, y=18..25)
    cv.rect(3, 18, 9, 25, wd[1])
    cv.rect(4, 19, 8, 24, wh[5])
    cv.hline(3, 9, 18, cd[4])
    # Tiny figure-8 loop & kanji stroke pixels on plaque
    cv.set(6, 20, rd[3])
    cv.set(5, 22, kr[2])
    cv.set(7, 22, kr[2])
    cv.set(6, 23, kr[1])

    # Enforce strict alpha=0 guarantee inside the walk-through center circle (r < 9.6 around 23.5, 27.5)
    for y in range(18, 38):
        for x in range(14, 34):
            if math.hypot(x - cx, y - cy) < 9.6:
                cv.set(x, y, CLEAR)

    cv.save("jp-j03-chinowa-ring")


# ---------------------------------------------------------------------------
# 3. jp-j03-tanabata-bamboo (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def gen_tanabata_bamboo() -> None:
    """
    Joyful July Japanese Tanabata (七夕) festival leafy green bamboo branch
    planted in a traditional rope-bound cedar stand, festooned with fluttering
    red, yellow, pink, blue, and white wish strips (tanzaku) and a fukinagashi streamer.
    """
    cv = Canvas(32, 48)
    kr = P["kuro"]
    wd = P["wood"]
    cd = P["cedar"]
    st = P["straw"]
    fl = P["foliage"]
    gn = P["green"]
    rd = P["red"]
    yl = P["yellow"]
    pk = P["pink"]
    bl = P["blue"]
    wh = P["white"]
    tl = P["teal"]
    stn = P["stone"]

    # Ground shadow at base (y=44..46)
    cv.ellipse_fill(17.0, 45.0, 7.5, 1.8, kr[0])
    cv.ellipse_fill(16.0, 44.5, 6.2, 1.4, kr[1])

    # Traditional 3/4 Cylindrical Cedar Tub / Bamboo-Wrapped Planter Stand (x=10..21, y=37..45)
    # Barrel body (y=39..45)
    for y in range(39, 45):
        for x in range(10, 22):
            if x == 10 or x == 21 or y == 44:
                cv.set(x, y, wd[0])
            elif y in (41, 43):
                # Dark braided rope hoop bands
                cv.set(x, y, kr[1] if x > 17 else kr[2])
            else:
                # Curved wooden stave shading
                if x <= 12:
                    c = cd[3]
                elif x <= 15:
                    c = cd[5]
                elif x <= 18:
                    c = cd[3]
                else:
                    c = cd[1]
                cv.set(x, y, c)
    # 3/4 Elliptical Top Rim of Planter Tub (y=36..39, 4px vertical depth!)
    cv.ellipse_fill(15.5, 38.0, 6.0, 2.1, wd[1])
    cv.ellipse_fill(15.5, 38.0, 5.1, 1.5, cd[5])
    cv.ellipse_fill(15.5, 38.1, 4.0, 1.0, stn[3])  # white river pebbles inside pot
    cv.set(14, 38, stn[5])
    cv.set(17, 38, fl[3])  # bit of moss

    # Main Green Bamboo Culm (stalk curving gracefully from (15,38) up to (16,4))
    stalk_pts: list[tuple[int, int]] = []
    for y in range(4, 39):
        # Gentle natural S-arc
        off = round(math.sin((38 - y) * 0.11) * 1.3)
        sx = 15 + off
        stalk_pts.append((sx, y))
        if y % 7 == 0:
            # Bamboo node joint
            cv.set(sx - 1, y, fl[1])
            cv.set(sx, y, st[4])
            cv.set(sx + 1, y, st[2])
        else:
            cv.set(sx - 1, y, fl[2])
            cv.set(sx, y, gn[4])
            cv.set(sx + 1, y, fl[1])

    # Arching Side Bamboo Branches (left & right tiers: upper, upper-mid, lower-mid, lower)
    branches = [
        # (start_x, start_y, end_x, end_y)
        (16, 8, 7, 5),
        (16, 9, 25, 6),
        (16, 15, 4, 12),
        (16, 16, 27, 13),
        (15, 23, 5, 21),
        (16, 24, 27, 22),
        (15, 31, 7, 29),
        (15, 31, 24, 30),
        (16, 5, 13, 2),
        (16, 5, 20, 2),
    ]
    for x0, y0, x1, y1 in branches:
        cv.line(x0, y0, x1, y1, fl[3])

    # Pointed Lancet Bamboo Leaf Sprays (clustered organic leaf blades, NOT spherical blobs!)
    def draw_leaf_spray(cx: int, cy: int, side: int) -> None:
        # Deep background leaf shadow cluster + 3 diverging pointed bamboo leaves
        cv.set(cx + side, cy, fl[1])
        cv.set(cx + side, cy + 1, fl[2])
        cv.set(cx + side * 2, cy, fl[2])
        cv.line(cx, cy, cx + side * 3, cy - 1, gn[3])
        cv.set(cx + side * 4, cy - 1, fl[5])
        cv.line(cx, cy, cx + side * 3, cy + 2, fl[3])
        cv.set(cx + side * 4, cy + 3, fl[2])
        cv.line(cx, cy - 1, cx + side * 2, cy - 3, fl[5])
        cv.set(cx + side * 2, cy - 2, gn[4])
        cv.set(cx, cy, fl[1])

    leaf_anchors = [
        (8, 5, -1), (13, 3, -1), (19, 3, 1), (24, 6, 1),
        (5, 12, -1), (11, 11, -1), (21, 11, 1), (26, 13, 1),
        (6, 21, -1), (11, 19, -1), (21, 19, 1), (26, 22, 1),
        (8, 29, -1), (23, 30, 1), (15, 14, 1), (14, 26, -1),
    ]
    for lx, ly, lside in leaf_anchors:
        draw_leaf_spray(lx, ly, lside)

    # --- FESTIVE FLUTTERING TANZAKU WISH STRIPS (5 traditional colors: Red, Yellow, Pink, Blue, White + Teal) ---
    def draw_tanzaku(tx: int, ty: int, ramp: list[tuple[int, int, int, int]], flutter: int = 0) -> None:
        """
        Draws a 3x6 fluttering vertical paper wish strip hung by a 1px white string at (tx+1, ty-1).
        flutter: -1 curls left at bottom, +1 curls right at bottom, 0 hangs straight.
        """
        # White hanging thread
        cv.set(tx + 1, ty - 1, wh[5])
        hi = ramp[-1]
        mid = ramp[-2]
        sh = ramp[-3]
        ink_dot = ramp[1]
        for dy in range(6):
            shift = flutter if dy >= 4 else 0
            y = ty + dy
            x = tx + shift
            cv.set(x, y, hi if dy < 4 else mid)
            cv.set(x + 1, y, mid)
            cv.set(x + 2, y, sh)
            # Tiny vertical handwritten wish calligraphy dots down middle column
            if dy in (1, 3, 4):
                cv.set(x + 1, y, ink_dot)

    # Well-spaced joyous constellation of 12 tanzaku strips + 1 ornate Fukinagashi streamer!
    tanzaku_list = [
        (6, 7, rd, -1),      # upper-left vivid crimson
        (11, 6, yl, 0),      # upper-mid-left golden yellow
        (20, 6, bl, 1),      # upper-mid-right sky blue
        (25, 8, pk, 1),      # upper-right sakura pink
        (3, 14, wh, -1),     # mid-left pure white
        (9, 14, pk, 0),      # mid-inner-left pink
        (17, 13, yl, 1),     # center-high gold
        (5, 23, bl, -1),     # lower-mid-left blue
        (11, 22, rd, 0),     # center-left red
        (18, 22, wh, 1),     # center-right white
        (8, 31, yl, -1),     # lower-left yellow
        (21, 31, tl, 1),     # lower-right jade/teal
    ]
    for tx, ty, ramp, flt in tanzaku_list:
        draw_tanzaku(tx, ty, ramp, flt)

    # Iconic Tanabata Kusudama / Fukinagashi (吹き流し) floral ball + trailing ribbons on right (x=24..28, y=15..27)
    cv.set(26, 14, wh[5])  # hanging thread
    # Floral kusudama ball (x=24..28, y=15..18)
    cv.rect(25, 15, 27, 18, pk[4])
    cv.rect(24, 16, 28, 17, pk[3])
    cv.set(25, 16, wh[6])
    cv.set(26, 16, yl[5])
    cv.set(27, 17, rd[4])
    # 3 trailing vertical pastel streamer tails (y=19..27)
    for dy in range(8):
        wobble = 1 if dy >= 5 else 0
        cv.set(24 + wobble, 19 + dy, pk[5] if dy % 2 == 0 else pk[4])
        cv.set(26 + wobble, 19 + dy, yl[5] if dy < 6 else wh[6])
        cv.set(28 + wobble, 19 + min(dy, 6), bl[4] if dy % 2 == 0 else bl[5])

    # Origami golden star / diamond ornament near top-center (x=14..16, y=9..11)
    cv.set(15, 9, yl[5])
    cv.hline(14, 16, 10, yl[4])
    cv.set(15, 10, wh[6])
    cv.set(15, 11, yl[3])

    cv.save("jp-j03-tanabata-bamboo")


# ---------------------------------------------------------------------------
# 4. jp-j03-autumn-maple-bn (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def gen_autumn_maple_bn() -> None:
    """
    Serene Kyoto-temple autumn wooden bench (shogi 床几 draped with scarlet mosen felt
    and visible cedar slat ends) scattered with vivid scarlet and golden momiji maple
    leaves beside a mossy garden stone.
    Strict Class A 3/4 rectangular bench top (7px top surface + 1px front lip + legs).
    """
    cv = Canvas(48, 32)
    kr = P["kuro"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    rd = P["red"]
    mp = P["maple"]
    orng = P["orange"]
    yl = P["yellow"]
    stn = P["stone"]
    fg = P["flagstone"]
    ms = P["moss"]
    fl = P["foliage"]
    tl = P["teal"]
    wh = P["white"]

    # Ground shadows under bench (x=4..34, y=26..29) and mossy stone (x=35..46, y=26..29)
    cv.rect(5, 27, 33, 29, kr[0])
    cv.hline(4, 32, 26, kr[1])
    cv.ellipse_fill(40.5, 27.5, 5.5, 2.0, kr[0])

    # --- BACK BENCH LEGS & CROSS-STRETCHERS (offset higher & darker for 3/4 depth: y=19..25) ---
    for bx in (7, 19, 29):
        cv.rect(bx, 19, bx + 1, 25, dw[1])
    cv.hline(7, 30, 23, dw[2])  # rear horizontal stretcher bar

    # --- FRONT BENCH LEGS & FRONT STRETCHER (y=19..28) ---
    for fx in (4, 16, 27):
        cv.rect(fx, 19, fx + 2, 28, wd[1])
        cv.vline(fx + 1, 19, 27, wd[3])
        cv.set(fx + 1, 28, stn[2])  # stone/wood foot pad
    # Front stretcher rail connecting legs at y=24..25
    cv.hline(6, 27, 24, wd[3])
    cv.hline(6, 27, 25, wd[1])

    # --- STRICT CLASS A 3/4 BENCH TOP (x=2..32, y=10..18) ---
    # 7px rectangular parallel top plane (y=10..16) + 1px front edge (y=17) + 2px frame/drape apron (y=18..19)
    # Outer darkwood outline of rectangular seat slab
    cv.rect(2, 9, 32, 18, wd[0])

    # Exposed warm cedar/bamboo wooden bench slats on Left (x=3..6) and Right (x=28..31) ends
    for y in range(10, 17):
        slat_col = cd[4] if (y % 2 == 0) else cd[3]
        cv.hline(3, 6, y, slat_col)
        cv.hline(28, 31, y, slat_col)
    # Front edge & wooden apron on exposed left/right ends
    cv.hline(3, 6, 17, cd[5])
    cv.hline(28, 31, 17, cd[5])
    cv.hline(3, 6, 18, wd[2])
    cv.hline(28, 31, 18, wd[2])

    # Iconic Kyoto Temple Scarlet Wool Mosen Felt Cloth (緋毛氈) draped neatly over center (x=7..27)
    cv.rect(7, 10, 27, 16, mp[3])
    cv.hline(7, 27, 10, mp[2])      # back cloth edge
    cv.rect(8, 11, 26, 15, rd[2])   # rich crimson wool top
    cv.hline(7, 27, 16, rd[3])      # top-front fold highlight
    cv.hline(7, 27, 17, rd[4])      # 1px crisp front edge highlight
    # Overhanging scarlet cloth drape down front apron (y=18..20, x=7..27)
    cv.hline(7, 27, 18, mp[2])
    cv.hline(7, 27, 19, mp[1])
    cv.hline(7, 27, 20, yl[3])      # subtle gold trim hem along bottom of scarlet drape!
    cv.vline(7, 10, 20, mp[1])
    cv.vline(27, 10, 20, mp[1])

    # Delicate Kyoto teacup on small round wooden coaster on left side of bench (x=8..11, y=11..14)
    cv.rect(8, 13, 11, 14, wd[2])   # dark wood saucer
    cv.rect(9, 11, 10, 13, tl[4])   # celadon green Yunomi teacup
    cv.set(9, 11, wh[5])            # tea rim highlight
    cv.set(10, 12, tl[2])

    # --- RIGHT SIDE: WEATHERED MOSSY KYOTO TEMPLE GARDEN STONE (x=34..45, y=14..28) ---
    # Layered organic garden boulder
    cv.ellipse_fill(39.8, 22.5, 5.8, 5.2, stn[0])
    cv.ellipse_fill(39.5, 22.0, 5.0, 4.5, stn[2])
    cv.ellipse_fill(38.8, 20.5, 4.2, 3.5, stn[3])
    cv.ellipse_fill(38.2, 18.8, 3.2, 2.5, stn[4])
    # Faceted rock planes & crevices
    cv.hline(36, 40, 17, stn[5])
    cv.line(36, 21, 41, 23, stn[1])
    cv.line(41, 23, 44, 21, stn[1])
    cv.rect(36, 24, 43, 26, fg[1])
    cv.hline(35, 43, 27, stn[0])

    # Lush cushions of velvety green temple moss blanketing upper rock shoulders (y=15..23)
    moss_blobs = [
        (37, 16, ms[4]), (38, 16, ms[5]), (39, 16, ms[4]), (40, 17, ms[3]),
        (36, 17, ms[4]), (37, 17, ms[3]), (38, 17, fl[4]), (39, 17, ms[3]),
        (35, 18, ms[3]), (36, 18, fl[3]), (37, 18, ms[2]), (41, 18, ms[3]),
        (42, 19, ms[4]), (41, 19, ms[2]), (42, 20, fl[3]), (43, 20, ms[2]),
        (35, 22, ms[2]), (36, 23, ms[3]), (37, 23, fl[2]),
    ]
    for mx, my, mc in moss_blobs:
        cv.set(mx, my, mc)

    # Graceful low Kyoto dwarf momiji (autumn maple) twig arching from behind the mossy stone (x=34..46, y=3..16)
    cv.line(41, 16, 42, 9, wd[1])
    cv.line(42, 9, 37, 5, wd[2])
    cv.line(42, 10, 45, 7, wd[1])
    # Clustered scarlet, vermilion, and golden momiji foliage sprays on the dwarf branch
    canopy_clusters = [
        # (cx, cy, c_sh, c_mid, c_hi)
        (36, 5, mp[2], rd[3], rd[4]),
        (40, 4, mp[3], rd[4], orng[4]),
        (44, 6, rd[2], orng[3], yl[4]),
        (38, 8, mp[2], rd[3], orng[4]),
        (44, 10, mp[2], rd[3], rd[4]),
    ]
    for ccx, ccy, c_sh, c_mid, c_hi in canopy_clusters:
        cv.rect(ccx - 1, ccy - 1, ccx + 1, ccy + 1, c_sh)
        cv.set(ccx, ccy, c_mid)
        cv.set(ccx - 1, ccy - 1, c_hi)
        cv.set(ccx + 1, ccy, c_mid)
        cv.set(ccx, ccy - 1, c_hi)

    # --- SCATTERED VIVID SCARLET, VERMILION & GOLDEN AUTUMN MAPLE LEAVES (Momiji 紅葉) ---
    def draw_maple_leaf(lx: int, ly: int, c_sh: tuple[int, int, int, int], c_main: tuple[int, int, int, int], c_tip: tuple[int, int, int, int]) -> None:
        # Crisp 3-lobed pixel momiji leaf with 1px contact shadow underneath
        cv.set(lx, ly + 1, c_sh)
        cv.set(lx, ly, c_main)
        cv.set(lx - 1, ly, c_tip)
        cv.set(lx + 1, ly, c_main)
        cv.set(lx, ly - 1, c_tip)

    # Maple leaves resting on the bench top (both on scarlet cloth and wooden ends!)
    draw_maple_leaf(5, 13, wd[2], orng[4], yl[5])     # golden-orange leaf on left cedar slats
    draw_maple_leaf(15, 13, mp[1], orng[4], yl[5])    # bright gold momiji contrasting on scarlet cloth
    draw_maple_leaf(22, 12, mp[1], yl[4], yl[5])      # luminous yellow-gold momiji on scarlet cloth
    cv.set(24, 15, orng[5])                           # single fallen amber leaflet
    draw_maple_leaf(29, 14, wd[2], rd[3], rd[5])      # vivid scarlet momiji on right cedar slats

    # Maple leaves resting on the mossy stone
    draw_maple_leaf(39, 19, stn[1], rd[4], orng[4])
    cv.set(42, 18, yl[5])
    cv.set(36, 20, rd[4])

    # Scattered autumn leaf drift on the ground around bench legs and mossy rock (y=26..30)
    ground_leaves = [
        (3, 28, rd[4]), (4, 29, mp[4]), (8, 29, orng[4]), (9, 28, yl[4]),
        (13, 28, rd[4]), (14, 29, orng[5]), (19, 29, mp[4]), (21, 28, yl[5]),
        (25, 29, rd[3]), (26, 29, orng[4]), (31, 28, rd[4]), (32, 29, yl[4]),
        (34, 27, orng[4]), (35, 28, rd[4]), (38, 28, yl[5]), (43, 28, rd[4]),
        (44, 27, orng[4]), (45, 28, mp[3]),
    ]
    for gx, gy, gc in ground_leaves:
        cv.set(gx, gy, gc)

    cv.save("jp-j03-autumn-maple-bn")


# ---------------------------------------------------------------------------
# 5. jp-j03-dondoyaki-fire (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_dondoyaki_fire() -> None:
    """
    Traditional Japanese New Year shrine Dondoyaki (どんど焼き / Sagicho) bonfire stack
    of green bamboo poles, bundled golden rice-straw sheaves, and ceremonial New Year
    ofuda/shimenawa surrounded by a stone fire-ring, glowing with crimson-orange flames
    and rising golden sparks.
    """
    cv = Canvas(48, 32)
    kr = P["kuro"]
    wd = P["wood"]
    st = P["straw"]
    fl = P["foliage"]
    gn = P["green"]
    ms = P["moss"]
    rd = P["red"]
    mp = P["maple"]
    orng = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    stn = P["stone"]
    br = P["brick"]

    # Ground shadow under stone fire ring (x=6..43, y=25..30)
    cv.ellipse_fill(24.5, 26.5, 18.5, 4.2, kr[0])

    # --- BACK HALF OF STONE FIRE RING & CHARCOAL ASH BED (y=19..27) ---
    cv.ellipse_fill(24.0, 24.0, 16.5, 4.2, kr[1])
    cv.ellipse_fill(24.0, 24.0, 14.5, 3.3, wd[0])
    # Glowing bed of red-orange coals inside fire pit (y=22..26, x=12..36)
    for y in range(22, 27):
        for x in range(12, 37):
            if ((x - 24) / 12.5) ** 2 + ((y - 24.0) / 2.6) ** 2 <= 1.0:
                v = (x * 7 + y * 13) % 5
                if v == 0:
                    cv.set(x, y, orng[4])
                elif v in (1, 2):
                    cv.set(x, y, rd[3])
                else:
                    cv.set(x, y, mp[1])

    # Back & Side Ring Boulders (firelit warm inner faces!)
    back_stones = [
        (8, 23, 3, 2), (11, 21, 3, 2), (36, 21, 3, 2), (39, 23, 3, 2),
    ]
    for sx, sy, rx, ry in back_stones:
        cv.ellipse_fill(sx, sy, rx, ry, stn[0])
        cv.ellipse_fill(sx, sy - 0.3, rx - 0.8, ry - 0.6, stn[2])
        # Warm fire-glow highlight facing center
        gx = sx + (1 if sx < 24 else -1)
        cv.set(gx, sy, br[5])

    # --- CONICAL BAMBOO & STRAW SHEAF TEEPEE PYRE (y=2..25, x=9..38) ---
    # Stacked conical rice-straw sheaves (わら束) forming a wide ceremonial yagura base (y=11..25)
    for y in range(11, 26):
        t = (y - 11) / 14.0  # 0 near upper waist .. 1 at wide base
        half_w = int(round(3.0 + t * 11.5))
        for x in range(24 - half_w, 24 + half_w + 1):
            strand = (x + (y // 2)) % 4
            if x == 24 - half_w or x == 24 + half_w:
                cv.set(x, y, wd[0])
            elif strand == 0:
                cv.set(x, y, st[1] if x > 28 else st[2])
            elif strand == 1:
                cv.set(x, y, st[4])
            elif strand == 2:
                cv.set(x, y, st[3])
            else:
                cv.set(x, y, ms[2] if y < 16 else br[4])

    # Crossed Green Bamboo Teepee Poles rising all the way from outer base through top crossover apex!
    # Notice how they cross at (24, 6) and flare into green bamboo tips + leaves at y=1..6!
    bamboo_poles = [
        (10, 24, 27, 2, fl[2], gn[4]),   # left-base -> upper-right tip
        (14, 24, 25, 2, fl[1], fl[4]),
        (37, 24, 20, 2, fl[1], gn[3]),   # right-base -> upper-left tip
        (33, 24, 22, 2, fl[2], fl[4]),
        (23, 24, 24, 1, fl[2], gn[4]),   # central vertical pole
    ]
    for x0, y0, x1, y1, c_sh, c_hi in bamboo_poles:
        cv.line(x0, y0, x1, y1, c_sh)
        cv.line(x0 - 1 if x0 < 24 else x0, y0 - 1, x1, y1, c_hi)

    # Hemp rope lashing at the upper bamboo teepee crossover (x=22..25, y=5..6)
    cv.rect(22, 5, 25, 6, st[4])
    cv.hline(22, 25, 6, wd[2])

    # Green bamboo leaf tufts on the protruding crossed bamboo pole tips (y=1..6)
    for lx, ly, lc in (
        (18, 3, fl[4]), (17, 4, gn[3]), (19, 2, fl[5]),
        (28, 3, fl[4]), (29, 4, gn[3]), (27, 2, fl[5]),
        (24, 1, fl[5]),
    ):
        cv.set(lx, ly, lc)

    # Horizontal shimenawa straw rope & tucked New Year ofuda talismans visible on outer flanks! (y=16..22)
    cv.hline(14, 33, 16, st[5])
    cv.hline(14, 33, 17, wd[2])
    # Visible white ofuda slips & red daruma/mizuhiki on left/right straw flanks (outside central blaze)
    cv.rect(12, 18, 14, 22, wh[5])
    cv.vline(13, 18, 21, wh[6])
    cv.set(13, 20, rd[3])
    cv.rect(33, 18, 35, 22, wh[5])
    cv.set(34, 19, rd[4])
    cv.set(34, 21, kr[2])

    # --- JAGGED, DANCING CRIMSON-ORANGE FLAME TONGUES LICKING THROUGH THE PYRE (y=6..25) ---
    # Instead of covering the whole straw cone, carve distinct dancing flame tongues
    # so the green bamboo poles and golden straw sheaves remain clearly readable on both flanks!
    tongues = [
        # (base_x, tip_x, base_y, tip_y, base_hw)
        (24.0, 23.0, 24, 6, 4.4),    # tall central flame lick
        (19.5, 17.5, 24, 10, 2.8),   # curling left flame tongue
        (28.5, 30.0, 24, 9, 3.0),    # curling right flame tongue
        (15.5, 15.0, 24, 16, 1.8),   # low outer-left lick
        (32.5, 33.0, 24, 15, 1.9),   # low outer-right lick
    ]
    # Pass 1: Deep crimson outer flame silhouette
    for bx, tx, by, ty, hw in tongues:
        h = by - ty
        for y in range(ty, by + 1):
            p = (y - ty) / max(1, h)  # 0 at tip -> 1 at base
            cx_y = tx + (bx - tx) * p + math.sin(y * 1.1 + bx) * 0.55
            w = hw * (p ** 0.65) * (1.0 - 0.18 * (p ** 3))
            for x in range(int(round(cx_y - w)), int(round(cx_y + w)) + 1):
                cv.set(x, y, rd[2] if p < 0.35 else rd[3])

    # Pass 2: Bright vermilion-orange mid flame tongues
    for bx, tx, by, ty, hw in tongues:
        ty2 = ty + 2
        h = by - ty2
        if h <= 1:
            continue
        for y in range(ty2, by + 1):
            p = (y - ty2) / max(1, h)
            cx_y = tx + (bx - tx) * p + math.sin(y * 1.05 + bx) * 0.45
            w = max(0.0, (hw - 0.9) * (p ** 0.65))
            if w < 0.3:
                continue
            for x in range(int(round(cx_y - w)), int(round(cx_y + w)) + 1):
                cv.set(x, y, orng[3] if p < 0.4 else orng[4])

    # Pass 3: Luminous golden-yellow & white-hot core tongues
    core_tongues = [
        (24.0, 23.5, 24, 10, 2.7),
        (19.5, 18.5, 24, 14, 1.5),
        (28.5, 29.5, 24, 13, 1.6),
    ]
    for bx, tx, by, ty, hw in core_tongues:
        h = by - ty
        for y in range(ty, by + 1):
            p = (y - ty) / max(1, h)
            cx_y = tx + (bx - tx) * p
            w = hw * (p ** 0.7)
            for x in range(int(round(cx_y - w)), int(round(cx_y + w)) + 1):
                if abs(x - cx_y) <= 0.9 and y >= 18:
                    cv.set(x, y, cr[6])
                else:
                    cv.set(x, y, yl[5] if p > 0.35 else yl[4])

    # Detached flame wisps & rising glowing sparks/embers around the bamboo apex (y=1..13)
    sparks = [
        (22, 4, orng[5]), (21, 2, yl[5]), (26, 4, orng[4]), (25, 1, yl[5]),
        (16, 7, rd[4]), (15, 4, orng[5]), (13, 10, yl[5]), (11, 13, rd[4]),
        (31, 6, orng[4]), (33, 3, yl[5]), (35, 9, orng[5]), (37, 12, rd[4]),
    ]
    for sx, sy, sc in sparks:
        cv.set(sx, sy, sc)

    # --- FRONT HALF OF 3/4 STONE FIRE RING & CHARRED LOG ENDS (y=23..29) ---
    # Charred firewood log ends peeking under front flames (y=23..25)
    for lx in (14, 18, 22, 26, 30, 33):
        cv.rect(lx, 24, lx + 2, 25, wd[1])
        cv.set(lx + 1, 24, orng[3])

    front_stones = [
        (9, 25, 3.0, 2.2),
        (14, 26, 3.3, 2.2),
        (20, 27, 3.5, 2.2),
        (27, 27, 3.5, 2.2),
        (33, 26, 3.3, 2.2),
        (38, 25, 3.0, 2.2),
    ]
    for sx, sy, rx, ry in front_stones:
        cv.ellipse_fill(sx, sy, rx, ry, stn[0])
        cv.ellipse_fill(sx, sy - 0.3, rx - 0.8, ry - 0.7, stn[2])
        # Top inner edge catches warm orange firelight!
        cv.hline(int(sx - 1), int(sx + 1), int(sy - 1), br[5] if 15 <= sx <= 32 else stn[4])
        cv.hline(int(sx - 1), int(sx + 1), int(sy + 1), stn[1])

    cv.save("jp-j03-dondoyaki-fire")


# ---------------------------------------------------------------------------
# 6. jp-j03-mochi-usu-kine (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_mochi_usu_kine() -> None:
    """
    Festive carved keyaki-log Japanese mochi-pounding mortar (usu 臼) filled with
    plump glossy white rice cake beside two T-shaped wooden mallets (kine 杵)
    and a stacked square cedar rice steamer (seiro せいろ) on a small stove.
    """
    cv = Canvas(32, 32)
    kr = P["kuro"]
    wd = P["wood"]
    cd = P["cedar"]
    st = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    orng = P["orange"]
    rd = P["red"]
    stn = P["stone"]

    # Ground shadows & woven straw work-mat under the usu mortar (y=25..30)
    cv.rect(3, 26, 29, 30, kr[0])
    # Woven golden straw mat (mushiro 筵) under the mortar (x=3..20, y=26..29)
    cv.rect(3, 26, 20, 29, wd[1])
    for y in range(27, 29):
        for x in range(4, 20):
            cv.set(x, y, st[3] if (x + y) % 2 == 0 else st[2])

    # --- RIGHT-BACK: STACKED SQUARE CEDAR STEAMER (Seiro せいろ) ON KAMADO STOVE (x=19..30, y=3..25) ---
    # Small dark iron/clay kamado brazier base (x=20..29, y=18..25)
    cv.rect(20, 18, 29, 25, kr[1])
    cv.rect(21, 19, 28, 24, kr[2])
    cv.hline(20, 29, 18, stn[3])  # stove rim
    # Glowing orange firebox opening at bottom front (x=23..26, y=22..24)
    cv.rect(23, 22, 26, 24, wd[0])
    cv.hline(24, 25, 23, orng[4])
    cv.set(24, 22, rd[3])
    cv.set(25, 23, P["yellow"][5])

    # Two stacked 3/4 square cedar steamer boxes (seiro, x=19..30, y=9..18)
    cv.rect(19, 9, 30, 18, wd[1])
    # Lower steamer tier (y=15..17) with bamboo binding strip
    cv.rect(20, 15, 29, 17, cd[3])
    cv.hline(20, 29, 16, st[3])
    cv.vline(20, 15, 17, cd[4])
    cv.hline(20, 29, 14, wd[1])  # tier seam
    # Upper steamer tier (y=12..14) with bamboo binding strip
    cv.rect(20, 12, 29, 14, cd[4])
    cv.hline(20, 29, 13, st[4])
    cv.vline(28, 12, 17, cd[2])
    # 3/4 Square Steamer Lid Top Surface (3px top depth: y=9..11)
    cv.rect(20, 9, 29, 11, cd[5])
    cv.hline(20, 29, 11, cd[6])  # bright front lid bevel
    # Wooden handle bar across lid top
    cv.hline(22, 27, 10, wd[3])
    cv.hline(23, 26, 9, cd[6])
    # Soft white steam wisps curling above steamer lid (y=2..8)
    for sx, sy, sc in (
        (24, 7, wh[5]), (25, 6, wh[6]), (23, 5, cw[4]),
        (25, 4, wh[6]), (26, 3, cw[3]), (24, 2, cw[4]),
    ):
        cv.set(sx, sy, sc)

    # --- BACK MALLET (Kine #1) propped upright on far left of usu (x=2..7, y=7..25) ---
    # Long wooden shaft rising at slight angle
    cv.line(4, 22, 5, 7, wd[2])
    cv.line(5, 22, 6, 7, cd[5])
    # Heavy T-shaped cylindrical mallet head at bottom-left (x=1..7, y=21..25)
    cv.rect(1, 21, 7, 25, wd[1])
    cv.rect(2, 22, 6, 24, cd[3])
    cv.hline(2, 6, 22, cd[5])
    cv.vline(6, 22, 24, cd[4])  # bright struck face of mallet

    # --- CENTER-LEFT: CARVED KEYAKI LOG MORTAR (Usu 臼, x=5..19, y=10..28) ---
    # Classic waisted hourglass carved tree trunk body (y=14..28)
    for y in range(14, 28):
        # Hourglass waist pinch around y=21
        pinch = 1 if 19 <= y <= 23 else 0
        x0 = 5 + pinch
        x1 = 19 - pinch
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 27:
                cv.set(x, y, wd[0])
            else:
                rel = (x - x0) / max(1, (x1 - x0))
                if rel < 0.22:
                    c = cd[3]
                elif rel < 0.52:
                    c = cd[5] if (y not in (20, 21)) else cd[4]
                elif rel < 0.78:
                    c = cd[3]
                else:
                    c = cd[1]
                # Subtle carved horizontal chime bands around waist
                if y in (20, 22) and 0.2 <= rel <= 0.8:
                    c = wd[2] if rel > 0.5 else cd[2]
                cv.set(x, y, c)

    # 3/4 Elliptical Carved Rim of Usu Mortar (y=10..16, 7px vertical ellipse depth!)
    cv.ellipse_fill(12.0, 13.0, 7.2, 3.4, wd[0])
    cv.ellipse_fill(12.0, 13.0, 6.4, 2.7, cd[5])
    cv.hline(8, 16, 15, cd[6])  # front rim specular wood highlight
    # Recessed dark inner mortar bowl
    cv.ellipse_fill(12.0, 13.0, 4.8, 1.9, wd[2])
    cv.ellipse_fill(12.0, 12.8, 4.3, 1.5, wd[1])

    # PLUMP GLOSSY WHITE MOCHI RICE CAKE DOUGH mounded inside the usu bowl! (x=8..16, y=10..14)
    cv.ellipse_fill(12.0, 12.6, 3.9, 2.0, cw[3])
    cv.ellipse_fill(12.0, 12.2, 3.5, 1.8, wh[5])
    cv.ellipse_fill(11.6, 11.7, 2.5, 1.2, wh[6])
    cv.set(10, 11, wh[6])
    cv.set(13, 13, cr[5])  # soft warm bounce shadow on plump mochi underside

    # --- FRONT MALLET (Kine #2) leaning cleanly against right rim of usu (x=16..26, y=14..29) ---
    # Crisp 1px dark outline + bright pale-hinoki shaft so it separates cleanly from cedar usu!
    cv.line(21, 25, 17, 14, wd[0])
    cv.line(22, 25, 18, 14, cr[5])
    cv.line(23, 25, 19, 14, cd[4])
    # Heavy cylindrical wooden mallet head resting on foreground right (x=18..26, y=25..29)
    cv.rect(18, 25, 26, 29, wd[0])
    cv.rect(19, 26, 25, 28, cd[4])
    cv.hline(19, 25, 25, cr[5])  # bright 3/4 cylinder top highlight
    # Circular left striking face (x=18..20, y=26..28) with sticky white mochi dab!
    cv.rect(18, 26, 20, 28, cd[5])
    cv.set(19, 26, wh[6])
    cv.set(19, 27, wh[5])

    cv.save("jp-j03-mochi-usu-kine")


# ---------------------------------------------------------------------------
# 7. jp-j03-old-ofuda-box (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------

def gen_old_ofuda_box() -> None:
    """
    Traditional cedar-wood shrine drop-off kiosk box (古札納め所 kosatsu-osamedokoro)
    for returning old paper amulets and talismans sheltered under a small kawara-tiled eave.
    Strict Class A 3/4 parallel horizontal architecture (zero trapezoid, zero side walls).
    """
    cv = Canvas(32, 32)
    kr = P["kuro"]
    kw = P["kawara"]
    wd = P["wood"]
    cd = P["cedar"]
    stn = P["stone"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    nv = P["navy"]

    # Ground shadow (y=29..30, x=4..29)
    cv.rect(4, 29, 29, 30, kr[0])
    cv.hline(3, 28, 29, kr[1])

    # Granite foundation foot-stones under left & right posts (y=27..29)
    cv.rect(4, 27, 8, 29, stn[1])
    cv.hline(4, 8, 27, stn[4])
    cv.hline(5, 7, 28, stn[3])
    cv.rect(23, 27, 27, 29, stn[1])
    cv.hline(23, 27, 27, stn[4])
    cv.hline(24, 26, 28, stn[2])

    # --- SMALL SHELTERING KAWARA TILED EAVE ROOF (x=2..29, y=2..10 — 9px deep 3/4 roof!) ---
    cv.rect(2, 2, 29, 10, kw[0])
    # Ornate ridge beam (munagi) at y=2..3 with gold/silver end caps
    cv.hline(3, 28, 2, kw[5])
    cv.hline(3, 28, 3, kw[2])
    cv.rect(2, 2, 3, 3, kw[6])
    cv.rect(28, 2, 29, 3, kw[6])
    cv.set(3, 2, yl[4])
    cv.set(28, 2, yl[4])

    # 3/4 Sloped Kawara Roof Ribs (y=4..9)
    for x in range(3, 29):
        is_rib = (x % 3 == 0)
        for y in range(4, 10):
            if is_rib:
                c = kw[5] if y < 7 else kw[6]
            else:
                c = kw[2] if y == 4 else (kw[3] if y < 8 else kw[4])
            cv.set(x, y, c)
    # Crisp roof front eave drip tiles (nokisaki) at y=10
    for x in range(2, 30):
        cv.set(x, 10, kw[6] if (x % 3 == 0) else kw[1])

    # Under-eave shadow & wooden shelter posts (y=11..14)
    cv.rect(4, 11, 27, 12, wd[0])
    # Left & Right stout cedar posts rising from box corners to roof eave
    cv.rect(4, 11, 5, 27, wd[1])
    cv.vline(5, 12, 26, cd[3])
    cv.rect(26, 11, 27, 27, wd[0])
    cv.vline(26, 12, 26, cd[2])

    # --- CEDAR DROP-OFF BIN BODY (x=5..26, y=13..27 — Class A 3/4 open top bin + front panel) ---
    # 3/4 Open Top Drop-In Hopper (5px deep: y=13..17)
    cv.rect(5, 13, 26, 17, wd[0])
    cv.hline(5, 26, 13, cd[3])  # back rim of wooden hopper
    cv.rect(6, 14, 25, 16, wd[1])  # recessed dark interior of drop-off bin

    # Returned Old Paper Ofuda Talismans, Hamaya & Omamori visibly piled inside the slot! (x=7..24, y=13..16)
    # White paper ofuda slips angled neatly inside
    cv.rect(7, 14, 10, 16, wh[5])
    cv.set(8, 15, rd[3])  # red shrine vermilion seal on old ofuda
    cv.rect(11, 13, 14, 16, cr[5])
    cv.set(12, 14, kr[2])
    cv.set(13, 15, rd[3])
    cv.rect(15, 14, 18, 16, wh[6])
    cv.set(16, 15, kr[2])
    # Returned white-feather arrow tail & brocade omamori charms on right side of hopper
    cv.line(19, 16, 22, 13, rd[3])
    cv.rect(21, 12, 23, 14, wh[6])  # returned hamaya feather sticking slightly out!
    cv.rect(22, 15, 24, 16, nv[4])
    cv.set(23, 15, yl[4])

    # Crisp 1px Front Wooden Rim of Bin (y=17) + 1px Overhang Shadow (y=18)
    cv.hline(4, 27, 17, cd[5])
    cv.hline(5, 26, 18, wd[1])

    # Front Vertical Slatted Cedar Box Face (y=19..27, x=5..26)
    for x in range(6, 26):
        plank_col = cd[2] if (x % 4 == 0) else (cd[4] if x < 16 else cd[3])
        for y in range(19, 27):
            cv.set(x, y, plank_col)
    # Bottom cedar sill & dark iron corner fittings
    cv.hline(4, 27, 27, wd[1])
    cv.hline(5, 26, 26, cd[2])
    for ix, iy in ((6, 19), (25, 19), (6, 26), (25, 26)):
        cv.set(ix, iy, kr[1])

    # Official Vertical White Signboard on Front Panel ("古札納所" — x=13..18, y=19..26)
    cv.rect(12, 19, 19, 26, wd[1])
    cv.rect(13, 20, 18, 25, wh[6])
    cv.vline(18, 20, 25, wh[4])
    # Crisp vertical kanji calligraphy strokes down the center sign
    cv.hline(15, 16, 21, kr[1])
    cv.set(15, 22, kr[2])
    cv.hline(15, 16, 23, kr[1])
    cv.set(16, 24, kr[1])
    cv.set(14, 24, rd[3])  # tiny red shrine seal stamp at lower-left of sign

    cv.save("jp-j03-old-ofuda-box")


# ---------------------------------------------------------------------------
# 8. jp-j03-kagura-drum-set (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_kagura_drum_set() -> None:
    """
    Sacred Japanese Shinto kagura ceremonial taiko drum (神楽太鼓) suspended in an
    ornate black-and-vermilion gilded stand (with mitsudomoe crest & golden flame finial),
    paired with a ceremonial hinoki offering stand holding a golden kagura-suzu
    shrine-maiden hand-bell (with 5-color ribbons) and a folded white gohei wand.
    """
    cv = Canvas(48, 32)
    kr = P["kuro"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    gn = P["green"]
    bl = P["blue"]

    # Ground shadows under drum stand (x=3..28) and ritual table (x=29..46)
    cv.rect(4, 28, 27, 30, kr[0])
    cv.rect(30, 28, 46, 30, kr[0])

    # =========================================================================
    # LEFT-CENTER (x=3..27): SACRED SHINTO KAGURA TAIKO DRUM ON GILDED STAND
    # =========================================================================
    # Back feet of drum stand (3/4 depth offset higher & darker at y=25..27)
    cv.rect(6, 25, 8, 27, dw[1])
    cv.rect(22, 25, 24, 27, dw[1])
    cv.hline(7, 23, 25, dw[2])

    # Drum 3/4 Barrel Body Depth peeking behind upper-right of circular drumhead!
    # (Gives unmistakable 3D cylindrical volume to the suspended taiko)
    cv.ellipse_fill(16.8, 14.5, 7.6, 7.4, mp[0])
    cv.ellipse_fill(16.5, 14.5, 7.0, 6.8, rd[2])
    # Golden tuning ropes / tack bands across crimson drum barrel
    for gy in (10, 13, 16, 19):
        cv.hline(19, 23, gy, yl[3])

    # FrontCircular Taiko Drumhead (cx=14.5, cy=15.5, r=7.2)
    dcx, dcy = 14.5, 15.5
    cv.ellipse_fill(dcx, dcy, 7.4, 7.4, wd[0])       # dark lacquered rim
    cv.ellipse_fill(dcx, dcy, 6.5, 6.5, rd[3])       # crimson drum rim bevel
    cv.ellipse_fill(dcx, dcy, 5.6, 5.6, cr[4])       # taut hide outer shade
    cv.ellipse_fill(dcx - 0.3, dcy - 0.3, 4.9, 4.9, cr[6])  # bright taut hide face

    # Black iron tack studs (byou) around the drumhead perimeter
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        bx = int(round(dcx + math.cos(rad) * 5.3))
        by = int(round(dcy + math.sin(rad) * 5.3))
        cv.set(bx, by, kr[1])

    # Sacred Three-Comma Mitsudomoe (三つ巴) Crest in center of drumhead!
    # Three swirling dark-gold/ink commas around center (14.5, 15.5)
    cv.set(14, 13, kr[1])
    cv.set(15, 13, kr[1])
    cv.set(16, 14, yl[2])
    cv.set(12, 16, kr[1])
    cv.set(13, 17, kr[1])
    cv.set(12, 15, yl[2])
    cv.set(16, 17, kr[1])
    cv.set(17, 16, kr[1])
    cv.set(15, 18, yl[2])

    # Ornate Black-and-Vermilion Lacquered Yagura Frame Stand with Gilded Fittings
    # Left & Right vertical pillars (x=4..6 and x=23..25, y=6..28)
    for px in (4, 23):
        cv.rect(px, 6, px + 2, 28, kr[0])
        cv.vline(px + 1, 7, 27, rd[2] if px == 4 else mp[2])
        # Gilded bronze collars at top, middle, and base!
        for gy in (7, 16, 26):
            cv.hline(px, px + 2, gy, yl[4])
            cv.set(px + 1, gy, yl[5])

    # Front horizontal base sill feet (x=3..8 and x=21..26, y=27..29) + lower crossbar
    cv.rect(3, 27, 8, 29, kr[1])
    cv.hline(3, 8, 27, yl[4])
    cv.rect(21, 27, 26, 29, kr[1])
    cv.hline(21, 26, 27, yl[3])
    cv.hline(6, 23, 24, kr[1])
    cv.hline(6, 23, 23, rd[2])

    # Pair of pale hinoki wooden Bachi drumsticks resting on lower rack (x=11..19, y=23..24)
    cv.hline(10, 18, 23, cr[6])
    cv.hline(11, 19, 24, cr[5])

    # Upper Curved Shrine Kasagi Crossbeam (x=2..27, y=5..7) + Golden Flame Finial (y=1..4)
    cv.hline(2, 27, 5, yl[4])
    cv.hline(3, 26, 6, rd[3])
    cv.hline(4, 25, 7, kr[1])
    cv.set(2, 4, yl[5])   # upturned left tip
    cv.set(27, 4, yl[4])  # upturned right tip

    # Golden Kaen-Giboshi (sacred flame jewel finial) crowning top center (x=13..16, y=1..4)
    cv.rect(14, 2, 15, 4, yl[4])
    cv.set(14, 1, yl[5])
    cv.set(13, 3, orng_c := P["orange"][4])
    cv.set(16, 3, orng_c)
    cv.set(14, 3, cr[6])

    # =========================================================================
    # RIGHT (x=29..46): CEREMONIAL HINOKI STAND WITH KAGURA-SUZU BELL & GOHEI WAND
    # =========================================================================
    # Low 3/4 Hinoki / Vermilion Ritual Offering Table (An 案, x=29..45, y=16..29)
    # Back legs (offset higher at y=21..26)
    cv.vline(31, 21, 26, wd[1])
    cv.vline(43, 21, 26, wd[1])
    # Front legs (y=21..29)
    cv.rect(30, 21, 31, 29, wd[1])
    cv.vline(30, 21, 28, cd[4])
    cv.rect(44, 21, 45, 29, wd[0])
    cv.vline(44, 21, 28, cd[3])
    cv.hline(31, 44, 25, wd[2])  # lower stretcher rail

    # Strict 5px 3/4 Rectangular Table Top (y=16..20, x=29..45)
    cv.rect(29, 15, 45, 21, wd[0])
    cv.rect(30, 16, 44, 19, cd[5])   # pale sacred hinoki cypress top
    cv.hline(30, 44, 16, cd[4])
    cv.hline(30, 44, 19, cd[6])      # 1px crisp front edge
    cv.hline(30, 44, 20, rd[3])      # vermilion front apron trim

    # --- GOLDEN KAGURA-SUZU (神楽鈴) SHRINE-MAIDEN HAND BELL (x=30..37, y=8..24) ---
    # Red-lacquered grip handle resting angled on left side of table (x=32..34, y=15..18)
    cv.line(33, 14, 32, 18, rd[3])
    cv.set(33, 16, rd[4])
    cv.set(33, 18, yl[4])  # gold pommel ring
    # 3-tiered pyramid cluster of gleaming golden bells (x=31..36, y=8..14)
    bell_coords = [
        (33, 8, yl[5]), (34, 8, yl[4]),                           # top tier (2 bells)
        (32, 10, yl[5]), (33, 10, cr[6]), (34, 10, yl[4]), (35, 10, yl[3]),  # mid tier (4 bells)
        (31, 12, yl[4]), (32, 12, yl[5]), (33, 12, yl[4]), (34, 12, cr[6]), (35, 12, yl[4]), (36, 12, yl[3]),  # lower tier (6 bells)
    ]
    cv.rect(32, 9, 35, 13, yl[2])  # dark brass inner stem shadow
    for bx, by, bc in bell_coords:
        cv.set(bx, by, bc)
        cv.set(bx, by + 1, yl[2])
    # Five-colored sacred Goshiki silk ribbons trailing from handle over table front edge! (y=18..24)
    cv.vline(31, 18, 23, rd[4])
    cv.vline(32, 18, 24, wh[6])
    cv.vline(33, 18, 23, gn[4])
    cv.vline(34, 18, 24, yl[4])
    cv.vline(35, 19, 22, bl[4])

    # --- SACRED FOLDED WHITE GOHEI (御幣) PURIFICATION WAND (x=38..45, y=4..18) ---
    # Small square cedar stand block on right side of table (x=40..43, y=16..18)
    cv.rect(40, 16, 43, 18, wd[2])
    cv.hline(40, 43, 16, cd[4])
    # Upright hinoki wand shaft (x=41..42, y=5..16)
    cv.vline(41, 5, 16, cd[6])
    cv.vline(42, 5, 16, cd[3])
    cv.hline(41, 42, 5, yl[4])  # gold/hemp top tie
    # Symmetrical cascading folded white paper Shide wings flaring left & right (y=6..14)
    # Left wing (x=38..40)
    cv.rect(39, 6, 40, 8, wh[6])
    cv.rect(38, 8, 39, 10, wh[5])
    cv.rect(39, 10, 40, 12, wh[6])
    cv.rect(38, 12, 39, 14, cw[4])
    # Right wing (x=43..45)
    cv.rect(43, 6, 44, 8, wh[5])
    cv.rect(44, 8, 45, 10, cw[4])
    cv.rect(43, 10, 44, 12, wh[5])
    cv.rect(44, 12, 45, 14, cw[3])

    cv.save("jp-j03-kagura-drum-set")


# ---------------------------------------------------------------------------
# 9. jp-j03-shinme-horse (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_shinme_horse() -> None:
    """
    Noble patinated verdigris-bronze sacred Shinto shrine horse statue (神馬 shinme)
    wearing an ornate crimson-and-gold saddlecloth standing atop a carved two-step
    granite plinth.
    """
    cv = Canvas(32, 32)
    kr = P["kuro"]
    md = P["midori"]
    tl = P["teal"]
    ch = P["cha"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    stn = P["stone"]
    pv = P["pavement"]

    # Ground shadow (x=3..30, y=28..30)
    cv.rect(4, 29, 30, 30, kr[0])
    cv.hline(3, 29, 29, kr[1])

    # --- CARVED TWO-STEP GRANITE PLINTH PEDESTAL (x=3..28, y=21..29) ---
    # Lower broad granite base step (x=3..28, y=27..29)
    cv.rect(3, 27, 28, 29, pv[0])
    cv.hline(4, 27, 27, stn[5])
    cv.hline(4, 27, 28, stn[3])

    # Upper carved granite pedestal block (x=5..26, y=21..27)
    cv.rect(5, 21, 26, 27, pv[0])
    # 3/4 Top stone landing where horse hooves stand (3px top surface: y=21..23)
    cv.rect(6, 21, 25, 23, stn[5])
    cv.hline(6, 25, 21, stn[4])
    cv.hline(6, 25, 23, stn[6])  # bright front bevel
    # Carved recessed decorative panels on front granite face (y=24..26)
    cv.rect(6, 24, 25, 26, stn[3])
    cv.rect(8, 24, 14, 25, pv[2])
    cv.rect(17, 24, 23, 25, pv[2])
    cv.hline(8, 14, 25, stn[4])
    cv.hline(17, 23, 25, stn[4])

    # Bronze contact shadows under hooves on plinth top
    for hx in (8, 11, 20, 23):
        cv.set(hx, 22, pv[2])

    # --- NOBLE PATINATED VERDIGRIS-BRONZE SACRED HORSE STATUE (facing left, y=2..23) ---
    # Far-side legs (darker bronze md[1..2], ending 1px higher at y=21 for 3/4 depth!)
    # Far front-right leg (ceremonially lifted / bent knee pose! x=10..12, y=15..20)
    cv.vline(11, 15, 18, md[1])
    cv.set(10, 18, md[2])
    cv.set(10, 19, md[1])
    cv.set(11, 20, kr[1])  # lifted hoof!
    # Far hind leg (planted on back plane at x=23, y=15..21)
    cv.vline(23, 15, 21, md[1])
    cv.set(22, 21, kr[1])

    # Flowing Sculpted Bronze Horse Tail (x=25..29, y=10..20)
    cv.rect(25, 10, 27, 13, md[2])
    cv.rect(26, 12, 28, 17, md[3])
    cv.vline(28, 13, 19, md[1])
    cv.vline(26, 11, 16, md[5])
    cv.set(27, 18, md[2])
    cv.set(27, 19, md[1])

    # Sculpted Bronze Horse Torso, Muscular Chest & Hindquarters (x=7..25, y=9..16)
    cv.ellipse_fill(16.5, 12.8, 8.5, 3.6, md[0])
    cv.ellipse_fill(16.5, 12.6, 7.8, 3.0, md[3])
    # Muscular rounded bronze chest (left, x=7..13, y=9..15)
    cv.ellipse_fill(10.2, 12.2, 3.2, 3.2, md[4])
    cv.ellipse_fill(9.8, 11.5, 2.2, 2.2, md[5])
    # Muscular rounded croup/hindquarters (right, x=20..25, y=9..15)
    cv.ellipse_fill(22.2, 12.0, 3.2, 3.1, md[4])
    cv.ellipse_fill(21.8, 10.8, 2.3, 1.8, md[5])
    cv.set(22, 10, tl[5])  # bright patina sheen on hip

    # Proudly Arched Neck & Sculpted Equine Head (x=3..13, y=2..12)
    # Muscular arched neck rising from chest (9..12, 11) up to poll (7..10, 4)
    neck_rows = [
        (4, 7, 10),
        (5, 7, 10),
        (6, 8, 11),
        (7, 8, 11),
        (8, 8, 12),
        (9, 8, 12),
        (10, 8, 12),
    ]
    for y, nx0, nx1 in neck_rows:
        cv.hline(nx0, nx1, y, md[3])
        cv.set(nx0, y, md[4] if y >= 7 else md[5])
        # Sculpted flowing bronze mane cascading down right/crest edge
        cv.set(nx1 + 1, y, md[1] if y % 2 == 1 else md[2])
        if y in (6, 8, 10):
            cv.set(nx1 + 2, y, md[4])

    # Pricked Alert Equine Ears at crown (x=7..10, y=2..3)
    cv.set(7, 2, md[5])
    cv.set(7, 3, md[4])
    cv.set(9, 2, md[2])
    cv.set(9, 3, md[3])

    # Noble Tapered Horse Head & Sloping Muzzle facing left (x=3..9, y=4..9)
    # Forehead & cheek (x=6..9, y=4..7)
    cv.rect(6, 4, 9, 7, md[4])
    cv.hline(6, 8, 4, md[6])  # bright verdigris poll/brow highlight
    cv.set(8, 7, md[2])       # sculpted rounded cheek jawbone
    # Sloping nasal bridge & tapered muzzle (x=3..6, y=5..8)
    cv.hline(5, 6, 5, md[5])
    cv.hline(4, 6, 6, md[4])
    cv.set(4, 6, md[5])       # bright bridge of nose
    cv.hline(3, 5, 7, md[3])
    cv.set(3, 7, md[5])       # muzzle tip highlight
    cv.hline(3, 4, 8, md[1])  # lower lip & nostril shadow
    cv.set(6, 8, CLEAR)       # crisp throatlatch hollow under jaw!
    cv.set(7, 5, kr[0])       # noble dark bronze eye

    # Near-side Front & Hind Legs planted firmly on foreground plinth (ending y=22..23)
    # Near front-left leg (straight & proud at x=8..9, y=15..23)
    cv.vline(8, 15, 22, md[5])
    cv.vline(9, 15, 22, md[2])
    cv.hline(7, 9, 23, ch[2])  # bronze hoof on foreground stone
    # Near hind-left leg (x=20..21, y=15..23)
    cv.vline(21, 15, 18, md[2])
    cv.vline(20, 15, 22, md[4])
    cv.vline(21, 18, 22, md[1])
    cv.hline(19, 21, 23, ch[2])

    # --- ORNATE CRIMSON & GOLD SACRED SHRINE SADDLECLOTH & TRAPPINGS ---
    # Rich crimson brocade saddlecloth (x=12..20, y=9..16)
    cv.rect(12, 10, 20, 16, mp[1])
    cv.rect(13, 10, 19, 15, rd[3])
    cv.hline(13, 19, 10, rd[4])  # top spine highlight
    # Gilded brocade border & sacred gold crest in center of saddlecloth
    cv.hline(12, 20, 16, yl[4])
    cv.vline(12, 11, 16, yl[3])
    cv.vline(20, 11, 16, yl[3])
    # Wooden/lacquered saddle seat ridge on top (x=14..18, y=9..10)
    cv.hline(14, 18, 9, ch[2])
    cv.set(14, 9, yl[4])  # gold pommel
    cv.set(18, 9, yl[4])  # gold cantle
    # Gold Shinto crest emblem in center of crimson cloth
    cv.set(16, 12, yl[5])
    cv.set(15, 13, yl[4])
    cv.set(17, 13, yl[4])
    cv.set(16, 14, yl[3])

    # Golden bridle & sacred crimson chest-strap tassel
    cv.line(4, 7, 8, 6, yl[4])      # golden bit & cheekstrap
    cv.hline(8, 12, 12, rd[3])      # crimson breastcollar across bronze chest
    cv.set(7, 13, yl[5])            # golden bell on chest
    cv.set(7, 14, rd[4])            # hanging scarlet tassel

    cv.save("jp-j03-shinme-horse")


# ---------------------------------------------------------------------------
# 10. jp-j03-lotus-pots-trio (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_lotus_pots_trio() -> None:
    """
    Three glazed earthenware Buddhist temple courtyard water pots (蓮鉢 hasu-bachi)
    arranged in a deep 3/4 staggered trio, filled with tranquil dark water, lush
    round peltate green lotus pads, and blooming soft-pink lotus blossoms & buds.
    """
    cv = Canvas(48, 32)
    kr = P["kuro"]
    tl = P["tile"]
    bl = P["blue"]
    gl = P["glass"]
    ch = P["cha"]
    br = P["brick"]
    md = P["midori"]
    stn = P["stone"]
    fl = P["foliage"]
    gn = P["green"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]

    # Ground shadows beneath all 3 staggered pots
    cv.ellipse_fill(24.5, 25.5, 8.5, 2.2, kr[0])   # back-center pot shadow
    cv.ellipse_fill(11.5, 29.0, 7.5, 2.0, kr[0])   # front-left pot shadow
    cv.ellipse_fill(37.5, 29.0, 7.5, 2.0, kr[0])   # front-right pot shadow

    def draw_glazed_pot(
        cx: float,
        rim_y: int,
        base_y: int,
        rx_rim: float,
        ry_rim: float,
        body_ramp: list[tuple[int, int, int, int]],
        drip_col: tuple[int, int, int, int],
    ) -> None:
        """Draws a rounded 3/4 glazed ceramic lotus water pot with elliptical water surface."""
        h = base_y - rim_y
        for y in range(rim_y + 1, base_y + 1):
            t = (y - rim_y) / max(1, h)  # 0 at neck .. 1 at foot
            # Classic bulbous belly tapering gracefully to ceramic foot
            belly = math.sin(t * math.pi * 0.72) * 1.1 + (1.0 - t * 0.30) * (rx_rim - 0.6)
            hw = max(2.5, belly)
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1 or y == base_y:
                    cv.set(x, y, body_ramp[0])
                else:
                    rel = (x - x0) / max(1, (x1 - x0))
                    if rel < 0.18:
                        c = body_ramp[2]
                    elif rel < 0.42:
                        c = body_ramp[4] if t < 0.55 else body_ramp[3]
                    elif rel < 0.72:
                        c = body_ramp[2]
                    else:
                        c = body_ramp[1]
                    # Glossy ceramic specular highlight on upper-left shoulder
                    if 0.20 <= t <= 0.45 and 0.22 <= rel <= 0.34:
                        c = body_ramp[5]
                    # Artisanal kiln drip-glaze accents just under the rolled rim
                    if t <= 0.22 and ((x * 3 + y) % 5 in (0, 1)) and 0.15 <= rel <= 0.75:
                        c = drip_col
                    cv.set(x, y, c)

        # Rolled Glazed Ceramic Rim + 3/4 Elliptical Dark Temple Water Surface
        cv.ellipse_fill(cx, rim_y, rx_rim + 0.5, ry_rim + 0.6, body_ramp[0])
        cv.ellipse_fill(cx, rim_y, rx_rim - 0.2, ry_rim, body_ramp[4])
        # Front lip bright glaze highlight
        cv.hline(int(cx - rx_rim + 2), int(cx + rx_rim - 2), int(round(rim_y + ry_rim)), body_ramp[5])
        # Tranquil deep temple water mirror inside pot mouth
        cv.ellipse_fill(cx, rim_y, rx_rim - 1.3, max(1.2, ry_rim - 0.8), gl[1])
        cv.hline(int(cx - rx_rim + 3), int(cx - 1), rim_y, gl[3])  # subtle water shimmer

    def draw_lotus_pad(px: float, py: float, rx: float, ry: float) -> None:
        """Draws a lush 3/4 round peltate green lotus leaf pad with radiating center & dewdrop."""
        cv.ellipse_fill(px, py, rx + 0.5, ry + 0.4, fl[1])
        cv.ellipse_fill(px, py, rx, ry, fl[3])
        cv.ellipse_fill(px - 0.4, py - 0.3, rx * 0.72, ry * 0.72, gn[3])
        cv.set(int(round(px - 1)), int(round(py)), fl[5])
        # Center peltate stem navel + silver water droplet!
        cv.set(int(round(px)), int(round(py)), fl[6])
        if rx >= 3.2:
            cv.set(int(round(px + 1)), int(round(py)), cw[5])  # pearl dewdrop on lotus leaf!

    def draw_lotus_flower(fx: int, fy: int, full: bool = True) -> None:
        """Draws a sacred soft-pink blooming Buddhist lotus flower with white tips & golden heart."""
        if full:
            # Outer lower pink petals (7x4 spread)
            cv.hline(fx - 3, fx + 3, fy + 1, pk[3])
            cv.hline(fx - 2, fx + 2, fy + 2, pk[2])
            # Upper layered soft-pink & white-tipped petals
            cv.rect(fx - 2, fy - 1, fx + 2, fy + 1, pk[4])
            cv.set(fx - 3, fy, pk[4])
            cv.set(fx + 3, fy, pk[3])
            cv.set(fx - 2, fy - 1, pk[5])
            cv.set(fx, fy - 2, wh[6])      # central tall white-pink petal tip
            cv.set(fx - 1, fy - 1, pk[5])
            cv.set(fx + 1, fy - 1, pk[5])
            cv.set(fx + 2, fy - 1, pk[4])
            # Golden lotus seed-pod heart glowing inside petals
            cv.set(fx, fy, yl[5])
            cv.set(fx + 1, fy, yl[4])
            cv.set(fx, fy + 1, pk[5])
        else:
            # Pointed soft-pink unopened lotus bud (3x4)
            cv.set(fx, fy - 2, wh[6])
            cv.hline(fx - 1, fx + 1, fy - 1, pk[5])
            cv.hline(fx - 1, fx + 1, fy, pk[4])
            cv.set(fx, fy + 1, fl[3])  # green sepal cup

    # =========================================================================
    # 1) BACK-CENTER POT (Largest Indigo-Namako Glazed Jar: cx=24.0, rim_y=14, base_y=25)
    # =========================================================================
    draw_glazed_pot(24.0, 14, 25, 7.8, 2.5, tl, cw[4])
    # Floating small pad on water + two tall emergent round lotus pads + majestic center pink lotus!
    draw_lotus_pad(21.0, 13.5, 3.2, 1.5)
    # Emergent green lotus stems rising from water
    cv.vline(24, 5, 14, fl[2])
    cv.vline(27, 8, 14, fl[1])
    cv.vline(20, 7, 13, fl[2])
    draw_lotus_pad(27.5, 8.5, 3.8, 1.8)
    draw_lotus_pad(19.8, 7.8, 3.5, 1.7)
    # Crown jewel full-bloom pink lotus flower at top-center (24, 4)
    draw_lotus_flower(24, 4, full=True)

    # =========================================================================
    # 2) FRONT-LEFT POT (Warm Reddish-Umber Shigaraki/Bizen Glazed Jar: cx=11.0, rim_y=19, base_y=29)
    # =========================================================================
    draw_glazed_pot(11.0, 19, 29, 6.8, 2.3, ch, br[6])
    # Floating pad on water rim + emergent tall pad + blooming flower + pointed pink bud
    draw_lotus_pad(13.2, 18.5, 3.0, 1.4)
    cv.vline(8, 13, 19, fl[2])
    cv.vline(11, 10, 18, fl[2])
    cv.line(13, 18, 15, 12, fl[1])
    draw_lotus_pad(7.5, 13.5, 3.6, 1.7)
    draw_lotus_flower(11, 9, full=True)
    draw_lotus_flower(15, 12, full=False)  # pointed pink bud on right!

    # =========================================================================
    # 3) FRONT-RIGHT POT (Celadon / Verdigris-Ash Glazed Stoneware Jar: cx=37.0, rim_y=18, base_y=29)
    # =========================================================================
    draw_glazed_pot(37.0, 18, 29, 6.8, 2.3, md, md[6])
    # Floating pads + tall emergent lotus leaf + blooming pink flower + green seed pod (hasu-no-mi)
    draw_lotus_pad(34.5, 17.8, 3.0, 1.4)
    cv.vline(40, 12, 18, fl[2])
    cv.vline(37, 9, 17, fl[2])
    cv.line(35, 17, 33, 11, fl[2])
    draw_lotus_pad(40.8, 12.8, 3.6, 1.7)
    draw_lotus_flower(37, 8, full=True)
    # Iconic flat-topped green lotus seed pod (蓮の実) at (33, 10)
    cv.rect(32, 10, 34, 11, fl[4])
    cv.hline(32, 34, 10, yl[4])

    # Delicate fallen pale-pink lotus petals resting on the temple courtyard ground
    cv.set(19, 28, pk[5])
    cv.set(20, 28, pk[4])
    cv.set(28, 27, pk[5])

    cv.save("jp-j03-lotus-pots-trio")


# ---------------------------------------------------------------------------
# 4x Nearest-Neighbor QA Contact Sheet Builder
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j03-hamaya-kumade-st", 3, 2, "A"),
    ("jp-j03-chinowa-ring", 3, 3, "C"),
    ("jp-j03-tanabata-bamboo", 2, 3, "C"),
    ("jp-j03-autumn-maple-bn", 3, 2, "A"),
    ("jp-j03-dondoyaki-fire", 3, 2, "C"),
    ("jp-j03-mochi-usu-kine", 2, 2, "C"),
    ("jp-j03-old-ofuda-box", 2, 2, "A"),
    ("jp-j03-kagura-drum-set", 3, 2, "C"),
    ("jp-j03-shinme-horse", 2, 2, "C"),
    ("jp-j03-lotus-pots-trio", 3, 2, "C"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 332
    stage_box_h = 240
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Batch j03_b08 - Seasonal Shrine & Temple Events 10x 4x QA Contact Sheet (fable-city locked)",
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
            fill=(44, 50, 60, 255),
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
                c_bg = (68, 96, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (60, 86, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(90, 120, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(90, 120, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - max(48, sprite.height) - 10 + max(0, 48 - sprite.height) // 2
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_hamaya_kumade_st()
    gen_chinowa_ring()
    gen_tanabata_bamboo()
    gen_autumn_maple_bn()
    gen_dondoyaki_fire()
    gen_mochi_usu_kine()
    gen_old_ofuda_box()
    gen_kagura_drum_set()
    gen_shinme_horse()
    gen_lotus_pots_trio()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
