#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b20_underpass-entr.

Generates 3 Gold-standard 3/4 top-down RPG urban infrastructure objects for `jp-city`:
  1. jp-ogv2-underpass-entrance.png (64x64, 4x4) - Pedestrian underpass stair/tunnel entrance
  2. jp-ogv2-via-pier.png           (16x64, 1x4) - Concrete viaduct support pier column
  3. jp-ogv2-via-span.png           (16x64, 1x4) - Seamless overhead viaduct deck & box-girder span

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
top-left lighting, bottom-right opaque grounded shadows, and material-tinted outlines
(zero #000000 pure black pixels).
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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-underpass-entrance.png (64x64, 4x4)
#    Japanese Urban Pedestrian Underpass Stair / Tunnel Entrance
# =============================================================================
def gen_underpass_entrance() -> Path:
    c = Canvas(64, 64)
    conc, pave, asph = R["concrete"], R["pavement"], R["asphalt"]
    steel, tile, cw, white = R["steel"], R["tile"], R["coolwhite"], R["white"]
    cream, straw, stone, moss = R["cream"], R["straw"], R["stone"], R["moss"]
    yel, org, blue, teal = R["yellow"], R["orange"], R["blue"], R["teal"]
    ink, kuro, cha = R["ink"], R["kuro"], R["cha"]

    # --- 1. Bottom-Right Opaque Grounded Contact Shadows ---
    # Right parapet cast shadow along x=61..62, y=4..62
    for y in range(4, 62):
        c.shadow(61, y, inner=True)
        if y >= 6:
            c.shadow(62, y, inner=False)
    # South ground shadow under left & right wing-wall piers and flush curb
    for x in range(3, 62):
        if 15 <= x <= 48:
            c.shadow(x, 61, inner=True)
            c.shadow(x, 62, inner=False)
        else:
            c.shadow(x, 61, inner=True)
            if 4 <= x <= 61:
                c.shadow(x, 62, inner=False)

    # --- 2. Outer U-Shaped Architectural Concrete Parapet Coping (3/4 Top Plane) ---
    # North coping top (x=2..60, y=1..6)
    c.hline(3, 42, 1, conc[1])
    c.hline(43, 59, 1, conc[0])
    for y in range(2, 7):
        for x in range(2, 61):
            if x == 2:
                c.set(x, y, conc[1] if y == 2 else conc[2])
            elif x == 60:
                c.set(x, y, conc[0])
            elif y == 2:
                c.set(x, y, conc[6] if x < 36 else conc[5])
            elif y == 6 and 12 <= x <= 51:
                # Crisp sunlit south overhang lip above portal headwall
                c.set(x, y, conc[6] if x < 38 else conc[5])
            else:
                # Subtle top-left to right concrete slab gradient + precast joints
                if x in (13, 25, 38, 50):
                    c.set(x, y, conc[2])
                elif x in (14, 26, 39, 51):
                    c.set(x, y, conc[6] if x < 40 else conc[5])
                else:
                    base_idx = 5 if (x + y < 34) else 4
                    if (x * 3 + y * 5) % 13 == 0:
                        c.set(x, y, pave[base_idx])
                    else:
                        c.set(x, y, conc[base_idx])

    # Left wing-wall 3/4 coping top (x=2..11, y=6..50)
    for y in range(6, 51):
        for x in range(2, 12):
            if x == 2:
                c.set(x, y, conc[1])
            elif x == 3:
                c.set(x, y, conc[6] if y < 34 else conc[5])
            elif x == 11:
                c.set(x, y, conc[5] if y < 36 else conc[4])
            elif y in (16, 27, 38):
                c.set(x, y, conc[2])
            elif y in (17, 28, 39):
                c.set(x, y, conc[6] if x < 8 else conc[5])
            else:
                idx = 5 if y < 24 else 4
                c.set(x, y, pave[idx] if ((x + y * 2) % 11 == 0) else conc[idx])

    # Right wing-wall 3/4 coping top (x=52..60, y=6..50)
    for y in range(6, 51):
        for x in range(52, 61):
            if x == 60:
                c.set(x, y, conc[0])
            elif x == 59:
                c.set(x, y, conc[2])
            elif x == 52:
                # Sunlit inner-west coping bevel catching top-left light
                c.set(x, y, conc[6] if y < 30 else conc[5])
            elif y in (16, 27, 38):
                c.set(x, y, conc[2])
            elif y in (17, 28, 39):
                c.set(x, y, conc[5])
            else:
                idx = 4 if y < 28 else 3
                c.set(x, y, pave[idx] if ((x * 2 + y) % 11 == 0) else conc[idx])

    # Subtle weathered rain/moss flecks on outer concrete coping corners
    for mx, my, mcol in [
        (3, 14, stone[3]), (4, 15, moss[2]), (3, 39, moss[2]),
        (58, 15, stone[2]), (58, 29, moss[1]), (57, 40, stone[2]),
    ]:
        c.set(mx, my, mcol)

    # --- 3. Parapet-Mounted Tubular Steel Safety Guardrails (Top Perimeter) ---
    # North tubular steel safety rail (y=2..3, x=5..57)
    for x in range(5, 58):
        c.set(x, 2, steel[6] if x < 42 else steel[5])
        if x in (6, 16, 26, 37, 47, 56):
            c.set(x, 3, steel[2])
            c.set(x + 1, 4, conc[2])  # tiny post shadow on concrete coping
        else:
            c.set(x, 3, steel[3])
    # Left parapet tubular steel guardrail (x=4..5, y=3..47)
    for y in range(3, 48):
        c.set(4, y, steel[6] if y < 34 else steel[5])
        c.set(5, y, steel[3] if (y % 9 != 0) else steel[1])
        if y in (8, 17, 26, 35, 44):
            c.set(6, y, steel[2])
            c.set(6, y + 1, conc[2])
    # Right parapet tubular steel guardrail (x=56..57, y=3..47)
    for y in range(3, 48):
        c.set(56, y, steel[5] if y < 34 else steel[4])
        c.set(57, y, steel[2] if (y % 9 != 0) else steel[1])
        if y in (8, 17, 26, 35, 44):
            c.set(58, y, steel[1])
            c.set(58, y + 1, conc[2])

    # --- 4. North Vertical Portal Headwall, Signboard & Yellow-Black Safety Header ---
    # Overhang shadow under north coping (y=7, x=12..51)
    c.hline(12, 51, 7, conc[0])

    # Weathered architectural concrete portal lintel (y=8..13, x=12..51)
    for y in range(8, 14):
        for x in range(12, 52):
            if x < 20:
                col = conc[3] if ((x + y) % 7 != 0) else pave[3]
            elif x < 44:
                col = conc[3] if y < 11 else conc[2]
            else:
                col = conc[2] if ((x + y) % 5 != 0) else pave[2]
            c.set(x, y, col)
    # Concrete formwork tie-cone holes & water-streak patina on spandrels
    for tx, ty in [(14, 9), (17, 9), (14, 12), (17, 12), (46, 9), (49, 9), (46, 12), (49, 12)]:
        c.set(tx, ty, conc[1])
        c.set(tx, ty + 1, conc[4] if tx < 30 else conc[3])
    c.vline(13, 8, 13, pave[2])
    c.vline(50, 8, 13, conc[1])

    # Municipal Underpass Information Signboard (`地下横断歩道`, x=19..44, y=8..12)
    c.rect(19, 8, 44, 12, steel[1])
    c.hline(19, 43, 8, steel[5])
    c.vline(19, 8, 11, steel[5])
    c.rect(20, 9, 43, 11, blue[1])
    c.hline(20, 43, 9, blue[2])
    # Green/teal pedestrian exit/underpass badge on left of sign (x=20..24, y=9..11)
    c.rect(20, 9, 24, 11, teal[2])
    c.set(22, 9, white[6])   # pedestrian head/stairs glyph
    c.set(21, 10, white[6]); c.set(22, 10, white[5]); c.set(23, 11, white[6])
    # Crisp white Japanese municipal signboard pixel-kanji strokes (`地 下 道` + down arrow)
    for kx in (27, 28, 30, 31, 33, 34, 36, 37, 38):
        c.set(kx, 9, white[6])
    for kx in (27, 29, 31, 33, 35, 37):
        c.set(kx, 10, cw[4])
    for kx in (26, 27, 28, 30, 31, 33, 34, 36, 38):
        c.set(kx, 11, white[5])
    # Downward guidance arrow on right of sign (x=40..42, y=9..11)
    c.set(41, 9, yel[5])
    c.hline(40, 42, 10, yel[5])
    c.set(41, 11, yel[4])

    # Yellow-and-Black Diagonal Height/Safety Header Strip (x=15..48, y=13..16)
    c.hline(15, 48, 13, steel[1])
    for y in range(14, 17):
        for x in range(15, 49):
            if x in (15, 48):
                c.set(x, y, steel[1])
                continue
            chevron = (x + y) % 6
            if chevron < 3:
                c.set(x, y, yel[5] if (y == 14 and chevron == 0) else (yel[4] if y < 16 else yel[3]))
            else:
                c.set(x, y, kuro[1] if y == 14 else kuro[0])

    # --- 5. Shadowed Underground Tunnel Portal + Warm Fluorescent Glow (y=17..28) ---
    # Ceramic-tiled portal jambs (left x=15..17, right x=46..48, y=17..27)
    for y in range(17, 28):
        is_mortar = (y % 3 == 0)
        # Left jamb (shaded east-facing + warm bounce)
        c.set(15, y, tile[2] if not is_mortar else tile[1])
        c.set(16, y, tile[3] if not is_mortar else tile[2])
        c.set(17, y, cream[2] if (19 <= y <= 25 and not is_mortar) else tile[1])
        # Right jamb (catching light + warm glow)
        c.set(46, y, cream[3] if (19 <= y <= 25 and not is_mortar) else tile[2])
        c.set(47, y, tile[4] if not is_mortar else tile[2])
        c.set(48, y, tile[3] if not is_mortar else tile[1])

    # Dark underground passage cavity (x=18..45, y=17..25)
    c.rect(18, 17, 45, 25, ink[0])
    # Chamfered portal upper corners
    c.set(18, 17, tile[1]); c.set(19, 17, kuro[1])
    c.set(45, 17, tile[1]); c.set(44, 17, kuro[1])
    c.hline(20, 43, 17, kuro[0])

    # Recessed inner tiled tunnel walls receding into darkness (x=18..21 & x=42..45, y=18..25)
    for y in range(18, 26):
        mortar = (y % 3 == 1)
        # Warm amber glow falloff from ceiling fluorescent strips
        c.set(18, y, cream[3] if not mortar else straw[2])
        c.set(19, y, straw[3] if (y < 23 and not mortar) else org[1])
        c.set(20, y, org[2] if y < 22 else cha[1])
        c.set(21, y, cha[0] if y < 23 else ink[1])

        c.set(45, y, cream[4] if not mortar else straw[2])
        c.set(44, y, straw[3] if (y < 23 and not mortar) else org[2])
        c.set(43, y, org[2] if y < 22 else cha[1])
        c.set(42, y, cha[0] if y < 23 else ink[1])

    # Twin recessed warm fluorescent ceiling fixtures + amber halo (x=22..28 & x=35..41)
    for lx0, lx1 in [(22, 28), (35, 41)]:
        c.hline(lx0 - 1, lx1 + 1, 18, org[3])
        c.hline(lx0, lx1, 18, yel[5])
        c.hline(lx0 + 1, lx1 - 1, 18, cream[6])
        c.hline(lx0, lx1, 19, yel[4])
        c.set(lx0 - 1, 19, org[2]); c.set(lx1 + 1, 19, org[2])
        # Soft vertical light wash in tunnel air
        c.hline(lx0 + 1, lx1 - 1, 20, org[1])
        c.hline(lx0 + 2, lx1 - 2, 21, cha[1])

    # Distant recessed ceiling fixture hint deep inside the passage (center x=30..33, y=20..24)
    c.hline(31, 32, 20, yel[3])
    c.set(30, 20, org[1]); c.set(33, 20, org[1])
    c.hline(29, 34, 24, ink[1])
    c.hline(30, 33, 25, asph[1])

    # Underground tunnel landing floor + warm golden light pools + drainage grate (y=25..28, x=16..47)
    for y in range(25, 29):
        for x in range(16, 48):
            if y == 28:
                # Steel drainage trench grate at foot of stairs
                c.set(x, y, kuro[0] if (x % 2 == 0) else steel[2])
                continue
            # Base dark subterranean landing stone
            col = asph[1] if ((x + y) % 3 != 0) else pave[1]
            # Warm fluorescent floor pools beneath left & right tunnel fixtures
            if (21 <= x <= 29) or (34 <= x <= 42):
                dist = min(abs(x - 25), abs(x - 38)) + abs(y - 26)
                if dist <= 2:
                    col = straw[3]
                elif dist <= 4:
                    col = straw[2] if y == 26 else pave[2]
                elif dist <= 5:
                    col = cha[2]
            c.set(x, y, col)

    # --- 6. Tiled Inner Cheek Retaining Walls (Left x=12..15, Right x=48..51, y=14..55) ---
    # As stairs rise southward to street level, exposed inner wall narrows near south threshold
    for y in range(14, 56):
        is_h_mortar = (y % 3 == 0)
        # Left inner wall faces East (in top-left self-shadow + warm tunnel bounce near north)
        x_in_l = 15 if y < 48 else 14
        for x in range(12, x_in_l + 1):
            is_v_mortar = ((x + (y // 3)) % 3 == 0)
            if is_h_mortar or is_v_mortar:
                col = tile[1] if y >= 28 else tile[2]
            elif y < 25 and x >= 14:
                col = cream[2]  # warm bounce from tunnel mouth
            else:
                col = tile[3] if x == 12 else tile[2]
            c.set(x, y, col)

        # Right inner wall faces West (catching direct top-left sunlight on upper tile courses!)
        x_in_r = 48 if y < 48 else 49
        for x in range(x_in_r, 52):
            is_v_mortar = ((x + (y // 3)) % 3 == 0)
            # Shadow boundary inside the pit (upper courses sunlit, deep bottom courses shaded)
            sunlit = (y - (x - 48) * 3) > 20
            if is_h_mortar or is_v_mortar:
                col = tile[3] if sunlit else tile[1]
            elif sunlit:
                col = cw[4] if x <= 49 else tile[5]
            elif y < 25 and x <= 49:
                col = cream[3]  # warm fluorescent bounce
            else:
                col = tile[3]
            c.set(x, y, col)

    # --- 7. Descending Concrete Stair Treads (x=16..47, y=29..55, 9 steps x 3px) ---
    # Step s=0 (bottom, y=29..31) up to Step s=8 (top street-level step, y=53..55)
    for s in range(9):
        y0 = 29 + s * 3  # 29, 32, 35, 38, 41, 44, 47, 50, 53
        # Overall daylight level increases from s=0 (deep) to s=8 (street surface)
        lit_lv = 2 if s <= 1 else (3 if s <= 4 else (4 if s <= 6 else 5))
        # Left parapet casts a diagonal shadow wider on deeper northern steps!
        shd_width = max(2, 9 - s)  # 9px wide at bottom step s=0 -> 2px at top step s=8

        for dy in range(3):
            y = y0 + dy
            for x in range(16, 48):
                in_left_shd = (x < 16 + shd_width)
                in_right_ao = (x >= 46)
                in_warm_glow = (s <= 2) and ((21 <= x <= 29) or (34 <= x <= 42))

                if dy == 0:
                    # North nosing edge of lower step / crisp anti-slip grooved nosing!
                    nosing_lv = min(6, lit_lv + 1)
                    if in_left_shd:
                        col = pave[max(1, nosing_lv - 2)]
                    elif in_warm_glow:
                        col = straw[3] if s <= 1 else cream[3]
                    elif in_right_ao:
                        col = pave[max(2, nosing_lv - 1)]
                    else:
                        # Subtle anti-slip tread groove rhythm
                        col = conc[nosing_lv] if (x % 2 == 0) else pave[nosing_lv]
                elif dy == 1:
                    # Horizontal concrete step tread
                    if in_left_shd:
                        col = pave[max(1, lit_lv - 2)]
                    elif in_warm_glow and s == 0:
                        col = straw[2]
                    elif in_right_ao:
                        col = pave[max(1, lit_lv - 1)]
                    else:
                        col = pave[lit_lv] if ((x + s) % 5 != 0) else conc[max(2, lit_lv - 1)]
                else:
                    # dy == 2: Riser shadow / step drop crease right below the higher step south of it
                    crease_lv = max(1, lit_lv - 2)
                    if in_left_shd:
                        col = asph[1] if s <= 3 else pave[1]
                    elif in_warm_glow and s == 0:
                        col = cha[2]
                    else:
                        col = pave[crease_lv]
                c.set(x, y, col)

    # Subtle central step wear & rainwater path texture
    for s in range(2, 8):
        yy = 29 + s * 3 + 1
        c.set(27 + (s % 2), yy, conc[min(5, 2 + s // 2)])
        c.set(36 - (s % 2), yy, conc[min(5, 2 + s // 2)])

    # --- 8. Descending Tubular Brushed-Steel Stair Handrails (Left & Right Inner Cheeks) ---
    for y in range(20, 56):
        # Left descending stainless-steel handrail (x=14..15)
        c.set(14, y, steel[6] if y >= 28 else steel[5])
        c.set(15, y, steel[3] if (y % 8 != 7) else steel[1])
        # Wall-anchor bracket & stanchion post every 8px
        if y in (23, 31, 39, 47, 54):
            c.set(13, y, steel[4])
            c.set(16, y + 1, pave[1])

        # Right descending stainless-steel handrail (x=48..49)
        c.set(48, y, steel[6] if y >= 26 else steel[5])
        c.set(49, y, steel[2] if (y % 8 != 7) else steel[1])
        if y in (23, 31, 39, 47, 54):
            c.set(50, y, steel[4])
            c.set(47, y + 1, pave[1])

    # Handrail curved terminal loops at street entry (y=55..57)
    c.set(13, 55, steel[6]); c.set(13, 56, steel[5]); c.set(14, 56, steel[2])
    c.set(50, 55, steel[6]); c.set(50, 56, steel[4]); c.set(49, 56, steel[2])

    # --- 9. South Street-Level Threshold + Yellow Tactile Blister Paving (y=56..60) ---
    # Crisp top step nosing at y=55 (x=16..47)
    for x in range(16, 48):
        c.set(x, 55, steel[5] if (x % 2 == 0 and x >= 18) else conc[5])
    c.set(16, 55, pave[3]); c.set(17, 55, pave[4])

    # Yellow tactile warning blocks (`点字ブロック`, x=16..47, y=56..58)
    for y in range(56, 59):
        for x in range(16, 48):
            tile_seam = (x % 4 == 0) or (y == 58)
            blister = (x % 4 in (1, 2)) and (y in (56, 57))
            if x < 18:
                # Slight cast shadow from left parapet pier
                c.set(x, y, yel[2] if tile_seam else yel[3])
            elif tile_seam:
                c.set(x, y, yel[2] if y == 58 else yel[3])
            elif blister:
                c.set(x, y, yel[5] if ((x + y) % 2 == 0) else yel[4])
            else:
                c.set(x, y, yel[4])

    # Flush concrete sidewalk entry curb (x=15..48, y=59..60)
    for x in range(15, 49):
        c.set(x, 59, conc[5] if (x % 8 != 0) else pave[3])
        c.set(x, 60, pave[2] if x < 38 else pave[1])

    # --- 10. South Parapet Wing-Wall Front Pillar Faces (y=50..60) ---
    # Left front pillar (x=2..14, y=50..60) & Right front pillar (x=49..60, y=50..60)
    for px0, px1, is_left in [(2, 14, True), (49, 60, False)]:
        # Coping front lip at y=50
        c.hline(px0 + 1, px1 - 1, 50, conc[6] if is_left else conc[5])
        c.set(px0, 50, conc[2]); c.set(px1, 50, conc[1] if is_left else conc[0])
        for y in range(51, 61):
            for x in range(px0, px1 + 1):
                if y == 60:
                    c.set(x, y, conc[0])
                elif x == px0:
                    c.set(x, y, conc[1] if is_left else conc[2])
                elif x == px1:
                    c.set(x, y, conc[1] if is_left else conc[0])
                elif y >= 58:
                    # Damp concrete plinth base
                    c.set(x, y, pave[2] if (y == 58 and is_left) else pave[1])
                elif y == 51:
                    c.set(x, y, conc[2])
                else:
                    base = conc[4] if (is_left and x < 9) else (conc[3] if is_left else conc[2])
                    if x == px0 + 1 and is_left:
                        base = conc[5]
                    c.set(x, y, base)

    # Left pillar plaque: Blue & white pedestrian underpass emblem (x=5..11, y=52..56)
    c.rect(5, 52, 11, 56, steel[1])
    c.hline(5, 10, 52, steel[5])
    c.rect(6, 53, 10, 55, blue[2])
    c.set(7, 53, white[6]); c.set(8, 54, white[6]); c.set(9, 55, white[5])
    c.set(6, 55, cw[4]); c.set(7, 55, cw[4])

    # Right pillar reflector: High-visibility yellow/black safety marker (x=52..57, y=52..56)
    c.rect(52, 52, 57, 56, steel[1])
    for ry in range(53, 56):
        for rx in range(53, 57):
            c.set(rx, ry, yel[5] if ((rx + ry) % 2 == 0) else kuro[1])
    c.set(54, 53, org[4]); c.set(55, 54, org[4])

    return c.save("jp-ogv2-underpass-entrance.png")


# =============================================================================
# Shared Elevated Viaduct Deck, Noise-Barrier Parapet & Box-Girder Fascia
# (16px wide, 100% horizontally tileable across x=0..15!)
# =============================================================================
def _draw_viaduct_upper_and_backdrop(c: Canvas) -> None:
    conc, pave, asph = R["concrete"], R["pavement"], R["asphalt"]
    steel, tile, cw = R["steel"], R["tile"], R["coolwhite"]
    stone, moss, yel = R["stone"], R["moss"], R["yellow"]
    ink, kuro, cha = R["ink"], R["kuro"], R["cha"]

    # --- Zone A: 3/4 Overhead Viaduct Deck (y=0..26, ~42% height) ---
    # 1) North acoustic noise-barrier wall coping & inner face (y=0..3)
    for x in range(16):
        is_seam = (x in (7, 15))
        c.set(x, 0, steel[0] if is_seam else steel[1])
        c.set(x, 1, conc[3] if is_seam else (cw[4] if x % 8 < 5 else conc[5]))
        c.set(x, 2, conc[2] if is_seam else conc[3])
        c.set(x, 3, asph[1])  # crisp 1px cast shadow from north parapet onto walkway

    # 2) North concrete cable-trough walkway + yellow safety line (y=4..6)
    for x in range(16):
        trough_joint = (x % 4 == 3)
        c.set(x, 4, pave[2] if trough_joint else conc[5])
        c.set(x, 5, pave[2] if trough_joint else (conc[4] if x % 2 == 0 else pave[4]))
        c.set(x, 6, yel[4] if (x % 4 != 3) else yel[2])

    # 3) Elevated railway crushed-ballast & PC sleeper track bed (y=7..20)
    for y in range(7, 21):
        for x in range(16):
            if y in (7, 20):
                # Ballast curb shoulders
                c.set(x, y, pave[2] if ((x + y) % 2 == 0) else stone[2])
                continue
            # Prestressed concrete sleepers at x in {1,2}, {5,6}, {9,10}, {13,14} (4px period!)
            xm = x % 4
            if xm in (1, 2) and 8 <= y <= 19:
                c.set(x, y, conc[4] if xm == 1 else conc[3])
            else:
                # Crushed granite ballast gravel texture
                h = (x * 3 + y * 5) % 4
                c.set(x, y, asph[2] if h == 0 else (pave[2] if h == 1 else (stone[2] if h == 2 else asph[3])))

    # Twin continuous welded steel rails (north rail y=9..10, south rail y=16..17)
    for ry in (9, 16):
        for x in range(16):
            clip = (x % 4 in (1, 2))
            c.set(x, ry, steel[6] if not clip else steel[5])
            c.set(x, ry + 1, cha[1] if clip else cha[2])  # iron-oxide rail web & clip shadow

    # 4) South maintenance walkway & drainage gutter (y=21..23)
    for x in range(16):
        joint = (x % 4 == 3)
        c.set(x, 21, pave[2] if joint else conc[4])
        c.set(x, 22, pave[2] if joint else pave[4])
        # Recessed drainage channel with cast-iron grate slots
        is_grate = (x in (2, 3, 10, 11))
        c.set(x, 23, steel[0] if is_grate else pave[1])

    # --- Zone B: Noise-Barrier Parapet Lip & Concrete Box-Girder Fascia (y=24..40) ---
    # 1) Galvanized steel inspection railing + sunlit noise-barrier parapet lip (y=24..26)
    for x in range(16):
        c.set(x, 24, steel[4] if (x in (3, 11)) else steel[6])
        panel_seam = (x in (0, 8))
        c.set(x, 25, conc[4] if panel_seam else conc[6])
        c.set(x, 26, conc[3] if panel_seam else conc[5])

    # 2) Acoustic noise-barrier parapet panels (y=27..30, two 8px bays: 0..7 & 8..15)
    for y in range(27, 31):
        for x in range(16):
            bx = x % 8
            if bx == 0:
                c.set(x, y, steel[2])  # H-beam pilaster groove
            elif bx == 1:
                c.set(x, y, conc[5] if y < 30 else conc[4])  # sunlit pilaster edge
            elif y == 28:
                # JR urban viaduct acoustic louver / route accent band
                c.set(x, y, tile[4] if bx < 5 else tile[3])
            elif y == 29:
                c.set(x, y, tile[2] if bx == 7 else conc[3])
            else:
                c.set(x, y, conc[4] if y == 27 else conc[3])

    # 3) Parapet cornice drip-edge & overhang shadow (y=31..32)
    for x in range(16):
        c.set(x, 31, conc[3] if (x % 8 == 0) else conc[5])
        c.set(x, 32, conc[1])

    # 4) Precast concrete box-girder web fascia with subtle girder ribs (y=33..40)
    for y in range(33, 41):
        for x in range(16):
            bx = x % 8
            if y == 39:
                c.set(x, y, conc[1] if bx != 3 else conc[2])
            elif y == 40:
                c.set(x, y, pave[0])
            elif bx == 3:
                # Subtle raised vertical girder stiffener rib (sunlit left face)
                c.set(x, y, conc[4] if y <= 35 else conc[3])
            elif bx == 4:
                # Shaded right side of vertical stiffener rib
                c.set(x, y, conc[1])
            else:
                base = conc[3] if y <= 35 else conc[2]
                # Formwork tie-cone dimples & rainwater weathering streaks
                if bx == 6 and y in (34, 37):
                    base = conc[1]
                elif bx == 1 and y == 38:
                    base = moss[1]
                elif (x + y) % 7 == 0 and y >= 36:
                    base = pave[2]
                c.set(x, y, base)

    # --- Zone C Base: Seamless Dark Underside Shadow Depth (y=41..63) ---
    # Deep soffit under box girder (y=41..47) with transverse cross-girder ribs
    for y in range(41, 48):
        for x in range(16):
            bx = x % 8
            if y <= 42:
                c.set(x, y, ink[0])
            elif bx == 3 and y <= 46:
                c.set(x, y, steel[1])  # recessed soffit cross-beam highlight
            elif bx == 4 and y <= 46:
                c.set(x, y, ink[0])
            else:
                c.set(x, y, kuro[0] if y <= 44 else asph[0])

    # Shadowed under-viaduct recessed wall / arch depth (y=48..61) + ground shadow (y=62..63)
    for y in range(48, 64):
        for x in range(16):
            if y == 62:
                c.set(x, y, ink[0])
            elif y == 63:
                c.set(x, y, ink[1])
            elif y == 50:
                c.set(x, y, asph[2])  # horizontal concrete tie-beam bevel in deep shadow
            elif y == 51:
                c.set(x, y, asph[1])
            elif y == 52:
                c.set(x, y, kuro[0])
            elif y >= 59:
                c.set(x, y, pave[0] if (x + y) % 2 == 0 else asph[0])
            else:
                c.set(x, y, asph[0] if ((x + y) % 4 != 0) else kuro[1])


# =============================================================================
# 2. jp-ogv2-via-pier.png (16x64, 1x4)
#    Elevated Viaduct Reinforced Concrete Support Pier Column
# =============================================================================
def gen_via_pier() -> Path:
    c = Canvas(16, 64)
    _draw_viaduct_upper_and_backdrop(c)

    conc, pave, stone, moss = R["concrete"], R["pavement"], R["stone"], R["moss"]
    steel, yel, blue, white = R["steel"], R["yellow"], R["blue"], R["white"]
    ink, kuro = R["ink"], R["kuro"]

    # --- 1. Box-Girder Stormwater Scupper Hopper (x=11..13, y=36..40) ---
    c.rect(11, 36, 13, 40, steel[1])
    c.vline(11, 36, 39, steel[4])
    c.set(12, 36, steel[5])
    c.set(12, 38, steel[3])

    # --- 2. Elastomeric Bridge Bearings (y=40..41, x=2..13) ---
    c.hline(2, 13, 40, kuro[0])
    for bx in (3, 4, 9, 10):
        c.set(bx, 40, steel[3])
        c.set(bx, 41, steel[1])

    # --- 3. Chamfered Reinforced Concrete Capital Bracket (Hammerhead Pier Cap, y=41..46) ---
    # y=41..43: wide pier cap (x=1..14), y=44: x=1..14, y=45: x=2..13, y=46: x=3..12 (45° chamfer!)
    cap_spans = [
        (41, 1, 14),
        (42, 1, 14),
        (43, 1, 14),
        (44, 2, 13),
        (45, 2, 13),
        (46, 3, 12),
    ]
    for y, x0, x1 in cap_spans:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, conc[1] if y >= 44 else conc[2])
            elif x == x1:
                c.set(x, y, conc[0])
            elif y == 41:
                # Sunlit top shelf of hammerhead bracket
                c.set(x, y, conc[5] if x < 8 else conc[4])
            elif x == x0 + 1:
                c.set(x, y, conc[5] if y <= 43 else conc[4])
            elif x >= x1 - 1:
                c.set(x, y, conc[1])
            elif y >= 45:
                # Shaded underside chamfer bevel
                c.set(x, y, conc[2] if x < 8 else conc[1])
            else:
                c.set(x, y, conc[4] if x < 7 else conc[3])

    # Rainwater drip patina under capital bracket
    c.set(6, 43, pave[2]); c.set(9, 43, stone[2]); c.set(8, 45, pave[1])

    # --- 4. Weathered Reinforced Concrete Support Pillar Shaft (y=47..59, x=2..12) ---
    # Deep neck shadow directly beneath chamfered capital overhang (y=47)
    c.hline(3, 11, 47, conc[1])
    c.set(2, 47, conc[0]); c.set(12, 47, conc[0])
    c.set(3, 47, conc[3])

    for y in range(48, 60):
        is_joint = (y in (51, 55))
        for x in range(2, 13):
            if x == 2:
                c.set(x, y, conc[0])
            elif x == 12:
                c.set(x, y, conc[0])
            elif x == 3:
                # Sunlit left vertical chamfer
                c.set(x, y, conc[5] if (y < 56 and not is_joint) else conc[4])
            elif x in (4, 5):
                if is_joint:
                    c.set(x, y, pave[2])
                else:
                    c.set(x, y, conc[4] if y < 57 else pave[3])
            elif x in (6, 7, 8):
                # Mid concrete face with formwork tie dimple & water-stain patina
                if is_joint:
                    col = pave[2] if x == 6 else pave[1]
                elif x == 7 and y in (49, 53, 57):
                    col = conc[2]  # formwork tie-rod hole
                elif x == 8 and y >= 53:
                    col = stone[2] if y < 57 else moss[1]  # vertical damp water-stain & moss!
                else:
                    col = conc[3] if x <= 7 else conc[2]
                c.set(x, y, col)
            elif x in (9, 10):
                # Shaded right concrete face + damp moss patina near base
                if y >= 57:
                    c.set(x, y, moss[1] if x == 9 else pave[1])
                elif is_joint:
                    c.set(x, y, conc[1])
                else:
                    c.set(x, y, conc[2] if (x == 9 and y < 53) else conc[1])
            else:
                # x == 11 (behind drainage pipe)
                c.set(x, y, conc[1])

    # Municipal pier inspection ID plate on pillar face (x=4..6, y=49..50)
    c.set(4, 49, blue[2]); c.set(5, 49, white[5]); c.set(6, 49, blue[2])
    c.set(4, 50, steel[2]); c.set(5, 50, steel[4]); c.set(6, 50, steel[2])

    # Caution yellow/charcoal vehicle clearance band near lower shaft (x=3..10, y=56)
    for x in range(3, 11):
        c.set(x, 56, yel[4] if (x % 2 == 1) else kuro[1])

    # --- 5. Bolted Vertical Steel/PVC Drainage Downpipe Along Right Side (y=41..60) ---
    # Pipe elbows around capital (x=12..13 at y=41..44, jogs to x=11..12 at y=45..60)
    for y in range(41, 45):
        c.set(12, y, steel[5])
        c.set(13, y, steel[2])
        c.set(14, y, steel[0])
    # 45-degree pipe elbow at y=45
    c.set(11, 45, steel[5]); c.set(12, 45, steel[3]); c.set(13, 45, steel[1])
    # Straight vertical downpipe along right side of shaft (x=11..12, y=46..60)
    for y in range(46, 61):
        if y in (48, 53, 58):
            # Bolted galvanized pipe-clamp bracket collar!
            c.set(10, y, steel[4])  # anchor bolt lug on concrete
            c.set(11, y, steel[6])  # bright clamp collar highlight
            c.set(12, y, steel[3])
            c.set(13, y, steel[0])
        else:
            c.set(11, y, steel[5] if y < 57 else steel[4])
            c.set(12, y, steel[2])
            c.set(13, y, ink[0])  # crisp cast shadow of pipe on right recess

    # --- 6. Stepped Concrete Footing Plinth & Grounded Shadow (y=60..63) ---
    # Plinth top bevel at y=60 (x=1..13)
    c.set(1, 60, conc[1])
    for x in range(2, 13):
        c.set(x, 60, conc[4] if x < 8 else (moss[2] if x == 9 else conc[3]))
    c.set(13, 60, conc[0])

    # Plinth vertical curb face at y=61 (x=1..13) with damp moss/water-stain patina
    c.set(1, 61, conc[0])
    for x in range(2, 13):
        if x in (8, 9):
            c.set(x, 61, moss[1])
        elif x < 7:
            c.set(x, 61, pave[2])
        else:
            c.set(x, 61, pave[1])
    c.set(13, 61, conc[0])

    # Grounded bottom-right contact shadow (y=61..63, x=2..15)
    c.set(14, 60, ink[0]); c.set(15, 60, ink[1])
    c.set(14, 61, ink[0]); c.set(15, 61, ink[1])
    c.hline(1, 13, 62, pave[0])
    c.set(14, 62, ink[0]); c.set(15, 62, ink[0])
    c.hline(0, 2, 63, ink[1])
    c.hline(3, 15, 63, ink[0])

    return c.save("jp-ogv2-via-pier.png")


# =============================================================================
# 3. jp-ogv2-via-span.png (16x64, 1x4)
#    Seamless Elevated Viaduct Overhead Deck & Box-Girder Span Segment
# =============================================================================
def gen_via_span() -> Path:
    c = Canvas(16, 64)
    _draw_viaduct_upper_and_backdrop(c)

    steel, asph = R["steel"], R["asphalt"]
    ink, kuro = R["ink"], R["kuro"]

    # Recessed under-viaduct utility conduit & ventilation louver grills (y=54..57)
    # Placed symmetrically in the two 8px bays (x=2..5 & x=10..13) for 100% seamless tiling!
    for gx0 in (2, 10):
        c.hline(gx0, gx0 + 3, 54, steel[2])
        c.hline(gx0, gx0 + 3, 55, ink[0])
        c.hline(gx0, gx0 + 3, 56, steel[1])
        c.hline(gx0, gx0 + 3, 57, kuro[0])
        c.set(gx0, 55, steel[1]); c.set(gx0 + 3, 55, steel[0])

    # Continuous horizontal utility cable conduit tucked in deep soffit shadow (y=48)
    for x in range(16):
        c.set(x, 48, steel[2] if (x % 4 == 1) else steel[1])
        c.set(x, 49, ink[0])

    # Subtle vertical shadow bays at x=0 and x=8 matching the 8px girder rib cadence
    for y in range(53, 59):
        c.set(0, y, asph[1])
        c.set(8, y, asph[1])

    return c.save("jp-ogv2-via-span.png")


def _assert_viaduct_seamless(pier_path: Path, span_path: Path) -> None:
    pier = Image.open(pier_path).convert("RGBA")
    span = Image.open(span_path).convert("RGBA")
    assert pier.size == (16, 64) and span.size == (16, 64)
    # Upper deck & box-girder fascia (y=0..35) must match cleanly at horizontal tile boundaries
    for y in range(0, 36):
        assert pier.getpixel((0, y)) == span.getpixel((0, y)), f"Left seam mismatch at y={y}"
        assert pier.getpixel((15, y)) == span.getpixel((15, y)), f"Right seam mismatch at y={y}"
        assert span.getpixel((0, y))[3] == 255 and span.getpixel((15, y))[3] == 255


def main() -> None:
    p1 = gen_underpass_entrance()
    p2 = gen_via_pier()
    p3 = gen_via_span()
    _assert_viaduct_seamless(p2, p3)
    for p in (p1, p2, p3):
        im = Image.open(p)
        print(f"Generated {p.name} ({im.width}x{im.height})")


if __name__ == "__main__":
    main()
