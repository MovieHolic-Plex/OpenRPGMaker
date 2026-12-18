#!/usr/bin/env python3
"""OGv2 Pack C Batch 2 — 4 Natural Biome 3/4 Elevation Cliffs & Stairs.

1-Pass Carbon Medium (`gemini-4-carbon`, `medium`) pixel-art generator for:
  1. `grass-cliff`    — Natural meadow rock cliff & carved stone-and-earth steps
  2. `badlands-mesa`  — Arid red-ochre canyon mesa cliff & dusty carved red-rock steps
  3. `snow-cliff`     — Snowy alpine cliff, crystalline glacial ice wall & snow-dusted stone steps
  4. `volcanic-cliff` — Volcanic dark hexagonal basalt escarpment, faint bottom magma fissures & obsidian steps

Outputs (64 PNGs total, all 16x16 opaque RGBA, 100% locked to `fable-city.json`, ZERO #000000):
  `tiledata/modern-city/global2000/terrain_packs/pack_c_cliffs/<slug>/<name>.png`
for the 16 canonical cliff tiles:
  `rim_nw, rim_n, rim_ne, rim_w, rim_e, rim_sw, rim_s, rim_se,
   face_top_l, face_top_m, face_top_r, face_bot_l, face_bot_m, face_bot_r,
   stair_top, stair_bot`

Also renders 3x assembled 7x5 3/4 plateau VQA preview sheets into:
  `/home/main/.t3/userdata/providers/antigravity/1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/terrain_packs_vqa/carbon_pack_bcd/pack_c/<slug>_assembled_3x.png`
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_ROOT = ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_c_cliffs"
VQA_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_bcd/pack_c"
)

TILE_NAMES: tuple[str, ...] = (
    "rim_nw", "rim_n", "rim_ne", "rim_w", "rim_e", "rim_sw", "rim_s", "rim_se",
    "face_top_l", "face_top_m", "face_top_r",
    "face_bot_l", "face_bot_m", "face_bot_r",
    "stair_top", "stair_bot",
)

SLUGS: tuple[str, ...] = (
    "grass-cliff",
    "badlands-mesa",
    "snow-cliff",
    "volcanic-cliff",
)

RGBA = tuple[int, int, int, int]


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for name, cols in raw.items():
        out[name] = [
            (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols
        ]
    return out


R = _load_ramps()


def rc(name: str, idx: int) -> RGBA:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


class Grid:
    """Strict 100% opaque palette-locked pixel buffer."""

    def __init__(self, w: int, h: int, fill: RGBA) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[fill for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        return self.px[max(0, min(self.h - 1, y))][max(0, min(self.w - 1, x))]

    def crop16(self, tx: int, ty: int) -> Grid:
        sub = Grid(16, 16, self.get(0, 0))
        for y in range(16):
            for x in range(16):
                sub.px[y][x] = self.px[ty * 16 + y][tx * 16 + x]
        return sub

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        return im


# ============================================================================
# Calm Walkable Top-Surface & Ground Generators (16x16 Seamless Periodic)
# ============================================================================

def paint_calm_lawn(g: Grid) -> None:
    """Calm verdant meadow lawn (`lawn` ramp ONLY — zero stray dirt dots!)."""
    base = rc("lawn", 3)
    dark = rc("lawn", 2)
    lite = rc("lawn", 4)
    for y in range(g.h):
        for x in range(g.w):
            g.set(x, y, base)
    # Woven 2-3px Beodeul-style turf blade clusters, periodic mod 16
    dark_clusters = (
        (2, 2, 2), (10, 4, 2), (6, 8, 2), (13, 10, 2), (3, 13, 2),
    )
    lite_clusters = (
        (3, 1, 2), (11, 3, 2), (7, 7, 2), (1, 11, 2), (9, 14, 2),
    )
    for ty in range(0, g.h, 16):
        for tx in range(0, g.w, 16):
            for cx, cy, cw in dark_clusters:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, dark)
            for cx, cy, cw in lite_clusters:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, lite)


def paint_calm_mesa_top(g: Grid) -> None:
    """Calm dusty ochre sandstone plateau top."""
    base = rc("earth", 3)
    dark = rc("earth", 2)
    lite = rc("earth", 4)
    for y in range(g.h):
        for x in range(g.w):
            g.set(x, y, base)
    ripples_d = ((1, 3, 3), (9, 6, 3), (4, 11, 3), (12, 14, 2))
    ripples_l = ((2, 2, 3), (10, 5, 2), (5, 10, 3), (13, 13, 2))
    for ty in range(0, g.h, 16):
        for tx in range(0, g.w, 16):
            for cx, cy, cw in ripples_d:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, dark)
            for cx, cy, cw in ripples_l:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, lite)


def paint_calm_snow_top(g: Grid) -> None:
    """Calm crisp alpine snowdrift surface."""
    base = rc("coolwhite", 4)
    shd = rc("coolwhite", 3)
    hi = rc("coolwhite", 5)
    for y in range(g.h):
        for x in range(g.w):
            g.set(x, y, base)
    drifts_sh = ((2, 4, 3), (10, 7, 3), (5, 12, 3), (13, 14, 2))
    drifts_hi = ((2, 3, 3), (10, 6, 3), (5, 11, 3), (13, 13, 2))
    for ty in range(0, g.h, 16):
        for tx in range(0, g.w, 16):
            for cx, cy, cw in drifts_sh:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, shd)
            for cx, cy, cw in drifts_hi:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, hi)


def paint_calm_volcanic_top(g: Grid) -> None:
    """Calm dark volcanic ash-stone top surface (zero 1px speckle noise)."""
    base = rc("tarmac", 1)
    dark = rc("kuro", 2)
    lite = rc("tarmac", 2)
    for y in range(g.h):
        for x in range(g.w):
            g.set(x, y, base)
    ash_d = ((2, 3, 3), (10, 6, 3), (5, 11, 3), (12, 14, 2))
    ash_l = ((3, 2, 2), (11, 5, 2), (6, 10, 2), (13, 13, 2))
    for ty in range(0, g.h, 16):
        for tx in range(0, g.w, 16):
            for cx, cy, cw in ash_d:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, dark)
            for cx, cy, cw in ash_l:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, lite)


# ============================================================================
# Shared 3x3 Top-Rim Sculptor (48x48 unified plateau rim -> 8 16x16 rim_* tiles)
# ============================================================================

# Periodic 16px natural edge undulation profiles (seamless at idx 0 <-> 15)
PROF_N: tuple[int, ...] = (1, 1, 0, 0, 0, 1, 1, 2, 1, 0, 0, 0, 1, 2, 1, 1)
PROF_S: tuple[int, ...] = (1, 0, 0, 1, 1, 2, 1, 0, 0, 1, 2, 1, 1, 0, 0, 1)
PROF_W: tuple[int, ...] = (1, 1, 0, 0, 1, 2, 1, 0, 0, 1, 1, 2, 1, 0, 1, 1)
PROF_E: tuple[int, ...] = (1, 0, 0, 1, 1, 2, 1, 0, 1, 2, 1, 0, 0, 1, 1, 1)


def build_rim_tiles(
    calm_painter: Callable[[Grid], None],
    *,
    outer_ground: RGBA,
    outer_ao: RGBA,
    crest_dark: RGBA,
    crest_mid: RGBA,
    lip_hi: RGBA,
    lip_bright: RGBA,
    lip_shade: RGBA,
    brink_lip: RGBA,
    brink_edge: RGBA,
) -> dict[str, Grid]:
    """Sculpt a 48x48 3x3 plateau top where N/W/E have rounded 3/4 outer cliff shoulders
    and the South edge (`y=45..47`) forms ONE SINGLE crisp sunlit cliff brink flowing
    directly into `face_top_*` (`y=0..2`) with zero double-lip stripes!
    """
    g = Grid(48, 48, outer_ground)
    calm_painter(g)

    # 1) Sculpt N, W, E outer cliff shoulders + rounded NW/NE corners across y=0..47
    for y in range(48):
        wy = PROF_W[y % 16] if y < 44 else 1
        ey = PROF_E[y % 16] if y < 44 else 1
        for x in range(48):
            nx = PROF_N[x % 16]
            dn = y - (1 + nx)
            dw = x - (1 + wy)
            de = (45 - ey) - x

            c_nw = (dn + dw) - 3 if (x < 10 and y < 10) else 999
            c_ne = (dn + de) - 3 if (x > 37 and y < 10) else 999

            d_nwe = min(dn, dw, de, c_nw, c_ne)

            if d_nwe < -1:
                g.set(x, y, outer_ground)
            elif d_nwe == -1:
                g.set(x, y, outer_ao)
            elif d_nwe == 0:
                if de <= min(dn, dw):
                    g.set(x, y, crest_dark)
                else:
                    g.set(x, y, crest_dark if (x + y) % 3 != 1 else crest_mid)
            elif d_nwe == 1:
                if de <= min(dn, dw):
                    g.set(x, y, lip_shade)
                elif dn <= dw:
                    g.set(x, y, lip_bright if (x % 5 in (1, 2, 3)) else lip_hi)
                else:
                    g.set(x, y, lip_bright if (y % 5 in (1, 2, 3)) else lip_hi)
            elif d_nwe == 2:
                if de <= min(dn, dw):
                    if (y % 4) in (0, 1):
                        g.set(x, y, crest_mid)
                elif dn <= dw:
                    if (x % 3) != 0:
                        g.set(x, y, lip_hi)
                else:
                    if (y % 3) != 0:
                        g.set(x, y, lip_hi)

    # 2) Sculpt the SINGLE South Cliff Brink at y=44..47 (`rim_sw`, `rim_s`, `rim_se` y=12..15)
    #    This sits directly on top of `face_top_*` y=0 without any intermediate ditch!
    for x in range(2, 46):
        sx = PROF_S[x % 16]  # 0..2 organic brink undulation
        brink_y = 45 + (1 if sx == 0 else 0)  # 45 or 46
        # Sunlit brink crest (2px soft highlight band just before the drop)
        g.set(x, brink_y - 1, lip_hi if sx < 2 else lip_bright)
        g.set(x, brink_y, lip_bright if (x % 4 in (1, 2)) else brink_lip)
        for by in range(brink_y + 1, 48):
            g.set(x, by, brink_lip if by == 46 else brink_edge)

    # Smooth SW corner turn (x=0..4, y=43..47) -> flows straight down into face_top_l (x=1..2)
    for y in range(44, 48):
        g.set(0, y, outer_ground)
        g.set(1, y, outer_ao if y < 46 else crest_dark)
    g.set(2, 44, crest_dark)
    g.set(2, 45, crest_dark)
    g.set(2, 46, lip_bright)
    g.set(2, 47, brink_edge)
    g.set(3, 45, lip_bright)
    g.set(3, 46, brink_lip)
    g.set(3, 47, brink_edge)

    # Smooth SE corner turn (x=43..47, y=43..47) -> flows straight down into face_top_r (x=45..46)
    for y in range(44, 48):
        g.set(47, y, outer_ground)
        g.set(46, y, outer_ao if y < 46 else crest_dark)
    g.set(45, 44, crest_dark)
    g.set(45, 45, crest_dark)
    g.set(45, 46, lip_shade)
    g.set(45, 47, crest_dark)
    g.set(44, 45, lip_shade)
    g.set(44, 46, brink_edge)
    g.set(44, 47, crest_dark)

    return {
        "rim_nw": g.crop16(0, 0),
        "rim_n": g.crop16(1, 0),
        "rim_ne": g.crop16(2, 0),
        "rim_w": g.crop16(0, 1),
        "rim_e": g.crop16(2, 1),
        "rim_sw": g.crop16(0, 2),
        "rim_s": g.crop16(1, 2),
        "rim_se": g.crop16(2, 2),
    }


# ============================================================================
# 1. GRASS-CLIFF — Natural Meadow Rock Cliff & Carved Stone-and-Earth Steps
# ============================================================================

def build_grass_cliff() -> dict[str, Grid]:
    # 100% pure `lawn` ramp on top-rim — ZERO stray dirt or olive dots!
    tiles = build_rim_tiles(
        paint_calm_lawn,
        outer_ground=rc("lawn", 3),
        outer_ao=rc("lawn", 1),
        crest_dark=rc("lawn", 0),
        crest_mid=rc("lawn", 2),
        lip_hi=rc("lawn", 4),
        lip_bright=rc("lawn", 5),
        lip_shade=rc("lawn", 2),
        brink_lip=rc("lawn", 4),
        brink_edge=rc("lawn", 3),
    )

    wall = Grid(48, 32, rc("earth", 2))

    c_deep = rc("soil", 0)      # #2a1a24 deepest fissure / under-turf shadow
    c_dark = rc("soil", 1)      # #44282a dark rock crevice
    c_shd = rc("earth", 0)      # #604034 shaded lower/right rock facet
    c_mid_d = rc("earth", 1)    # #7e5c44 warm lower-mid rock plane
    c_mid = rc("earth", 2)      # #8d6b4f core warm brown-ochre rock
    c_lit = rc("earth", 3)      # #9c7a5a lit rock plane
    c_hi = rc("cedar", 4)       # #b88e5c sunlit rock shelf
    c_bright = rc("cedar", 5)   # #d2ac78 crisp top-left crag apex highlight
    c_moss_d = rc("moss", 1)    # #3a4526 damp rock-crevice moss shadow
    c_moss_l = rc("moss", 2)    # #566432 sunlit crevice moss cushion

    # Sculpted planar polygonal crags (Chrono Trigger / Mana faceted cliff geometry, zero 1px dots!)
    ledge_y_a = (9, 8, 8, 9, 10, 11, 10, 9, 8, 7, 8, 9, 10, 11, 10, 9)
    ledge_y_b = (19, 18, 19, 20, 21, 21, 20, 19, 18, 17, 18, 19, 20, 21, 20, 19)

    for y in range(32):
        fx1 = (3 + (y * 5) // 9) % 16
        fx2 = (10 + (y * 3) // 8) % 16
        for x in range(48):
            xm = x % 16
            lya = ledge_y_a[xm]
            lyb = ledge_y_b[xm]
            d1 = (xm - fx1) % 16
            d2 = (xm - fx2) % 16

            if d1 == 0 or (d2 == 0 and y >= 6):
                col = c_deep if (y in (lya, lyb, lya - 1, lyb - 1)) else c_dark
            elif y == lya or y == lyb:
                # Overhanging crag undercut crevice
                col = c_deep if d1 > 8 else c_dark
            elif y == lya + 1 or y == lyb + 1:
                # Crisp sunlit top shelf of lower protruding boulder!
                col = c_bright if (d1 in (1, 2, 3) or d2 in (1, 2)) else c_hi
            elif y == lya + 2 or y == lyb + 2:
                col = c_hi if d1 in (1, 2) else c_lit
            elif y == lya - 1 or y == lyb - 1:
                # Shaded underside of upper rock mass
                col = c_shd if d1 > 3 else c_mid_d
            else:
                # Clean solid planar rock facets (top-left lit -> mid -> right shaded)
                if d1 in (1, 2):
                    col = c_hi if y < 22 else c_lit
                elif d1 in (3, 4):
                    col = c_lit if y < 20 else c_mid
                elif d2 in (1, 2):
                    col = c_lit if y < 23 else c_mid
                elif d2 in (13, 14, 15) or d1 in (14, 15):
                    col = c_shd if y > 10 else c_mid_d
                else:
                    col = c_mid if y < 23 else c_mid_d

            # Secondary diagonal strata fracture + small mossy ledge pocket
            if (xm + y) % 16 == 6 and 7 <= y <= 25:
                col = c_dark if y > 15 else c_shd
            elif y == lya + 1 and xm in (5, 6):
                col = c_moss_l if xm == 5 else c_moss_d

            if y == 28:
                col = c_mid_d if d1 in (1, 2, 3) else c_shd
            elif y == 29:
                col = c_dark if xm % 4 != 2 else c_shd

            wall.set(x, y, col)

    # Organic overhanging grass-tuft fringe at top of face_top_* (y=0..4), continuing directly from rim_s!
    tuft_len: tuple[int, ...] = (3, 4, 4, 2, 2, 3, 5, 4, 2, 2, 4, 4, 3, 2, 2, 3)
    for x in range(1, 47):
        tl = 2 if x in (1, 2, 45, 46) else tuft_len[x % 16]
        for y in range(tl):
            if y == 0:
                c = rc("lawn", 4) if (x % 4 in (1, 2)) else rc("lawn", 3)
            elif y == tl - 1:
                c = rc("lawn", 1)
            else:
                c = rc("lawn", 2) if (y >= 2 or x % 3 == 0) else rc("lawn", 4)
            wall.set(x, y, c)
        # Cast shadow directly beneath overhanging turf blades
        wall.set(x, tl, c_deep)
        wall.set(x, tl + 1, c_dark if (x % 3 != 1) else c_shd)

    # Sculpted 3D left rock buttress boulders (`face_top_l` / `face_bot_l`, x=0..6) — NO straight vertical bar!
    left_edge = (
        1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1,
        1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 1,
    )
    left_boulder_w = (
        2, 2, 2, 3, 4, 5, 5, 4, 3, 3, 4, 5, 6, 5, 4, 3,
        4, 5, 6, 5, 4, 3, 4, 5, 6, 5, 4, 4, 3, 3, 2, 2,
    )
    for y in range(32):
        le = left_edge[y]
        bw = left_boulder_w[y]
        for gx in range(le):
            wall.set(gx, y, rc("lawn", 3) if (y + gx) % 4 != 0 else rc("lawn", 2))
        if y < 3:
            wall.set(le, y, rc("lawn", 0))
            wall.set(le + 1, y, rc("lawn", 4))
        else:
            wall.set(le, y, c_dark if y < 26 else c_deep)
            # Top-lit boulder shelves at y in (4, 11, 17, 23)
            is_shelf = y in (4, 11, 17, 23)
            is_crev = y in (10, 16, 22)
            for dx in range(1, bw):
                if is_crev:
                    c = c_dark if dx > 1 else c_deep
                elif is_shelf:
                    c = c_bright if dx <= 2 else c_hi
                elif dx == 1:
                    c = c_bright if y < 20 else c_hi
                elif dx == 2:
                    c = c_hi if y < 22 else c_lit
                elif dx == bw - 1:
                    c = c_shd
                else:
                    c = c_lit if y < 24 else c_mid
                wall.set(le + dx, y, c)

    # Sculpted 3D right rock buttress boulders + meadow cast shadow (`face_top_r` / `face_bot_r`, x=41..47)
    right_edge = (
        46, 46, 46, 46, 46, 47, 47, 46, 45, 45, 46, 47, 47, 46, 45, 45,
        46, 47, 47, 46, 45, 45, 46, 47, 46, 46, 45, 45, 45, 45, 45, 45,
    )
    right_boulder_w = (
        2, 2, 2, 3, 4, 4, 5, 4, 3, 4, 5, 5, 4, 4, 3, 4,
        5, 5, 4, 4, 3, 4, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2,
    )
    for y in range(32):
        re = right_edge[y]
        bw = right_boulder_w[y]
        for gx in range(re + 1, 48):
            wall.set(gx, y, rc("lawn", 1) if y >= 8 else rc("lawn", 3))
        if y < 3:
            wall.set(re, y, rc("lawn", 0))
            wall.set(re - 1, y, rc("lawn", 2))
        else:
            wall.set(re, y, c_deep)
            is_crev = y in (9, 16, 22)
            for dx in range(1, bw):
                if is_crev:
                    c = c_deep if dx <= 2 else c_dark
                elif dx == 1:
                    c = c_dark
                elif dx == 2:
                    c = c_shd
                else:
                    c = c_mid_d if y > 12 else c_mid
                wall.set(re - dx, y, c)

    # Grounded earth shadow & small meadow grass blades lapping cliff foot (y=30..31)
    base_tuft = (0, 1, 1, 0, 1, 2, 1, 0, 0, 1, 2, 1, 0, 1, 1, 0)
    for x in range(2, 45):
        bt = base_tuft[x % 16]
        if bt == 2:
            wall.set(x, 29, c_deep)
            wall.set(x, 30, rc("lawn", 1))
            wall.set(x, 31, rc("lawn", 2))
        elif bt == 1:
            wall.set(x, 30, c_deep)
            wall.set(x, 31, rc("lawn", 2))
        else:
            wall.set(x, 30, c_deep)
            wall.set(x, 31, rc("lawn", 1))

    tiles["face_top_l"] = wall.crop16(0, 0)
    tiles["face_top_m"] = wall.crop16(1, 0)
    tiles["face_top_r"] = wall.crop16(2, 0)
    tiles["face_bot_l"] = wall.crop16(0, 1)
    tiles["face_bot_m"] = wall.crop16(1, 1)
    tiles["face_bot_r"] = wall.crop16(2, 1)

    # 16x32 Rustic Carved Stone-and-Earth Steps (100% stone treads — NEVER green treads!)
    st = Grid(16, 32, rc("stone", 3))
    for y in range(32):
        for x in (0, 1, 2, 13, 14, 15):
            st.set(x, y, wall.get(16 + x, y))

    s_nose_hi = rc("concrete", 5)  # #cdc8ba crisp sunlit stone nose
    s_tread_l = rc("stone", 5)     # #c4b8ac lit stone slab tread
    s_tread_m = rc("stone", 4)     # #aa9a94 worn grey-warm stone tread
    s_tread_s = rc("stone", 3)     # #928484 shaded left stone tread
    s_riser_m = rc("flagstone", 2) # #605f52 stone vertical riser
    s_riser_d = rc("stone", 1)     # #4a3a52 deep under-nose riser shadow
    s_joint = rc("stone", 2)       # #6d6363 carved block mortar seam

    step_spans = ((0, 4), (5, 9), (10, 14), (15, 19), (20, 25), (26, 30))
    joint_xs = (7, 10, 6, 9, 7, 10)
    for idx, (y0, y1) in enumerate(step_spans):
        jx = joint_xs[idx]
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(3, 13):
                if dy == 0 and idx == 0:
                    col = s_riser_m if x > 4 else s_riser_d
                elif dy == 0:
                    col = s_tread_m if x in (3, 4) else s_nose_hi
                elif dy in (1, 2) or (y1 - y0 == 5 and dy == 3):
                    if x == 3:
                        col = s_riser_m
                    elif x == 4:
                        col = s_tread_s
                    elif x == jx:
                        col = s_joint
                    elif x in (5, 6, 7) and dy == 1:
                        col = s_tread_l
                    else:
                        col = s_tread_m if (x + idx) % 4 != 0 else s_tread_l
                elif y == y1:
                    col = s_riser_d
                else:
                    col = s_riser_d if (x <= 4 or x == jx) else s_riser_m
                st.set(x, y, col)

        # Sculpted brown-rock curb stones along inner stair cheeks (x=2, x=13)
        for y in range(y0, y1 + 1):
            if y >= 3:
                st.set(2, y, c_hi if (y - y0) <= 1 else c_shd)
                st.set(13, y, c_lit if (y - y0) <= 2 else c_dark)

    for x in range(3, 13):
        st.set(x, 31, c_deep if x in (3, 12) else s_riser_d)

    tiles["stair_top"] = st.crop16(0, 0)
    tiles["stair_bot"] = st.crop16(0, 1)
    return tiles


# ============================================================================
# 2. BADLANDS-MESA — Arid Red-Ochre Canyon Mesa Cliff & Carved Red-Rock Steps
# ============================================================================

def build_badlands_mesa() -> dict[str, Grid]:
    tiles = build_rim_tiles(
        paint_calm_mesa_top,
        outer_ground=rc("earth", 3),
        outer_ao=rc("earth", 1),
        crest_dark=rc("aka", 1),
        crest_mid=rc("aka", 3),
        lip_hi=rc("cha", 6),
        lip_bright=rc("straw", 4),
        lip_shade=rc("aka", 4),
        brink_lip=rc("cha", 6),
        brink_edge=rc("aka", 5),
    )

    wall = Grid(48, 32, rc("aka", 4))

    m_abyss = rc("aka", 0)      # #2b1430 deepest canyon fissure shadow
    m_dark = rc("aka", 1)       # #4a1c34 deep plum-rust crevice
    m_rust_d = rc("aka", 2)     # #6e2a36 shaded rust canyon band
    m_rust = rc("aka", 3)       # #8e3c38 rich terracotta shadow-mid
    m_terra = rc("aka", 4)      # #ac5640 core terracotta rock
    m_ochre = rc("aka", 5)      # #c87850 warm lit canyon sandstone
    m_sand_hi = rc("aka", 6)    # #e0a070 sunlit canyon ledge highlight
    m_cap_hi = rc("cha", 7)     # #e8c890 bright sun-bleached caprock edge
    m_amber = rc("rooftile", 4) # #c67832 warm iron-ochre mineral stratum
    m_brick = rc("brick", 4)    # #a8503e oxidized red-bed stratum

    # Stepped canyon caprock brow + undulating sedimentary strata across sculpted angular pillars!
    cap_brow_h = (2, 3, 3, 2, 2, 3, 4, 2, 1, 2, 3, 4, 3, 2, 2, 2)
    stratum_shift = (0, 1, 2, 2, 1, 0, -1, -2, -1, 0, 1, 2, 3, 2, 1, 0)
    shelf_y1 = (9, 8, 8, 9, 10, 10, 11, 10, 9, 8, 8, 9, 10, 11, 10, 9)
    shelf_y2 = (19, 18, 18, 19, 20, 21, 21, 20, 19, 18, 18, 19, 20, 21, 20, 19)

    for y in range(32):
        gully1 = (0 + (y // 9)) % 16
        gully2 = (7 - (y // 11)) % 16
        for x in range(48):
            xm = x % 16
            cb = cap_brow_h[xm]
            sy1 = shelf_y1[xm]
            sy2 = shelf_y2[xm]
            st_y = y + stratum_shift[xm]
            d1 = (xm - gully1) % 16
            d2 = (xm - gully2) % 16

            if y < cb:
                # Stepped craggy sandstone caprock overhang continuing from rim_s (NO straight ruler bar!)
                if d1 == 0:
                    col = m_rust
                elif y == 0:
                    col = m_cap_hi if (d1 in (1, 2, 3) or d2 in (1, 2)) else m_sand_hi
                else:
                    col = m_sand_hi if (d1 in (1, 2)) else m_ochre
            elif y == cb:
                # Craggy stepped undercut shadow beneath each pillar's caprock brow
                col = m_abyss if (d1 == 0 or d2 == 0) else m_dark
            elif d1 == 0 or (d2 == 0 and y >= 5):
                col = m_abyss if (y > 14 and y % 4 == 0) else m_dark
            elif y == sy1 or y == sy2:
                col = m_dark if (d1 > 4 and d2 > 4) else m_rust_d
            elif y == sy1 + 1 or y == sy2 + 1:
                col = m_cap_hi if (d1 in (1, 2) or d2 in (1, 2)) else m_sand_hi
            else:
                is_left_lit = d1 in (1, 2) or d2 in (1, 2)
                is_right_shd = d1 in (14, 15) or d2 in (14, 15)

                if st_y < 8:
                    col = m_sand_hi if is_left_lit else (m_rust if is_right_shd else m_ochre)
                elif st_y < 13:
                    col = m_ochre if is_left_lit else (m_rust_d if is_right_shd else m_terra)
                elif st_y < 17:
                    col = m_sand_hi if is_left_lit else (m_rust if is_right_shd else m_amber)
                elif st_y < 23:
                    col = m_ochre if is_left_lit else (m_rust_d if is_right_shd else m_brick)
                else:
                    col = m_terra if is_left_lit else (m_dark if is_right_shd else m_rust)

            if (xm + y) % 16 == 11 and 6 <= y <= 26:
                col = m_rust_d if y < 18 else m_dark

            wall.set(x, y, col)

    # Sculpted 3D left canyon pillar buttress (`face_*_l`, x=0..5)
    left_edge = (
        1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 0,
        0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 1, 1, 1, 1, 1,
    )
    left_w = (
        2, 3, 3, 4, 5, 5, 4, 3, 4, 5, 5, 4, 4, 3, 4, 5,
        5, 4, 3, 4, 5, 5, 4, 3, 4, 5, 4, 4, 3, 3, 2, 2,
    )
    for y in range(32):
        le = left_edge[y]
        bw = left_w[y]
        for gx in range(le):
            wall.set(gx, y, rc("earth", 3) if (gx + y) % 4 != 0 else rc("earth", 2))
        wall.set(le, y, m_dark if y < 24 else m_abyss)
        is_shelf = y in (1, 9, 18, 25)
        is_crev = y in (8, 17, 24)
        for dx in range(1, bw):
            if is_crev:
                c = m_dark
            elif is_shelf:
                c = m_cap_hi if dx <= 2 else m_sand_hi
            elif dx == 1:
                c = m_sand_hi if y < 22 else m_ochre
            elif dx == bw - 1:
                c = m_rust
            else:
                c = m_ochre if (y // 4) % 2 == 0 else m_terra
            wall.set(le + dx, y, c)

    # Sculpted 3D right canyon pillar buttress + dusty AO shadow (`face_*_r`, x=42..47)
    right_edge = (
        46, 46, 46, 46, 47, 47, 46, 45, 45, 46, 47, 47, 46, 45, 45, 46,
        47, 47, 46, 45, 45, 46, 47, 46, 45, 45, 46, 45, 45, 45, 45, 45,
    )
    right_w = (
        2, 3, 3, 4, 4, 5, 4, 3, 4, 5, 5, 4, 4, 3, 4, 5,
        5, 4, 4, 3, 4, 5, 4, 4, 3, 4, 4, 3, 3, 2, 2, 2,
    )
    for y in range(32):
        re = right_edge[y]
        bw = right_w[y]
        for gx in range(re + 1, 48):
            wall.set(gx, y, rc("earth", 1) if y >= 8 else rc("earth", 3))
        wall.set(re, y, m_abyss)
        is_crev = y in (8, 17, 24)
        for dx in range(1, bw):
            if is_crev:
                c = m_abyss if dx == 1 else m_dark
            elif dx == 1:
                c = m_dark
            elif dx == 2:
                c = m_rust_d
            else:
                c = m_rust
            wall.set(re - dx, y, c)

    # Dusty scree boulders & grounded canyon base shadow (y=29..31)
    scree_h = (1, 2, 2, 1, 0, 1, 2, 2, 1, 0, 1, 2, 2, 1, 0, 1)
    for x in range(2, 45):
        sh = scree_h[x % 16]
        if sh == 2:
            wall.set(x, 29, m_dark)
            wall.set(x, 30, rc("earth", 4))
            wall.set(x, 31, rc("earth", 2))
        elif sh == 1:
            wall.set(x, 30, m_dark)
            wall.set(x, 31, rc("earth", 2))
        else:
            wall.set(x, 30, m_abyss)
            wall.set(x, 31, rc("earth", 1))

    tiles["face_top_l"] = wall.crop16(0, 0)
    tiles["face_top_m"] = wall.crop16(1, 0)
    tiles["face_top_r"] = wall.crop16(2, 0)
    tiles["face_bot_l"] = wall.crop16(0, 1)
    tiles["face_bot_m"] = wall.crop16(1, 1)
    tiles["face_bot_r"] = wall.crop16(2, 1)

    # 16x32 Dusty Carved Red-Rock Canyon Steps
    st = Grid(16, 32, m_terra)
    for y in range(32):
        for x in (0, 1, 2, 13, 14, 15):
            st.set(x, y, wall.get(16 + x, y))

    r_nose = m_cap_hi           # #e8c890 sun-bleached sandstone nose
    r_tread_hi = m_sand_hi      # #e0a070 lit red-sandstone tread
    r_tread = rc("cha", 5)      # #b47a4c dusty ochre-sandstone tread
    r_tread_sh = rc("earth", 2) # #8d6b4f cheek-shaded dusty tread
    r_riser = m_rust            # #8e3c38 carved terracotta riser
    r_riser_d = m_dark          # #4a1c34 deep canyon under-step shadow
    r_joint = m_rust_d          # #6e2a36 carved rock seam

    step_spans = ((0, 4), (5, 9), (10, 14), (15, 19), (20, 25), (26, 30))
    joint_xs = (8, 5, 9, 6, 8, 5)
    for idx, (y0, y1) in enumerate(step_spans):
        jx = joint_xs[idx]
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(3, 13):
                if dy == 0 and idx == 0:
                    col = r_riser if x > 4 else r_riser_d
                elif dy == 0:
                    col = r_tread if x in (3, 4) else r_nose
                elif dy in (1, 2) or (y1 - y0 == 5 and dy == 3):
                    if x == 3:
                        col = r_riser
                    elif x == 4:
                        col = r_tread_sh
                    elif x == jx:
                        col = r_joint
                    elif x in (5, 6, 7) and dy == 1:
                        col = r_tread_hi
                    else:
                        col = r_tread if (x + idx) % 4 != 0 else rc("earth", 4)
                elif y == y1:
                    col = r_riser_d
                else:
                    col = r_riser_d if (x <= 4 or x == jx) else r_riser
                st.set(x, y, col)

        for y in range(y0, y1 + 1):
            st.set(2, y, m_sand_hi if (y - y0) <= 1 else m_rust_d)
            st.set(13, y, m_ochre if (y - y0) <= 2 else m_dark)

    for x in range(3, 13):
        st.set(x, 31, m_abyss if x in (3, 12) else rc("earth", 1))

    tiles["stair_top"] = st.crop16(0, 0)
    tiles["stair_bot"] = st.crop16(0, 1)
    return tiles


# ============================================================================
# 3. SNOW-CLIFF — Snowy Alpine Cliff & Crystalline Blue-White Glacial Ice Wall
# ============================================================================

def build_snow_cliff() -> dict[str, Grid]:
    tiles = build_rim_tiles(
        paint_calm_snow_top,
        outer_ground=rc("coolwhite", 4),
        outer_ao=rc("tile", 4),
        crest_dark=rc("tile", 2),
        crest_mid=rc("coolwhite", 2),
        lip_hi=rc("coolwhite", 5),
        lip_bright=rc("white", 6),
        lip_shade=rc("coolwhite", 3),
        brink_lip=rc("white", 6),
        brink_edge=rc("coolwhite", 5),
    )

    wall = Grid(48, 32, rc("glass", 4))

    i_abyss = rc("glass", 1)     # #162a4a deepest glacial crevasse
    i_deep = rc("glass", 2)      # #224868 deep blue ice shadow
    i_shd = rc("glass", 3)       # #346a86 shaded glacial facet
    i_mid = rc("glass", 4)       # #5490a8 core translucent glacier blue
    i_lit = rc("glass", 5)       # #86b8c8 lit crystalline ice plane
    i_spec = rc("glass", 6)      # #c4e0e4 razor-sharp ice crystal ridge highlight
    s_pure = rc("white", 6)      # #fcfaf4 sunlit snow crown
    s_hi = rc("coolwhite", 5)    # #eef2f2 fresh snow highlight
    s_mid = rc("coolwhite", 4)   # #dde2e8 calm snow body
    s_shd = rc("coolwhite", 2)   # #a4acbe cool snow cornice underside
    g_slate = rc("tile", 2)      # #2c3858 frosted alpine granite shadow
    g_rock = rc("tile", 3)       # #3e5070 frosted alpine granite mid
    g_frost = rc("tile", 4)      # #546a88 frosted blue-grey granite plane

    # Clean smooth crystalline glacial ice facets + frosted granite crags (ZERO 1px polka-dot noise!)
    ice_shelf_y = (15, 14, 13, 14, 15, 16, 15, 14, 13, 13, 14, 15, 16, 17, 16, 15)

    for y in range(32):
        ridge_a = (2 + (y * 3) // 6) % 16
        crev_a = (7 + (y // 4)) % 16
        ridge_b = (11 - (y // 5)) % 16
        crev_b = (15 - (y // 6)) % 16
        for x in range(48):
            xm = x % 16
            isy = ice_shelf_y[xm]

            da = (xm - ridge_a) % 16
            dc1 = (xm - crev_a) % 16
            db = (xm - ridge_b) % 16
            dc2 = (xm - crev_b) % 16

            if (dc1 == 0 and y >= 5) or (dc2 == 0 and y >= 6):
                col = i_abyss if y > 17 else i_deep
            elif y == isy and xm in (1, 2, 3, 4, 9, 10, 11):
                # Crisp snow-dusted alpine granite shelf mid-wall!
                col = s_pure if xm in (1, 2, 9) else s_hi
            elif y == isy + 1 and xm in (1, 2, 3, 4, 9, 10, 11):
                col = s_shd if xm in (1, 2, 9, 10) else g_frost
            elif y == isy + 2 and xm in (1, 2, 3, 4, 9, 10, 11):
                col = g_slate if xm in (3, 4, 11) else i_deep
            elif da == 0 or db == 0:
                col = i_spec if y < 25 else i_lit
            elif da in (1, 2):
                col = i_lit if y < 23 else i_mid
            elif db in (1, 2):
                col = i_lit if y < 19 else i_mid
            elif dc1 in (14, 15):
                # Exposed frosted alpine granite rock facet beside main crevasse
                col = g_rock if dc1 == 14 else g_slate
            elif dc2 in (14, 15):
                col = i_shd if dc2 == 14 else i_deep
            else:
                col = i_mid if y < 22 else g_frost

            if y == 28 and col in (i_spec, i_lit):
                col = i_mid
            elif y == 29:
                col = i_deep if (dc1 < 3 or dc2 < 3) else i_shd

            wall.set(x, y, col)

    # Plump overhanging snowdrift cornice + jagged crystalline icicles across y=0..6 (continuing from rim_s!)
    cornice_h = (3, 4, 4, 3, 2, 3, 4, 4, 3, 2, 3, 4, 3, 2, 2, 3)
    icicle_extra = (0, 0, 2, 0, 0, 0, 2, 1, 0, 0, 1, 2, 0, 0, 1, 0)
    for x in range(1, 47):
        ch = 2 if x in (1, 2, 45, 46) else cornice_h[x % 16]
        ic = icicle_extra[x % 16] if (3 < x < 44) else 0
        for y in range(ch):
            if y == 0:
                c = s_pure if (x % 4 != 0) else s_hi
            elif y == ch - 1:
                c = s_shd
            else:
                c = s_hi if y == 1 else s_mid
            wall.set(x, y, c)
        if ic > 0:
            for iy in range(ch, ch + ic):
                wall.set(x, iy, i_spec if iy == ch else i_lit)
            wall.set(x, ch + ic, i_deep)
        else:
            wall.set(x, ch, i_deep)
            wall.set(x, ch + 1, i_shd)

    # Sculpted 3D left frosted granite & glacial prism buttress (`face_*_l`, x=0..5)
    left_edge = (
        1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0,
        1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1,
    )
    left_w = (
        2, 3, 3, 4, 5, 4, 3, 4, 5, 5, 4, 3, 4, 5, 5, 4,
        3, 4, 5, 5, 4, 3, 4, 5, 5, 4, 4, 3, 3, 3, 2, 2,
    )
    for y in range(32):
        le = left_edge[y]
        bw = left_w[y]
        for gx in range(le):
            wall.set(gx, y, s_mid if (gx + y) % 4 != 0 else rc("coolwhite", 3))
        if y < 3:
            wall.set(le, y, rc("tile", 3))
            wall.set(le + 1, y, s_pure)
        else:
            wall.set(le, y, g_slate if y < 24 else i_abyss)
            is_snow_cap = y in (8, 18)
            is_crev = y in (7, 17)
            for dx in range(1, bw):
                if is_crev:
                    c = i_deep
                elif is_snow_cap:
                    c = s_pure if dx <= 2 else s_hi
                elif dx == 1:
                    c = i_spec if y < 24 else i_lit
                elif dx == 2:
                    c = i_lit if y < 24 else i_mid
                elif dx == bw - 1:
                    c = i_shd
                else:
                    c = i_mid
                wall.set(le + dx, y, c)

    # Sculpted 3D right glacial prism buttress + cool alpine snow cast shadow (`face_*_r`, x=42..47)
    right_edge = (
        46, 46, 46, 46, 47, 46, 45, 45, 46, 47, 47, 46, 45, 45, 46, 47,
        46, 45, 45, 46, 47, 46, 45, 45, 46, 46, 45, 45, 45, 45, 45, 45,
    )
    right_w = (
        2, 3, 3, 4, 4, 4, 3, 4, 5, 5, 4, 4, 3, 4, 5, 4,
        4, 3, 4, 5, 4, 4, 3, 4, 4, 4, 3, 3, 3, 2, 2, 2,
    )
    for y in range(32):
        re = right_edge[y]
        bw = right_w[y]
        for gx in range(re + 1, 48):
            wall.set(gx, y, s_shd if y >= 8 else s_mid)
        wall.set(re, y, g_slate if y < 3 else i_abyss)
        for dx in range(1, bw):
            if y < 3:
                c = s_shd if dx == 1 else s_mid
            elif dx == 1:
                c = i_deep
            elif dx == 2:
                c = g_rock if (y // 5) % 2 == 0 else i_shd
            else:
                c = i_shd
            wall.set(re - dx, y, c)

    # Drifted snow cushions & deep glacial contact shadow at base (y=29..31)
    drift_b = (1, 2, 2, 1, 0, 1, 2, 2, 1, 0, 1, 2, 1, 0, 1, 1)
    for x in range(2, 45):
        db = drift_b[x % 16]
        if db == 2:
            wall.set(x, 29, i_deep)
            wall.set(x, 30, s_hi)
            wall.set(x, 31, s_mid)
        elif db == 1:
            wall.set(x, 30, s_shd)
            wall.set(x, 31, s_mid)
        else:
            wall.set(x, 30, i_abyss)
            wall.set(x, 31, rc("coolwhite", 3))

    tiles["face_top_l"] = wall.crop16(0, 0)
    tiles["face_top_m"] = wall.crop16(1, 0)
    tiles["face_top_r"] = wall.crop16(2, 0)
    tiles["face_bot_l"] = wall.crop16(0, 1)
    tiles["face_bot_m"] = wall.crop16(1, 1)
    tiles["face_bot_r"] = wall.crop16(2, 1)

    # 16x32 Snow-Dusted Alpine Stone Steps
    st = Grid(16, 32, rc("tile", 4))
    for y in range(32):
        for x in (0, 1, 2, 13, 14, 15):
            st.set(x, y, wall.get(16 + x, y))

    a_nose = s_hi               # #eef2f2 crisp frosted stone nose
    a_snow = s_pure             # #fcfaf4 snow dust cushion on outer step corners
    a_tread_hi = rc("tile", 6)  # #b8c8d0 lit frosted alpine slate tread
    a_tread = rc("kawara", 5)   # #8a94a8 swept alpine stone tread
    a_tread_sh = rc("tile", 4)  # #7088a0 cheek-shaded frosted stone
    a_riser = rc("tile", 2)     # #2c3858 cold alpine slate riser
    a_riser_d = i_abyss         # #162a4a deep ice-blue under-step shadow
    a_joint = rc("kawara", 3)   # #51597c stone block joint

    step_spans = ((0, 4), (5, 9), (10, 14), (15, 19), (20, 25), (26, 30))
    joint_xs = (7, 9, 6, 10, 7, 9)
    for idx, (y0, y1) in enumerate(step_spans):
        jx = joint_xs[idx]
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(3, 13):
                is_snow_pocket = (x in (11, 12) and dy in (0, 1)) or (x in (3, 4) and dy == 1 and idx % 2 == 0)
                if dy == 0 and idx == 0:
                    col = s_shd if x > 5 else g_rock
                elif is_snow_pocket:
                    col = a_snow if x == 12 or dy == 0 else s_mid
                elif dy == 0:
                    col = a_tread_sh if x == 3 else a_nose
                elif dy in (1, 2) or (y1 - y0 == 5 and dy == 3):
                    if x == 3:
                        col = g_rock
                    elif x == 4:
                        col = a_tread_sh
                    elif x == jx:
                        col = a_joint
                    elif x in (5, 6) and dy == 1:
                        col = a_tread_hi
                    else:
                        col = a_tread if (x + idx) % 4 != 0 else a_tread_hi
                elif y == y1:
                    col = a_riser_d
                else:
                    col = a_riser_d if (x <= 4 or x == jx) else a_riser
                st.set(x, y, col)

        for y in range(y0, y1 + 1):
            st.set(2, y, s_hi if (y - y0) <= 1 else i_shd)
            st.set(13, y, i_spec if (y - y0) <= 2 else i_deep)

    for x in range(3, 13):
        st.set(x, 31, s_mid if x in (11, 12) else rc("coolwhite", 3))

    tiles["stair_top"] = st.crop16(0, 0)
    tiles["stair_bot"] = st.crop16(0, 1)
    return tiles


# ============================================================================
# 4. VOLCANIC-CLIFF — Dark Hexagonal Basalt Escarpment & Obsidian Steps
# ============================================================================

def build_volcanic_cliff() -> dict[str, Grid]:
    tiles = build_rim_tiles(
        paint_calm_volcanic_top,
        outer_ground=rc("tarmac", 1),
        outer_ao=rc("kuro", 0),
        crest_dark=rc("kuro", 0),
        crest_mid=rc("kuro", 2),
        lip_hi=rc("kuro", 4),
        lip_bright=rc("steel", 4),
        lip_shade=rc("kuro", 2),
        brink_lip=rc("kuro", 4),
        brink_edge=rc("kuro", 3),
    )

    wall = Grid(48, 32, rc("kuro", 2))

    v_void = rc("kuro", 0)      # #14121f deepest charcoal basalt groove (ZERO #000000!)
    v_dark = rc("asphalt", 0)   # #1c1a2c obsidian shadow
    v_deep = rc("kuro", 1)      # #201e30 dark basalt facet
    v_shd = rc("kuro", 2)       # #2f2e42 shaded basalt column side
    v_mid = rc("tarmac", 1)     # #3a3848 core volcanic basalt face
    v_lit = rc("kuro", 3)       # #414257 lit basalt facet
    v_slate = rc("kuro", 4)     # #575a6c crisp slate column edge highlight
    v_cap = rc("kuro", 5)       # #727685 sunlit 3/4 hexagonal column crown
    v_spec = rc("steel", 4)     # #848a92 sharp specular obsidian-slate bevel
    # Faint warm ember/magma tones (tucked deep in narrow bottom fissures ONLY!)
    e_crust = rc("brick", 1)    # #4a2236 warm heated fissure rim
    e_deep = rc("red", 2)       # #8e2a30 deep magma red
    e_glow = rc("orange", 3)    # #d07a2c faint warm ember fissure core

    # Organic varied-width hexagonal basalt columns mod 16:
    #   Col 0: xm in 0..4   (width 5, seam at 4, fracture steps at y=2, 16)
    #   Col 1: xm in 5..8   (width 4, seam at 8, fracture steps at y=1, 10, 23)
    #   Col 2: xm in 9..11  (width 3, seam at 11, fracture steps at y=3, 19)
    #   Col 3: xm in 12..15 (width 4, seam at 15, fracture steps at y=1, 13)
    col_map = (
        (0, 0, 5), (0, 1, 5), (0, 2, 5), (0, 3, 5), (0, 4, 5),
        (1, 0, 4), (1, 1, 4), (1, 2, 4), (1, 3, 4),
        (2, 0, 3), (2, 1, 3), (2, 2, 3),
        (3, 0, 4), (3, 1, 4), (3, 2, 4), (3, 3, 4),
    )
    col_step_ys: dict[int, tuple[int, ...]] = {
        0: (2, 16),
        1: (1, 10, 23),
        2: (3, 19),
        3: (1, 13),
    }

    for y in range(32):
        for x in range(48):
            xm = x % 16
            cid, lx, cw = col_map[xm]
            steps = col_step_ys[cid]
            top_brow = steps[0]

            if y < top_brow:
                # Recessed volcanic ash-basalt brow stepping down from rim_s
                col = v_shd if lx < cw - 1 else v_void
            elif lx == cw - 1:
                # Deep vertical hexagonal column joint groove
                col = v_void if (y % 5 != 0) else v_dark
            else:
                on_cap_top = any(y == sy for sy in steps)
                on_cap_lip = any(y == sy + 1 for sy in steps)
                under_cap = any(y == sy - 1 and sy > 4 for sy in steps)

                if under_cap:
                    col = v_void if lx >= cw - 2 else v_dark
                elif on_cap_top:
                    # 3/4 visible hexagonal top crown of fractured basalt column!
                    col = v_spec if lx == 0 else (v_cap if lx <= cw - 3 else v_slate)
                elif on_cap_lip:
                    col = v_slate if lx == 0 else (v_lit if lx <= cw - 3 else v_mid)
                else:
                    # 3-plane vertical hexagonal column shading (left sunlit, center flat, right shaded)
                    if lx == 0:
                        col = v_slate if y < 25 else v_lit
                    elif lx <= cw - 3:
                        col = v_lit if y < 21 else v_mid
                    else:
                        col = v_shd if y < 23 else v_deep

            if y == 29 and lx != cw - 1:
                col = v_deep if lx > 0 else v_shd
            elif y == 30:
                col = v_void if lx >= cw - 2 else v_dark
            elif y == 31:
                col = v_void if (xm % 3 == 0) else v_deep

            wall.set(x, y, col)

    # Faint warm ember/magma glow tucked deep inside ONE narrow bottom fissure on face_bot_m (x=24, y=25..29)
    # and ONE tiny deep ember crack near the base of face_bot_l (x=9, y=26..29) — subtle & restrained!
    wall.set(24, 24, e_crust)
    wall.set(24, 25, e_deep)
    wall.set(24, 26, e_glow)
    wall.set(23, 26, e_crust)
    wall.set(24, 27, e_glow)
    wall.set(25, 27, e_crust)
    wall.set(24, 28, e_deep)
    wall.set(24, 29, e_crust)

    wall.set(9, 26, e_crust)
    wall.set(9, 27, e_deep)
    wall.set(9, 28, e_glow)
    wall.set(9, 29, e_crust)

    # Sculpted 3D left stepped hexagonal basalt columns (`face_*_l`, x=0..5)
    left_edge = (
        1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0,
        0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1,
    )
    for y in range(32):
        le = left_edge[y]
        for gx in range(le):
            wall.set(gx, y, rc("tarmac", 1) if (gx + y) % 4 != 0 else rc("kuro", 2))
        wall.set(le, y, v_void)
        is_cap = y in (1, 5, 13, 22)
        wall.set(le + 1, y, v_spec if is_cap else (v_slate if y < 27 else v_lit))
        wall.set(le + 2, y, v_cap if is_cap else (v_lit if y < 25 else v_mid))
        wall.set(le + 3, y, v_slate if is_cap else v_shd)
        wall.set(le + 4, y, v_void if y >= 5 else v_dark)

    # Sculpted 3D right stepped hexagonal basalt columns + dark volcanic AO (`face_*_r`, x=43..47)
    right_edge = (
        46, 46, 46, 46, 47, 47, 47, 47, 46, 46, 45, 45, 45, 46, 46, 47,
        47, 47, 46, 46, 45, 45, 45, 46, 46, 45, 45, 45, 45, 45, 45, 45,
    )
    for y in range(32):
        re = right_edge[y]
        for gx in range(re + 1, 48):
            wall.set(gx, y, v_void if y >= 8 else rc("tarmac", 1))
        wall.set(re, y, v_void)
        is_cap = y in (2, 8, 15, 23)
        wall.set(re - 1, y, v_shd if is_cap else v_dark)
        wall.set(re - 2, y, v_lit if is_cap else v_deep)
        wall.set(re - 3, y, v_void)

    tiles["face_top_l"] = wall.crop16(0, 0)
    tiles["face_top_m"] = wall.crop16(1, 0)
    tiles["face_top_r"] = wall.crop16(2, 0)
    tiles["face_bot_l"] = wall.crop16(0, 1)
    tiles["face_bot_m"] = wall.crop16(1, 1)
    tiles["face_bot_r"] = wall.crop16(2, 1)

    # 16x32 Dark Carved Obsidian-Basalt Steps
    st = Grid(16, 32, v_mid)
    for y in range(32):
        for x in (0, 1, 2, 13, 14, 15):
            st.set(x, y, wall.get(16 + x, y))

    b_nose = v_spec             # #848a92 sharp chiseled obsidian-slate nose
    b_tread_hi = v_slate        # #575a6c lit basalt slab tread
    b_tread = rc("tarmac", 2)   # #434151 worn dark basalt tread
    b_tread_sh = v_shd          # #2f2e42 cheek-shaded basalt tread
    b_riser = v_deep            # #201e30 dark basalt riser
    b_riser_d = v_void          # #14121f deepest obsidian under-tread shadow
    b_joint = v_dark            # #1c1a2c chiseled slab seam

    step_spans = ((0, 4), (5, 9), (10, 14), (15, 19), (20, 25), (26, 30))
    joint_xs = (8, 6, 10, 7, 9, 6)
    for idx, (y0, y1) in enumerate(step_spans):
        jx = joint_xs[idx]
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(3, 13):
                if dy == 0 and idx == 0:
                    col = b_riser if x > 4 else b_riser_d
                elif dy == 0:
                    col = b_tread_sh if x in (3, 4) else b_nose
                elif dy in (1, 2) or (y1 - y0 == 5 and dy == 3):
                    if x == 3:
                        col = b_riser
                    elif x == 4:
                        col = b_tread_sh
                    elif x == jx:
                        col = b_joint
                    elif x in (5, 6, 7) and dy == 1:
                        col = b_tread_hi
                    else:
                        col = b_tread if (x + idx) % 4 != 0 else v_lit
                elif y == y1:
                    col = b_riser_d
                else:
                    col = b_riser_d if (x <= 4 or x == jx) else b_riser
                st.set(x, y, col)

        for y in range(y0, y1 + 1):
            st.set(2, y, v_cap if (y - y0) <= 1 else v_deep)
            st.set(13, y, v_slate if (y - y0) <= 2 else v_void)

    for x in range(3, 13):
        st.set(x, 31, v_void if x in (3, 12) else v_dark)

    tiles["stair_top"] = st.crop16(0, 0)
    tiles["stair_bot"] = st.crop16(0, 1)
    return tiles


BUILDERS: dict[str, Callable[[], dict[str, Grid]]] = {
    "grass-cliff": build_grass_cliff,
    "badlands-mesa": build_badlands_mesa,
    "snow-cliff": build_snow_cliff,
    "volcanic-cliff": build_volcanic_cliff,
}

GROUND_PAINTERS: dict[str, Callable[[Grid], None]] = {
    "grass-cliff": paint_calm_lawn,
    "badlands-mesa": paint_calm_mesa_top,
    "snow-cliff": paint_calm_snow_top,
    "volcanic-cliff": paint_calm_volcanic_top,
}


# ============================================================================
# 3x Assembled 7x5 3/4 Plateau Preview Renderer
# ============================================================================

def render_assembled_plateau_3x(slug: str, tiles: dict[str, Grid], out_path: Path) -> None:
    """Render a 3x assembled 3/4 plateau scene (9x7 map with a 7x5 elevated plateau in the middle)."""
    cols, rows = 9, 7
    bg = Grid(cols * 16, rows * 16, rc("lawn", 3))
    GROUND_PAINTERS[slug](bg)
    canvas = bg.to_image()

    top_fill_grid = Grid(16, 16, rc("lawn", 3))
    GROUND_PAINTERS[slug](top_fill_grid)
    top_fill_im = top_fill_grid.to_image()

    im_map = {k: v.to_image() for k, v in tiles.items()}

    plateau_rows: list[list[Image.Image]] = [
        [im_map["rim_nw"], im_map["rim_n"], im_map["rim_n"], im_map["rim_n"], im_map["rim_n"], im_map["rim_n"], im_map["rim_ne"]],
        [im_map["rim_w"], top_fill_im, top_fill_im, top_fill_im, top_fill_im, top_fill_im, im_map["rim_e"]],
        [im_map["rim_sw"], im_map["rim_s"], im_map["rim_s"], im_map["rim_s"], im_map["rim_s"], im_map["rim_s"], im_map["rim_se"]],
        [im_map["face_top_l"], im_map["face_top_m"], im_map["face_top_m"], im_map["stair_top"], im_map["face_top_m"], im_map["face_top_m"], im_map["face_top_r"]],
        [im_map["face_bot_l"], im_map["face_bot_m"], im_map["face_bot_m"], im_map["stair_bot"], im_map["face_bot_m"], im_map["face_bot_m"], im_map["face_bot_r"]],
    ]

    for py, prow in enumerate(plateau_rows):
        for px, tile_im in enumerate(prow):
            canvas.paste(tile_im, ((px + 1) * 16, (py + 1) * 16))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    zoomed = canvas.resize((canvas.width * 3, canvas.height * 3), Image.NEAREST)
    zoomed.save(out_path)


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    total_ok = 0
    total_cnt = 0

    for slug in SLUGS:
        tiles = BUILDERS[slug]()
        slug_dir = OUT_ROOT / slug
        slug_dir.mkdir(parents=True, exist_ok=True)

        slug_colors: set[tuple[int, int, int]] = set()
        tile_color_counts: list[int] = []

        for name in TILE_NAMES:
            out_png = slug_dir / f"{name}.png"
            im = tiles[name].to_image()
            im.save(out_png)

            rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
            total_cnt += 1
            if not rep.ok or rep.opaque_pixels != 256:
                raise RuntimeError(
                    f"FAIL {slug}/{name}.png: opaque={rep.opaque_pixels} "
                    f"pv={rep.palette_violations} av={rep.alpha_violations} "
                    f"black={rep.pure_black_pixels} errors={rep.errors}"
                )
            total_ok += 1
            tile_color_counts.append(rep.unique_colors)
            px_seq = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
            for r, g, b, a in px_seq:
                if a == 255:
                    slug_colors.add((r, g, b))

        vqa_out = VQA_DIR / f"{slug}_assembled_3x.png"
        render_assembled_plateau_3x(slug, tiles, vqa_out)

        print(
            f"[PASS] {slug:16s} | 16/16 tiles (256 opaque px each) | "
            f"set_unique_colors={len(slug_colors):2d} "
            f"(per-tile min={min(tile_color_counts)}..max={max(tile_color_counts)}) | "
            f"pv=0 av=0 black=0 | preview={vqa_out}"
        )

    print(f"\nALL {total_ok}/{total_cnt} PNGs PASSED (fable-city.json locked, pv=0, av=0, black=0).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
