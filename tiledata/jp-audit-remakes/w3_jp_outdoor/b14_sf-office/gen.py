#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 3 Batch 14 (`b14_sf-office`).

Generates 6 Gold-standard 3/4 top-down Japanese urban (`jp-city`) assets:
  1. jp-ogv2-sf-office-5-R.png (80x48,  5x3) - 5-tile Tokyo commercial office ground facade (door RIGHT cols 2..3)
  2. jp-ogv2-sf-office-6-L.png (96x48,  6x3) - 6-tile sleek dark-granite & aluminum office facade (door LEFT cols 1..2)
  3. jp-ogv2-sf-office-6-R.png (96x48,  6x3) - 6-tile sleek dark-granite & aluminum office facade (door RIGHT cols 3..4)
  4. jp-ogv2-sf-office-7-L.png (112x48, 7x3) - 7-tile mid-rise canopy office lobby ground facade (door LEFT cols 1..2)
  5. jp-ogv2-sf-office-7-R.png (112x48, 7x3) - 7-tile mid-rise canopy office lobby ground facade (door RIGHT cols 4..5)
  6. jp-ogv2-side-stair-l.png  (48x32,  3x2) - Exterior concrete/granite side stairway (west->east rise matching before_strip_4x)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
top-left lighting, and material-tinted outlines (zero #000000 pixels).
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

    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = CLEAR) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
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
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def _draw_pixel_glyphs(
    c: Canvas,
    x0: int,
    y0: int,
    bitmaps: list[list[str]],
    fg: tuple[int, int, int, int],
    shd: tuple[int, int, int, int] | None = None,
    spacing: int = 1,
) -> None:
    cx = x0
    for bmp in bitmaps:
        gw = len(bmp[0])
        if shd is not None:
            for dy, row in enumerate(bmp):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        c.set(cx + dx + 1, y0 + dy + 1, shd)
        for dy, row in enumerate(bmp):
            for dx, ch in enumerate(row):
                if ch == "#":
                    c.set(cx + dx, y0 + dy, fg)
        cx += gw + spacing


# =============================================================================
# 1. jp-ogv2-sf-office-5-R.png (80x48, 5x3)
#    5-tile Tokyo commercial office ground facade (door on RIGHT: cols 2..3, x=32..63)
# =============================================================================
def gen_sf_office_5_r() -> Path:
    conc, stone, pav = R["concrete"], R["stone"], R["pavement"]
    ibu, kuro, steel = R["ibushi"], R["kuro"], R["steel"]
    glass, tile = R["glass"], R["tile"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    navy, teal, yel, red = R["navy"], R["teal"], R["yellow"], R["red"]

    c = Canvas(80, 48, conc[4])

    # --- 1) 3/4 Projecting Architectural Stone & Brushed-Steel Cornice (y=0..9) ---
    c.hline(0, 79, 0, kuro[1])  # crisp seam under 2nd-floor wall
    for y in range(1, 7):
        for x in range(80):
            lit = 1 if x < 34 else (0 if x < 62 else -1)
            if y == 1:
                col = conc[6] if lit >= 0 else conc[5]
            elif y <= 3:
                col = conc[6 if (lit > 0 and (x + y) % 5 != 0) else 5] if lit >= 0 else conc[4]
            else:
                col = conc[5] if lit > 0 else (conc[4] if lit == 0 else ibu[4])
            # 16px stone coping expansion joints (shadow + sunlit right lip)
            if x in (16, 32, 48, 64):
                col = conc[2] if y > 1 else conc[3]
            elif x in (17, 33, 49, 65) and y < 6:
                col = white[5] if lit >= 0 else conc[6]
            c.set(x, y, col)
    c.vline(0, 1, 8, conc[6])
    c.vline(79, 1, 8, kuro[2])
    # Crisp front fascia lip of cornice (y=7..8)
    for x in range(1, 79):
        c.set(x, 7, white[6] if x < 44 else white[4])
        c.set(x, 8, steel[4] if x % 8 != 4 else steel[2])  # subtle stainless cornice bolts
    # Deep 3/4 under-cornice cast shadow onto granite wall (y=9..10)
    c.hline(0, 79, 9, kuro[1])
    for x in range(80):
        c.set(x, 10, conc[2] if x < 48 else conc[1])

    # --- 2) Bush-Hammered Warm Granite Ashlar Wall Cladding (y=11..42) ---
    for y in range(11, 43):
        is_h_joint = y in (16, 22, 28, 34, 40)
        course = (y - 10) // 6
        v_offset = 8 if (course % 2 == 1) else 0
        for x in range(80):
            if x == 0:
                c.set(x, y, conc[5] if y < 34 else conc[4])
                continue
            if x == 79:
                c.set(x, y, kuro[2])
                continue
            lit = 1 if x < 28 else (0 if x < 62 else -1)
            is_v_joint = ((x + v_offset) % 16 == 0)
            if is_h_joint:
                col = conc[2] if lit >= 0 else conc[1]
            elif is_v_joint:
                col = conc[2] if lit >= 0 else conc[1]
            elif y in (17, 23, 29, 35, 41) and x < 78:
                # Subtle top-edge highlight of each granite course
                col = conc[5] if lit >= 0 else conc[4]
            else:
                # Bush-hammered mineral granite speckle
                hval = (x * 7 + y * 13) % 11
                if lit > 0:
                    col = conc[5] if hval in (0, 3, 7) else (stone[5] if hval == 5 else conc[4])
                elif lit == 0:
                    col = conc[4] if hval != 2 else stone[4]
                else:
                    col = conc[3] if hval not in (1, 6) else ibu[3]
            c.set(x, y, col)

    # --- 3) Base Honed Dark-Granite Plinth (y=43..47) ---
    for x in range(80):
        c.set(x, 43, pav[4] if x < 45 else pav[3])
        for y in range(44, 47):
            if (x % 16 == 0) or y == 46:
                c.set(x, y, pav[1])
            else:
                c.set(x, y, pav[2] if (x < 48 and (x + y) % 4 != 0) else kuro[2])
        c.set(x, 47, kuro[0])  # grounded sidewalk contact line
    c.vline(0, 43, 46, pav[3])
    c.vline(79, 43, 47, kuro[0])
    # Stainless foundation vent grate under left window (x=9..16, y=44..46)
    c.rect(9, 44, 16, 46, kuro[1])
    for gx in range(10, 16):
        c.set(gx, 44, steel[4])
        c.set(gx, 45, kuro[0] if gx % 2 == 0 else steel[3])

    # --- 4) Corporate Fascia Signboard (x=3..28, y=11..17) & Right Address Plaque ---
    # Drop shadow right/bottom
    c.hline(4, 29, 18, conc[1])
    c.vline(29, 12, 18, conc[1])
    # Brushed aluminum bezel + deep navy enamel signboard
    c.rect(3, 11, 28, 17, navy[1])
    c.hline(3, 28, 11, steel[6])
    c.vline(3, 11, 17, steel[5])
    c.hline(4, 28, 17, kuro[1])
    c.vline(28, 12, 17, kuro[1])
    # Teal/cyan corporate emblem square (x=5..8, y=12..15)
    c.rect(5, 12, 8, 15, teal[4])
    c.set(5, 12, white[6]); c.set(6, 13, navy[1]); c.set(7, 14, teal[5]); c.set(8, 15, teal[2])
    # Crisp 4-px tall Japanese corporate typography ("東都商事" stylized pixel glyphs)
    glyphs_5r = [
        ["###", "#.#", "###", ".#."],
        ["#.#", "###", "#.#", "###"],
        ["###", ".#.", "#.#", "###"],
        ["###", ".#.", "###", ".#."],
    ]
    _draw_pixel_glyphs(c, 11, 12, glyphs_5r, white[6], navy[0], spacing=1)

    # Right frieze street block plaque (x=67..76, y=12..16)
    c.rect(67, 12, 76, 16, kuro[2])
    c.hline(67, 76, 12, steel[5])
    c.vline(67, 12, 16, steel[4])
    c.hline(69, 71, 14, cw[5])
    c.set(73, 14, teal[4]); c.set(74, 14, cw[5])

    # --- 5) Bright Office Window Bays with Venetian Blinds ---
    def draw_venetian_window(wx0: int, wx1: int, blind_bot_l: int, blind_bot_r: int | None = None) -> None:
        # Deep 2px dark anodized window frame + projecting granite sill
        c.rect(wx0, 20, wx1, 40, kuro[1])
        c.hline(wx0, wx1, 20, kuro[0])  # deep top lintel recess shadow
        c.vline(wx0, 20, 40, kuro[0])   # deep left reveal shadow
        c.vline(wx1, 21, 40, steel[3])  # inner right mullion catchlight
        # Inner aluminum sash
        c.rect(wx0 + 1, 21, wx1 - 1, 39, kuro[2])
        c.hline(wx0 + 1, wx1 - 1, 21, steel[4])

        # Determine panes (split with 2px mullion if wide)
        panes: list[tuple[int, int, int]] = []
        if wx1 - wx0 >= 18 and blind_bot_r is not None:
            mid = (wx0 + wx1) // 2
            panes.append((wx0 + 2, mid - 1, blind_bot_l))
            panes.append((mid + 2, wx1 - 2, blind_bot_r))
            # Central vertical brushed-steel mullion
            c.vline(mid, 21, 39, steel[5])
            c.vline(mid + 1, 21, 39, kuro[1])
        else:
            panes.append((wx0 + 2, wx1 - 2, blind_bot_l))

        for px0, px1, b_bot in panes:
            # Glass interior below blinds (bright office depth)
            for py in range(22, 39):
                for px in range(px0, px1 + 1):
                    if py <= b_bot:
                        # Crisp horizontal Venetian blinds (sunlit cream/coolwhite slats)
                        slat = (py - 22) % 2
                        if py == b_bot:
                            col = steel[5] if px < (px0 + px1) // 2 else cw[4]  # bottomweighted blind bar
                        elif slat == 0:
                            col = cream[6] if (px - px0) < (px1 - px0 - 2) else cream[5]
                        else:
                            col = glass[4] if (px + py) % 3 != 0 else tile[4]
                        # Vertical blind ladder cords
                        if px in (px0 + 1, px1 - 1) and py < b_bot:
                            col = white[6] if slat == 0 else cw[3]
                        c.set(px, py, col)
                    else:
                        # Bright lit office interior seen below blinds
                        if py <= b_bot + 1:
                            col = glass[2]  # cast shadow right under blind rail
                        elif py >= 36:
                            # Office desk surface & monitor glow silhouette
                            if px0 + 1 <= px <= px0 + 4 and py in (36, 37):
                                col = teal[4] if py == 36 else kuro[2]  # glowing PC monitor
                            elif px == px1 - 2 and py == 36:
                                col = yel[5]  # warm desk lamp accent
                            else:
                                col = R["cedar"][4] if py == 38 else glass[3]
                        else:
                            col = glass[4] if ((px + py) < px0 + 36) else glass[3]
                        # Crisp diagonal glass reflection streak
                        if (px - px0) + (py - b_bot) in (4, 5) and py < 37:
                            col = glass[6] if (px + py) % 2 == 0 else cw[5]
                        c.set(px, py, col)

        # Projecting granite window sill (y=41) + cast sill shadow (y=42)
        c.hline(wx0 - 1, wx1 + 1, 41, white[5] if wx0 < 40 else conc[6])
        c.set(wx1 + 1, 41, conc[4])
        c.hline(wx0, wx1 + 1, 42, conc[1])

    # Left double office window bay (x=3..24) + Right single office window bay (x=66..76)
    draw_venetian_window(3, 24, blind_bot_l=30, blind_bot_r=28)
    draw_venetian_window(66, 76, blind_bot_l=29)

    # --- 6) Stainless Tenant Directory Plaque & Intercom on Pier (x=26..30, y=22..35) ---
    c.vline(31, 23, 35, conc[1])
    c.rect(26, 22, 30, 31, kuro[1])
    c.hline(26, 30, 22, steel[6])
    c.vline(26, 22, 31, steel[5])
    # 4 lit tenant floor nameplates (4F..1F)
    for idx, ty in enumerate((24, 26, 28, 30)):
        plate_col = [teal[4], white[5], cw[4], cream[5]][idx]
        c.hline(27, 29, ty, plate_col)
    # Intercom / card reader box below directory (y=33..35)
    c.rect(27, 33, 29, 35, steel[3])
    c.set(28, 34, R["green"][4])  # tiny green access LED

    # --- 7) Automatic Sliding Glass Entry in EXACT Cols 2..3 (x=32..63, y=11..47) ---
    # Outer dark anodized portal surround
    c.rect(32, 11, 63, 47, kuro[1])
    c.vline(32, 11, 46, steel[4])  # sunlit left outer portal frame edge
    c.vline(63, 11, 47, kuro[0])   # shaded right outer portal edge
    c.hline(32, 63, 11, steel[5])

    # Overhead brushed-aluminum automatic door header & motion sensor (y=12..16, x=33..62)
    for y in range(12, 17):
        for x in range(33, 63):
            if y == 12:
                c.set(x, y, steel[6] if x < 52 else steel[5])
            elif y == 16:
                c.set(x, y, kuro[0])
            else:
                c.set(x, y, steel[5] if x < 46 else steel[4])
    # Infrared motion sensor pod centered at x=45..50, y=13..15
    c.rect(45, 13, 50, 15, kuro[0])
    c.set(46, 14, red[4])   # active sensor indicator
    c.set(48, 14, teal[4])

    # Illuminated glass transom (y=17..20, x=34..61)
    c.rect(34, 17, 61, 20, glass[5])
    c.hline(34, 61, 17, kuro[1])  # deep soffit shadow
    c.hline(36, 59, 18, cream[6]) # warm ceiling light panel inside lobby!
    c.hline(38, 57, 19, cw[5])
    c.hline(33, 62, 21, steel[5]) # horizontal transom bar
    c.hline(33, 62, 22, kuro[1])

    # Recessed Sliding Door Glass & Narrow Side Sidelights (x=34..61, y=23..44)
    # Sidelights: x=34..36 and x=59..61; Sliding leaves: x=38..47 and x=48..57
    for y in range(23, 45):
        for x in range(34, 62):
            # Warm lobby ceiling glow at top fading into cool deep interior glass + reception desk
            if y <= 26:
                col = glass[5] if (x + y) % 3 != 0 else cw[5]
            elif y <= 33:
                col = glass[4] if x < 50 else glass[3]
            elif y <= 40:
                # Warm wooden reception counter & bright lobby floor visible inside!
                if 41 <= x <= 54 and 35 <= y <= 39:
                    col = R["cedar"][5] if y == 35 else R["cedar"][3]
                else:
                    col = glass[3] if y < 38 else tile[3]
            else:
                col = tile[2] if y < 43 else navy[1]
            # Crisp diagonal architectural glass sheen on both sliding doors
            if (x - 38) + (y - 24) in (6, 7, 19, 20) and 24 <= y <= 41:
                col = glass[6]
            c.set(x, y, col)

    # Brushed-aluminum vertical stiles & center meeting seam
    for sx in (37, 58):
        c.vline(sx, 22, 44, steel[4])
    c.vline(47, 23, 44, kuro[1])
    c.vline(48, 23, 44, steel[3])

    # Horizontal safety decal band + stainless vertical pull/guard bars
    for x in range(39, 47):
        c.set(x, 33, cw[5] if x % 2 == 0 else teal[5])
    for x in range(49, 57):
        c.set(x, 33, cw[5] if x % 2 == 0 else teal[5])
    # Twin vertical stainless door handles (x=45, x=50, y=29..36)
    c.vline(45, 29, 36, white[6])
    c.vline(50, 29, 36, white[6])
    c.vline(46, 30, 36, kuro[2])
    c.vline(51, 30, 36, kuro[2])

    # Bottom stainless door rail (y=44) + dark ribbed welcome mat & granite step (y=45..47)
    c.hline(34, 61, 44, steel[4])
    c.hline(33, 62, 45, navy[2])
    for x in range(35, 61, 2):
        c.set(x, 45, navy[1])
    c.hline(32, 63, 46, white[5])  # bright brushed aluminum threshold plate
    c.hline(32, 63, 47, conc[4])

    return c.save("jp-ogv2-sf-office-5-R.png")


# =============================================================================
# 2 & 3. jp-ogv2-sf-office-6-L.png & jp-ogv2-sf-office-6-R.png (96x48, 6x3)
#        Sleek dark-granite & brushed-aluminum corporate office ground facade
#        6-L door: cols 1..2 (x=16..47) | 6-R door: cols 3..4 (x=48..79)
# =============================================================================
def _build_sf_office_6(door_col: int, filename: str) -> Path:
    kuro, ibu, steel = R["kuro"], R["ibushi"], R["steel"]
    pav, conc, asp = R["pavement"], R["concrete"], R["asphalt"]
    glass, tile = R["glass"], R["tile"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    navy, blue, teal, yel = R["navy"], R["blue"], R["teal"], R["yellow"]

    w = 96
    dx0, dx1 = door_col * 16, door_col * 16 + 31
    c = Canvas(w, 48, kuro[2])

    # --- 1) Sleek Ribbed Brushed-Aluminum & Dark-Slate 3/4 Cornice (y=0..9) ---
    c.hline(0, w - 1, 0, kuro[0])
    for y in range(1, 7):
        for x in range(w):
            lit = 1 if x < 38 else (0 if x < 72 else -1)
            if y == 1:
                col = steel[6] if lit >= 0 else steel[5]
            elif y <= 3:
                col = ibu[5 + (1 if lit > 0 and (x + y) % 6 == 0 else 0)] if lit >= 0 else ibu[4]
            else:
                col = ibu[4] if lit > 0 else (ibu[3] if lit == 0 else kuro[3])
            # Standing-seam aluminum ribs every 16px
            if x % 16 == 0 and 0 < x < w - 1:
                col = kuro[1]
            elif x % 16 == 1 and x < w - 1:
                col = cw[5] if lit >= 0 else steel[5]
            c.set(x, y, col)
    c.vline(0, 1, 8, steel[5])
    c.vline(w - 1, 1, 8, kuro[0])

    # Brushed-aluminum front cornice bar (y=7..8) + architectural LED accent above lobby
    for x in range(1, w - 1):
        c.set(x, 7, cw[5] if x < 56 else steel[5])
        if dx0 + 2 <= x <= dx1 - 2 and y == 6:
            pass
        c.set(x, 8, steel[4] if x < 60 else steel[3])
    # Linear architectural LED wash strip embedded in cornice lip over the lobby entrance!
    for x in range(dx0 + 2, dx1 - 1):
        c.set(x, 8, cw[5] if x % 2 == 0 else teal[5])

    # Deep overhang cast shadow (y=9..10)
    c.hline(0, w - 1, 9, kuro[0])
    for x in range(w):
        c.set(x, 10, kuro[1] if not (dx0 + 3 <= x <= dx1 - 3) else kuro[2])

    # --- 2) Polished Dark-Granite Cladding (y=11..42) ---
    for y in range(11, 43):
        is_h_seam = y in (17, 25, 33, 41)
        for x in range(w):
            if x == 0:
                c.set(x, y, kuro[4] if y < 32 else kuro[3])
                continue
            if x == w - 1:
                c.set(x, y, kuro[0])
                continue
            lit = 1 if x < 36 else (0 if x < 70 else -1)
            is_v_seam = (x % 16 == 0)
            if is_h_seam or is_v_seam:
                col = kuro[0] if lit <= 0 else kuro[1]
            elif y in (18, 26, 34) and x < w - 2:
                col = kuro[3] if lit >= 0 else kuro[2]
            else:
                # Subtle black-pearl granite crystalline fleck texture
                hval = (x * 11 + y * 5) % 13
                if lit > 0:
                    col = kuro[3] if hval not in (0, 4) else (kuro[4] if hval == 0 else asp[3])
                elif lit == 0:
                    col = kuro[2] if hval != 3 else kuro[3]
                else:
                    col = kuro[1] if hval != 2 else kuro[2]
            c.set(x, y, col)

    # --- 3) Base Dark Granite & Brushed-Steel Plinth (y=43..47) ---
    c.hline(0, w - 1, 43, steel[3])
    for y in range(44, 47):
        for x in range(w):
            c.set(x, y, kuro[1] if (x % 16 != 0 and y < 46) else kuro[0])
    c.hline(0, w - 1, 47, R["ink"][0])

    # --- 4) Wide Architectural Glass Curtain-Wall Bays & Brushed-Aluminum Mullions ---
    def draw_curtain_wall(bx0: int, num_bays: int) -> None:
        bx1 = bx0 + num_bays * 16 - 1
        wx0 = bx0 + 2
        wx1 = bx1 - 2
        # Outer brushed-aluminum curtain-wall surround (y=18..41)
        c.rect(wx0, 18, wx1, 41, kuro[0])
        c.hline(wx0, wx1, 18, steel[5])   # sunlit top aluminum header
        c.vline(wx0, 18, 41, steel[5])   # sunlit left aluminum jamb
        c.vline(wx1, 18, 41, steel[2])   # shaded right aluminum jamb
        c.hline(wx0, wx1, 41, cw[4])      # crisp brushed-aluminum sill highlight!
        c.hline(wx0, wx1, 42, kuro[0])    # under-sill shadow

        # Interior architectural glass panes (transom y=19..24, main pane y=27..40)
        panes: list[tuple[int, int]] = []
        if num_bays == 1:
            panes.append((wx0 + 1, wx1 - 1))
        else:
            # 3-tile wide architectural glass split into 3 sleek curtain-wall bays
            m1 = wx0 + 14
            m2 = wx0 + 29
            panes = [(wx0 + 1, m1 - 1), (m1 + 2, m2 - 1), (m2 + 2, wx1 - 1)]

        for idx_p, (px0, px1) in enumerate(panes):
            # Upper architectural transom glass (y=19..24) with glowing ceiling LED troffers
            for py in range(19, 25):
                for px in range(px0, px1 + 1):
                    if py == 19:
                        col = glass[1]  # deep transom shadow
                    elif py in (21, 22) and px0 + 2 <= px <= px1 - 2:
                        col = cw[5] if py == 21 else glass[5]  # linear office ceiling light!
                    else:
                        col = tile[3] if (px + py) % 2 == 0 else glass[2]
                    c.set(px, py, col)

            # Main architectural glass pane (y=27..40)
            for py in range(27, 41):
                for px in range(px0, px1 + 1):
                    if py == 27:
                        col = glass[1]
                    elif py >= 36:
                        # Sleek modern office interior silhouettes (white desks, dark monitors)
                        if (px - px0) in (2, 3, 4) and py in (36, 37):
                            col = blue[4] if py == 36 else kuro[1]
                        elif py == 38 and px0 + 1 <= px <= px1 - 2:
                            col = steel[4]  # modern white/silver office desk line
                        else:
                            col = glass[1] if py >= 39 else tile[2]
                    else:
                        # Deep tinted blue-teal curtain wall with subtle vertical louver rhythm
                        louver = (px - px0) % 3 == 0
                        if py < 31:
                            col = glass[4] if louver else glass[3]
                        else:
                            col = tile[3] if louver else glass[2]
                    # Diagonal top-left specular glass sheen across curtain wall
                    diag = (px - wx0) + (py - 26)
                    if diag in (7, 8, 22, 23, 36) and 28 <= py <= 39:
                        col = glass[6] if diag % 2 == 1 else cw[4]
                    c.set(px, py, col)

        # Horizontal brushed-aluminum transom mullion bar (y=25..26)
        c.hline(wx0 + 1, wx1 - 1, 25, cw[4])
        c.hline(wx0 + 1, wx1 - 1, 26, steel[2])

        # Vertical 2px brushed-aluminum mullions (left pixel lit, right pixel shaded)
        if num_bays > 1:
            for mx in (wx0 + 14, wx0 + 29):
                c.vline(mx, 19, 40, cw[4])
                c.vline(mx + 1, 19, 40, steel[2])

    if door_col == 1:
        # 6-L: left 1-tile window (col 0), door in cols 1..2, right 3-tile wide glass (cols 3..5)
        # Note: leave space on pilaster x=48..52 for corporate directory sign!
        draw_curtain_wall(0, 1)
        # Shift right 3-tile glass slightly right (x=54..93) so x=48..52 holds the corporate directory sign!
        # Let's custom-place right 3-tile curtain wall cleanly at x=54..93 (40px wide, 3 bays of 12px)
        c.rect(48, 18, 53, 42, kuro[2])  # restore dark granite pilaster beside lobby
        wx0, wx1 = 54, 93
        c.rect(wx0, 18, wx1, 41, kuro[0])
        c.hline(wx0, wx1, 18, steel[5])
        c.vline(wx0, 18, 41, steel[5])
        c.vline(wx1, 18, 41, steel[2])
        c.hline(wx0, wx1, 41, cw[4])
        c.hline(wx0, wx1, 42, kuro[0])
        for px0, px1 in [(55, 66), (69, 80), (83, 92)]:
            for py in range(19, 25):
                for px in range(px0, px1 + 1):
                    col = glass[1] if py == 19 else ((cw[5] if py == 21 else glass[5]) if (py in (21, 22) and px0 + 2 <= px <= px1 - 2) else (tile[3] if (px + py) % 2 == 0 else glass[2]))
                    c.set(px, py, col)
            for py in range(27, 41):
                for px in range(px0, px1 + 1):
                    louver = (px - px0) % 3 == 0
                    if py == 27:
                        col = glass[1]
                    elif py >= 36:
                        col = blue[4] if ((px - px0) in (2, 3, 4) and py == 36) else (steel[4] if py == 38 and px0 + 1 <= px <= px1 - 2 else tile[2])
                    else:
                        col = (glass[4] if louver else glass[3]) if py < 31 else (tile[3] if louver else glass[2])
                    if ((px - wx0) + (py - 26)) in (6, 7, 20, 21, 34) and 28 <= py <= 39:
                        col = glass[6]
                    c.set(px, py, col)
        c.hline(wx0 + 1, wx1 - 1, 25, cw[4])
        c.hline(wx0 + 1, wx1 - 1, 26, steel[2])
        for mx in (67, 81):
            c.vline(mx, 19, 40, cw[4])
            c.vline(mx + 1, 19, 40, steel[2])
        sign_x0 = 54
        dir_x0 = 49
    else:
        # 6-R: left 3-tile wide glass (x=2..41), pilaster directory at x=43..46, door at x=48..79, right 1-tile window (col 5)
        draw_curtain_wall(80, 1)
        wx0, wx1 = 2, 41
        c.rect(wx0, 18, wx1, 41, kuro[0])
        c.hline(wx0, wx1, 18, steel[5])
        c.vline(wx0, 18, 41, steel[5])
        c.vline(wx1, 18, 41, steel[2])
        c.hline(wx0, wx1, 41, cw[4])
        c.hline(wx0, wx1, 42, kuro[0])
        for px0, px1 in [(3, 14), (17, 28), (31, 40)]:
            for py in range(19, 25):
                for px in range(px0, px1 + 1):
                    col = glass[1] if py == 19 else ((cw[5] if py == 21 else glass[5]) if (py in (21, 22) and px0 + 2 <= px <= px1 - 2) else (tile[3] if (px + py) % 2 == 0 else glass[2]))
                    c.set(px, py, col)
            for py in range(27, 41):
                for px in range(px0, px1 + 1):
                    louver = (px - px0) % 3 == 0
                    if py == 27:
                        col = glass[1]
                    elif py >= 36:
                        col = blue[4] if ((px - px0) in (2, 3, 4) and py == 36) else (steel[4] if py == 38 and px0 + 1 <= px <= px1 - 2 else tile[2])
                    else:
                        col = (glass[4] if louver else glass[3]) if py < 31 else (tile[3] if louver else glass[2])
                    if ((px - wx0) + (py - 26)) in (6, 7, 20, 21, 34) and 28 <= py <= 39:
                        col = glass[6]
                    c.set(px, py, col)
        c.hline(wx0 + 1, wx1 - 1, 25, cw[4])
        c.hline(wx0 + 1, wx1 - 1, 26, steel[2])
        for mx in (15, 29):
            c.vline(mx, 19, 40, cw[4])
            c.vline(mx + 1, 19, 40, steel[2])
        sign_x0 = 3
        dir_x0 = 43

    # --- 5) Dimensional Brushed-Aluminum Corporate Frieze Sign & Directory Plaque ---
    # Glowing cyan/silver corporate diamond emblem + crisp channel letters on dark granite frieze (y=11..16)
    c.rect(sign_x0 + 1, 12, sign_x0 + 5, 16, kuro[0])
    c.set(sign_x0 + 3, 11, teal[5])
    c.hline(sign_x0 + 2, sign_x0 + 4, 12, teal[4])
    c.hline(sign_x0 + 1, sign_x0 + 5, 13, cw[5])
    c.set(sign_x0 + 3, 13, blue[2])
    c.hline(sign_x0 + 2, sign_x0 + 4, 14, blue[4])
    c.set(sign_x0 + 3, 15, blue[3])

    corp_glyphs = [
        ["###", "#..", "###", "#.#"],
        ["#.#", "###", "#.#", "#.#"],
        ["###", ".#.", "###", ".#."],
        ["###", "#.#", "#.#", "###"],
        ["#..", "###", "#.#", "##."],
    ]
    _draw_pixel_glyphs(c, sign_x0 + 8, 12, corp_glyphs, cw[5], kuro[0], spacing=2)

    # Illuminated vertical Corporate Directory Sign on pilaster beside lobby (dir_x0..dir_x0+3, y=20..36)
    c.rect(dir_x0, 20, dir_x0 + 3, 32, kuro[0])
    c.hline(dir_x0, dir_x0 + 3, 20, cw[5])
    c.vline(dir_x0, 20, 32, steel[5])
    for idx_t, ty in enumerate((22, 24, 26, 28, 30)):
        tcol = [teal[5], white[6], blue[4], cw[4], cream[5]][idx_t]
        c.hline(dir_x0 + 1, dir_x0 + 2, ty, tcol)
    # Security card-reader below directory (y=34..36)
    c.rect(dir_x0 + 1, 34, dir_x0 + 2, 36, steel[3])
    c.set(dir_x0 + 1, 35, teal[5])

    # --- 6) Deeply Recessed Illuminated Lobby Entrance (dx0..dx1, y=11..47) ---
    # Outer brushed-aluminum portal surround
    c.rect(dx0, 11, dx1, 47, kuro[0])
    c.hline(dx0, dx1, 11, cw[5])
    c.vline(dx0, 11, 46, cw[4])
    c.vline(dx1, 11, 46, steel[2])

    # Deep 3/4 recessed soffit ceiling & left wall reveal (showing 3px lobby depth!)
    c.rect(dx0 + 1, 12, dx1 - 1, 14, kuro[1])
    c.hline(dx0 + 2, dx1 - 2, 13, cream[5])  # recessed warm architectural cove light in soffit!
    c.vline(dx0 + 1, 15, 45, kuro[2])        # recessed left granite reveal catching lobby glow
    c.vline(dx0 + 2, 15, 45, kuro[3])
    c.vline(dx1 - 1, 15, 45, kuro[0])        # recessed right shadow reveal

    # Backlit Lobby Transom & Automatic Sensor Header (y=15..20)
    c.rect(dx0 + 3, 15, dx1 - 2, 18, glass[5])
    c.hline(dx0 + 5, dx1 - 4, 16, cream[6])  # glowing warm lobby ceiling visible through transom!
    c.hline(dx0 + 4, dx1 - 3, 17, yel[5])
    # Brushed-aluminum automatic door header bar (y=19..20)
    c.hline(dx0 + 2, dx1 - 2, 19, steel[6])
    c.hline(dx0 + 2, dx1 - 2, 20, kuro[1])
    # Motion sensor pod centered at dx0+13..dx0+18, y=19
    c.hline(dx0 + 13, dx0 + 18, 19, kuro[0])
    c.set(dx0 + 15, 19, teal[5])

    # Illuminated Recessed Double Glass Lobby Doors (x=dx0+3..dx1-2, y=21..44)
    mid_x = dx0 + 15
    for y in range(21, 45):
        for x in range(dx0 + 3, dx1 - 1):
            # Warm illuminated marble lobby interior visible through glass!
            if y <= 25:
                col = cream[5] if (x + y) % 3 == 0 else glass[5]
            elif y <= 32:
                # Glowing lobby wall & modern art panel inside
                if dx0 + 8 <= x <= dx0 + 23 and 26 <= y <= 31:
                    col = glass[5] if y < 29 else cream[4]
                else:
                    col = glass[4]
            elif y <= 39:
                # Illuminated reception podium inside lobby
                if dx0 + 10 <= x <= dx0 + 21 and 34 <= y <= 38:
                    col = steel[5] if y == 34 else kuro[3]
                else:
                    col = glass[3]
            else:
                col = tile[3] if y < 43 else navy[1]

            # Diagonal glass reflection
            if ((x - dx0) + (y - 21)) in (9, 10, 23, 24) and 22 <= y <= 41:
                col = white[6] if (x + y) % 2 == 0 else glass[6]
            c.set(px := x, y, col)

    # Door stiles, center meeting seam & tall stainless tubular handles
    c.vline(dx0 + 6, 21, 44, steel[4])
    c.vline(dx1 - 5, 21, 44, steel[4])
    c.vline(mid_x, 21, 44, kuro[1])
    c.vline(mid_x + 1, 21, 44, steel[4])
    c.vline(mid_x - 2, 28, 36, white[6])
    c.vline(mid_x + 3, 28, 36, white[6])
    # Stainless kickplate & threshold step + dark mat (y=44..47)
    c.hline(dx0 + 3, dx1 - 2, 44, steel[5])
    c.hline(dx0 + 2, dx1 - 2, 45, navy[1])
    for x in range(dx0 + 4, dx1 - 3, 2):
        c.set(x, 45, navy[2])
    c.hline(dx0, dx1, 46, cw[5])
    c.hline(dx0, dx1, 47, conc[4])

    return c.save(filename)


# =============================================================================
# 4 & 5. jp-ogv2-sf-office-7-L.png & jp-ogv2-sf-office-7-R.png (112x48, 7x3)
#        Flagship 7-tile mid-rise office lobby ground facade:
#        wide architectural canopy, double glass lobby doors with glowing reception depth,
#        stone-trimmed display windows & potted bamboo/ficus flank
#        7-L door: cols 1..2 (x=16..47) | 7-R door: cols 4..5 (x=64..95)
# =============================================================================
def _build_sf_office_7(door_col: int, filename: str) -> Path:
    stone, cream, conc, pav = R["stone"], R["cream"], R["concrete"], R["pavement"]
    kuro, steel, cha, dw = R["kuro"], R["steel"], R["cha"], R["darkwood"]
    glass, tile, navy = R["glass"], R["tile"], R["navy"]
    white, cw, yel, org = R["white"], R["coolwhite"], R["yellow"], R["orange"]
    fol, grn, straw = R["foliage"], R["green"], R["straw"]

    w = 112
    dx0, dx1 = door_col * 16, door_col * 16 + 31
    c = Canvas(w, 48, stone[5])

    # --- 1) Carved Warm Limestone Cornice (y=0..8) & Limestone Ashlar Wall (y=9..42) ---
    c.hline(0, w - 1, 0, stone[0])
    for y in range(1, 7):
        for x in range(w):
            lit = 1 if x < 44 else (0 if x < 84 else -1)
            if y == 1:
                col = cream[6] if lit >= 0 else stone[6]
            elif y <= 4:
                col = stone[6] if (lit > 0 and (x + y) % 5 != 0) else (stone[5] if lit >= 0 else stone[4])
            else:
                col = stone[5] if lit > 0 else (stone[4] if lit == 0 else stone[3])
            if x % 16 == 0 and 0 < x < w - 1:
                col = stone[2]
            elif x % 16 == 1 and x < w - 1:
                col = cream[6] if lit >= 0 else stone[6]
            c.set(x, y, col)
    c.hline(0, w - 1, 7, white[6])
    c.hline(0, w - 1, 8, stone[3])
    c.hline(0, w - 1, 9, stone[1])

    # Dressed warm limestone ashlar blocks (y=10..42)
    for y in range(10, 43):
        is_h_seam = y in (16, 22, 28, 34, 40)
        course = (y - 10) // 6
        v_off = 8 if (course % 2 == 1) else 0
        for x in range(w):
            if x == 0:
                c.set(x, y, cream[5] if y < 34 else stone[5])
                continue
            if x == w - 1:
                c.set(x, y, stone[1])
                continue
            lit = 1 if x < 44 else (0 if x < 84 else -1)
            if is_h_seam or ((x + v_off) % 16 == 0):
                col = stone[2] if lit >= 0 else stone[1]
            elif y in (17, 23, 29, 35, 41):
                col = cream[5] if lit > 0 else (stone[6] if lit == 0 else stone[5])
            else:
                hval = (x * 9 + y * 7) % 11
                if lit > 0:
                    col = stone[5] if hval != 0 else cream[4]
                elif lit == 0:
                    col = stone[4] if hval not in (1, 6) else stone[5]
                else:
                    col = stone[3] if hval != 3 else stone[4]
            c.set(x, y, col)

    # Base Dark Honed Granite Water-Table Plinth (y=43..47)
    c.hline(0, w - 1, 43, stone[4])
    for y in range(44, 47):
        for x in range(w):
            c.set(x, y, pav[2] if (x % 16 != 0 and y < 46 and x < 76) else pav[1])
    c.hline(0, w - 1, 47, kuro[0])

    # --- 2) Stone-Trimmed Display Windows (4-tile main gallery + 1-tile flank bay) ---
    def draw_stone_window_bay(wx0: int, wx1: int, num_panes: int) -> None:
        # Carved projecting stone surround (wx0-1..wx1+1, y=18..41)
        c.rect(wx0 - 1, 18, wx1 + 1, 41, stone[4])
        c.hline(wx0 - 1, wx1 + 1, 18, cream[6])  # sunlit carved stone lintel top
        c.vline(wx0 - 1, 18, 41, cream[5])       # sunlit left stone pilaster trim
        c.vline(wx1 + 1, 18, 41, stone[2])       # shaded right stone pilaster trim
        # Dark bronze inner window frame
        c.rect(wx0, 19, wx1, 40, dw[1])
        c.hline(wx0, wx1, 19, kuro[0])           # deep lintel shadow

        # Compute individual panes separated by 2px carved stone/bronze mullions
        span = wx1 - wx0 - 1
        panes: list[tuple[int, int]] = []
        if num_panes == 1:
            panes.append((wx0 + 1, wx1 - 1))
        else:
            step = (span + 2) // num_panes
            for i in range(num_panes):
                p0 = wx0 + 1 + i * step
                p1 = (wx1 - 1) if i == num_panes - 1 else (p0 + step - 3)
                panes.append((p0, p1))
                if i < num_panes - 1:
                    c.vline(p1 + 1, 20, 40, stone[5])  # sunlit stone mullion face
                    c.vline(p1 + 2, 20, 40, dw[1])     # shaded bronze edge

        # Horizontal bronze transom bar at y=25
        for p0, p1 in panes:
            for py in range(20, 40):
                for px in range(p0, p1 + 1):
                    if py == 25:
                        col = cha[5] if px < (p0 + p1) // 2 else dw[2]
                    elif py < 25:
                        # Upper transom with warm cove light glow inside
                        if py in (21, 22) and p0 + 1 <= px <= p1 - 1:
                            col = cream[5] if py == 21 else glass[5]
                        else:
                            col = glass[2] if py == 20 else glass[3]
                    else:
                        # Lower display/lobby window with warm lounge sconces, wood slats & greenery!
                        if py == 26:
                            col = glass[1]
                        elif py in (29, 30) and px == (p0 + p1) // 2:
                            col = yel[5] if py == 29 else org[4]  # warm interior wall sconce!
                        elif py >= 36:
                            if (px - p0) in (1, 2) and py >= 36:
                                col = fol[4] if py == 36 else fol[2]  # indoor lounge planter greenery
                            elif py >= 38:
                                col = cha[4] if py == 38 else dw[2]   # warm walnut lounge credenza
                            else:
                                col = glass[3]
                        else:
                            # Subtle warm vertical wooden architectural screen visible inside
                            col = glass[3] if (px + py) % 3 != 0 else tile[3]
                    # Diagonal architectural glass reflection
                    if ((px - wx0) + (py - 20)) in (6, 7, 21, 22, 37, 38) and py != 25 and 21 <= py <= 38:
                        col = glass[6] if (px + py) % 2 == 0 else white[5]
                    c.set(px, py, col)

        # Moulded projecting limestone sill (y=41) + cast sill shadow (y=42)
        c.hline(wx0 - 2, wx1 + 2, 41, cream[6])
        c.set(wx1 + 2, 41, stone[4])
        c.hline(wx0 - 1, wx1 + 2, 42, stone[1])

    if door_col == 1:
        # 7-L: Col 0 window (x=2..11), Lobby + flank planters around x=12..51, 4-bay gallery x=54..108
        draw_stone_window_bay(3, 11, 1)
        draw_stone_window_bay(54, 108, 4)
        frieze_x0 = 56
    else:
        # 7-R: 4-bay gallery x=3..57, Lobby + flank planters around x=60..99, Col 6 window (x=100..108)
        draw_stone_window_bay(3, 57, 4)
        draw_stone_window_bay(100, 108, 1)
        frieze_x0 = 5

    # --- 3) Prestigious Bronze & Gold Corporate Frieze Plaque above 4-Bay Windows (y=11..16) ---
    c.rect(frieze_x0, 11, frieze_x0 + 48, 16, dw[0])
    c.hline(frieze_x0, frieze_x0 + 48, 11, cha[6])
    c.vline(frieze_x0, 11, 16, cha[5])
    c.hline(frieze_x0 + 1, frieze_x0 + 49, 17, stone[1])  # cast shadow on limestone
    # Gold architectural crest + crisp lettering
    c.rect(frieze_x0 + 3, 12, frieze_x0 + 7, 15, yel[4])
    c.set(frieze_x0 + 3, 12, yel[5]); c.set(frieze_x0 + 5, 13, dw[0]); c.set(frieze_x0 + 5, 14, yel[5])
    flagship_glyphs = [
        ["###", ".#.", "###", "#.#"],
        ["#.#", "###", ".#.", "###"],
        ["###", "#.#", "###", "#.#"],
        ["###", "#..", "###", "..#"],
        ["#.#", "###", "#.#", "###"],
        ["###", ".#.", ".#.", "###"],
    ]
    _draw_pixel_glyphs(c, frieze_x0 + 11, 12, flagship_glyphs, cream[6], dw[0], spacing=2)

    # --- 4) Wide Cantilevered 3/4 Steel-and-Glass Architectural Canopy (dx0-4..dx1+4, y=1..12) ---
    cx0, cx1 = dx0 - 4, dx1 + 4
    # Diagonal stainless tension tie-rods anchored into limestone wall at y=1..3
    for tx in (cx0 + 5, cx1 - 5):
        c.set(tx, 1, steel[3]); c.set(tx + 1, 1, yel[4])  # anchor plate
        c.set(tx, 2, white[6]); c.set(tx + 1, 2, kuro[1])
        c.set(tx, 3, cw[5]);    c.set(tx + 1, 3, kuro[1])

    # 3/4 Top Skylight Deck of Wide Canopy (y=4..8, cx0..cx1): 4 frosted glass bays in dark-steel frame
    c.rect(cx0, 4, cx1, 8, kuro[2])
    c.hline(cx0, cx1, 4, steel[5])
    c.vline(cx0, 4, 10, steel[5])
    c.vline(cx1, 4, 10, kuro[0])
    bay_w = (cx1 - cx0 - 4) // 4
    for bi in range(4):
        gx0 = cx0 + 2 + bi * bay_w
        gx1 = gx0 + bay_w - 2
        for gy in range(5, 8):
            for gx in range(gx0, gx1 + 1):
                if gy == 5:
                    col = glass[6] if gx < (gx0 + gx1) // 2 else glass[5]
                elif gy == 6:
                    col = glass[5] if (gx + gy) % 2 == 0 else R["teal"][4]
                else:
                    col = glass[4]
                c.set(gx, gy, col)
    # Bullnose brushed-bronze & steel canopy fascia (y=9..10) + warm recessed soffit downlights (y=11..12)
    c.hline(cx0, cx1, 9, cw[5])
    c.hline(cx0, cx1, 10, kuro[3])
    for lx in range(cx0 + 4, cx1 - 3, 6):
        c.set(lx, 10, cha[6])
    # Cast canopy shadow + glowing soffit downlights
    c.hline(cx0 + 1, cx1 + 1, 11, kuro[0])
    for lx in (dx0 + 5, dx0 + 15, dx0 + 25):
        c.hline(lx - 1, lx + 1, 11, yel[5])
        c.hline(lx - 2, lx + 2, 12, cream[5])

    # --- 5) Double Glass Lobby Doors with Warm Glowing Reception Depth (dx0..dx1, y=13..47) ---
    # Fluted dark-bronze & limestone portal frame
    c.rect(dx0, 12, dx1, 47, dw[1])
    c.vline(dx0, 12, 46, cha[5])       # warm sunlit bronze left jamb
    c.vline(dx0 + 1, 12, 46, dw[2])
    c.vline(dx1, 12, 46, dw[0])
    c.hline(dx0 + 1, dx1 - 1, 12, cha[6])

    # Warmly glowing glass transom with building lobby crest (y=13..18)
    for y in range(13, 19):
        for x in range(dx0 + 2, dx1 - 1):
            if y == 13:
                col = dw[0]
            elif y in (14, 15):
                col = cream[6] if (dx0 + 6 <= x <= dx1 - 6) else cream[5]
            else:
                col = yel[5] if (x + y) % 3 == 0 else cream[4]
            c.set(x, y, col)
    c.hline(dx0 + 2, dx1 - 1, 19, cha[5])  # brass transom bar
    c.hline(dx0 + 2, dx1 - 1, 20, dw[0])

    # Grand Double Glass Lobby Doors + Warm Glowing Reception Interior (y=21..44, x=dx0+2..dx1-2)
    mid_x = dx0 + 15
    for y in range(21, 45):
        for x in range(dx0 + 2, dx1 - 1):
            # Radiant warm lobby depth: chandelier glow at top, warm cream marble wall, cedar reception desk
            dist_center = abs(x - mid_x)
            if y <= 25:
                if dist_center <= 5 and y in (22, 23):
                    col = white[6] if y == 22 else yel[5]  # lobby chandelier glow!
                else:
                    col = cream[5] if dist_center < 10 else glass[5]
            elif y <= 33:
                if dist_center <= 8:
                    col = cream[4] if y < 30 else R["kinari"][3]
                else:
                    col = glass[4] if x < mid_x else glass[3]
            elif y <= 40:
                # Curved wooden reception counter & warm lobby floor inside!
                if dx0 + 8 <= x <= dx1 - 8 and 34 <= y <= 38:
                    col = R["cedar"][6] if y == 34 else (R["cedar"][4] if y < 37 else R["wood"][3])
                else:
                    col = cream[3] if dist_center <= 9 else glass[3]
            else:
                col = cream[4] if (y < 43 and dist_center <= 10) else tile[3]

            # Subtle crisp diagonal glass sheen
            if ((x - dx0) + (y - 21)) in (8, 9, 24, 25) and 22 <= y <= 41:
                col = white[6]
            c.set(x, y, col)

    # Brass/bronze inner sidelight mullions, center door seam & tall brass pull handles
    c.vline(dx0 + 5, 21, 44, cha[5])
    c.vline(dx1 - 5, 21, 44, cha[4])
    c.vline(mid_x, 21, 44, dw[0])
    c.vline(mid_x + 1, 21, 44, cha[5])
    # Tall polished brass pull handles
    c.vline(mid_x - 2, 28, 36, yel[5])
    c.vline(mid_x + 3, 28, 36, yel[5])
    c.vline(mid_x - 1, 29, 36, dw[1])
    c.vline(mid_x + 4, 29, 36, dw[1])

    # Brass kickplates + polished travertine lobby threshold & dark welcome mat (y=44..47)
    c.hline(dx0 + 2, dx1 - 1, 44, cha[5])
    c.hline(dx0 + 2, dx1 - 1, 45, navy[1])
    for x in range(dx0 + 4, dx1 - 3, 2):
        c.set(x, 45, navy[2])
    c.hline(dx0, dx1, 46, cream[6])
    c.hline(dx0, dx1, 47, stone[4])

    # --- 6) Potted Bamboo / Ficus Flank on Both Sides of the Lobby Entrance! ---
    # Placed on pilasters (dx0-4..dx0+1 and dx1-1..dx1+4, y=29..46), keeping central 26px door 100% clear!
    def draw_potted_bamboo(px_center: int) -> None:
        # Cast shadow on stone wall & plinth behind/right of planter
        c.vline(px_center + 3, 33, 46, stone[1])
        # Architectural dark-slate cube planter (x=px_center-2..px_center+2, y=40..46)
        c.rect(px_center - 2, 40, px_center + 2, 46, kuro[2])
        c.hline(px_center - 2, px_center + 2, 40, stone[5])  # sunlit stone planter rim!
        c.vline(px_center - 2, 40, 46, kuro[3])
        c.vline(px_center + 2, 41, 46, kuro[0])
        c.hline(px_center - 2, px_center + 2, 46, kuro[0])
        # Slender golden-green bamboo culms rising y=31..39
        c.vline(px_center - 1, 32, 39, straw[4])
        c.vline(px_center + 1, 33, 39, grn[3])
        # Layered 2-3px lush bamboo/ficus leaf clusters (top-left sunlit!)
        leaf_pixels = [
            (px_center - 1, 29, fol[6]), (px_center, 29, fol[5]),
            (px_center - 2, 30, fol[6]), (px_center - 1, 30, fol[5]), (px_center, 30, fol[4]), (px_center + 1, 30, fol[3]),
            (px_center - 2, 31, fol[5]), (px_center, 31, grn[4]),     (px_center + 2, 31, fol[2]),
            (px_center - 3, 32, fol[5]), (px_center - 2, 32, fol[4]), (px_center, 32, fol[3]), (px_center + 1, 32, fol[2]),
            (px_center - 2, 34, fol[6]), (px_center - 1, 34, fol[4]), (px_center + 1, 34, fol[3]), (px_center + 2, 34, fol[1]),
            (px_center - 3, 35, fol[4]), (px_center - 1, 35, grn[3]), (px_center, 35, fol[2]),     (px_center + 2, 35, fol[1]),
            (px_center - 2, 37, fol[5]), (px_center, 37, fol[3]),     (px_center + 1, 37, fol[2]),
            (px_center - 1, 38, fol[3]), (px_center + 1, 38, fol[1]),
        ]
        for lx, ly, lcol in leaf_pixels:
            c.set(lx, ly, lcol)

    draw_potted_bamboo(dx0 - 1)
    draw_potted_bamboo(dx1 + 1)

    return c.save(filename)


# =============================================================================
# 6. jp-ogv2-side-stair-l.png (48x32, 3x2)
#    Japanese exterior concrete/stone side stairway (matching before_strip_4x.png orientation:
#    low on WEST/LEFT x=0..11, ascending in 4 crisp 12px steps to EAST/RIGHT landing x=36..47),
#    with crisp individual concrete risers & treads, tubular stainless safety railing,
#    weathered retaining side wall & grounded shadow.
# =============================================================================
def gen_side_stair_l() -> Path:
    c = Canvas(48, 32, CLEAR)
    conc, stone, pav = R["concrete"], R["stone"], R["pavement"]
    white, cw, steel, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    yel, org, moss, ink = R["yellow"], R["orange"], R["moss"], R["ink"]

    # 4 steps across x=0..47 (12px per step):
    # Step 0: x=0..11,  tread y=13..22, front coping y=23..24, retaining wall y=25..30
    # Step 1: x=12..23, tread y=10..19, front coping y=20..21, retaining wall y=22..30
    # Step 2: x=24..35, tread y=7..16,  front coping y=17..18, retaining wall y=19..30
    # Step 3: x=36..47, tread y=4..14,  front coping y=15..16, retaining wall y=17..30 (matches platform!)
    steps = [
        (0,  11, 13, 22, 23),
        (12, 23, 10, 19, 20),
        (24, 35, 7,  16, 17),
        (36, 47, 4,  14, 15),
    ]

    # --- 1) Grounded Opaque Contact Shadow along Base (y=30..31) ---
    for x in range(1, 48):
        c.set(x, 31, ink[0] if x >= 3 else ink[1])
    c.set(0, 30, ink[1])

    # --- 2) Weathered Ashlar Stone & Concrete Retaining Side Wall (below each step's coping) ---
    for idx, (x0, x1, ty0, ty1, cy0) in enumerate(steps):
        wall_y0 = cy0 + 2
        for y in range(wall_y0, 31):
            # Course seams every 4px (aligned globally across steps so masonry courses connect!)
            is_h_mortar = y in (21, 25, 30)
            course_id = y // 4
            v_shift = 5 if (course_id % 2 == 1) else 0
            for x in range(x0, x1 + 1):
                if x == 0:
                    c.set(x, y, stone[1])
                    continue
                if y == wall_y0:
                    # Crisp overhang cast shadow directly beneath raised concrete curb!
                    c.set(x, y, stone[0] if x > x0 else stone[1])
                    continue
                if is_h_mortar:
                    c.set(x, y, stone[0] if y == 30 else stone[1])
                    continue
                is_v_mortar = ((x + v_shift) % 10 == 0) and (x not in (0, 47))
                if is_v_mortar:
                    c.set(x, y, stone[1])
                    continue
                # Top bevel of each ashlar stone block course
                if y in (18, 22, 26):
                    c.set(x, y, stone[4] if x < 34 else stone[3])
                else:
                    # Weathered concrete/stone block face with subtle aggregate & damp lower darkening
                    hval = (x * 7 + y * 11) % 9
                    if y >= 28:
                        col = pav[2] if hval != 0 else stone[2]
                    else:
                        col = stone[3] if hval not in (0, 4) else (conc[3] if hval == 0 else stone[2])
                    c.set(x, y, col)

    # Subtle rainwater streak, drainage weep hole & damp moss patina along lower retaining wall
    c.set(31, 27, kuro[0])      # circular PVC/iron drainage weep pipe
    c.set(31, 28, pav[1]); c.set(31, 29, moss[2])
    c.set(17, 23, pav[2]); c.set(17, 24, pav[2])  # rain drip below step joint
    for mx, my, mcol in [
        (4, 29, moss[3]), (5, 29, moss[2]), (6, 30, moss[1]),
        (19, 29, moss[2]), (20, 29, moss[3]),
        (40, 29, moss[2]), (41, 29, moss[1]),
    ]:
        c.set(mx, my, mcol)

    # --- 3) 4 Crisp 3/4 Concrete/Granite Steps (Treads, Risers, Tactile Strip & Front Curb) ---
    for idx, (x0, x1, ty0, ty1, cy0) in enumerate(steps):
        # Back (north) material-tinted dark stone outline at ty0 - 1
        c.hline(x0, x1, ty0 - 1, stone[1] if idx < 3 else stone[0])
        if idx == 0:
            c.vline(0, ty0, cy0 + 2, stone[1])

        # 3/4 Top Concrete/Granite Tread Surface (y=ty0..ty1)
        for y in range(ty0, ty1 + 1):
            for x in range(x0, x1 + 1):
                if x == 0 and idx == 0:
                    c.set(x, y, stone[2])
                    continue
                if y == ty0:
                    # Sunlit north-top bevel of concrete tread
                    col = white[6] if x < x1 - 1 else conc[6]
                elif x in (x0, x0 + 1) and idx > 0:
                    # Crisp sunlit concrete step nosing + anti-slip micro-grooves!
                    if x == x0:
                        col = white[6] if y < ty1 else conc[6]
                    else:
                        col = conc[4] if (y % 2 == 0) else conc[6]
                elif y >= ty1 - 1:
                    # Slight concave shadow just behind raised front curb (갓돌)
                    col = conc[4] if ((x + y) % 3 != 0) else pav[4]
                else:
                    # Textured bush-hammered granite tread (sunlit top-left, subtle aggregate speckle)
                    hval = (x * 5 + y * 9) % 11
                    if hval == 0:
                        col = white[5]
                    elif hval == 4:
                        col = stone[5]
                    else:
                        col = conc[6] if (x - x0 + y - ty0) < 11 else conc[5]
                c.set(x, y, col)

        # Tactile yellow safety nosing blocks on outermost ground entry step (Step 0, x=1..2)
        if idx == 0:
            for y in range(ty0 + 1, ty1 + 1):
                c.set(1, y, yel[5] if y % 2 == 0 else yel[4])
                c.set(2, y, org[3] if y % 2 == 1 else yel[4])

        # Vertical west-facing riser shadow & crease where each higher step rises from lower tread!
        if idx > 0:
            prev_ty1 = steps[idx - 1][3]
            # Cast 1px contact shadow onto the right edge of the lower tread (x = x0 - 1)
            for y in range(steps[idx - 1][2], prev_ty1 + 1):
                c.set(x0 - 1, y, conc[3] if y < prev_ty1 - 1 else conc[2])
            # Exposed vertical concrete riser wall above the lower step's curb (y = ty0..steps[idx-1][2]-1)
            for y in range(ty0, steps[idx - 1][2]):
                c.set(x0 - 1, y, stone[1])
            # Vertical step-joint seam extending through curb transition
            for y in range(prev_ty1 + 1, cy0 + 3):
                c.set(x0, y, stone[2] if y <= cy0 + 1 else stone[1])

        # Raised Concrete/Granite Front Curb (갓돌, y = cy0 .. cy0+1)
        for x in range(x0 + (1 if idx == 0 else 0), x1 + 1):
            c.set(x, cy0, white[6] if x < x1 else white[5])      # bright sunlit top lip of curb
            c.set(x, cy0 + 1, conc[4] if x < x1 else conc[3])    # vertical front face of curb

    # --- 4) Tubular Brushed-Stainless Safety Handrail along Back (North) Edge ---
    # Railing slopes smoothly up 1px every 4px in x across Steps 0..2, then levels off across Step 3 landing!
    def rail_top_y(x: int) -> int:
        if x >= 36:
            return 0
        # x=2 -> y=8, x=14 -> y=5, x=26 -> y=2, x=35 -> y=0
        return max(0, 8 - ((x - 2) // 4))

    # 4 vertical stainless stanchion posts bolted into treads (x=3, 15, 27, 43)
    post_specs = [
        (3,  13),
        (15, 10),
        (27, 7),
        (43, 4),
    ]
    for px, base_y in post_specs:
        ry = rail_top_y(px)
        for y in range(ry + 1, base_y + 1):
            c.set(px, y, cw[5] if y < base_y else steel[4])
            c.set(px + 1, y, kuro[2])  # dark stainless cylinder shadow edge
        # Bolted stainless base flange + 1px cast shadow on concrete tread
        c.set(px - 1, base_y, steel[3])
        c.set(px + 2, base_y, conc[3])
        c.set(px + 1, base_y + 1, conc[3])

    # Curved entry return loop on west end (x=1..2, y=8..12)
    c.set(1, 9, kuro[2]); c.set(1, 10, cw[5]); c.set(1, 11, white[6]); c.set(1, 12, steel[3])
    c.set(2, 12, steel[4])

    # Sloped parallel mid-rail (3px below top handrail)
    for x in range(3, 48):
        my = rail_top_y(x) + 3
        # Only draw mid-rail above the concrete tread outline
        step_idx = min(3, x // 12)
        tread_outline_y = steps[step_idx][2] - 1
        if my < tread_outline_y:
            c.set(x, my, steel[5] if x % 3 != 0 else cw[4])
            if my + 1 < tread_outline_y:
                c.set(x, my + 1, kuro[2])

    # Continuous brushed-stainless top handrail tube (2px thick: bright specular top + dark underside)
    for x in range(2, 48):
        ty = rail_top_y(x)
        c.set(x, ty, white[6] if (x % 5 != 4) else cw[5])
        c.set(x, ty + 1, steel[2] if x < 36 else kuro[2])
        # Subtle dark top outline only where ty > 0 so silhouette pops against light map floors too!
        if ty > 0:
            c.set(x, ty - 1, kuro[2])

    return c.save("jp-ogv2-side-stair-l.png")


def main() -> None:
    paths = [
        gen_sf_office_5_r(),
        _build_sf_office_6(door_col=1, filename="jp-ogv2-sf-office-6-L.png"),
        _build_sf_office_6(door_col=3, filename="jp-ogv2-sf-office-6-R.png"),
        _build_sf_office_7(door_col=1, filename="jp-ogv2-sf-office-7-L.png"),
        _build_sf_office_7(door_col=4, filename="jp-ogv2-sf-office-7-R.png"),
        gen_side_stair_l(),
    ]
    for p in paths:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
