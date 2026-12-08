#!/usr/bin/env python3
"""
1-Pass Pixel-Art Generator for J03 (j03_shrine_temple_jizo) — Batch j03_b05:
Chozuya, Sacred Shinboku Trees (4x), Taikobashi, Shrine Steps & Tamagaki (10 sprites)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - Binary alpha only (0 or 255), av = 0
  - Zero pure black (#000000 = 0px), pv = 0
  - Material-native dark outlines from fable-city ramps
  - Authentic 3/4 top-down RPG orthographic perspective (Class A & Class C)
  - All 4 sacred 3x4 (48x64) shinboku trees anchored to mc-c-city-tree-keyaki.png:
    organic, asymmetric multi-lobe pixel clusters with internal crevices, textured bark,
    flared roots, thick braided shimenawa + white shide, ZERO lollipop spheres!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent
PIECES_DIR = OUT_DIR / "pieces"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int, int]] = set()
    for k, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[k] = cols
        for c in cols:
            assert c[:3] != (0, 0, 0), f"Pure black found in ramp {k}"
            allowed.add(c)
    return ramps, allowed


P, ALLOWED_RGBA = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] != 0 and col not in ALLOWED_RGBA:
                raise ValueError(f"Color {col} not in locked fable-city.json palette!")
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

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
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Botanical & Sacred Shrine Helpers (Anchored to mc-c-city-tree-keyaki)
# ---------------------------------------------------------------------------

def hnoise(x: int, y: int, seed: int = 17) -> int:
    """Deterministic pixel hash 0..1023 for organic leaf-cluster texturing."""
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 1023


def draw_serrated_ground_shadow(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """
    Serrated opaque ground shadow matching mc-c-city-tree-keyaki.png (y=52..61, asphalt[1]).
    Zero semi-transparent alpha; uses crisp 2px checkerboard/tooth fringe around opaque core.
    """
    sh = P["asphalt"][1]
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 2, cx + rx + 3):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            d = nx * nx + ny * ny
            if d <= 0.80:
                cv.set(x, y, sh)
            elif d <= 1.08:
                # Serrated pixel teeth matching keyaki reference fringe
                if (x + y) % 2 == 0 and hnoise(x, y, 91) > 220:
                    cv.set(x, y, sh)


def draw_organic_foliage_lobe(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    tones: list[tuple[int, int, int, int]],
    seed: int,
    *,
    droop: int = 0,
) -> None:
    """
    Paint one irregular, tufted 2-4px pixel-clustered foliage sub-lobe with internal
    top-left highlight pockets and bottom-right deep bough crevices.
    tones = [outline_dark, deep_crevice, dark_mid, mid_leaf, lit_leaf, bright_crest]
    Strictly irregular jagged leaf silhouette (zero smooth circles/ellipses!).
    """
    c_out, c_crev, c_dmid, c_mid, c_lit, c_hi = tones
    x0 = int(math.floor(cx - rx - 3))
    x1 = int(math.ceil(cx + rx + 3))
    y0 = int(math.floor(cy - ry - 3))
    y1 = int(math.ceil(cy + ry + 3 + droop))

    # Precompute 2x2 / 3x2 cluster cells so leaves group in 2..4px tufts, not 1px noise
    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            # Asymmetric multi-harmonic angular modulation for ragged leaf-tuft silhouette
            ang = math.atan2(dy, dx)
            tuft_3 = 0.14 * math.sin(3.0 * ang + seed * 0.7)
            tuft_5 = 0.11 * math.cos(5.0 * ang - seed * 1.3)
            tuft_7 = 0.09 * math.sin(7.0 * ang + seed * 2.1)
            cell_j = ((hnoise(x // 2, y // 2, seed) % 100) - 50) * 0.0038
            rad_lim = 0.94 + tuft_3 + tuft_5 + tuft_7 + cell_j
            dist = math.sqrt(dx * dx + dy * dy)
            if dist <= rad_lim:
                mask.add((x, y))

    for (x, y) in mask:
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )

        # Sun direction from top-left (-0.65, -0.75)
        light = -(0.62 * dx + 0.78 * dy)
        # Cluster-level leaf pocket modulation (2x2 & 3x2 clumps)
        clump = ((hnoise(x // 2, (y + (x // 3)) // 2, seed + 31) % 100) - 48) * 0.0085
        micro = ((hnoise(x, y, seed + 77) % 100) - 50) * 0.0035
        val = light + clump + micro

        if is_edge:
            # Like mc-c-city-tree-keyaki: dark outline only on shaded right/bottom edges;
            # sunlit top-left perimeter uses mid/dark-mid leaf tone for soft organic volume!
            if dx > 0.22 or dy > 0.30:
                cv.set(x, y, c_out if (dx + dy > 0.55) else c_crev)
            elif dx < -0.15 and dy < -0.15:
                cv.set(x, y, c_mid if hnoise(x, y, seed + 5) > 380 else c_dmid)
            else:
                cv.set(x, y, c_dmid if dy < 0.15 else c_crev)
            continue

        # Interior pixel-clustered leaf pockets + deep internal bough crevices
        pocket_hole = (hnoise(x // 2, y // 2, seed + 113) < 135) and (val < 0.18)
        if pocket_hole or val < -0.34:
            col = c_crev
        elif val < -0.10:
            col = c_dmid
        elif val < 0.18:
            col = c_mid
        elif val < 0.44:
            col = c_lit
        else:
            col = c_hi
        cv.set(x, y, col)


def draw_shimenawa_and_shide(
    cv: Canvas,
    x_left: int,
    x_right: int,
    y_top: int,
    shide_xs: list[int],
    *,
    thick: int = 3,
) -> None:
    """
    Thick braided sacred straw shimenawa rope bound around a shinboku trunk,
    with crisp folded white paper shide (紙垂) lightning zigzags hanging below.
    """
    sw = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Top dark rope crease against bark
    cv.hline(x_left, x_right, y_top - 1, sw[0])

    # Braided diagonal twist strands across trunk width
    for dy in range(thick):
        y = y_top + dy
        for x in range(x_left - 1, x_right + 2):
            rel = (x - x_left) / max(1.0, float(x_right - x_left))
            # Cylindrical wrap shading (brighter left-center, shaded right wrap)
            twist = ((x + dy) // 2) % 2
            if x in (x_left - 1, x_right + 1):
                col = sw[1] if dy >= 1 else sw[2]
            elif dy == 0:
                if rel < 0.62:
                    col = sw[5] if twist == 0 else sw[4]
                else:
                    col = sw[3] if twist == 0 else sw[2]
            elif dy == thick - 1:
                col = sw[1] if rel > 0.65 else (sw[2] if twist == 0 else sw[1])
            else:
                if rel < 0.58:
                    col = sw[4] if twist == 0 else sw[3]
                else:
                    col = sw[2] if twist == 0 else sw[1]
            cv.set(x, y, col)

    # Bottom shadow under thick rope onto trunk bark
    cv.hline(x_left, x_right, y_top + thick, P["darkwood"][0])

    # Hanging crisp white zigzag paper shide (紙垂) — well-separated lightning folds
    sy0 = y_top + thick
    for idx, sx in enumerate(shide_xs):
        lit = wh[6] if idx < len(shide_xs) - 1 else wh[5]
        shd = cw[3]
        # Crisp 2px-wide traditional zigzag fold with dark outline separation on bark
        cv.set(sx, sy0, lit)
        cv.set(sx + 1, sy0, shd)
        cv.set(sx - 1, sy0 + 1, lit)
        cv.set(sx, sy0 + 1, wh[5])
        cv.set(sx, sy0 + 2, lit)
        cv.set(sx + 1, sy0 + 2, shd)
        cv.set(sx - 1, sy0 + 3, lit)
        cv.set(sx, sy0 + 3, shd)
        cv.set(sx, sy0 + 4, wh[5])


# ---------------------------------------------------------------------------
# 1. jp-j03-chozuya-dragon (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------

def gen_chozuya_dragon() -> None:
    """
    Grand Japanese shrine purification pavilion (手水舎 chozuya, 64x48, Class A):
    - Deep 3/4 dark kawara-tiled hip-and-gable irimoya roof (y=2..18, 15px 3/4 roof top!)
    - 4 sturdy cedar columns (recessed back columns + grounded front columns on tsukaishi stones)
    - Carved granite chozubachi water basin (Class A: 7px 3/4 top rim+water + 7px chiseled front)
    - Patinated bronze dragon spout (龍口) pouring sparkling water with ripples
    - Bamboo rack on right half of basin holding 3 cedar hishaku ladles
    """
    cv = Canvas(64, 48)
    kw = P["kawara"]
    ib = P["ibushi"]
    kr = P["kuro"]
    st = P["stone"]
    fg = P["flagstone"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    gl = P["glass"]
    tl = P["teal"]
    md = P["midori"]
    yl = P["yellow"]
    wh = P["white"]
    ms = P["moss"]
    sw = P["straw"]

    # 1. Ground stone pavement apron & bottom-right contact shadow (y=38..46)
    cv.rect(6, 40, 58, 45, fg[2])
    cv.hline(7, 57, 39, fg[3])
    cv.hline(6, 59, 46, P["asphalt"][1])
    cv.vline(59, 41, 46, P["asphalt"][1])
    # Cobble/drain stone joints on apron
    for gx in range(10, 56, 6):
        cv.vline(gx, 40, 45, fg[1])
    cv.hline(7, 57, 43, fg[1])

    # 2. Recessed Back Cedar Pillars (x=12..14 and x=49..51, y=18..40) — darker for 3/4 depth!
    for bx in (12, 49):
        for y in range(18, 39):
            cv.set(bx, y, dw[1])
            cv.set(bx + 1, y, wd[3])
            cv.set(bx + 2, y, dw[2])
        # Back stone tsukaishi plinths (higher Y=39..40 than front pillars Y=42..45!)
        cv.rect(bx - 1, 39, bx + 3, 40, st[2])
        cv.hline(bx - 1, bx + 3, 39, st[4])

    # Rear cross tie-beam & hanging wooden plaque "手水" under eave
    cv.rect(10, 18, 53, 20, dw[2])
    cv.hline(10, 53, 21, dw[0])

    # 3. Central Carved Granite Water Basin (手水鉢, x=17..46, y=28..43) — Strict Class A!
    # Basin contact shadow on wet stone apron
    cv.hline(17, 48, 44, fg[0])
    cv.vline(47, 32, 44, fg[0])

    # Top 3/4 plane of granite basin (y=28..34 = 7px deep flat top rim + water pool!)
    cv.hline(18, 45, 28, st[1])          # back outer edge
    cv.rect(17, 29, 46, 34, st[5])       # stone rim top fill
    cv.hline(18, 45, 29, ib[6])          # sunlit back rim top
    cv.vline(17, 29, 42, st[1])          # left outer stone outline
    cv.vline(18, 29, 34, ib[7])          # left sunlit rim top
    cv.vline(45, 29, 34, st[4])          # right rim top
    cv.vline(46, 29, 42, st[0])          # right shadow outline

    # Inner recessed water cavity (x=20..43, y=30..33)
    cv.hline(20, 43, 30, st[2])          # inner north stone lip above water
    cv.rect(20, 31, 43, 33, gl[3])       # deep clear shrine water
    cv.hline(20, 43, 31, gl[2])          # north rim shadow on water
    cv.hline(21, 36, 32, tl[3])          # turquoise water glow
    cv.hline(22, 42, 33, gl[4])          # bright front water shimmer

    # Front rim top bevel & vertical carved granite front wall (y=35..43)
    cv.hline(18, 45, 34, ib[7])          # crisp sunlit 3/4 front rim top
    cv.hline(18, 45, 35, st[4])          # front lip bevel
    cv.hline(18, 45, 36, st[2])          # under-rim shadow crease
    cv.rect(18, 37, 45, 42, st[4])       # vertical front face
    cv.rect(18, 37, 31, 41, st[5])       # top-left sunlit granite zone
    cv.hline(17, 46, 43, st[0])          # base crease

    # Ashlar relief panel & engraved kanji "洗心" on front stone face (x=25..38, y=37..41)
    cv.rect(25, 37, 38, 41, st[3])
    cv.hline(25, 38, 41, st[5])
    # Kanji 1 "洗" (x=27..30, y=38..40) & Kanji 2 "心" (x=33..36, y=38..40)
    for kx, ky in [
        (27, 38), (27, 40), (29, 38), (30, 38), (29, 39), (28, 40), (30, 40),
        (33, 39), (34, 40), (35, 40), (35, 38), (36, 39),
    ]:
        cv.set(kx, ky, st[0])
    # Subtle damp moss clinging to lower stone corners
    for mx, my, mc in [
        (18, 41, ms[3]), (18, 42, ms[2]), (19, 42, ms[3]), (20, 42, ms[1]),
        (43, 42, ms[2]), (44, 41, ms[2]), (44, 42, ms[1]), (45, 42, ms[1]),
    ]:
        cv.set(mx, my, mc)

    # 4. Patinated Bronze Dragon Spout (龍口, x=26..34, y=22..32) + Water Stream!
    # Carved stone rear dragon pedestal block rising from back center of basin (x=27..32, y=25..30)
    cv.rect(27, 25, 32, 29, st[3])
    cv.hline(27, 32, 25, st[5])
    cv.vline(27, 25, 29, st[1])
    cv.vline(32, 25, 29, st[0])

    # Coiled verdigris-bronze dragon neck, horned head, golden eye & open jaws facing right-front!
    dragon_px = [
        # Bronze horns & crest (y=22..23)
        (28, 22, sw[3]), (29, 22, yl[3]), (27, 23, md[2]), (28, 23, tl[3]), (29, 23, md[4]), (30, 23, sw[4]),
        # Sculpted dragon brow, golden eye, and snout (y=24..25)
        (27, 24, md[1]), (28, 24, tl[2]), (29, 24, md[4]), (30, 24, yl[4]), (31, 24, tl[4]), (32, 24, md[5]), (33, 24, md[3]),
        (28, 25, md[1]), (29, 25, tl[2]), (30, 25, md[3]), (31, 25, tl[3]), (32, 25, md[4]), (33, 25, sw[3]),
        # Coiled scaly body & open lower jaw spout (y=26..27)
        (28, 26, md[2]), (29, 26, tl[3]), (30, 26, md[1]), (31, 26, kr[0]), (32, 26, wh[6]), (33, 26, md[2]),
        (29, 27, md[1]), (30, 27, tl[2]), (31, 27, md[3]),
    ]
    for dx, dy, dc in dragon_px:
        cv.set(dx, dy, dc)

    # Sparkling water stream pouring from dragon mouth (x=32, y=27..32) + splash ripples!
    for wy in range(27, 33):
        cv.set(32, wy, wh[6] if wy % 2 == 1 else gl[6])
        if wy >= 29:
            cv.set(31, wy, gl[5])
    # Concentric white/cyan ripples on water pool around (32, 32)
    for rx, ry, rc in [
        (30, 32, gl[6]), (34, 32, gl[6]), (31, 33, wh[6]), (33, 33, wh[6]),
        (28, 32, gl[5]), (35, 33, gl[5]), (25, 32, gl[5]),
    ]:
        cv.set(rx, ry, rc)

    # 5. Bamboo Rack & 3 Cedar Hishaku Ladles on right side of basin (x=36..44, y=29..36)
    cv.hline(36, 45, 30, ms[4])   # back bamboo rest bar
    cv.hline(36, 45, 33, ms[3])   # front bamboo rest bar
    for lx in (37, 40, 43):
        # Ladle cup at y=29..30
        cv.set(lx, 29, cd[5])
        cv.set(lx + 1, 29, cd[6])
        cv.set(lx, 30, wd[2])
        cv.set(lx + 1, 30, cd[4])
        # Slender cedar handle extending forward across front rim to y=36
        for hy in range(31, 37):
            cv.set(lx, hy, cd[5] if hy < 35 else cd[6])

    # 6. Front Sturdy Cedar Pillars (x=7..10 and x=53..56, y=18..45) with Tsukaishi Bases
    for fx in (7, 53):
        # Carved wooden bracket block (hijiki/masu) at top of column (y=18..20)
        cv.rect(fx - 1, 18, fx + 4, 20, wd[2])
        cv.hline(fx - 1, fx + 4, 18, wd[1])
        cv.hline(fx, fx + 3, 19, cd[3])
        # Cylindrical cedar shaft (y=21..41)
        for y in range(21, 42):
            cv.set(fx, y, wd[1])
            cv.set(fx + 1, y, cd[5] if y > 22 else cd[3])
            cv.set(fx + 2, y, cd[4] if y > 22 else cd[2])
            cv.set(fx + 3, y, wd[2])
        # Black iron base band & carved stone tsukaishi pedestal (y=41..45)
        cv.hline(fx, fx + 3, 41, kr[1])
        cv.hline(fx - 1, fx + 4, 42, ib[6])
        cv.rect(fx - 1, 43, fx + 4, 44, st[4])
        cv.set(fx - 1, 43, st[1])
        cv.set(fx + 4, 43, st[0])
        cv.hline(fx - 1, fx + 4, 45, st[0])

    # Small hanging cedar signboard "手水" centered under front eave (x=29..34, y=18..21)
    cv.rect(29, 18, 34, 21, wd[1])
    cv.rect(30, 19, 33, 20, cd[5])
    cv.set(30, 19, dw[0])
    cv.set(32, 20, dw[0])

    # 7. Grand Dark-Tiled Irimoya Hip-and-Gable Roof (x=2..61, y=2..18 — 15px 3/4 roof top!)
    # Top main ridge beam (大棟 omune, x=15..48, y=2..4) with oni-gawara & brass crests
    cv.hline(16, 47, 2, kw[0])
    cv.hline(15, 48, 3, kw[6])
    cv.hline(15, 48, 4, kw[3])
    # Sculpted oni-gawara end tiles with gold shrine紋 crests at x=14..15 and x=48..49
    for ox in (14, 48):
        cv.rect(ox, 1, ox + 1, 4, kw[1])
        cv.set(ox, 1, kw[5])
        cv.set(ox + 1, 2, yl[4])

    # Pitched 3/4 kawara roof slope (y=5..16) flaring gracefully from x=13..50 to x=2..61
    for y in range(5, 17):
        t = (y - 5) / 11.0
        # Slight upward Japanese roof curve (sori) near eaves
        spread = int(round(11 * (t ** 0.88)))
        lx = 13 - spread
        rx = 50 + spread
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.set(x, y, kw[0])
                continue
            # Hip ridge diagonals on left (x ≈ lx + 2..3) and right (x ≈ rx - 2..3)
            if x - lx in (1, 2):
                cv.set(x, y, kw[5] if x - lx == 1 else kw[2])
                continue
            if rx - x in (1, 2):
                cv.set(x, y, kw[4] if rx - x == 2 else kw[1])
                continue
            # Rhythmic vertical marugawara/hiragawara tile ribs every 3px!
            rib = (x % 3 == 0)
            sunlit_half = x < 34
            if rib:
                col = kw[5] if sunlit_half else kw[4]
                if y in (6, 10, 14):
                    col = kw[6] if sunlit_half else kw[5]
            else:
                col = kw[2] if sunlit_half else kw[1]
                if y >= 14 and (x % 3 == 1):
                    col = kw[3] if sunlit_half else kw[2]
            cv.set(x, y, col)

    # Sweeping upturned eave wingtips at y=14..15 (x=1..2 and x=61..62)
    cv.set(1, 14, kw[0])
    cv.set(1, 15, kw[5])
    cv.set(62, 14, kw[0])
    cv.set(62, 15, kw[3])

    # Eave fascia row of round nokimaru-gawara tile-ends (y=16..17) + cedar eave rafter soffit (y=18)
    cv.hline(2, 61, 16, kw[1])
    for x in range(3, 61, 3):
        cv.set(x, 16, kw[6] if x < 36 else kw[5])
        cv.set(x, 17, yl[3] if x in (18, 45) else kw[4])
    for x in range(2, 62):
        if cv.get(x, 17) == TRANSPARENT:
            cv.set(x, 17, kw[0])
    # Warm dark-cedar eave soffit & deep shadow lip (y=18)
    cv.hline(4, 59, 18, dw[1])
    for x in range(6, 58, 4):
        cv.set(x, 18, wd[3])

    cv.save("jp-j03-chozuya-dragon")


# ---------------------------------------------------------------------------
# 2. jp-j03-chozuya-bamboo (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def gen_chozuya_bamboo() -> None:
    """
    Rustic mountain-shrine mossy granite water trough (48x32, 3x2, Class A) fed by a green
    bamboo kakei pipe with two neatly aligned wooden ladles on a bamboo rack.
    """
    cv = Canvas(48, 32)
    fg = P["flagstone"]
    st = P["stone"]
    ib = P["ibushi"]
    ms = P["moss"]
    fl = P["foliage"]
    md = P["midori"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]
    cd = P["cedar"]
    wd = P["wood"]
    kr = P["kuro"]

    # 1. Ground river pebbles, wet dark drain stones & bottom-right shadow (y=26..30)
    cv.hline(6, 44, 29, P["asphalt"][1])
    cv.hline(12, 43, 30, P["asphalt"][1])
    for px, py, pc in [
        (5, 27, fg[3]), (6, 27, fg[4]), (6, 28, fg[1]), (9, 28, fg[3]), (10, 28, ms[2]),
        (43, 27, fg[3]), (44, 27, fg[2]), (42, 28, ms[2]), (44, 28, fg[1]),
        (16, 29, fg[2]), (17, 29, fg[3]), (26, 29, fg[2]), (35, 29, fg[3]),
    ]:
        cv.set(px, py, pc)

    # 2. Mossy Rough-Hewn Granite Water Trough (x=12..42, y=13..28 — Class A!)
    # 7px deep 3/4 top rim + water pool (y=13..19), 1px front bevel (y=20), 8px front face (y=21..28)
    cv.hline(13, 41, 13, fg[0])           # north outer edge
    cv.rect(12, 14, 42, 20, fg[4])        # wide chiseled stone top rim
    cv.hline(13, 41, 14, fg[5])           # sunlit back rim
    cv.vline(12, 14, 27, fg[0])           # left vertical outline (no trapezoid!)
    cv.vline(13, 14, 20, ib[6])           # left sunlit rim top
    cv.vline(41, 14, 20, fg[3])           # right rim top
    cv.vline(42, 14, 27, fg[0])           # right vertical outline

    # Carved rectangular water basin hollow (x=15..39, y=15..19)
    cv.hline(15, 39, 15, fg[1])           # north inner stone wall
    cv.rect(15, 16, 39, 19, gl[2])        # deep mountain spring water
    cv.rect(16, 17, 38, 19, tl[2])
    cv.hline(16, 33, 18, tl[3])
    cv.hline(17, 38, 19, gl[4])           # sunlit water shimmer near front rim

    # Crisp 3/4 front stone rim bevel (y=20) & shadow lip (y=21)
    cv.hline(13, 41, 20, fg[5])
    cv.hline(14, 29, 20, ib[6])
    cv.hline(13, 41, 21, fg[2])

    # Rough-chiseled granite front wall (y=22..27) + dark base (y=28)
    cv.rect(13, 22, 41, 27, fg[3])
    cv.rect(13, 22, 26, 25, fg[4])        # top-left sunlit stone facets
    cv.hline(12, 42, 28, fg[0])
    # Chiseled rock cracks & damp darker waterline along lower trough
    for rx, ry, rc in [
        (19, 23, fg[2]), (20, 24, fg[2]), (20, 25, fg[1]),
        (31, 22, fg[2]), (31, 23, fg[1]), (32, 24, fg[2]),
        (24, 26, fg[2]), (25, 26, fg[2]), (35, 26, fg[1]), (36, 26, fg[1]),
        (37, 25, fg[2]), (38, 26, fg[1]), (39, 26, fg[1]), (40, 25, fg[2]),
    ]:
        cv.set(rx, ry, rc)
    cv.hline(13, 41, 27, fg[1])

    # Lush emerald mountain moss cushions hugging trough corners & rim!
    moss_clusters = [
        # Top-left & bottom-left mossy blanket
        (13, 14, ms[3]), (14, 14, ms[4]), (13, 15, ms[2]),
        (13, 20, ms[4]), (14, 20, ms[5]), (15, 20, ms[3]),
        (13, 21, ms[3]), (14, 21, ms[4]), (13, 22, ms[2]),
        (13, 25, ms[3]), (14, 25, ms[4]), (13, 26, fl[3]), (14, 26, ms[3]), (15, 26, ms[2]),
        (13, 27, fl[2]), (14, 27, fl[3]), (15, 27, ms[2]), (16, 27, ms[1]),
        # Right rim & lower-right mossy patch + tiny woodland fern
        (39, 14, ms[3]), (40, 14, ms[4]), (41, 14, ms[2]), (40, 15, ms[2]),
        (38, 25, ms[3]), (39, 25, ms[4]), (40, 25, ms[2]),
        (37, 26, ms[2]), (38, 26, fl[3]), (39, 26, ms[3]), (40, 26, fl[2]), (41, 26, ms[1]),
        (38, 27, fl[2]), (39, 27, fl[2]), (40, 27, ms[1]),
        # Tiny fern frond left of post & right of trough
        (11, 25, fl[4]), (10, 26, fl[5]), (11, 26, fl[3]), (11, 27, fl[2]),
        (43, 25, fl[4]), (44, 26, fl[3]), (43, 26, fl[2]),
    ]
    for mx, my, mc in moss_clusters:
        cv.set(mx, my, mc)

    # 3. Rustic Green Bamboo Stand & Sloped Kakei Spout (筧, x=5..22, y=3..28)
    # Vertical thick bamboo support post (x=7..10, y=3..28)
    cv.hline(7, 10, 3, fl[1])
    cv.hline(8, 9, 4, ms[5])              # cut bamboo node top cap
    for y in range(5, 28):
        if y in (10, 17, 23):
            # Bamboo node ring
            cv.set(7, y, fl[1])
            cv.set(8, y, ms[5])
            cv.set(9, y, fl[5])
            cv.set(10, y, fl[2])
        else:
            cv.set(7, y, fl[1])
            cv.set(8, y, fl[5])
            cv.set(9, y, fl[4])
            cv.set(10, y, fl[2])
    cv.hline(7, 10, 28, fl[0])

    # Fresh green bamboo leaf sprig sprouting from upper node (x=3..6, y=5..9)
    for lx, ly, lc in [
        (6, 6, fl[4]), (5, 5, fl[5]), (4, 5, fl[6]), (3, 6, fl[4]),
        (5, 7, fl[4]), (4, 8, fl[5]), (3, 9, fl[3]),
    ]:
        cv.set(lx, ly, lc)

    # Sloped green bamboo kakei water pipe (x=5..21, y=7..13) tied with black shuro-nawa cord!
    for x in range(5, 22):
        py = 8 + (x - 5) // 5
        is_node = x in (12, 17)
        cv.set(x, py - 1, fl[0])
        cv.set(x, py, ms[5] if is_node else fl[5])
        cv.set(x, py + 1, fl[4] if not is_node else fl[3])
        cv.set(x, py + 2, fl[1])
    # Obliquely sliced bamboo spout mouth at x=20..21, y=11..13
    cv.set(21, 11, ms[5])
    cv.set(21, 12, wd[2])                 # hollow inner bamboo cut
    cv.set(22, 12, ms[4])

    # Traditional black palm-fiber knot (棕櫚縄 shuro-nawa) binding pipe & post at x=7..10, y=8..11
    for kx in range(7, 11):
        for ky in range(8, 12):
            if (kx + ky) % 2 == 0:
                cv.set(kx, ky, kr[0])
            else:
                cv.set(kx, ky, kr[2])

    # Sparkling water arc pouring from bamboo tip into trough pool (x=21..22, y=13..18)
    cv.set(22, 13, wh[6])
    cv.set(22, 14, gl[6])
    cv.set(22, 15, wh[6])
    cv.set(22, 16, gl[6])
    cv.set(22, 17, wh[6])
    cv.set(21, 16, gl[5])
    # Splash droplets & crisp concentric water ripples inside trough
    for wx, wy, wc in [
        (20, 17, gl[6]), (24, 17, gl[6]), (21, 18, wh[6]), (23, 18, wh[6]),
        (19, 18, gl[5]), (25, 18, gl[5]), (22, 19, gl[6]), (27, 17, gl[5]),
    ]:
        cv.set(wx, wy, wc)

    # 4. Bamboo Ladle Rack & Two Neatly Aligned Cedar Hishaku Ladles (x=28..39, y=14..24)
    # Twin green bamboo cross-poles lashed across right side of trough
    for bx_bar in range(28, 41):
        cv.set(bx_bar, 15, fl[5] if bx_bar % 4 != 0 else ms[5])
        cv.set(bx_bar, 19, fl[4] if bx_bar % 4 != 0 else ms[4])
    # Black twine lashings at ends of rack
    cv.set(28, 15, kr[1])
    cv.set(40, 15, kr[1])
    cv.set(28, 19, kr[1])
    cv.set(40, 19, kr[1])

    # Two parallel wooden ladles (cup face-down/angled on y=14..17, slender handles to y=24)
    for lx in (30, 35):
        # 3x3 cylindrical cedar ladle cup
        cv.hline(lx, lx + 2, 14, cd[6])
        cv.set(lx, 15, cd[5])
        cv.set(lx + 1, 15, cd[6])
        cv.set(lx + 2, 15, cd[3])
        cv.set(lx, 16, cd[4])
        cv.set(lx + 1, 16, cd[4])
        cv.set(lx + 2, 16, wd[2])
        # Slender handle extending neatly down over front stone bevel + 1px drop shadow
        for hy in range(17, 25):
            cv.set(lx + 1, hy, cd[5] if hy < 22 else cd[6])
            if hy >= 21:
                cv.set(lx + 2, hy, fg[1])

    cv.save("jp-j03-chozuya-bamboo")


# ---------------------------------------------------------------------------
# 3. jp-j03-ladle-rack-stone (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------

def gen_ladle_rack_stone() -> None:
    """
    Instagrammable Japanese shrine 'hana-chozu' (花手水, 32x32, 2x2, Class A):
    - Sculpted light-granite octagonal/round chozubachi basin with deep 12px 3/4 top rim & bowl!
    - Brimming with vivid floating pastel hydrangeas (sky-blue, rose-pink, periwinkle, white),
      floating pink petals, and fresh green leaves
    - Petite green bamboo spout at top-left & two bamboo ladles resting neatly on right bamboo rack
    """
    cv = Canvas(32, 32)
    st = P["stone"]
    ib = P["ibushi"]
    fg = P["flagstone"]
    ms = P["moss"]
    fl = P["foliage"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    pk = P["pink"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    wd = P["wood"]
    kr = P["kuro"]

    # 1. Ground stepping pebbles, fallen petals & bottom-right shadow (y=26..30)
    draw_serrated_ground_shadow(cv, 17, 28, 12, 2)
    for gx, gy, gc in [
        (4, 27, fg[3]), (5, 27, fg[4]), (5, 28, pk[5]), (26, 28, fg[3]), (27, 27, pk[4]),
        (9, 29, pk[5]), (23, 29, wh[6]), (24, 29, pk[4]),
    ]:
        cv.set(gx, gy, gc)

    # 2. Carved Granite Chozubachi Bowl (cx=15.5, top ellipse y=6..18, sculpted front belly y=19..28)
    # Sculpted lower base plinth & rounded granite belly first (y=15..28)
    for y in range(15, 29):
        if y <= 21:
            half_w = 12
        elif y <= 24:
            half_w = 11
        elif y <= 26:
            half_w = 10
        else:
            half_w = 9
        lx = 16 - half_w
        rx = 15 + half_w
        for x in range(lx, rx + 1):
            if x == lx:
                col = st[1]
            elif x == rx or y == 28:
                col = st[0]
            else:
                rel = (x - lx) / max(1.0, float(rx - lx))
                if y == 27:
                    col = st[2] if rel < 0.6 else st[1]
                elif rel < 0.25:
                    col = st[5]
                elif rel < 0.58:
                    col = ib[6] if y < 24 else st[5]
                elif rel < 0.82:
                    col = st[4]
                else:
                    col = st[2]
            cv.set(x, y, col)

    # Mossy crevices on lower stone bowl belly (y=24..27)
    for mx, my, mc in [
        (6, 25, ms[3]), (7, 26, ms[4]), (8, 26, ms[2]), (7, 27, fl[2]), (8, 27, ms[2]),
        (22, 26, ms[2]), (23, 25, ms[3]), (23, 26, ms[1]), (21, 27, ms[1]),
    ]:
        cv.set(mx, my, mc)

    # 3. Deep 12px 3/4 Elliptical Granite Rim & Hana-Chozu Water Pool (y=6..18)
    cx, cy = 15.5, 12.0
    rx_out, ry_out = 12.5, 6.2
    rx_in, ry_in = 9.8, 4.3
    for y in range(6, 20):
        for x in range(3, 29):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            d_out = dx * dx + dy * dy
            if d_out > 1.04:
                continue
            dxi = (x - cx) / rx_in
            dyi = (y - (cy + 0.2)) / ry_in
            d_in = dxi * dxi + dyi * dyi

            if d_in <= 1.0:
                # Clear water interior with dark north rim wall at top row
                if y <= 8:
                    cv.set(x, y, st[2])
                else:
                    cv.set(x, y, gl[3] if (x + y) % 3 != 0 else gl[4])
            else:
                # Wide sculpted granite top rim
                if d_out > 0.86:
                    if dy > 0.35:
                        # Crisp sunlit front bevel & 1px under-lip crease
                        cv.set(x, y, ib[7] if x < 21 else st[5])
                        cv.set(x, y + 1, st[2])
                    else:
                        cv.set(x, y, st[1] if x < 16 else st[0])
                else:
                    cv.set(x, y, ib[7] if (x + y < 30) else st[5])

    # 4. Lush Floating Hydrangeas (紫陽花) & Petals inside Water Basin (x=7..24, y=9..16)
    # Hydrangea 1: Sky-blue cluster (left-upper, center 10, 11)
    blue_florets = [
        (8, 11, bl[3]), (9, 10, bl[5]), (10, 10, gl[6]), (11, 10, bl[4]),
        (9, 11, wh[6]), (10, 11, bl[5]), (11, 11, bl[4]), (12, 11, bl[3]),
        (8, 12, fl[4]), (9, 12, bl[4]), (10, 12, bl[5]), (11, 12, bl[3]), (7, 11, fl[3]),
    ]
    # Hydrangea 2: Pastel Rose-Pink cluster (front-left/center, center 13, 14)
    pink_florets = [
        (12, 13, pk[5]), (13, 12, wh[6]), (14, 12, pk[4]), (11, 13, pk[4]),
        (13, 13, pk[5]), (14, 13, pk[3]), (15, 13, pk[4]),
        (11, 14, pk[3]), (12, 14, wh[6]), (13, 14, pk[4]), (14, 14, pk[5]), (15, 14, pk[2]),
        (12, 15, fl[4]), (13, 15, pk[3]), (14, 15, pk[4]),
    ]
    # Hydrangea 3: Periwinkle/Lavender-Indigo cluster (upper-center-right, center 16, 10)
    lav_florets = [
        (14, 9, fl[3]), (15, 9, cw[5]), (16, 9, nv[4]), (17, 9, nv[3]),
        (14, 10, nv[4]), (15, 10, wh[6]), (16, 10, nv[5]), (17, 10, nv[4]), (18, 10, nv[2]),
        (15, 11, nv[5]), (16, 11, cw[4]), (17, 11, nv[3]), (18, 11, fl[3]),
    ]
    # Warm golden camellia / marigold blossom + scattered floating pink petals
    accents = [
        (17, 13, yl[5]), (18, 13, yl[4]), (17, 14, yl[4]), (18, 14, P["orange"][4]),
        (9, 14, pk[5]), (10, 15, wh[6]), (16, 15, pk[5]), (19, 12, pk[4]), (20, 14, pk[5]),
    ]
    for fx, fy, fc in blue_florets + pink_florets + lav_florets + accents:
        cv.set(fx, fy, fc)

    # 5. Petite Green Bamboo Water Spout at top-left (x=4..9, y=3..10)
    cv.vline(5, 3, 9, fl[1])
    cv.vline(6, 3, 9, fl[5])
    cv.vline(7, 3, 9, fl[3])
    cv.set(6, 3, ms[5])
    # Angled bamboo nozzle extending to (9, 8)
    for sx, sy, sc in [
        (6, 5, kr[0]), (7, 5, kr[1]),
        (7, 6, fl[5]), (8, 6, fl[5]), (9, 7, ms[5]),
        (7, 7, fl[3]), (8, 7, fl[3]), (9, 8, wd[2]),
        # Trickling water drop into blue hydrangea
        (9, 9, wh[6]), (10, 9, gl[6]),
    ]:
        cv.set(sx, sy, sc)

    # 6. Bamboo Rest & Two Crisp Wooden Hishaku Ladles on right side (x=19..28, y=10..21)
    cv.hline(19, 27, 11, fl[5])
    cv.hline(19, 27, 15, fl[4])
    cv.set(19, 11, kr[1])
    cv.set(27, 11, kr[1])
    cv.set(19, 15, kr[1])
    cv.set(27, 15, kr[1])

    for lx in (20, 24):
        # Cedar cup at y=10..12
        cv.set(lx, 10, cd[5])
        cv.set(lx + 1, 10, cd[6])
        cv.set(lx, 11, wd[2])
        cv.set(lx + 1, 11, cd[4])
        # Slender handle extending forward over granite rim to y=20
        for hy in range(12, 21):
            cv.set(lx + 1, hy, cd[5] if hy < 18 else cd[6])
            if hy >= 18:
                cv.set(lx + 2, hy, st[2])

    cv.save("jp-j03-ladle-rack-stone")


# ---------------------------------------------------------------------------
# 4. jp-j03-shinboku-cedar (48x64, 3x4, Class C, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_shinboku_cedar() -> None:
    """
    Awe-inspiring ancient Japanese sacred cedar tree (杉の御神木 goshinboku, 48x64, 3x4):
    - Anchored strictly to mc-c-city-tree-keyaki.png: multi-lobed pixel-clustered boughs,
      serrated dark-emerald evergreen tufts, deep internal bough crevices, zero smooth circles!
    - Monumental grooved reddish-brown cedar trunk & mossy buttress roots
    - Thick braided golden straw shimenawa rope + 4 white paper shide zigzags around trunk
    """
    cv = Canvas(48, 64)
    fl = P["foliage"]
    gr = P["green"]
    md = P["midori"]
    ms = P["moss"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]

    # 1. Serrated opaque ground contact shadow matching keyaki reference (y=52..61)
    draw_serrated_ground_shadow(cv, 24, 57, 17, 4)

    # 2. Ancient Monumental Cedar Trunk & Sculpted Buttress Root Toes (y=32..58)
    for y in range(32, 59):
        # Sturdy vertical sacred cedar shaft down through y=51, flaring gently into 3 root toes at y=52..58
        if y < 50:
            hw = 5.0
        elif y < 54:
            hw = 5.0 + (y - 49) * 0.55
        else:
            hw = 7.2 + (y - 53) * 0.70
        lx = int(round(23.5 - hw))
        rx = int(round(23.5 + hw))
        for x in range(lx, rx + 1):
            # Sculpted root valleys at y=56..58 so 3 distinct gnarled root toes grip the ground!
            if y == 57 and x in (lx + 3, 21, 26, rx - 2):
                continue
            if y == 58 and x not in (lx + 1, lx + 2, 23, 24, rx - 1):
                continue
            if x == lx:
                col = dw[1]
            elif x == rx:
                col = dw[0]
            else:
                rel = (x - lx) / max(1.0, float(rx - lx))
                # Vertical fibrous cedar bark ridges & 3 root buttress creases
                root_crease = (y >= 52 and x in (20, 26))
                groove = ((x + (y // 5)) % 3 == 0) or root_crease
                if y < 39:
                    col = dw[2] if rel < 0.45 else dw[1]
                elif rel < 0.26:
                    col = cd[3] if not groove else wd[3]
                elif rel < 0.56:
                    col = wd[4] if not groove else wd[2]
                elif rel < 0.78:
                    col = wd[2] if not groove else dw[2]
                else:
                    col = dw[2]
                # Emerald forest moss touches on root toes
                if y >= 53 and hnoise(x, y, 404) > 660:
                    col = ms[3] if rel < 0.55 else ms[1]
            cv.set(x, y, col)

    # Exposed upper interior cedar limbs peeking inside bough gaps (y=16..34)
    cv.line(23, 33, 15, 24, dw[2])
    cv.line(24, 33, 16, 24, wd[3])
    cv.line(25, 31, 33, 22, dw[1])
    cv.line(24, 26, 23, 14, dw[2])

    # 3. Layered Asymmetric Ancient Cedar Bough Clusters (9 organic sub-lobes, ZERO lollipop!)
    # Deep sacred evergreen tone set:
    # [outline_dark, deep_crevice, dark_mid, mid_leaf, lit_leaf, bright_crest]
    cedar_back = [fl[0], fl[1], md[1], fl[2], gr[2], fl[4]]
    cedar_main = [fl[0], fl[1], fl[2], gr[2], fl[4], gr[4]]
    cedar_crest = [fl[0], fl[1], gr[1], fl[3], gr[3], gr[4]]

    # Back/lower drooping bough tier first (creates deep layered shadow pockets under upper tiers!)
    draw_organic_foliage_lobe(cv, 10, 32, 8.2, 6.2, cedar_back, seed=11)
    draw_organic_foliage_lobe(cv, 37, 32, 8.4, 6.2, cedar_back, seed=19)
    draw_organic_foliage_lobe(cv, 24, 34, 8.5, 5.8, cedar_back, seed=27)

    # Middle sweeping wide cedar bough tier (asymmetric left & right wings + dark gap notches)
    draw_organic_foliage_lobe(cv, 11, 21, 8.8, 6.5, cedar_main, seed=37)
    draw_organic_foliage_lobe(cv, 36, 21, 8.6, 6.4, cedar_main, seed=43)
    draw_organic_foliage_lobe(cv, 23, 24, 8.6, 6.2, cedar_main, seed=53)

    # Upper cathedral crown boughs & ragged sacred cedar spire apex (y=1..17)
    draw_organic_foliage_lobe(cv, 16, 12, 7.2, 5.8, cedar_crest, seed=67)
    draw_organic_foliage_lobe(cv, 31, 13, 7.0, 5.6, cedar_main, seed=73)
    draw_organic_foliage_lobe(cv, 24, 6, 6.4, 5.2, cedar_crest, seed=89)

    # Hand-sculpted ragged cedar needle tufts at spire tip & wing tips + peek of dark trunk limb
    for px, py, pc in [
        (23, 1, gr[3]), (24, 1, fl[2]), (22, 2, gr[4]), (25, 2, fl[1]),
        (2, 21, fl[3]), (1, 31, fl[2]), (45, 22, fl[1]), (46, 32, fl[0]),
        # Glimpse of ancient reddish-brown cedar bough inside shadow gap (authentic tree anatomy!)
        (18, 26, wd[3]), (19, 27, dw[2]), (29, 25, dw[2]), (30, 24, wd[2]),
    ]:
        cv.set(px, py, pc)

    # 4. Thick Braided Sacred Shimenawa Rope & 3 Crisp Well-Separated White Shide (y=43..51)
    draw_shimenawa_and_shide(cv, 19, 28, 43, shide_xs=[20, 24, 28], thick=3)

    cv.save("jp-j03-shinboku-cedar")


# ---------------------------------------------------------------------------
# 5. jp-j03-shinboku-sakura (48x64, 3x4, Class C, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_shinboku_sakura() -> None:
    """
    Breathtaking giant sacred weeping cherry-blossom tree (枝垂れ桜の御神木, 48x64, 3x4):
    - Multi-lobed pastel-pink blossom clouds with internal rose-shadow crevices (zero smooth ball!)
    - Graceful cascading weeping blossom tresses hanging on left & right flanks
    - Dark gnarled cherry-bark trunk with horizontal lenticels, wrapped in shimenawa + white shide
    - Fallen pink petals scattered across the dark ground contact shadow
    """
    cv = Canvas(48, 64)
    pk = P["pink"]
    wh = P["white"]
    kn = P["kinari"]
    dw = P["darkwood"]
    ch = P["cha"]
    ms = P["moss"]

    # 1. Serrated ground shadow + drifted fallen cherry petals on ground (y=52..62)
    draw_serrated_ground_shadow(cv, 24, 57, 18, 4)

    # 2. Gnarled Dark Cherry-Bark Trunk & Sculpted Flared Root Toes (y=30..58)
    for y in range(30, 59):
        curve = -0.5 if 36 <= y <= 47 else (0.3 if y < 36 else 0.0)
        cx_t = 24.0 + curve
        if y < 50:
            hw = 4.6
        elif y < 54:
            hw = 4.6 + (y - 49) * 0.55
        else:
            hw = 6.8 + (y - 53) * 0.70
        lx = int(round(cx_t - hw))
        rx = int(round(cx_t + hw))
        for x in range(lx, rx + 1):
            if y == 57 and x in (lx + 3, 21, 26, rx - 2):
                continue
            if y == 58 and x not in (lx + 1, lx + 2, 23, 24, rx - 2, rx - 1):
                continue
            if x == lx:
                col = dw[1]
            elif x == rx:
                col = dw[0]
            else:
                rel = (x - lx) / max(1.0, float(rx - lx))
                root_crease = (y >= 52 and x in (21, 26))
                if y < 37:
                    col = dw[1] if rel < 0.5 else dw[0]
                elif root_crease:
                    col = dw[1]
                elif rel < 0.28:
                    col = dw[4]
                elif rel < 0.56:
                    col = ch[2] if (y % 4 != 0) else kn[1]   # cherry bark horizontal lenticels!
                elif rel < 0.80:
                    col = dw[2]
                else:
                    col = dw[1]
                if y >= 54 and hnoise(x, y, 509) > 760:
                    col = ms[2]
            cv.set(x, y, col)

    # Spreading dark cherry branches visible in canopy clefts
    cv.line(23, 33, 12, 22, dw[1])
    cv.line(24, 33, 13, 22, dw[3])
    cv.line(25, 32, 36, 21, dw[1])
    cv.line(24, 28, 22, 15, dw[2])

    # 3. Layered Organic Pastel-Pink Sakura Canopy Lobes (9 asymmetric lobes)
    sakura_deep = [pk[0], pk[1], pk[2], pk[3], pk[4], pk[5]]
    sakura_main = [pk[0], pk[1], pk[2], pk[4], pk[5], wh[6]]
    sakura_bright = [pk[1], pk[2], pk[3], pk[4], pk[5], wh[6]]

    # Lower/outer billowing blossom boughs
    draw_organic_foliage_lobe(cv, 9, 28, 7.8, 6.0, sakura_deep, seed=101)
    draw_organic_foliage_lobe(cv, 38, 28, 8.0, 6.0, sakura_deep, seed=107)
    draw_organic_foliage_lobe(cv, 24, 30, 8.4, 5.2, sakura_deep, seed=113)

    # Mid-canopy lush sakura billows
    draw_organic_foliage_lobe(cv, 12, 18, 8.8, 6.4, sakura_main, seed=127)
    draw_organic_foliage_lobe(cv, 35, 18, 8.6, 6.4, sakura_main, seed=131)
    draw_organic_foliage_lobe(cv, 24, 20, 9.0, 6.2, sakura_bright, seed=139)

    # Upper sunlit sakura crown lobes (with distinct sky valley so it's asymmetric!)
    draw_organic_foliage_lobe(cv, 18, 9, 7.8, 5.8, sakura_bright, seed=149)
    draw_organic_foliage_lobe(cv, 30, 10, 7.6, 5.6, sakura_main, seed=157)
    draw_organic_foliage_lobe(cv, 23, 6, 6.5, 4.8, sakura_bright, seed=163)

    # 4. Signature Weeping Sakura Cascading Blossom Tresses (organic gently swaying petal clusters)
    weeping_strands = [
        (3, 31, 38, True), (6, 33, 41, True), (9, 33, 42, True), (13, 33, 39, False),
        (35, 33, 39, False), (38, 33, 42, False), (41, 32, 40, False), (44, 30, 37, False),
    ]
    for sx, sy0, sy1, is_left in weeping_strands:
        for wy in range(sy0, sy1 + 1):
            sway = -1 if (is_left and wy >= sy1 - 2) else (1 if (not is_left and wy >= sy1 - 2) else 0)
            wx = sx + sway
            if wy == sy1 - 1:
                continue  # slight natural blossom break near tip!
            col = (wh[6] if wy % 3 == 0 else pk[5]) if is_left else (pk[4] if wy % 2 == 0 else pk[3])
            cv.set(wx, wy, col)
            if (wy - sy0) in (1, 3):
                cv.set(wx + (1 if is_left else -1), wy, pk[4] if is_left else pk[2])

    # Peek of dark cherry twigs inside canopy crevices for botanical realism
    for tx, ty in [(17, 23), (18, 24), (29, 22), (30, 23), (22, 13)]:
        cv.set(tx, ty, dw[1])

    # 5. Thick Sacred Shimenawa Rope + 3 Crisp White Shide around Cherry Trunk (y=43..50)
    draw_shimenawa_and_shide(cv, 19, 28, 43, shide_xs=[20, 24, 28], thick=3)

    # 6. Drifted Pastel-Pink Cherry Petals in Air & Scattered Across Ground Shadow
    petals = [
        (6, 45, pk[5]), (12, 46, wh[6]), (36, 45, pk[4]), (41, 44, pk[5]),
        (8, 56, pk[5]), (9, 57, pk[4]), (11, 55, wh[6]), (13, 58, pk[5]), (14, 59, pk[4]),
        (16, 54, pk[5]), (18, 59, wh[6]), (21, 59, pk[5]), (26, 59, pk[4]), (29, 58, pk[5]),
        (32, 55, pk[4]), (34, 57, wh[6]), (35, 58, pk[5]), (38, 56, pk[4]), (39, 57, pk[5]),
    ]
    for px, py, pc in petals:
        cv.set(px, py, pc)

    cv.save("jp-j03-shinboku-sakura")


# ---------------------------------------------------------------------------
# 6. jp-j03-shinboku-ginkgo (48x64, 3x4, Class C, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_shinboku_ginkgo() -> None:
    """
    Magnificent autumn sacred giant ginkgo tree (大銀杏の御神木, 48x64, 3x4):
    - Iconic ascending fan-billow golden-yellow multi-lobe crown (zero lollipop sphere!)
    - Deep amber-bronze internal bough crevices & exposed warm umber branches
    - Thick furrowed ancient ginkgo trunk with shimenawa + white shide
    - Glowing golden carpet of fallen ginkgo fan-leaves blanketing the base & ground shadow
    """
    cv = Canvas(48, 64)
    yl = P["yellow"]
    og = P["orange"]
    ch = P["cha"]
    sl = P["soil"]
    dw = P["darkwood"]
    sw = P["straw"]

    # 1. Serrated ground shadow + golden fallen-leaf carpet (y=52..62)
    draw_serrated_ground_shadow(cv, 24, 57, 18, 4)

    # 2. Stout Deeply-Furrowed Ancient Ginkgo Trunk & Sculpted Root Toes (y=32..58)
    for y in range(32, 59):
        if y < 50:
            hw = 5.0
        elif y < 54:
            hw = 5.0 + (y - 49) * 0.55
        else:
            hw = 7.2 + (y - 53) * 0.70
        lx = int(round(23.5 - hw))
        rx = int(round(23.5 + hw))
        for x in range(lx, rx + 1):
            if y == 57 and x in (lx + 3, 21, 26, rx - 2):
                continue
            if y == 58 and x not in (lx + 1, lx + 2, 23, 24, rx - 1):
                continue
            if x == lx:
                col = ch[0]
            elif x == rx:
                col = dw[0]
            else:
                rel = (x - lx) / max(1.0, float(rx - lx))
                root_crease = (y >= 52 and x in (20, 26))
                furrow = ((x * 2 + (y // 3)) % 4 == 0) or root_crease
                if y < 39:
                    col = ch[1] if rel < 0.5 else ch[0]
                elif rel < 0.26:
                    col = sl[4] if not furrow else ch[3]
                elif rel < 0.56:
                    col = sl[3] if not furrow else ch[2]
                elif rel < 0.80:
                    col = ch[2] if not furrow else ch[1]
                else:
                    col = ch[1]
            cv.set(x, y, col)

    # Characteristic ancient ginkgo aerial burl ("chichi" 乳) hanging under lower bough at x=19, y=36..40
    cv.vline(18, 36, 39, sl[3])
    cv.vline(19, 36, 40, ch[2])

    # Ascending ginkgo main limbs visible in upper/mid clefts
    cv.line(22, 34, 11, 20, ch[1])
    cv.line(23, 34, 12, 20, sl[3])
    cv.line(25, 34, 36, 20, ch[1])
    cv.line(24, 30, 24, 13, ch[2])

    # 3. Flaring Ascending Fan-Shaped Golden Ginkgo Canopy Lobes (10 lush multi-layered lobes!)
    ginkgo_shade = [yl[0], yl[1], og[2], yl[2], og[4], yl[4]]
    ginkgo_gold = [yl[0], og[1], yl[2], yl[3], yl[4], yl[5]]
    ginkgo_sun = [yl[0], yl[1], yl[2], og[4], yl[4], yl[5]]

    # Fuller lower-mid golden fan boughs
    draw_organic_foliage_lobe(cv, 11, 30, 8.2, 6.2, ginkgo_shade, seed=211)
    draw_organic_foliage_lobe(cv, 36, 30, 8.2, 6.2, ginkgo_shade, seed=223)
    draw_organic_foliage_lobe(cv, 24, 32, 8.4, 5.8, ginkgo_shade, seed=227)

    # Wide flaring upper-mid fan wings (iconic giant icho fan silhouette!)
    draw_organic_foliage_lobe(cv, 9, 19, 8.8, 7.0, ginkgo_sun, seed=233)
    draw_organic_foliage_lobe(cv, 38, 19, 8.8, 7.0, ginkgo_gold, seed=239)
    draw_organic_foliage_lobe(cv, 18, 22, 7.6, 6.0, ginkgo_gold, seed=240)
    draw_organic_foliage_lobe(cv, 29, 22, 7.6, 6.0, ginkgo_gold, seed=241)

    # Towering ascending fan plumes at the crown (y=1..15)
    draw_organic_foliage_lobe(cv, 14, 9, 7.6, 6.2, ginkgo_sun, seed=251)
    draw_organic_foliage_lobe(cv, 33, 9, 7.6, 6.0, ginkgo_gold, seed=257)
    draw_organic_foliage_lobe(cv, 24, 7, 7.0, 5.8, ginkgo_sun, seed=263)

    # Peek of dark umber ginkgo branches inside golden clefts
    for bx, by, bc in [
        (17, 26, ch[1]), (18, 27, sl[2]), (29, 26, ch[1]), (30, 25, ch[0]),
        (19, 14, yl[0]), (28, 14, yl[1]),
    ]:
        cv.set(bx, by, bc)

    # 4. Thick Braided Shimenawa Rope + 3 Crisp White Shide around Ginkgo Trunk (y=43..50)
    draw_shimenawa_and_shide(cv, 19, 28, 43, shide_xs=[20, 24, 28], thick=3)

    # 5. Lush Golden Carpet of Fallen Ginkgo Fan-Leaves Blanketing Ground Shadow (x=7..41, y=54..61)
    for y in range(54, 62):
        for x in range(7, 41):
            nx = (x - 24.0) / 16.5
            ny = (y - 58.0) / 3.8
            d = nx * nx + ny * ny
            h = hnoise(x, y, 619)
            if d <= 0.96 and h > 340:
                if y <= 56 and 18 <= x <= 29:
                    continue
                if h > 850:
                    col = yl[5] if x < 28 else yl[4]
                elif h > 650:
                    col = yl[4] if x < 30 else yl[3]
                elif h > 480:
                    col = og[4] if (x + y) % 2 == 0 else yl[3]
                else:
                    col = yl[2] if x < 26 else sw[2]
                cv.set(x, y, col)

    cv.save("jp-j03-shinboku-ginkgo")


# ---------------------------------------------------------------------------
# 7. jp-j03-shinboku-hollow (48x64, 3x4, Class C, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_shinboku_hollow() -> None:
    """
    Mystical ancient gnarled hollow oak/cedar sacred tree (洞のある古木御神木, 48x64, 3x4):
    - Massive gnarled 1000-year split trunk with a dark cavernous hollow (祠/洞 uro) at base
    - Weathered lightning-struck pale deadwood snag spire rising from center-right split
    - Thick double-coiled sacred shimenawa rope + 4 crisp white shide binding the ancient bole
    - Sprouting lush asymmetric emerald bough clusters on left, upper-left & right limbs (zero circles!)
    """
    cv = Canvas(48, 64)
    fl = P["foliage"]
    gr = P["green"]
    ms = P["moss"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["stone"]
    ik = P["ink"]

    # 1. Serrated ground contact shadow (y=52..61)
    draw_serrated_ground_shadow(cv, 24, 57, 18, 4)

    # 2. Monumental Gnarled Ancient Hollow Trunk & Clawed Mossy Roots (x=13..35, y=28..59)
    for y in range(28, 60):
        if y < 44:
            hw = 6.2
        elif y < 52:
            hw = 6.5 + (y - 44) * 0.25
        else:
            hw = 8.5 + (y - 52) * 0.55
        twist = -0.6 if 34 <= y <= 43 else 0.2
        lx = int(round(24.0 + twist - hw))
        rx = int(round(24.0 + twist + hw))
        for x in range(lx, rx + 1):
            if y >= 57 and x in (lx + 2, lx + 3, 18, 29, rx - 3, rx - 2):
                continue
            if x == lx:
                col = dw[1]
            elif x == rx:
                col = dw[0]
            else:
                rel = (x - lx) / max(1.0, float(rx - lx))
                gnarl = ((x * 3 + y) % 5 == 0)
                if rel < 0.22:
                    col = cd[3] if not gnarl else wd[3]
                elif rel < 0.52:
                    col = wd[4] if not gnarl else dw[3]
                elif rel < 0.78:
                    col = wd[2] if not gnarl else dw[2]
                else:
                    col = dw[1]
                if (y >= 51 or (33 <= y <= 36 and rel < 0.35)) and hnoise(x, y, 733) > 610:
                    col = ms[4] if rel < 0.4 else (ms[3] if rel < 0.7 else fl[2])
            cv.set(x, y, col)

    # 3. Weathered Lightning-Struck Deadwood Snag Spire & Thick Gnarled Limbs (y=7..33)
    # Left massive living limb (reaching up-left to x=11..19, y=18..31)
    for step in range(14):
        bx = 19 - step // 2
        by = 30 - step
        cv.hline(bx - 2, bx + 2, by, wd[3])
        cv.set(bx - 2, by, dw[1])
        cv.set(bx + 2, by, dw[0])
    # Right gnarled living limb (reaching right to x=28..38, y=20..31)
    for step in range(12):
        bx = 28 + (step * 3) // 4
        by = 30 - step
        cv.hline(bx - 2, bx + 2, by, wd[2])
        cv.set(bx - 2, by, wd[4])
        cv.set(bx + 2, by, dw[0])

    # Dramatic bleached deadwood lightning-snapped snag spire (x=25..29, y=6..28)
    for y in range(6, 29):
        if y < 11:
            sx0, sx1 = 27, 28
        elif y < 17:
            sx0, sx1 = 26, 29
        else:
            sx0, sx1 = 24, 29
        for x in range(sx0, sx1 + 1):
            if y == 6 and x == 28:
                continue
            if x == sx0:
                col = st[5] if y < 19 else cd[4]
            elif x == sx1:
                col = dw[2]
            else:
                col = st[4] if y < 16 else cd[3]
            cv.set(x, y, col)
    # Jagged splintered side stub on deadwood snag at (30..31, 13..15)
    cv.set(30, 14, st[4])
    cv.set(31, 13, st[5])
    cv.set(30, 15, dw[2])

    # 4. Cavernous Dark Hollow Opening (洞 uro, x=20..27, y=45..57) in Lower Bole!
    for y in range(45, 58):
        # Arched Gothic-natural bark hollow opening widest near base
        if y == 45:
            hx0, hx1 = 22, 25
        elif y <= 47:
            hx0, hx1 = 21, 26
        else:
            hx0, hx1 = 20, 27
        # Warm pale callused inner heartwood scar rim framing the dark hollow!
        cv.set(hx0 - 1, y, cd[4] if y > 46 else wd[3])
        cv.set(hx1 + 1, y, wd[2])
        for x in range(hx0, hx1 + 1):
            # Deep mysterious shadow void inside hollow
            cv.set(x, y, ik[0] if (x > hx0 and y < 56) else dw[0])
    cv.hline(21, 26, 44, wd[2])
    # Tiny sacred mossy stone/mirror offering glinting faintly deep inside the hollow base!
    cv.hline(22, 25, 56, st[3])
    cv.hline(23, 24, 55, st[5])
    cv.set(23, 54, P["white"][5])

    # 5. Sprouting Fresh Living Green Boughs (6 asymmetric layered clusters — dead + living contrast!)
    # Note: deliberately leaves the jagged bleached snag tip (x=26..31, y=6..15) exposed & dramatic!
    fresh_shade = [fl[0], fl[1], fl[2], fl[3], fl[4], fl[5]]
    fresh_sun = [fl[0], fl[1], fl[2], gr[3], fl[5], fl[6]]

    # Left lush living crown & drooping bough
    draw_organic_foliage_lobe(cv, 9, 25, 7.6, 5.6, fresh_shade, seed=307)
    draw_organic_foliage_lobe(cv, 11, 15, 8.4, 6.2, fresh_sun, seed=313)
    draw_organic_foliage_lobe(cv, 19, 8, 7.2, 5.6, fresh_sun, seed=317)
    draw_organic_foliage_lobe(cv, 19, 18, 6.8, 5.2, fresh_shade, seed=331)

    # Right sprouting lower-mid living boughs flanking the bleached snag
    draw_organic_foliage_lobe(cv, 37, 26, 7.6, 5.6, fresh_shade, seed=337)
    draw_organic_foliage_lobe(cv, 37, 17, 7.4, 5.6, fresh_sun, seed=347)

    # Re-expose tip of bleached deadwood snag clearly rising through upper-right cleft!
    for sx, sy, sc in [
        (27, 6, st[5]), (27, 7, st[5]), (28, 7, st[3]),
        (26, 8, st[5]), (27, 8, st[4]), (28, 8, dw[2]),
        (26, 9, st[5]), (27, 9, st[4]), (28, 9, dw[2]),
        (26, 10, cd[4]), (27, 10, st[4]), (28, 10, dw[2]),
        (29, 13, st[4]), (30, 12, st[5]),
    ]:
        cv.set(sx, sy, sc)

    # 6. Heavy Double-Coiled Sacred Shimenawa Rope + 3 Well-Spaced Large White Shide above Hollow (y=38..46)
    draw_shimenawa_and_shide(cv, 17, 30, 38, shide_xs=[19, 24, 29], thick=4)

    cv.save("jp-j03-shinboku-hollow")


# ---------------------------------------------------------------------------
# 8. jp-j03-taikobashi-red (64x32, 4x2, Class A)
# ---------------------------------------------------------------------------

def gen_taikobashi_red() -> None:
    """
    Graceful arched vermilion-red Japanese shrine wooden drum bridge (太鼓橋 taikobashi, 64x32, 4x2, Class A):
    - Spans horizontally across shimmering shrine pond water flanked by mossy stone abutments
    - True 3/4 Class A depth:
      1) Arched back vermilion railing + 6 brass giboshi post finials
      2) Wide 7px visible 3/4 arched wooden plank bridge deck with anti-slip wooden cleats!
      3) Arched front vermilion handrail + 6 front posts with gleaming brass giboshi finials
      4) Thick curved vermilion side girder & dark under-arch vault reflecting on water
    """
    cv = Canvas(64, 32)
    rd = P["red"]
    ak = P["aka"]
    cd = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["stone"]
    fg = P["flagstone"]
    ms = P["moss"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]

    def arch_y(x: int) -> int:
        """Parabolic drum-bridge deck top curve: 0 at crown x=31..32, +9 at ends x=3..60."""
        u = (x - 31.5) / 28.5
        return int(round(9.0 * (u * u)))

    # 1. Shimmering Shrine Pond Water & Arched Bridge Reflection (x=8..55, y=17..30)
    for y in range(18, 31):
        for x in range(8, 56):
            if y == 18:
                col = tl[1]
            elif y <= 22:
                col = gl[1] if 16 <= x <= 47 else tl[2]
            elif y <= 27:
                col = tl[2] if (x + y) % 5 != 0 else gl[3]
            else:
                col = gl[3] if (x + y) % 4 != 0 else tl[3]
            cv.set(x, y, col)
    # Warm crimson reflection bands & crisp white water ripples under the vault
    for rx, ry, rc in [
        (16, 25, rd[0]), (17, 25, rd[1]), (46, 25, rd[1]), (47, 25, rd[0]),
        (23, 27, gl[5]), (24, 27, wh[6]), (25, 27, gl[5]),
        (37, 28, gl[5]), (38, 28, gl[6]), (39, 28, gl[5]),
        (29, 24, tl[3]), (30, 24, gl[4]), (31, 24, gl[4]),
        (19, 29, gl[5]), (20, 29, gl[5]), (43, 26, gl[5]),
    ]:
        cv.set(rx, ry, rc)

    # 2. Left & Right Carved Stone Abutment Embankments (x=1..11 and x=52..62, y=15..30)
    for side, x0, x1 in [("L", 1, 11), ("R", 52, 62)]:
        cv.rect(x0, 16, x1, 20, st[5])       # 5px 3/4 stone bank top
        cv.hline(x0, x1, 15, st[1])
        cv.hline(x0, x1, 21, st[4])          # front lip
        cv.rect(x0, 22, x1, 29, fg[3])       # vertical stone masonry retaining wall
        cv.hline(x0, x1, 25, fg[1])          # mortar course
        cv.vline(x0 + 5, 22, 29, fg[1])
        cv.hline(x0, x1, 30, fg[0])
        # Moss patches near waterline
        cv.set(x0 + 2, 28, ms[3])
        cv.set(x0 + 3, 29, ms[2])
        cv.set(x1 - 2, 28, ms[2])

    # 3. Back Arched Vermilion Railing & Back Brass Giboshi Posts (recessed behind deck)
    post_xs = [6, 16, 26, 37, 47, 57]
    for x in range(4, 60):
        ay = arch_y(x)
        # Back top handrail (kohori) at y = 3 + ay
        y_rail = 3 + ay
        cv.set(x, y_rail - 1, rd[0])
        cv.set(x, y_rail, rd[4])
        cv.set(x, y_rail + 1, rd[2])
        # Back middle rail (hirageta) at y = 6 + ay
        cv.set(x, y_rail + 3, rd[2])

    for px in post_xs:
        ay = arch_y(px)
        y_top = 1 + ay
        # Brass giboshi onion finial on back post
        cv.set(px, y_top, yl[5])
        cv.set(px + 1, y_top, yl[3])
        cv.set(px, y_top + 1, yl[4])
        cv.set(px + 1, y_top + 1, og[2])
        # Back vermilion post shaft down to deck back edge (y_top+2 .. 8+ay)
        for py in range(y_top + 2, 9 + ay):
            cv.set(px, py, rd[3])
            cv.set(px + 1, py, rd[1])

    # 4. Wide 7px Visible 3/4 Arched Wooden Plank Deck (y = 8+ay .. 14+ay)!
    for x in range(2, 62):
        ay = arch_y(x)
        y_d0 = 8 + ay
        cv.set(x, y_d0, dw[1])               # north deck curb shadow under back rail
        is_cleat = (x % 4 == 0)              # wooden anti-slip step cleats across drum arch!
        for dy in range(1, 7):
            py = y_d0 + dy
            if is_cleat:
                col = cd[6] if dy <= 4 else cd[4]
            elif (x % 4 == 1):
                col = fw[2]                  # shadow immediately behind cleat
            else:
                col = cd[5] if (dy <= 4 and x < 44) else cd[4]
            cv.set(x, py, col)

    # 5. Thick Curved Vermilion Bridge Side Girder & Dark Under-Arch Vault (y = 15+ay .. 21+ay)
    for x in range(3, 61):
        ay = arch_y(x)
        yg = 15 + ay
        # Front vermilion deck curb & arched outer girder beam
        cv.set(x, yg, rd[4] if x < 46 else rd[3])
        cv.set(x, yg + 1, rd[3])
        cv.set(x, yg + 2, rd[2])
        cv.set(x, yg + 3, rd[0])
        # Black iron decorative girder brackets (kanagu) at post stations
        if x in post_xs or (x - 1) in post_xs:
            cv.set(x, yg + 1, kr[2])
            cv.set(x, yg + 2, yl[3])
        # Deep shadow of under-arch timber ribs over water (x=12..51)
        if 12 <= x <= 51:
            cv.set(x, yg + 4, dw[0])
            if yg + 5 <= 24:
                cv.set(x, yg + 5, gl[0])

    # 6. Front Arched Vermilion Railing & Gleaming Brass Giboshi Posts (in front of deck!)
    for x in range(4, 60):
        ay = arch_y(x)
        yf = 10 + ay
        # Sunlit top of front vermilion handrail
        cv.set(x, yf - 1, rd[0])
        cv.set(x, yf, ak[6] if 14 <= x <= 44 else rd[4])
        cv.set(x, yf + 1, rd[3])
        # Lower front middle rail at yf + 3
        cv.set(x, yf + 3, rd[3] if x < 45 else rd[2])
        cv.set(x, yf + 4, rd[0])

    for px in post_xs:
        ay = arch_y(px)
        yf_top = 8 + ay
        # Gleaming sculpted brass giboshi (擬宝珠) onion finial (2x3)
        cv.set(px, yf_top, wh[6])            # specular brass glint
        cv.set(px + 1, yf_top, yl[4])
        cv.set(px, yf_top + 1, yl[5])
        cv.set(px + 1, yf_top + 1, og[3])
        cv.set(px, yf_top + 2, kr[2])        # bronze neck ring
        cv.set(px + 1, yf_top + 2, kr[1])
        # Front vermilion post shaft anchored cleanly into outer girder
        for py in range(yf_top + 3, 17 + ay):
            cv.set(px, py, rd[4])
            cv.set(px + 1, py, rd[2])
        cv.set(px, 16 + ay, kr[1])
        cv.set(px + 1, 16 + ay, kr[0])

    cv.save("jp-j03-taikobashi-red")


# ---------------------------------------------------------------------------
# 9. jp-j03-shrine-steps-st (64x32, 4x2, Class A)
# ---------------------------------------------------------------------------

def gen_shrine_steps_st() -> None:
    """
    Weathered light-granite Japanese hillside shrine stone staircase section (64x32, 4x2, Class A):
    - Strictly parallel vertical outer edges (x=3..60, ZERO 1-point trapezoid narrowing!)
    - 5 distinct 3/4 granite steps ascending bottom-to-top (each step = 4px flat tread + 2px vertical riser)
    - Thick stepped mossy granite side curbs (耳石 mimishi, x=3..10 & x=53..60)
    - Weathered cracks, damp green moss tufts, and scattered scarlet/golden autumn maple leaves
    """
    cv = Canvas(64, 32)
    st = P["stone"]
    ib = P["ibushi"]
    fg = P["flagstone"]
    wh = P["white"]
    ms = P["moss"]
    fl = P["foliage"]
    mp = P["maple"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]

    # Ground contact shadow along bottom front riser & right side (y=31)
    cv.hline(3, 61, 31, P["asphalt"][1])
    cv.vline(61, 3, 31, P["asphalt"][1])

    # 1. Five 3/4 Granite Steps inside x=11..52, y=1..30 (each step 6px tall: 4px tread + 2px riser)
    cv.hline(11, 52, 0, st[1])
    seam_offsets = [0, 5, 2, 7, 3]
    for step_idx in range(5):
        y0 = 1 + step_idx * 6
        # y0..y0+2: flat 3/4 horizontal granite tread top
        # y0+3: crisp sunlit front nose bevel of tread
        # y0+4..y0+5: vertical shaded granite riser face + bottom shadow crease
        for dy in range(6):
            y = y0 + dy
            for x in range(11, 53):
                # Staggered vertical stone block joints every 10px
                is_seam = ((x + seam_offsets[step_idx]) % 10 == 0) and (13 <= x <= 50)
                # Left curb casts a 2px soft shadow onto left edge of treads (x=11..12)
                in_curb_shadow = (x <= 12)
                if dy == 0:
                    # Crease shadow cast by riser above (or back lip on top step)
                    col = st[2] if step_idx > 0 else st[5]
                elif dy in (1, 2):
                    if in_curb_shadow:
                        col = st[4]
                    elif is_seam:
                        col = st[3]
                    else:
                        col = ib[7] if (x < 38 and dy == 2) else st[6]
                elif dy == 3:
                    # Crisp 1px sunlit front step nose!
                    col = st[5] if (in_curb_shadow or is_seam) else wh[5]
                elif dy == 4:
                    # Vertical stone riser upper row
                    col = st[2] if is_seam else (st[4] if x < 36 else st[3])
                else:
                    # Vertical stone riser base shadow row
                    col = st[1] if (is_seam or x > 40) else st[2]
                cv.set(x, y, col)

    # Subtle weathered stone cracks on 2 treads
    for cx_pt, cy_pt in [(25, 8), (26, 9), (41, 20), (40, 21), (40, 22)]:
        cv.set(cx_pt, cy_pt, st[2])

    # 2. Left & Right Stepped Granite Side Curbs (耳石, x=3..10 and x=53..60, y=0..30)
    # Strictly straight vertical outer borders x=3 and x=60!
    for side, x0, x1 in [("L", 3, 10), ("R", 53, 60)]:
        cv.hline(x0, x1, 0, st[0])
        for y in range(1, 31):
            # Stepped stone curb blocks every 10px in Y (3 stepped cheek blocks ascending!)
            blk = (y - 1) // 10
            by = (y - 1) % 10
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = st[1] if side == "L" else st[2]
                elif x == x1:
                    col = st[1] if side == "L" else st[0]
                else:
                    # 6px 3/4 flat sloped/stepped curb top (by=0..5), 1px bevel (by=6), 3px front step face (by=7..9)
                    if by == 0 and blk > 0:
                        col = st[3]
                    elif by <= 5:
                        col = ib[7] if (side == "L" or x < x0 + 5) else st[6]
                    elif by == 6:
                        col = wh[5] if x < x1 - 1 else st[5]
                    elif by <= 8:
                        col = st[4] if x < x0 + 5 else st[3]
                    else:
                        col = st[1] if y == 30 else st[2]
                cv.set(x, y, col)

    # 3. Damp Emerald Shrine Moss Tufts Clinging to Curb Bases & Step Corners
    moss_pts = [
        # Left curb & inner step corners
        (4, 9, ms[3]), (5, 9, ms[4]), (11, 5, ms[2]), (11, 6, ms[3]), (12, 6, ms[2]),
        (4, 19, ms[4]), (5, 19, ms[3]), (6, 19, ms[2]), (11, 17, fl[3]), (11, 18, ms[3]), (12, 18, ms[4]),
        (4, 28, fl[3]), (4, 29, fl[2]), (5, 29, ms[3]), (6, 29, ms[2]),
        (11, 29, fl[2]), (12, 29, ms[3]), (13, 29, ms[2]),
        # Right curb & inner step corners
        (52, 11, ms[2]), (52, 12, ms[3]), (51, 12, ms[2]), (58, 9, ms[3]), (59, 9, ms[2]),
        (52, 23, ms[3]), (51, 23, ms[4]), (50, 23, ms[2]),
        (56, 28, ms[3]), (57, 29, fl[3]), (58, 29, ms[2]), (59, 29, fl[2]),
        (51, 29, ms[2]), (52, 29, fl[2]),
    ]
    for mx, my, mc in moss_pts:
        cv.set(mx, my, mc)

    # 4. Vivid Fallen Scarlet & Golden Autumn Maple Leaves Drifted Across Steps & Curbs!
    def draw_maple_leaf(lx: int, ly: int, main_c: tuple[int, int, int, int], hi_c: tuple[int, int, int, int]) -> None:
        """Crisp 3x2 / cross-shaped fallen momiji leaf cluster with dark stem shadow."""
        cv.set(lx, ly, hi_c)
        cv.set(lx + 1, ly, main_c)
        cv.set(lx - 1, ly + 1, main_c)
        cv.set(lx, ly + 1, mp[2])

    draw_maple_leaf(16, 3, rd[4], og[4])
    draw_maple_leaf(45, 8, mp[4], rd[4])
    draw_maple_leaf(20, 14, mp[4], og[4])
    draw_maple_leaf(14, 15, yl[4], yl[5])
    draw_maple_leaf(38, 15, rd[3], rd[4])
    draw_maple_leaf(48, 20, mp[4], og[4])
    draw_maple_leaf(28, 26, rd[4], yl[4])
    draw_maple_leaf(15, 27, mp[3], rd[4])
    # Single drifted leaves on stone curbs
    cv.set(7, 13, rd[4])
    cv.set(8, 14, mp[3])
    cv.set(56, 17, og[4])
    cv.set(57, 17, rd[3])
    cv.set(49, 27, yl[4])

    cv.save("jp-j03-shrine-steps-st")


# ---------------------------------------------------------------------------
# 10. jp-j03-tamagaki-fence (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def gen_tamagaki_fence() -> None:
    """
    Crisp vermilion-and-white Japanese shrine sacred perimeter lattice fence (玉垣 tamagaki, 48x32, 3x2, Class A):
    - Low carved light-granite stone coping wall at bottom (Class A: 4px flat 3/4 top shelf + 5px ashlar front)
    - Dark kawara/copper-capped continuous 5px 3/4 top coping roof along fence crest
    - 3 sturdy vermilion main posts with white sacred upper bands, brass post caps & black nemaki shoes
    - 2 bays of crisp vermilion vertical lattice balusters above white plaster/wood dado panels
    """
    cv = Canvas(48, 32)
    rd = P["red"]
    ak = P["aka"]
    wh = P["white"]
    cw = P["coolwhite"]
    kw = P["kawara"]
    kr = P["kuro"]
    st = P["stone"]
    ib = P["ibushi"]
    ms = P["moss"]
    yl = P["yellow"]

    # Ground contact shadow (y=30)
    cv.hline(2, 46, 30, P["asphalt"][1])
    cv.vline(46, 23, 30, P["asphalt"][1])

    # 1. Low Granite Stone Coping Base Wall (x=2..45, y=20..29 — Class A!)
    # 4px deep 3/4 flat stone coping top shelf (y=20..23), 1px front bevel (y=24), 5px ashlar front (y=25..29)
    cv.hline(2, 45, 20, st[1])            # north stone back edge
    cv.hline(3, 44, 21, st[5])            # 3/4 top row 1
    cv.hline(3, 44, 22, ib[6])            # 3/4 top row 2
    cv.hline(3, 44, 23, ib[7])            # 3/4 top row 3
    cv.hline(3, 44, 24, wh[5])            # crisp sunlit front bevel
    cv.vline(2, 21, 29, st[1])            # left vertical border
    cv.vline(45, 21, 29, st[0])           # right vertical border

    # Ashlar cut-stone front masonry (y=25..28) + base crease (y=29)
    cv.hline(3, 44, 25, st[3])            # under-lip shadow line
    cv.rect(3, 26, 44, 28, st[4])
    cv.hline(3, 26, 26, st[5])
    # Staggered vertical mortar joints & subtle horizontal course
    for jx in (11, 20, 29, 38):
        cv.vline(jx, 25, 27, st[2])
    cv.hline(3, 44, 27, st[3])
    for jx in (7, 16, 25, 34, 41):
        cv.vline(jx, 27, 28, st[2])
    cv.hline(2, 45, 29, st[0])

    # Tiny moss accents along stone base joints
    for mx, my, mc in [
        (4, 28, ms[3]), (5, 28, ms[2]), (16, 28, ms[2]),
        (34, 28, ms[3]), (42, 28, ms[2]), (43, 28, ms[1]),
    ]:
        cv.set(mx, my, mc)

    # 2. Continuous 3/4 Pitched Dark Copper/Kawara Coping Roof Cap (x=1..46, y=5..9 — 5px 3/4 roof!)
    cv.hline(2, 45, 5, kw[0])             # back roof edge
    cv.hline(2, 45, 6, kw[4])             # upper slope
    cv.hline(1, 46, 7, kw[6])             # ridge crest highlight
    cv.hline(1, 46, 8, kw[3])             # front slope
    cv.hline(1, 46, 9, kw[0])             # front eave rim
    # Vertical tile/seam ticks every 4px on cap roof
    for tx in range(4, 45, 4):
        cv.set(tx, 6, kw[5])
        cv.set(tx, 8, kw[2])

    # 3. Two Sacred Vermilion-and-White Lattice Bays (x=8..21 and x=26..39, y=10..21)
    for bx0, bx1 in [(8, 21), (26, 39)]:
        # Under-eave crisp white upper tie-beam (y=10..11)
        cv.hline(bx0, bx1, 10, cw[2])
        cv.hline(bx0, bx1, 11, wh[6])

        # Upper open sacred lattice window (y=12..15): rhythmic vermilion vertical balusters
        # with dark recessed gaps (transparent/deep navy shadow) so it reads as crisp open lattice!
        for x in range(bx0, bx1 + 1):
            offset = x - bx0
            if offset % 3 in (0, 1):
                # 2px vermilion baluster slat (left lit, right shaded)
                col_slat = rd[4] if (offset % 3 == 0) else rd[2]
                for y in range(12, 16):
                    cv.set(x, y, rd[1] if y == 12 else col_slat)
            else:
                # 1px recessed open gap (top eave shadow at y=12, transparent sky gap y=13..15!)
                cv.set(x, 12, kr[0])

        # Middle vermilion cross-rail (nuki, y=16)
        cv.hline(bx0, bx1, 16, rd[4])

        # Lower crisp white sacred dado panel (y=17..19) + vermilion bottom sill (y=20..21)
        cv.hline(bx0, bx1, 17, cw[3])     # shadow under middle rail
        cv.hline(bx0, bx1, 18, wh[6])     # pure sunlit white dado
        cv.hline(bx0, bx1, 19, wh[5])
        # Subtle vertical panel joint in center of dado
        mid_x = (bx0 + bx1) // 2
        cv.vline(mid_x, 17, 19, cw[2])

        # Vermilion bottom sill resting on the 3/4 granite shelf (y=20..21) + cast shadow on shelf (y=22)
        cv.hline(bx0, bx1, 20, rd[3])
        cv.hline(bx0, bx1, 21, rd[1])
        cv.hline(bx0, bx1, 22, st[3])

    # 4. Three Main Vermilion Shrine Posts (x=3..7, x=22..25, x=40..44) with White Collars & Brass Finials
    posts = [(3, 7), (22, 25), (40, 44)]
    for px0, px1 in posts:
        pw = px1 - px0 + 1
        # Decorative dark-bronze & gold cap block rising slightly above coping roof (y=3..5)
        cv.hline(px0, px1, 3, kr[0])
        cv.hline(px0, px1, 4, yl[4])
        cv.set(px0 + 1, 4, wh[6])
        cv.hline(px0, px1, 5, kr[2])

        # Post shaft (y=10..22) anchored onto granite coping top shelf
        for y in range(10, 23):
            for dx in range(pw):
                x = px0 + dx
                if dx == 0:
                    col = rd[1] if y < 20 else kr[0]
                elif dx == pw - 1:
                    col = rd[0] if y < 20 else kr[0]
                else:
                    if y in (10, 11):
                        # Crisp white sacred upper post collar band (化粧帯)
                        col = wh[6] if dx == 1 else cw[4]
                    elif y == 12:
                        # Golden/brass collar pin
                        col = yl[4] if dx == 1 else rd[2]
                    elif y >= 20:
                        # Black lacquer nemaki base shoe
                        col = kr[2] if dx == 1 else kr[1]
                    else:
                        col = ak[5] if dx == 1 else (rd[4] if dx == 2 else rd[2])
                cv.set(x, y, col)
        # Cast shadow of post base onto 3/4 stone shelf at y=23
        cv.hline(px0, px1, 23, st[2])

    cv.save("jp-j03-tamagaki-fence")


# ---------------------------------------------------------------------------
# QA 4x Contact Sheet Builder (Fits up to 3x4 = 48x64 -> 192x256 cleanly!)
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j03-chozuya-dragon", 4, 3, "A"),
    ("jp-j03-chozuya-bamboo", 3, 2, "A"),
    ("jp-j03-ladle-rack-stone", 2, 2, "A"),
    ("jp-j03-shinboku-cedar", 3, 4, "C"),
    ("jp-j03-shinboku-sakura", 3, 4, "C"),
    ("jp-j03-shinboku-ginkgo", 3, 4, "C"),
    ("jp-j03-shinboku-hollow", 3, 4, "C"),
    ("jp-j03-taikobashi-red", 4, 2, "A"),
    ("jp-j03-shrine-steps-st", 4, 2, "A"),
    ("jp-j03-tamagaki-fence", 3, 2, "A"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 364
    stage_box_h = 268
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
        "J03 (j03_shrine_temple_jizo) / Batch j03_b05 - Chozuya, Shinboku 4x, Bridge & Steps 4x QA Sheet (fable-city)",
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
        sy = y0 + 10 + (stage_box_h - up.height) // 2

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

        # 1x corner thumbnail cleanly aligned in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 8
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        extra = " | tree-boulevard" if th == 4 else ""
        draw.text(
            (x0 + 12, y0 + cell_h - 30),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}{extra}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_chozuya_dragon()
    gen_chozuya_bamboo()
    gen_ladle_rack_stone()
    gen_shinboku_cedar()
    gen_shinboku_sakura()
    gen_shinboku_ginkgo()
    gen_shinboku_hollow()
    gen_taikobashi_red()
    gen_shrine_steps_st()
    gen_tamagaki_fence()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
