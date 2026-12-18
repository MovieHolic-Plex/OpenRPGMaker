#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 2 Batch 6 (b06_subway_transit).

Generates 6 Gold-standard 3/4 top-down RPG Tokyo subway entrances & station marker pillars:
  1. mc-ogv2-prop-subway-a.png      (48x48, 3x3) - Tokyo Metro entrance canopy (blue-line accent)
  2. mc-ogv2-prop-subway-b.png      (48x48, 3x3) - Subway entrance variant B (warm brick/granite & emerald-green line)
  3. mc-ogv2-prop-subway-c.png      (48x48, 3x3) - Modern cantilevered glass/dark-steel entrance C (orange/amber line)
  4. mc-ogv2-prop-subway-sign-a.png (16x32, 1x2) - Subway exit totem sign pillar (blue line)
  5. mc-ogv2-prop-subway-sign-b.png (16x32, 1x2) - Subway exit totem sign pillar (emerald-green line)
  6. mc-ogv2-prop-subway-sign-c.png (16x32, 1x2) - Subway exit totem sign pillar (orange/amber line)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR: RGBA = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def paint_grounded_shadow_48(c: Canvas, x0: int = 3, x1: int = 46, y_side_top: int = 18) -> None:
    """Paint crisp 2-tone bottom-right grounded contact shadow for 48x48 subway entrances."""
    for y in range(44, 48):
        for x in range(x0, x1 + 1):
            if y == 47 and (x < x0 + 2 or x > x1 - 1):
                continue
            inner = (y <= 46 and x <= x1 - 1)
            c.shadow(x, y, inner=inner)
    for y in range(y_side_top, 46):
        c.shadow(45, y, inner=True)
        if y >= y_side_top + 3:
            c.shadow(46, y, inner=False)


def draw_metro_ring_5x5(
    c: Canvas,
    x0: int,
    y0: int,
    ring_lit: RGBA,
    ring_mid: RGBA,
    ring_shd: RGBA,
    core_col: RGBA,
    glyph_col: RGBA | None = None,
) -> None:
    """Draw a crisp 5x5 Tokyo Metro / Toei circular line ring emblem at (x0..x0+4, y0..y0+4)."""
    for dy in range(5):
        for dx in range(5):
            if dy in (0, 4) and dx in (0, 4):
                continue  # rounded corners keep background
            x, y = x0 + dx, y0 + dy
            is_ring = (dy in (0, 4)) or (dx in (0, 4))
            if is_ring:
                if dx + dy <= 3:
                    c.set(x, y, ring_lit)
                elif dx + dy >= 6:
                    c.set(x, y, ring_shd)
                else:
                    c.set(x, y, ring_mid)
            else:
                c.set(x, y, core_col)
    if glyph_col is not None:
        # Crisp 'M' / line mark hint inside the 3x3 white center
        c.set(x0 + 1, y0 + 2, glyph_col)
        c.set(x0 + 3, y0 + 2, glyph_col)
        c.set(x0 + 2, y0 + 1, core_col)


# =============================================================================
# 1. mc-ogv2-prop-subway-a.png (48x48, 3x3)
#    Iconic Tokyo Metro / Toei Subway Entrance Canopy (Blue-Line Accent)
# =============================================================================
def gen_subway_a() -> Path:
    c = Canvas(48, 48)
    steel, kuro = R["steel"], R["kuro"]
    conc, pave, asph = R["concrete"], R["pavement"], R["asphalt"]
    glass, tile = R["glass"], R["tile"]
    white, cw = R["white"], R["coolwhite"]
    blue, navy = R["blue"], R["navy"]
    yel, org, grn = R["yellow"], R["orange"], R["green"]

    # --- 1) Grounded bottom-right contact shadow ---
    paint_grounded_shadow_48(c, x0=3, x1=46, y_side_top=17)

    # --- 2) 3/4 Sloped Metal-and-Glass Canopy Roof (y=2..15, ~32% top face depth) ---
    # Stepped trapezoid/bevel from rear ridge (x=4..43, y=2) to front eave (x=2..45, y=15)
    c.hline(4, 43, 2, kuro[1])
    c.hline(5, 30, 2, steel[2])  # top-left lit rear outline
    c.hline(3, 44, 3, steel[5])
    c.hline(4, 24, 3, steel[6])  # bright sunlit rear aluminum ridge
    c.set(3, 3, steel[3])
    c.set(44, 3, steel[2])

    # Canopy side rafters & glazed 4-bay skylight deck (y=4..13)
    # Bay x-ranges: [5..12], [14..22], [24..32], [34..42]; mullions at 3..4, 13, 23, 33, 43..44
    for y in range(4, 14):
        x_left = 3 if y < 8 else 2
        x_right = 44 if y < 8 else 45
        for x in range(x_left, x_right + 1):
            if x == x_left:
                c.set(x, y, steel[2] if y < 10 else steel[1])
            elif x == x_right:
                c.set(x, y, kuro[1])
            elif x == x_left + 1:
                c.set(x, y, steel[6] if y < 10 else steel[5])
            elif x == x_right - 1:
                c.set(x, y, steel[3] if y < 9 else steel[2])
            elif x in (13, 23, 33):
                # Intermediate aluminum roof mullions
                c.set(x, y, steel[5] if y < 8 else steel[4])
            elif y == 4:
                c.set(x, y, glass[1] if x > 28 else tile[1])
            elif y == 13:
                c.set(x, y, glass[4] if x < 26 else glass[3])
            else:
                # Skylight tempered glass bay with crisp diagonal sky reflection ribbons
                # Normalize within bay to create authentic multi-pane glass reflections
                if x < 13:
                    bx = x - 5
                elif x < 23:
                    bx = x - 14
                elif x < 33:
                    bx = x - 24
                else:
                    bx = x - 34
                by = y - 5  # 0..7
                diag = bx + by
                if y == 8:
                    # Horizontal internal steel purlin seen faintly through glass
                    col = tile[3] if diag in (4, 5, 6) else tile[2]
                elif diag in (4, 5):
                    col = white[6] if (by < 4 and x < 34) else glass[6]
                elif diag in (3, 6):
                    col = glass[6] if by < 5 else glass[5]
                elif diag in (10, 11):
                    col = glass[5]
                elif by <= 1:
                    col = glass[2] if x > 26 else glass[3]
                elif by >= 6:
                    col = glass[4] if x < 30 else glass[3]
                else:
                    col = glass[3] if ((x + y) % 3 != 0) else tile[4]
                c.set(x, y, col)

    # Crisp metallic front drip-edge overhang (y=14..15, x=2..45)
    c.hline(2, 45, 14, steel[6])
    c.hline(28, 44, 14, steel[5])
    c.set(2, 14, steel[3])
    c.set(45, 14, kuro[2])
    c.hline(2, 45, 15, steel[3])
    c.hline(3, 22, 15, steel[4])
    c.set(2, 15, steel[2])
    c.set(45, 15, kuro[1])

    # --- 3) Brightly Lit Fascia Sign with Blue Circle Metro Emblem (y=16..22, x=2..45) ---
    c.rect(2, 16, 45, 22, kuro[1])
    c.hline(3, 44, 16, kuro[2])
    c.vline(2, 16, 22, steel[1])
    c.vline(45, 16, 22, kuro[0])

    # Backlit glowing signboard face (x=4..43, y=17..21)
    for y in range(17, 22):
        for x in range(4, 44):
            if y == 21:
                # Signature Tokyo Metro sky/cobalt blue line stripe along bottom of fascia
                c.set(x, y, blue[4] if x < 30 else blue[3])
            elif y == 17:
                c.set(x, y, cw[5] if x < 34 else cw[4])
            else:
                c.set(x, y, white[6] if x < 36 else white[5])

    # Iconic Blue Circle Metro Emblem on left (x=5..9, y=17..21)
    draw_metro_ring_5x5(c, 5, 17, blue[5], blue[4], blue[2], white[6], blue[3])

    # Crisp Japanese station pixel typography across center (x=12..34, y=18..20)
    # 4 legible dark-navy kanji-like character blocks (3x2 / 4x2 with breathing gaps)
    glyph_cols = [
        (12, 18, navy[1]), (13, 18, navy[2]), (14, 18, navy[1]),
        (12, 19, navy[2]), (13, 19, blue[2]), (14, 19, navy[1]),
        (17, 18, navy[1]), (18, 18, navy[1]), (19, 18, navy[2]),
        (17, 19, navy[2]), (19, 19, navy[1]),
        (22, 18, navy[1]), (23, 18, navy[2]), (24, 18, navy[1]),
        (22, 19, navy[1]), (23, 19, navy[1]), (24, 19, navy[2]),
        (27, 18, navy[2]), (28, 18, navy[1]), (29, 18, navy[1]),
        (27, 19, navy[1]), (29, 19, navy[2]),
        # English/sub-label micro-dots at y=20
        (13, 20, cw[2]), (15, 20, cw[2]), (18, 20, cw[2]), (20, 20, cw[2]),
        (23, 20, cw[2]), (25, 20, cw[2]), (28, 20, cw[2]),
    ]
    for gx, gy, gcol in glyph_cols:
        c.set(gx, gy, gcol)

    # Yellow Exit Number Badge [A1] on right of fascia (x=37..42, y=17..20)
    c.rect(37, 17, 42, 20, yel[4])
    c.hline(37, 41, 17, yel[5])
    c.set(38, 18, kuro[1]); c.set(38, 19, kuro[1])
    c.set(39, 18, kuro[2])
    c.set(41, 18, kuro[1]); c.set(41, 19, kuro[1])

    # Fascia underside shadow trim (y=22)
    c.hline(3, 44, 22, kuro[0])

    # --- 4) Tiled Granite Side Parapet Walls / Piers (x=3..9 & x=38..44, y=23..45) ---
    def draw_granite_pier(px0: int, px1: int, is_left: bool) -> None:
        for y in range(23, 46):
            course = (y - 23) // 4
            is_h_mortar = ((y - 23) % 4 == 3) and y < 43
            joint_x = px0 + (3 if (course % 2 == 0) else 5)
            for x in range(px0, px1 + 1):
                # Outer & inner vertical outlines
                if is_left and x == px0:
                    c.set(x, y, pave[1] if y < 36 else pave[0])
                    continue
                if (not is_left) and x == px1:
                    c.set(x, y, pave[0])
                    continue
                if is_left and x == px1:
                    c.set(x, y, pave[2] if y > 26 else pave[1])
                    continue
                if (not is_left) and x == px0:
                    c.set(x, y, pave[1])
                    continue

                # Base dark granite curb plinth (y=43..45)
                if y == 43:
                    c.set(x, y, pave[4] if is_left else pave[3])
                    continue
                if y == 44:
                    c.set(x, y, pave[2] if is_left else pave[1])
                    continue
                if y == 45:
                    c.set(x, y, pave[0])
                    continue

                # Under-fascia shadow at y=23
                if y == 23:
                    c.set(x, y, pave[1])
                    continue

                # Ashlar granite blocks with mortar courses & subtle stone speckle
                if is_h_mortar or x == joint_x:
                    c.set(x, y, pave[2] if is_left else pave[1])
                else:
                    top_edge = ((y - 23) % 4 == 0)
                    base_idx = 5 if is_left else 4
                    if top_edge and x != joint_x + 1:
                        idx = min(6, base_idx + 1)
                    elif (x + y * 3) % 5 == 0:
                        idx = base_idx - 1
                    else:
                        idx = base_idx
                    c.set(x, y, conc[idx])

    draw_granite_pier(3, 9, is_left=True)
    draw_granite_pier(38, 44, is_left=False)

    # Left Pier Detail: Wall-mounted Neighborhood / Route Map Plaque (x=4..8, y=28..35)
    c.rect(4, 28, 8, 35, steel[2])
    c.hline(4, 8, 28, blue[3])
    c.rect(5, 29, 7, 34, white[5])
    c.set(5, 30, blue[4]); c.set(6, 31, blue[4]); c.set(7, 32, blue[3])
    c.set(7, 30, org[4]);  c.set(6, 32, grn[4]);  c.set(5, 33, yel[4])

    # Right Pier Detail: Brushed Steel Braille / Station Code Plate (x=40..42, y=29..33)
    c.rect(40, 29, 42, 33, steel[4])
    c.hline(40, 42, 29, steel[6])
    c.set(41, 30, blue[3])
    c.set(41, 31, yel[4])
    c.hline(40, 42, 33, steel[1])

    # --- 5) Portal Throat, Inner Subway Wall Tiles & Glowing Ceiling Light (x=10..37, y=23..45) ---
    c.rect(10, 23, 37, 45, kuro[0])

    # Recessed Underground Ceiling Soffit & Bright Fluorescent Light Strip (y=23..26)
    c.rect(10, 23, 37, 26, navy[0])
    c.hline(14, 33, 24, glass[5])
    c.hline(16, 31, 24, white[6])  # bright linear ceiling light tube
    c.hline(15, 32, 25, tile[4])   # soft ceiling light wash
    c.hline(13, 34, 26, tile[2])

    # Inner Ceramic Subway Tiled Cheek Walls (x=10..11 left shaded, x=36..37 right lit by top-left!)
    # Wait: top-left sunlight hits the inner face of the RIGHT wall (x=36..37) near street level,
    # while inner ceiling light illuminates upper inner walls!
    for y in range(25, 44):
        # Left inner cheek wall (x=10..11) - in 3/4 shadow, subtle ceramic grid
        c.set(10, y, tile[1] if (y % 2 == 0) else tile[0])
        c.set(11, y, tile[2] if (y % 3 != 0 and y > 32) else tile[1])
        # Right inner cheek wall (x=36..37) - catches top-left daylight toward front
        lit_wall = 4 if y > 35 else (3 if y > 29 else 2)
        c.set(36, y, tile[lit_wall] if (y % 3 != 0) else tile[lit_wall - 1])
        c.set(37, y, tile[lit_wall - 1])

    # --- 6) Descending Tiled Concrete Stairs with Depth Gradient (x=12..35, y=27..42) ---
    # 8 crisp steps from deep underground (y=27..28) up to street threshold (y=41..42)
    # Note: in 3/4 street entrance view, steps closer to y=42 are near street level (brightest),
    # and steps receding toward y=27 descend deeper underground into shadow!
    steps_a = [
        # (y_tread, y_riser, tread_col_l, tread_col_r, riser_col)
        (27, 28, kuro[1],   kuro[1],   kuro[0]),
        (29, 30, asph[1],   asph[1],   kuro[0]),
        (31, 32, asph[2],   asph[1],   asph[0]),
        (33, 34, pave[2],   pave[1],   pave[0]),
        (35, 36, pave[3],   pave[2],   pave[0]),
        (37, 38, pave[4],   pave[3],   pave[1]),
        (39, 40, conc[4],   pave[4],   pave[1]),
        (41, 42, conc[5],   conc[4],   pave[2]),
    ]
    for yt, yr, col_l, col_r, col_riser in steps_a:
        for x in range(12, 36):
            # Subtle concrete tile joint every 6px
            is_joint = (x in (17, 29))
            tcol = col_l if x < 24 else col_r
            if is_joint and yt >= 35:
                c.set(x, yt, col_r)
            else:
                c.set(x, yt, tcol)
            c.set(x, yr, col_riser)
        # Subtle safety nosing glint on upper steps (y >= 35)
        if yt >= 37:
            for nx in range(13, 35, 2):
                if nx not in (23, 24):
                    c.set(nx, yt, conc[6] if yt == 41 else conc[5])

    # --- 7) Stainless Steel Handrails: Left, Right & Central Divider (y=27..43) ---
    # Side wall stainless handrails descending diagonally/vertically along x=11..12 and x=35..36
    for y in range(28, 43):
        c.set(12, y, steel[5] if y > 33 else steel[3])
        c.set(35, y, steel[6] if y > 33 else steel[4])
    # Central twin-bar stainless steel divider handrail (x=23..24, y=28..43)
    for y in range(28, 44):
        if y == 28:
            c.set(23, y, steel[4]); c.set(24, y, steel[3])
        elif y in (31, 36, 41):
            # Stanchion post & bright top rail
            c.set(23, y, white[6] if y >= 36 else steel[6])
            c.set(24, y, steel[3])
        else:
            c.set(23, y, steel[6] if y >= 34 else steel[4])
            c.set(24, y, steel[2] if y < 34 else steel[3])
    # Front handrail curved newel caps at street threshold (y=42..43)
    c.set(12, 42, white[6]); c.set(12, 43, steel[3])
    c.set(23, 42, white[6]); c.set(24, 42, steel[5]); c.set(23, 43, steel[2]); c.set(24, 43, kuro[2])
    c.set(35, 42, white[6]); c.set(35, 43, steel[3])

    # --- 8) Yellow Tactile Safety Strip (Tenji Block) & Granite Threshold (y=43..45) ---
    for x in range(10, 38):
        if x in (12, 23, 24, 35):
            # Around handrail bases
            c.set(x, 43, yel[3])
        else:
            # Bright blister-dot tactile paving strip
            c.set(x, 43, yel[5] if (x % 2 == 0) else yel[4])
        c.set(x, 44, yel[3] if (x % 2 == 1) else org[3])
        # Street-level granite curb lip at y=45
        c.set(x, 45, pave[2] if (x % 4 != 0) else pave[1])

    return c.save("mc-ogv2-prop-subway-a.png")


# =============================================================================
# 2. mc-ogv2-prop-subway-b.png (48x48, 3x3)
#    Tokyo Subway Entrance Variant B (Warm Brick/Granite & Emerald-Green Line)
# =============================================================================
def gen_subway_b() -> Path:
    c = Canvas(48, 48)
    brick, aka = R["brick"], R["aka"]
    cream, kinari, stone = R["cream"], R["kinari"], R["stone"]
    teal, midori, grn = R["teal"], R["midori"], R["green"]
    kuro, cha, steel = R["kuro"], R["cha"], R["steel"]
    white, yel, org, wood = R["white"], R["yellow"], R["orange"], R["wood"]

    # --- 1) Grounded bottom-right contact shadow ---
    paint_grounded_shadow_48(c, x0=3, x1=46, y_side_top=18)

    # --- 2) Clean Arched Barrel-Vaulted Verdigris/Bronze Canopy Roof (y=2..16) ---
    # Graceful barrel-vault top silhouette (31% height = 14px top canopy)
    arch_bounds = {
        2: (9, 38),
        3: (6, 41),
        4: (4, 43),
        5: (3, 44),
    }
    for y in range(2, 15):
        xl, xr = arch_bounds.get(y, (3, 44))
        for x in range(xl, xr + 1):
            # Material-tinted bronze/patina outlines
            if y == 2 or x == xl:
                c.set(x, y, midori[1] if x < 28 else midori[0])
                continue
            if x == xr:
                c.set(x, y, midori[0])
                continue
            if y == 3 and x in (xl + 1, xr - 1):
                c.set(x, y, midori[2] if x < 24 else midori[1])
                continue

            # Standing-seam bronze-patina ribs every 7px
            is_rib = (x in (10, 17, 24, 31, 38))
            # Barrel-vault vertical + top-left sunlit curvature shading
            # Peak specular highlight runs across y=5..7 on left-center!
            if is_rib:
                if 5 <= y <= 7 and x < 32:
                    c.set(x, y, midori[6])
                elif y < 11:
                    c.set(x, y, midori[2])
                else:
                    c.set(x, y, midori[1])
            else:
                if y in (3, 4):
                    col = midori[4] if x < 28 else midori[3]
                elif y in (5, 6):
                    if x < 22:
                        col = midori[7] if ((x + y) % 3 != 0) else teal[5]
                    elif x < 34:
                        col = midori[6]
                    else:
                        col = midori[5]
                elif y in (7, 8):
                    col = teal[4] if x < 26 else midori[4]
                elif y in (9, 10):
                    col = midori[4] if x < 24 else midori[3]
                elif y in (11, 12):
                    col = midori[3] if x < 22 else midori[2]
                else:
                    col = midori[2] if x < 24 else midori[1]
                c.set(x, y, col)

    # Dressed Cream-Granite Architectural Cornice Brow (y=15..16, x=2..45)
    c.hline(2, 45, 15, cream[5])
    c.hline(3, 26, 15, cream[6])
    c.set(2, 15, stone[3]); c.set(45, 15, stone[1])
    c.hline(2, 45, 16, stone[3])
    c.hline(3, 22, 16, cream[3])
    c.set(2, 16, stone[2]); c.set(45, 16, stone[0])

    # --- 3) Emerald-Green Line Metro Fascia Sign (y=17..22, x=3..44) ---
    c.rect(3, 17, 44, 22, cha[1])
    c.vline(3, 17, 22, cha[2])
    c.vline(44, 17, 22, cha[0])

    # Backlit warm-white fascia signboard (x=5..42, y=17..21)
    for y in range(17, 22):
        for x in range(5, 43):
            if y == 17:
                # Top emerald accent pin-stripe
                c.set(x, y, grn[4] if x < 30 else grn[3])
            elif y == 21:
                # Bold emerald-green line band along bottom
                c.set(x, y, grn[3] if x < 30 else grn[2])
            else:
                c.set(x, y, white[6] if x < 34 else cream[6])

    # Green Metro Circle Emblem on left (x=6..10, y=17..21)
    draw_metro_ring_5x5(c, 6, 17, grn[5], grn[3], grn[1], white[6], grn[3])

    # Crisp dark-bronze station name glyphs (x=13..33, y=18..19)
    for gx, gy, gcol in [
        (13, 18, cha[1]), (14, 18, cha[2]), (15, 18, cha[1]),
        (13, 19, cha[2]), (14, 19, grn[2]), (15, 19, cha[1]),
        (18, 18, cha[1]), (19, 18, cha[1]), (20, 18, cha[2]),
        (18, 19, cha[1]), (20, 19, cha[2]),
        (23, 18, cha[2]), (24, 18, cha[1]), (25, 18, cha[1]),
        (23, 19, cha[1]), (24, 19, cha[2]), (25, 19, cha[1]),
        (28, 18, cha[1]), (29, 18, cha[2]), (30, 18, cha[1]),
        (28, 19, cha[2]), (30, 19, cha[1]),
        (14, 20, stone[3]), (19, 20, stone[3]), (24, 20, stone[3]), (29, 20, stone[3]),
    ]:
        c.set(gx, gy, gcol)

    # Emerald & Gold Exit Badge on right (x=36..41, y=18..20)
    c.rect(36, 18, 41, 20, grn[3])
    c.hline(36, 40, 18, grn[4])
    c.set(37, 19, white[6]); c.set(38, 19, yel[5]); c.set(40, 19, white[6])
    c.hline(4, 43, 22, cha[0])

    # --- 4) Warm Brick & Dressed Cream-Granite Side Piers (x=3..10 & x=37..44, y=23..45) ---
    def draw_brick_granite_pier(px0: int, px1: int, is_left: bool) -> None:
        for y in range(23, 46):
            # Granite base plinth (y=42..45) & top granite capital band (y=23..24)
            for x in range(px0, px1 + 1):
                if is_left and x == px0:
                    c.set(x, y, brick[1] if 25 <= y <= 41 else stone[1])
                    continue
                if (not is_left) and x == px1:
                    c.set(x, y, brick[0] if 25 <= y <= 41 else stone[0])
                    continue
                if (is_left and x == px1) or ((not is_left) and x == px0):
                    c.set(x, y, stone[2] if y > 26 else stone[1])
                    continue

                if y == 23:
                    c.set(x, y, stone[1])
                    continue
                if y == 24:
                    c.set(x, y, cream[4] if is_left else cream[3])
                    continue
                if y == 42:
                    c.set(x, y, cream[5] if is_left else cream[4])
                    continue
                if y in (43, 44):
                    c.set(x, y, stone[4 if (y == 43 and is_left) else 3] if y == 43 else stone[2])
                    continue
                if y == 45:
                    c.set(x, y, stone[0])
                    continue

                # Dressed cream-granite corner quoins alternating every 4px on outer side!
                course = (y - 25) // 3
                outer_quoin = (is_left and x <= px0 + 2) or ((not is_left) and x >= px1 - 2)
                if outer_quoin and (course % 2 == 0):
                    if (y - 25) % 3 == 2:
                        c.set(x, y, stone[3])
                    else:
                        c.set(x, y, cream[5] if is_left else cream[4])
                    continue

                # Warm Tokyo station running-bond brickwork (3px courses: 2px brick + 1px mortar)
                in_course_y = (y - 25) % 3
                joint_x = px0 + (3 if (course % 2 == 0) else 5)
                if in_course_y == 2 or x == joint_x:
                    # Pale warm mortar seam
                    c.set(x, y, kinari[2] if is_left else stone[2])
                else:
                    # Warm terracotta/crimson brick variation
                    b_var = (x + course * 2) % 3
                    if is_left:
                        col = aka[6] if (in_course_y == 0 and b_var == 0) else (brick[5] if b_var != 2 else brick[4])
                    else:
                        col = brick[5] if (in_course_y == 0 and b_var == 0) else (brick[4] if b_var != 2 else brick[3])
                    c.set(x, y, col)

    draw_brick_granite_pier(3, 10, is_left=True)
    draw_brick_granite_pier(37, 44, is_left=False)

    # Brass-framed neighborhood station map on left brick pier (x=5..8, y=28..35)
    c.rect(5, 28, 8, 35, cha[4])
    c.hline(5, 8, 28, yel[3])
    c.rect(6, 29, 7, 34, cream[6])
    c.set(6, 30, grn[4]); c.set(7, 31, grn[3]); c.set(6, 32, org[4]); c.set(7, 33, grn[4])

    # Vintage lantern / emerald station plaque on right pier (x=39..42, y=29..33)
    c.rect(39, 29, 42, 33, cha[2])
    c.rect(40, 30, 41, 32, grn[4])
    c.set(40, 30, white[6])

    # --- 5) Recessed Stair Descent & Glowing Warm Underground Ceiling Light (x=11..36, y=23..45) ---
    c.rect(11, 23, 36, 45, wood[0])

    # Warm arched soffit & glowing golden underground ceiling lamp (y=23..27)
    c.rect(11, 23, 36, 27, cha[0])
    # Arched brick spandrel corners at (11..13, 23..25) and (34..36, 23..25)
    c.set(11, 23, brick[1]); c.set(12, 23, brick[2]); c.set(11, 24, brick[2])
    c.set(36, 23, brick[1]); c.set(35, 23, brick[1]); c.set(36, 24, brick[1])

    # Warm glowing ceiling light fixture (x=18..29, y=24..25) + warm halo on ceiling
    c.hline(16, 31, 24, org[3])
    c.hline(18, 29, 24, yel[5])
    c.hline(20, 27, 24, white[6])
    c.hline(17, 30, 25, yel[4])
    c.hline(15, 32, 26, org[2])
    c.hline(14, 33, 27, cha[2])

    # Inner Cream Ceramic Tiled Stairwell Walls (x=11..12 left, x=35..36 right)
    for y in range(25, 44):
        # Left inner cheek wall bathed in warm lamp glow near top, shaded lower
        c.set(11, y, cream[2] if (y < 31 and y % 2 == 0) else stone[1])
        c.set(12, y, cream[3] if y < 30 else (cream[2] if y > 36 else stone[2]))
        # Right inner cheek wall catches top-left daylight + warm ceiling glow
        r_idx = 5 if y > 36 else (4 if y > 30 else 3)
        c.set(35, y, cream[r_idx] if (y % 3 != 0) else stone[r_idx - 1])
        c.set(36, y, stone[r_idx - 1])

    # --- 6) Descending Warm Stone / Terrazzo Stair Treads (x=13..34, y=28..42) ---
    steps_b = [
        (28, 29, cha[1],   wood[1],  wood[0]),
        (30, 31, cha[2],   cha[1],   wood[0]),
        (32, 33, stone[2], stone[1], stone[0]),
        (34, 35, stone[3], stone[2], stone[0]),
        (36, 37, stone[4], stone[3], stone[1]),
        (38, 39, cream[4], stone[4], stone[1]),
        (40, 41, cream[5], cream[4], stone[2]),
        (42, 42, cream[6], cream[5], cream[5]),  # top street landing lip
    ]
    for yt, yr, col_l, col_r, col_riser in steps_b:
        for x in range(13, 35):
            is_joint = (x in (18, 24, 29))
            tcol = col_l if x < 24 else col_r
            if yt == 42:
                c.set(x, yt, col_r if is_joint else tcol)
            else:
                c.set(x, yt, col_r if (is_joint and yt >= 36) else tcol)
                c.set(x, yr, col_riser)

    # Warm Brushed Brass / Bronze Side Handrails (x=13 and x=34, y=28..43)
    for y in range(28, 43):
        c.set(13, y, yel[4] if y > 34 else yel[2])
        c.set(34, y, yel[5] if y > 33 else yel[3])
    c.set(13, 42, white[6]); c.set(13, 43, cha[3])
    c.set(34, 42, white[6]); c.set(34, 43, cha[3])

    # Yellow Tactile Safety Strip & Warm Granite Threshold (y=43..45, x=11..36)
    for x in range(11, 37):
        if x not in (13, 34):
            c.set(x, 43, yel[5] if (x % 2 == 0) else yel[4])
        c.set(x, 44, yel[3] if (x % 2 == 1) else org[3])
        c.set(x, 45, stone[2] if (x % 4 != 0) else stone[1])

    return c.save("mc-ogv2-prop-subway-b.png")


# =============================================================================
# 3. mc-ogv2-prop-subway-c.png (48x48, 3x3)
#    Modern Glass-and-Dark-Steel Subway Entrance C (Orange/Amber Line Accent)
# =============================================================================
def gen_subway_c() -> Path:
    c = Canvas(48, 48)
    kuro, ibushi, steel = R["kuro"], R["ibushi"], R["steel"]
    glass, tile = R["glass"], R["tile"]
    pave, asph, conc = R["pavement"], R["asphalt"], R["concrete"]
    org, yel = R["orange"], R["yellow"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]

    # --- 1) Grounded bottom-right contact shadow ---
    paint_grounded_shadow_48(c, x0=3, x1=46, y_side_top=17)

    # --- 2) Sleek Cantilevered Glass & Dark-Steel Canopy (y=3..16, x=2..45) ---
    # Contemporary flat/cantilevered structural steel frame with 3 wide skylight panes
    # Rear cantilevered steel girder (y=3..4, x=3..44)
    c.hline(3, 44, 3, kuro[1])
    c.hline(4, 28, 3, kuro[2])
    c.hline(2, 45, 4, kuro[4])
    c.hline(3, 24, 4, kuro[5])
    c.set(2, 4, kuro[2]); c.set(45, 4, kuro[1])

    # 3 wide structural laminated glass panels: [5..16], [18..29], [31..42], y=5..14
    # Framed by sleek dark-slate I-beams at x=2..4, 17, 30, 43..45
    for y in range(5, 15):
        for x in range(2, 46):
            if x == 2:
                c.set(x, y, kuro[2] if y < 11 else kuro[1])
            elif x == 45:
                c.set(x, y, kuro[0])
            elif x in (3, 4):
                c.set(x, y, kuro[5] if (x == 3 and y < 11) else kuro[3])
            elif x in (43, 44):
                c.set(x, y, kuro[2] if x == 43 else kuro[1])
            elif x in (17, 30):
                # Cantilevered dark-steel structural ribs with chrome cap glint
                c.set(x, y, steel[5] if y in (5, 14) else kuro[2])
            else:
                # Translucent laminated sky-glass panel!
                if x < 17:
                    px = x - 5
                elif x < 30:
                    px = x - 18
                else:
                    px = x - 31
                py = y - 5  # 0..9 (12x10 glass pane)

                # Chrome spider-clamp fittings at pane corners
                if py in (1, 8) and px in (1, 10):
                    c.set(x, y, steel[6] if (px == 1 and py == 1) else steel[4])
                    continue

                # Crisp translucent sky highlights + subtle cantilevered beam shadow
                diag = px + py
                if py == 0:
                    col = glass[2]
                elif py == 9:
                    col = glass[5] if x < 32 else glass[4]
                elif diag in (5, 6, 7):
                    col = white[6] if (diag == 6 and py < 6) else glass[6]
                elif diag in (4, 8):
                    col = glass[5]
                elif diag in (13, 14):
                    col = cw[4] if diag == 13 else glass[5]
                elif py <= 2:
                    col = glass[3] if x < 28 else glass[2]
                else:
                    col = glass[4] if ((px + py) % 3 == 0) else tile[4]
                c.set(x, y, col)

    # Razor-crisp dark-steel front cantilevered fascia beam (y=15..16, x=2..45)
    c.hline(2, 45, 15, steel[6])   # thin brushed-chrome top edge
    c.hline(30, 44, 15, steel[4])
    c.set(2, 15, steel[3]); c.set(45, 15, kuro[1])
    c.hline(2, 45, 16, kuro[2])
    c.set(2, 16, kuro[1]); c.set(45, 16, kuro[0])

    # --- 3) Bright Orange / Amber Metro Fascia Sign (y=17..22, x=2..45) ---
    c.rect(2, 17, 45, 22, kuro[1])
    c.vline(2, 17, 22, kuro[2])
    c.vline(45, 17, 22, kuro[0])

    # Glowing amber-and-white contemporary fascia (x=4..43, y=17..21)
    for y in range(17, 22):
        for x in range(4, 44):
            if y == 17:
                # Vivid orange/amber line bar across top
                c.set(x, y, org[4] if x < 30 else org[3])
            elif y == 21:
                # Warm amber bottom accent bar
                c.set(x, y, yel[4] if x < 26 else org[3])
            else:
                c.set(x, y, white[6] if x < 34 else cream[6])

    # Orange/Amber Metro Circle Emblem on left (x=5..9, y=17..21)
    draw_metro_ring_5x5(c, 5, 17, org[5], org[3], org[1], white[6], org[3])

    # Sleek dark-slate station name typography (x=12..34, y=18..19)
    for gx, gy, gcol in [
        (12, 18, kuro[1]), (13, 18, kuro[2]), (14, 18, kuro[1]),
        (12, 19, kuro[2]), (13, 19, org[2]),  (14, 19, kuro[1]),
        (17, 18, kuro[1]), (18, 18, kuro[1]), (19, 18, kuro[2]),
        (17, 19, kuro[2]), (18, 19, kuro[1]), (19, 19, kuro[1]),
        (22, 18, kuro[1]), (23, 18, kuro[2]), (24, 18, kuro[1]),
        (22, 19, kuro[1]), (24, 19, kuro[2]),
        (27, 18, kuro[2]), (28, 18, kuro[1]), (29, 18, kuro[1]),
        (27, 19, kuro[1]), (28, 19, kuro[2]), (29, 19, kuro[1]),
        (32, 18, kuro[1]), (33, 18, kuro[2]),
        (32, 19, kuro[2]), (33, 19, kuro[1]),
        (13, 20, ibushi[4]), (18, 20, ibushi[4]), (23, 20, ibushi[4]), (28, 20, ibushi[4]),
    ]:
        c.set(gx, gy, gcol)

    # Glowing Amber Exit Box [B2] on right (x=37..42, y=18..20)
    c.rect(37, 18, 42, 20, org[3])
    c.hline(37, 41, 18, yel[4])
    c.set(38, 19, white[6]); c.set(40, 19, yel[5]); c.set(41, 19, white[6])
    c.hline(3, 44, 22, kuro[0])

    # --- 4) Granite Stair Surround + Modern Dark-Steel/Glass Side Screens (x=3..9 & x=38..44, y=23..45) ---
    def draw_modern_surround(px0: int, px1: int, is_left: bool) -> None:
        # Upper section (y=23..33): dark-steel mullions with tinted glass balustrade screen!
        for y in range(23, 34):
            for x in range(px0, px1 + 1):
                if (is_left and x == px0) or ((not is_left) and x == px1):
                    c.set(x, y, kuro[1] if is_left else kuro[0])
                elif x in (px0 + 1, px1 - 1) or y in (23, 33):
                    c.set(x, y, kuro[3] if (is_left and x == px0 + 1) else kuro[2])
                elif (is_left and x == px1) or ((not is_left) and x == px0):
                    c.set(x, y, kuro[1])
                else:
                    # Tinted architectural glass side panel with diagonal glint
                    if (x + y) in (32, 33) or (not is_left and (x + y) in (68, 69)):
                        c.set(x, y, glass[6] if is_left else glass[5])
                    elif y < 27:
                        c.set(x, y, glass[2])
                    else:
                        c.set(x, y, glass[4] if is_left else glass[3])

        # Brushed stainless steel handrail / parapet cap at y=34
        c.hline(px0, px1, 34, steel[6] if is_left else steel[5])
        c.set(px0, 34, steel[3]); c.set(px1, 34, kuro[2])

        # Lower section (y=35..45): Dressed polished granite courses (ibushi / pavement)
        for y in range(35, 46):
            course = (y - 35) // 3
            is_h_seam = ((y - 35) % 3 == 2) and y < 43
            joint_x = px0 + (3 if (course % 2 == 0) else 4)
            for x in range(px0, px1 + 1):
                if is_left and x == px0:
                    c.set(x, y, ibushi[1])
                elif (not is_left) and x == px1:
                    c.set(x, y, ibushi[0])
                elif (is_left and x == px1) or ((not is_left) and x == px0):
                    c.set(x, y, ibushi[1])
                elif y == 44:
                    c.set(x, y, kuro[2] if is_left else kuro[1])
                elif y == 45:
                    c.set(x, y, kuro[0])
                elif is_h_seam or x == joint_x:
                    c.set(x, y, ibushi[2] if is_left else ibushi[1])
                else:
                    top_lip = ((y - 35) % 3 == 0)
                    base = 5 if is_left else 4
                    c.set(x, y, ibushi[base + (1 if top_lip else 0)])

    draw_modern_surround(3, 9, is_left=True)
    draw_modern_surround(38, 44, is_left=False)

    # Illuminated Digital Info Strip inset on left front pier (x=5..7, y=36..41)
    c.rect(5, 36, 7, 41, kuro[1])
    c.set(6, 37, org[4])
    c.set(6, 38, cw[5])
    c.set(6, 39, cw[4])
    c.set(6, 40, yel[4])

    # --- 5) Modern Portal Throat, Twin LED Ceiling Strips & Crisp Descending Steps (x=10..37, y=23..45) ---
    c.rect(10, 23, 37, 45, glass[0])

    # Twin sleek linear LED ceiling light bars in dark-slate soffit (y=23..26)
    c.rect(10, 23, 37, 26, kuro[0])
    c.hline(13, 21, 24, white[6])
    c.hline(26, 34, 24, white[6])
    c.hline(12, 22, 25, glass[5])
    c.hline(25, 35, 25, glass[5])
    # Subtle warm amber reflection from fascia onto upper soffit
    c.hline(14, 33, 23, org[1])
    c.hline(12, 35, 26, tile[2])

    # Cool dark-slate & brushed-tile inner cheek walls (x=10..11 & x=36..37)
    for y in range(25, 44):
        c.set(10, y, kuro[1] if (y % 3 != 0) else kuro[0])
        c.set(11, y, tile[2] if y > 33 else tile[1])
        r_lvl = 5 if y > 36 else (4 if y > 30 else 3)
        c.set(36, y, ibushi[r_lvl] if (y % 3 != 0) else ibushi[r_lvl - 1])
        c.set(37, y, ibushi[r_lvl - 1])

    # Crisp Descending Polished Granite Steps with Chrome Anti-Slip Nosings (x=12..35, y=27..42)
    steps_c = [
        (27, 28, kuro[1],   kuro[1],   kuro[0]),
        (29, 30, kuro[2],   kuro[1],   kuro[0]),
        (31, 32, asph[2],   kuro[2],   kuro[0]),
        (33, 34, ibushi[2], ibushi[2], kuro[1]),
        (35, 36, ibushi[3], ibushi[2], kuro[1]),
        (37, 38, ibushi[4], ibushi[3], ibushi[1]),
        (39, 40, ibushi[5], ibushi[4], ibushi[1]),
        (41, 42, ibushi[6], ibushi[5], ibushi[2]),
    ]
    for yt, yr, col_l, col_r, col_riser in steps_c:
        for x in range(12, 36):
            is_joint = (x in (18, 29))
            tcol = col_l if x < 24 else col_r
            c.set(x, yt, col_r if (is_joint and yt >= 35) else tcol)
            c.set(x, yr, col_riser)
        # Amber/chrome step-edge nosing markers on front 3 steps
        if yt >= 37:
            c.set(14, yt, org[4] if yt == 41 else steel[6])
            c.set(33, yt, org[4] if yt == 41 else steel[6])

    # Sleek Chrome Twin Side Handrails + Slim Central Divider Rail (y=28..43)
    for y in range(28, 43):
        c.set(12, y, steel[5] if y > 32 else steel[3])
        c.set(35, y, steel[6] if y > 32 else steel[4])
        c.set(23, y, white[6] if (y >= 35 and y % 3 != 0) else steel[5])
        c.set(24, y, kuro[3] if y < 34 else steel[3])
    c.set(12, 42, white[6]); c.set(12, 43, kuro[3])
    c.set(23, 42, white[6]); c.set(23, 43, kuro[3]); c.set(24, 43, kuro[1])
    c.set(35, 42, white[6]); c.set(35, 43, kuro[3])

    # Bright Amber-Yellow Tactile Warning Strip & Polished Granite Threshold (y=43..45)
    for x in range(10, 38):
        if x not in (12, 23, 24, 35):
            c.set(x, 43, yel[5] if (x % 2 == 0) else org[4])
        else:
            c.set(x, 43, org[3])
        c.set(x, 44, org[3] if (x % 2 == 1) else yel[3])
        c.set(x, 45, ibushi[2] if (x % 4 != 0) else kuro[1])

    return c.save("mc-ogv2-prop-subway-c.png")


# =============================================================================
# 4. mc-ogv2-prop-subway-sign-a.png (16x32, 1x2)
#    Tall Tokyo Subway Exit Totem Sign Pillar (Blue Line)
# =============================================================================
def gen_sign_a() -> Path:
    c = Canvas(16, 32)
    steel, kuro = R["steel"], R["kuro"]
    conc, pave = R["concrete"], R["pavement"]
    white, cw = R["white"], R["coolwhite"]
    blue, navy = R["blue"], R["navy"]
    yel, org, grn, red = R["yellow"], R["orange"], R["green"], R["red"]

    # --- 1) Grounded bottom-right contact shadow (y=28..31, x=3..15) ---
    for y in range(29, 32):
        for x in range(3, 15):
            if y == 31 and (x < 5 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 13))
    c.shadow(14, 27, inner=False)
    c.shadow(14, 28, inner=True)

    # --- 2) 3/4 Top Metallic Cap Plane (y=2..4, x=3..12 -> visible top face!) ---
    c.hline(4, 11, 2, kuro[2])
    c.hline(4, 8, 2, steel[3])
    c.hline(3, 12, 3, steel[5])
    c.hline(4, 9, 3, steel[6])   # sunlit top-left brushed steel cap plane
    c.set(12, 3, steel[2])
    c.hline(2, 12, 4, steel[6])  # crisp front-top cap lip
    c.hline(9, 12, 4, steel[4])
    c.set(2, 4, steel[3]); c.set(13, 4, kuro[1])

    # --- 3) Glowing Top Square Light-Box with Blue Metro Ring Emblem (y=5..13, x=2..13) ---
    # Front lightbox frame x=2..12, 3/4 right housing depth x=13
    c.rect(2, 5, 12, 13, kuro[2])
    c.vline(2, 5, 13, steel[2])
    c.vline(12, 5, 13, kuro[1])
    c.vline(13, 5, 13, kuro[0])  # 3/4 right side face

    # Backlit white face (x=3..11, y=5..12)
    c.rect(3, 5, 11, 11, white[6])
    c.vline(11, 5, 11, cw[5])
    c.hline(3, 11, 5, cw[5])
    # Blue line bottom accent bar inside lightbox (y=12)
    c.hline(3, 11, 12, blue[4])
    c.hline(9, 11, 12, blue[3])

    # Iconic 5x5 Blue Metro Ring Emblem centered at (x=5..9, y=6..10)
    draw_metro_ring_5x5(c, 5, 6, blue[5], blue[4], blue[2], white[6], blue[3])

    # --- 4) Sleek Dark-Steel Column & Illuminated Exit Map Panel (y=14..25, x=3..12) ---
    c.rect(3, 14, 11, 25, kuro[2])
    c.vline(3, 14, 25, steel[3])   # top-left lit brushed steel edge channel
    c.vline(4, 23, 25, kuro[3])
    c.vline(11, 14, 25, kuro[1])
    c.vline(12, 14, 25, kuro[0])   # 3/4 right column thickness

    # Station Header & Exit Badge [A1] (y=14..16, x=4..10)
    c.rect(4, 14, 10, 16, navy[2])
    c.hline(4, 10, 14, navy[1])
    c.set(5, 15, white[6]); c.set(6, 15, cw[4]); c.set(7, 15, white[5])
    # Yellow [A1] exit square on right of strip
    c.rect(9, 15, 10, 16, yel[5])
    c.set(10, 16, yel[3])

    # Illuminated Street / Exit Route Map Panel (y=17..22, x=4..10)
    c.rect(4, 17, 10, 22, white[5])
    c.hline(4, 9, 17, cw[5])
    # Tiny crisp colorful Tokyo Metro diagram lines inside map
    c.set(5, 18, blue[4]); c.set(6, 19, blue[4]); c.set(7, 20, blue[3]); c.set(8, 21, blue[3])
    c.set(8, 18, org[4]);  c.set(7, 19, org[4]);  c.set(5, 21, grn[4]);  c.set(9, 20, grn[3])
    c.set(6, 19, red[4])   # crisp red "You Are Here" station hub dot!

    # Lower Dark-Steel Skirt with Directional Arrow & Seam (y=23..25, x=4..10)
    c.hline(4, 10, 23, kuro[1])
    c.set(6, 24, white[5]); c.set(7, 24, blue[4]); c.set(8, 24, cw[4])
    c.hline(4, 10, 25, kuro[1])

    # --- 5) Bolted Granite Pedestal Base (y=26..29, x=2..13) ---
    # 3/4 stepped granite top bevel (y=26)
    c.hline(2, 12, 26, conc[5])
    c.hline(3, 8, 26, conc[6])
    c.set(2, 26, pave[3]); c.set(13, 26, pave[1])
    # Granite front vertical face (y=27..28) + right 3/4 face (x=13)
    for y in (27, 28):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, pave[2])
            elif x == 13:
                c.set(x, y, pave[0])
            elif x == 12:
                c.set(x, y, pave[2])
            else:
                c.set(x, y, conc[4] if (x < 9 and y == 27) else pave[3])
    # Anchor bolt heads on base shoulders
    c.set(4, 26, steel[6]); c.set(4, 27, kuro[2])
    c.set(10, 26, steel[5]); c.set(10, 27, kuro[1])
    # Base bottom rim (y=29)
    c.hline(2, 13, 29, pave[1])
    c.set(13, 29, pave[0])

    return c.save("mc-ogv2-prop-subway-sign-a.png")


# =============================================================================
# 5. mc-ogv2-prop-subway-sign-b.png (16x32, 1x2)
#    Subway Exit Totem Sign Pillar (Emerald-Green Line Variant)
# =============================================================================
def gen_sign_b() -> Path:
    c = Canvas(16, 32)
    grn, teal, midori = R["green"], R["teal"], R["midori"]
    cream, stone, brick = R["cream"], R["stone"], R["brick"]
    cha, kuro, steel = R["cha"], R["kuro"], R["steel"]
    white, yel, org = R["white"], R["yellow"], R["orange"]

    # --- 1) Grounded bottom-right contact shadow ---
    for y in range(29, 32):
        for x in range(3, 15):
            if y == 31 and (x < 5 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 13))
    c.shadow(14, 27, inner=False)
    c.shadow(14, 28, inner=True)

    # --- 2) Arched Verdigris-Patina & Cream-Stone Top Cap (y=2..4, x=3..13) ---
    c.hline(4, 10, 2, midori[2])
    c.hline(5, 8, 2, midori[5])
    c.hline(3, 11, 3, midori[6])
    c.hline(8, 11, 3, midori[4])
    c.set(3, 3, midori[3]); c.set(12, 3, midori[1])
    c.hline(2, 12, 4, cream[6])   # warm stone cornice lip matching Entrance B
    c.hline(9, 12, 4, cream[4])
    c.set(2, 4, stone[3]); c.set(13, 4, stone[1])

    # --- 3) Glowing White Header Emblem Box (y=5..12, x=2..13) ---
    c.rect(2, 5, 12, 12, cha[2])
    c.vline(2, 5, 12, cha[3])
    c.vline(12, 5, 12, cha[1])
    c.vline(13, 5, 12, cha[0])   # 3/4 right side face

    # Glowing warm-white lightbox (x=3..11, y=5..11)
    c.rect(3, 5, 11, 10, white[6])
    c.vline(11, 5, 10, cream[6])
    c.hline(3, 11, 11, grn[4])   # bright emerald line stripe
    c.hline(9, 11, 11, grn[3])

    # Emerald-Green Metro Ring Emblem (x=5..9, y=5..9)
    draw_metro_ring_5x5(c, 5, 5, grn[5], grn[3], grn[1], white[6], grn[3])

    # --- 4) Station Name Strip & Bronze-Charcoal Directory Column (y=13..25, x=3..12) ---
    c.rect(3, 13, 11, 25, cha[2])
    c.vline(3, 13, 25, cha[4])   # sunlit warm bronze left trim
    c.vline(11, 13, 25, cha[1])
    c.vline(12, 13, 25, cha[0])  # 3/4 right column face

    # Prominent Glowing White & Emerald Station Name Strip (y=13..17, x=4..10)
    c.hline(4, 10, 13, grn[3])
    c.set(4, 13, grn[4]); c.set(5, 13, grn[4])
    c.rect(4, 14, 10, 16, white[6])
    c.vline(10, 14, 16, cream[5])
    # Station name dark glyphs + green badge
    c.set(5, 15, cha[1]); c.set(7, 15, cha[1]); c.set(9, 15, grn[3])
    c.hline(4, 10, 17, grn[2])

    # Vertical Neighborhood / Line Directory Panel (y=18..23, x=4..10)
    c.rect(4, 18, 10, 23, cream[5])
    c.hline(4, 9, 18, cream[6])
    # Vertical emerald route line with station stops & gold exit badge
    c.vline(5, 19, 22, grn[4])
    c.set(5, 20, white[6])
    c.set(7, 19, stone[2]); c.set(8, 19, stone[3]); c.set(9, 19, yel[4])
    c.set(7, 21, stone[2]); c.set(8, 21, org[4])
    c.set(7, 22, stone[3]); c.set(9, 22, teal[3])

    # Lower bronze molding (y=24..25)
    c.hline(4, 10, 24, cha[3])
    c.hline(4, 10, 25, cha[1])

    # --- 5) Warm Brick & Cream-Granite Pedestal Base (y=26..29, x=2..13) ---
    c.hline(2, 12, 26, cream[5])
    c.hline(3, 8, 26, cream[6])
    c.set(2, 26, stone[3]); c.set(13, 26, stone[1])
    # Warm brick-and-stone course (y=27..28)
    for x in range(2, 14):
        if x == 2:
            c.set(x, 27, brick[2]); c.set(x, 28, stone[2])
        elif x == 13:
            c.set(x, 27, brick[0]); c.set(x, 28, stone[0])
        elif x == 12:
            c.set(x, 27, brick[2]); c.set(x, 28, stone[2])
        else:
            c.set(x, 27, brick[5] if (x % 3 != 0) else stone[3])
            c.set(x, 28, stone[3] if x < 9 else stone[2])
    # Brass bolt accents
    c.set(4, 26, yel[4]); c.set(10, 26, yel[3])
    c.hline(2, 13, 29, stone[1])
    c.set(13, 29, stone[0])

    return c.save("mc-ogv2-prop-subway-sign-b.png")


# =============================================================================
# 6. mc-ogv2-prop-subway-sign-c.png (16x32, 1x2)
#    Subway Exit Totem Sign Pillar (Orange/Amber Line Variant)
# =============================================================================
def gen_sign_c() -> Path:
    c = Canvas(16, 32)
    kuro, ibushi, steel = R["kuro"], R["ibushi"], R["steel"]
    org, yel = R["orange"], R["yellow"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    blue, teal, glass = R["blue"], R["teal"], R["glass"]

    # --- 1) Grounded bottom-right contact shadow ---
    for y in range(29, 32):
        for x in range(3, 15):
            if y == 31 and (x < 5 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 13))
    c.shadow(14, 27, inner=False)
    c.shadow(14, 28, inner=True)

    # --- 2) Sleek Cantilevered Dark-Slate & Chrome 3/4 Top Cap (y=2..4, x=2..13) ---
    c.hline(3, 11, 2, kuro[2])
    c.hline(4, 8, 2, ibushi[4])
    c.hline(3, 12, 3, ibushi[5])
    c.hline(3, 8, 3, ibushi[6])
    c.set(12, 3, kuro[2])
    c.hline(2, 12, 4, steel[6])   # razor-crisp chrome brow
    c.hline(9, 12, 4, steel[4])
    c.set(2, 4, kuro[3]); c.set(13, 4, kuro[1])

    # --- 3) Warm Backlit Top Light-Box with Orange/Amber Emblem (y=5..13, x=2..13) ---
    c.rect(2, 5, 12, 13, kuro[1])
    c.vline(2, 5, 13, kuro[3])
    c.vline(12, 5, 13, kuro[1])
    c.vline(13, 5, 13, kuro[0])   # 3/4 right side face

    # Warm backlit amber-cream box (x=3..11, y=5..12)
    c.hline(3, 11, 5, org[4])     # glowing orange top bar
    c.set(10, 5, org[3]); c.set(11, 5, org[3])
    for y in range(6, 12):
        for x in range(3, 12):
            if x in (3, 11) or y == 11:
                c.set(x, y, yel[5] if x < 9 else cream[5])  # warm backlit rim glow
            else:
                c.set(x, y, white[6] if x < 10 else cream[6])
    c.hline(3, 11, 12, org[3])    # bottom orange accent bar
    c.hline(3, 7, 12, org[4])

    # Crisp Orange/Amber Metro Ring Emblem (x=5..9, y=6..10)
    draw_metro_ring_5x5(c, 5, 6, org[5], org[3], org[1], white[6], org[3])

    # --- 4) Sleek Dark-Slate Column with Digital Exit Badge & Map (y=14..25, x=3..12) ---
    c.rect(3, 14, 11, 25, kuro[2])
    c.vline(3, 14, 25, steel[5])   # sleek brushed chrome left reveal
    c.vline(4, 14, 25, kuro[3])
    c.vline(11, 14, 25, kuro[1])
    c.vline(12, 14, 25, kuro[0])   # 3/4 right slate depth

    # High-contrast Dark Digital Exit Header [B3 ->] (y=14..17, x=5..10)
    c.rect(5, 14, 10, 17, kuro[0])
    c.set(5, 15, yel[5]); c.set(6, 15, org[4]); c.set(5, 16, org[4])  # glowing exit glyph
    c.set(8, 15, white[6]); c.set(9, 15, cw[5]); c.set(9, 16, white[5])

    # Glass-covered Subway Transfer Mini-Map (y=18..22, x=5..10)
    c.rect(5, 18, 10, 22, cw[5])
    c.vline(10, 18, 22, cw[3])
    # Amber main line + blue/teal cross lines + diagonal glass glint
    c.hline(5, 10, 20, org[4])
    c.set(7, 20, white[6])  # transfer ring
    c.set(6, 18, blue[4]); c.set(7, 19, blue[3]); c.set(8, 21, teal[3]); c.set(9, 22, teal[3])
    c.set(5, 19, white[6])

    # Sleek Dark-Slate Lower Louvered Skirt (y=23..25, x=4..10)
    c.hline(4, 10, 23, ibushi[3])
    c.hline(4, 10, 24, kuro[1])
    c.set(5, 24, org[4]); c.set(6, 24, yel[4])  # subtle illuminated amber foot-marker LED!
    c.hline(4, 10, 25, kuro[2])

    # --- 5) Polished Dark-Granite Bolted Base (y=26..29, x=2..13) ---
    c.hline(2, 12, 26, ibushi[5])
    c.hline(3, 8, 26, ibushi[6])
    c.set(2, 26, ibushi[3]); c.set(13, 26, kuro[1])
    for y in (27, 28):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, ibushi[2])
            elif x == 13:
                c.set(x, y, kuro[0])
            elif x == 12:
                c.set(x, y, kuro[2])
            else:
                c.set(x, y, ibushi[3] if (x < 9 and y == 27) else kuro[2])
    # Chrome anchor bolts
    c.set(4, 26, white[6]); c.set(4, 27, steel[4])
    c.set(10, 26, steel[6]); c.set(10, 27, steel[3])
    c.hline(2, 13, 29, kuro[1])
    c.set(13, 29, kuro[0])

    return c.save("mc-ogv2-prop-subway-sign-c.png")


def main() -> None:
    outputs = [
        gen_subway_a(),
        gen_subway_b(),
        gen_subway_c(),
        gen_sign_a(),
        gen_sign_b(),
        gen_sign_c(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
