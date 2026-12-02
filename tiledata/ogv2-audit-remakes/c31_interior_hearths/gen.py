#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c31_interior_hearths.

Generates 6 classic JRPG fantasy interior 3/4 top-down stone hearth & brazier
sprites (`atlas_biome_interior`):
  1. ai-ogv2-long-hearth-3.png        (16x48, 1x3) - Great-hall stone fire-trough hearth (3 tiles)
  2. ai-ogv2-long-hearth-4.png        (16x64, 1x4) - Great-hall stone fire-trough hearth (4 tiles)
  3. ai-ogv2-long-hearth-5.png        (16x80, 1x5) - Great-hall stone fire-trough hearth (5 tiles)
  4. ai-ogv2-long-hearth-6.png        (16x96, 1x6) - Great-hall stone fire-trough hearth (6 tiles)
  5. ai-ogv2-great-stone-brazier.png  (32x32, 2x2) - Monumental carved stone brazier bowl (unlit)
  6. ai-ogv2-great-stone-brazier-lit.png (32x48, 2x3) - Lit monumental stone brazier w/ tall bonfire plume

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0 or 255 (`av=0`), and material-tinted outlines (zero `#000000` pixels).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}: {s}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Bounds-checked RGBA canvas using exclusively fable-city palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, core: bool = True) -> None:
        """Paint opaque 2-tone ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if core else R["asphalt"][0]

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# SHARED GREAT-HALL VERTICAL STONE HEARTH BUILDER (16xH, H in {48, 64, 80, 96})
# =============================================================================
def _paint_hearth_log(c: Canvas, y_mid: int, tilt: int, y_min: int, y_max: int) -> None:
    """Paint a chunky charred split oak log across the 8px fire trench (x=4..11).

    tilt > 0 slopes down-right; tilt < 0 slopes down-left; tilt == 0 lies nearly level.
    """
    dw, wood = R["darkwood"], R["wood"]
    red, org, yel = R["red"], R["orange"], R["yellow"]

    for x in range(4, 12):
        dx = x - 7.5
        yc = int(round(y_mid + dx * (0.38 if tilt > 0 else (-0.38 if tilt < 0 else 0.08))))
        for dy in (-1, 0, 1):
            py = yc + dy
            if py < y_min or py > y_max:
                continue
            if x in (4, 11) and dy != 0:
                continue
            # Cut timber end-grain on one end of the billet
            is_end = (x == 5 and tilt >= 0) or (x == 10 and tilt < 0)
            if is_end and dy == 0:
                c.set(x, py, wood[4])
            elif dy == -1:
                # Top bark edge catching warm hearth glow
                c.set(x, py, wood[3] if (x + py) % 3 == 0 else dw[3])
            elif dy == 0:
                # Glowing ember fissure splitting charred bark near center
                if x in (7, 8):
                    c.set(x, py, yel[4] if x == 7 else org[4])
                elif x in (6, 9) and (x + y_mid) % 2 == 0:
                    c.set(x, py, red[4])
                else:
                    c.set(x, py, dw[2] if x < 8 else dw[1])
            else:
                # Underside soot/char shadow silhouette (zero #000000)
                c.set(x, py, red[3] if x in (7, 8) else dw[0])


def _paint_hearth_flame(
    c: Canvas,
    cx: int,
    base_y: int,
    height: int,
    lean: int,
    y_min: int,
) -> None:
    """Paint a multi-layered flickering hearth flame cluster rising from base_y."""
    wht, crm = R["white"], R["cream"]
    yel, org, red, mapl = R["yellow"], R["orange"], R["red"], R["maple"]

    for step in range(height + 1):
        py = base_y - step
        if py < y_min:
            continue
        frac = step / max(1, height)
        shift = (1 if step >= height // 2 else 0) * lean

        if frac <= 0.25:
            # Broad roaring base over glowing logs (width ~6px)
            c.set(cx - 3, py, mapl[3])
            c.set(cx - 2, py, red[4])
            c.set(cx - 1, py, yel[5])
            c.set(cx, py, wht[6])
            c.set(cx + 1, py, crm[6] if step == 0 else yel[5])
            c.set(cx + 2, py, org[4])
            if cx + 3 <= 11:
                c.set(cx + 3, py, red[3])
        elif frac <= 0.52:
            # Bright golden-amber body with forked side lick (width ~5px)
            c.set(cx - 2 + shift, py, red[4] if lean >= 0 else org[4])
            c.set(cx - 1 + shift, py, org[5] if lean < 0 else yel[4])
            c.set(cx + shift, py, wht[6] if frac < 0.38 else yel[5])
            c.set(cx + 1 + shift, py, yel[4] if lean >= 0 else org[4])
            c.set(cx + 2 + shift, py, red[3] if lean < 0 else org[3])
        elif frac <= 0.78:
            # Tapering tangerine & gold tongues (main crest + minor side lick)
            c.set(cx - 1 + shift, py, org[4] if lean <= 0 else red[4])
            c.set(cx + shift, py, yel[5] if frac < 0.65 else org[4])
            c.set(cx + 1 + shift, py, org[3] if lean >= 0 else red[3])
            # Secondary forked side tongue
            side_x = cx - 2 if lean >= 0 else cx + 2
            if frac < 0.68 and 4 <= side_x <= 11:
                c.set(side_x, py, red[4])
        else:
            # Flickering crimson-tangerine tip
            c.set(cx + shift, py, org[4] if step < height else red[4])
            if step < height and 4 <= cx + shift - lean <= 11:
                c.set(cx + shift - lean, py, red[3])

    # Crisp rising ember sparks above flame crest
    sp1_y = base_y - height - 2
    sp1_x = max(5, min(10, cx + lean))
    if sp1_y >= y_min:
        c.set(sp1_x, sp1_y, org[4])
    sp2_y = base_y - height - 1
    sp2_x = max(5, min(10, cx - (2 if lean >= 0 else -2)))
    if sp2_y >= y_min:
        c.set(sp2_x, sp2_y, red[4])


def build_long_hearth(
    h: int,
    filename: str,
    logs: list[tuple[int, int]],
    flames: list[tuple[int, int, int, int]],
    iron_clasp_ys: tuple[int, ...],
) -> Path:
    """Build a 16xH 3/4 top-down cut-stone great-hall fire-trough hearth."""
    c = Canvas(16, h)
    kuro, pav, conc, stn = R["kuro"], R["pavement"], R["concrete"], R["stone"]
    ibu, brk, roof = R["ibushi"], R["brick"], R["rooftile"]
    org, red, yel, mapl = R["orange"], R["red"], R["yellow"], R["maple"]
    crm, steel, ink, dw = R["cream"], R["steel"], R["ink"], R["darkwood"]

    trench_top = 8
    trench_bot = h - 9  # South curb starts at h - 8

    def fire_heat_at(y: int) -> int:
        """Return 0..3 warm firelight intensity on inner stone curbs near flame peaks."""
        best = 999
        for _, fy, fh, _ in flames:
            mid = fy - fh // 3
            best = min(best, abs(y - mid))
        if best <= 2:
            return 3
        if best <= 5:
            return 2
        if best <= 8:
            return 1
        return 0

    # --- 1. Subtle Ground Contact Shadow (bottom y=h-2..h-1 & right edge x=15) ---
    for x in range(2, 16):
        c.shadow(x, h - 2, core=(2 <= x <= 14))
    for x in range(3, 15):
        c.shadow(x, h - 1, core=False)
    for y in range(4, h - 2):
        c.shadow(15, y, core=(y >= 8))

    # --- 2. North (Top) Beveled Cut-Stone Curb & Recessed Inner Wall (y=1..7) ---
    # Chamfered north outer contour (y=1, x=2..13) & proud corner piers at y=2..5
    c.hline(2, 13, 1, kuro[0])

    for y in range(2, 5):
        c.set(1, y, kuro[0])
        c.set(14, y, kuro[0])
        for x in range(2, 14):
            # Carved corner stone piers (x=2..3 and x=12..13) + central ashlar stones
            if x in (4, 8, 11) and y in (2, 3):
                col = pav[2]  # crisp ashlar stone joint
            elif y == 2:
                col = conc[5] if x < 9 else pav[5]
            elif y == 3:
                col = pav[5] if x < 10 else pav[4]
            else:
                # y=4: inner south edge of north stone curb catching warm upward firelight
                col = roof[6] if 5 <= x <= 10 else stn[5]
            c.set(x, y, col)

    # Recessed south-facing vertical inner stone wall of the north curb (y=5..7, x=4..11)
    # Visible in 3/4 top-down view, glowing warm terracotta-amber from the fire below!
    c.hline(4, 11, 5, stn[1])
    for x in range(4, 12):
        mortar_6 = (x in (6, 9))
        mortar_7 = (x in (5, 8, 10))
        c.set(x, 6, brk[2] if mortar_6 else (brk[4] if 6 <= x <= 9 else stn[2]))
        c.set(x, 7, brk[1] if mortar_7 else (roof[4] if 6 <= x <= 9 else brk[3]))

    # --- 3. Recessed Soot, Ash & Glowing Ember Trench Bed (x=4..11, y=8..h-9) ---
    for y in range(trench_top, trench_bot + 1):
        heat = fire_heat_at(y)
        for x in range(4, 12):
            # Trench wall crevices at x=4 and x=11
            if x in (4, 11):
                if y == trench_top:
                    col = ink[0]
                elif heat >= 2:
                    col = mapl[3] if x == 11 else red[2]
                elif heat == 1:
                    col = mapl[1]
                else:
                    col = dw[0] if (y % 3 != 0) else ibu[1]
                c.set(x, y, col)
                continue

            # Clustered glowing coal & ash pockets inside x=5..10 (2-3px clusters, no 1px noise)
            band = ((y - trench_top) // 2 + (0 if x < 8 else 1)) % 4
            center_hot = x in (7, 8)
            if y in (trench_top, trench_bot) and not center_hot:
                col = mapl[1] if heat >= 1 else ibu[1]
            elif heat >= 2:
                if center_hot and band in (0, 2):
                    col = yel[4] if (x + y) % 2 == 0 else org[4]
                elif x in (6, 7, 8, 9):
                    col = org[3] if band != 3 else red[3]
                else:
                    col = red[2] if band in (0, 1) else mapl[2]
            elif heat == 1:
                if center_hot and band == 1:
                    col = org[3]
                elif x in (6, 7, 8, 9):
                    col = red[3] if band in (0, 1) else mapl[2]
                else:
                    col = mapl[1] if band != 2 else ibu[1]
            else:
                # Smoldering burgundy coals & warm grey hearth ash between major blazes
                if center_hot and band == 0:
                    col = red[3]
                elif band in (0, 1):
                    col = mapl[2] if x in (6, 7, 8, 9) else mapl[1]
                else:
                    col = dw[1] if x in (5, 10) else ibu[2]
            c.set(x, y, col)

    # --- 4. Stacked Charred Logs & Multi-Layered Flickering Hearth Flames ---
    for ly, ltilt in logs:
        _paint_hearth_log(c, ly, ltilt, trench_top, trench_bot)

    # Allow tallest flame licks to rise 2px onto the recessed north wall (y >= 6) for 3D overlap!
    for fcx, fby, fh, flean in flames:
        _paint_hearth_flame(c, fcx, fby, fh, flean, y_min=6)

    # --- 5. Left & Right Beveled Cut-Stone Side Curbs (x=1..3 & x=12..14, y=5..h-9) ---
    for y in range(5, trench_bot + 1):
        heat = fire_heat_at(y)
        # Staggered horizontal ashlar stone block courses (every 7px left, offset +3px right)
        j_left = ((y - 5) % 7 == 0) and y not in (5, trench_bot)
        cap_left = ((y - 6) % 7 == 0)
        j_right = ((y - 2) % 7 == 0) and y not in (5, trench_bot)
        cap_right = ((y - 3) % 7 == 0)

        # Left stone curb (x=1..3): outer slate-umber contour, sunlit top face, warm inner bevel
        c.set(1, y, kuro[1] if j_left else kuro[0])
        if j_left:
            c.set(2, y, pav[2])
            c.set(3, y, stn[2] if heat == 0 else brk[2])
        else:
            if cap_left:
                c.set(2, y, conc[5])
            else:
                c.set(2, y, conc[4] if heat >= 2 else pav[5])
            # x=3 inner bevel faces right directly into the hearth fire!
            if heat == 3:
                c.set(3, y, org[4])
            elif heat == 2:
                c.set(3, y, roof[5])
            elif heat == 1:
                c.set(3, y, brk[5])
            else:
                c.set(3, y, stn[4])

        # Right stone curb (x=12..14): warm inner bevel, 3/4 top face, dark slate outer contour
        if j_right:
            c.set(12, y, stn[1] if heat == 0 else brk[2])
            c.set(13, y, pav[1])
        else:
            # x=12 inner bevel faces both top-left light AND the hearth fire!
            if heat == 3:
                c.set(12, y, crm[5])
            elif heat == 2:
                c.set(12, y, org[5])
            elif heat == 1:
                c.set(12, y, roof[5])
            else:
                c.set(12, y, stn[5])

            if cap_right:
                c.set(13, y, pav[5])
            else:
                c.set(13, y, stn[4] if heat >= 2 else pav[4])
        c.set(14, y, kuro[1] if j_right else kuro[0])

    # Wrought-iron fire-dog / spit-rod clasps anchored into stone curbs at balanced intervals
    for cy in iron_clasp_ys:
        if 8 <= cy <= trench_bot - 2:
            c.set(2, cy, kuro[3])
            c.set(3, cy, steel[5])
            c.set(2, cy + 1, kuro[1])
            c.set(3, cy + 1, kuro[2])

            c.set(12, cy, steel[4])
            c.set(13, cy, kuro[3])
            c.set(12, cy + 1, kuro[2])
            c.set(13, cy + 1, kuro[1])

    # --- 6. South (Front) Beveled Cut-Stone Curb Rim & Vertical Plinth Face (y=h-8..h-3) ---
    sy = h - 8
    # y=sy: Warm fire-lit inner north bevel of the front stone curb
    c.set(1, sy, kuro[0])
    c.set(2, sy, conc[5])
    c.hline(3, 12, sy, stn[5])
    c.hline(5, 10, sy, roof[6])
    c.set(13, sy, pav[4])
    c.set(14, sy, kuro[0])

    # y=sy+1..sy+2: Broad 3/4 top surface of front cut-stone curb with ashlar joints & corner caps
    for dy in (1, 2):
        py = sy + dy
        c.set(1, py, kuro[0])
        c.set(14, py, kuro[0])
        for x in range(2, 14):
            if x in (4, 8, 11):
                col = pav[2] if dy == 1 else pav[3]
            elif dy == 1:
                col = conc[5] if x < 9 else pav[5]
            else:
                # Crisp sunlit front-top bullnose lip before vertical drop
                col = conc[6] if x < 7 else (conc[5] if x < 11 else pav[4])
            c.set(x, py, col)

    # y=sy+3..sy+4 (h-5..h-4): Chiseled vertical front stone elevation & central ash-vent arch
    for dy in (3, 4):
        py = sy + dy
        c.set(1, py, kuro[0])
        c.set(14, py, kuro[0])
        for x in range(2, 14):
            if x in (4, 11):
                col = kuro[1]  # vertical mortar seam between corner piers & front curb
            elif x in (7, 8) and dy == 4:
                # Small recessed iron/ember ash-draft slot in front plinth center
                col = brk[3] if x == 7 else kuro[1]
            elif x in (6, 7, 8, 9) and dy == 3:
                col = kuro[2] if x in (6, 9) else pav[1]
            elif dy == 3:
                col = pav[3] if x < 7 else pav[2]
            else:
                col = pav[2] if x < 7 else kuro[2]
            c.set(x, py, col)

    # y=sy+5 (h-3): Grounded slate-umber stone plinth bottom outline (chamfered corners)
    c.hline(1, 14, h - 3, kuro[0])
    c.set(1, h - 3, CLEAR)
    c.set(14, h - 3, CLEAR)
    c.shadow(1, h - 3, core=False)
    c.shadow(14, h - 3, core=True)

    return c.save(filename)


def gen_long_hearth_3() -> Path:
    """1. ai-ogv2-long-hearth-3.png (16x48, 1x3)"""
    return build_long_hearth(
        h=48,
        filename="ai-ogv2-long-hearth-3.png",
        logs=[
            (15, 1),
            (25, -1),
            (35, 1),
        ],
        flames=[
            (7, 16, 8, 1),
            (8, 34, 9, -1),
        ],
        iron_clasp_ys=(23,),
    )


def gen_long_hearth_4() -> Path:
    """2. ai-ogv2-long-hearth-4.png (16x64, 1x4)"""
    return build_long_hearth(
        h=64,
        filename="ai-ogv2-long-hearth-4.png",
        logs=[
            (14, 1),
            (24, -1),
            (34, 1),
            (44, -1),
            (52, 0),
        ],
        flames=[
            (7, 15, 8, 1),
            (8, 33, 9, -1),
            (7, 50, 8, 1),
        ],
        iron_clasp_ys=(21, 41),
    )


def gen_long_hearth_5() -> Path:
    """3. ai-ogv2-long-hearth-5.png (16x80, 1x5)"""
    return build_long_hearth(
        h=80,
        filename="ai-ogv2-long-hearth-5.png",
        logs=[
            (14, 1),
            (23, -1),
            (33, 1),
            (43, -1),
            (53, 1),
            (63, -1),
            (69, 0),
        ],
        flames=[
            (7, 15, 8, 1),
            (8, 31, 9, -1),
            (7, 49, 9, 1),
            (8, 66, 8, -1),
        ],
        iron_clasp_ys=(22, 56),
    )


def gen_long_hearth_6() -> Path:
    """4. ai-ogv2-long-hearth-6.png (16x96, 1x6)"""
    return build_long_hearth(
        h=96,
        filename="ai-ogv2-long-hearth-6.png",
        logs=[
            (14, -1),
            (24, 1),
            (34, -1),
            (45, 1),
            (55, -1),
            (66, 1),
            (76, -1),
            (84, 0),
        ],
        flames=[
            (8, 15, 8, -1),
            (7, 31, 8, 1),
            (8, 48, 10, -1),  # Grand roaring central hall flame
            (7, 65, 8, 1),
            (8, 82, 8, -1),
        ],
        iron_clasp_ys=(22, 47, 73),
    )


# =============================================================================
# MONUMENTAL TEMPLE / FORTRESS STONE BRAZIER (UNLIT 32x32 & LIT 32x48)
# =============================================================================
# Outer 3/4 octagonal-elliptical rim horizontal spans (x0, x1) for local y=2..16
_RIM_OUTER: dict[int, tuple[int, int]] = {
    2: (9, 22),
    3: (6, 25),
    4: (4, 27),
    5: (3, 28),
    6: (2, 29),
    7: (2, 29),
    8: (1, 30),   # Carved lateral temple lug bosses at y=8..10
    9: (1, 30),
    10: (1, 30),
    11: (2, 29),
    12: (2, 29),
    13: (3, 28),
    14: (4, 27),
    15: (6, 25),
    16: (9, 22),
}

# Inner recessed bowl opening horizontal spans (x0, x1) for local y=4..13
_RIM_INNER: dict[int, tuple[int, int]] = {
    4: (10, 21),
    5: (7, 24),
    6: (6, 25),
    7: (5, 26),
    8: (5, 26),
    9: (5, 26),
    10: (5, 26),
    11: (6, 25),
    12: (8, 23),
    13: (10, 21),
}

# Sculpted bowl belly & relief frieze horizontal spans for local y=14..22
_BOWL_BODY: dict[int, tuple[int, int]] = {
    14: (3, 28),
    15: (4, 27),
    16: (4, 27),
    17: (5, 26),
    18: (5, 26),
    19: (6, 25),
    20: (7, 24),
    21: (7, 24),  # Carved stone neck torus ring (y=21..22)
    22: (7, 24),
}


def _paint_brazier_architecture(c: Canvas, oy: int, lit: bool) -> None:
    """Paint the monumental 32x32 stone brazier body shifted vertically by oy."""
    kuro, pav, conc, stn = R["kuro"], R["pavement"], R["concrete"], R["stone"]
    ibu, kin, roof, brk = R["ibushi"], R["kinari"], R["rooftile"], R["brick"]
    org, crm = R["orange"], R["cream"]

    # --- 1. Soft Grounded Floor Contact Shadow around Octagonal Plinth ---
    for x in range(5, 29):
        c.shadow(x, oy + 30, core=(6 <= x <= 27))
    for x in range(7, 27):
        c.shadow(x, oy + 31, core=False)
    for dy, sx0, sx1 in ((25, 27, 28), (26, 28, 29), (27, 29, 30), (28, 29, 30), (29, 28, 30)):
        for sx in range(sx0, sx1 + 1):
            c.shadow(sx, oy + dy, core=(sx == sx0 and dy >= 26))

    # --- 2. Sturdy Stepped Octagonal Pedestal Base (local y=23..29) ---
    # Upper pedestal step (local y=23..25, x=5..26 -> chamfered 6..25 at y=23)
    c.hline(6, 25, oy + 23, kuro[0])
    for x in range(7, 25):
        if lit and 9 <= x <= 21:
            col = stn[5] if x < 16 else stn[4]
        else:
            col = conc[5] if x < 14 else (pav[4] if x < 20 else pav[3])
        c.set(x, oy + 23, col)

    for dy in (24, 25):
        py = oy + dy
        c.set(5, py, kuro[0])
        c.set(26, py, kuro[0])
        for x in range(6, 26):
            if x in (10, 16, 21):
                col = kuro[1]  # vertical ashlar stone joint
            elif x < 10:
                col = pav[4] if dy == 24 else pav[3]
            elif x < 16:
                col = pav[3] if dy == 24 else pav[2]
            elif x < 21:
                col = pav[2] if dy == 24 else kuro[2]
            else:
                col = kuro[2] if dy == 24 else kuro[1]
            c.set(x, py, col)

    # Wide grounded fortress lower plinth (local y=26..29, x=3..28, chamfered octagonal corners)
    c.set(4, oy + 26, kuro[0])
    c.set(27, oy + 26, kuro[0])
    for x in range(5, 27):
        if x in (9, 22):
            col = pav[2]
        elif x < 14:
            col = conc[5] if x < 10 else pav[5]
        elif x < 21:
            col = pav[4]
        else:
            col = pav[3] if x < 24 else pav[2]
        c.set(x, oy + 26, col)

    for dy in (27, 28):
        py = oy + dy
        c.set(3, py, kuro[0] if dy == 27 else CLEAR)
        c.set(28, py, kuro[0] if dy == 27 else CLEAR)
        if dy == 28:
            c.set(4, py, kuro[0])
            c.set(27, py, kuro[0])
        x_lo = 4 if dy == 27 else 5
        x_hi = 27 if dy == 27 else 26
        for x in range(x_lo, x_hi + 1):
            if x in (8, 12, 19, 23):
                col = kuro[1]  # deep cut-stone mortar joint
            elif 13 <= x <= 18:
                # Raised front keystone block on pedestal base
                if dy == 27:
                    col = pav[4] if x <= 15 else pav[3]
                else:
                    col = pav[2] if x <= 15 else kuro[2]
            elif x < 12:
                col = pav[3] if dy == 27 else pav[2]
            elif x < 19:
                col = pav[2]
            else:
                col = kuro[2] if dy == 27 else kuro[1]
            c.set(x, py, col)

    # Cool slate-umber bottom outline (zero #000000!)
    c.hline(5, 26, oy + 29, kuro[0])
    c.shadow(4, oy + 29, core=True)
    c.shadow(27, oy + 29, core=True)

    # --- 3. Carved Weathered-Granite Bowl Belly, Gadroon Reliefs & Neck Collar (y=14..22) ---
    for dy in range(14, 23):
        bx0, bx1 = _BOWL_BODY[dy]
        py = oy + dy
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1):
                c.set(x, py, kuro[0])
                continue

            # Carved stone collar torus molding at waist (local y=21..22)
            if dy == 21:
                if x < 13:
                    col = stn[5] if lit else conc[4]
                elif x < 19:
                    col = stn[4] if lit else pav[4]
                else:
                    col = pav[2] if x < 22 else kuro[2]
                c.set(x, py, col)
                continue
            if dy == 22:
                c.set(x, py, kuro[1] if x >= 17 else pav[1])
                continue

            # Deep overhang shadow just beneath the rim's outer bullnose
            rim_span = _RIM_OUTER.get(dy - 1)
            if dy <= 17 and rim_span is not None and rim_span[0] <= x <= rim_span[1]:
                if dy == 17 and (9 <= x <= 22):
                    c.set(x, py, kuro[1] if x < 16 else kuro[0])
                    continue

            # Sculpted vertical temple gadroon / triglyph relief ribs along bowl exterior!
            # Relief bosses at x in (6..7), (10..11), (15..16), (20..21), (24..25)
            is_rib = x in (6, 7, 10, 11, 15, 16, 20, 21, 24, 25)
            is_rib_left = x in (6, 10, 15, 20, 24)
            if not is_rib:
                # Recessed fluted channel between carved granite ribs
                col = pav[1] if x < 14 else (kuro[2] if x < 20 else kuro[1])
            elif dy == 20:
                col = pav[2] if x < 17 else kuro[2]
            else:
                if x < 12:
                    if lit and dy <= 18:
                        col = kin[3] if is_rib_left else stn[4]
                    else:
                        col = conc[4] if is_rib_left else pav[4]
                elif x < 18:
                    if lit and dy <= 18:
                        col = stn[4] if is_rib_left else stn[3]
                    else:
                        col = pav[4] if is_rib_left else pav[3]
                else:
                    col = pav[3] if (is_rib_left and x <= 20) else (pav[2] if is_rib_left else kuro[2])
            c.set(x, py, col)

    # --- 4. Wide 3/4 Octagonal/Circular Carved Granite Rim (local y=2..16) ---
    for dy in range(2, 17):
        rx0, rx1 = _RIM_OUTER[dy]
        inner = _RIM_INNER.get(dy)
        py = oy + dy

        for x in range(rx0, rx1 + 1):
            # Skip interior basin pixels (painted separately below)
            if inner is not None and inner[0] <= x <= inner[1]:
                continue

            # Outer cool slate-umber contour around the octagonal stone basin
            is_outer = (
                dy == 2
                or x in (rx0, rx1)
                or (dy == 3 and x in (6, 7, 8, 23, 24, 25))
                or (dy == 16 and x in (9, 22))
            )
            if is_outer:
                c.set(x, py, kuro[0])
                continue

            # Front bullnose vertical thickness of the rim at local y=16 (and corners of y=15)
            if dy == 16 or (dy == 15 and x in (7, 8, 23, 24)):
                if x in (12, 19):
                    col = kuro[2]  # chiseled rim block joint
                elif x < 16:
                    col = stn[4] if lit else pav[4]
                else:
                    col = stn[3] if lit else pav[2]
                c.set(x, py, col)
                continue

            # Distance to inner bowl opening (1px = inner stone bevel!)
            near_inner = False
            if inner is not None:
                if abs(x - inner[0]) <= 1 or abs(x - inner[1]) <= 1:
                    near_inner = True
            if dy == 3 and 10 <= x <= 21:
                near_inner = True
            if dy == 14 and 10 <= x <= 21:
                near_inner = True

            # Radial carved stone block seams & temple chevron reliefs on the flat 3/4 rim
            radial_joint = (
                (dy in (3, 4) and x in (12, 19))
                or (dy in (14, 15) and x in (12, 19))
                or (dy in (6, 11) and (x <= 5 or x >= 26))
            )
            # Carved lateral lug boss highlight at y=8..10 (x=2..3 & x=28..29)
            lug_relief = (dy == 9 and x in (3, 28)) or (dy in (14,) and x in (8, 15, 16, 23))

            if radial_joint:
                col = brk[3] if (lit and near_inner) else pav[2]
            elif lit and near_inner:
                # Warm golden-amber & terracotta firelight illuminating the inner stone rim!
                if dy >= 13 or x >= 24:
                    col = crm[5] if 12 <= x <= 19 else org[5]
                elif x <= 6:
                    col = roof[5]
                else:
                    col = roof[6] if 11 <= x <= 20 else org[4]
            elif lit:
                # Outer half of stone rim warmed by nearby bonfire glow
                if lug_relief:
                    col = crm[5] if x < 18 else stn[5]
                elif x + dy < 24:
                    col = stn[6]
                elif x < 21:
                    col = stn[5]
                else:
                    col = stn[4]
            else:
                # Unlit weathered granite 3/4 rim (top-left sunlit, crisp carved reliefs)
                if near_inner:
                    # Subtle chiseled inner bevel around basin opening
                    col = pav[3] if (dy <= 6 or x <= 6) else conc[5]
                elif lug_relief:
                    col = conc[6] if x < 18 else conc[4]
                elif dy >= 14 and x < 19:
                    col = conc[5]  # sunlit front-top granite rim plane
                elif x + dy < 23:
                    col = conc[5] if dy <= 8 else pav[5]
                elif x < 21:
                    col = pav[4]
                else:
                    col = pav[3]
            c.set(x, py, col)


def gen_great_stone_brazier() -> Path:
    """5. ai-ogv2-great-stone-brazier.png (32x32, 2x2) — Unlit monumental stone brazier."""
    c = Canvas(32, 32)
    _paint_brazier_architecture(c, oy=0, lit=False)

    kuro, pav, ibu, stn = R["kuro"], R["pavement"], R["ibushi"], R["stone"]
    dw, wood, ced, ink = R["darkwood"], R["wood"], R["cedar"], R["ink"]

    # --- 3/4 Recessed Inner Stone Wall & Cold Ash Bed inside Basin (y=4..13) ---
    for y in range(4, 14):
        ix0, ix1 = _RIM_INNER[y]
        for x in range(ix0, ix1 + 1):
            if y == 4:
                # Sharp shadow under rear stone rim lip
                col = kuro[0] if x < 16 else kuro[1]
            elif y == 5:
                # Visible 3/4 vertical curved rear stone wall inside the bowl!
                if x in (11, 16, 21):
                    col = kuro[1]  # inner masonry joint
                elif x < 14:
                    col = kuro[2]
                elif x < 20:
                    col = pav[2]
                else:
                    col = pav[3]   # top-left light hitting right-rear inner bowl wall
            elif y == 6 and (x <= 8 or x >= 23):
                col = kuro[2] if x <= 8 else pav[2]
            else:
                # Mound of cold soot & grey wood ash filling basin floor (y=6..13)
                dist = abs(x - 15.5) * 0.55 + abs(y - 9.5) * 1.1
                if dist > 6.3:
                    col = kuro[1]
                elif dist > 4.6:
                    col = ibu[1] if (x + y) % 3 != 0 else kuro[2]
                elif dist > 2.6:
                    col = ibu[2] if (x + y) % 2 == 0 else stn[2]
                else:
                    # Pale grey cold wood-ash mound in center beneath stacked logs
                    col = ibu[3] if (x + y) % 3 != 0 else ibu[4]
            c.set(x, y, col)

    # --- Stacked Unlit Charred Firewood Billets Inside Basin (x=8..23, y=6..12) ---
    # Deep contact shadow of stacked firewood on ash bed
    for sx, sy in (
        (9, 11), (10, 11), (11, 12), (12, 12), (13, 12), (14, 12),
        (17, 12), (18, 12), (19, 12), (20, 11), (21, 11), (22, 10),
    ):
        c.set(sx, sy, ink[0])

    # Log 1 (lower billet sloping back-left (9,7) -> front-right (21,11))
    log1_pts = [
        (9, 7, dw[3]), (10, 7, wood[3]), (11, 8, wood[4]), (12, 8, dw[2]),
        (13, 8, dw[3]), (14, 9, dw[2]), (15, 9, dw[1]), (16, 9, dw[2]),
        (17, 10, wood[3]), (18, 10, dw[2]), (19, 10, dw[3]), (20, 10, wood[4]), (21, 10, ced[3]),
        # Underside charred bark thickness
        (9, 8, dw[1]), (10, 8, dw[0]), (11, 9, dw[1]), (12, 9, dw[0]),
        (13, 9, dw[1]), (14, 10, dw[0]), (17, 11, dw[0]), (18, 11, dw[1]),
        (19, 11, dw[0]), (20, 11, dw[1]), (21, 11, dw[2]),
    ]
    for lx, ly, lcol in log1_pts:
        c.set(lx, ly, lcol)

    # Log 2 (upper billet crossing front-left (9,10) -> back-right (22,6))
    log2_pts = [
        # Split dry-oak end face at front-left (9..10, 10..11)
        (9, 10, ced[4]), (10, 10, wood[4]), (9, 11, wood[3]),
        # Sunlit split wood & charred bark ridge rising toward back-right
        (11, 9, wood[4]), (12, 9, wood[3]), (13, 8, dw[3]), (14, 8, wood[3]),
        (15, 8, ibu[4]),   # cold grey ash crust on charred crossing!
        (16, 7, dw[3]), (17, 7, wood[3]), (18, 7, dw[2]), (19, 6, wood[3]),
        (20, 6, dw[3]), (21, 6, ibu[3]),
        # Underside charred shadow edge creating crisp 3D overlap over Log 1
        (11, 10, dw[1]), (12, 10, dw[0]), (13, 9, ink[0]), (14, 9, ink[0]),
        (15, 9, dw[0]), (16, 8, dw[0]), (17, 8, dw[1]), (18, 8, dw[0]),
        (19, 7, dw[1]), (20, 7, dw[0]), (21, 7, dw[1]),
    ]
    for lx, ly, lcol in log2_pts:
        c.set(lx, ly, lcol)

    # Log 3 (short charred center-rear kindling billet jutting to (14..16, 6..11))
    kindling_pts = [
        (14, 6, dw[2]), (15, 6, wood[3]), (15, 7, dw[2]),
        (15, 10, wood[3]), (16, 10, dw[2]), (15, 11, ced[3]), (16, 11, dw[1]),
        # Cold charcoal chunks & pale ash flecks around unlit logs
        (7, 9, kuro[1]), (8, 9, ibu[3]), (23, 9, ibu[3]), (24, 9, kuro[1]),
        (12, 11, ibu[4]), (18, 12, ibu[3]),
    ]
    for kx, ky, kcol in kindling_pts:
        c.set(kx, ky, kcol)

    return c.save("ai-ogv2-great-stone-brazier.png")


def gen_great_stone_brazier_lit() -> Path:
    """6. ai-ogv2-great-stone-brazier-lit.png (32x48, 2x3) — Lit monumental brazier."""
    c = Canvas(32, 48)
    oy = 16
    _paint_brazier_architecture(c, oy=oy, lit=True)

    dw, brk = R["darkwood"], R["brick"]
    mapl, red, org, yel = R["maple"], R["red"], R["orange"], R["yellow"]
    crm, wht = R["cream"], R["white"]

    # --- 1. Glowing Ember & Molten Coal Basin Interior (y=20..29, i.e. oy+4..oy+13) ---
    for dy in range(4, 14):
        ix0, ix1 = _RIM_INNER[dy]
        py = oy + dy
        for x in range(ix0, ix1 + 1):
            if dy == 4:
                col = mapl[2]
            elif dy == 5:
                # Rear inner stone wall bathed in bright orange-crimson firelight
                col = brk[4] if x not in (11, 20) else brk[2]
            else:
                dist = abs(x - 15.5) * 0.55 + abs(y_rel := (dy - 9.5)) * 1.0
                if dist > 5.8:
                    col = mapl[2] if y_rel < 0 else red[2]
                elif dist > 4.0:
                    col = red[3] if (x + dy) % 2 == 0 else red[4]
                elif dist > 2.3:
                    col = org[4] if (x + dy) % 3 != 0 else yel[4]
                else:
                    col = wht[6] if (13 <= x <= 18 and 8 <= dy <= 11) else yel[5]
            c.set(x, py, col)

    # Silhouetted burning logs visible around the roaring fire base inside the bowl
    burning_logs = [
        # Left charred log jutting into molten coals
        (7, oy + 9, dw[1]), (8, oy + 9, dw[2]), (9, oy + 10, dw[1]), (10, oy + 10, mapl[1]),
        (8, oy + 10, red[4]), (9, oy + 11, dw[0]), (10, oy + 11, red[3]),
        # Right charred log jutting into molten coals
        (24, oy + 9, dw[1]), (23, oy + 9, dw[2]), (22, oy + 10, dw[1]), (21, oy + 10, mapl[1]),
        (23, oy + 10, red[4]), (22, oy + 11, dw[0]), (21, oy + 11, org[4]),
        # Front charred billet tips silhouetted against white-hot core (y=oy+12)
        (11, oy + 12, dw[1]), (12, oy + 12, dw[0]),
        (19, oy + 12, dw[0]), (20, oy + 12, dw[1]),
    ]
    for bx, by, bcol in burning_logs:
        c.set(bx, by, bcol)

    # --- 2. Tall Vivid Multi-Layered Bonfire Flame Plume Rising into Upper 16px Tile ---
    # Row-by-row handcrafted asymmetric 3-tongue bonfire silhouette (y=2..27):
    #   - Left shoulder tongue crests at y=7 (x=9..10)
    #   - Tall central-left main plume crests at y=2 (x=15..16)
    #   - Vigorous right tongue crests at y=4 (x=20..21)
    # Color codes:
    #   'M'=mapl[3], 'r'=red[3], 'R'=red[4], 'o'=org[3], 'O'=org[4],
    #   'A'=org[5], 'y'=yel[4], 'Y'=yel[5], 'C'=crm[6], 'W'=wht[6]
    cmap = {
        "M": mapl[3],
        "r": red[3],
        "R": red[4],
        "o": org[3],
        "O": org[4],
        "A": org[5],
        "y": yel[4],
        "Y": yel[5],
        "C": crm[6],
        "W": wht[6],
    }

    # Each row starts at x=6 (20 chars wide -> x=6..25); '.' leaves background untouched
    plume_rows: list[tuple[int, str]] = [
        (2,  "..........R........."),
        (3,  ".........Ro....r...."),
        (4,  ".........ROr..Ro...."),
        (5,  "....r...roOR..oR...."),
        (6,  "...Ro...ROyO.roO...."),
        (7,  "...oOr..Oyyo.oOOr..."),
        (8,  "..roOO.rOYYorOyOo..."),
        (9,  "..RoyO.OOYYOOyyOor.."),
        (10, "..OyyooOyYWYOyYOo..."),
        (11, "..OyYYOoYWWWYYyOor.."),
        (12, ".roYYyYYYWYWYYYOO..."),
        (13, ".RoyYYYYYWWWYYYyOr.."),
        (14, ".oOyYYWYYWWWYWWYyOo."),
        (15, ".RoyYYWWYWWWWWWYyOor"),
        (16, ".oOYYYWWWYWWWWYYYOO."),
        (17, "roOyYYWWWWYWWWWYYOo."),
        (18, "RoyYYYWWWWCWWWWYYyOR"),
        (19, "oOyYYYWWWWWWWWCYYyoO"),
        (20, "RoYYYYWWWWWWWWCYYYoR"),
        (21, "MoYYYYCWWWWWWWCYYYOM"),
        (22, ".oYYYYCWWWWWWWCYYYo."),
        (23, ".roYYYCWWWWWWCYYYor."),
        (24, "..oYYYYWWWWWWYYYYo.."),
        (25, "..roYYYYWWWWYYYYor.."),
        (26, "...roOYYYYYYYYOor..."),
        (27, ".....roOOYYOOor....."),
    ]

    for py, pattern in plume_rows:
        for idx, ch in enumerate(pattern):
            if ch != ".":
                c.set(6 + idx, py, cmap[ch])

    # Crisp rising crimson, tangerine & golden sparks in the upper tile (y=1..14)
    sparks = [
        (16, 1, red[4]),
        (12, 2, org[4]),
        (21, 2, red[3]),
        (7, 4, red[4]),
        (13, 4, yel[5]),
        (23, 5, org[4]),
        (6, 9, red[3]),
        (25, 9, org[3]),
        (5, 13, red[4]),
        (26, 13, red[3]),
    ]
    for sx, sy, scol in sparks:
        c.set(sx, sy, scol)

    return c.save("ai-ogv2-great-stone-brazier-lit.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    generators = [
        gen_long_hearth_3,
        gen_long_hearth_4,
        gen_long_hearth_5,
        gen_long_hearth_6,
        gen_great_stone_brazier,
        gen_great_stone_brazier_lit,
    ]
    for fn in generators:
        out = fn()
        with Image.open(out) as im:
            size = im.size
        print(f"Generated {out.relative_to(REPO_ROOT)} ({size[0]}x{size[1]})")


if __name__ == "__main__":
    main()
