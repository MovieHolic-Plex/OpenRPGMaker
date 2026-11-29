#!/usr/bin/env python3
"""OGv2 Wizarding World v3 — Worker WZ-F4: Indoor Floors (Shops, Greenhouse, Infirmary & Study).

Generates 4 calm, low-contrast, toroidal-seamless 64x64 (4x4 tiles, opaque=4096) indoor floor PNGs
locked strictly to `harness/object-gen-v2/palettes/fable-city.json`:
  1. wz-v3-in-floor-sweet-terrazzo.png     (64x64, opaque=4096) — Honeydukes Pastel Cream & Blush Diamond Terrazzo
  2. wz-v3-in-floor-greenhouse-loam.png    (64x64, opaque=4096) — Herbology Packed Loam & Wide Terracotta Flagstones
  3. wz-v3-in-floor-infirmary-marble.png   (64x64, opaque=4096) — Hospital Wing Staggered Honed Pale Marble Slabs
  4. wz-v3-in-floor-walnut-herringbone.png (64x64, opaque=4096) — Ollivanders / Study Aged Walnut V-Chevron Parquet
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3" / "pieces"

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
        for name, hexes in raw.items()
    }


def thash(x: int, y: int, salt: int = 0) -> int:
    """Deterministic toroidal hash periodic mod 64 in both x and y."""
    xm = x % 64
    ym = y % 64
    n = (xm * 374761393 + ym * 668265263 + salt * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _srgb_to_linear(c: int) -> float:
    u = c / 255.0
    if u <= 0.04045:
        return u / 12.92
    return ((u + 0.055) / 1.055) ** 2.4


def rgb_to_oklab_l(rgb: RGB) -> float:
    """Compute perceptual OKLab lightness L scaled to 0..100."""
    rl = _srgb_to_linear(rgb[0])
    gl = _srgb_to_linear(rgb[1])
    bl = _srgb_to_linear(rgb[2])
    l_lms = 0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl
    m_lms = 0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl
    s_lms = 0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl
    l_c = l_lms ** (1.0 / 3.0)
    m_c = m_lms ** (1.0 / 3.0)
    s_c = s_lms ** (1.0 / 3.0)
    return (0.2104542553 * l_c + 0.7936177850 * m_c - 0.0040720468 * s_c) * 100.0


class Canvas64:
    def __init__(self, fill: RGBA) -> None:
        self.w = 64
        self.h = 64
        self.img = Image.new("RGBA", (64, 64), fill)
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        self.pix[x % 64, y % 64] = c

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


# ==============================================================================
# 1. wz-v3-in-floor-sweet-terrazzo.png (64x64, opaque=4096)
#    Honeydukes Sweet Shop soft pastel cream & blush-rose diamond terrazzo floor
#    ONLY: cream[3] (#cdbd92), kinari[3] (#d6c4b4), cream[4] (#e4d6a8),
#          kinari[4] (#ecd6c6), cream[5] (#f2e8c4)
# ==============================================================================
def make_sweet_terrazzo(R: dict[str, list[RGBA]]) -> tuple[Canvas64, set[RGB], float]:
    c_grout = R["cream"][3]      # #cdbd92
    c_blush_lo = R["kinari"][3]  # #d6c4b4
    c_cream_lo = R["cream"][4]   # #e4d6a8
    c_blush_hi = R["kinari"][4]  # #ecd6c6
    c_cream_hi = R["cream"][5]   # #f2e8c4

    allowed = {c[:3] for c in (c_grout, c_blush_lo, c_cream_lo, c_blush_hi, c_cream_hi)}
    cv = Canvas64(c_cream_hi)

    # 8 diamond tile centers on the 64x64 torus forming an exact |dx| + |dy| == 16 lattice:
    # Class 0 (warm cream): cy in {10, 42}
    # Class 1 (rose-blush): cy in {26, 58}
    # Every edge of a Class 0 diamond borders a Class 1 diamond seamlessly mod 64.
    centers: list[tuple[int, int, int, int]] = [
        (10, 10, 0, 0),
        (42, 10, 0, 1),
        (10, 42, 0, 2),
        (42, 42, 0, 3),
        (26, 26, 1, 4),
        (58, 26, 1, 5),
        (26, 58, 1, 6),
        (58, 58, 1, 7),
    ]

    for y in range(64):
        for x in range(64):
            best_md = 999
            best_dx = 0
            best_dy = 0
            best_cls = 0
            best_tid = 0
            for cx, cy, cls, tid in centers:
                dx = ((x - cx + 32) % 64) - 32
                dy = ((y - cy + 32) % 64) - 32
                md = abs(dx) + abs(dy)
                if md < best_md:
                    best_md = md
                    best_dx = dx
                    best_dy = dy
                    best_cls = cls
                    best_tid = tid

            h0 = thash(x, y, 101 + best_tid * 17)
            h1 = thash(x, y, 313)

            if best_md >= 16:
                # Delicate 1px diagonal diamond grout line (|dx| + |dy| == 16)
                is_vertex = (abs(best_dx) == 16 or abs(best_dy) == 16)
                if not is_vertex and (h1 % 100) < 16:
                    col = c_cream_lo if (h1 & 1) == 0 else c_blush_lo
                else:
                    col = c_grout
            elif best_cls == 0:
                # Flat honed warm cream diamond (cream[5] w/ whisper-soft SE cream[4] edge bevel)
                se_bevel = (best_md == 15 and (best_dx + best_dy >= 0)) or (best_md == 14 and (best_dx + best_dy >= 8))
                col = c_cream_lo if se_bevel else c_cream_hi

                # Cleanly spaced 1px pastel terrazzo mineral flecks (never clumping)
                if best_md <= 13 and ((x % 3) == ((y * 2 + 1) % 3)):
                    roll = h0 % 100
                    if roll < 14:
                        col = c_blush_lo
                    elif roll < 28:
                        col = c_blush_hi
                    elif roll < 38:
                        col = c_cream_lo
                    elif roll < 42:
                        col = c_grout
            else:
                # Flat honed soft rose-blush diamond (kinari[4] w/ gentle kinari[3] SE warmth)
                se_bevel = (best_md == 15 and (best_dx + best_dy >= -2)) or (best_md == 14 and (best_dx + best_dy >= 6))
                # Half the blush diamonds lean slightly rosier (kinari[3] base w/ NW kinari[4] sheen)
                rosier_tile = best_tid in (5, 6)
                if rosier_tile:
                    col = c_blush_hi if (best_dx + best_dy <= -3 and best_md <= 14) else c_blush_lo
                else:
                    col = c_blush_lo if se_bevel else c_blush_hi

                # Cleanly spaced 1px cream/sugar terrazzo flecks
                if best_md <= 13 and (((x + 1) % 3) == ((y * 2) % 3)):
                    roll = h0 % 100
                    if roll < 16:
                        col = c_cream_hi
                    elif roll < 30:
                        col = c_cream_lo
                    elif roll < 35:
                        col = c_grout

            cv.px(x, y, col)

    return cv, allowed, 14.0


# ==============================================================================
# 2. wz-v3-in-floor-greenhouse-loam.png (64x64, opaque=4096)
#    Herbology Conservatory & Potting Shed packed loam with wide terracotta flagstones
#    ONLY: moss[2] (#566432), earth[1] (#7e5c44), cha[4] (#95593f),
#          brick[4] (#a8503e), earth[2] (#8d6b4f)
# ==============================================================================
def make_greenhouse_loam(R: dict[str, list[RGBA]]) -> tuple[Canvas64, set[RGB], float]:
    c_moss = R["moss"][2]       # #566432
    c_earth_dk = R["earth"][1]  # #7e5c44
    c_terra_wm = R["cha"][4]    # #95593f
    c_terra_rd = R["brick"][4]  # #a8503e
    c_earth_lt = R["earth"][2]  # #8d6b4f

    allowed = {c[:3] for c in (c_moss, c_earth_dk, c_terra_wm, c_terra_rd, c_earth_lt)}
    cv = Canvas64(c_earth_dk)

    # 5 irregular wide rounded 24x18 / 22x18 terracotta stepping stones scattered organically
    # off-grid on the 64x64 torus (no aligned rows or columns, generous packed-loam paths between)
    stones: list[tuple[float, float, float, float, float]] = [
        (13.0, 10.0, 12.0, 9.0, 0.7),   # 24x18
        (45.0, 16.5, 11.0, 9.0, 2.2),   # 22x18 (wraps right toward x=0)
        (23.5, 33.5, 11.0, 9.0, 3.9),   # 22x18
        (55.5, 42.0, 12.0, 9.0, 5.1),   # 24x18 (wraps across x=0/63)
        (34.5, 56.5, 12.0, 9.0, 1.5),   # 24x18 (wraps across y=0/63)
    ]

    two_pi_64 = 2.0 * math.pi / 64.0

    for y in range(64):
        for x in range(64):
            best_metric = 999.0
            best_dx = 0.0
            best_dy = 0.0
            best_ang = 0.0
            best_seed = 0.0
            best_idx = 0

            for idx, (cx, cy, rx, ry, sp) in enumerate(stones):
                dx = ((x + 0.5 - cx + 32.0) % 64.0) - 32.0
                dy = ((y + 0.5 - cy + 32.0) % 64.0) - 32.0
                ang = math.atan2(dy, dx)
                base_d = ((abs(dx) / rx) ** 2.7 + (abs(dy) / ry) ** 2.7) ** (1.0 / 2.7)
                wobble = 0.04 * math.sin(ang * 3.0 + sp) + 0.025 * math.cos(ang * 4.0 - sp * 1.4)
                metric = base_d + wobble
                if metric < best_metric:
                    best_metric = metric
                    best_dx = dx
                    best_dy = dy
                    best_ang = ang
                    best_seed = sp
                    best_idx = idx

            h = thash(x, y, 509)

            if best_metric <= 1.0:
                # Inside worn wide terracotta stepping stone
                if best_metric > 0.86:
                    # Worn bevel rim: sunlit NW edge catches warm brick[4], SE wears to cha[4]
                    if (best_dx + best_dy < -3.0) and (h % 100 < 62):
                        col = c_terra_rd
                    elif best_metric > 0.95 and (h % 100 < 15):
                        col = c_earth_dk
                    else:
                        col = c_terra_wm
                else:
                    wear_wave = (
                        math.sin((best_dx * 0.32) + best_seed)
                        + math.cos((best_dy * 0.40) - best_seed * 0.8)
                    )
                    fissure = (
                        best_idx in (0, 3)
                        and abs((best_dx * 0.42 + best_dy * 0.86) - (1.0 if best_idx == 0 else -1.4)) < 0.35
                        and abs(best_dx) < 6.0
                    )
                    if fissure:
                        col = c_earth_dk if (abs(best_dx) < 1.8 and h % 3 == 0) else c_terra_wm
                    elif wear_wave > 0.25 or (wear_wave > -0.20 and (h % 100) < 35):
                        col = c_terra_wm
                    else:
                        col = c_terra_rd
            else:
                # Packed conservatory garden earth + tiny soft moss tucked into stone edge nooks
                moss_nook = math.sin(best_ang * 2.0 + best_seed * 2.1) + 0.4 * math.cos(best_ang * 3.0 - best_seed)
                if best_metric <= 1.15 and moss_nook > 0.68 and (h % 100) < 68:
                    col = c_moss
                elif best_metric <= 1.23 and moss_nook > 0.95 and (h % 100) < 40:
                    col = c_moss
                elif best_metric <= 1.15:
                    # Damp soil contact shadow hugging the terracotta stone
                    col = c_earth_dk if (h % 100) < 86 else c_earth_lt
                else:
                    soil_field = (
                        math.sin(x * two_pi_64 * 2.0 + 0.5) * math.cos(y * two_pi_64 * 2.0 - 0.4)
                        + 0.65 * math.sin((x - y) * two_pi_64 * 3.0 + 1.2)
                    )
                    if (h % 100) < 2:
                        col = c_terra_wm
                    elif soil_field > 0.14 or (soil_field > -0.24 and (h % 100) < 40):
                        col = c_earth_lt
                    else:
                        col = c_earth_dk

            cv.px(x, y, col)

    return cv, allowed, 14.5


# ==============================================================================
# 3. wz-v3-in-floor-infirmary-marble.png (64x64, opaque=4096)
#    Hospital Wing & Healer Office calm staggered 32x16 honed pale marble floor
#    ONLY: coolwhite[2] (#a4acbe), white[2] (#b4b0be),
#          coolwhite[3] (#c4cad6), white[3] (#d0ccd4)
# ==============================================================================
def make_infirmary_marble(R: dict[str, list[RGBA]]) -> tuple[Canvas64, set[RGB], float]:
    c_joint = R["coolwhite"][2]      # #a4acbe
    c_vein = R["white"][2]           # #b4b0be
    c_slab_cool = R["coolwhite"][3]  # #c4cad6
    c_slab_warm = R["white"][3]      # #d0ccd4

    allowed = {c[:3] for c in (c_joint, c_vein, c_slab_cool, c_slab_warm)}
    cv = Canvas64(c_slab_warm)

    # Staggered 32x16 honed marble slabs:
    # Horizontal 1px joints at y in {7, 23, 39, 55}; vertical joints staggered by 16px on alternating rows
    # (even courses at x in {11, 43}, odd courses at x in {27, 59}).
    # Varied diagonal mineral vein trajectories per slab (y0, slope, phase, x_min, x_max)
    vein_specs: list[tuple[float, float, float, int, int]] = [
        (1.5, 0.42, 0.5, 4, 27),
        (13.2, -0.38, 1.8, 7, 26),
        (12.5, -0.44, 2.9, 2, 21),
        (2.0, 0.36, 1.2, 9, 29),
        (1.2, 0.46, 3.6, 5, 24),
        (13.0, -0.40, 0.9, 3, 25),
        (2.4, 0.38, 4.1, 8, 28),
        (12.8, -0.35, 2.4, 4, 23),
    ]

    for y in range(64):
        sy = (y - 8) % 64
        course = sy // 16
        ly = sy % 16

        x_shift = 12 if (course % 2 == 0) else 28
        for x in range(64):
            sx = (x - x_shift) % 64
            slab_col = sx // 32
            lx = sx % 32
            slab_id = course * 2 + slab_col
            h = thash(x, y, 701 + slab_id * 29)

            if ly == 15 or lx == 31:
                is_tee = (ly == 15 and lx in (15, 31))
                if not is_tee and (h % 100) < 30:
                    col = c_vein
                else:
                    col = c_joint
            else:
                warm_dominant = ((course + slab_col) % 2 == 0)
                sheen = (lx * 0.42 + ly * 0.78)

                if warm_dominant:
                    col = c_slab_cool if (sheen > 19.5 or (sheen > 16.0 and (h % 100) < 32)) else c_slab_warm
                else:
                    col = c_slab_warm if (sheen < 10.5 or (sheen < 14.5 and (h % 100) < 38)) else c_slab_cool

                # Soft diagonal mineral vein drifting naturally across each slab
                y0, slope, phase, x_min, x_max = vein_specs[slab_id]
                if x_min <= lx <= x_max:
                    vy = y0 + slope * (lx - x_min) + 0.85 * math.sin(lx * 0.28 + phase)
                    if 0.5 <= vy <= 13.5:
                        dist = abs(ly - vy)
                        taper = min(lx - x_min, x_max - lx)
                        if dist < 0.46 and taper >= 1 and (h % 100) < 76:
                            col = c_vein
                        elif dist < 1.25 and (h % 100) < 50:
                            col = c_slab_cool

                # Subtle secondary diagonal fork on selected slabs
                if slab_id in (0, 3, 5) and 11 <= lx <= 23:
                    vy2 = (y0 + slope * 6.0) + (slope * 0.55) * (lx - 11) + 0.5 * math.cos(lx * 0.35 + phase)
                    if 1.0 <= vy2 <= 13.0 and abs(ly - vy2) < 0.40 and (h % 100) < 50:
                        col = c_vein

            cv.px(x, y, col)

    return cv, allowed, 14.5


# ==============================================================================
# 4. wz-v3-in-floor-walnut-herringbone.png (64x64, opaque=4096)
#    Ollivanders, Tome Room, Astronomy Study & Owl Post dark walnut V-chevron parquet
#    ONLY: wood[2] (#4a2e2c), cha[2] (#5a2e33), darkwood[4] (#5c3a30),
#          wood[3] (#633f2e), cha[3] (#77423a)
# ==============================================================================
def make_walnut_herringbone(R: dict[str, list[RGBA]]) -> tuple[Canvas64, set[RGB], float]:
    c_seam = R["wood"][2]         # #4a2e2c
    c_right_dk = R["cha"][2]      # #5a2e33
    c_left_dk = R["darkwood"][4]  # #5c3a30
    c_left_lt = R["wood"][3]      # #633f2e
    c_right_lt = R["cha"][3]      # #77423a

    allowed = {c[:3] for c in (c_seam, c_right_dk, c_left_dk, c_left_lt, c_right_lt)}
    cv = Canvas64(c_left_dk)

    # Classic 32px-period V-chevron / herringbone parquet wrapping seamlessly mod 64:
    # Horizontal shift +5 places vertical chevron spines at x in {11, 27, 43, 59}.
    # Smooth, continuous diagonal wood-grain ribbons (zero dotted noise) give each
    # left-leaning (darkwood[4]/wood[3]) and right-leaning (cha[2]/cha[3]) strip a rich waxed walnut sheen.
    for y in range(64):
        for x in range(64):
            sx_full = (x + 5) % 64
            v_col = sx_full // 32
            sx = sx_full % 32

            if sx < 16:
                # Left-leaning walnut chevron strip (\): darkwood[4] / wood[3] + wood[2] hairline seams
                u = (y - sx + 4) % 64
                plank = u // 8
                r = u % 8
                pid = (plank * 3 + v_col * 5) % 8

                if r == 7 or sx == 15:
                    col = c_seam
                elif r == 0:
                    col = c_left_lt if (1 <= sx <= 13) else c_left_dk
                elif r == 6:
                    col = c_left_dk
                else:
                    if pid in (0, 3, 6):
                        col = c_left_lt if (r in (1, 2) or (r == 4 and 2 <= sx <= 12)) else c_left_dk
                    elif pid in (1, 4):
                        col = c_left_lt if (r in (1, 3) and 1 <= sx <= 13) else c_left_dk
                    else:
                        col = c_left_lt if (r == 2 and 1 <= sx <= 12) or (r == 4 and 4 <= sx <= 11) else c_left_dk
            else:
                # Right-leaning walnut chevron strip (/): cha[2] / cha[3] + wood[2] hairline seams
                rx = 31 - sx  # 15 down to 0
                u = (y - rx + 4) % 64
                plank = u // 8
                r = u % 8
                pid = (plank * 5 + v_col * 3 + 1) % 8

                if r == 7 or sx == 31:
                    col = c_seam
                elif r == 0:
                    col = c_right_lt if (2 <= rx <= 13 and pid not in (2, 6)) else c_right_dk
                elif r in (5, 6):
                    col = c_right_dk
                else:
                    # Smooth continuous diagonal satin grain streaks (no stipple dots)
                    if pid in (0, 4):
                        col = c_right_lt if (r == 1 and 1 <= rx <= 13) or (r == 3 and 4 <= rx <= 11) else c_right_dk
                    elif pid in (1, 5, 7):
                        col = c_right_lt if (r == 2 and 2 <= rx <= 13) else c_right_dk
                    else:
                        col = c_right_lt if (r == 1 and 3 <= rx <= 11) or (r == 3 and 5 <= rx <= 10) else c_right_dk

            cv.px(x, y, col)

    return cv, allowed, 12.0


@dataclass(frozen=True)
class FloorValidationSummary:
    filename: str
    width: int
    height: int
    opaque_pixels: int
    unique_colors: int
    dl_span: float
    seam_dx: float
    seam_dy: float
    pixel_sha256: str


def validate_floor_sprite(
    path: Path,
    global_palette: set[RGB],
    sprite_allowed_rgb: set[RGB],
    max_dl_allowed: float,
) -> FloorValidationSummary:
    rep = verify_sprite(path, global_palette, forbid_pure_black=True)

    if not rep.ok:
        raise ValueError(f"{path.name}: verify_sprite errors: {rep.errors}")
    if rep.palette_violations != 0:
        raise ValueError(f"{path.name}: expected pv == 0, got {rep.palette_violations}")
    if rep.alpha_violations != 0:
        raise ValueError(f"{path.name}: expected av == 0, got {rep.alpha_violations}")
    if rep.pure_black_pixels != 0:
        raise ValueError(f"{path.name}: expected pure_black == 0, got {rep.pure_black_pixels}")
    if rep.width != 64 or rep.height != 64:
        raise ValueError(f"{path.name}: expected 64x64, got {rep.width}x{rep.height}")
    if rep.opaque_pixels != 4096:
        raise ValueError(f"{path.name}: expected opaque_pixels == 4096, got {rep.opaque_pixels}")
    if rep.unique_colors < 4:
        raise ValueError(f"{path.name}: expected unique_colors >= 4, got {rep.unique_colors}")

    im = Image.open(path).convert("RGBA")
    px = im.load()

    l_grid: list[list[float]] = [[0.0] * 64 for _ in range(64)]
    min_l = 999.0
    max_l = -999.0
    disallowed_count = 0

    for y in range(64):
        for x in range(64):
            r, g, b, a = px[x, y]
            if a != 255:
                raise ValueError(f"{path.name}: non-opaque pixel at ({x},{y}) alpha={a}")
            rgb = (r, g, b)
            if rgb not in sprite_allowed_rgb:
                disallowed_count += 1
            lv = rgb_to_oklab_l(rgb)
            l_grid[y][x] = lv
            if lv < min_l:
                min_l = lv
            if lv > max_l:
                max_l = lv

    if disallowed_count != 0:
        raise ValueError(f"{path.name}: {disallowed_count} pixels outside per-sprite allowed ramp subset")

    dl_span = max_l - min_l
    if dl_span > 14.5:
        raise ValueError(f"{path.name}: OKLab dL={dl_span:.2f} exceeds hard cap 14.5")
    if dl_span > max_dl_allowed:
        raise ValueError(f"{path.name}: OKLab dL={dl_span:.2f} exceeds sprite cap {max_dl_allowed:.2f}")

    seam_dx = sum(abs(l_grid[y][63] - l_grid[y][0]) for y in range(64)) / 64.0
    seam_dy = sum(abs(l_grid[63][x] - l_grid[0][x]) for x in range(64)) / 64.0

    if seam_dx > 4.5:
        raise ValueError(f"{path.name}: toroidal seam_dx={seam_dx:.2f} exceeds 4.5")
    if seam_dy > 4.5:
        raise ValueError(f"{path.name}: toroidal seam_dy={seam_dy:.2f} exceeds 4.5")

    return FloorValidationSummary(
        filename=path.name,
        width=rep.width,
        height=rep.height,
        opaque_pixels=rep.opaque_pixels,
        unique_colors=rep.unique_colors,
        dl_span=dl_span,
        seam_dx=seam_dx,
        seam_dy=seam_dy,
        pixel_sha256=rep.pixel_sha256,
    )


def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    global_palette = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    jobs = [
        ("wz-v3-in-floor-sweet-terrazzo.png", make_sweet_terrazzo),
        ("wz-v3-in-floor-greenhouse-loam.png", make_greenhouse_loam),
        ("wz-v3-in-floor-infirmary-marble.png", make_infirmary_marble),
        ("wz-v3-in-floor-walnut-herringbone.png", make_walnut_herringbone),
    ]

    summaries: list[FloorValidationSummary] = []

    with tempfile.TemporaryDirectory() as tmp:
        stage_dir = Path(tmp)

        for filename, builder in jobs:
            staged_path = stage_dir / filename
            canvas, sprite_allowed, max_dl = builder(ramps)
            canvas.save(staged_path)
            summary = validate_floor_sprite(staged_path, global_palette, sprite_allowed, max_dl)
            summaries.append(summary)

        for summary in summaries:
            dst = OUT_DIR / summary.filename
            shutil.copy2(stage_dir / summary.filename, dst)
            _ = validate_floor_sprite(
                dst,
                global_palette,
                {c for c in global_palette},
                14.5,
            )

    for s in summaries:
        print(
            f"{s.filename:38s} | {s.width}x{s.height} | opaque={s.opaque_pixels} | "
            f"colors={s.unique_colors} | dL={s.dl_span:5.2f} | "
            f"seam_dx={s.seam_dx:4.2f} seam_dy={s.seam_dy:4.2f} | sha256={s.pixel_sha256}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
