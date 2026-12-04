#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w1_sengoku / b03_street_village.

Generates 6 Gold-standard 3/4 top-down RPG objects for `sengoku-edo` street & village scenes:
  1. se-ogv2-bench-red.png     (32x16, 2x1) - Edo teahouse wooden bench draped in scarlet mosen felt
  2. se-ogv2-bench-parasol.png (32x48, 2x3) - Edo red oil-paper parasol (nodate-gasa) over crimson bench
  3. se-ogv2-notice-board.png  (32x32, 2x2) - Edo kawara-roofed wooden decree board (kosatsu)
  4. se-ogv2-sake-barrels.png  (32x32, 2x2) - Pyramid of 3 straw-wrapped sake casks (komodaru) on skid
  5. se-ogv2-rice-bales.png    (32x32, 2x2) - Pyramid stack of 5 woven straw rice bales (komedawara)
  6. se-ogv2-haystack.png      (16x32, 1x2) - Conical Japanese rice-straw stack (nio) on bamboo pole

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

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

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def verify_clean(self) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Off-palette RGB {(r,g,b)} at ({x},{y})"

    def save(self, filename: str) -> Path:
        self.verify_clean()
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# Shared Helper: Draw Crimson Mosen-Draped Teahouse Bench (Shogi)
# =============================================================================
def draw_shogi_bench(
    c: Canvas,
    y_top: int,
    shaded_zone: tuple[int, int] | None = None,
    stone_stand: bool = False,
) -> None:
    """Render a 2x1 (x=2..28, height=13px) scarlet-felt Edo teahouse bench at y_top..y_top+12."""
    red, maple, aka = R["red"], R["maple"], R["aka"]
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    stone, ibushi = R["stone"], R["ibushi"]
    yel = R["yellow"]

    y_seat0 = y_top          # back outline of top seat plane
    y_roll = y_top + 5       # front-top rolled felt lip (6px top plane: y_top..y_top+5)
    y_skirt0 = y_top + 6     # draped scarlet valance top
    y_skirt2 = y_top + 8     # draped scarlet valance hem
    y_frame = y_top + 9      # dark cedar under-apron & leg tops
    y_foot = y_top + 12      # cedar leg bottoms

    # --- 1. Ground Contact Shadow (bottom-right & under bench frame) ---
    for sy in range(y_top + 10, y_top + 14):
        for sx in range(3, 31):
            if sy == y_top + 13 and (sx < 5 or sx > 29):
                continue
            inner = (sy <= y_top + 12 and 4 <= sx <= 28)
            c.shadow(sx, sy, inner=inner)
    for sy in range(y_top + 6, y_top + 12):
        c.shadow(29, sy, inner=(sy >= y_top + 8))
        if sy >= y_top + 8:
            c.shadow(30, sy, inner=False)

    # --- 2. Under-Bench Dark Cedar Structural Frame, Stretcher & Legs ---
    # Recessed back legs peeking in shadow
    for bx in (7, 22):
        c.vline(bx, y_frame, y_foot - 1, dw[1])
        c.vline(bx + 1, y_frame, y_foot - 1, dw[0])

    # Horizontal cedar cross-stretcher (nuki) between legs
    c.hline(6, 24, y_top + 10, wood[2])
    c.hline(6, 24, y_top + 11, dw[1])

    # Optional carved granite parasol base block nestled beneath center of bench
    if stone_stand:
        # Sunlit beveled stone pedestal (x=12..18, y=y_frame..y_foot)
        c.hline(12, 18, y_frame, ibushi[5])
        c.set(12, y_frame, ibushi[6])
        c.set(18, y_frame, stone[2])
        for sy in range(y_frame + 1, y_foot):
            c.set(12, sy, stone[2])
            c.set(13, sy, stone[5] if sy == y_frame + 1 else stone[4])
            c.set(14, sy, stone[4] if sy == y_frame + 1 else stone[3])
            c.set(15, sy, stone[3])
            c.set(16, sy, stone[3] if sy == y_frame + 1 else stone[2])
            c.set(17, sy, stone[2])
            c.set(18, sy, stone[0])
        c.hline(12, 18, y_foot, stone[0])
        # Bamboo pole socket collar at top of stone block
        c.hline(14, 16, y_frame, wood[2])

    # Stout front-left cedar leg (x=4..6) & front-right cedar leg (x=24..26)
    for lx, is_left in [(4, True), (24, False)]:
        for sy in range(y_frame, y_foot + 1):
            if sy == y_foot:
                c.set(lx, sy, wood[1])
                c.set(lx + 1, sy, dw[1])
                c.set(lx + 2, sy, dw[0])
            else:
                c.set(lx, sy, cedar[3] if is_left else cedar[2])
                c.set(lx + 1, sy, wood[3] if is_left else wood[2])
                c.set(lx + 2, sy, dw[1] if is_left else dw[0])

    # Exposed dark-cedar bench apron rail just under the wavy mosen hem
    c.hline(3, 27, y_frame, dw[1])
    for sx in (5, 11, 19, 25):
        c.set(sx, y_frame, wood[2])

    # --- 3. 3/4 Top Seat Plane Draped in Rich Scarlet Mosen Felt (y_seat0..y_roll) ---
    for y in range(y_seat0, y_roll + 1):
        dy = y - y_seat0
        for x in range(2, 29):
            # Chamfered back corners at dy=0
            if dy == 0 and x in (2, 28):
                continue
            in_parasol_shade = (
                shaded_zone is not None and shaded_zone[0] <= x <= shaded_zone[1] and dy >= 1
            )
            # Back outline (material-tinted deep crimson)
            if dy == 0:
                c.set(x, y, maple[1] if x < 14 else maple[0])
                continue
            # Left & right folded wool side borders
            if x == 2:
                c.set(x, y, red[2] if dy < 4 else maple[1])
                continue
            if x == 28:
                c.set(x, y, maple[0])
                continue

            # Front-top plump rolled lip (dy == 5) where felt bends over wooden edge
            if dy == 5:
                # Natural gather dips at x=9, 16, 22 feeding into front vertical folds
                if x in (9, 16, 22):
                    col = maple[3] if in_parasol_shade else red[3]
                elif in_parasol_shade:
                    col = red[3] if x < 19 else maple[3]
                elif x < 13:
                    col = red[5] if x % 3 != 0 else aka[6]
                elif x < 22:
                    col = red[4]
                else:
                    col = red[3]
                c.set(x, y, col)
                continue

            # Interior top felt plane (dy=1..4): underlying wooden slat impressions + diagonal wool creases
            slat_groove = (dy == 2 and x % 6 == 0) or (dy == 3 and (x + 3) % 7 == 0)
            diag_crease = ((x + dy * 2) in (13, 21, 29))
            if in_parasol_shade:
                if diag_crease or slat_groove:
                    col = maple[2]
                elif (x + dy) % 3 == 0:
                    col = red[2]
                else:
                    col = maple[3]
            else:
                if x + dy < 11:
                    col = red[5] if (x + dy) in (6, 8) else (red[3] if slat_groove else red[4])
                elif diag_crease:
                    col = maple[3] if x < 20 else red[2]
                elif slat_groove:
                    col = red[3] if x < 18 else maple[3]
                elif x > 23:
                    col = red[2] if dy > 2 else maple[3]
                else:
                    col = red[4] if (x < 16 and dy in (1, 4)) else red[3]
            c.set(x, y, col)

    # Subtle woven gold corner-tassel stitch accents at front corners (traditional mosen corner tie)
    c.set(3, y_roll, yel[4])
    c.set(27, y_roll, yel[2])

    # --- 4. Front Vertical Draped Scarlet Skirt with Pleated Folds (y_skirt0..y_skirt2) ---
    # Fold map across x=2..28: ridges (+1), mid (0), deep pleats (-1), corner box-pleats
    fold_profile = [
        -1,  1,  0, -1,  1,  1,  0, -1,  1,  0,  1,  0, -1,
         0, -1,  1,  0,  0, -1,  1,  0, -1,  0,  1, -1,  0, -1,
    ]  # length 27 for x=2..28
    for dy_s, y in enumerate(range(y_skirt0, y_skirt2 + 1)):
        for idx, x in enumerate(range(2, 29)):
            f = fold_profile[idx]
            in_shade = shaded_zone is not None and (shaded_zone[0] + 1) <= x <= shaded_zone[1]
            if x == 2:
                c.set(x, y, maple[1] if dy_s < 2 else maple[0])
                continue
            if x == 28:
                c.set(x, y, maple[0])
                continue
            if dy_s == 2:
                # Undulating/scalloped bottom hem: ridges hang 1px lower in rich dark crimson, troughs tuck up
                if f == 1:
                    c.set(x, y, red[2] if (x < 14 and not in_shade) else maple[2])
                    # Soft scalloped overhang onto y_frame at peak fold ridges
                    if x in (6, 12, 21):
                        c.set(x, y_frame, maple[0])
                elif f == 0:
                    c.set(x, y, maple[1] if x < 18 else maple[0])
                else:
                    # Tucked crease reveals shadowed wood/hem line
                    c.set(x, y, maple[0])
                continue

            # dy_s == 0 or 1: sculpted vertical drapery shading
            if f == 1:
                if in_shade:
                    col = red[2] if dy_s == 0 else maple[2]
                else:
                    col = (red[4] if x < 12 else red[3]) if dy_s == 0 else (red[3] if x < 15 else maple[3])
            elif f == 0:
                col = (maple[2] if in_shade else red[2]) if dy_s == 0 else maple[2]
            else:
                col = maple[1] if dy_s == 0 else maple[0]
            c.set(x, y, col)


# =============================================================================
# 1. se-ogv2-bench-red.png (32x16, 2x1) - Edo Scarlet-Draped Teahouse Bench
# =============================================================================
def gen_bench_red() -> Path:
    c = Canvas(32, 16)
    draw_shogi_bench(c, y_top=2, shaded_zone=None, stone_stand=False)
    return c.save("se-ogv2-bench-red.png")


# =============================================================================
# 2. se-ogv2-bench-parasol.png (32x48, 2x3) - Edo Nodate-Gasa Tea-Stall Parasol
# =============================================================================
def gen_bench_parasol() -> Path:
    c = Canvas(32, 48)
    red, maple, aka = R["red"], R["maple"], R["aka"]
    straw, wood, cedar, dw = R["straw"], R["wood"], R["cedar"], R["darkwood"]
    kuro, white, cream, yel = R["kuro"], R["white"], R["cream"], R["yellow"]

    # --- 1. Lower Bench + Carved Stone Stand + Overhead Canopy Shadow (y=32..45) ---
    draw_shogi_bench(c, y_top=32, shaded_zone=(10, 25), stone_stand=True)
    # Extra broad parasol ambient ground shadow to bottom-right
    for sx in range(6, 31):
        c.shadow(sx, 45, inner=(9 <= sx <= 27))
    for sx in range(10, 29):
        c.shadow(sx, 46, inner=False)

    # --- 2. Tall Seasoned Bamboo Center Pole (x=14..16, y=18..32 & y=41) ---
    for y in range(18, 33):
        if y <= 20:
            # Under-canopy shadow zone around bamboo stretcher hub
            c.set(14, y, wood[2])
            c.set(15, y, straw[2])
            c.set(16, y, dw[1])
        elif y in (23, 28):
            # Crisp raised bamboo node rings (fushi)
            c.set(14, y, straw[5])
            c.set(15, y, yel[4])
            c.set(16, y, wood[2])
        else:
            c.set(14, y, straw[4] if y < 27 else straw[3])
            c.set(15, y, straw[5] if y < 26 else straw[4])
            c.set(16, y, wood[2])
    # Pole entering stone stand socket under the bench
    c.set(14, 41, straw[3])
    c.set(15, 41, straw[2])
    c.set(16, 41, wood[1])

    # Under-canopy decorative bamboo rib-stretcher (hajiki) glimpsed at y=17..19
    for rx, ry, rcol in [
        (11, 17, wood[2]), (12, 18, straw[3]), (13, 18, yel[3]),
        (17, 18, wood[2]), (18, 18, wood[1]), (19, 17, dw[1]),
        (13, 19, red[3]),  (17, 19, maple[2]),  # decorative red silk thread binding (kagari-ito)
    ]:
        c.set(rx, ry, rcol)

    # --- 3. Iconic 3/4 Red Oil-Paper Parasol Canopy (Nodate-Gasa, x=1..29, y=1..17) ---
    # Canopy span per row y=2..17 (29px wide 3/4 elliptical dome with gently curved front skirt)
    canopy_spans: dict[int, tuple[int, int]] = {
        2:  (12, 18),
        3:  (9, 21),
        4:  (7, 23),
        5:  (5, 25),
        6:  (4, 26),
        7:  (3, 27),
        8:  (2, 28),
        9:  (1, 29),
        10: (1, 29),
        11: (1, 29),
        12: (1, 29),
        13: (2, 28),
        14: (4, 26),
        15: (6, 24),
        16: (9, 21),
    }

    # Apex center in 3/4 perspective (shifted north of geometric center so front slope is rich & broad)
    ax, ay = 15.0, 5.0
    import math

    for y, (x0, x1) in canopy_spans.items():
        for x in range(x0, x1 + 1):
            is_outer_side = (x == x0 or x == x1)
            is_back_edge = (y == 2) or (y == 3 and x in (9, 10, 20, 21)) or (y == 4 and x in (7, 23))

            # Check if near the lower scalloped front eave rim
            next_span = canopy_spans.get(y + 1)
            is_front_rim = (next_span is None) or (x < next_span[0] or x > next_span[1])
            next2_span = canopy_spans.get(y + 2)
            is_valance_band = (not is_front_rim) and (
                (next2_span is None) or (x < next2_span[0] or x > next2_span[1])
            )

            dx = x - ax
            dy = (y - ay) * 1.25
            dist = math.hypot(dx, dy)
            angle = math.atan2(dy, dx)  # -pi..pi

            # 16 radial bamboo ribs around the 360° canopy
            sector_f = (angle + math.pi) / (2.0 * math.pi) * 16.0
            sector_idx = int(sector_f) % 16
            rib_frac = abs(sector_f - round(sector_f))
            on_rib = dist >= 2.3 and rib_frac < 0.13

            # Outer silhouette / dark lacquer rim band (authentic nodate-gasa kuro-fuchi)
            if is_back_edge:
                c.set(x, y, maple[1] if x < 15 else maple[0])
                continue
            if is_front_rim:
                # Crisp dark-lacquered & deep-crimson scalloped oil-paper rim
                if on_rib:
                    c.set(x, y, kuro[1])
                else:
                    c.set(x, y, maple[0] if x > 17 else kuro[2] if x < 8 else red[0])
                continue
            if is_outer_side:
                c.set(x, y, red[1] if x == x0 else maple[0])
                continue

            # Subtle traditional inner white/cream bullseye accent ring (ja-no-me / 蛇の目) near crown!
            on_janome_ring = 3.2 <= dist <= 4.3

            # Directional 3/4 dome illumination: bright top-left (-2.4 rad), warm front-left, deep right/back-right
            # Sun vector roughly (-0.72, -0.69)
            nx = dx / max(1.0, 14.0)
            ny = (y - 7.5) / 9.0
            sun_dot = (-0.72 * nx) + (-0.58 * ny) + 0.25

            if is_valance_band:
                # Rich crimson border just above the dark lacquer rim
                if on_rib:
                    col = maple[1] if sun_dot < 0.1 else red[1]
                else:
                    col = red[3] if sun_dot > 0.35 else (red[2] if sun_dot > 0.0 else maple[1])
                c.set(x, y, col)
                continue

            if on_janome_ring:
                if on_rib:
                    col = red[3] if sun_dot > 0.15 else maple[2]
                else:
                    col = white[6] if sun_dot > 0.35 else (cream[5] if sun_dot > 0.05 else cream[3])
                c.set(x, y, col)
                continue

            # Ribbed radial oil-paper gores: slight gore convexity (brighter on sunward half of each wedge)
            wedge_phase = sector_f - math.floor(sector_f)
            gore_boost = 0.08 if (wedge_phase < 0.5) else -0.06
            lit = sun_dot + gore_boost + (0.04 if (sector_idx % 2 == 0) else -0.03)

            if on_rib:
                # Translucent oiled paper over dark bamboo rib line
                if lit > 0.45:
                    col = aka[5]
                elif lit > 0.18:
                    col = red[2]
                elif lit > -0.08:
                    col = maple[2]
                else:
                    col = maple[1]
            else:
                if lit > 0.58:
                    col = red[5]
                elif lit > 0.34:
                    col = aka[6] if dist < 7.5 else red[4]
                elif lit > 0.12:
                    col = red[3]
                elif lit > -0.12:
                    col = maple[3]
                else:
                    col = maple[2] if y < 12 else maple[1]
            c.set(x, y, col)

    # --- 4. Top Lacquered Crown Cap & Rattan Finial (rokuro-gakushi, x=13..17, y=1..5) ---
    c.hline(14, 16, 1, kuro[2])
    c.set(15, 1, kuro[4])
    c.set(14, 2, straw[5]); c.set(15, 2, yel[5]); c.set(16, 2, straw[3])  # golden rattan finial tie
    c.set(13, 3, kuro[3]);  c.set(14, 3, kuro[5]); c.set(15, 3, kuro[4]); c.set(16, 3, kuro[2]); c.set(17, 3, kuro[1])
    c.set(13, 4, kuro[2]);  c.set(14, 4, kuro[3]); c.set(15, 4, kuro[2]); c.set(16, 4, kuro[1]); c.set(17, 4, kuro[0])
    c.hline(14, 16, 5, maple[1])

    return c.save("se-ogv2-bench-parasol.png")


# =============================================================================
# 3. se-ogv2-notice-board.png (32x32, 2x2) - Edo Decree Board (Kosatsu)
# =============================================================================
def gen_notice_board() -> Path:
    c = Canvas(32, 32)
    kawara, ibushi, kuro, steel = R["kawara"], R["ibushi"], R["kuro"], R["steel"]
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, kinari, straw = R["cream"], R["kinari"], R["straw"]
    stone, flag, red = R["stone"], R["flagstone"], R["red"]

    # --- 1. Ground Contact Shadow & Stone Post Plinths (y=27..31) ---
    for sy in range(28, 32):
        for sx in range(3, 31):
            if sy == 31 and (sx < 5 or sx > 29):
                continue
            c.shadow(sx, sy, inner=(sy <= 30 and 4 <= sx <= 28))
    c.shadow(29, 27, inner=False)

    # Low stone gravel curb / threshold between post footings (x=7..24, y=28..29)
    for sx in range(7, 25):
        c.set(sx, 28, flag[3] if (sx % 3 != 0) else flag[2])
        c.set(sx, 29, flag[1])

    # Stout Left & Right Timber Posts (hashira, x=4..6 and x=25..27, y=22..29)
    for px, is_left in [(4, True), (25, False)]:
        for py in range(22, 28):
            c.set(px, py, cedar[4] if is_left else cedar[3])
            c.set(px + 1, py, wood[3] if is_left else wood[2])
            c.set(px + 2, py, dw[1] if is_left else dw[0])
        # Black iron base collar (ne-makikanagu) at y=27
        c.set(px, 27, kuro[4] if is_left else kuro[3])
        c.set(px + 1, 27, kuro[2])
        c.set(px + 2, 27, kuro[0])
        # Carved granite foundation stone (tsuka-ishi, x=px-1..px+3, y=28..29)
        c.set(px - 1, 28, stone[3]); c.set(px, 28, stone[6] if is_left else stone[5])
        c.set(px + 1, 28, stone[4]); c.set(px + 2, 28, stone[3]); c.set(px + 3, 28, stone[1])
        c.hline(px - 1, px + 3, 29, stone[0])
        c.set(px, 29, stone[2]); c.set(px + 1, 29, stone[1])

    # Horizontal timber tie-beam (nuki) bracing the two posts at y=25..26
    for sx in range(7, 25):
        c.set(sx, 25, cedar[3] if sx < 16 else wood[3])
        c.set(sx, 26, wood[1])
    # Mortise tenon pegs on outer side of posts (x=3 and x=28, y=25..26)
    c.set(3, 25, cedar[4]); c.set(3, 26, wood[1])
    c.set(28, 25, wood[2]); c.set(28, 26, dw[0])

    # --- 2. Framed Weathered Cypress Plank Board & Iron Brackets (y=10..22, x=2..29) ---
    # Protruding lower rain-drip wooden sill (y=21..22, x=2..29)
    c.hline(2, 29, 21, cedar[5])
    c.set(2, 21, cedar[6]); c.set(29, 21, wood[2])
    c.hline(2, 29, 22, wood[2])
    c.set(29, 22, dw[0])
    # Cast shadow under sill across posts/void
    c.hline(7, 24, 23, ink := R["ink"][0])
    c.set(4, 23, dw[1]); c.set(5, 23, dw[0]); c.set(25, 23, dw[0]); c.set(26, 23, dw[0])

    # Heavy outer cypress frame stiles (x=3..4 and x=27..28, y=10..20)
    for py in range(10, 21):
        c.set(3, py, cedar[4] if py > 11 else wood[2])
        c.set(4, py, wood[3] if py > 11 else dw[1])
        c.set(27, py, wood[3] if py > 11 else dw[1])
        c.set(28, py, wood[0])

    # Weathered horizontal cypress backing planks (x=5..26, y=11..20)
    for py in range(11, 21):
        for px in range(5, 27):
            if py == 11:
                # Deep eave overhang shadow along top of board
                c.set(px, py, dw[1] if px > 16 else dw[2])
            elif py == 12:
                c.set(px, py, wood[2] if px < 16 else wood[1])
            elif py in (15, 18):
                # Distinct horizontal plank join seams
                c.set(px, py, wood[2] if (px % 5 != 0) else wood[1])
            else:
                # Sunlit aged hinoki grain with subtle knots & right-side falloff
                knot = (px == 12 and py == 19) or (px == 19 and py == 13)
                if knot:
                    c.set(px, py, wood[2])
                elif px < 12:
                    c.set(px, py, cedar[4] if ((px + py) % 3 != 0) else cedar[3])
                elif px < 20:
                    c.set(px, py, cedar[3] if ((px * 2 + py) % 4 != 0) else wood[4])
                else:
                    c.set(px, py, wood[3] if py < 17 else wood[2])

    # Wrought-Iron Corner Brackets (kanagu) with silver-steel rivet glints
    iron_brackets = [
        # Top-left L-bracket
        (3, 11, kuro[3]), (4, 11, kuro[4]), (5, 11, kuro[2]), (3, 12, steel[4]), (4, 12, kuro[1]),
        # Top-right L-bracket
        (26, 11, kuro[2]), (27, 11, kuro[3]), (28, 11, kuro[1]), (27, 12, steel[3]), (28, 12, kuro[0]),
        # Bottom-left L-bracket
        (3, 19, kuro[3]), (3, 20, steel[5]), (4, 20, kuro[2]), (5, 20, kuro[2]), (3, 21, kuro[3]), (4, 21, kuro[1]),
        # Bottom-right L-bracket
        (28, 19, kuro[1]), (26, 20, kuro[1]), (27, 20, steel[4]), (28, 20, kuro[0]), (27, 21, kuro[2]), (28, 21, kuro[1]),
    ]
    for ix, iy, icol in iron_brackets:
        c.set(ix, iy, icol)

    # --- 3. Pinned Pentagonal Wooden Decree Plaques (Kosatsu-fuda) ---
    def draw_plaque(x0: int, y0: int, w_p: int, h_p: int, aged: bool = False, seal: bool = False) -> None:
        x1 = x0 + w_p - 1
        y1 = y0 + h_p - 1
        # 1px drop shadow on plank board (right & bottom)
        c.vline(x1 + 1, y0 + 1, y1 + 1, wood[1])
        c.hline(x0 + 1, x1 + 1, y1 + 1, wood[1])

        # Pointed yamagata (gable) top row y0 & body y0+1..y1
        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                if py == y0 and px in (x0, x1):
                    # Chamfered shoulders of traditional Edo kosatsu tablet
                    continue
                if py == y0:
                    c.set(px, py, cream[6] if not aged else cream[4])
                elif px == x0:
                    c.set(px, py, cream[5] if not aged else cream[4])
                elif px == x1 or py == y1:
                    c.set(px, py, cream[3] if not aged else straw[3])
                else:
                    c.set(px, py, (cream[5] if px < x0 + w_p // 2 else cream[4]) if not aged else straw[4])

        # Iron hanging nail head near gable peak
        nail_x = x0 + w_p // 2
        c.set(nail_x, y0 + 1, kuro[1])

        # Vertical columns of sumi-ink Edo brush calligraphy (broken pixel rhythm, never flat stripes)
        cols_x = [x0 + 1 + c_i * 2 for c_i in range((w_p - 1) // 2)]
        for ci, cx in enumerate(cols_x):
            if cx >= x1:
                continue
            for cy in range(y0 + 2, y1):
                if (cy + ci) % 3 == 1:
                    c.set(cx, cy, kuro[2])
                elif (cy * 2 + ci) % 3 == 0:
                    c.set(cx, cy, stone[1] if not aged else wood[2])

        # Optional vermilion magistrate hanko seal at bottom-left
        if seal:
            c.set(x0 + 1, y1 - 1, red[3])

    # Plaque 1: Tall primary shogunate edict (left, 6x8: x=6..11, y=12..19)
    draw_plaque(6, 12, 6, 8, aged=False, seal=False)
    # Plaque 2: Central town magistrate decree with red seal (center, 6x7: x=13..18, y=13..19)
    draw_plaque(13, 13, 6, 7, aged=False, seal=True)
    # Plaque 3: Slightly smaller older weathered road/tariff plaque (right, 5x6: x=20..24, y=13..18)
    draw_plaque(20, 13, 5, 6, aged=True, seal=False)

    # --- 4. 3/4 Top Plane: Grey Kawara Tiled Gable Eaves Roof (y=1..10, x=1..30) ---
    # Stacked noshi-gawara ridge beam (munagi, y=1..3, x=2..29)
    c.hline(3, 28, 1, kawara[1])
    for sx in range(3, 29):
        c.set(sx, 2, ibushi[6] if sx < 17 else kawara[5])
        c.set(sx, 3, kawara[3] if (sx % 2 == 0) else kawara[2])

    # Sculpted Onigawara (demon-tile ridge end-caps) at left (x=2..3) & right (x=28..29)
    c.set(2, 1, ibushi[5]); c.set(3, 1, ibushi[7]); c.set(2, 2, kawara[6]); c.set(2, 3, kawara[2])
    c.set(28, 1, kawara[5]); c.set(29, 1, kawara[3]); c.set(29, 2, kawara[4]); c.set(29, 3, kawara[1])

    # Sloped Hon-buki Kawara Tile Courses (y=4..8, x=1..30):
    # Convex round marugawara ribs every 3px (x = 3, 6, 9, 12, 15, 18, 21, 24, 27) over concave pan tiles
    for py in range(4, 9):
        is_course_step = (py in (5, 7))
        for px in range(1, 31):
            # Gable bargeboard (hafu) / outer keraba verge tiles at x=1..2 and x=29..30
            if px == 1:
                c.set(px, py, kawara[2] if py > 4 else CLEAR)
                continue
            if px == 30:
                c.set(px, py, kawara[0] if py > 4 else CLEAR)
                continue
            if px == 2:
                c.set(px, py, kawara[5] if py < 7 else kawara[4])
                continue
            if px == 29:
                c.set(px, py, kawara[2] if py < 7 else kawara[1])
                continue

            sun_bias = 1 if (px + py < 21) else (0 if px < 22 else -1)
            rib_mod = px % 3
            if rib_mod == 0:
                # Raised cylindrical marugawara roll tile catching top-left sun
                if is_course_step:
                    col = kawara[4 + max(0, sun_bias)]
                else:
                    col = ibushi[6] if sun_bias > 0 else (kawara[6] if sun_bias == 0 else kawara[5])
            elif rib_mod == 1:
                # Immediate shadow flank to the right of the raised roll tile
                col = kawara[1] if is_course_step else (kawara[2] if sun_bias >= 0 else kawara[1])
            else:
                # Concave hiragawara pan tile trough
                if is_course_step:
                    col = kawara[2] if sun_bias >= 0 else kawara[1]
                else:
                    col = kawara[4] if sun_bias > 0 else (kawara[3] if sun_bias == 0 else kawara[2])
            c.set(px, py, col)

    # Round eave-end tiles (nokimarugawara) with tomoe medallions along y=9 (x=1..30)
    c.set(1, 9, kawara[1]); c.set(30, 9, kawara[0])
    for px in range(2, 30):
        if px % 3 == 0:
            c.set(px, 9, ibushi[7] if px < 18 else kawara[6])
        else:
            c.set(px, 9, kawara[1] if px % 3 == 2 else kawara[2])

    # Dark timber eave fascia & protruding rafter tips along y=10 (x=2..29)
    c.hline(2, 29, 10, dw[0])
    for px in range(3, 28, 3):
        c.set(px, 10, cedar[4] if px < 18 else wood[3])

    return c.save("se-ogv2-notice-board.png")


# =============================================================================
# 4. se-ogv2-sake-barrels.png (32x32, 2x2) - Stacked Edo Komodaru Sake Casks
# =============================================================================
def gen_sake_barrels() -> Path:
    c = Canvas(32, 32)
    straw, yel = R["straw"], R["yellow"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    cream, white, navy, red, kuro = R["cream"], R["white"], R["navy"], R["red"], R["kuro"]

    # --- 1. Ground Contact Shadow & Cedar Brewery Skid Base (y=26..31) ---
    for sy in range(28, 32):
        for sx in range(2, 31):
            if sy == 31 and (sx < 4 or sx > 29):
                continue
            c.shadow(sx, sy, inner=(sy <= 30 and 3 <= sx <= 28))
    for sy in range(20, 29):
        c.shadow(29, sy, inner=(sy >= 25))
        if sy >= 25:
            c.shadow(30, sy, inner=False)

    # Heavy cedar brewery skid pallet (udegi, x=2..28, y=26..29)
    c.hline(2, 28, 26, cedar[5])  # sunlit top plank deck
    c.set(2, 26, cedar[6]); c.set(28, 26, wood[2])
    c.hline(2, 28, 27, wood[3])
    c.set(2, 27, wood[4]); c.set(28, 27, dw[1])
    # Dark under-skid gap at y=28..29
    c.hline(3, 27, 28, dw[0])
    # 3 stout front-facing timber skid runner blocks (x=4..6, 14..16, 24..26, y=27..29)
    for rx in (4, 14, 24):
        c.rect(rx, 27, rx + 2, 29, wood[1])
        c.set(rx, 28, cedar[6] if rx < 20 else cedar[5])
        c.set(rx + 1, 28, cedar[4])
        c.set(rx + 2, 28, wood[2])
        c.hline(rx, rx + 2, 29, dw[1])

    # Deep dark crevice between bottom-left and bottom-right barrels before drawing them
    c.rect(13, 14, 17, 25, dw[0])

    # --- 2. Reusable 3/4 Komodaru Sake Cask Renderer (w=13, h=14) ---
    def draw_komodaru(bx: int, by: int, crest_variant: int, right_shaded: bool = False) -> None:
        # 13px wide (dx=0..12), 14px tall (dy=0..13)
        # 3/4 Elliptical Top Plane: dy=0..4 (5px tall = 36% of barrel height!)
        top_spans = {
            0: (3, 9),
            1: (1, 11),
            2: (0, 12),
            3: (0, 12),
            4: (1, 11),
        }
        for dy, (dx0, dx1) in top_spans.items():
            for dx in range(dx0, dx1 + 1):
                x, y = bx + dx, by + dy
                is_rim = (dy == 0) or (dx in (dx0, dx1)) or (dy == 4 and dx in (1, 2, 10, 11))
                # Inner wooden cedar bung lid (kagami) visible in center (dx=4..8, dy=1..3)
                in_lid = (4 <= dx <= 8) and (1 <= dy <= 3)

                if dy == 0:
                    c.set(x, y, straw[2] if dx < 7 else straw[1])
                elif dx == 0:
                    c.set(x, y, straw[2])
                elif dx == 12:
                    c.set(x, y, straw[0])
                elif in_lid:
                    # Pale hinoki/cedar barrel head with dark diagonal rope cross-ties!
                    if (dx - 4 == dy - 1) or (8 - dx == dy - 1):
                        c.set(x, y, kuro[2] if dx != 6 else straw[5])  # crossed binding cords + center knot
                    else:
                        c.set(x, y, cedar[6] if dx < 7 else cedar[4])
                elif dy == 4:
                    # Sunlit front-top rolled straw crown lip!
                    c.set(x, y, yel[5] if (dx < 6 and not right_shaded) else (straw[5] if dx < 9 else straw[3]))
                else:
                    # Radial folded straw mat crown wrap (kagami-komo)
                    c.set(x, y, straw[5] if (dx + dy < 8 and not right_shaded) else (straw[4] if dx < 9 else straw[3]))

        # Front-top outline transition at dy=4 outer shoulders (dx=0, 12)
        c.set(bx + 0, by + 4, straw[3])
        c.set(bx + 12, by + 4, straw[0])

        # Cylindrical Woven-Straw Body (dy=5..13, dx=0..12)
        for dy in range(5, 14):
            y = by + dy
            # Rounded bottom ellipse at dy=13 (dx=2..10) & dy=12 (dx=1..11)
            dx0 = 2 if dy == 13 else (1 if dy == 12 else 0)
            dx1 = 10 if dy == 13 else (11 if dy == 12 else 12)

            for dx in range(dx0, dx1 + 1):
                x = bx + dx
                if dy == 13:
                    c.set(x, y, straw[0] if dx > 5 else straw[1])
                    continue
                if dx == dx0:
                    c.set(x, y, straw[1] if dx0 == 0 else straw[0])
                    continue
                if dx == dx1:
                    c.set(x, y, wood[0] if dy > 9 else straw[0])
                    continue

                # Braided horizontal hemp/black-tarred binding ropes at dy=5 and dy=11
                if dy in (5, 11):
                    # Twisted two-tone rope (dark tarred palm/hemp + golden straw strand)
                    if (dx + dy) % 2 == 0:
                        col = yel[4] if (dx < 6 and not right_shaded) else straw[3]
                    else:
                        col = kuro[2] if dx < 9 else kuro[1]
                    c.set(x, y, col)
                    continue

                # Woven komo rush-straw cylinder shading (sunlit left -> shaded right)
                weave = (dx + dy) % 2
                if right_shaded:
                    if dx <= 3:
                        col = straw[4] if weave == 0 else straw[3]
                    elif dx <= 7:
                        col = straw[3] if weave == 0 else straw[2]
                    else:
                        col = straw[2] if dx < 10 else straw[1]
                else:
                    if dx <= 3:
                        col = yel[4] if (weave == 0 and dy < 9) else straw[5]
                    elif dx <= 6:
                        col = straw[4] if weave == 0 else straw[3]
                    elif dx <= 9:
                        col = straw[3] if weave == 0 else straw[2]
                    else:
                        col = straw[1]
                c.set(x, y, col)

        # Diagonal/vertical decorative binding cords on side flanks (dx=2 and dx=10, dy=6..10)
        for dy in range(6, 11):
            c.set(bx + 2, by + dy, kuro[2] if dy % 2 == 0 else straw[4])
            c.set(bx + 10, by + dy, kuro[1] if dy % 2 == 0 else straw[2])

        # Decorative bow knot (agemaki-musubi) centered at (dx=6, dy=5)
        c.set(bx + 5, by + 5, red[3])
        c.set(bx + 6, by + 5, yel[5])
        c.set(bx + 7, by + 5, red[2])

        # Painted Circular Edo Sake Brewery Crest on Front Square Label (dx=3..9, dy=6..10)
        # Cream washi label / stenciled mat ground (7x5 area: dx=3..9, dy=6..10)
        for dy in range(6, 11):
            for dx in range(3, 10):
                if (dy in (6, 10)) and (dx in (3, 9)):
                    continue  # softly rounded corners on stencil panel
                c.set(bx + dx, by + dy, cream[6] if (dx < 6 and not right_shaded) else cream[5] if dx < 8 else cream[4])

        # Circular Indigo/Sumi Brewery Mon (center dx=6, dy=8, radius ~2px)
        ring_pts = [
            (5, 6), (6, 6), (7, 6),
            (4, 7),         (8, 7),
            (4, 8),         (8, 8),
            (4, 9),         (8, 9),
            (5, 10), (6, 10), (7, 10),
        ]
        for rdx, rdy in ring_pts:
            c.set(bx + rdx, by + rdy, navy[1] if rdx < 7 else kuro[1])

        # Inner kanji / crest motif inside the circle + tiny red hanko stamp at (dx=8, dy=9)
        if crest_variant == 0:
            # Top hero cask: classic 'yama-bishi' / mountain-bar sake crest
            c.set(bx + 6, by + 7, kuro[1])
            c.set(bx + 5, by + 8, navy[2]); c.set(bx + 6, by + 8, kuro[1]); c.set(bx + 7, by + 8, navy[1])
            c.set(bx + 6, by + 9, navy[2])
        else:
            # Lower casks: classic 'mitsu-boshi' / horizontal bar brewer crest
            c.set(bx + 5, by + 7, navy[2]); c.set(bx + 7, by + 7, navy[1])
            c.set(bx + 5, by + 8, kuro[1]); c.set(bx + 6, by + 8, kuro[1]); c.set(bx + 7, by + 8, kuro[1])
            c.set(bx + 6, by + 9, navy[2])
        c.set(bx + 8, by + 10, red[3])  # tiny vermilion brewer seal

    # --- 3. Render Bottom Pair, Saddle Cast Shadow, then Top Center Hero Cask ---
    # Bottom-left cask (x=2..14, y=13..26) & Bottom-right cask (x=16..28, y=13..26)
    draw_komodaru(2, 13, crest_variant=1, right_shaded=False)
    draw_komodaru(16, 13, crest_variant=1, right_shaded=True)

    # Contact shadow cast by the top cask onto the inner shoulders of the bottom two casks
    for sy in range(14, 17):
        for sx in range(8, 23):
            if c.get(sx, sy)[3] == 255:
                c.set(sx, sy, straw[1] if sx < 15 else straw[0])

    # Top-center pyramid hero cask (x=9..21, y=2..15)
    draw_komodaru(9, 2, crest_variant=0, right_shaded=False)

    return c.save("se-ogv2-sake-barrels.png")


# =============================================================================
# 5. se-ogv2-rice-bales.png (32x32, 2x2) - Pyramid Stack of 5 Woven Rice Bales
# =============================================================================
def gen_rice_bales() -> Path:
    c = Canvas(32, 32)
    straw, yel = R["straw"], R["yellow"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    cream = R["cream"]

    # --- 1. Ground Contact Shadow & Cedar Dunnage Poles (maruta, y=27..31) ---
    for sy in range(28, 32):
        for sx in range(2, 31):
            if sy == 31 and (sx < 4 or sx > 29):
                continue
            c.shadow(sx, sy, inner=(sy <= 30 and 3 <= sx <= 29))
    for sy in range(18, 29):
        c.shadow(29, sy, inner=(sy >= 24))
        if sy >= 23:
            c.shadow(30, sy, inner=False)

    # Low wooden dunnage logs (korogashi-maruta) keeping rice bales off damp earth (y=28..29)
    c.hline(3, 27, 28, wood[2])
    c.hline(3, 27, 29, dw[1])
    for lx in (4, 14, 24):
        c.set(lx, 28, cedar[5]); c.set(lx + 1, 28, cedar[4])
        c.set(lx, 29, wood[3]);  c.set(lx + 1, 29, wood[1])

    # --- 2. Reusable 3/4 Foreshortened Horizontal Komedawara Bale Renderer ---
    # Each bale lies front-to-back in 3/4 perspective:
    #   - Receding cylindrical woven straw body on top/back (depth_h px tall) wrapped with
    #     thick braided girth bands (yokogake-nawa) & lengthwise spine rope (tategake)
    #   - Distinct circular/oval star-laced straw end-cap (sanbashi) facing front (9x9 px)
    def draw_komedawara(bx: int, by_cap: int, depth_h: int, shade_bias: int = 0) -> None:
        # Bale width = 10px (dx=0..9), front circular sanbashi end-cap at y = by_cap .. by_cap+8 (9px tall)
        # Receding cylindrical top body runs from y_back = by_cap - depth_h down to by_cap + 2
        y_back = by_cap - depth_h

        # A) Receding 3/4 Cylindrical Straw Body (y = y_back .. by_cap + 3)
        for y in range(y_back, by_cap + 4):
            ry = y - y_back
            # Rounded cylinder taper at back rim (ry=0, 1)
            dx0 = 2 if ry == 0 else (1 if ry == 1 else 0)
            dx1 = 7 if ry == 0 else (8 if ry == 1 else 9)
            is_band = (ry in (2, 5, 8)) and (y < by_cap + 1)

            for dx in range(dx0, dx1 + 1):
                x = bx + dx
                if ry == 0:
                    c.set(x, y, straw[1] if dx < 6 else straw[0])
                    continue
                if dx == dx0:
                    c.set(x, y, straw[2] if (dx0 == 0 and shade_bias <= 0) else straw[1])
                    continue
                if dx == dx1:
                    c.set(x, y, straw[0] if shade_bias >= 0 else wood[0])
                    continue

                if is_band:
                    # Raised braided golden-straw girth band (yokogake) wrapping cylinder!
                    if dx <= 3:
                        col = yel[5] if shade_bias <= 0 else yel[4]
                    elif dx <= 6:
                        col = yel[4] if (dx % 2 == 0) else straw[4]
                    else:
                        col = straw[2] if shade_bias <= 0 else straw[1]
                    c.set(x, y, col)
                    # Crisp 1px cinch shadow immediately behind/next to rope band
                    if ry - 1 > 0 and c.get(x, y - 1)[3] == 255 and dx not in (0, 9):
                        c.set(x, y - 1, straw[2] if dx < 5 else straw[1])
                    continue

                # Central lengthwise binding cord (tategake) along cylinder ridge (dx=4)
                if dx == 4 and ry > 1:
                    c.set(x, y, cream[5] if shade_bias <= 0 else straw[4])
                    continue

                # Woven golden rice-straw mat courses (komo) curved across cylinder
                weave = (dx + ry) % 2
                if dx <= 3:
                    if shade_bias < 0:
                        col = yel[5] if weave == 0 else straw[5]
                    elif shade_bias == 0:
                        col = straw[5] if weave == 0 else yel[4]
                    else:
                        col = straw[4] if weave == 0 else straw[3]
                elif dx <= 6:
                    col = (yel[3] if weave == 0 else straw[4]) if shade_bias <= 0 else straw[3]
                else:
                    col = (straw[2] if weave == 0 else straw[1]) if shade_bias <= 0 else straw[1]
                c.set(x, y, col)

        # B) Plump Circular Woven Straw End-Cap (Sanbashi, 10x9 oval at bx..bx+9, by_cap..by_cap+8)
        cap_spans = {
            0: (2, 7),
            1: (1, 8),
            2: (0, 9),
            3: (0, 9),
            4: (0, 9),
            5: (0, 9),
            6: (0, 9),
            7: (1, 8),
            8: (2, 7),
        }
        for dy, (dx0, dx1) in cap_spans.items():
            y = by_cap + dy
            for dx in range(dx0, dx1 + 1):
                x = bx + dx
                is_border = (dy in (0, 8)) or (dx in (dx0, dx1))
                # Braided outer rim ring (nawafuchi) just inside border
                is_inner_ring = (not is_border) and (
                    dy in (1, 7) or dx in (dx0 + 1, dx1 - 1)
                )

                if dy == 0:
                    # Sunlit front-top braided collar of the circular bale end!
                    c.set(x, y, yel[5] if (dx < 6 and shade_bias <= 0) else straw[4])
                elif dy == 8:
                    c.set(x, y, straw[0] if shade_bias >= 0 else wood[0])
                elif dx == dx0:
                    c.set(x, y, straw[2] if dy < 5 else straw[1])
                elif dx == dx1:
                    c.set(x, y, straw[0])
                elif is_inner_ring:
                    # Braided rim rope framing the recessed sanbashi disk
                    if dx + dy < 7 and shade_bias <= 0:
                        c.set(x, y, straw[5] if (dx + dy) % 2 == 0 else yel[4])
                    elif dx > 6 or dy > 5:
                        c.set(x, y, straw[2] if (dx + dy) % 2 == 0 else straw[1])
                    else:
                        c.set(x, y, straw[4] if (dx + dy) % 2 == 0 else yel[3])
                else:
                    # Interior of circular end-cap (dx=2..7, dy=2..6): radial star lacing (kagarinawa)!
                    # Center knot at (4..5, 4)
                    if dx in (4, 5) and dy == 4:
                        c.set(x, y, wood[2] if dx == 4 else straw[0])
                    elif (dx - 2 == dy - 2) or (7 - dx == dy - 2) or (dy == 4 and dx in (2, 7)):
                        # Radial lacing cords pulling end-cap tight
                        c.set(x, y, straw[2] if (dx < 5 and shade_bias <= 0) else straw[1])
                    else:
                        # Warm golden straw disk segments between radial cords
                        c.set(x, y, cream[5] if (dx < 5 and dy < 4 and shade_bias <= 0) else (yel[4] if dx < 6 else straw[3]))

    # --- 3. Assemble Classic 5-Bale Pyramid (3 Bottom Row + 2 Top Saddle Row) ---
    # Bottom row of 3 bales (left x=1..10, center x=10..19, right x=19..28; front caps y=19..27)
    draw_komedawara(bx=1,  by_cap=19, depth_h=7, shade_bias=0)
    draw_komedawara(bx=19, by_cap=19, depth_h=7, shade_bias=1)
    # Center bottom bale sits tightly flanked between left and right bales
    draw_komedawara(bx=10, by_cap=19, depth_h=6, shade_bias=0)

    # Reinforce deep vertical contact crevices between the 3 bottom bales
    c.vline(10, 18, 26, straw[0])
    c.vline(19, 18, 26, straw[0])

    # Cast shadow from the 2 upper bales onto the tops/shoulders of the 3 bottom bales
    for sy in range(17, 21):
        for sx in range(5, 25):
            if sy == 19 and sx in (7, 8, 13, 14, 15, 21, 22):
                c.set(sx, sy, straw[2])
            elif sy <= 18 and c.get(sx, sy)[3] == 255:
                c.set(sx, sy, straw[1] if sx < 16 else straw[0])

    # Top row of 2 bales nestled in the pyramid saddles (left-top x=5..14, right-top x=15..24)
    # Deep 9px receding cylindrical top plane (y=2..11) + front circular caps (y=11..19) -> ~45% top plane!
    draw_komedawara(bx=5,  by_cap=11, depth_h=9, shade_bias=-1)
    draw_komedawara(bx=15, by_cap=11, depth_h=9, shade_bias=0)
    # Crisp dark straw crevice down the saddle seam between the two top bales
    c.vline(15, 4, 18, straw[1])
    c.vline(14, 12, 18, straw[0])

    return c.save("se-ogv2-rice-bales.png")


# =============================================================================
# 6. se-ogv2-haystack.png (16x32, 1x2) - Traditional Conical Rice-Straw Nio
# =============================================================================
def gen_haystack() -> Path:
    c = Canvas(16, 32)
    straw, yel = R["straw"], R["yellow"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    moss, cream = R["moss"], R["cream"]

    # --- 1. Ground Contact Shadow & Wooden Base Crib / Center Stake Foot (y=26..30) ---
    for sy in range(28, 31):
        for sx in range(2, 15):
            if sy == 30 and (sx < 4 or sx > 14):
                continue
            c.shadow(sx, sy, inner=(sy <= 29 and 3 <= sx <= 13))
    for sy in range(22, 29):
        c.shadow(14, sy, inner=(sy >= 26))
        if sy >= 25:
            c.shadow(15, sy, inner=False)

    # Low wooden brushwood/stake base (nio-dai) keeping bottom straw dry (x=4..11, y=27..29)
    c.hline(4, 11, 28, wood[1])
    c.set(5, 28, cedar[4]); c.set(7, 28, cedar[5]); c.set(8, 28, wood[3]); c.set(10, 28, wood[2])
    c.hline(5, 10, 29, dw[1])
    c.set(7, 29, wood[2]); c.set(8, 29, dw[0])

    # --- 2. Center Seasoned Bamboo Pole Protruding at Apex (nio-gui, x=7..8, y=1..4) ---
    c.set(7, 1, straw[5]); c.set(8, 1, moss[3])
    c.set(7, 2, cream[6]); c.set(8, 2, straw[3])  # crisp bamboo node ring
    c.set(7, 3, moss[4]);  c.set(8, 3, moss[2])
    c.set(7, 4, moss[3]);  c.set(8, 4, wood[2])

    # --- 3. Layered Conical Rice-Straw Stack (Wara-Nio, y=4..27, x=1..14) ---
    # 5 overlapping conical tiers from braided top cap (waraboshi) down to full-bellied skirt:
    #   Cap:    y=4..8   (x=5..10 -> x=4..11), tightly bound at y=5 with braided rope collar
    #   Tier 1: y=9..13  (x=3..12), sunlit conical upper shoulder
    #   Tier 2: y=14..18 (x=2..13), golden-ochre mid-upper sheaf course
    #   Tier 3: y=19..23 (x=1..14), plump widest harvest belly
    #   Tier 4: y=24..27 (x=1..14 -> tucked x=2..13), overhanging shaggy drip skirt
    row_spans: dict[int, tuple[int, int]] = {
        4:  (6, 9),
        5:  (5, 10),   # braided top rope collar!
        6:  (5, 10),
        7:  (4, 11),
        8:  (4, 11),   # shaggy waraboshi cap fringe
        9:  (3, 12),   # Tier 1 top (shadowed under cap fringe + sunlit left!)
        10: (3, 12),
        11: (3, 12),
        12: (2, 13),
        13: (2, 13),   # Tier 1 jagged fringe
        14: (2, 13),   # Tier 2
        15: (2, 13),
        16: (1, 14),
        17: (1, 14),
        18: (1, 14),   # Tier 2 jagged fringe
        19: (1, 14),   # Tier 3
        20: (1, 14),
        21: (1, 14),
        22: (1, 14),
        23: (1, 14),   # Tier 3 jagged fringe
        24: (1, 14),   # Tier 4 lower tucked skirt
        25: (1, 14),
        26: (2, 13),
        27: (3, 12),
    }

    tier_under_rows = {9, 14, 19, 24}      # tucked just under overhanging upper sheaf tips
    tier_fringe_rows = {8, 13, 18, 23, 27}  # jagged hanging straw tips

    for y, (x0, x1) in row_spans.items():
        w_row = x1 - x0 + 1
        for x in range(x0, x1 + 1):
            # Normalized horizontal position 0.0 (left) .. 1.0 (right)
            u = (x - x0) / max(1, w_row - 1)

            # Outer material-tinted silhouette (warm golden-brown on left, deep straw/wood on right)
            if x == x0:
                c.set(x, y, straw[2] if y < 18 else straw[1])
                continue
            if x == x1:
                c.set(x, y, straw[0] if y < 20 else wood[0])
                continue

            # Braided straw top binding collar (waraboshi knot) at y=5..6
            if y == 5:
                c.set(x, y, yel[5] if x == 6 else (straw[5] if x == 7 else (yel[3] if x == 8 else straw[2])))
                continue
            if y == 6 and x in (7, 8):
                # Twisted front rope knot tail
                c.set(x, y, yel[4] if x == 7 else straw[2])
                continue

            # Subtle horizontal waist binding cord around widest belly at y=20
            if y == 20 and x not in (x0, x1):
                if x % 2 == 0:
                    c.set(x, y, straw[5] if u < 0.45 else straw[3])
                else:
                    c.set(x, y, yel[2] if u < 0.55 else straw[1])
                continue

            # Shaggy vertical sheaf texture: alternating stalk ridges & crevices
            sheaf_mod = (x + (y // 2)) % 3
            jagged_notch = (x % 2 == 1) if (y in (8, 18, 27)) else (x % 2 == 0)

            if y in tier_under_rows:
                # 1px scalloped overhang shadow from the tier above!
                if jagged_notch:
                    # Overhanging bright straw tip from upper tier dipping into this row!
                    col = yel[5] if u < 0.35 else (yel[4] if u < 0.62 else straw[3])
                else:
                    # Deep tucked shadow notch between hanging straw tufts
                    col = straw[2] if u < 0.35 else (straw[1] if u < 0.68 else straw[0])
                c.set(x, y, col)
                continue

            if y in tier_fringe_rows and y == 27:
                # Bottom-most shaggy drip skirt overhanging the dark wooden base
                c.set(x, y, straw[3] if (jagged_notch and u < 0.5) else (straw[1] if jagged_notch else straw[0]))
                continue

            # Standard conical golden-ochre straw shading (top-left bright sun -> bottom-right warm ochre shadow)
            sun_height_bonus = 0.10 if y < 14 else (0.0 if y < 22 else -0.08)
            lit = (1.0 - u) + sun_height_bonus + (0.08 if sheaf_mod == 0 else (-0.08 if sheaf_mod == 2 else 0.0))

            if lit > 0.86:
                col = cream[6] if y < 12 else yel[5]
            elif lit > 0.66:
                col = yel[5] if (x + y) % 2 == 0 else straw[5]
            elif lit > 0.46:
                col = yel[4] if sheaf_mod != 1 else straw[4]
            elif lit > 0.28:
                col = yel[3] if sheaf_mod == 0 else straw[3]
            elif lit > 0.14:
                col = cedar[3] if (y % 3 == 0) else straw[2]
            else:
                col = straw[1]
            c.set(x, y, col)

    return c.save("se-ogv2-haystack.png")


def main() -> None:
    outputs = [
        gen_bench_red(),
        gen_bench_parasol(),
        gen_notice_board(),
        gen_sake_barrels(),
        gen_rice_bales(),
        gen_haystack(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)} ({Image.open(p).size})")


if __name__ == "__main__":
    main()
