#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c34_interior_final9.

Generates the final 9 classic JRPG fantasy dungeon, ship & hall 3/4 top-down
remake sprites (`atlas_biome_interior`):
  1. ai-ogv2-arena-fence-3.png  (48x32, 3x2) - 3-tile gladiator arena timber & iron palisade railing
  2. ai-ogv2-archery-target.png (16x32, 1x2) - Coiled-straw bullseye archery target on A-frame stand w/ 2 arrows
  3. ai-ogv2-blackboard.png     (32x32, 2x2) - Academy oak-framed slate-green chalkboard w/ chalk tray & diagrams
  4. ai-ogv2-cannon-north.png   (16x32, 1x2) - Galleon cast-iron naval cannon pointing NORTH on wheeled oak carriage
  5. ai-ogv2-cask-rack.png      (32x32, 2x2) - Tavern cellar double timber cradle rack w/ twin oak casks & brass spigots
  6. ai-ogv2-gate-winch.png     (16x32, 1x2) - Castle portcullis oak-and-iron chain drum windlass w/ gear & crank
  7. ai-ogv2-kitchen-sink.png   (16x32, 1x2) - Cottage stone washbasin w/ aqua water, brass pump faucet, soap & oak cabinet
  8. ai-ogv2-leaf-lantern.png   (16x16, 1x1) - Enchanted elven curling-leaf fairy lantern w/ glowing golden-cream orb
  9. ai-ogv2-steam-vent.png     (16x32, 1x2) - Riveted cast-iron floor steam grate w/ volumetric billowing steam plume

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
            self.px[x, y] = R["ink"][0] if core else R["pavement"][0]

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. ai-ogv2-arena-fence-3.png (48x32, 3x2)
# Sturdy 3/4 medieval gladiator arena timber palisade railing (3 tiles wide)
# =============================================================================
def gen_arena_fence_3() -> Path:
    c = Canvas(48, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    kuro, steel = R["kuro"], R["steel"]

    # --- 1) Three Palisade Picket Bays (recessed between the 4 heavy posts) ---
    # Bays: Left (x=7..14), Center (x=20..27), Right (x=33..40), y=15..27
    for bx0, bx1 in ((7, 14), (20, 27), (33, 40)):
        for x in range(bx0, bx1 + 1):
            offset = (x - bx0) % 4
            # Stout vertical timber pickets with dark grooves between planks
            for y in range(15, 28):
                if y == 27:
                    c.set(x, y, dw[0])
                elif offset == 3:
                    # Deep vertical groove between stout palisade planks
                    c.set(x, y, dw[1] if y < 25 else dw[0])
                elif offset == 0:
                    c.set(x, y, ced[4] if y < 23 else wood[5])
                elif offset == 1:
                    c.set(x, y, wood[5] if y < 24 else wood[4])
                else:
                    c.set(x, y, wood[3] if y < 24 else wood[2])

    # --- 2) Beveled 3/4 Wooden Top Rail Spanning All 3 Tiles (x=1..46, y=9..15) ---
    c.hline(2, 45, 9, dw[0])  # dark umber rear top outline (zero #000000)
    for y in range(10, 15):
        c.set(1, y, dw[0])
        c.set(46, y, dw[0])
        for x in range(2, 46):
            if y == 10:
                # Sunlit north-top bevel of thick rail
                col = ced[6] if x < 34 else ced[5]
            elif y == 11:
                # Broad 3/4 top planar face of wooden rail
                col = ced[5] if (x + y) % 7 != 0 else wood[6]
            elif y == 12:
                # Front-top bullnose ridge catch-light!
                col = ced[6] if x < 30 else ced[5]
            elif y == 13:
                # Vertical front face of top rail
                col = wood[5] if x < 32 else wood[4]
            else:
                # Shaded lower lip of top rail
                col = wood[3] if x < 28 else dw[3]
            c.set(x, y, col)
    c.hline(2, 45, 15, dw[0])  # crisp overhang shadow cast onto palisade pickets

    # Battle scars / axe chips on the top rail (bay 1 & bay 3)
    c.set(10, 10, dw[1]); c.set(11, 10, dw[2]); c.set(11, 11, wood[3]); c.set(12, 11, ced[6])
    c.set(36, 11, dw[2]); c.set(37, 11, wood[3]); c.set(37, 12, ced[6])

    # --- 3) Stout Iron-Banded Horizontal Crossbeam (y=19..22 across all 3 bays) ---
    for bx0, bx1 in ((7, 14), (20, 27), (33, 40)):
        c.hline(bx0, bx1, 19, ced[5])     # 3/4 top catch-light on crossbeam
        c.hline(bx0, bx1, 20, kuro[3])    # heavy forged iron strap band
        c.hline(bx0, bx1, 21, kuro[2])    # shaded lower iron band
        c.hline(bx0, bx1, 22, dw[0])      # underside shadow
        # Gleaming steel rivets along crossbeam iron strap
        for rx in (bx0 + 1, bx0 + 4, bx1 - 1):
            c.set(rx, 20, steel[5])

    # Diagonal gladiator weapon slash across center bay pickets (x=22..25, y=16..18)
    c.set(22, 16, dw[0]); c.set(23, 17, dw[0]); c.set(24, 18, dw[1])
    c.set(23, 16, ced[6]); c.set(24, 17, ced[5])  # fresh splinter catch-light

    # --- 4) Four Squared 3/4 Timber Posts w/ Visible Top Caps & Iron Collars ---
    # Outer corner posts are 6px wide (x=1..6, x=41..46) rising to y=6;
    # Inner divider posts are 5px wide (x=15..19, x=28..32) rising to y=7.
    posts = (
        (1, 6, 6, True),
        (15, 19, 7, False),
        (28, 32, 7, False),
        (41, 46, 6, True),
    )
    for px0, px1, py_top, is_corner in posts:
        # Squared 3/4 Post Top Cap (py_top .. py_top+4) viewed from above!
        c.hline(px0 + 1, px1 - 1, py_top, dw[0])
        for y in range(py_top + 1, py_top + 4):
            c.set(px0, y, dw[0])
            c.set(px1, y, dw[0])
            for x in range(px0 + 1, px1):
                if y == py_top + 1:
                    col = ced[6] if x < px1 - 1 else ced[5]
                elif y == py_top + 3:
                    col = ced[6]  # crisp front-top bevel of squared post cap
                else:
                    # Subtle squared end-grain heartwood center
                    is_core = (px0 + 2 <= x <= px1 - 2)
                    col = wood[5] if is_core else ced[5]
                c.set(x, y, col)

        # Forged iron cap collar strap right below post top (y = py_top + 4 .. py_top + 5)
        cy = py_top + 4
        c.set(px0, cy, kuro[0]); c.set(px1, cy, kuro[0])
        c.hline(px0 + 1, px1 - 1, cy, kuro[4])
        c.set(px0 + 1, cy, steel[6])  # bright corner iron glint
        c.set(px1 - 1, cy, steel[4])
        c.hline(px0, px1, cy + 1, dw[0])

        # Vertical squared post shaft (cy + 2 .. 28) projecting 1px forward of bays
        for y in range(cy + 2, 28):
            c.set(px0, y, dw[0])
            c.set(px1, y, dw[0])
            for x in range(px0 + 1, px1):
                if x == px0 + 1:
                    col = ced[5] if y < 22 else ced[4]  # sunlit left post face
                elif x == px1 - 1:
                    col = wood[2]                       # shaded right post edge
                elif x == px0 + 2:
                    col = wood[6] if y < 20 else wood[5]
                else:
                    col = wood[4] if y < 23 else wood[3]
                c.set(x, y, col)

        # Heavy iron clamping band at mid-height (y=20..21) & iron base shoe (y=26..28)
        for by in (20, 21):
            c.set(px0, by, kuro[0]); c.set(px1, by, kuro[0])
            c.hline(px0 + 1, px1 - 1, by, kuro[3] if by == 20 else kuro[2])
            c.set(px0 + 1, 20, steel[5])

        # Forged iron base boot anchoring post to arena floor (y=26..28)
        c.set(px0, 26, kuro[0]); c.set(px1, 26, kuro[0])
        c.hline(px0 + 1, px1 - 1, 26, steel[4] if is_corner else kuro[4])
        c.set(px0, 27, kuro[0]); c.set(px1, 27, kuro[0])
        c.hline(px0 + 1, px1 - 1, 27, kuro[2])
        c.hline(px0, px1, 28, kuro[0])

    # Battle notch scar on Post 1 shaft
    c.set(16, 16, dw[1]); c.set(17, 16, ced[6]); c.set(17, 17, dw[2])

    # --- 5) Grounded Arena Floor Contact Shadow (y=28..30 + right cast x=46..47) ---
    for x in range(1, 47):
        c.shadow(x, 28, core=True)
        c.shadow(x, 29, core=(2 <= x <= 45))
    for x in range(2, 46):
        c.shadow(x, 30, core=(x in (3, 4, 5, 16, 17, 18, 29, 30, 31, 42, 43, 44)))
    for y in range(22, 29):
        c.shadow(46, y, core=(y >= 25))
        if y >= 25:
            c.shadow(47, y, core=False)

    return c.save("ai-ogv2-arena-fence-3.png")


# =============================================================================
# 2. ai-ogv2-archery-target.png (16x32, 1x2)
# 3/4 coiled-straw bullseye target on tilted wooden A-frame easel w/ 2 arrows
# =============================================================================
def gen_archery_target() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    straw, crm, wht = R["straw"], R["cream"], R["white"]
    red, yel, org = R["red"], R["yellow"], R["orange"]
    steel = R["steel"]

    # --- 1) Wooden A-Frame Easel Apex (y=1..4) & Lower Tripod Legs (y=20..29) ---
    # Crossed oak easel top peeking above straw disc (x=6..9, y=1..4)
    c.set(6, 1, dw[0]); c.set(9, 1, dw[0])
    c.set(6, 2, ced[5]); c.set(7, 2, dw[0]); c.set(8, 2, dw[0]); c.set(9, 2, wood[4])
    c.hline(6, 9, 3, wood[5])
    c.set(7, 3, steel[5])  # iron pivot bolt at easel apex
    c.set(5, 3, dw[0]); c.set(10, 3, dw[0])

    # Rear angled tripod strut visible in 3/4 behind center (x=8..10, y=22..27)
    for ry, rx in ((22, 8), (23, 8), (24, 9), (25, 9), (26, 9), (27, 10)):
        c.set(rx, ry, dw[2])
        c.set(rx + 1, ry, dw[0])

    # Left & Right splayed A-frame legs emerging beneath target (y=21..29)
    for y in range(21, 30):
        lx = 3 if y < 25 else 2
        rx = 11 if y < 25 else 12
        # Left leg (sunlit oak)
        c.set(lx - 1, y, dw[0])
        c.set(lx, y, ced[5] if y < 26 else wood[5])
        c.set(lx + 1, y, wood[3] if y < 28 else dw[0])
        if y < 28:
            c.set(lx + 2, y, dw[0])
        # Right leg (shaded oak)
        c.set(rx - 1, y, dw[0])
        c.set(rx, y, wood[5] if y < 26 else wood[4])
        c.set(rx + 1, y, wood[2] if y < 28 else dw[0])
        if y < 28:
            c.set(rx + 2, y, dw[0])
    c.hline(1, 3, 29, dw[0])
    c.hline(11, 13, 29, dw[0])

    # Horizontal easel cross-brace bar (x=3..12, y=24..25)
    c.hline(4, 11, 24, wood[5])
    c.hline(4, 11, 25, dw[1])

    # --- 2) Thick Golden Coiled-Straw Disc w/ 3/4 Side/Top Rim Depth (y=4..21) ---
    # Visible 3/4 cylindrical straw thickness on top-right/north-east (x=2..14, y=4..20)
    for y in range(4, 21):
        dy = (y - 12.0) / 8.0
        for x in range(1, 15):
            # Back/side 3/4 straw cylinder offset (+1.3px right, -1.2px up)
            dx_back = (x - 8.3) / 6.0
            dy_back = (y - 11.2) / 7.6
            r_back = dx_back * dx_back + dy_back * dy_back

            # Front painted bullseye face centered at (7.0, 12.6)
            dx = (x - 7.0) / 5.7
            dy_f = (y - 12.6) / 7.2
            r_front = dx * dx + dy_f * dy_f

            if r_front <= 1.0:
                # Concentric bullseye target face:
                # outer straw rim -> cream -> crimson -> cream -> gold bullseye
                if r_front > 0.84:
                    col = straw[0] if (y > 18 or x == 1) else (straw[4] if x + y < 20 else straw[2])
                elif r_front > 0.56:
                    # Outer painted cream ring
                    col = crm[6] if (x + y < 19) else (crm[5] if y < 17 else crm[3])
                elif r_front > 0.30:
                    # Bold crimson middle ring
                    col = red[4] if (x < 7 and y < 12) else (red[3] if y < 15 else red[2])
                elif r_front > 0.11:
                    # Inner cream ring
                    col = wht[6] if (x <= 7 and y <= 12) else crm[5]
                else:
                    # Center golden bullseye!
                    col = yel[5] if (x <= 7 and y <= 12) else yel[3]
                c.set(x, y, col)
            elif r_back <= 1.02:
                # 3/4 Coiled-straw cylindrical edge thickness visible along top & right!
                if r_back > 0.84 or y == 4 or x == 14:
                    col = straw[0] if y > 13 else dw[1]  # warm dark straw-umber outline
                else:
                    # Coiled golden-straw rope bands with binding stitches
                    coil = (x + y) % 3
                    if y < 9:
                        col = straw[5] if coil == 0 else (straw[4] if coil == 1 else straw[3])
                    elif y < 15:
                        col = straw[4] if coil == 0 else straw[2]
                    else:
                        col = straw[2] if coil == 0 else straw[1]
                c.set(x, y, col)

    # Pinpoint center bullseye dot
    c.set(7, 13, org[3])

    # Supporting wooden target ledge shelf right under straw disc (x=2..13, y=20..21)
    c.set(1, 20, dw[0]); c.set(13, 20, dw[0])
    c.hline(2, 9, 20, ced[6])
    c.hline(10, 12, 20, ced[4])
    c.hline(1, 13, 21, dw[0])
    c.hline(2, 12, 21, wood[3])

    # --- 3) Two Feathered Arrows Embedded at a Crisp 3/4 Angle ---
    # Arrow 1: Dead-center bullseye hit at (7, 12) angling out up-right to (14, 7)
    c.set(7, 12, dw[0])               # embedded iron arrowhead socket
    c.set(8, 11, wood[5]); c.set(8, 12, red[1])   # shaft + cast shadow on target
    c.set(9, 10, ced[5]);  c.set(9, 11, crm[2])
    c.set(10, 9, wood[5]); c.set(10, 10, crm[2])
    c.set(11, 8, ced[5])
    # Scarlet & snow-white arrow fletching feathers at (12..14, 6..8)
    c.set(12, 7, wht[6]); c.set(12, 8, red[4])
    c.set(13, 6, wht[6]); c.set(13, 7, crm[5]); c.set(13, 8, red[3])
    c.set(14, 6, red[4]); c.set(14, 7, dw[1])

    # Arrow 2: Second shot embedded in lower-left crimson ring (5, 15) -> (10, 12)
    c.set(5, 15, dw[0])
    c.set(6, 14, ced[5]); c.set(6, 15, red[1])
    c.set(7, 14, wood[4])
    c.set(8, 13, ced[5])
    c.set(9, 12, wht[6]); c.set(9, 13, yel[4])
    c.set(10, 11, wht[6]); c.set(10, 12, yel[5])

    # --- 4) Soft Ground Contact Shadow (y=27..30) ---
    for x in range(2, 14):
        c.shadow(x, 28, core=(x in (2, 3, 4, 8, 9, 10, 11, 12)))
        c.shadow(x, 29, core=(x in (2, 3, 11, 12)))
    for x in (2, 3, 4, 11, 12, 13):
        c.shadow(x, 30, core=False)

    return c.save("ai-ogv2-archery-target.png")


# =============================================================================
# 3. ai-ogv2-blackboard.png (32x32, 2x2)
# Classic academy beveled oak classroom chalkboard w/ chalk diagrams & tray
# =============================================================================
def gen_blackboard() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    mid, wht, crm = R["midori"], R["white"], R["cream"]
    yel, pnk, kuro = R["yellow"], R["pink"], R["kuro"]

    # --- 1) Beveled 3/4 Warm Oak Top Frame Molding (x=2..29, y=2..6) ---
    c.hline(3, 28, 2, dw[0])
    for y in (3, 4, 5):
        c.set(2, y, dw[0])
        c.set(29, y, dw[0])
        for x in range(3, 29):
            if x in (3, 4, 27, 28) and y in (3, 4):
                # Brass corner reinforcement clasps on academy frame
                col = yel[5] if (x in (3, 27) and y == 3) else yel[3]
            elif y == 3:
                col = ced[6] if x < 20 else ced[5]  # sunlit 3/4 top plane
            elif y == 4:
                col = ced[5] if x < 18 else wood[6]
            else:
                col = wood[5] if x < 19 else wood[4]  # front frame bevel
            c.set(x, y, col)
    c.hline(4, 27, 6, dw[0])  # crisp overhang shadow onto slate board

    # --- 2) Side Oak Frame Stiles & Dusty Slate-Green Chalkboard (y=6..19) ---
    for y in range(6, 20):
        # Left oak stile (x=2..4)
        c.set(2, y, dw[0])
        c.set(3, y, ced[5] if y < 15 else wood[6])
        c.set(4, y, wood[4])
        # Right oak stile (x=27..29)
        c.set(27, y, dw[2])
        c.set(28, y, wood[4] if y < 14 else wood[3])
        c.set(29, y, dw[0])

    # Deep dusty slate-green chalkboard surface (x=5..26, y=7..19)
    for y in range(7, 20):
        for x in range(5, 27):
            if y == 7 or x == 5:
                col = mid[0]  # recessed inner frame shadow groove (#12222c)
            elif 9 <= x <= 14 and 9 <= y <= 15 and (x + y) % 2 == 0:
                col = mid[2]  # subtle dusty chalk-wiped cloud on left
            elif 17 <= x <= 23 and 10 <= y <= 14 and (x * 3 + y) % 4 == 0:
                col = mid[2]  # subtle erased smudge patch on right
            elif x + y < 22:
                col = mid[2] if (x + y) % 5 == 0 else mid[1]
            else:
                col = mid[1] if x < 22 else mid[0]
            c.set(x, y, col)

    # Chalk Diagram Left: Geometric arcane circle/triangle & axis (x=7..13, y=9..16)
    for cx, cy, ccol in (
        (10, 9, wht[5]),
        (9, 10, mid[7]), (11, 10, mid[6]),
        (8, 11, mid[6]), (10, 11, yel[4]), (12, 11, mid[6]),
        (8, 12, mid[7]), (12, 12, mid[5]),
        (7, 13, wht[5]), (8, 13, mid[6]), (9, 13, mid[7]), (10, 13, mid[6]), (11, 13, mid[7]), (12, 13, mid[6]), (13, 13, wht[4]),
        (9, 15, mid[5]), (11, 15, mid[5]),
    ):
        c.set(cx, cy, ccol)

    # Chalk Notes Right: Neat pixel-handwriting headings & bullet lines (x=16..25, y=9..16)
    c.set(16, 9, yel[5]); c.set(17, 9, yel[4])  # highlighted yellow chalk bullet
    for x in (19, 20, 22, 23, 24):
        c.set(x, 9, wht[5] if x < 23 else mid[7])
    for x in (16, 17, 18, 20, 21, 23, 24):
        c.set(x, 11, mid[7] if x % 2 == 0 else mid[5])
    for x in (16, 17, 19, 20, 21, 22):
        c.set(x, 13, mid[6] if x < 20 else mid[4])
    c.set(16, 15, pnk[4])  # coral-pink chalk mark
    for x in (18, 19, 21, 22, 23):
        c.set(x, 15, mid[7] if x in (18, 21) else mid[5])

    # --- 3) Protruding 3/4 Lower Wooden Chalk Tray w/ Chalk & Felt Eraser (y=20..23) ---
    c.set(1, 20, dw[0]); c.set(30, 20, dw[0])
    c.hline(2, 29, 20, wood[3])  # inner recessed chalk trough
    c.set(1, 21, dw[0]); c.set(30, 21, dw[0])
    c.hline(2, 20, 21, ced[6])   # sunlit 3/4 protruding front lip of chalk tray
    c.hline(21, 29, 21, ced[5])
    c.set(1, 22, dw[0]); c.set(30, 22, dw[0])
    c.hline(2, 19, 22, wood[5])
    c.hline(20, 29, 22, wood[3])
    c.hline(1, 30, 23, dw[0])

    # Props resting in Chalk Tray:
    # White chalk sticks (x=7..9 & x=11..12, y=20) + yellow chalk piece (x=14..15, y=20)
    c.set(7, 20, wht[6]); c.set(8, 20, wht[6]); c.set(9, 20, wht[4])
    c.set(11, 20, wht[5]); c.set(12, 20, crm[5])
    c.set(14, 20, yel[5]); c.set(15, 20, yel[4])

    # Classic wooden-backed felt chalkboard eraser (x=20..24, y=18..20)
    c.hline(20, 24, 18, cha[6])   # warm polished wood handle top
    c.hline(20, 24, 19, cha[4])   # wood handle side
    c.hline(20, 24, 20, kuro[2])  # dark felt pad dusted with chalk
    c.set(21, 20, wht[3]); c.set(23, 20, kuro[4])  # chalk dust on felt bottom

    # --- 4) Sturdy Trestle Easel Uprights, Stretcher Bar & Splayed Feet (y=24..29) ---
    # Lower horizontal stretcher shelf bar (x=6..25, y=26..27)
    c.hline(6, 25, 26, ced[4])
    c.hline(6, 25, 27, dw[0])

    # Left T-foot upright (x=3..6, y=24..28; splayed foot x=2..7, y=28..29)
    for y in range(24, 29):
        c.set(3, y, dw[0])
        c.set(4, y, ced[5])
        c.set(5, y, wood[4])
        c.set(6, y, dw[0])
    c.set(2, 28, dw[0]); c.set(3, 28, ced[6]); c.set(6, 28, wood[3]); c.set(7, 28, dw[0])
    c.hline(2, 7, 29, dw[0])

    # Right T-foot upright (x=25..28, y=24..28; splayed foot x=24..29, y=28..29)
    for y in range(24, 29):
        c.set(25, y, dw[0])
        c.set(26, y, wood[5])
        c.set(27, y, wood[3])
        c.set(28, y, dw[0])
    c.set(24, 28, dw[0]); c.set(25, 28, ced[4]); c.set(28, 28, wood[2]); c.set(29, 28, dw[0])
    c.hline(24, 29, 29, dw[0])

    # --- 5) Subtle Floor Contact Shadow (y=28..30 + right cast x=30) ---
    for x in range(2, 30):
        c.shadow(x, 28, core=(8 <= x <= 23))
        c.shadow(x, 29, core=(3 <= x <= 28))
    for x in range(3, 29):
        if x <= 8 or x >= 23:
            c.shadow(x, 30, core=False)
    for y in range(21, 30):
        c.shadow(30, y, core=(y >= 26))

    return c.save("ai-ogv2-blackboard.png")


# =============================================================================
# 4. ai-ogv2-cannon-north.png (16x32, 1x2)
# Pirate-galleon 3/4 cast-iron naval cannon pointing NORTH on wheeled carriage
# =============================================================================
def gen_cannon_north() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    kuro, steel, ink = R["kuro"], R["steel"], R["ink"]
    yel, straw = R["yellow"], R["straw"]

    # --- 1) Stepped Oak Wheeled Gun Carriage & Iron Trucks (x=1..14, y=9..27) ---
    # Four iron-shod wooden naval carriage trucks (wheels) at front (y=11..15) & rear (y=21..25)
    for wy0, wy1 in ((11, 15), (21, 25)):
        for y in range(wy0, wy1 + 1):
            # Left wheel (x=1..2)
            c.set(1, y, dw[0] if y in (wy0, wy1) else wood[4])
            c.set(2, y, kuro[0])
            # Right wheel (x=13..14)
            c.set(13, y, kuro[0])
            c.set(14, y, dw[0] if y in (wy0, wy1) else wood[2])
        # Steel axle pins
        c.set(1, wy0 + 2, steel[5])
        c.set(14, wy0 + 2, steel[4])

    # Stepped heavy oak carriage cheeks (Left x=2..4, Right x=11..13, y=9..26)
    for y in range(9, 27):
        # Classic naval stepped carriage profile: widens/steps toward rear trail
        if y == 9:
            c.hline(3, 4, y, dw[0])
            c.hline(11, 12, y, dw[0])
        elif y == 26:
            c.hline(2, 13, y, dw[0])
        else:
            c.set(2, y, dw[0])
            c.set(13, y, dw[0])
            # Sunlit 3/4 stepped top ledges on cheeks at y=10, y=16, y=21
            if y in (10, 16, 21):
                c.set(3, y, ced[6]); c.set(4, y, ced[5])
                c.set(11, y, ced[5]); c.set(12, y, ced[4])
            else:
                c.set(3, y, ced[4] if y < 19 else wood[5])
                c.set(4, y, wood[4])
                c.set(11, y, wood[4])
                c.set(12, y, wood[2])

    # Rear oak carriage transom bed & quoin wedge beneath breech (x=4..11, y=20..25)
    for y in range(20, 26):
        for x in range(4, 12):
            if y == 25:
                c.set(x, y, wood[3] if x < 9 else wood[2])
            elif y == 24:
                c.set(x, y, ced[5] if x < 9 else wood[5])  # sunlit rear trail step
            else:
                c.set(x, y, dw[2])
    # Iron eyebolts on rear carriage cheeks
    c.set(3, 24, steel[5]); c.set(12, 24, steel[4])

    # --- 2) Foreshortened Cast-Iron Tapered Barrel Pointing NORTH (y=2..23) ---
    # Heavy iron trunnions resting in carriage cheeks at y=13..14
    c.set(3, 13, steel[5]); c.set(3, 14, kuro[2])
    c.set(12, 13, steel[4]); c.set(12, 14, kuro[1])

    # Flared Muzzle at North (x=5..10, y=2..5)
    c.hline(6, 9, 2, kuro[0])
    c.set(7, 2, ink[0]); c.set(8, 2, ink[0])  # dark north gun-bore mouth!
    c.set(5, 3, kuro[0]); c.set(6, 3, steel[6]); c.set(7, 3, steel[4]); c.set(8, 3, kuro[4]); c.set(9, 3, kuro[2]); c.set(10, 3, kuro[0])
    c.set(5, 4, kuro[0]); c.set(6, 4, steel[4]); c.set(7, 4, kuro[4]); c.set(8, 4, kuro[3]); c.set(9, 4, kuro[1]); c.set(10, 4, kuro[0])

    # Gleaming Brass Muzzle Astragal Band (y=5)
    c.set(5, 5, kuro[0]); c.set(6, 5, yel[5]); c.set(7, 5, yel[4]); c.set(8, 5, yel[3]); c.set(9, 5, yel[1]); c.set(10, 5, kuro[0])

    # Forward Barrel Chase (x=5..10, y=6..11)
    for y in range(6, 12):
        c.set(5, y, kuro[0])
        c.set(6, y, steel[5] if y < 10 else steel[6])  # crisp cylindrical highlight ridge
        c.set(7, y, kuro[5])
        c.set(8, y, kuro[4])
        c.set(9, y, kuro[2])
        c.set(10, y, kuro[0])

    # Middle Brass Reinforce Ring (x=4..11, y=12)
    c.set(4, 12, kuro[0])
    c.set(5, 12, yel[5]); c.set(6, 12, yel[5]); c.set(7, 12, yel[4])
    c.set(8, 12, yel[3]); c.set(9, 12, yel[2]); c.set(10, 12, yel[1])
    c.set(11, 12, kuro[0])

    # Thicker Breech Reinforce Section Viewed from Above/Behind (x=4..11, y=13..19)
    for y in range(13, 20):
        c.set(4, y, kuro[0])
        c.set(5, y, steel[4] if y < 18 else kuro[4])
        c.set(6, y, steel[6] if y in (14, 15, 16) else steel[5])
        c.set(7, y, kuro[5] if y < 19 else steel[4])
        c.set(8, y, kuro[4] if y < 19 else kuro[3])
        c.set(9, y, kuro[3] if y < 18 else kuro[2])
        c.set(10, y, kuro[1])
        c.set(11, y, kuro[0])

    # Brass Touchhole (Vent) Patch on Upper Breech (y=17..18)
    c.set(7, 17, yel[5]); c.set(8, 17, yel[3])
    c.set(7, 18, ink[0]); c.set(8, 18, yel[2])  # crisp touchhole vent pinpoint!

    # Brass Base-of-Breech Ring (y=19) & Rounded Cascabel Pommel (y=20..23)
    c.set(5, 19, yel[4]); c.set(6, 19, yel[5]); c.set(7, 19, yel[4]); c.set(8, 19, yel[3]); c.set(9, 19, yel[2]); c.set(10, 19, yel[1])
    c.set(5, 20, kuro[0]); c.set(6, 20, steel[4]); c.set(7, 20, kuro[4]); c.set(8, 20, kuro[3]); c.set(9, 20, kuro[1]); c.set(10, 20, kuro[0])
    c.hline(6, 9, 21, kuro[0])
    # Cascabel button knob protruding south (x=6..9, y=21..23)
    c.set(6, 21, kuro[0]); c.set(7, 21, steel[6]); c.set(8, 21, kuro[4]); c.set(9, 21, kuro[0])
    c.set(6, 22, kuro[0]); c.set(7, 22, kuro[4]);  c.set(8, 22, kuro[2]); c.set(9, 22, kuro[0])
    c.hline(7, 8, 23, kuro[0])

    # --- 3) Coiled Hemp Recoil Breeching Rope on Deck Behind Carriage (y=23..29) ---
    # Rope leading from cascabel (8, 23) into a neat spiral deck coil (x=8..14, y=25..29)
    c.set(8, 23, straw[4]); c.set(9, 24, straw[4]); c.set(10, 25, straw[3])
    coil_px = (
        (9, 26, straw[4]), (10, 26, straw[5]), (11, 26, straw[5]), (12, 26, straw[3]), (13, 26, straw[0]),
        (8, 27, straw[0]), (9, 27, straw[5]), (10, 27, straw[2]), (11, 27, straw[1]), (12, 27, straw[4]), (13, 27, straw[2]), (14, 27, straw[0]),
        (8, 28, straw[0]), (9, 28, straw[3]), (10, 28, straw[4]), (11, 28, straw[4]), (12, 28, straw[2]), (13, 28, straw[0]),
        (9, 29, straw[0]), (10, 29, straw[0]), (11, 29, straw[0]), (12, 29, straw[0]),
    )
    for rx, ry, rcol in coil_px:
        c.set(rx, ry, rcol)

    # --- 4) Floor Contact Shadow (y=26..30) ---
    for y in range(26, 30):
        for x in range(2, 15):
            c.shadow(x, y, core=(y <= 28 and 3 <= x <= 13))
    for x in range(4, 13):
        c.shadow(x, 30, core=False)

    return c.save("ai-ogv2-cannon-north.png")


# =============================================================================
# 5. ai-ogv2-cask-rack.png (32x32, 2x2)
# Tavern cellar double timber cradle rack holding two horizontal oak casks
# =============================================================================
def gen_cask_rack() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    kuro, steel, ink = R["kuro"], R["steel"], R["ink"]
    yel, org, red, wht = R["yellow"], R["orange"], R["red"], R["white"]

    # Deep recessed shadow cavity beneath the timber rack trestle (x=5..26, y=25..28)
    c.rect(5, 25, 26, 28, ink[0])
    # Rear lower wooden cross-stretcher bar connecting legs (x=5..26, y=26..27)
    c.hline(5, 26, 26, wood[2])
    c.hline(5, 26, 27, dw[0])

    # --- 1) Two Plump Horizontal 3/4 Oak Casks Side by Side ---
    # Left Cask: x=3..15 (center x=9); Right Cask: x=16..28 (center x=22)
    for idx, x0 in enumerate((3, 16)):
        cx = x0 + 6  # 9 and 22

        # A) Curved 3/4 Top Barrel Belly Staves & Twin Forged Iron Hoops (y=4..14)
        for y in range(4, 15):
            # Subtle barrel bilge taper at rear (y=4..5)
            inset = 1 if y in (4, 5) else 0
            lx = x0 + inset
            rx = x0 + 12 - inset

            if y == 4:
                c.hline(lx + 1, rx - 1, y, dw[0])
                continue

            c.set(lx, y, dw[0])
            c.set(rx, y, dw[0])

            is_hoop = y in (6, 7, 12, 13)
            for x in range(lx + 1, rx):
                dx = x - cx  # -5 .. +5 across cylindrical barrel top
                if is_hoop:
                    # Forged iron barrel hoop curving across staves
                    if (y in (6, 12)) and dx in (-2, 2):
                        col = steel[6] if dx == -2 else steel[4]  # iron hoop rivets
                    elif dx <= -3:
                        col = kuro[3]
                    elif dx <= 0:
                        col = steel[4] if y in (6, 12) else kuro[4]
                    elif dx <= 3:
                        col = kuro[3] if y in (6, 12) else kuro[2]
                    else:
                        col = kuro[1]
                else:
                    # Curved longitudinal oak barrel staves with stave seams
                    if dx in (-3, 0, 3) and y in (8, 10):
                        col = wood[3]  # subtle stave plank seam
                    elif dx <= -4:
                        col = wood[4]
                    elif dx <= -1:
                        col = ced[6] if (dx == -2 and y < 11) else ced[5]  # sunlit barrel crown!
                    elif dx <= 1:
                        col = wood[6]
                    elif dx <= 3:
                        col = wood[5] if y < 11 else wood[4]
                    else:
                        col = wood[3]
                c.set(x, y, col)

        # Top wooden air-bung stopper on barrel belly at (cx, 9)
        c.set(cx, 9, dw[1]); c.set(cx, 8, ced[6])

        # B) Circular Recessed Front Oak Barrel Head (x=x0..x0+12, y=14..23)
        for y in range(14, 24):
            dy = y - 18.5
            for x in range(x0, x0 + 13):
                dx = x - cx
                r2 = (dx / 6.1) ** 2 + (dy / 4.8) ** 2
                if r2 <= 1.05:
                    if r2 > 0.76:
                        # Beveled outer oak chime rim around front barrel head
                        if y >= 23 or x in (x0, x0 + 12):
                            col = dw[0]
                        elif dx + dy < -1.5:
                            col = ced[6]
                        elif dx + dy < 2.0:
                            col = ced[4]
                        else:
                            col = wood[3]
                    else:
                        # Sunken flat circular oak head planks
                        if dy < -2.2 or dx < -3.2:
                            col = dw[2]  # recessed inner chime shadow!
                        elif x in (cx - 2, cx + 2):
                            col = wood[3]  # vertical head-plank seam
                        elif dx + dy < 0.5:
                            col = cha[5]
                        else:
                            col = wood[4]
                    c.set(x, y, col)

    # --- 2) Heavy Notched Double Timber Cradle Rack & 3 Trestle Legs (y=19..29) ---
    # Three stout vertical cradle uprights cradling the casks:
    # Left (x=1..4), Center shared saddle post (x=14..17), Right (x=27..30)
    pillars = ((1, 4), (14, 17), (27, 30))
    for px0, px1 in pillars:
        c.hline(px0 + 1, px1 - 1, 18, dw[0])
        c.set(px0, 19, dw[0]); c.set(px1, 19, dw[0])
        c.hline(px0 + 1, px1 - 1, 19, ced[6] if px0 < 20 else ced[5])  # 3/4 saddle post cap
        for y in range(20, 29):
            c.set(px0, y, dw[0])
            c.set(px1, y, dw[0])
            c.set(px0 + 1, y, ced[5] if y < 25 else wood[5])
            c.set(px0 + 2, y, wood[4] if px0 < 20 else wood[3])
        c.hline(px0, px1, 29, dw[0])
        # Forged iron corner bracket bolt on each upright
        c.set(px0 + 1, 23, steel[5]); c.set(px0 + 2, 23, kuro[3])

    # Continuous Heavy Curved-Saddle Front Cradle Beam (x=4..27, y=22..25)
    for x in range(4, 28):
        if 14 <= x <= 17:
            continue
        c.set(x, 22, dw[0])           # dark saddle seam under barrel chime
        c.set(x, 23, ced[4] if x < 20 else wood[5])
        c.set(x, 24, wood[3] if x < 20 else wood[2])
        c.set(x, 25, dw[0])

    # --- 3) Front Wooden Bungs & Gleaming Projecting Brass Spigots (Taps) ---
    for idx, cx in enumerate((9, 22)):
        # Upper cork/oak bung plug at (cx, 16)
        c.set(cx, 16, ced[6]); c.set(cx + 1, 16, dw[2])

        # Brass spigot collar & T-handle valve projecting from lower barrel head (y=18..22)
        c.set(cx - 1, 18, yel[5]); c.set(cx, 18, wht[6]); c.set(cx + 1, 18, yel[3])  # T-handle
        c.set(cx, 19, yel[4]); c.set(cx + 1, 19, dw[1])                              # valve neck + shadow
        c.set(cx, 20, yel[5]); c.set(cx, 21, org[3])                                 # curved brass spout
        # Tiny cellar flavor detail: ruby wine droplet on left tap, golden ale glint on right!
        c.set(cx, 22, red[3] if idx == 0 else yel[4])

    # --- 4) Grounded Cellar Floor Shadow (y=28..31 + right cast x=30..31) ---
    for y in range(28, 32):
        for x in range(2, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 30 and 3 <= x <= 29))
    for y in range(21, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 25:
            c.shadow(31, y, core=False)

    return c.save("ai-ogv2-cask-rack.png")


# =============================================================================
# 6. ai-ogv2-gate-winch.png (16x32, 1x2)
# Castle portcullis 3/4 iron-and-oak windlass winch w/ chain drum, gear & crank
# =============================================================================
def gen_gate_winch() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    kuro, steel = R["kuro"], R["steel"]
    yel = R["yellow"]

    # --- 1) Taut Vertical Portcullis Iron Chain Rising to Ceiling/Wall (x=6..8, y=1..10) ---
    for y in range(1, 11):
        if y % 2 == 1:
            # Edge-on chain link
            c.set(6, y, kuro[0]); c.set(7, y, steel[5]); c.set(8, y, kuro[1])
        else:
            # Open-loop chain link showing link width
            c.set(6, y, steel[4]); c.set(7, y, kuro[0]); c.set(8, y, kuro[3])

    # --- 2) Sturdy Bolted Timber Base Skids & Side A-Frame Standards (y=8..29) ---
    # Heavy horizontal oak floor skids (x=1..13, y=25..28)
    c.set(1, 25, dw[0]); c.set(13, 25, dw[0])
    c.hline(2, 9, 25, ced[5])
    c.hline(10, 12, 25, wood[5])
    c.set(1, 26, dw[0]); c.set(13, 26, dw[0])
    c.hline(2, 9, 26, wood[4])
    c.hline(10, 12, 26, wood[3])
    c.set(1, 27, dw[0]); c.set(13, 27, dw[0])
    c.hline(2, 12, 27, wood[2])
    c.hline(1, 13, 28, dw[0])
    # Iron floor anchor bolts on skids
    c.set(2, 25, steel[5]); c.set(12, 25, steel[4])

    # Left heavy oak upright standard (x=2..4, y=8..25)
    c.hline(2, 4, 8, dw[0])
    c.set(2, 9, dw[0]); c.set(3, 9, ced[6]); c.set(4, 9, ced[5])  # 3/4 top cap
    for y in range(10, 25):
        c.set(2, y, dw[0])
        c.set(3, y, ced[5] if y < 20 else wood[5])
        c.set(4, y, wood[4])
    # Iron axle bearing plate bolted to left standard (y=13..16)
    c.rect(2, 13, 4, 16, kuro[2])
    c.set(3, 14, steel[5]); c.set(3, 15, kuro[4])

    # Right oak upright standard (x=10..11, y=9..25)
    c.hline(10, 11, 9, dw[0])
    for y in range(10, 25):
        c.set(10, y, wood[4])
        c.set(11, y, dw[0])

    # --- 3) Heavy Oak Drum Tightly Wrapped w/ Forged Iron Chain (x=4..9, y=10..19) ---
    c.hline(4, 9, 10, kuro[0])
    for y in range(11, 19):
        # Exposed turned oak drum flange at left (x=4) & 4 coils of heavy iron chain (x=5..9)
        if y in (11, 18):
            c.set(4, y, wood[3])
        else:
            c.set(4, y, ced[5] if y < 15 else wood[4])

        for x in range(5, 10):
            # Textured vertical windings of forged iron chain links around cylinder!
            is_groove = (x == 7)
            link_alt = (x + y) % 2
            if y == 11:
                col = steel[5] if link_alt == 0 else kuro[4]
            elif y in (12, 13):
                col = steel[6] if (link_alt == 0 and not is_groove) else steel[4]
            elif y in (14, 15):
                col = steel[4] if link_alt == 0 else kuro[3]
            elif y in (16, 17):
                col = kuro[3] if link_alt == 0 else kuro[1]
            else:
                col = kuro[0]
            c.set(x, y, col)
    c.hline(4, 9, 19, kuro[0])

    # --- 4) Toothed Iron Ratchet Gear Wheel & Locking Pawl (x=10..12, y=8..21) ---
    # Distinct gear teeth protruding around wheel perimeter (y=8..20)
    gear_teeth = (
        (10, 8, kuro[0]), (11, 8, steel[5]), (12, 9, steel[4]),
        (12, 11, steel[5]), (12, 13, kuro[4]), (12, 15, steel[4]),
        (12, 17, kuro[3]), (12, 19, kuro[2]), (11, 20, kuro[1]),
    )
    for y in range(9, 20):
        c.set(10, y, kuro[0])
        c.set(11, y, steel[4] if y < 14 else kuro[3])
    for gx, gy, gcol in gear_teeth:
        c.set(gx, gy, gcol)

    # Pivoted iron ratchet pawl clicking into lower gear tooth + brass pivot pin (y=20..22)
    c.set(11, 21, steel[5])
    c.set(10, 22, yel[5])  # brass pawl pivot pin on right timber cheek!

    # --- 5) Angled Forged-Iron Crank Arm & Turned Wooden Grip Handle (x=12..15, y=6..15) ---
    # Iron hub at (12, 14) angling up-forward to wooden handle at (13..15, 6..8)
    c.set(12, 14, steel[6])  # bright steel axle nut
    c.set(13, 14, kuro[0])
    c.set(13, 13, steel[4]); c.set(14, 13, kuro[0])
    c.set(13, 12, steel[5]); c.set(14, 12, kuro[1])
    c.set(13, 11, steel[4]); c.set(14, 11, kuro[0])
    c.set(13, 10, steel[5]); c.set(14, 10, kuro[1])
    c.set(13, 9, kuro[3]);   c.set(14, 9, kuro[0])

    # Horizontal/angled turned oak crank handle grip (x=12..15, y=6..8)
    c.hline(12, 15, 6, dw[0])
    c.set(12, 7, yel[5])     # brass handle ferrule
    c.set(13, 7, ced[6]); c.set(14, 7, ced[5]); c.set(15, 7, dw[0])
    c.hline(12, 15, 8, dw[1])

    # --- 6) Grounded Shadow (y=28..30 + right cast x=13..15) ---
    for x in range(2, 14):
        c.shadow(x, 29, core=(3 <= x <= 12))
    for x in range(3, 13):
        c.shadow(x, 30, core=False)
    for y in range(24, 29):
        c.shadow(14, y, core=(y >= 26))
        if y >= 26:
            c.shadow(15, y, core=False)

    return c.save("ai-ogv2-gate-winch.png")


# =============================================================================
# 7. ai-ogv2-kitchen-sink.png (16x32, 1x2)
# Cozy fantasy inn/cottage 3/4 stone & timber washbasin w/ aqua water & faucet
# =============================================================================
def gen_kitchen_sink() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    stone, gls, teal, wht = R["stone"], R["glass"], R["teal"], R["white"]
    yel, org, pnk = R["yellow"], R["orange"], R["pink"]

    # --- 1) Wooden Rear Backsplash Ledge (x=1..14, y=4..7) ---
    c.hline(2, 13, 4, dw[0])
    c.set(1, 5, dw[0]); c.set(14, 5, dw[0])
    c.hline(2, 10, 5, ced[6])
    c.hline(11, 13, 5, ced[5])
    c.set(1, 6, dw[0]); c.set(14, 6, dw[0])
    c.hline(2, 13, 6, ced[4])

    # Tiny rosy-pink bar of soap resting on right wooden ledge (x=11..13, y=5..6)
    c.set(11, 5, pnk[5]); c.set(12, 5, pnk[4])
    c.set(11, 6, pnk[3]); c.set(12, 6, pnk[2]); c.set(13, 6, wood[3])

    # --- 2) Chiseled Stone Washbasin Rim & Shimmering Pale-Aqua Water (y=7..15) ---
    for y in range(7, 14):
        c.set(1, y, stone[0])
        c.set(14, y, stone[0])
        # Thick 2px carved limestone side rims (x=2..3 and x=12..13)
        c.set(2, y, stone[6] if y < 12 else stone[5])
        c.set(3, y, stone[5] if y < 11 else stone[4])
        c.set(12, y, stone[5] if y < 10 else stone[4])
        c.set(13, y, stone[3])

    # Rear stone rim wall (y=7) & recessed north inner stone wall step (y=8)
    c.hline(2, 13, 7, stone[5])
    c.hline(4, 11, 8, stone[2])  # sunken inner stone basin wall so 3/4 depth pops!
    c.set(4, 8, stone[1]); c.set(11, 8, stone[1])

    # Shimmering pale-aqua water filling hollowed stone basin (x=4..11, y=9..12)
    for y in range(9, 13):
        for x in range(4, 12):
            if y == 9:
                col = teal[3] if x < 9 else gls[4]  # deeper shade right below stone step
            elif y == 10:
                col = gls[6] if x in (5, 6, 7) else teal[4]
            elif y == 11:
                col = teal[5] if x < 9 else gls[5]
            else:
                col = gls[6] if x < 8 else teal[4]
            c.set(x, y, col)
    # Sparkling white surface ripples & water droplet ring
    c.set(5, 10, wht[6]); c.set(6, 10, wht[6])
    c.set(9, 11, wht[6]); c.set(10, 11, gls[6])

    # Front carved stone apron lip (x=1..14, y=13..15)
    c.hline(2, 10, 13, stone[6])   # sunlit front-top stone rim ridge
    c.hline(11, 13, 13, stone[5])
    c.set(1, 14, stone[0]); c.set(14, 14, stone[0])
    c.hline(2, 9, 14, stone[4])    # vertical front stone apron face
    c.hline(10, 13, 14, stone[3])
    c.set(6, 14, stone[5])         # subtle chiseled stone block seam
    c.hline(1, 14, 15, stone[0])

    # --- 3) Curved Brass Swan-Neck Pump Faucet Arching Over Basin (x=5..9, y=1..8) ---
    c.hline(6, 8, 1, dw[1])                    # warm bronze top contour
    c.set(5, 2, dw[1]); c.set(6, 2, wht[6]); c.set(7, 2, yel[5]); c.set(8, 2, yel[4]); c.set(9, 2, dw[1])
    c.set(5, 3, yel[5]); c.set(6, 3, yel[3]); c.set(8, 3, yel[5]); c.set(9, 3, yel[2])
    c.set(5, 4, yel[4]);                      c.set(8, 4, yel[4]); c.set(9, 4, org[3])
    # Side pump lever handle at right (x=9..10, y=4..5)
    c.set(10, 3, yel[5]); c.set(10, 4, yel[3])
    # Brass base collar on wooden backsplash (x=7..8, y=5..6)
    c.set(7, 5, yel[5]); c.set(8, 5, yel[3]); c.set(9, 5, dw[1])
    c.set(7, 6, yel[4]); c.set(8, 6, org[2])
    # Sparkling aqua water droplet falling from spout (x=5, y=5 & 7)
    c.set(5, 5, gls[6])
    c.set(5, 7, wht[6])

    # --- 4) Paneled Warm Oak Wash-Cabinet Underneath (x=2..13, y=16..28) ---
    c.rect(2, 16, 13, 25, wood[3])
    c.hline(2, 13, 16, dw[0])   # crisp overhang shadow under stone basin apron
    c.vline(2, 16, 26, dw[0])
    c.vline(13, 16, 26, dw[0])

    # Sunlit left stile, center door seam & right stile
    c.vline(3, 17, 25, wood[5])
    c.vline(12, 17, 25, wood[3])
    c.vline(7, 17, 25, dw[1])   # double cabinet door meeting seam
    c.vline(8, 17, 25, ced[4])

    # Twin recessed cottage oak doors (Left x=4..6, Right x=9..11, y=18..24)
    for dx0, dx1 in ((4, 6), (9, 11)):
        c.hline(dx0, dx1, 18, dw[2])
        c.vline(dx0, 18, 24, dw[2])
        c.rect(dx0 + 1, 19, dx1, 24, wood[4] if dx0 == 4 else wood[3])
        c.hline(dx0, dx1, 24, ced[4] if dx0 == 4 else wood[5])

    # Twin gleaming brass cabinet knobs
    c.set(6, 21, yel[5])
    c.set(9, 21, yel[4])

    # Stepped sturdy oak base plinth (x=1..14, y=26..28)
    c.set(1, 26, dw[0]); c.set(14, 26, dw[0])
    c.hline(2, 8, 26, ced[4])
    c.hline(9, 13, 26, wood[5])
    c.set(1, 27, dw[0]); c.set(14, 27, dw[0])
    c.hline(2, 8, 27, wood[3])
    c.hline(9, 13, 27, wood[2])
    c.hline(1, 14, 28, dw[0])

    # --- 5) Floor Contact Shadow (y=29..30 + right cast x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(22, 29):
        c.shadow(14, y, core=(y >= 25))
        if y >= 26:
            c.shadow(15, y, core=False)

    return c.save("ai-ogv2-kitchen-sink.png")


# =============================================================================
# 8. ai-ogv2-leaf-lantern.png (16x16, 1x1)
# Enchanted elven 3/4 curling-leaf fairy lantern w/ glowing golden-cream orb
# =============================================================================
def gen_leaf_lantern() -> Path:
    c = Canvas(16, 16)
    fol, grn, mid, moss = R["foliage"], R["green"], R["midori"], R["moss"]
    wht, crm, yel, org = R["white"], R["cream"], R["yellow"], R["orange"]

    # --- 1) Delicate Arching Elven Vine Stem & Tendril at Top (y=0..4) ---
    vine_px = (
        (6, 0, fol[1]), (7, 0, fol[4]), (8, 0, fol[5]), (9, 0, fol[2]),
        (5, 1, fol[2]), (6, 1, fol[5]),                 (9, 1, fol[4]), (10, 1, fol[1]),
        (5, 2, fol[0]),                                 (8, 2, fol[5]), (9, 2, fol[1]), (11, 2, fol[5]),
        # 3/4 Top Leaf Calyx Cap clasping the crystal orb (x=5..10, y=3..4)
        (6, 3, fol[1]), (7, 3, fol[6]), (8, 3, grn[4]), (9, 3, fol[2]),
        (5, 4, fol[1]), (6, 4, fol[5]), (7, 4, moss[5]), (8, 4, grn[4]), (9, 4, fol[3]), (10, 4, fol[0]),
    )
    for vx, vy, vcol in vine_px:
        c.set(vx, vy, vcol)

    # --- 2) Glowing Golden-Cream Crystal Fairy Orb (x=4..11, y=5..11) ---
    # Warm amber-gold outer aura -> golden-lemon -> cream -> pure radiant white heart!
    orb_rows = {
        5:  ((4, org[2]), (5, yel[4]), (6, yel[5]), (7, crm[6]), (8, yel[5]), (9, yel[4]), (10, org[3]), (11, org[1])),
        6:  ((4, org[3]), (5, yel[5]), (6, wht[6]), (7, wht[6]), (8, crm[6]), (9, yel[5]), (10, yel[4]), (11, org[2])),
        7:  ((4, org[3]), (5, yel[5]), (6, wht[6]), (7, wht[6]), (8, wht[6]), (9, crm[6]), (10, yel[4]), (11, org[2])),
        8:  ((4, org[2]), (5, yel[4]), (6, crm[6]), (7, wht[6]), (8, yel[5]), (9, org[4]), (10, yel[4]), (11, org[1])),
        9:  ((4, org[1]), (5, org[4]), (6, yel[5]), (7, yel[5]), (8, yel[4]), (9, yel[4]), (10, org[3]), (11, org[1])),
        10: ((5, org[2]), (6, org[4]), (7, yel[4]), (8, yel[4]), (9, org[3]), (10, org[2])),
    }
    for y, row in orb_rows.items():
        for x, col in row:
            c.set(x, y, col)

    # --- 3) Curling Layered Emerald & Sage Leaves Cradling the Orb (y=6..14) ---
    leaf_cradle = (
        # Left curling emerald wing-leaf (x=1..4, y=6..12)
        (2, 6, fol[5]), (3, 6, fol[1]),
        (1, 7, fol[1]), (2, 7, fol[6]), (3, 7, grn[4]),
        (1, 8, fol[0]), (2, 8, grn[4]), (3, 8, moss[5]),  # warm golden bounce-light on inner leaf!
        (2, 9, fol[1]), (3, 9, fol[5]), (4, 9, grn[4]),
        (2, 10, fol[0]), (3, 10, grn[3]), (4, 10, fol[5]), (5, 10, moss[5]),
        (3, 11, fol[0]), (4, 11, grn[2]), (5, 11, fol[5]),

        # Right curling sage-emerald wing-leaf (x=11..14, y=6..12)
        (12, 6, fol[1]), (13, 6, mid[6]),
        (12, 7, mid[5]), (13, 7, fol[5]), (14, 7, fol[0]),
        (12, 8, moss[4]), (13, 8, mid[4]), (14, 8, grn[0]),
        (11, 9, mid[5]), (12, 9, grn[3]), (13, 9, fol[1]),
        (10, 10, moss[4]), (11, 10, fol[4]), (12, 10, mid[3]), (13, 10, grn[0]),
        (10, 11, fol[4]), (11, 11, grn[2]), (12, 11, fol[0]),

        # Front/bottom layered lotus-leaf base cradle (x=3..12, y=11..14)
        (6, 11, fol[6]), (7, 11, moss[5]), (8, 11, grn[4]), (9, 11, mid[5]),
        (4, 12, fol[1]), (5, 12, grn[3]), (6, 12, fol[5]), (7, 12, grn[4]), (8, 12, grn[3]), (9, 12, mid[4]), (10, 12, grn[2]), (11, 12, grn[0]),
        (4, 13, fol[0]), (5, 13, fol[2]), (6, 13, grn[3]), (7, 13, fol[4]), (8, 13, grn[2]), (9, 13, fol[2]), (10, 13, grn[1]), (11, 13, fol[0]),
        (5, 14, grn[0]), (6, 14, fol[1]), (7, 14, fol[2]), (8, 14, grn[1]), (9, 14, fol[0]), (10, 14, grn[0]),
    )
    for lx, ly, lcol in leaf_cradle:
        c.set(lx, ly, lcol)

    # --- 4) Tiny Floating Amber Firefly Highlights ---
    c.set(2, 4, yel[5]); c.set(1, 4, org[4])   # upper-left warm firefly mote
    c.set(13, 4, yel[5]); c.set(14, 4, org[3]) # upper-right amber firefly mote

    # --- 5) Soft Perch Contact Shadow (y=15) ---
    for x in range(5, 11):
        c.shadow(x, 15, core=(6 <= x <= 9))

    return c.save("ai-ogv2-leaf-lantern.png")


# =============================================================================
# 9. ai-ogv2-steam-vent.png (16x32, 1x2)
# Industrial dungeon / airship 3/4 riveted cast-iron grate w/ billowing steam
# =============================================================================
def gen_steam_vent() -> Path:
    c = Canvas(16, 32)
    kuro, steel, ink = R["kuro"], R["steel"], R["ink"]
    wht, cw, tile, gls = R["white"], R["coolwhite"], R["tile"], R["glass"]
    yel, cha = R["yellow"], R["cha"]

    # --- 1) Riveted 3/4 Cast-Iron & Brass Floor Steam Grate (x=1..14, y=19..29) ---
    # Beveled octagonal 3/4 top housing plate (y=19..26) + heavy vertical rim (y=27..29)
    c.hline(3, 12, 19, kuro[0])
    c.set(2, 20, kuro[0]); c.set(13, 20, kuro[0])
    c.hline(3, 10, 20, steel[5])   # sunlit north-left cast-iron bezel
    c.hline(11, 12, 20, steel[4])

    for y in range(21, 27):
        c.set(1, y, kuro[0])
        c.set(14, y, kuro[0])
        # Wide iron side bezels (x=2..3 and x=12..13)
        c.set(2, y, steel[5] if y < 24 else steel[4])
        c.set(3, y, cha[5] if y in (22, 24) else kuro[4])  # subtle bronze pipe collar rim
        c.set(12, y, kuro[4] if y < 24 else kuro[3])
        c.set(13, y, kuro[2])

        # Recessed slotted iron grate interior (x=4..11, y=21..26)
        for x in range(4, 12):
            if y == 21:
                col = kuro[0]  # recessed north lip shadow inside vent
            elif y == 26:
                col = steel[4] if x < 9 else kuro[4]
            elif x in (5, 7, 10):
                # Forged iron grate bars spanning across dark steam abyss
                col = steel[4] if y < 24 else kuro[3]
            else:
                # Deep dark steam shaft slot (ink[0] — zero #000000)
                col = ink[0]
            c.set(x, y, col)

    # Four gleaming corner rivets / brass bolts on iron housing
    c.set(2, 21, steel[6]); c.set(13, 21, yel[4])
    c.set(2, 25, yel[5]);   c.set(13, 25, steel[4])

    # Front vertical cast-iron curb & bolted flange (x=1..14, y=27..29)
    c.set(1, 27, kuro[0]); c.set(14, 27, kuro[0])
    c.hline(2, 9, 27, steel[5])    # crisp front-top bevel of iron vent frame
    c.hline(10, 13, 27, steel[3])
    c.set(2, 28, kuro[0]); c.set(13, 28, kuro[0])
    c.hline(3, 8, 28, kuro[3])
    c.hline(9, 12, 28, kuro[1])
    c.set(5, 28, steel[4]); c.set(10, 28, kuro[4])  # front flange rivets
    c.hline(2, 13, 29, kuro[0])

    # Ground contact shadow around iron vent (y=29..30 + x=14..15)
    for x in range(2, 15):
        c.shadow(x, 29, core=True)
        c.shadow(x, 30, core=(3 <= x <= 12))
    for y in range(25, 30):
        c.shadow(14, y, core=(y >= 27))
        if y >= 27:
            c.shadow(15, y, core=False)

    # --- 2) Crisp Volumetric Billowing Steam Puffs Rising into Upper Tile (y=1..24) ---
    # Binary alpha 0/255 only! Sculpted overlapping cloud spheres with 7-step shading:
    #   S0 = cw[0] (#5c6480 cool-slate lower/right cloud contour)
    #   S1 = cw[1] (#8088a0 soft slate-blue shadow contour)
    #   S2 = cw[2] (#a4acbe cool blue-grey puff underside)
    #   S3 = tile[6] (#b8c8d0 pale misty-blue mid-shadow)
    #   S4 = cw[4] (#dde2e8 crisp silver-white steam body)
    #   S5 = cw[5] (#eef2f2 bright cloud dome)
    #   S6 = wht[6] (#fcfaf4 sunlit snow-white crest highlight)
    S0, S1, S2, S3, S4, S5, S6 = cw[0], cw[1], cw[2], tile[6], cw[4], cw[5], wht[6]

    # Row-by-row pixel-sculpted billowing steam cloud (y=1..24):
    steam_rows: dict[int, tuple[int, list[tuple[int, int, int, int]]]] = {
        # Detached wispy top-right curl (y=1..3) + rising main crown
        1:  (10, [S2, S5, S4, S1]),
        2:  (9,  [S2, S6, S6, S4, S2, S0]),
        3:  (5,  [S2, S5, S4, S1]),
        4:  (4,  [S2, S6, S6, S5, S3, S1, S2, S5, S3, S0]),
        # Upper billowing twin-lobed steam cloud (y=5..10)
        5:  (3,  [S2, S6, S6, S6, S5, S4, S2, S5, S6, S4, S2, S0]),
        6:  (2,  [S1, S6, S6, S6, S5, S5, S4, S3, S5, S5, S4, S2, S0]),
        7:  (2,  [S1, S5, S6, S5, S4, S4, S3, S2, S4, S4, S3, S2, S0]),
        8:  (2,  [S0, S2, S4, S4, S3, S2, S1, S3, S5, S4, S3, S1]),
        9:  (3,  [S0, S1, S2, S2, S1, S5, S6, S5, S4, S2, S0]),
        # Mid-height swirling cloud puff (y=10..15)
        10: (3,  [S2, S6, S6, S4, S3, S6, S6, S5, S4, S2, S0]),
        11: (2,  [S1, S6, S6, S6, S5, S4, S5, S5, S4, S3, S1]),
        12: (2,  [S0, S3, S5, S5, S4, S3, S3, S4, S3, S2, S0]),
        13: (3,  [S0, S2, S3, S3, S2, S1, S3, S2, S1]),
        # Lower pressurized puff & narrow vent jet erupting out of iron grate (y=14..23)
        14: (4,  [S1, S5, S6, S5, S4, S4, S3, S1]),
        15: (4,  [S1, S6, S6, S5, S4, S3, S2, S0]),
        16: (4,  [S0, S3, S5, S4, S3, S2, S1]),
        17: (5,  [S1, S5, S6, S4, S3, S1]),
        18: (5,  [S1, S6, S5, S4, S2, S0]),
        19: (6,  [S2, S6, S4, S2]),
        20: (6,  [S1, S5, S4, S1]),
        21: (6,  [S2, S6, S4, S2]),
        22: (6,  [S1, S5, S3]),
        23: (7,  [S4, S2]),
    }
    for y, (x_start, cols) in steam_rows.items():
        for i, col in enumerate(cols):
            c.set(x_start + i, y, col)

    # Extra detached tiny steam wisp puff on left at (2, 3..4) for organic motion
    c.set(2, 3, S4); c.set(3, 3, S2)
    c.set(2, 4, S2)

    return c.save("ai-ogv2-steam-vent.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    generators = [
        gen_arena_fence_3,
        gen_archery_target,
        gen_blackboard,
        gen_cannon_north,
        gen_cask_rack,
        gen_gate_winch,
        gen_kitchen_sink,
        gen_leaf_lantern,
        gen_steam_vent,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
