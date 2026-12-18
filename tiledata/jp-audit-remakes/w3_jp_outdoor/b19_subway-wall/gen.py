#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor / b19_subway-wall.

Generates 6 Gold-standard 3/4 top-down RPG assets for `jp-city`:
  1. jp-ogv2-subway-wall-se.png (16x16, 1x1) - Subway concourse SE corner wall cap
  2. jp-ogv2-subway-wall-sw.png (16x16, 1x1) - Subway concourse SW corner wall cap
  3. jp-ogv2-subway-wall-w.png  (16x16, 1x1) - Subway concourse W perimeter wall cap (seamless Y)
  4. jp-ogv2-subway-wall.png    (16x32, 1x2) - Subway glazed ceramic tiled wall panel (seamless X)
  5. jp-ogv2-torii.png          (64x48, 4x3) - Vermilion Shinto shrine Myojin torii gate
  6. jp-ogv2-tsutsuji-3.png     (48x32, 3x2) - Lush 3-tile flowering azalea (tsutsuji) park hedge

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


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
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
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# Shared Architectural Cutaway Concrete Texture for Subway Perimeter Caps
# =============================================================================
def paint_cutaway_slab(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Render reinforced underground concrete cutaway ceiling/wall mass (8x8 module).

    Eliminates flat dead-black voids while reading cleanly as dark underground
    structural slab cutaway adjacent to `jp-subway-ceiling`. Seamless on 8px grid.
    """
    kuro, asp, stl = R["kuro"], R["asphalt"], R["steel"]
    for y in range(y0, y1 + 1):
        ym = y % 8
        for x in range(x0, x1 + 1):
            xm = x % 8
            if ym == 0:
                # Recessed horizontal concrete formwork joint
                col = kuro[1] if xm != 4 else kuro[0]
            elif xm == 3:
                # Subtle vertical concrete slab expansion seam
                col = kuro[1] if ym in (4, 7) else asp[1]
            elif ym == 1:
                # Top-lit subtle bevel below horizontal formwork seam
                col = kuro[4] if xm in (0, 1, 2, 5, 6) else asp[3]
            elif ym == 7:
                # Lower recessed soffit shadow above next seam
                col = asp[1] if xm != 7 else kuro[1]
            else:
                # Subtle precast concrete aggregate & form-tie dimples
                if (xm, ym) in ((1, 3), (5, 5)):
                    col = stl[2]  # form-tie bolt head glint
                elif (xm, ym) in ((2, 3), (6, 5)):
                    col = kuro[1]  # form-tie dimple shadow
                elif (x + y) % 3 == 0:
                    col = kuro[3]
                elif (x * 3 + y) % 5 == 0:
                    col = asp[3]
                else:
                    col = asp[2]
            c.set(x, y, col)


# =============================================================================
# 1. jp-ogv2-subway-wall-se.png (16x16, 1x1) - Subway SE Corner Wall Cap
# =============================================================================
def gen_subway_wall_se() -> Path:
    """South-East concourse corner cap (placed at right-bottom corner of room).

    Matches `before_strip_4x.png` footprint:
      - Top-left 5x5 (`x=0..4, y=0..4`) mitered ceramic/stainless wall-top corner cap
      - Stepped dark steel & concrete structural collar (`x=0..7, y=5..7` & `x=5..7, y=0..7`)
      - Reinforced underground concrete cutaway slab (`x=8..15` and `y=8..15`)
    """
    c = Canvas(16, 16)
    wh, cw, stl, kuro, tile, asp = (
        R["white"], R["coolwhite"], R["steel"], R["kuro"], R["tile"], R["asphalt"]
    )

    # 1. Base cutaway reinforced concrete slab across full 16x16
    paint_cutaway_slab(c, 0, 0, 15, 15)

    # 2. Stepped architectural structural collar around top-left 5x5 coping (`0..7 x 0..7`)
    for y in range(0, 8):
        for x in range(0, 8):
            if x <= 4 and y <= 4:
                continue
            if x == 5 and y <= 5 or (y == 5 and x <= 5):
                # Deep recessed steel shadow channel hugging coping cap
                c.set(x, y, kuro[0] if (x == 5 and y == 5) else stl[0])
            elif x == 6 and y <= 6 or (y == 6 and x <= 6):
                # Brushed dark steel collar flange with 45-deg corner miter
                if x == 6 and y == 6:
                    c.set(x, y, stl[4])  # corner gusset rivet highlight
                elif x == 6 and y < 6:
                    c.set(x, y, stl[3] if y % 4 != 0 else stl[2])
                else:
                    c.set(x, y, stl[3] if x % 4 != 0 else stl[2])
            else:
                # Outer concrete curb step (`x==7` or `y==7`)
                c.set(x, y, kuro[4] if (x < 4 or y < 4) else asp[3])

    # 3. Top-left 5x5 (`x=0..4, y=0..4`) Mitered Ceramic & Stainless Corner Coping Cap
    # Exact footprint match to `before_strip_4x.png`:
    #   - `(0, 0)` is the concourse inner corner outline pixel (`stl[0]`)
    #   - `y=0, x=1..4` flows openly UP into `subway-wall-e`
    #   - `x=0, y=1..4` flows openly LEFT into `subway-wall-s`
    cap_se_5x5 = [
        # y=0: x=0..4 (joins `subway-wall-e` above)
        [stl[0], tile[5], wh[6], wh[5], cw[3]],
        # y=1: x=0..4
        [tile[5], cw[4],  wh[6], wh[5], cw[3]],
        # y=2: x=0..4
        [wh[6],   wh[6],  cw[3], wh[5], cw[4]],
        # y=3: x=0..4
        [wh[5],   wh[5],  wh[5], cw[2], tile[5]],
        # y=4: x=0..4 (outer/bottom stainless-ceramic bevel lip)
        [cw[3],   cw[4],  cw[3], tile[5], stl[4]],
    ]
    for dy, row in enumerate(cap_se_5x5):
        for dx, col in enumerate(row):
            c.set(dx, dy, col)

    return c.save("jp-ogv2-subway-wall-se.png")


# =============================================================================
# 2. jp-ogv2-subway-wall-sw.png (16x16, 1x1) - Subway SW Corner Wall Cap
# =============================================================================
def gen_subway_wall_sw() -> Path:
    """South-West concourse corner cap (placed at left-bottom corner of room).

    Matches `before_strip_4x.png` footprint & joins seamlessly with `subway-wall-w` above:
      - Top-right 5x5 (`x=11..15, y=0..4`) mitered L-shaped ceramic/stainless corner cap
      - Stepped dark steel & concrete structural collar (`x=8..10, y=0..7` & `x=8..15, y=5..7`)
      - Reinforced underground concrete cutaway slab (`x=0..7` and `y=8..15`)
    """
    c = Canvas(16, 16)
    wh, cw, stl, kuro, tile, asp = (
        R["white"], R["coolwhite"], R["steel"], R["kuro"], R["tile"], R["asphalt"]
    )

    # 1. Base cutaway reinforced concrete slab (aligns seamlessly at y=0 with subway-wall-w y=15)
    paint_cutaway_slab(c, 0, 0, 15, 15)

    # 2. Stepped architectural structural collar (`x=8..15, y=0..7` outside top-right 5x5)
    for y in range(0, 8):
        for x in range(8, 16):
            if x >= 11 and y <= 4:
                continue
            if (x == 10 and y <= 5) or (y == 5 and x >= 10):
                # Recessed dark steel channel continuing x=10 from subway-wall-w above
                c.set(x, y, kuro[0] if (x == 10 and y == 5) else stl[0])
            elif (x == 9 and y <= 6) or (y == 6 and x >= 9):
                # Brushed steel structural flange continuing x=9 from subway-wall-w
                if x == 9 and y == 6:
                    c.set(x, y, stl[4])  # corner gusset rivet highlight
                elif x == 9 and y < 6:
                    c.set(x, y, stl[3] if y != 3 else stl[4])
                else:
                    c.set(x, y, stl[3] if x != 13 else stl[2])
            else:
                # Concrete collar step (`x==8` or `y==7`) continuing x=8 from subway-wall-w
                if x == 8 and y < 7:
                    c.set(x, y, kuro[4] if y in (1, 2, 5) else asp[3])
                else:
                    c.set(x, y, asp[3] if x < 14 else kuro[3])

    # 3. Top-right 5x5 (`x=11..15, y=0..4`) Mitered Ceramic & Stainless Corner Coping Cap
    # Exact footprint match to `before_strip_4x.png`:
    #   - `(15, 0)` is the concourse inner corner outline pixel (`stl[1]`)
    #   - `y=0, x=11..14` joins `subway-wall-w` above (`x=11..14`) seamlessly
    #   - `x=15, y=1..4` flows openly RIGHT into `subway-wall-s`
    cap_sw_5x5 = [
        # y=0: x=11..15 (joins `subway-wall-w` above)
        [cw[4],  wh[6],   wh[5], cw[3],   stl[1]],
        # y=1: x=11..15
        [cw[5],  wh[6],   wh[5], cw[4],   tile[5]],
        # y=2: x=11..15
        [cw[5],  wh[6],   cw[3], wh[6],   wh[6]],
        # y=3: x=11..15
        [cw[4],  cw[2],   wh[5], wh[5],   wh[5]],
        # y=4: x=11..15 (outer/bottom stainless-ceramic bevel lip)
        [stl[4], tile[5], cw[3], cw[4],   cw[3]],
    ]
    for dy, row in enumerate(cap_sw_5x5):
        for dx, col in enumerate(row):
            c.set(11 + dx, dy, col)

    return c.save("jp-ogv2-subway-wall-sw.png")


# =============================================================================
# 3. jp-ogv2-subway-wall-w.png (16x16, 1x1) - Subway West Perimeter Wall Cap
# =============================================================================
def gen_subway_wall_w() -> Path:
    """West concourse perimeter wall cap (seamless vertically along y=0..15!).

    Matches `before_strip_4x.png` footprint:
      - `x=11..15`: 5px-wide ceramic & brushed stainless wall-top coping strip facing East
      - `x=8..10`: 3px stepped steel & concrete structural collar
      - `x=0..7`: reinforced underground concrete cutaway slab (8px vertical module)
    """
    c = Canvas(16, 16)
    wh, cw, stl, kuro, tile, asp = (
        R["white"], R["coolwhite"], R["steel"], R["kuro"], R["tile"], R["asphalt"]
    )

    # 1. Left cutaway reinforced concrete slab (`x=0..7, y=0..15`, seamless 8px module)
    paint_cutaway_slab(c, 0, 0, 7, 15)

    # 2. Stepped structural collar (`x=8..10, y=0..15`)
    for y in range(16):
        ym = y % 8
        # x=8: outer concrete curb step with subtle formwork joint at ym==0
        c.set(8, y, kuro[1] if ym == 0 else (kuro[4] if ym in (1, 2, 5) else asp[3]))
        # x=9: brushed steel structural flange with tie-bolt glints at ym==3
        if ym == 0:
            c.set(9, y, stl[1])
        elif ym == 3:
            c.set(9, y, stl[4])  # stainless tie-bolt highlight
        elif ym == 4:
            c.set(9, y, stl[2])  # bolt underside shadow
        else:
            c.set(9, y, stl[3])
        # x=10: recessed dark steel shadow channel beside white coping
        c.set(10, y, kuro[0] if ym == 7 else stl[0])

    # 3. East-facing 5px Ceramic & Stainless Wall-Top Coping Strip (`x=11..15, y=0..15`)
    # Divided into crisp 8px-tall architectural coping blocks (`y=0..7` & `y=8..15`, joints at y=7, 15)
    for y in range(16):
        ym = y % 8
        if ym == 7:
            # Crisp stone/ceramic mortar & stainless expansion joint across coping cap
            c.set(11, y, stl[4])
            c.set(12, y, cw[2])
            c.set(13, y, cw[2])
            c.set(14, y, stl[3])
            c.set(15, y, stl[0])
        elif ym == 0:
            # Sunlit top edge of each 8px coping stone right below expansion joint
            c.set(11, y, wh[5])
            c.set(12, y, wh[6])
            c.set(13, y, wh[6])
            c.set(14, y, cw[4])
            c.set(15, y, stl[1])
        else:
            # Crisp 3D beveled ceramic coping crown + subtle slate-blue inner metro trim
            c.set(11, y, cw[5] if ym < 4 else cw[4])         # sunlit left bevel
            c.set(12, y, wh[6])                               # bright ceramic top crown
            c.set(13, y, wh[5] if ym % 2 == 1 else cw[5])     # subtle glazed sheen
            c.set(14, y, tile[5] if ym in (3, 4) else cw[3])  # brushed slate/blue inner bevel
            c.set(15, y, stl[1])                              # crisp concourse wall edge

    return c.save("jp-ogv2-subway-wall-w.png")


# =============================================================================
# 4. jp-ogv2-subway-wall.png (16x32, 1x2) - Subway Tiled Wall Vertical Panel
# =============================================================================
def gen_subway_wall() -> Path:
    """Subway concourse north wall vertical panel (`16x32`, seamless horizontally!).

    Features:
      - `y=0..3`: Brushed aluminum/ceramic upper cornice cap & overhang cast shadow
      - `y=4..10`: Upper running-bond glazed white ceramic subway tile courses
      - `y=11..14`: Signature Japanese Metro blue/slate ceramic line stripe & stainless bead
      - `y=15..25`: Lower running-bond glazed white/cool-slate subway tile courses
      - `y=26..31`: Projecting brushed stainless-steel & dark granite baseboard (걸레받이)
    """
    c = Canvas(16, 32)
    wh, cw, stl, kuro, ink = R["white"], R["coolwhite"], R["steel"], R["kuro"], R["ink"]
    tile, blue = R["tile"], R["blue"]

    # --- 1. Upper Ceiling-Junction Cornice & Overhang Shadow (`y=0..3`) ---
    for x in range(16):
        c.set(x, 0, stl[0] if x != 7 else kuro[0])                  # ceiling recess channel
        c.set(x, 1, wh[6] if x % 8 != 7 else cw[3])                 # sunlit cornice top lip
        c.set(x, 2, cw[3] if x % 8 != 7 else stl[4])                # brushed cornice fascia
        c.set(x, 3, cw[1] if x % 8 != 0 else cw[0])                 # crisp 1px overhang shadow

    # Helper to paint a running-bond glazed subway tile course (3px tall + optional grout row)
    def paint_tile_course(
        y_top: int,
        seam_offset: int,
        hi_col: tuple[int, int, int, int],
        mid_col: tuple[int, int, int, int],
        lo_col: tuple[int, int, int, int],
        grout_col: tuple[int, int, int, int],
        grout_below: bool = True,
        accent_tile_idx: int = -1,
    ) -> None:
        for dy in range(3):
            y = y_top + dy
            for x in range(16):
                tx = (x - seam_offset) % 8
                tile_num = ((x - seam_offset) % 16) // 8
                if tx == 0:
                    # Vertical recessed grout line
                    c.set(x, y, grout_col)
                elif tx == 1 or (dy == 0 and tx < 6):
                    # Top-left glazed ceramic highlight
                    c.set(x, y, hi_col)
                elif tx == 7 or dy == 2:
                    # Bottom-right subtle bevel of individual glazed tile
                    c.set(x, y, lo_col)
                else:
                    if tile_num == accent_tile_idx and tx in (3, 4) and dy == 1:
                        c.set(x, y, tile[6])  # subtle cool ceramic glaze variation
                    else:
                        c.set(x, y, mid_col)
        if grout_below:
            c.hline(0, 15, y_top + 3, grout_col)
            # Subtle T-junction mortar darkening where vertical seam meets horizontal grout
            for sx in (seam_offset % 16, (seam_offset + 8) % 16):
                c.set(sx, y_top + 3, cw[1])

    # --- 2. Upper Glazed White Subway Tile Courses (`y=4..10`) ---
    # Course 1 (`y=4..6`, grout `y=7`, seams at x=0, 8)
    paint_tile_course(4, 0, wh[6], wh[5], cw[4], cw[2], grout_below=True)
    # Fix top row y=4 just under cornice shadow so cornice shadow reads crisply
    for x in range(16):
        if x not in (0, 8):
            c.set(x, 4, cw[5] if x % 8 < 5 else cw[4])

    # Course 2 (`y=8..10`, staggered seams at x=4, 12)
    paint_tile_course(8, 4, wh[6], wh[5], cw[4], cw[2], grout_below=False)

    # --- 3. Metro Line Ceramic Accent Stripe & Brushed Stainless Trim (`y=11..14`) ---
    for x in range(16):
        # y=11: brushed stainless upper trim rail
        if x % 8 == 7:
            c.set(x, 11, stl[4])
        elif x % 4 in (0, 1):
            c.set(x, 11, stl[6])
        else:
            c.set(x, 11, stl[5])

        # y=12..13: glazed metro blue/slate enamel band (8px tiles, seams at x=2, 10)
        bx = (x - 2) % 8
        if bx == 0:
            c.set(x, 12, tile[2])
            c.set(x, 13, tile[1])
        elif bx in (1, 2):
            c.set(x, 12, blue[5] if bx == 1 else blue[4])
            c.set(x, 13, blue[3])
        elif bx == 7:
            c.set(x, 12, blue[3])
            c.set(x, 13, tile[2])
        else:
            c.set(x, 12, blue[4])
            c.set(x, 13, blue[3] if bx < 5 else tile[3])

        # y=14: lower stainless/slate shadow bead casting subtle lip onto lower tiles
        c.set(x, 14, cw[1] if x not in (2, 10) else tile[2])

    # --- 4. Lower Glazed White / Cool-Slate Subway Tile Courses (`y=15..25`) ---
    # Course 3 (`y=15..17`, grout `y=18`, seams at x=0, 8)
    paint_tile_course(15, 0, wh[5], cw[5], cw[3], cw[2], grout_below=True, accent_tile_idx=1)
    # Course 4 (`y=19..21`, grout `y=22`, staggered seams at x=4, 12)
    paint_tile_course(19, 4, cw[5], cw[4], cw[3], cw[2], grout_below=True, accent_tile_idx=0)
    # Course 5 (`y=23..25`, seams at x=0, 8, sitting right above stainless baseboard)
    paint_tile_course(23, 0, cw[5], cw[4], cw[2], cw[1], grout_below=False)

    # --- 5. Brushed Stainless-Steel & Dark Granite Baseboard / Kickplate (`y=26..31`) ---
    for x in range(16):
        # y=26: projecting stainless baseboard top ledge catching concourse overhead lights
        c.set(x, 26, stl[4] if x == 15 else (stl[6] if x % 8 < 5 else stl[5]))
        # y=27: brushed stainless kickplate upper face with subtle diagonal metallic sheen
        sheen = x % 8
        c.set(x, 27, stl[3] if x == 15 else (stl[5] if sheen in (1, 2) else stl[4]))
        # y=28..29: dark granite / heavy steel plinth blocks (joints at x=7, 15)
        is_joint = x in (7, 15)
        c.set(x, 28, kuro[1] if is_joint else (stl[2] if sheen < 5 else kuro[3]))
        c.set(x, 29, kuro[0] if is_joint else (kuro[2] if sheen < 4 else stl[1]))
        # y=30: dark recessed floor cove moulding
        c.set(x, 30, kuro[1] if not is_joint else kuro[0])
        # y=31: crisp concourse floor contact outline
        c.set(x, 31, ink[0])

    return c.save("jp-ogv2-subway-wall.png")


# =============================================================================
# 5. jp-ogv2-torii.png (64x48, 4x3) - Shrine Vermilion Myojin Torii Gate
# =============================================================================
def gen_torii() -> Path:
    """Iconic 4x3 Japanese Shinto shrine vermilion Myojin torii gate (`64x48`).

    Architecture & craftsmanship:
      - Swept upturned dark kawara/copper-capped `kasagi` (笠木) lintel with visible 3/4 top plane
      - Sculpted vermilion `shimaki` (島木) sub-lintel + `daiwa` pillar capitals
      - Secondary `nuki` (貫) tie-beam with dark `kusabi` (楔) wedges piercing both pillars
      - Central black-lacquered gold-trimmed `gakuzuka` (額束) plaque with gold kanji calligraphy
      - Braided golden straw `shimenawa` (注連縄) sacred rope + 4 crisp white paper `shide` (紙垂)
      - Twin cylindrical vermilion pillars (`hashira`) seated on dark `nemaki` & carved granite
        `kamebara` bases, with a wide open walkable center (`x=21..42, y=21..47`)!
    """
    c = Canvas(64, 48)
    red, org, mpl, aka = R["red"], R["orange"], R["maple"], R["aka"]
    kaw, kuro, stl, stn = R["kawara"], R["kuro"], R["steel"], R["stone"]
    yel, strw, wh, cw = R["yellow"], R["straw"], R["white"], R["coolwhite"]
    wood, dw = R["wood"], R["darkwood"]

    # --- 1. Ground Contact Shadows Under Left & Right Pedestals (center stays 100% open!) ---
    for base_x0, base_x1 in [(9, 19), (44, 54)]:
        # Bottom-right grounded contact shadow for each stone base
        for y in range(44, 48):
            for x in range(base_x0 + 1, base_x1 + 4):
                if y == 47 and (x < base_x0 + 2 or x > base_x1 + 2):
                    continue
                if y == 44 and x <= base_x1:
                    continue
                inner = (y <= 46 and x <= base_x1 + 2)
                c.shadow(x, y, inner=inner)

    # --- 2. Twin Cylindrical Vermilion Pillars (`hashira`, y=8..38) ---
    # Left pillar: x=11..17 (7px wide); Right pillar: x=46..52 (7px wide)
    for px0 in (11, 46):
        is_left = (px0 == 11)
        for y in range(8, 39):
            # Subtle cast shadows under shimaki (y=9..10) and under nuki/shimenawa (y=17..19)
            in_deep_cast = y in (9, 17)
            in_soft_cast = y in (10, 18)
            for dx in range(7):
                x = px0 + dx
                if dx == 0:
                    col = red[0] if is_left else mpl[0]
                elif dx == 6:
                    col = mpl[0]
                elif in_deep_cast:
                    col = [red[0], red[1], red[2], red[1], mpl[1], red[0], mpl[0]][dx]
                elif in_soft_cast:
                    col = [red[0], red[2], red[3], red[2], red[1], mpl[1], mpl[0]][dx]
                else:
                    # Lush cylindrical vermilion lacquer gradient (top-left sunlight)
                    if dx == 1:
                        col = red[4] if (is_left and y < 30) else red[3]
                    elif dx == 2:
                        # Specular vermilion-orange lacquer highlight strip
                        if y < 22 and is_left:
                            col = org[4] if (y % 5 != 0) else red[5]
                        elif y < 28:
                            col = red[4]
                        else:
                            col = red[3]
                    elif dx == 3:
                        col = red[3] if y < 34 else red[2]
                    elif dx == 4:
                        col = red[2]
                    else:  # dx == 5
                        col = red[1] if y < 32 else mpl[1]
                c.set(x, y, col)

        # Daiwa (台輪) cylindrical capital ring right below shimaki (`y=9`, protruding 1px)
        c.set(px0 - 1, 9, red[1])
        c.set(px0 + 7, 9, mpl[0])

    # --- 3. Dark Carved Stone Nemaki Collars & Kamebara Plinth Bases (`y=38..45`) ---
    for px0 in (11, 46):
        # Dark basalt/iron `nemaki` protective sleeve (`x=px0-1 .. px0+7`, 9px wide, `y=38..42`)
        nx0, nx1 = px0 - 1, px0 + 7
        # 3/4 top bevel ring of nemaki at y=38
        for dx in range(9):
            x = nx0 + dx
            if dx in (0, 8):
                c.set(x, 38, kuro[1] if dx == 0 else kuro[0])
            elif dx in (1, 2, 3):
                c.set(x, 38, kuro[6] if dx == 2 else kuro[5])
            elif dx in (4, 5):
                c.set(x, 38, kuro[4])
            else:
                c.set(x, 38, kuro[2])
        # Vertical cylindrical nemaki body (`y=39..42`)
        nemaki_prof = [kuro[0], kuro[3], kuro[4], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0], kuro[0]]
        for y in range(39, 43):
            for dx, col in enumerate(nemaki_prof):
                c.set(nx0 + dx, y, kuro[0] if y == 42 and dx in (0, 8) else col)
            # Subtle brass/gold band ring at y=39
            c.set(nx0 + 2, 39, kuro[5])

        # Wide carved granite `kamebara` (亀腹) tortoise-belly stone base (`x=px0-2..px0+8`, 11px, `y=43..45`)
        bx0, bx1 = px0 - 2, px0 + 8
        # y=43: sunlit chamfered granite top shoulder
        granite_top = [stn[1], stn[5], stn[6], stn[6], stn[5], stn[4], stn[4], stn[3], stn[2], stn[1], stn[0]]
        granite_mid = [stn[0], stn[3], stn[5], stn[4], stn[3], stn[3], stn[2], stn[2], stn[1], stn[1], stn[0]]
        granite_bot = [CLEAR,  stn[0], stn[1], stn[1], stn[1], stn[0], stn[0], stn[0], stn[0], stn[0], CLEAR]
        for dx in range(11):
            c.set(bx0 + dx, 43, granite_top[dx])
            c.set(bx0 + dx, 44, granite_mid[dx])
            if granite_bot[dx] is not CLEAR:
                c.set(bx0 + dx, 45, granite_bot[dx])
        # Subtle carved vertical stone facet joints
        c.set(bx0 + 4, 44, stn[2])
        c.set(bx0 + 7, 44, stn[1])

    # --- 4. Secondary Nuki (貫) Tie-Beam + Dark Kusabi (楔) Mortise Wedges (`y=13..17`) ---
    # Spans x=5..58: left end x=5..10, left pillar x=11..17, center span x=18..45, right pillar x=46..52, right end x=53..58
    for x in range(5, 59):
        # Skip interior of pillars so pillars stay cleanly in front of nuki piercing through!
        if 12 <= x <= 16 or 47 <= x <= 51:
            continue
        is_end_l = (x == 5)
        is_end_r = (x == 58)
        if is_end_l or is_end_r:
            c.vline(x, 13, 16, red[0] if is_end_l else mpl[0])
            continue
        # Cast shadow near pillars
        near_pil = x in (10, 18, 45, 53)
        # y=13: crisp 3/4 sunlit top plane of nuki tie-beam
        c.set(x, 13, red[2] if near_pil else (org[4] if x < 38 else red[4]))
        # y=14..16: vertical vermilion face of nuki
        c.set(x, 14, red[3] if near_pil else (red[4] if x < 42 else red[3]))
        c.set(x, 15, red[2] if near_pil else red[3])
        c.set(x, 16, red[1] if x < 40 else mpl[1])
        # y=17: dark vermilion bottom outline
        c.set(x, 17, red[0] if x < 40 else mpl[0])

    # End-grain bevel highlight on left protruding nuki tip (`x=6, y=14..15`)
    c.set(6, 13, org[5])
    c.set(6, 14, red[5])
    # Dark wood/kuro `kusabi` wedges locking nuki against both pillars (`y=12..13`)
    for wx in (10, 18, 45, 53):
        c.set(wx, 12, kuro[3] if wx in (10, 45) else kuro[2])
        c.set(wx, 13, dw[2])

    # --- 5. Swept Upturned Kasagi (笠木) Dark Cap + Vermilion Shimaki (島木) (`y=1..9`) ---
    # Classic Myojin Torii `sori` upward wing curve function across x=1..62:
    def kasagi_top_y(x: int) -> int:
        # Symmetric distance from center (31.5)
        d = abs(x - 31.5)
        if d <= 17.0:      # x=15..48 flat central span
            return 4
        elif d <= 22.0:    # x=10..14, 49..53 gentle rise
            return 3
        elif d <= 26.5:    # x=5..9, 54..58 steeper sweep
            return 2
        else:              # x=1..4, 59..62 upturned wingtips!
            return 1

    for x in range(1, 63):
        ky = kasagi_top_y(x)
        # Beveled inward slant at extreme wingtips (`x=1..3` and `x=60..62`)
        if x == 1:
            c.set(1, 1, kaw[2])
            c.set(1, 2, kuro[1])
            continue
        if x == 62:
            c.set(62, 1, kuro[1])
            c.set(62, 2, kuro[0])
            continue
        if x == 2:
            c.set(2, 1, kaw[5]); c.set(2, 2, kaw[4]); c.set(2, 3, kuro[2]); c.set(2, 4, red[1])
            continue
        if x == 61:
            c.set(61, 1, kaw[3]); c.set(61, 2, kaw[2]); c.set(61, 3, kuro[1]); c.set(61, 4, mpl[0])
            continue

        # Standing-seam copper/kawara joints every 6px along the 3/4 top cap
        is_seam = (x % 6 == 0)
        lit_left = (x < 36)

        # Row ky: back-top outline / sunlit upper ridge of kasagi
        c.set(x, ky, kaw[2] if not lit_left else kaw[3])
        # Row ky+1: sunlit 3/4 top plane of kasagi roof cap
        if is_seam:
            c.set(x, ky + 1, kaw[3] if lit_left else kaw[2])
        else:
            c.set(x, ky + 1, kaw[6] if (x < 24 and x % 3 != 0) else (kaw[5] if lit_left else kaw[4]))
        # Row ky+2: front-top bevel of kasagi cap (bright metallic-slate ridge)
        if is_seam:
            c.set(x, ky + 2, kaw[2])
        else:
            c.set(x, ky + 2, kaw[7] if x < 18 else (kaw[5] if lit_left else kaw[3]))
        # Row ky+3: crisp dark kasagi front fascia lip
        c.set(x, ky + 3, kuro[1] if lit_left else kuro[0])

        # Vermilion `shimaki` (島木) secondary upper beam tucked beneath kasagi (`x=3..60`)
        if 3 <= x <= 60:
            if x in (3, 60):
                c.set(x, ky + 4, red[1] if x == 3 else mpl[0])
            else:
                # Sunlit vermilion upper molding + deep crimson lower edge
                c.set(x, ky + 4, org[4] if x < 18 else (red[4] if x < 46 else red[3]))
                c.set(x, ky + 5, red[2] if x < 42 else red[1])
                if 8 <= x <= 55 and ky == 4:
                    # Underside shadow line of shimaki across central span (`y=9`, except on pillars)
                    if not (11 <= x <= 17 or 46 <= x <= 52):
                        c.set(x, 9, red[0] if x < 36 else mpl[0])

    # --- 6. Central Black-Lacquered Gold-Trimmed Gakuzuka Plaque (`x=28..35, y=7..15`) ---
    # Cast shadow to right of plaque onto shimaki/nuki (`x=36`)
    c.set(36, 9, mpl[0])
    c.set(36, 13, red[1])
    c.set(36, 14, red[1])
    c.set(36, 15, mpl[0])

    for y in range(7, 16):
        for x in range(28, 36):
            if y in (7, 15) and x in (28, 35):
                # Ornate notched plaque corners
                c.set(x, y, yel[4] if (x == 28 and y == 7) else yel[2])
            elif y == 7:
                c.set(x, y, yel[5] if x < 33 else yel[4])     # sunlit gold top frame
            elif y == 15:
                c.set(x, y, yel[2])                           # shaded gold bottom frame
            elif x == 28:
                c.set(x, y, yel[5] if y < 12 else yel[4])     # sunlit gold left frame
            elif x == 35:
                c.set(x, y, yel[3] if y < 11 else yel[1])     # shaded gold right frame
            elif x == 29 or y == 8:
                c.set(x, y, kuro[0])                          # inner recessed lacquer shadow
            else:
                c.set(x, y, kuro[1])                          # glossy black urushi plaque field

    # Sacred gold kanji calligraphy strokes inside plaque (`x=31..33, y=9..13` — 2 characters)
    kanji_pixels = [
        (31, 9, yel[5]),  (32, 9, yel[4]),  (33, 9, yel[3]),
        (32, 10, yel[5]), (31, 10, yel[3]),
        (31, 12, yel[4]), (32, 12, yel[5]), (33, 12, yel[4]),
        (31, 13, yel[3]), (33, 13, yel[4]),
    ]
    for kx, ky, kcol in kanji_pixels:
        c.set(kx, ky, kcol)

    # --- 7. Braided Straw Shimenawa Rope + 4 White Paper Shide Zigzags (`y=15..20`) ---
    # Tied around left pillar (`x=11..17, y=15..16`) & right pillar (`x=46..52, y=15..16`),
    # and draped across the central span (`x=18..45, y=15..17`) with thick central swell!
    for x in range(11, 53):
        # Gentle festive swell in middle & slight catenary dip
        is_pil = (11 <= x <= 17) or (46 <= x <= 52)
        twist = x % 3
        if is_pil:
            # Tightly bound straw rope collar around each vermilion pillar
            c.set(x, 15, strw[5] if twist == 0 else (strw[4] if twist == 1 else strw[2]))
            c.set(x, 16, strw[3] if twist != 2 else strw[1])
        else:
            # Thick braided `daikon-jime` shimenawa rope across central span (`x=18..45`)
            thick = 25 <= x <= 38  # thicker middle taper
            y_top = 15 if (x < 21 or x > 42 or thick) else 16
            c.set(x, y_top, strw[5] if twist == 0 else (strw[4] if twist == 1 else strw[3]))
            c.set(x, y_top + 1, strw[4] if twist == 1 else (strw[2] if twist == 2 else strw[3]))
            if thick:
                c.set(x, 17, strw[2] if twist == 0 else strw[1])
            else:
                c.set(x, y_top + 2, strw[0])  # crisp dark straw bottom edge
    # Decorative straw end-tassels (`x=9..10` left, `x=53..54` right, `y=15..17`)
    c.set(10, 15, strw[4]); c.set(9, 16, strw[3]); c.set(10, 17, strw[2])
    c.set(53, 15, strw[3]); c.set(54, 16, strw[2]); c.set(53, 17, strw[1])

    # 4 Crisp White Paper `Shide` (紙垂) Lightning-Bolt Zigzags (`y=16..20`)
    # Placed symmetrically at x=21, 26, 36, 41 — bottom reaches y=20, leaving y=21..47 wide open!
    for sx in (21, 26, 36, 41):
        lit_s = sx < 32
        c.set(sx, 16, wh[6] if lit_s else wh[5])
        c.set(sx + 1, 17, wh[6])
        c.set(sx, 17, cw[3])
        c.set(sx, 18, wh[6] if lit_s else wh[5])
        c.set(sx - 1, 18, cw[4] if lit_s else cw[3])
        c.set(sx, 19, wh[5])
        c.set(sx + 1, 19, cw[3])
        c.set(sx + 1, 20, wh[6] if lit_s else cw[5])
        c.set(sx, 20, cw[2])

    return c.save("jp-ogv2-torii.png")


# =============================================================================
# 6. jp-ogv2-tsutsuji-3.png (48x32, 3x2) - Flowering Azalea (Tsutsuji) Hedge
# =============================================================================
def gen_tsutsuji_3() -> Path:
    """Lush 3-tile Japanese park flowering azalea (`tsutsuji`) bush hedge (`48x32`).

    Crafted with `se-ogv2-hedge` Gold cluster grammar (ZERO flat round blobs or octagon outlines!):
      - Interlocking organic 3-crown *karikomi* azalea grouping (tall back-center dome +
        overlapping front-left & front-right mounds + central lower bridging tuft)
      - Multi-layered 2-5px leaf clusters with clear 3/4 sunlit top plane & shaded front skirt
      - Multi-petal pink, deep magenta (`oomurasaki`), and pure white spring azalea blossom clusters
      - Gnarled woody azalea stems, garden mulch hints, and bottom-right grounded shadow
    """
    c = Canvas(48, 32)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    pnk, red, wh, cw = R["pink"], R["red"], R["white"], R["coolwhite"]
    wood, dw, soil = R["wood"], R["darkwood"], R["soil"]

    # --- 1. Ground Contact Shadow (`y=24..30`, bottom-right biased under all 3 mounds) ---
    # Back-center & central-bridge shadow (`x=17..31, y=24..29`)
    for y in range(24, 30):
        for x in range(17, 32):
            c.shadow(x, y, inner=(y <= 28))
    # Left mound shadow (`x=4..22, y=27..30`) & Right mound shadow (`x=26..44, y=27..30`)
    for sx0, sx1 in [(4, 22), (26, 44)]:
        for y in range(27, 31):
            for x in range(sx0, sx1 + 1):
                if y == 30 and (x < sx0 + 2 or x > sx1 - 1):
                    continue
                inner = (y <= 29 and x <= sx1 - 1)
                c.shadow(x, y, inner=inner)
    # Tucked rightmost lateral contact shadow (`x=40..45, y=24..28` — zero pinhole gap!)
    for y in range(24, 29):
        for sx in range(40, 44):
            c.shadow(sx, y, inner=True)
        if y >= 25:
            c.shadow(44, y, inner=(y >= 27))
        if y >= 27:
            c.shadow(45, y, inner=False)

    # --- 2. Gnarled Woody Azalea Stems & Garden Soil Under Scalloped Skirt ---
    # Back-center stems (`y=22..25`)
    c.rect(19, 22, 28, 24, fol[0])
    for tx in (20, 24, 27):
        c.set(tx, 23, wood[3])
        c.set(tx, 24, wood[4] if tx == 20 else wood[2])
        c.set(tx + 1, 24, dw[1])
        c.set(tx, 25, soil[1])

    # Tapered stem shadow pockets under Front-Left (`x=6..17`) & Front-Right (`x=29..40`) mounds
    c.rect(6, 25, 17, 26, fol[0])
    c.rect(7, 27, 16, 27, fol[0])
    c.rect(29, 25, 40, 26, fol[0])
    c.rect(30, 27, 39, 27, fol[0])
    for tx in (7, 11, 15, 30, 34, 38):
        c.set(tx, 26, wood[3] if tx % 2 == 0 else wood[4])
        c.set(tx + 1, 26, wood[1])
        c.set(tx, 27, wood[4] if tx in (7, 30) else wood[2])
        c.set(tx + 1, 27, dw[1])
        c.set(tx, 28, soil[2] if tx < 25 else soil[1])
        c.set(tx + 1, 28, dw[0])

    # --- 3. Sculpted Multi-Cluster 3/4 Azalea Mound Builder ---
    def paint_azalea_mound(cx: float, cy: float, rx: float, ry: float, seed_off: int) -> None:
        """Sculpt an organic scalloped 3/4 karikomi shrub dome with 2-5px leaf clusters."""
        x_min = max(0, int(cx - rx - 2))
        x_max = min(47, int(cx + rx + 2))
        y_min = max(0, int(cy - ry - 2))
        y_max = min(30, int(cy + ry + 2))

        # Organic scalloped edge offsets (breaks up geometric ellipses into leafy tufts!)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # Flatten bottom slightly like a trimmed garden azalea cushion, dome top
                if dy > 0.25:
                    dy_adj = dy * 1.12
                else:
                    dy_adj = dy * 0.96
                # Scallop modulation for natural 3-4px leaf-cluster silhouette
                ang_hash = ((x * 7 + y * 13 + seed_off) % 11) - 5
                scallop = 0.045 * (1.0 if ((x // 3 + y // 2 + seed_off) % 2 == 0) else -0.8)
                scallop += 0.012 * ang_hash
                dist2 = dx * dx + dy_adj * dy_adj + scallop

                if dist2 > 1.02:
                    continue

                # Material-tinted outer leaf silhouette (NEVER black, top-left lit!)
                if dist2 > 0.84:
                    if dy < -0.25 and dx < 0.35:
                        col = fol[2] if dx < -0.1 else fol[1]
                    elif dx < -0.45 and dy < 0.35:
                        col = fol[2] if dy < 0.0 else fol[1]
                    else:
                        col = fol[0]
                    c.set(x, y, col)
                    continue

                # Determine 3/4 plane:
                #   dy < -0.05 : sunlit 3/4 top crown plane (~42% of bush height)
                #   -0.05 <= dy <= 0.14 : crisp 3/4 front brow ridge
                #   dy > 0.14  : shaded vertical front foliage wall with overhanging clusters
                # Local 4x3 staggered leaf-cluster cell coordinates
                row_band = (y + seed_off) // 3
                cx_cell = (x + (row_band % 2) * 2 + seed_off) % 4  # 0..3 within 4px cluster
                cy_cell = (y + seed_off) % 3                       # 0..2 within 3px cluster
                in_crevice = (cy_cell == 2 and cx_cell in (2, 3)) or (cx_cell == 3 and cy_cell == 1)
                in_crown = (cy_cell == 0 and cx_cell in (0, 1)) or (cy_cell == 1 and cx_cell == 0)

                if dy < -0.06:
                    # Sunlit 3/4 top plane
                    sun_bias = 1 if (dx < -0.15 and dy < -0.35) else (0 if dx < 0.35 else -1)
                    if in_crevice:
                        idx = max(2, 3 + sun_bias)
                        col = fol[idx]
                    elif in_crown:
                        if sun_bias >= 0 and (x + y + seed_off) % 5 == 0:
                            col = moss[4]
                        else:
                            idx = min(6, 5 + max(0, sun_bias))
                            col = fol[idx]
                    else:
                        idx = min(6, max(3, 4 + sun_bias))
                        col = fol[idx]
                elif dy <= 0.16:
                    # 3/4 brow transition ridge catching bright top-left light over deep crevices
                    if in_crevice:
                        col = fol[1] if dx > 0.2 else fol[2]
                    elif in_crown and dx < 0.45:
                        col = fol[6] if dx < -0.1 else fol[5]
                    else:
                        col = fol[4] if dx < 0.25 else fol[3]
                else:
                    # Shaded vertical foliage skirt (y नीचे -> darker pockets)
                    depth = 1 if dy > 0.52 else 0
                    right_shd = 1 if dx > 0.32 else 0
                    if in_crevice:
                        col = fol[0] if (depth or right_shd) else fol[1]
                    elif in_crown:
                        if not depth and not right_shd and (x + seed_off) % 4 == 0:
                            col = grn[3]
                        else:
                            col = fol[max(1, 4 - depth - right_shd)]
                    else:
                        if (x + y) % 7 == 0 and not depth:
                            col = grn[2]
                        else:
                            col = fol[max(1, 3 - depth - right_shd)]
                c.set(x, y, col)

    # Layer 1: Tall Back-Center Azalea Dome (`x=12..35, y=2..23`)
    paint_azalea_mound(cx=23.5, cy=12.5, rx=11.5, ry=10.2, seed_off=3)

    # Layer 2: Central-Front Lower Bridging Cushion (`x=17..29, y=14..24`) so there's no flat hole
    paint_azalea_mound(cx=23.0, cy=19.2, rx=6.2, ry=5.2, seed_off=9)

    # Ambient occlusion shadow cast onto Back-Center mound right behind Front-Left & Front-Right mounds!
    for y in range(8, 23):
        for x in range(11, 36):
            dx_l = (x - 11.2) / 10.6
            dy_l = (y - 18.0) / 8.8
            dx_r = (x - 35.5) / 10.6
            dy_r = (y - 17.6) / 9.0
            if 0.85 <= (dx_l * dx_l + dy_l * dy_l) <= 1.22 and y >= 9:
                if c.get(x, y) is not CLEAR:
                    c.set(x, y, fol[0] if x > 18 else fol[1])
            if 0.85 <= (dx_r * dx_r + dy_r * dy_r) <= 1.22 and y >= 8:
                if c.get(x, y) is not CLEAR:
                    c.set(x, y, fol[0] if x < 28 else fol[1])

    # Layer 3: Lush Front-Left Mound (`x=1..21, y=9..26`)
    paint_azalea_mound(cx=11.2, cy=18.0, rx=10.0, ry=8.5, seed_off=1)

    # Layer 4: Lush Front-Right Mound (`x=25..45, y=8..26`)
    paint_azalea_mound(cx=35.2, cy=17.6, rx=9.8, ry=8.8, seed_off=6)

    # Hand-sculpted organic leaf-tuft protrusions & scalloped skirt notches (like se-ogv2-hedge!)
    leaf_notches = [
        # Top crown leaf tips on back-center, front-left, front-right
        (19, 2, fol[2]), (20, 2, fol[4]), (26, 2, fol[2]), (27, 2, fol[1]),
        (7, 9, fol[2]), (8, 9, fol[4]), (13, 9, fol[3]),
        (32, 8, fol[3]), (33, 8, fol[4]), (38, 8, fol[2]),
        # Overhanging lower leaf skirt tufts overlapping woody stems naturally
        (5, 26, fol[1]), (9, 26, fol[1]), (10, 26, fol[2]), (14, 26, fol[1]), (15, 26, fol[0]),
        (21, 23, fol[1]), (22, 23, fol[2]), (25, 23, fol[1]),
        (29, 26, fol[1]), (33, 26, fol[2]), (34, 26, fol[1]), (38, 26, fol[1]), (39, 26, fol[0]),
    ]
    for lx, ly, lcol in leaf_notches:
        c.set(lx, ly, lcol)

    # --- 4. Vibrant Multi-Petal Spring Azalea Blossom Clusters (Pink, Magenta & White!) ---
    def bloom_pink_large(bx: int, by: int, shaded: bool = False) -> None:
        """4x3 5-petal pink/magenta tsutsuji trumpet flower cluster (never flat 1px confetti!)."""
        # Dark leaf tuck shadow right under blossom cluster
        if c.get(bx + 1, by + 3) is not CLEAR:
            c.set(bx + 1, by + 3, fol[0])
        if c.get(bx + 2, by + 3) is not CLEAR:
            c.set(bx + 2, by + 3, fol[1])
        if not shaded:
            c.set(bx + 1, by, pnk[5])
            c.set(bx + 2, by, pnk[4])
            c.set(bx, by + 1, pnk[5])
            c.set(bx + 1, by + 1, red[3])   # rich crimson-magenta azalea throat!
            c.set(bx + 2, by + 1, pnk[4])
            c.set(bx + 3, by + 1, pnk[3])
            c.set(bx + 1, by + 2, pnk[3])
            c.set(bx + 2, by + 2, pnk[2])
        else:
            c.set(bx + 1, by, pnk[4])
            c.set(bx + 2, by, pnk[3])
            c.set(bx, by + 1, pnk[4])
            c.set(bx + 1, by + 1, pnk[1])   # deep magenta throat
            c.set(bx + 2, by + 1, pnk[3])
            c.set(bx + 3, by + 1, pnk[2])
            c.set(bx + 1, by + 2, pnk[2])
            c.set(bx + 2, by + 2, pnk[1])

    def bloom_magenta_med(bx: int, by: int) -> None:
        """3x2 deep *oomurasaki* magenta-crimson azalea cluster."""
        c.set(bx, by, pnk[4])
        c.set(bx + 1, by, pnk[5])
        c.set(bx + 2, by, red[3])
        c.set(bx, by + 1, pnk[3])
        c.set(bx + 1, by + 1, red[2])
        c.set(bx + 2, by + 1, pnk[1])

    def bloom_white_blush(bx: int, by: int, shaded: bool = False) -> None:
        """3x3 crisp white *shiro-tsutsuji* blossom cluster with blush-pink throat."""
        if not shaded:
            c.set(bx + 1, by, wh[6])
            c.set(bx, by + 1, wh[6])
            c.set(bx + 1, by + 1, pnk[4])   # delicate pink stamen center
            c.set(bx + 2, by + 1, wh[5])
            c.set(bx + 1, by + 2, cw[4])
            c.set(bx + 2, by + 2, pnk[5])
        else:
            c.set(bx + 1, by, wh[5])
            c.set(bx, by + 1, wh[5])
            c.set(bx + 1, by + 1, pnk[3])
            c.set(bx + 2, by + 1, cw[4])
            c.set(bx + 1, by + 2, cw[3])

    # Back-Center Mound Blossoms (rich pink + magenta crown with white accent cluster)
    bloom_pink_large(18, 4, shaded=False)
    bloom_magenta_med(24, 5)
    bloom_white_blush(28, 7, shaded=False)
    bloom_pink_large(20, 9, shaded=False)
    bloom_magenta_med(15, 8)
    bloom_pink_large(25, 11, shaded=True)

    # Central Bridging Cushion Blossoms
    bloom_white_blush(21, 16, shaded=False)
    bloom_magenta_med(24, 19)

    # Front-Left Mound Blossoms (lush pink & oomurasaki magenta dominant + white accent)
    bloom_pink_large(6, 11, shaded=False)
    bloom_white_blush(12, 12, shaded=False)
    bloom_magenta_med(4, 16)
    bloom_pink_large(9, 16, shaded=False)
    bloom_pink_large(15, 18, shaded=True)
    bloom_magenta_med(6, 21)
    bloom_white_blush(12, 21, shaded=True)

    # Front-Right Mound Blossoms (lush white/blush & vibrant pink/magenta harmony)
    bloom_white_blush(31, 10, shaded=False)
    bloom_pink_large(35, 11, shaded=False)
    bloom_magenta_med(28, 15)
    bloom_white_blush(33, 16, shaded=False)
    bloom_pink_large(38, 16, shaded=True)
    bloom_pink_large(30, 20, shaded=True)
    bloom_magenta_med(36, 21)

    # Delicate 2px unopened spring azalea buds tucked along cluster rims (never isolated noise)
    buds = [
        (17, 6, pnk[4], pnk[2]),
        (31, 6, pnk[4], pnk[2]),
        (3, 14, pnk[5], pnk[3]),
        (18, 14, pnk[4], red[3]),
        (41, 14, pnk[4], pnk[2]),
        (27, 19, pnk[4], pnk[2]),
        (41, 21, pnk[3], pnk[1]),
    ]
    for bx, by, c1, c2 in buds:
        c.set(bx, by, c1)
        c.set(bx + 1, by, c2)

    return c.save("jp-ogv2-tsutsuji-3.png")


def main() -> None:
    outputs = [
        gen_subway_wall_se(),
        gen_subway_wall_sw(),
        gen_subway_wall_w(),
        gen_subway_wall(),
        gen_torii(),
        gen_tsutsuji_3(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
