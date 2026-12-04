#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 17 (`b17_hs`).

Generates 6 Gold-standard 3/4 top-down RPG hospital/clinic interior objects for `jp-city`:
  1. jp-ogv2-in-hs-kids-mat.png      (32x32, 2x2) - Kids corner interlocking EVA puzzle mat
  2. jp-ogv2-in-hs-pickup-window.png (32x32, 2x2) - Pharmacy prescription pickup counter window
  3. jp-ogv2-in-hs-tv-wall.png       (32x32, 2x2) - Waiting room wall-mounted flatscreen TV
  4. jp-ogv2-in-hs-xray-viewer.png   (32x32, 2x2) - Wall-mounted two-bay medical X-ray lightbox
  5. jp-ogv2-in-hs-bench-row-n.png   (48x32, 3x2) - 3-seat beam waiting bench (facing North)
  6. jp-ogv2-in-hs-bench-row-s.png   (48x32, 3x2) - 3-seat beam waiting bench (facing South)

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
        """Paint ground/wall contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-hs-kids-mat.png (32x32, 2x2) - Kids Corner EVA Puzzle Mat
# =============================================================================
def gen_kids_mat() -> Path:
    c = Canvas(32, 32)
    red, aka = R["red"], R["aka"]
    blue, glass = R["blue"], R["glass"]
    yel, org = R["yellow"], R["orange"]
    grn, fol, teal = R["green"], R["foliage"], R["teal"]

    # Material palettes per quadrant: 0=Red(TL), 1=SkyBlue(TR), 2=Yellow(BL), 3=Green(BR)
    mats = {
        0: {
            "outline": red[0],
            "edge_top": red[1],
            "seam_dark": red[2],
            "mid_shd": aka[4],
            "mid": red[3],
            "mid_lit": red[4],
            "bevel_lt": aka[6],
            "bevel_hi": red[5],
        },
        1: {
            "outline": blue[0],
            "edge_top": blue[1],
            "seam_dark": blue[2],
            "mid_shd": glass[3],
            "mid": blue[3],
            "mid_lit": blue[4],
            "bevel_lt": blue[5],
            "bevel_hi": glass[6],
        },
        2: {
            "outline": yel[0],
            "edge_top": yel[1],
            "seam_dark": yel[2],
            "mid_shd": org[3],
            "mid": yel[3],
            "mid_lit": yel[4],
            "bevel_lt": org[5],
            "bevel_hi": yel[5],
            "front_face": org[2],
        },
        3: {
            "outline": grn[0],
            "edge_top": grn[1],
            "seam_dark": grn[2],
            "mid_shd": teal[2],
            "mid": grn[3],
            "mid_lit": grn[4],
            "bevel_lt": fol[6],
            "bevel_hi": grn[5],
            "front_face": grn[1],
        },
    }

    # Build top-plane ownership map (x=2..29, y=2..27) with rounded mat corners
    grid: dict[tuple[int, int], int] = {}
    corners_cut = {(2, 2), (29, 2), (2, 27), (29, 27)}
    for y in range(2, 28):
        for x in range(2, 30):
            if (x, y) in corners_cut:
                continue
            q = (0 if x <= 15 else 1) if y <= 14 else (2 if x <= 15 else 3)
            grid[(x, y)] = q

    # Classic rounded-neck interlocking puzzle tabs matching legacy orientation:
    # 1) Red (0) -> SkyBlue (1): right-pointing tab across x=15|16 at y=6..10
    for y in range(7, 10):
        grid[(16, y)] = 0
    for y in range(6, 11):
        grid[(17, y)] = 0
    for y in range(7, 10):
        grid[(18, y)] = 0

    # 2) Red (0) -> Yellow (2): downward-pointing tab across y=14|15 at x=6..10
    for x in range(7, 10):
        grid[(x, 15)] = 0
    for x in range(6, 11):
        grid[(x, 16)] = 0
    for x in range(7, 10):
        grid[(x, 17)] = 0

    # 3) SkyBlue (1) -> Green (3): downward-pointing tab across y=14|15 at x=20..24
    for x in range(21, 24):
        grid[(x, 15)] = 1
    for x in range(20, 25):
        grid[(x, 16)] = 1
    for x in range(21, 24):
        grid[(x, 17)] = 1

    # 4) Yellow (2) -> Green (3): right-pointing tab across x=15|16 at y=19..23
    for y in range(20, 23):
        grid[(16, y)] = 2
    for y in range(19, 24):
        grid[(17, y)] = 2
    for y in range(20, 23):
        grid[(18, y)] = 2

    # Paint top surface with crisp per-piece sunlit top/left bevels, dark bottom/right bevels,
    # and soft spongy EVA foam grain
    for (x, y), q in grid.items():
        m = mats[q]
        up = grid.get((x, y - 1))
        dn = grid.get((x, y + 1))
        lt = grid.get((x - 1, y))
        rt = grid.get((x + 1, y))

        # Outer perimeter rim (1px material-tinted contour)
        if up is None:
            col = m["edge_top"] if x < 24 else m["outline"]
        elif rt is None:
            col = m["outline"]
        elif lt is None:
            col = m["edge_top"] if y < 22 else m["seam_dark"]
        elif dn is None:
            col = m["seam_dark"]
        # Interior puzzle joint bevels (every piece has bright upper/left & dark lower/right rim!)
        elif dn != q:
            col = m["seam_dark"] if x < 24 else m["outline"]
        elif up != q:
            col = m["bevel_hi"]
        elif rt != q:
            col = m["seam_dark"]
        elif lt != q:
            col = m["bevel_lt"]
        # Just inside outer mat perimeter: bright sunlit top/left bevel & shaded right/bottom bevel
        elif grid.get((x, y - 2)) is None:
            col = m["bevel_hi"] if x < 27 else m["mid_lit"]
        elif grid.get((x - 2, y)) is None:
            col = m["bevel_lt"] if y < 25 else m["mid_lit"]
        elif grid.get((x + 2, y)) is None:
            col = m["seam_dark"] if y > 5 else m["mid_shd"]
        elif grid.get((x, y + 2)) is None:
            col = m["mid_shd"]
        else:
            # Soft spongy EVA foam interior with subtle embossed inner cushion pad & micro-dimples
            lx = x - (2 if q in (0, 2) else 16)
            ly = y - (2 if q in (0, 1) else 15)
            # Subtle inner embossed border groove 3px inside each tile's core
            in_pad_top = (ly == 3 and 4 <= lx <= 9)
            in_pad_lt = (lx == 3 and 4 <= ly <= 8)
            in_pad_bot = (ly == 9 and 4 <= lx <= 9)
            in_pad_rt = (lx == 10 and 4 <= ly <= 8)
            if in_pad_top or in_pad_lt:
                col = m["mid_shd"]
            elif in_pad_bot or in_pad_rt:
                col = m["bevel_lt"] if q != 2 else m["bevel_hi"]
            else:
                # Top-left to bottom-right soft foam gradient + subtle 2px EVA dimple texture
                d = lx + ly
                dimple = ((x // 2 + y // 2) % 3 == 0) and (x % 2 == 0)
                if d < 10:
                    col = m["mid_lit"] if not dimple else m["mid"]
                elif d > 16:
                    col = m["mid_shd"] if dimple else m["mid"]
                else:
                    col = m["mid"] if not dimple else m["mid_lit"]

        c.set(x, y, col)

    # Outer fitted EVA border-strip micro-notches (subtle 1px dovetail ticks along outer rim)
    for tx in (6, 11, 19, 24):
        q_t = grid[(tx, 3)]
        c.set(tx, 3, mats[q_t]["mid_lit"])
        q_b = grid[(tx, 26)]
        c.set(tx, 26, mats[q_b]["seam_dark"])
    for ty in (6, 10, 19, 23):
        q_l = grid[(3, ty)]
        c.set(3, ty, mats[q_l]["mid"])
        q_r = grid[(28, ty)]
        c.set(28, ty, mats[q_r]["outline"])

    # 3/4 Front Vertical EVA Foam Thickness Lip (y=28..29, x=2..29)
    for x in range(3, 29):
        q_front = 2 if x <= 15 else 3
        mf = mats[q_front]
        if x == 15:
            # Interlocking seam on the front thickness!
            c.set(x, 28, mats[2]["outline"])
            c.set(x, 29, mats[2]["outline"])
        elif x == 16:
            c.set(x, 28, mats[3]["mid"])
            c.set(x, 29, mats[3]["outline"])
        else:
            c.set(x, 28, mf["front_face"])
            c.set(x, 29, mf["outline"])
    # Rounded front bottom corner pixels at x=2, x=29 on y=28
    c.set(2, 28, mats[2]["outline"])
    c.set(29, 28, mats[3]["outline"])

    # Flush subtle bottom-right floor contact shadow
    for x in range(4, 30):
        c.shadow(x, 30, inner=(x <= 27))
    for y in range(4, 30):
        c.shadow(30, y, inner=(y <= 27))

    return c.save("jp-ogv2-in-hs-kids-mat.png")


# =============================================================================
# 2. jp-ogv2-in-hs-pickup-window.png (32x32, 2x2) - Pharmacy Pickup Window
# =============================================================================
def gen_pickup_window() -> Path:
    c = Canvas(32, 32)
    white, cw = R["white"], R["coolwhite"]
    glass, tile, blue = R["glass"], R["tile"], R["blue"]
    midori, teal, grn = R["midori"], R["teal"], R["green"]
    steel, kuro = R["steel"], R["kuro"]
    yel, org, red, stone = R["yellow"], R["orange"], R["red"], R["stone"]

    # --- Ground Contact Shadow (bottom & right) ---
    for y in range(29, 31):
        for x in range(4, 31):
            if y == 30 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 29))
    for y in range(14, 30):
        c.shadow(30, y, inner=(y < 27))

    # --- White Counter 3/4 Top Plane (y=11..20, x=2..29) ---
    for y in range(11, 20):
        for x in range(2, 30):
            if y == 11 and (x == 2 or x == 29):
                continue
            if y == 11:
                c.set(x, y, cw[1] if x < 20 else cw[0])
            elif x == 2:
                c.set(x, y, cw[2] if y < 17 else cw[1])
            elif x == 29:
                c.set(x, y, cw[0])
            elif y == 19:
                # Bright overhanging front bullnose highlight
                c.set(x, y, white[6] if x < 22 else cw[5])
            else:
                # Sterile hospital-white solid-surface counter top with subtle top-left sheen
                if x + y < 24:
                    col = white[6] if ((x + y) % 5 != 0) else cw[5]
                elif x + y > 38:
                    col = cw[4]
                else:
                    col = white[5] if ((x * 2 + y) % 4 != 0) else cw[5]
                c.set(x, y, col)

    # Counter front bullnose vertical thickness (y=20, x=2..29)
    c.hline(2, 29, 20, cw[3])
    c.hline(19, 28, 20, cw[2])
    c.set(2, 20, cw[1])
    c.set(29, 20, cw[0])

    # --- Rear Framed Clear Partition & Pass-Through Gap (x=5..26, y=2..14) ---
    # White enameled header bar (y=2..5, x=5..26)
    c.hline(6, 25, 2, cw[1])
    c.hline(5, 26, 3, white[6])
    c.set(5, 3, cw[2]); c.set(26, 3, cw[1])
    c.hline(5, 26, 4, cw[5])
    c.set(5, 4, white[5]); c.set(26, 4, cw[0])
    c.hline(5, 26, 5, cw[3])
    c.set(5, 5, cw[2]); c.set(26, 5, cw[0])

    # Vertical partition posts: left x=5..6, right x=25..26 (y=5..14)
    for y in range(5, 14):
        c.set(5, y, cw[2] if y > 6 else cw[3])
        c.set(6, y, white[6] if y < 11 else white[5])
        c.set(25, y, cw[3] if y < 11 else cw[2])
        c.set(26, y, cw[0])
    # Brushed-steel mounting shoes anchoring posts into counter at y=14
    c.set(5, 14, steel[2]); c.set(6, 14, steel[5])
    c.set(25, 14, steel[4]); c.set(26, 14, steel[1])

    # Transparent Acrylic/Glass Pane (x=7..24, y=6..13) + Pass-Through Slot (x=10..21, y=10..13)
    for y in range(6, 14):
        for x in range(7, 25):
            in_gap = (10 <= x <= 21 and y >= 10)
            if in_gap:
                # Open pass-through gap (아래 건넴 틈): recessed dark interior depth + stainless sill
                if y == 13:
                    c.set(x, y, cw[3] if x < 18 else cw[2])
                elif y == 10:
                    c.set(x, y, R["ink"][0])
                else:
                    c.set(x, y, glass[0] if y == 11 else tile[1])
                continue

            # Etched polished edge around the pass-through arch cutout
            if y == 9 and 10 <= x <= 21:
                c.set(x, y, glass[6] if x < 17 else glass[5])
                continue
            if x in (9, 22) and y >= 9:
                c.set(x, y, glass[5] if x == 9 else glass[4])
                continue
            if y == 13:
                c.set(x, y, glass[4])
                continue

            # Subtle pharmacy interior silhouette behind upper glass
            base = glass[2] if y >= 8 else glass[1]
            if y == 6:
                base = glass[0]
            elif 14 <= x <= 20 and y in (7, 8):
                base = tile[2]  # subtle dim shelf silhouette behind glass
            c.set(x, y, base)

    # Crisp diagonal specular reflections across the clear partition (사선 반사)
    for x, y, gcol in [
        (8, 11, glass[5]), (9, 10, glass[6]), (10, 9, white[6]), (11, 8, glass[6]), (12, 7, glass[5]), (13, 6, glass[4]),
        (9, 11, glass[4]), (10, 8, glass[5]), (11, 7, glass[6]), (12, 6, glass[5]),
        (14, 8, glass[5]), (15, 7, glass[6]), (16, 6, glass[5]),
    ]:
        c.set(x, y, gcol)

    # --- Props on Counter Top (y=13..18) ---
    # 1) Sky-blue molded plastic pickup tray centered in front of slot (x=11..20, y=14..18)
    c.hline(12, 20, 18, cw[2])  # subtle tray contact shadow on white counter
    c.vline(21, 15, 18, cw[3])
    for y in range(14, 18):
        for x in range(11, 21):
            if y == 14:
                c.set(x, y, blue[5] if x < 18 else blue[4])
            elif y == 17:
                c.set(x, y, blue[3] if x < 17 else blue[2])
            elif x == 11:
                c.set(x, y, blue[5])
            elif x == 20:
                c.set(x, y, blue[2])
            else:
                # Recessed inner blue tray well
                c.set(x, y, blue[2] if y == 15 else blue[3])

    # White prescription medicine envelope resting inside the sky-blue tray (x=13..17, y=15..16)
    c.hline(13, 17, 15, white[6])
    c.hline(13, 17, 16, cw[4])
    c.set(14, 15, red[3])    # red pharmacy stamp dot (処方箋/薬)
    c.set(16, 15, blue[4])   # tiny printed text tick

    # 2) Left counter prop: yellow prescription slip pad (x=4..8, y=15..17)
    c.hline(4, 8, 15, yel[5])
    c.hline(4, 8, 16, yel[4])
    c.set(5, 16, stone[2]); c.set(7, 16, stone[2])
    c.hline(4, 8, 17, org[3])
    c.set(9, 17, cw[3])

    # 3) Right counter prop: clinic sanitizer pump / queue stand with green cross (x=23..26, y=13..17)
    c.set(24, 13, steel[4]); c.set(25, 13, steel[3])  # pump nozzle
    c.rect(23, 14, 26, 17, white[6])
    c.vline(26, 14, 17, cw[3])
    c.hline(23, 26, 17, cw[2])
    c.set(24, 15, grn[4]); c.set(25, 15, teal[3])     # crisp green clinic label
    c.set(24, 16, teal[4])
    c.set(27, 17, cw[3])

    # --- Front Vertical Pale-Green Clinic Apron (앞면 연녹 판, y=21..29, x=3..28) ---
    # Under-bullnose shadow line (y=21)
    c.hline(3, 28, 21, midori[2])
    c.set(3, 21, midori[1]); c.set(28, 21, midori[0])

    # 3 recessed celadon/pale-mint laminate bays separated by satin-aluminum stiles at x=10, 21
    for y in range(22, 28):
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, midori[3] if y < 26 else midori[2])
            elif x == 28:
                c.set(x, y, midori[1] if y < 25 else midori[0])
            elif x in (10, 21):
                # Brushed aluminum vertical divider stile
                c.set(x, y, cw[4] if y < 25 else cw[2])
            elif x in (11, 22):
                c.set(x, y, midori[5])
            elif y == 22:
                c.set(x, y, teal[5] if x < 20 else midori[6])
            elif y == 27:
                c.set(x, y, midori[4] if x < 20 else midori[3])
            else:
                # Subtle pale-green clinical panel sheen
                if x + y < 34:
                    col = midori[7] if ((x + y) % 4 == 0) else midori[6]
                elif x > 22:
                    col = midori[5] if y < 25 else midori[4]
                else:
                    col = midori[6] if ((x + y * 2) % 5 != 0) else teal[5]
                c.set(x, y, col)

    # Recessed brushed-steel kickplate base (y=28..29, x=3..28)
    c.hline(3, 28, 28, steel[2])
    for sx in (5, 12, 23):
        c.set(sx, 28, steel[3])
    c.hline(3, 28, 29, midori[0])
    c.hline(4, 27, 29, steel[0])

    return c.save("jp-ogv2-in-hs-pickup-window.png")


# =============================================================================
# 3. jp-ogv2-in-hs-tv-wall.png (32x32, 2x2) - Waiting Room Wall-Mounted TV
# =============================================================================
def gen_tv_wall() -> Path:
    c = Canvas(32, 32)
    kuro, steel = R["kuro"], R["steel"]
    glass, tile = R["glass"], R["tile"]
    fol, midori, grn = R["foliage"], R["midori"], R["green"]
    navy = R["navy"]

    # --- Rear Steel Wall-Mount Bracket (벽 받침, peeking at top y=4..5 & side gap x=29) ---
    c.hline(11, 19, 4, steel[1])
    c.hline(10, 20, 5, steel[3])
    c.set(10, 5, steel[1]); c.set(20, 5, steel[0])
    c.set(12, 5, steel[5]); c.set(18, 5, steel[5])  # mounting bolts
    # Side tilt-arm glimpse behind right edge of TV
    c.vline(29, 9, 23, R["ink"][0])
    c.set(29, 13, steel[2]); c.set(29, 14, steel[1])

    # --- Downward & Right Wall Cast Shadow (아래로 그늘이 진다) ---
    for x in range(3, 30):
        c.shadow(x, 25, inner=True)
    for x in range(4, 30):
        c.shadow(x, 26, inner=(8 <= x <= 23))
    for x in range(6, 27):
        c.shadow(x, 27, inner=False)
    for y in range(8, 26):
        c.shadow(30, y, inner=False)
    # Subtle lower bracket feet under TV chin at y=25
    c.hline(8, 10, 25, kuro[1])
    c.hline(20, 22, 25, kuro[1])

    # --- Slim Dark TV Chassis with Bright 3/4 Top Thickness (위 두께 테가 밝고, x=2..28, y=6..24) ---
    # Top thickness plane (y=6..8)
    c.hline(3, 27, 6, kuro[2])
    for x in range(2, 29):
        if x in (2, 28):
            c.set(x, 7, kuro[2] if x == 2 else kuro[1])
        elif x in (9, 11, 13, 18, 20, 22):
            # Subtle top chassis heat-vent slots
            c.set(x, 7, kuro[4] if x < 16 else kuro[3])
        else:
            c.set(x, 7, kuro[6] if x < 14 else (kuro[5] if x < 23 else kuro[4]))
    # Crisp front-top bezel edge (y=8)
    c.hline(2, 28, 8, kuro[4])
    c.hline(17, 28, 8, kuro[3])
    c.set(2, 8, kuro[5]); c.set(28, 8, kuro[1])

    # Left, right, and lower chin bezel (y=9..24)
    for y in range(9, 25):
        # Left outer sunlit thickness (x=2) + inner bezel (x=3)
        c.set(2, y, kuro[4] if y < 17 else kuro[3])
        c.set(3, y, kuro[1])
        # Right inner bezel (x=27) + outer dark charcoal edge (x=28)
        c.set(27, y, kuro[1])
        c.set(28, y, kuro[0])

    # Chin bezel (y=22..24)
    c.hline(3, 27, 22, kuro[1])
    c.hline(3, 27, 23, kuro[2])
    c.set(2, 23, kuro[3]); c.set(28, 23, kuro[0])
    # Center silver brand badge & right standby green LED
    c.set(15, 23, steel[5]); c.set(16, 23, steel[3])
    c.set(24, 23, grn[2]); c.set(25, 23, grn[5])
    # Bottom chassis outline (y=24)
    c.hline(2, 28, 24, kuro[0])
    c.set(2, 24, kuro[1])

    # --- Dim Off-Like Screen with Muted Landscape Mass & Two Diagonal Reflections (x=4..26, y=9..21) ---
    for y in range(9, 22):
        for x in range(4, 27):
            # Soft muted landscape silhouette (흐린 풍경 덩이) inside dark powered-down LCD
            # Rolling distant hill profile across y=14..17
            hill_y = 16
            if 15 <= x <= 23:
                hill_y = 14 if 17 <= x <= 21 else 15
            elif 6 <= x <= 12:
                hill_y = 15 if 8 <= x <= 10 else 16

            if y < hill_y:
                # Dim slate-navy sky + faint horizontal cloud band at y=11..12
                if y in (11, 12) and 6 <= x <= 15:
                    col = tile[2] if y == 11 else glass[2]
                elif y <= 10:
                    col = glass[0] if x > 10 else navy[0]
                else:
                    col = glass[1] if (x + y) % 5 != 0 else tile[1]
            elif y == hill_y:
                # Soft muted ridge line
                col = midori[2] if 15 <= x <= 22 else fol[1]
            else:
                # Dark muted green-charcoal foreground mass
                col = fol[1] if (y < 19 and (x + y) % 3 == 0) else (midori[1] if y < 19 else fol[0])

            # Recessed 1px inner bezel shadow along top (y=9) & left (x=4)
            if y == 9 or x == 4:
                col = navy[0] if y < hill_y else fol[0]

            # Two diagonal specular reflection streaks (사선 반사 두 줄, bottom-left -> top-right)
            diag = x + y
            if diag in (29, 30) and y > 9 and x > 4:
                # Primary 2px diagonal reflection band
                if diag == 29 and 10 <= y <= 14:
                    col = glass[5]
                elif y < hill_y:
                    col = glass[4] if diag == 29 else tile[4]
                else:
                    col = midori[4] if diag == 29 else midori[3]
            elif diag == 33 and y > 9 and x < 26:
                # Secondary 1px companion reflection line
                col = glass[4] if y < hill_y else midori[3]

            c.set(x, y, col)

    return c.save("jp-ogv2-in-hs-tv-wall.png")


# =============================================================================
# 4. jp-ogv2-in-hs-xray-viewer.png (32x32, 2x2) - Two-Bay Medical Lightbox
# =============================================================================
def gen_xray_viewer() -> Path:
    c = Canvas(32, 32)
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    steel, kawara, tile = R["steel"], R["kawara"], R["tile"]
    grn, teal = R["green"], R["teal"]

    # --- Downward & Right Wall Cast Shadow (아래 그늘) ---
    for x in range(3, 30):
        c.shadow(x, 25, inner=True)
    for x in range(4, 30):
        c.shadow(x, 26, inner=(x <= 28))
    for x in range(6, 28):
        c.shadow(x, 27, inner=False)
    for y in range(7, 26):
        c.shadow(30, y, inner=(y < 24))

    # --- White Enameled Housing with Bright 3/4 Top Thickness (위 두께 테가 밝고, x=2..29, y=5..24) ---
    c.hline(3, 28, 5, cw[1])
    for y in (6, 7):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, cw[2])
            elif x == 29:
                c.set(x, y, cw[0])
            else:
                c.set(x, y, white[6] if (y == 6 or x < 18) else cw[5])
    # Front-top frame rim (y=8)
    c.hline(2, 29, 8, white[5])
    c.hline(18, 28, 8, cw[4])
    c.set(2, 8, cw[2]); c.set(29, 8, cw[0])

    # Vertical outer stiles (x=2..3, x=28..29) & center mullion (x=15..16) for y=9..21
    for y in range(9, 22):
        c.set(2, y, cw[2] if y < 18 else cw[1])
        c.set(3, y, white[5] if y < 17 else cw[4])
        c.set(15, y, white[5] if y < 17 else cw[4])
        c.set(16, y, cw[3] if y < 17 else cw[2])
        c.set(28, y, cw[3] if y < 17 else cw[2])
        c.set(29, y, cw[0])

    # --- Two Illuminated Diffuser Bays: Bay 1 (x=4..14, y=9..21) & Bay 2 (x=17..27, y=9..21) ---
    for bay_idx, bx0 in enumerate((4, 17)):
        bx1 = bx0 + 10  # 11px wide bay

        # Top stainless-steel film roller grip bar (y=9)
        for x in range(bx0, bx1 + 1):
            c.set(x, 9, steel[4] if (x % 3 != 0) else steel[2])
        c.set(bx0 + 2, 9, steel[6])
        c.set(bx1 - 2, 9, steel[5])

        # Luminous warm/cool LED diffuser halo around the clipped film (x=bx0, bx1 and y=21)
        for y in range(10, 22):
            c.set(bx0, y, cream[6] if y < 18 else cream[5])
            c.set(bx1, y, white[6] if y < 16 else cream[5])
        c.hline(bx0, bx1, 21, cream[6])

        # Clipped Radiograph Film Sheet (x=bx0+1..bx1-1, y=10..20 -> 9x11 px)
        # Soft cloudy grayscale film masses ONLY (흐린 회색 필름 덩이 — ZERO bone/rib shapes!)
        fx0, fx1 = bx0 + 1, bx1 - 1
        for y in range(10, 21):
            for x in range(fx0, fx1 + 1):
                lx = x - fx0   # 0..8
                ly = y - 10    # 0..10

                # Film outer 1px border (translucent backlit silver-blue margin)
                if ly == 0:
                    c.set(x, y, cw[3] if lx not in (2, 6) else steel[3])
                    continue
                if lx in (0, 8) or ly == 10:
                    c.set(x, y, cw[5] if (lx + ly) < 10 else cw[4])
                    continue

                # Soft cloudy dual-oval density field (non-skeletal misty blobs)
                if bay_idx == 0:
                    # Two soft vertical-oval mist clouds side by side
                    d1 = ((lx - 2.3) / 1.8) ** 2 + ((ly - 5.2) / 3.4) ** 2
                    d2 = ((lx - 5.8) / 1.8) ** 2 + ((ly - 5.4) / 3.2) ** 2
                    d = min(d1, d2)
                else:
                    # Slightly asymmetric misty cloud pair so the two films look distinct
                    d1 = ((lx - 2.6) / 2.0) ** 2 + ((ly - 4.8) / 3.3) ** 2
                    d2 = ((lx - 5.9) / 1.6) ** 2 + ((ly - 5.8) / 2.8) ** 2
                    d = min(d1, d2)

                if d < 0.28:
                    col = cw[1]      # soft medium-gray cloud core (#8088a0)
                elif d < 0.58:
                    col = kawara[5] if (lx + ly) % 2 == 0 else cw[2]
                elif d < 0.92:
                    col = cw[3]
                elif d < 1.25:
                    col = cw[4] if (lx + ly) % 3 != 0 else tile[6]
                else:
                    col = cw[5] if ly < 7 else white[5]
                c.set(x, y, col)

        # Tiny white corner film ID label at top-right of each radiograph
        c.set(fx1 - 2, 11, white[6])
        c.set(fx1 - 1, 11, white[6])

    # --- Protruding Lower Control Trim & Small Switch (작은 스위치, y=22..24, x=2..29) ---
    c.hline(2, 29, 22, white[6])
    c.hline(19, 28, 22, cw[5])
    c.set(2, 22, cw[2]); c.set(29, 22, cw[0])

    c.hline(2, 29, 23, cw[3])
    c.hline(17, 28, 23, cw[2])
    c.set(2, 23, cw[1]); c.set(29, 23, cw[0])
    # Bay 1 mini rocker button + Bay 2 illuminated green power switch
    c.set(12, 23, steel[2]); c.set(13, 23, steel[5])
    c.set(24, 23, steel[1]); c.set(25, 23, grn[5]); c.set(26, 23, teal[3])

    # Bottom housing rim (y=24)
    c.hline(2, 29, 24, cw[0])
    c.hline(3, 15, 24, steel[1])

    return c.save("jp-ogv2-in-hs-xray-viewer.png")


# =============================================================================
# Shared Sub-Renderer for Steel Beam & 3 Pedestal T-Legs (48x32 Waiting Benches)
# =============================================================================
def _draw_bench_beam_and_legs(c: Canvas) -> None:
    steel, kuro = R["steel"], R["kuro"]

    # Pedestal T-legs centered under the 3 seats: x_centers = 9, 23, 37
    leg_centers = (9, 23, 37)

    # Grounded opaque floor contact shadows around each T-foot (y=28..30)
    for lc in leg_centers:
        for x in range(lc - 3, lc + 5):
            c.shadow(x, 29, inner=(lc - 2 <= x <= lc + 3))
        for x in range(lc - 2, lc + 5):
            c.shadow(x, 30, inner=(lc - 1 <= x <= lc + 3))
        c.shadow(lc + 4, 28, inner=False)

    # Continuous horizontal silver steel support beam (쇠 들보, x=2..45, y=23..25)
    c.hline(2, 45, 23, steel[5])
    for x in range(3, 44):
        if x in (16, 17, 30, 31):
            c.set(x, 23, steel[4])  # subtle shadow under armrest joints
        elif x < 28 and x % 4 != 0:
            c.set(x, 23, steel[6])
    c.set(2, 23, steel[4]); c.set(45, 23, steel[2])

    c.hline(2, 45, 24, steel[3])
    c.hline(26, 44, 24, steel[2])
    c.set(2, 24, steel[2]); c.set(45, 24, steel[0])
    c.hline(2, 45, 25, steel[0])

    # 3 Sturdy Brushed-Steel T-Legs & Rubber Floor Glides (y=25..29)
    for lc in leg_centers:
        # Vertical steel column (x=lc-1..lc+2, y=25..27)
        for y in range(25, 28):
            c.set(lc - 1, y, steel[2])
            c.set(lc, y, steel[5])
            c.set(lc + 1, y, steel[3])
            c.set(lc + 2, y, steel[0])
        # Flared horizontal T-foot bar (x=lc-3..lc+3, y=28)
        c.set(lc - 3, 28, steel[2])
        c.set(lc - 2, 28, steel[5])
        c.set(lc - 1, 28, steel[6])
        c.set(lc, 28, steel[5])
        c.set(lc + 1, 28, steel[4])
        c.set(lc + 2, 28, steel[3])
        c.set(lc + 3, 28, steel[1])
        # Dark rubber leveling glides at outer ends of T-foot (y=29)
        c.set(lc - 3, 29, kuro[1]); c.set(lc - 2, 29, kuro[2])
        c.set(lc + 2, 29, kuro[1]); c.set(lc + 3, 29, kuro[0])


# =============================================================================
# 5. jp-ogv2-in-hs-bench-row-n.png (48x32, 3x2) - 3-Seat Beam Bench (North)
# =============================================================================
def gen_bench_row_n() -> Path:
    c = Canvas(48, 32)
    teal, midori, glass = R["teal"], R["midori"], R["glass"]
    steel = R["steel"]

    _draw_bench_beam_and_legs(c)

    seat_spans = [(4, 15), (18, 29), (32, 43)]
    arm_xs = [2, 16, 30, 44]

    # --- 3 North-Facing Seats: Seat Cushion Top in North (y=9..13) + Backrest Rear in South (y=13..22) ---
    for sx0, sx1 in seat_spans:
        smid = (sx0 + sx1) // 2  # 9, 23, 37

        # 1) North-protruding teal vinyl seat cushion viewed from above (y=9..13)
        for y in range(9, 14):
            for x in range(sx0, sx1 + 1):
                if y == 9 and x in (sx0, sx1):
                    continue  # rounded north seat corners
                if y == 9 or (y == 10 and x in (sx0, sx1)):
                    c.set(x, y, teal[1] if x < sx1 - 2 else teal[0])
                elif x == sx0:
                    c.set(x, y, teal[2])
                elif x == sx1:
                    c.set(x, y, teal[0])
                elif y == 10:
                    # Sunlit rounded north waterfall cushion roll
                    c.set(x, y, teal[5] if x <= smid + 1 else teal[4])
                elif y == 11:
                    c.set(x, y, teal[4] if x <= smid + 2 else teal[3])
                elif y == 12:
                    # Subtle ergonomic seat dimple before backrest shadow
                    c.set(x, y, teal[3] if (sx0 + 2 <= x <= sx1 - 2) else teal[4])
                else:
                    # Crease shadow right in front of the south backrest
                    c.set(x, y, teal[1])

        # 2) Low South Backrest standing on viewer side, showing its Rear Shell (y=13..22)
        for y in range(13, 23):
            for x in range(sx0, sx1 + 1):
                if y == 13 and x in (sx0, sx1):
                    continue  # rounded backrest top corners
                if y == 13:
                    # Top-north edge of backrest rim
                    c.set(x, y, teal[2] if x <= smid + 2 else teal[1])
                elif y == 14:
                    # Bright sunlit 3/4 top thickness rim of backrest
                    if x == sx0:
                        c.set(x, y, teal[3])
                    elif x == sx1:
                        c.set(x, y, teal[1])
                    else:
                        c.set(x, y, teal[5] if x <= smid + 1 else teal[4])
                elif y == 22:
                    c.set(x, y, teal[0])
                elif x == sx0:
                    c.set(x, y, teal[2] if y < 19 else teal[1])
                elif x == sx1:
                    c.set(x, y, teal[0])
                else:
                    # Shaded molded rear shell of backrest (등판 뒷면)
                    in_recess = (sx0 + 2 <= x <= sx1 - 2 and 16 <= y <= 20)
                    if y == 15:
                        col = teal[3] if x <= smid else teal[2]
                    elif in_recess:
                        if y == 16:
                            col = midori[2]
                        elif x <= smid:
                            col = midori[3] if (x + y) % 3 != 0 else teal[2]
                        else:
                            col = midori[2] if y < 20 else midori[1]
                    else:
                        col = teal[2] if x <= smid else (midori[2] if y < 20 else teal[1])
                    c.set(x, y, col)

        # 3) Exposed Brushed-Steel Backrest Support Spine on Rear Shell (connecting beam -> backrest!)
        # Horizontal mounting bracket plate at x=smid-1..smid+2, y=17..19 + vertical spine y=19..22
        c.hline(smid - 1, smid + 2, 17, steel[5])
        c.hline(smid - 1, smid + 2, 18, steel[3])
        c.set(smid - 1, 18, steel[1]); c.set(smid + 2, 18, steel[1])  # dark bolt rivets
        for y in range(19, 23):
            c.set(smid, y, steel[5] if y < 22 else steel[4])
            c.set(smid + 1, y, steel[2])

    # --- 4 Brushed-Aluminum Armrests Flanking & Between Seats (x=2..3, 16..17, 30..31, 44..45) ---
    for ax in arm_xs:
        # North front tip of armrest (y=11) -> sunlit top rail (y=12..16) -> vertical rear post (y=17..22)
        c.set(ax, 11, steel[3]); c.set(ax + 1, 11, steel[1])
        for y in range(12, 17):
            c.set(ax, y, steel[6] if y < 15 else steel[5])
            c.set(ax + 1, y, steel[4] if y < 15 else steel[3])
        for y in range(17, 23):
            c.set(ax, y, steel[4] if y < 21 else steel[3])
            c.set(ax + 1, y, steel[2] if ax < 44 else steel[0])

    return c.save("jp-ogv2-in-hs-bench-row-n.png")


# =============================================================================
# 6. jp-ogv2-in-hs-bench-row-s.png (48x32, 3x2) - 3-Seat Beam Bench (South)
# =============================================================================
def gen_bench_row_s() -> Path:
    c = Canvas(48, 32)
    teal, glass = R["teal"], R["glass"]
    steel = R["steel"]

    _draw_bench_beam_and_legs(c)

    seat_spans = [(4, 15), (18, 29), (32, 43)]
    arm_xs = [2, 16, 30, 44]

    # --- 3 South-Facing Seats: Low Backrest in North (y=7..15) + Cushioned Seat in South (y=16..22) ---
    for sx0, sx1 in seat_spans:
        smid = (sx0 + sx1) // 2

        # 1) Low Teal Vinyl Backrest at North/Back (y=7..15)
        for y in range(7, 16):
            for x in range(sx0, sx1 + 1):
                if y == 7 and x in (sx0, sx1):
                    continue  # rounded backrest top corners
                if y == 7 or (y == 8 and x in (sx0, sx1)):
                    c.set(x, y, teal[1] if x <= smid + 2 else teal[0])
                elif x == sx0:
                    c.set(x, y, teal[2] if y < 13 else teal[1])
                elif x == sx1:
                    c.set(x, y, teal[0])
                elif y == 8:
                    # Bright sunlit 3/4 top thickness of backrest
                    c.set(x, y, teal[5] if x <= smid + 1 else teal[4])
                elif y == 9:
                    c.set(x, y, teal[4] if x <= smid + 2 else teal[3])
                elif y == 15:
                    # Deep recessed crease where backrest meets seat cushion
                    c.set(x, y, teal[0])
                elif y == 12 and (sx0 + 2 <= x <= sx1 - 2):
                    # Upholstered horizontal lumbar seam crease
                    c.set(x, y, teal[2] if x <= smid else glass[2])
                elif y == 13 and (sx0 + 2 <= x <= sx1 - 2):
                    # Plump lower lumbar bolster highlight right below seam
                    c.set(x, y, teal[4] if x <= smid + 1 else teal[3])
                else:
                    # Upholstered front backrest face with top-left sheen
                    if x <= smid - 1 and y <= 11:
                        col = teal[4]
                    elif x >= sx1 - 2 or y == 14:
                        col = teal[2] if x <= smid else teal[1]
                    else:
                        col = teal[3]
                    c.set(x, y, col)

        # 2) Rounded-Corner Teal Vinyl Seat Cushion Protruding South (y=16..22)
        for y in range(16, 23):
            for x in range(sx0, sx1 + 1):
                if y in (21, 22) and x in (sx0, sx1):
                    if y == 21:
                        c.set(x, y, teal[0])
                    continue  # rounded front corners of seat cushion
                if x == sx0:
                    c.set(x, y, teal[3] if y <= 19 else teal[1])
                elif x == sx1:
                    c.set(x, y, teal[1] if y <= 18 else teal[0])
                elif y == 20:
                    # Bright sunlit rounded front waterfall lip of cushion
                    c.set(x, y, teal[5] if x <= smid + 2 else teal[4])
                elif y == 21:
                    # Plump 3/4 front vertical vinyl thickness
                    c.set(x, y, teal[2] if x <= smid + 1 else teal[1])
                elif y == 22:
                    c.set(x, y, teal[0])
                else:
                    # 3/4 Top surface of seat cushion (y=16..19) with subtle ergonomic contour
                    in_contour = (sx0 + 3 <= x <= sx1 - 3 and y in (17, 18))
                    if y == 16:
                        col = teal[3] if x <= smid + 1 else teal[2]
                    elif in_contour:
                        col = teal[3] if (x + y) % 2 == 0 else glass[4]
                    elif x <= smid + 1:
                        col = teal[4] if y == 18 else teal[5]
                    else:
                        col = teal[4] if y == 19 else teal[3]
                    c.set(x, y, col)

    # --- 4 Brushed-Aluminum Loop Armrests (x=2..3, 16..17, 30..31, 44..45) ---
    for ax in arm_xs:
        # Join backrest at y=12 -> sleek horizontal armrest pad (y=13..17) -> front vertical leg (y=18..22)
        c.set(ax, 12, steel[3]); c.set(ax + 1, 12, steel[1])
        for y in range(13, 18):
            c.set(ax, y, steel[6] if y < 17 else steel[5])
            c.set(ax + 1, y, steel[4] if y < 16 else steel[3])
        for y in range(18, 23):
            c.set(ax, y, steel[5] if y < 20 else steel[4])
            c.set(ax + 1, y, steel[2] if ax < 44 else steel[0])

    return c.save("jp-ogv2-in-hs-bench-row-s.png")


def main() -> None:
    outputs = [
        gen_kids_mat(),
        gen_pickup_window(),
        gen_tv_wall(),
        gen_xray_viewer(),
        gen_bench_row_n(),
        gen_bench_row_s(),
    ]
    for p in outputs:
        print(f"wrote {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
