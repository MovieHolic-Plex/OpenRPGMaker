#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b35_shoji.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-shoji-window.png (32x32, 2x2) - Wooden kumiko lattice shoji window + projecting sill
  2. jp-ogv2-in-slippers.png     (16x16, 1x1) - Neat pair of navy-strapped guest slippers on genkan floor
  3. jp-ogv2-in-st-edge.png      (16x16, 1x1) - Station platform curb, white line, yellow tactile blocks & inner line
  4. jp-ogv2-in-st-car-door-s.png(32x16, 2x1) - South commuter train bi-parting stainless doors, sill & yellow line
  5. jp-ogv2-in-st-car-end.png   (16x32, 1x2) - Stainless inter-car gangway door with window into next carriage
  6. jp-ogv2-in-st-strap.png     (16x32, 1x2) - Ceiling handrail pipe + hanging white tsurikawa hand strap (no shadow)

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
        """Paint contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-shoji-window.png (32x32, 2x2) - Traditional Wooden Shoji Window
# =============================================================================
def gen_shoji_window() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]

    # --- Subtle Wall-Mount Cast Shadow Under Sill & Right Casing ---
    for x in range(2, 31):
        c.shadow(x, 29, inner=(4 <= x <= 29))
    for x in range(4, 30):
        c.shadow(x, 30, inner=False)
    for y in range(4, 29):
        c.shadow(29, y, inner=(y >= 10))
    c.shadow(30, 27, inner=False)
    c.shadow(30, 28, inner=False)

    # --- Projecting Upper Head Lintel (Kamoi 鴨居, y=2..4, x=2..29) ---
    # 3/4 visible top ledge + crisp sunlit front lip
    c.hline(3, 28, 2, wood[1])
    c.set(28, 2, wood[0])
    for x in range(2, 30):
        if x == 2:
            c.set(x, 3, wood[2])
            c.set(x, 4, wood[1])
        elif x == 29:
            c.set(x, 3, wood[0])
            c.set(x, 4, dw[0])
        else:
            # Sunlit top-left hinoki grain along lintel shelf
            grain = (x * 3) % 7
            top_c = cedar[6] if (x < 14 and grain != 0) else (cedar[5] if x < 23 else cedar[4])
            lip_c = cedar[4] if x < 12 else (wood[4] if x < 22 else wood[3])
            if grain == 2:
                lip_c = wood[3] if x < 18 else wood[2]
            c.set(x, 3, top_c)
            c.set(x, 4, lip_c)

    # --- Deep Recessed Window Jambs (Waku 窓枠, x=3..28, y=5..24) ---
    # Outer vertical stiles & 3/4 left inner reveal
    c.vline(3, 5, 24, wood[1])
    for y in range(5, 25):
        # Sunlit 3/4 inner reveal on left jamb
        c.set(4, y, cedar[5] if (y < 15 and y % 4 != 0) else cedar[4])
        # Shaded right inner jamb & outer dark-wood border
        c.set(27, y, wood[2] if y < 16 else wood[1])
        c.set(28, y, dw[0])

    # Recessed upper lintel groove (kamoi-mizo) casting shadow at y=5
    c.hline(4, 27, 5, dw[1])
    c.set(4, 5, wood[2])

    # --- Helper to Paint One Sliding Shoji Sash (Kumiko Lattice + Washi Paper) ---
    def draw_sash(sx0: int, sx1: int, is_front: bool) -> None:
        # Outer sash stiles & top/bottom rails (y=6..23)
        top_rail_c = cedar[5] if is_front else cedar[4]
        bot_rail_c = cedar[4] if is_front else wood[4]
        left_stile_c = cedar[5] if is_front else cedar[3]
        right_stile_c = wood[4] if is_front else wood[2]

        c.hline(sx0, sx1, 6, top_rail_c)
        c.hline(sx0, sx1, 23, bot_rail_c)
        for y in range(6, 24):
            c.set(sx0, y, left_stile_c if (y % 5 != 0) else cedar[4])
            c.set(sx1, y, right_stile_c)

        # Interior region: x = sx0+1 .. sx1-1 (9px wide -> two 4px panes split by 1px center muntin)
        # Vertical kumiko center bar at sx0 + 5
        vmx = sx0 + 5
        # Horizontal kumiko bars at y=11 and y=17 (creating 3 rows: y=7..10, 12..16, 18..22)
        h_bars = (11, 17)

        # Fill luminous fibrous washi paper across the 3x2 panes
        pane_rows = [(7, 10), (12, 16), (18, 22)]
        pane_cols = [(sx0 + 1, vmx - 1), (vmx + 1, sx1 - 1)]

        for ry, (py0, py1) in enumerate(pane_rows):
            for rx, (px0, px1) in enumerate(pane_cols):
                for y in range(py0, py1 + 1):
                    for x in range(px0, px1 + 1):
                        # Soft daylight gradient from top-left sunlit paper to cool lower-right shade
                        diag = (x - 5) + (y - 7)
                        # Delicate exterior garden bamboo/leaf silhouette softly diffused on upper-right panes
                        bamboo_hint = (not is_front) and (
                            (x in (22, 23) and y in (8, 9, 13))
                            or (x == 24 and y in (7, 10, 12))
                            or (x == 19 and y in (8, 9))
                        )
                        if bamboo_hint:
                            col = cw[3] if y > 9 else cw[4]
                        elif x == px0 and y == py0:
                            # Subtle warm muntin inner corner shadow
                            col = cream[5] if is_front else cw[4]
                        elif y == py0:
                            # Soft 1px top kumiko shadow on paper
                            col = white[5] if (is_front and diag < 14) else cw[4]
                        elif x == px0:
                            col = white[6] if (is_front and ry < 2) else white[5]
                        else:
                            if is_front:
                                if diag < 10:
                                    col = white[6] if ((x * 3 + y) % 4 != 0) else cream[6]
                                elif diag < 19:
                                    col = white[5] if ((x * 2 + y) % 5 != 0) else cream[5]
                                else:
                                    col = white[4] if ((x * 3 + y * 2) % 4 != 0) else cw[5]
                            else:
                                # Rear sash is recessed 1 track deeper -> slightly cooler/softer
                                if diag < 18:
                                    col = white[5] if ((x * 3 + y) % 4 != 0) else cw[5]
                                elif diag < 26:
                                    col = cw[5] if ((x * 2 + y * 3) % 4 != 0) else white[4]
                                else:
                                    col = cw[4] if (x < px1 or y < py1) else white[3]
                        c.set(x, y, col)

        # Paint crisp thin cedar kumiko lattice bars over pane dividers
        for hy in h_bars:
            for x in range(sx0 + 1, sx1):
                c.set(x, hy, cedar[5] if (is_front and x < vmx) else (cedar[4] if is_front else wood[4]))
        for y in range(7, 23):
            if y in h_bars:
                c.set(vmx, y, cedar[6] if is_front else cedar[4])  # crisp lap-joint highlight!
            else:
                c.set(vmx, y, cedar[4] if is_front else wood[4])

    # Draw Rear Right Sash first (x=16..26), then Front Left Sash (x=5..15)
    draw_sash(16, 26, is_front=False)
    draw_sash(5, 15, is_front=True)

    # Crisp 1px vertical step shadow at x=16 where Front Left Sash overlaps Rear Right Sash!
    for y in range(6, 24):
        c.set(16, y, wood[1] if y not in (11, 17) else wood[2])

    # Recessed dark-lacquer oval finger pulls (hikite 引手) on outer sash stiles
    # Left sash finger pull at x=5, y=14..15; Right sash finger pull at x=26, y=14..15
    c.set(5, 14, dw[1]); c.set(5, 15, cha[2])
    c.set(26, 14, dw[0]); c.set(26, 15, dw[2])

    # --- Twin Grooved Bottom Sliding Track (Shikii 敷居, y=24, x=4..27) ---
    for x in range(4, 28):
        c.set(x, 24, wood[2] if (x % 3 != 0) else wood[1])
    c.set(4, 24, cedar[3])
    c.set(27, 24, dw[1])

    # --- Deep 3/4 Projecting Wooden Windowsill (Mado-dai 窓台, y=25..28, x=1..30) ---
    # y=25..26: 3/4 horizontal top plane of thick hinoki sill catching daylight from window
    for x in range(1, 31):
        if x == 1:
            c.set(x, 25, wood[2])
            c.set(x, 26, cedar[4])
        elif x == 30:
            c.set(x, 25, wood[0])
            c.set(x, 26, wood[0])
        else:
            grain = (x * 5) % 8
            # Warm window bounce-light across center of sill top!
            back_c = cedar[6] if (6 <= x <= 18 and grain != 0) else (cedar[5] if x < 24 else cedar[4])
            front_c = cream[5] if (5 <= x <= 15 and grain in (1, 2)) else (cedar[6] if x < 21 else cedar[5])
            if grain == 4:
                back_c = cedar[4]
            c.set(x, 25, back_c)
            c.set(x, 26, front_c)

    # y=27: Shaded vertical front bullnose fascia of the sill
    for x in range(1, 31):
        if x == 1:
            c.set(x, 27, wood[1])
        elif x == 30:
            c.set(x, 27, dw[0])
        else:
            c.set(x, 27, wood[4] if (x < 12 and x % 4 != 0) else (wood[3] if x < 22 else wood[2]))

    # y=28: Stepped dark-wood underside molding of the windowsill (x=2..29)
    c.hline(2, 29, 28, dw[1])
    c.hline(3, 18, 28, wood[1])
    c.set(2, 28, dw[0])
    c.set(29, 28, dw[0])

    return c.save("jp-ogv2-in-shoji-window.png")


# =============================================================================
# 2. jp-ogv2-in-slippers.png (16x16, 1x1) - Pair of Guest Slippers on Genkan
# =============================================================================
def gen_slippers() -> Path:
    c = Canvas(16, 16)
    navy, blue = R["navy"], R["blue"]
    cream, kinari, straw = R["cream"], R["kinari"], R["straw"]
    wood, cedar = R["wood"], R["cedar"]
    cw = R["coolwhite"]

    def draw_slipper(sx: int, sy: int, right_foot: bool) -> None:
        # Subtle flush floor contact shadow (bottom heel & right edge)
        for dx in range(1, 5):
            c.shadow(sx + dx, sy + 11, inner=(dx in (2, 3)))
        for dy in range(2, 11):
            c.shadow(sx + 5, sy + dy, inner=(dy >= 6))

        # dy=0: Rounded closed-toe tip (dx=1..3)
        c.set(sx + 1, sy, navy[1])
        c.set(sx + 2, sy, navy[2])
        c.set(sx + 3, sy, navy[0])

        # dy=1..4: Plump 3D Arched Indigo Cotton Vamp / Toe Hood (남색 발등 띠, dx=0..4)
        # dy=1 (sunlit upper toe curve)
        c.set(sx + 0, sy + 1, navy[1])
        c.set(sx + 1, sy + 1, navy[5])
        c.set(sx + 2, sy + 1, blue[4])
        c.set(sx + 3, sy + 1, navy[3])
        c.set(sx + 4, sy + 1, navy[0])

        # dy=2 (plush indigo linen dome crown with soft top-left fabric sheen)
        c.set(sx + 0, sy + 2, navy[1])
        c.set(sx + 1, sy + 2, blue[4] if not right_foot else navy[5])
        c.set(sx + 2, sy + 2, navy[4])
        c.set(sx + 3, sy + 2, navy[2])
        c.set(sx + 4, sy + 2, navy[0])

        # dy=3 (mid-vamp fabric slope)
        c.set(sx + 0, sy + 3, navy[0])
        c.set(sx + 1, sy + 3, navy[4])
        c.set(sx + 2, sy + 3, navy[3])
        c.set(sx + 3, sy + 3, navy[2])
        c.set(sx + 4, sy + 3, navy[0])

        # dy=4 (stitched arched collar piping over instep opening)
        c.set(sx + 0, sy + 4, navy[0])
        c.set(sx + 1, sy + 4, blue[3])
        c.set(sx + 2, sy + 4, navy[4])
        c.set(sx + 3, sy + 4, navy[2])
        c.set(sx + 4, sy + 4, navy[0])

        # dy=5: Crisp recessed hollow shadow where foot slides under vamp!
        c.set(sx + 0, sy + 5, kinari[0])
        c.set(sx + 1, sy + 5, navy[0])
        c.set(sx + 2, sy + 5, navy[0])
        c.set(sx + 3, sy + 5, kinari[1])
        c.set(sx + 4, sy + 5, wood[1])

        # dy=6..9: Cushioned Woven Linen/Straw Insole (밝은 바닥 깔창, dx=0..4)
        # dy=6 (emerging from vamp shadow into bright footbed)
        c.set(sx + 0, sy + 6, kinari[1])
        c.set(sx + 1, sy + 6, cream[5])
        c.set(sx + 2, sy + 6, cream[4])
        c.set(sx + 3, sy + 6, straw[4])
        c.set(sx + 4, sy + 6, wood[1])

        # dy=7 (sunlit woven footbed + subtle woven heel-pad top stitch)
        c.set(sx + 0, sy + 7, kinari[1])
        c.set(sx + 1, sy + 7, cream[6])
        c.set(sx + 2, sy + 7, cream[5])
        c.set(sx + 3, sy + 7, cream[4])
        c.set(sx + 4, sy + 7, wood[1])

        # dy=8 (cushioned heel pad with soft woven texture)
        c.set(sx + 0, sy + 8, straw[1])
        c.set(sx + 1, sy + 8, cream[6] if not right_foot else cream[5])
        c.set(sx + 2, sy + 8, straw[5])
        c.set(sx + 3, sy + 8, cream[4])
        c.set(sx + 4, sy + 8, wood[1])

        # dy=9 (rounded heel inner rim)
        c.set(sx + 0, sy + 9, wood[2])
        c.set(sx + 1, sy + 9, cream[5])
        c.set(sx + 2, sy + 9, cream[4])
        c.set(sx + 3, sy + 9, straw[3])
        c.set(sx + 4, sy + 9, wood[0])

        # dy=10: Rounded 3/4 Stitched Suede/Cork Sole Edge at Heel (dx=1..3)
        c.set(sx + 1, sy + 10, cedar[3])
        c.set(sx + 2, sy + 10, wood[3])
        c.set(sx + 3, sy + 10, wood[1])

    # Left slipper at (2, 2), Right slipper politely staggered 1px lower at (9, 3)
    draw_slipper(2, 2, right_foot=False)
    draw_slipper(9, 3, right_foot=True)

    return c.save("jp-ogv2-in-slippers.png")


# =============================================================================
# 3. jp-ogv2-in-st-edge.png (16x16, 1x1) - Commuter Platform Edge & Tactile Line
# =============================================================================
def gen_st_edge() -> Path:
    c = Canvas(16, 16)
    conc, pav, asp = R["concrete"], R["pavement"], R["asphalt"]
    white, cw = R["white"], R["coolwhite"]
    yel, org = R["yellow"], R["orange"]

    # Seamless horizontal 16x16 tile (x=0..15, y=0..15):
    # North (y=0..1): Granite platform coping stone overhanging track bed (끝 갓돌)
    for x in range(16):
        if x == 7:
            # Dressed granite block mortar joint every 8px (with x=15 subtle wear)
            c.set(x, 0, conc[3])
            c.set(x, 1, conc[2])
        elif x == 15:
            c.set(x, 0, conc[3])
            c.set(x, 1, conc[2])
        elif x in (0, 8):
            # Sunlit left edge of each 8px granite coping block
            c.set(x, 0, conc[6])
            c.set(x, 1, conc[5])
        else:
            speck = (x * 3) % 5
            c.set(x, 0, conc[6] if speck in (1, 2) else conc[5])
            c.set(x, 1, conc[4] if speck != 3 else pav[4])

    # y=2..3: Crisp Painted White Safety Boundary Line (흰 경계선)
    for x in range(16):
        tex = (x * 5) % 6
        c.set(x, 2, white[6] if tex != 4 else cw[5])
        c.set(x, 3, white[5] if tex not in (2, 5) else cw[4])

    # y=4..5: Narrow Textured Concrete Strip & Recessed Mortar Channel
    for x in range(16):
        c.set(x, 4, pav[3] if (x % 3 != 0) else conc[2])
        c.set(x, 5, asp[1] if (x not in (7, 15)) else asp[0])

    # y=6..12: Two 8x7 Studded Yellow Tactile Tenji Blocks (노란 점형 블록 줄, bx=0 and bx=8)
    for bx in (0, 8):
        # Base yellow rubber/ceramic tile fill + 3D tile bevels
        for y in range(6, 13):
            for dx in range(8):
                x = bx + dx
                if dx == 7 or y == 12:
                    # Shaded bottom/right bevel & tile seam
                    col = yel[1] if (dx == 7 and y == 12) else (org[2] if y == 12 else yel[1])
                elif y == 6:
                    # Sunlit top tile bevel
                    col = yel[5] if dx in (0, 1, 2) else yel[4]
                elif dx == 0:
                    # Sunlit left tile bevel
                    col = yel[4] if y < 10 else yel[3]
                else:
                    # Textured yellow tactile base plane
                    col = yel[3] if ((dx + y) % 3 != 0) else yel[2]
                c.set(x, y, col)

        # 2x2 Grid of Plump 3D Raised Blister Studs (2x2 px each) inside dx=1..6, y=7..11
        for sy in (7, 10):
            for sdx in (1, 4):
                sx = bx + sdx
                c.set(sx, sy, yel[5])          # bright top-left dome specular
                c.set(sx + 1, sy, yel[4])      # sunlit top-right slope
                c.set(sx, sy + 1, yel[3])      # warm lower-left slope
                c.set(sx + 1, sy + 1, org[2])  # crisp bottom-right blister shadow

    # y=13: Dark Recessed Grout / Asphalt Seam Above Inner Line
    for x in range(16):
        c.set(x, 13, asp[1] if (x % 4 != 3) else pav[1])

    # y=14: Inner Painted Yellow Warning Line (안쪽 노란 선)
    for x in range(16):
        c.set(x, 14, yel[5] if (x % 3 == 0) else (yel[4] if (x % 4 != 2) else yel[3]))

    # y=15: Clean Platform Edge Transition Strip
    for x in range(16):
        c.set(x, 15, pav[1] if x in (7, 15) else (pav[3] if (x % 5 == 1) else pav[2]))

    return c.save("jp-ogv2-in-st-edge.png")


# =============================================================================
# 4. jp-ogv2-in-st-car-door-s.png (32x16, 2x1) - South Commuter Train Doors
# =============================================================================
def gen_st_car_door_s() -> Path:
    c = Canvas(32, 16)
    steel, kuro, cw = R["steel"], R["kuro"], R["coolwhite"]
    yel = R["yellow"]
    glass, blue, white = R["glass"], R["blue"], R["white"]
    grn = R["green"]

    # y=0..1: Ribbed Yellow Non-Slip Safety Strip in Front of Doors (문 앞 노란 줄)
    for x in range(32):
        if x in (0, 31):
            # Brushed stainless threshold end-caps
            c.set(x, 0, steel[4])
            c.set(x, 1, steel[3])
        else:
            # Machined anti-slip ribs every 3px
            rib = (x % 3 == 1)
            c.set(x, 0, yel[5] if not rib else yel[4])
            c.set(x, 1, yel[4] if not rib else yel[2])

    # y=2..4: Machined Stainless-Steel Sliding Door Sill Track (문턱 레일)
    for x in range(32):
        if x in (0, 31):
            c.set(x, 2, steel[3])
            c.set(x, 3, kuro[1])
            c.set(x, 4, steel[2])
        else:
            # Sunlit brushed stainless sill nose (y=2), dark guide slot (y=3), inner rail lip (y=4)
            sheen = cw[5] if (4 <= x <= 11 or 19 <= x <= 25) else steel[6]
            c.set(x, 2, sheen if (x % 4 != 0) else steel[5])
            # Drainage / guide notches along dark track groove
            c.set(x, 3, steel[2] if (x in (8, 15, 16, 23)) else kuro[1])
            c.set(x, 4, steel[5] if x < 20 else steel[4])

    # y=5..6: Recessed Door Header Pocket & Upper Weatherseal Channel
    c.hline(0, 31, 5, kuro[0])
    for x in range(1, 31):
        if x in (15, 16):
            c.set(x, 6, kuro[0])
        else:
            c.set(x, 6, steel[2] if (x % 5 == 0) else kuro[2])
    c.set(0, 6, kuro[0]); c.set(31, 6, kuro[0])

    # Outer Bulkhead Jambs (x=0..1 and x=30..31, y=7..14)
    for y in range(7, 15):
        c.set(0, y, kuro[0])
        c.set(1, y, steel[6] if y < 11 else steel[5])   # sunlit left stainless jamb reveal
        c.set(30, y, steel[3] if y < 11 else steel[2])  # shaded right stainless jamb reveal
        c.set(31, y, kuro[0])

    # Center Black Rubber Finger-Guard Seal (가운데 검은 고무 이음, x=15..16, y=7..14)
    for y in range(7, 15):
        c.set(15, y, kuro[0])
        c.set(16, y, kuro[1] if (y % 2 == 0) else kuro[0])
        # Iconic Tokyo commuter vertical yellow caution stripes flanking the rubber seal!
        c.set(14, y, yel[4] if y < 12 else yel[3])
        c.set(17, y, yel[4] if y < 11 else yel[2])

    # Helper for Left (x=2..13) and Right (x=18..29) Bi-Parting Stainless Door Leaves (y=7..14)
    def draw_door_leaf(lx0: int, lx1: int, wx0: int, wx1: int, is_left: bool) -> None:
        for y in range(7, 15):
            for x in range(lx0, lx1 + 1):
                dx = x - lx0
                # Brushed vertical stainless-steel sheen across door panel
                if dx in (1, 2):
                    col = cw[4] if y < 10 else steel[6]
                elif dx == 0:
                    col = steel[5] if is_left else steel[4]
                elif dx >= (lx1 - lx0 - 1):
                    col = steel[3] if y < 12 else steel[2]
                else:
                    col = steel[5] if (y == 7 and dx < 7) else (steel[4] if ((x + y) % 4 != 0) else steel[3])
                c.set(x, y, col)

        # Subtle commuter line green/silver accent trim along y=8 above window
        c.hline(lx0 + 1, lx1 - 1, 7, steel[5] if is_left else steel[4])
        c.hline(wx0, wx1, 8, grn[3] if is_left else grn[2])

        # Rounded-top Rubber Window Gasket (wx0..wx1, y=9..14, 8px wide)
        for y in range(9, 15):
            c.set(wx0, y, kuro[1])
            c.set(wx1, y, kuro[1])
        c.hline(wx0 + 1, wx1 - 1, 9, kuro[1])
        # Rounded top gasket corners
        c.set(wx0, 9, steel[3])
        c.set(wx1, 9, steel[2])

        # Tinted Commuter Door Glass (wx0+1 .. wx1-1 = 6px wide, y=10..14)
        gx0, gx1 = wx0 + 1, wx1 - 1
        for y in range(10, 15):
            for x in range(gx0, gx1 + 1):
                # Diagonal sky/platform reflection across tinted blue-teal glass
                diag = (x - gx0) + (y - 10)
                if y == 10:
                    col = glass[5] if x < gx0 + 4 else glass[4]
                elif diag in (2, 3):
                    col = glass[6] if diag == 2 else blue[5]
                elif diag < 2:
                    col = blue[4]
                elif diag > 6:
                    col = glass[2]
                else:
                    col = blue[3] if ((x + y) % 2 == 0) else glass[3]
                c.set(x, y, col)

        # Crisp commuter door safety sticker on glass (matching & upgrading legacy decal!)
        c.set(gx0 + 1, 12, white[6])
        c.set(gx0 + 2, 12, yel[4])
        c.set(gx0 + 1, 13, blue[5])

    draw_door_leaf(2, 13, 4, 11, is_left=True)
    draw_door_leaf(18, 29, 20, 27, is_left=False)

    # y=15: Dark bottom structural cutline
    c.hline(0, 31, 15, kuro[0])

    return c.save("jp-ogv2-in-st-car-door-s.png")


# =============================================================================
# 5. jp-ogv2-in-st-car-end.png (16x32, 1x2) - Inter-Car Gangway Sliding Door
# =============================================================================
def gen_st_car_end() -> Path:
    c = Canvas(16, 32)
    steel, kuro, cw = R["steel"], R["kuro"], R["coolwhite"]
    cream, white = R["cream"], R["white"]
    navy, blue, glass = R["navy"], R["blue"], R["glass"]
    yel, org = R["yellow"], R["orange"]

    # --- Outer Gangway Bulkhead Gasket & Recessed Stainless Jamb (x=0..15, y=0..28) ---
    c.hline(0, 15, 0, kuro[0])
    for y in range(1, 29):
        c.set(0, y, kuro[0])
        c.set(15, y, kuro[0])
        # Left outer bulkhead frame & 3/4 sunlit inner reveal (x=1..2)
        c.set(1, y, steel[4] if y < 14 else steel[3])
        c.set(2, y, cw[4] if y < 10 else (steel[6] if y < 20 else steel[5]))
        # Right recessed door-latch channel & shaded jamb (x=13..14)
        c.set(13, y, kuro[1] if y >= 3 else steel[3])
        c.set(14, y, steel[3] if y < 14 else steel[2])

    # Overhead Sliding Door Track Header (y=1..3, x=1..14)
    c.hline(1, 14, 1, steel[3])
    # Tiny car-number plaque on header (x=6..9, y=1)
    c.set(6, 1, cw[5]); c.set(7, 1, navy[2]); c.set(8, 1, cw[5]); c.set(9, 1, steel[5])
    # Sunlit overhead track rail bevel (y=2) & shadow slot (y=3)
    for x in range(2, 14):
        c.set(x, 2, steel[6] if x < 10 else steel[5])
    c.hline(3, 13, 3, kuro[1])

    # --- Brushed Stainless-Steel Gangway Door Leaf (x=3..12, y=4..28) ---
    for y in range(4, 29):
        for x in range(3, 13):
            if y == 24:
                # Recessed horizontal kickplate seam
                col = steel[2] if x < 10 else steel[1]
            elif y >= 25:
                # Heavy-duty lower brushed stainless scuff/kickplate
                if x in (4, 5):
                    col = steel[5]
                elif x < 10:
                    col = steel[4] if (y % 2 == 1) else steel[3]
                else:
                    col = steel[2]
            else:
                # Vertical brushed stainless-steel sheen on upper/mid door leaf
                if x == 3:
                    col = steel[5]
                elif x in (4, 5):
                    col = cw[4] if (y < 18 and x == 4) else steel[6]
                elif x in (6, 7, 8):
                    col = steel[5] if ((x + y) % 5 == 0 and y < 20) else steel[4]
                elif x in (9, 10):
                    col = steel[3] if y > 16 else steel[4]
                else:
                    col = steel[3] if y < 14 else steel[2]
            c.set(x, y, col)

    # Kickplate corner rivets (y=25, y=28)
    c.set(4, 25, cw[5]); c.set(11, 25, steel[4])
    c.set(4, 28, steel[5]); c.set(11, 28, steel[3])

    # --- Upper Window Looking Into Next Car (x=4..11, y=5..15) ---
    # Rounded dark rubber window gasket
    c.rect(4, 5, 11, 15, kuro[0])
    c.set(4, 5, steel[3]); c.set(11, 5, steel[2])
    c.set(4, 15, steel[3]); c.set(11, 15, steel[2])

    # Through-glass view of adjacent carriage (x=5..10, y=6..14):
    # y=6..10: Warm cream interior wall + fluorescent ceiling reflection
    for y in range(6, 11):
        for x in range(5, 11):
            if y == 6 and x in (5, 6, 7):
                col = white[6] if x in (5, 6) else cream[6]  # fluorescent light reflection
            elif y == 10:
                col = cream[2] if x > 8 else cream[3]        # next-car wainscoting rail
            elif x <= 7 and y <= 8:
                col = cream[6] if (x + y) != 13 else white[6]
            elif x >= 9:
                col = cream[4]  # soft bellows shadow on right
            else:
                col = cream[5]
            c.set(x, y, col)

    # y=11..14: Plush blue/indigo commuter longitudinal seat visible in next car
    for x in range(5, 11):
        c.set(x, 11, blue[4] if x < 9 else blue[3])   # sunlit plush moquette seat top
        c.set(x, 12, navy[3] if x < 9 else navy[2])   # cushioned backrest
        c.set(x, 13, blue[3] if x < 8 else navy[2])   # seat cushion plane
        c.set(x, 14, navy[1] if x < 9 else navy[0])   # under-seat shadow

    # Crisp diagonal glass reflection streak across window (reinforcing glass surface!)
    c.set(8, 7, white[6])
    c.set(7, 8, cream[6])
    c.set(6, 11, glass[5])
    c.set(5, 12, blue[4])

    # Tiny gold/amber warning nameplate on left of door below window (x=4..6, y=17)
    c.set(4, 17, yel[4]); c.set(5, 17, yel[3]); c.set(6, 17, org[2])

    # --- Right-Side Recessed Stainless Latch Handle (오른쪽 손잡이, x=10..11, y=18..22) ---
    c.set(10, 18, cw[5]);    c.set(11, 18, steel[5])
    c.set(10, 19, steel[6]); c.set(11, 19, kuro[1])
    c.set(10, 20, cw[5]);    c.set(11, 20, kuro[0])  # deep finger pull cavity
    c.set(10, 21, steel[5]); c.set(11, 21, kuro[0])
    c.set(10, 22, steel[4]); c.set(11, 22, steel[2])

    # --- Grooved Stainless Threshold Sill Plate (아래 문턱, y=29..31, x=0..15) ---
    c.set(0, 29, kuro[0]); c.set(15, 29, kuro[0])
    c.set(0, 30, kuro[0]); c.set(15, 30, kuro[0])
    for x in range(1, 15):
        # Sunlit ribbed stainless threshold nose (y=29) & sill groove (y=30)
        c.set(x, 29, cw[5] if (x < 9 and x % 2 == 1) else (steel[6] if x < 12 else steel[5]))
        c.set(x, 30, steel[3] if (x % 3 == 0) else steel[4])
    # Grounded dark threshold rubber base at y=31
    for x in range(16):
        c.set(x, 31, kuro[1] if (2 <= x <= 13) else kuro[0])

    return c.save("jp-ogv2-in-st-car-end.png")


# =============================================================================
# 6. jp-ogv2-in-st-strap.png (16x32, 1x2) - Overhead Handrail & Hanging Strap
# =============================================================================
def gen_st_strap() -> Path:
    c = Canvas(16, 32)
    steel, kuro, cw, white = R["steel"], R["kuro"], R["coolwhite"], R["white"]
    teal = R["teal"]

    # --- Seamless Horizontal Ceiling Stainless Handrail Pipe (천장 봉, y=0..3, x=0..15) ---
    for x in range(16):
        c.set(x, 0, kuro[1])
        c.set(x, 1, cw[5] if (x % 5 != 4) else steel[6])   # cylindrical top highlight
        c.set(x, 2, steel[4] if (x % 4 != 2) else steel[3])  # brushed pipe lower curve
        c.set(x, 3, kuro[0])

    # --- Metal Pipe-Clamp Collar Centered at x=6..9, y=0..4 ---
    c.set(6, 0, kuro[0]); c.set(9, 0, kuro[0])
    c.set(6, 1, steel[5]); c.set(7, 1, white[6]); c.set(8, 1, cw[5]);    c.set(9, 1, steel[3])
    c.set(6, 2, steel[3]); c.set(7, 2, steel[5]); c.set(8, 2, steel[4]); c.set(9, 2, steel[1])
    c.set(6, 3, kuro[1]);  c.set(7, 3, steel[4]); c.set(8, 3, steel[2]); c.set(9, 3, kuro[0])
    # Metal rivet & strap swivel bracket at y=4
    c.set(6, 4, kuro[1]);  c.set(7, 4, cw[5]);    c.set(8, 4, steel[3]); c.set(9, 4, kuro[1])

    # --- Hanging White PVC-Leather Strap + Green Ad-Clasp (x=6..9, y=5..10) ---
    for y in range(5, 9):
        c.set(6, y, cw[0])                                  # soft slate-tinted left outline
        c.set(7, y, white[6] if y < 8 else white[5])        # sunlit crisp white strap face
        c.set(8, y, white[4] if y < 7 else cw[4])           # subtle cylindrical strap shade
        c.set(9, y, kuro[1])                                # dark right outline

    # Classic Tokyo commuter green strap ad-sleeve / buckle collar (y=9..10)
    c.set(6, 9, kuro[1]);  c.set(7, 9, teal[4]);  c.set(8, 9, teal[2]);  c.set(9, 9, kuro[1])
    c.set(6, 10, kuro[1]); c.set(7, 10, cw[5]);   c.set(8, 10, steel[3]); c.set(9, 10, kuro[1])

    # --- Sculpted Rounded White ABS Tsurikawa Handgrip Ring (아래 둥근 고리, x=4..11, y=11..17) ---
    # Classic rounded-triangle / oval ring with 2x2 transparent finger hole at x=7..8, y=14..15
    K0, K1, K2 = kuro[0], kuro[1], kuro[2]
    C0, C2, C3, C4 = cw[0], cw[2], cw[3], cw[4]
    W5, W6 = white[5], white[6]
    _ = CLEAR

    ring_rows: list[tuple[int, list[tuple[int, int, int, int]]]] = [
        # y=11: upper ring neck joining metal clasp
        (11, [_,  _,  K2, W6, C4, K1, _,  _]),
        # y=12: smooth rounded shoulders flaring outward
        (12, [_,  C0, W6, W6, W5, C3, K1, _]),
        # y=13: upper inner arch framing the finger hole
        (13, [C0, W6, W5, K2, K1, W5, C3, K1]),
        # y=14: rounded side bars around 2x2 transparent center hole
        (14, [C0, W6, C4, _,  _,  W5, C3, K1]),
        # y=15: lower side bars around 2x2 transparent center hole
        (15, [K2, W5, C3, _,  _,  W5, C2, K1]),
        # y=16: plump comfortable bottom grip bar catching top-left light
        (16, [_,  K2, W5, W6, W5, C3, K1, _]),
        # y=17: smooth rounded bottom outline (NO floor shadow below!)
        (17, [_,  _,  K1, K1, K0, K1, _,  _]),
    ]
    for ry, cols in ring_rows:
        for dx, col in enumerate(cols):
            if col is not CLEAR:
                c.set(4 + dx, ry, col)

    # y=18..31 intentionally left 100% CLEAR ("그림자 없음")
    return c.save("jp-ogv2-in-st-strap.png")


def main() -> None:
    outputs = [
        gen_shoji_window(),
        gen_slippers(),
        gen_st_edge(),
        gen_st_car_door_s(),
        gen_st_car_end(),
        gen_st_strap(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
