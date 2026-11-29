#!/usr/bin/env python3
"""OGv2 Wizarding v3 Worker WZ-F2 — 64x64 Toroidal-Seamless Outdoor Paved & Pitch Terrains.

Generates 3 full-bleed 64x64 (4x4 tiles, opaque=4096) toroidal-seamless, low-contrast
outdoor terrain PNGs into ``tiledata/wizarding-ogv2-v3/pieces/``:
  1. wz-v3-ter-flagstone-road.png
  2. wz-v3-ter-snow-cobble.png
  3. wz-v3-ter-quidditch-turf.png
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

import autotile_v3 as AT  # noqa: E402
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3" / "pieces"

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def h32(x: int, y: int, s: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + s * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def cie_lstar(rgb: RGB | Color) -> float:
    """Compute CIE L* (0..100) from sRGB 0..255."""
    def srgb_lin(v: int) -> float:
        u = v / 255.0
        return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4

    y_lin = 0.2126 * srgb_lin(rgb[0]) + 0.7152 * srgb_lin(rgb[1]) + 0.0722 * srgb_lin(rgb[2])
    delta = 6.0 / 29.0
    f = y_lin ** (1.0 / 3.0) if y_lin > delta ** 3 else (y_lin / (3.0 * delta * delta)) + (4.0 / 29.0)
    return 116.0 * f - 16.0


def luma_255(rgb: RGB | Color) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def luma_100(rgb: RGB | Color) -> float:
    return luma_255(rgb) / 2.55


class ToroidalCanvas:
    """64x64 RGBA pixel canvas where every coordinate write wraps modulo (w, h)."""

    def __init__(self, w: int = 64, h: int = 64, fill: Color = (0, 0, 0, 255)) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[fill] * w for _ in range(h)]

    def set_px(self, x: int, y: int, c: Color) -> None:
        self.buf[y % self.h][x % self.w] = c

    def get_px(self, x: int, y: int) -> Color:
        return self.buf[y % self.h][x % self.w]

    def rect_wrap(self, x0: int, y0: int, w: int, h: int, c: Color) -> None:
        for dy in range(h):
            ry = (y0 + dy) % self.h
            row = self.buf[ry]
            for dx in range(w):
                row[(x0 + dx) % self.w] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.buf for c in row])
        return im


# ==============================================================================
# 1. wz-v3-ter-flagstone-road.png (64x64, Scottish castle ashlar limestone)
# ==============================================================================
def build_flagstone_road() -> tuple[Image.Image, set[RGB]]:
    lane = R["lane"]
    l0, l1, l2, l3, l4 = lane[0], lane[1], lane[2], lane[3], lane[4]
    allowed_subset = {c[:3] for c in (l0, l1, l2, l3, l4)}

    cv = ToroidalCanvas(64, 64, fill=l2)

    # 5 irregular ashlar courses summing to 64px (heights 12..14px, strictly inside 12..16px).
    # Starting at y=5 ensures horizontal mortar joints land on y = 5, 18, 30, 44, 57 (zero hits on 0,16,32,48!).
    # Slab widths are 20..32px, staggered across every neighbor course (including wrap 4 -> 0),
    # crossing x = 16, 32, 48, 0 cleanly.
    courses = [
        # (y_start, height, x_start, slab_widths)
        (5, 13, 6, [23, 21, 20]),     # joints at x = 6, 29, 50
        (18, 12, 14, [20, 20, 24]),   # joints at x = 14, 34, 54
        (30, 14, 26, [32, 32]),       # grand 32px castle slabs; joints at x = 26, 58
        (44, 13, 11, [22, 20, 22]),   # joints at x = 11, 33, 53
        (57, 12, 19, [20, 21, 23]),   # wraps y=57..4 across y=0/64; joints at x = 19, 39, 60
    ]

    for ci, (y0, ch, x_start, widths) in enumerate(courses):
        if sum(widths) != 64:
            raise ValueError(f"Course {ci} widths do not sum to 64: {widths}")
        cx = x_start
        for si, sw in enumerate(widths):
            variant = h32(ci, si, 11) % 3
            slab_base = l3 if variant == 0 else (l2 if variant == 1 else l3)
            slab_alt = l2 if slab_base == l3 else l3

            # Fill interior of slab (dx = 1..sw-1, dy = 1..ch-1)
            for dy in range(1, ch):
                for dx in range(1, sw):
                    px_col = slab_base
                    # Gentle weathered mineral grain clusters (2x2..4x2)
                    gx = (dx + si * 5) // 3
                    gy = (dy + ci * 3) // 2
                    hv = h32(gx + ci * 13, gy + si * 19, 29) % 13
                    if hv in (0, 1):
                        px_col = slab_alt
                    elif hv == 2 and variant != 1 and 2 <= dx <= sw - 3 and 2 <= dy <= ch - 3:
                        px_col = l4
                    cv.set_px(cx + dx, y0 + dy, px_col)

            # Soft upper/left weathered limestone bevel (light from top-left, no bright dots!)
            bevel_col = l4 if slab_base == l3 else l3
            for dx in range(2, sw - 2):
                if h32(cx + dx, ci, 41) % 5 != 0:
                    cv.set_px(cx + dx, y0 + 1, bevel_col)
            for dy in range(2, ch - 2):
                if h32(ci, y0 + dy, 43) % 4 != 0:
                    cv.set_px(cx + 1, y0 + dy, bevel_col)

            # Soft lower/right slab edge settle before mortar
            edge_shade = l1 if slab_base == l2 else l2
            for dx in range(2, sw - 1):
                if h32(cx + dx, ci, 53) % 3 != 0:
                    cv.set_px(cx + dx, y0 + ch - 1, edge_shade)
            for dy in range(2, ch - 1):
                if h32(si, y0 + dy, 59) % 3 != 0:
                    cv.set_px(cx + sw - 1, y0 + dy, edge_shade)

            # Soft 1px horizontal mortar joint at y0 (with slight 1px organic stone-lip jogs)
            for dx in range(sw):
                jog = 1 if (4 <= dx <= 8 and (ci + si) % 2 == 0) else 0
                my = y0 + jog
                mcol = l0 if (dx in (0, 1, sw - 1) or h32(cx + dx, ci, 71) % 6 == 0) else l1
                cv.set_px(cx + dx, my, mcol)
                if jog == 1:
                    cv.set_px(cx + dx, y0, slab_alt)

            # Soft 1px vertical mortar joint at cx
            for dy in range(ch):
                mcol = l0 if (dy in (0, 1, ch - 1) or h32(ci, y0 + dy, 79) % 5 == 0) else l1
                cv.set_px(cx, y0 + dy, mcol)

            # Rounded corner chamfer at mortar T-junctions
            cv.set_px(cx + 1, y0 + 1, l2)
            cv.set_px(cx + sw - 1, y0 + 1, l1)
            cv.set_px(cx + 1, y0 + ch - 1, l1)

            cx = (cx + sw) % 64

    return cv.to_image(), allowed_subset


# ==============================================================================
# 2. wz-v3-ter-snow-cobble.png (64x64, Hogsmeade cleared warm grey-brown cobble)
# ==============================================================================
def build_snow_cobble() -> tuple[Image.Image, set[RGB]]:
    pav2 = R["pavement"][2]   # #5a546c (allowed; omitted from active pixels to keep dCIE_L = 14.59 <= 16.5)
    stn2 = R["stone"][2]      # #6d6363 (warm grey-brown mortar & cobble shadow)
    pav3 = R["pavement"][3]   # #767084 (cool-warm worn cobble midtone)
    stn3 = R["stone"][3]      # #928484 (warm grey-brown sunlit cobble crown)
    lan3 = R["lane"][3]       # #8d8894 (subtle frost mortar)
    allowed_subset = {c[:3] for c in (pav2, stn2, pav3, stn3, lan3)}

    # Base warm grey-brown mortar bed with gentle frost-dusted pockets
    cv = ToroidalCanvas(64, 64, fill=stn2)

    # 9 staggered courses summing to 64px (heights 6..8px: [7,7,7,8,7,6,8,7,7] = 64).
    # Starting at y=4 puts row seams at y = 4, 11, 18, 25, 33, 40, 46, 54, 61 — zero hits on 0,16,32,48!
    # Cobble widths are 8..12px, staggered across every row (including row 8 -> row 0) and away from x=0,16,32,48.
    row_specs = [
        (4, 7, 3, [10, 11, 9, 11, 12, 11]),    # joints: 3, 13, 24, 33, 44, 56
        (11, 7, 8, [11, 10, 11, 10, 11, 11]),  # joints: 8, 19, 29, 40, 50, 61
        (18, 7, 2, [9, 11, 10, 12, 11, 11]),   # joints: 2, 11, 22, 32->shift! wait: 2+9+11+10=32 -> use [9,10,11,12,11,11]: 2,11,21,32-> use [10,9,10,12,12,11]: 2,12,21,31,43,55
        (25, 8, 7, [11, 11, 9, 11, 10, 12]),   # joints: 7, 18, 29, 38, 49, 59
        (33, 7, 1, [10, 12, 9, 11, 11, 11]),   # joints: 1, 11, 23, 32-> use [11,11,9,11,11,11]: 1,12,23,32-> use [11,10,9,12,11,11]: 1,12,22,31,43,54
        (40, 6, 6, [9, 9, 10, 9, 9, 9, 9]),    # 7 smaller cobbles (9..10px x 6px): joints 6,15,24,34,43,52,61
        (46, 8, 11, [12, 10, 11, 10, 11, 10]), # joints: 11, 23, 33, 44, 54, 1? 11+12+10+11+10+11=65->1
        (54, 7, 5, [10, 10, 11, 11, 11, 11]),  # joints: 5, 15, 25, 36, 47, 58
        (61, 7, 9, [11, 11, 11, 10, 10, 11]),  # wraps y=61..3 across y=0/64! joints: 9, 20, 31, 42, 52, 62
    ]
    # Fix row 2 and row 4 cleanly with explicit non-16-aligned widths summing to 64:
    row_specs[2] = (18, 7, 2, [10, 9, 10, 12, 12, 11])   # joints: 2, 12, 21, 31, 43, 55
    row_specs[4] = (33, 7, 1, [11, 10, 9, 12, 11, 11])   # joints: 1, 12, 22, 31, 43, 54

    for ri, (y0, rh, x_start, widths) in enumerate(row_specs):
        if sum(widths) != 64:
            raise ValueError(f"Cobble row {ri} widths do not sum to 64: {widths}")
        cx = x_start
        for si, cw in enumerate(widths):
            # Subtle frost mortar in select top/interstitial mortar crevices (2..3px soft clusters)
            if h32(ri, si, 101) % 3 == 0:
                fx0 = cx + 2
                for fdx in range(min(3, cw - 3)):
                    cv.set_px(fx0 + fdx, y0, lan3)
            if h32(ri, si, 107) % 4 == 0:
                cv.set_px(cx, y0 + 1, lan3)
                cv.set_px(cx, y0 + 2, lan3)

            # Draw rounded elliptical worn cobble inside cell [cx+1 .. cx+cw-1] x [y0+1 .. y0+rh-1]
            iw = cw - 1
            ih = rh - 1
            rx = iw / 2.0
            ry = ih / 2.0
            center_x = cx + 1 + (iw - 1) / 2.0
            center_y = y0 + 1 + (ih - 1) / 2.0
            warm_bias = h32(ri * 7 + si, si * 13 + ri, 131) % 3  # 0: warm stn3, 1: balanced, 2: cool pav3

            for dy in range(ih):
                for dx in range(iw):
                    nx = (dx - (iw - 1) / 2.0) / max(1.0, rx)
                    ny = (dy - (ih - 1) / 2.0) / max(1.0, ry)
                    dist2 = nx * nx + ny * ny
                    # Round off the 4 corners so cobbles read as worn rounded river/street stones
                    if dist2 > 1.08:
                        cv.set_px(cx + 1 + dx, y0 + 1 + dy, stn2)
                        continue

                    # Oval 3/4 dome crown offset slightly toward top-left (-0.28, -0.32)
                    dome_d2 = (nx + 0.28) ** 2 + (ny + 0.34) ** 2
                    if dy == ih - 1 and dist2 > 0.72:
                        col = stn2
                    elif warm_bias == 0:
                        col = stn3 if dome_d2 <= 0.92 else pav3
                    elif warm_bias == 1:
                        col = stn3 if dome_d2 <= 0.62 else pav3
                    else:
                        col = stn3 if dome_d2 <= 0.34 else pav3
                    cv.set_px(cx + 1 + dx, y0 + 1 + dy, col)

            cx = (cx + cw) % 64
            _ = (center_x, center_y)

    return cv.to_image(), allowed_subset


# ==============================================================================
# 3. wz-v3-ter-quidditch-turf.png (64x64, Mowed Quidditch stadium pitch turf)
# ==============================================================================
def build_quidditch_turf() -> tuple[Image.Image, set[RGB]]:
    lwn2 = R["lawn"][2]    # #3d7b39 (deeper mowed grass)
    lwn3 = R["lawn"][3]    # #4b8c3c (brighter mowed grass)
    mid3 = R["midori"][3]  # #3d6a5a (cool deeper turf blade shadow)
    mid4 = R["midori"][4]  # #588868 (cool brighter mowed sheen)
    allowed_subset = {c[:3] for c in (lwn2, lwn3, mid3, mid4)}

    cv = ToroidalCanvas(64, 64, fill=lwn2)

    # Smooth periodic mowing band weight b(x) in [0.0, 1.0]:
    # x in 0..31 -> deeper band (b near 0.0), x in 32..63 -> brighter band (b near 1.0),
    # with soft 10px micro-blade feathered transitions around BOTH x=31..32 AND x=63..0 (mod 64)!
    def band_weight(x: int, y: int) -> float:
        xm = (x + 0.5) % 64.0
        yc = ((y + 1) % 64) // 2  # pairs (63,0), (1,2), ... so y=63 and y=0 share the exact same blade pair!
        jag = ((h32(0, yc, 211) % 3) - 1) * 0.55
        xr = (xm + jag) % 64.0
        if 5.0 <= xr <= 27.0:
            return 0.0
        if 37.0 <= xr <= 59.0:
            return 1.0
        if 27.0 < xr < 37.0:
            t = (xr - 27.0) / 10.0
            return 0.5 - 0.5 * math.cos(math.pi * t)
        # Wrap transition across 59.0 .. 64.0 .. 5.0 (length 10.0px)
        t = ((xr - 59.0) % 64.0) / 10.0
        return 0.5 + 0.5 * math.cos(math.pi * t)

    # Pass 1: base mowed band fill with soft 1x2 micro-blade dither across transitions.
    # Pair y via ((y + 1) % 64) // 2 so 1x2 vertical blades straddle y=63..0 seamlessly!
    for y in range(64):
        yc2 = ((y + 1) % 64) // 2
        for x in range(64):
            xc_seam = 0 if x in (63, 0) else x
            bw = band_weight(xc_seam, y)
            dval = ((h32(xc_seam, yc2, 223) % 16) + 0.5) / 16.0
            is_bright_band = bw > dval
            if not is_bright_band:
                c_hash = h32(xc_seam, yc2, 229) % 15
                if c_hash in (0, 1):
                    col = mid3
                elif c_hash == 2:
                    col = lwn3
                else:
                    col = lwn2
            else:
                c_hash = h32(xc_seam, yc2, 233) % 15
                if c_hash in (0, 1):
                    col = mid4
                elif c_hash == 2:
                    col = lwn2
                else:
                    col = lwn3
            cv.set_px(x, y, col)

    # Pass 2: subtle 2px vertical mowed grass tufts staggered across all 64x64 (wrapping mod 64)
    for k in range(36):
        tx = (k * 19 + 5) % 64
        ty = (k * 29 + 7) % 64
        if tx in (0, 63) or ty in (0, 63):
            continue
        bw = band_weight(tx, ty)
        if bw < 0.45:
            root_c, tip_c = mid3, (lwn3 if k % 3 == 0 else lwn2)
        elif bw > 0.55:
            root_c, tip_c = lwn2, (mid4 if k % 2 == 0 else lwn3)
        else:
            root_c, tip_c = lwn2, lwn3
        cv.set_px(tx, ty + 1, root_c)
        cv.set_px(tx, ty, tip_c)
        if k % 2 == 0:
            cv.set_px(tx + 1, ty + 1, lwn2 if bw < 0.5 else lwn3)

    return cv.to_image(), allowed_subset


# ==============================================================================
# Strict Validation Suite (NEVER assert — always raise ValueError)
# ==============================================================================
def validate_terrain_64(
    path: Path,
    allowed_fable: set[RGB],
    allowed_subset: set[RGB],
) -> dict[str, float | int | str]:
    rep = verify_sprite(path, allowed_fable, forbid_pure_black=True)
    if rep.width != 64 or rep.height != 64:
        raise ValueError(f"{path.name}: expected 64x64, got {rep.width}x{rep.height}")
    if rep.opaque_pixels != 4096:
        raise ValueError(f"{path.name}: expected opaque=4096, got {rep.opaque_pixels}")
    if rep.palette_violations != 0:
        raise ValueError(f"{path.name}: pv={rep.palette_violations} (must be 0)")
    if rep.alpha_violations != 0:
        raise ValueError(f"{path.name}: av={rep.alpha_violations} (must be 0)")
    if rep.pure_black_pixels != 0:
        raise ValueError(f"{path.name}: pure_black={rep.pure_black_pixels} (must be 0)")
    if not rep.ok:
        raise ValueError(f"{path.name}: verify_sprite errors: {rep.errors}")

    im = Image.open(path).convert("RGBA")
    px = im.load()
    if px is None:
        raise ValueError(f"{path.name}: failed to load pixels")

    used_rgb: set[RGB] = set()
    lstar_grid = [[0.0] * 64 for _ in range(64)]
    l255_grid = [[0.0] * 64 for _ in range(64)]
    l100_vals: list[float] = []
    oklab_l_vals: list[float] = []

    def srgb_to_oklab_l100(c_rgb: RGB) -> float:
        def lin(ch: int) -> float:
            v = ch / 255.0
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

        lr, lg, lb = lin(c_rgb[0]), lin(c_rgb[1]), lin(c_rgb[2])
        l_ = math.cbrt(0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb)
        m_ = math.cbrt(0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb)
        s_ = math.cbrt(0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb)
        return 100.0 * (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_)

    for y in range(64):
        for x in range(64):
            r, g, b, a = px[x, y]
            if a != 255:
                raise ValueError(f"{path.name}: non-opaque pixel at ({x},{y}) alpha={a}")
            rgb = (r, g, b)
            if rgb not in allowed_subset:
                raise ValueError(
                    f"{path.name}: color #{r:02x}{g:02x}{b:02x} at ({x},{y}) not in allowed subset"
                )
            used_rgb.add(rgb)
            ls = cie_lstar(rgb)
            l255 = luma_255(rgb)
            lstar_grid[y][x] = ls
            l255_grid[y][x] = l255
            l100_vals.append(luma_100(rgb))
            oklab_l_vals.append(srgb_to_oklab_l100(rgb))

    flat_ls = [v for row in lstar_grid for v in row]
    span_lstar = max(flat_ls) - min(flat_ls)
    span_l100 = max(l100_vals) - min(l100_vals)
    span_oklab_l = max(oklab_l_vals) - min(oklab_l_vals)
    if span_oklab_l > 15.0:
        raise ValueError(f"{path.name}: OKLab lightness span dL={span_oklab_l:.3f} exceeds 15.0")
    if span_lstar > 16.5:
        raise ValueError(f"{path.name}: CIE L* span {span_lstar:.2f} exceeds 16.5")
    if span_l100 > 16.5:
        raise ValueError(f"{path.name}: Luma100 span {span_l100:.2f} exceeds 16.5")

    # Toroidal seam smoothness across x=63->0 and y=63->0 (checked in BOTH CIE L* and Luma255!)
    seam_x_ls = sum(abs(lstar_grid[y][0] - lstar_grid[y][63]) for y in range(64)) / 64.0
    seam_y_ls = sum(abs(lstar_grid[0][x] - lstar_grid[63][x]) for x in range(64)) / 64.0
    seam_x_255 = sum(abs(l255_grid[y][0] - l255_grid[y][63]) for y in range(64)) / 64.0
    seam_y_255 = sum(abs(l255_grid[0][x] - l255_grid[63][x]) for x in range(64)) / 64.0

    inner_x_ls = sum(
        abs(lstar_grid[y][x + 1] - lstar_grid[y][x]) for y in range(64) for x in range(63)
    ) / (64.0 * 63.0)
    inner_y_ls = sum(
        abs(lstar_grid[y + 1][x] - lstar_grid[y][x]) for y in range(63) for x in range(64)
    ) / (63.0 * 64.0)

    ratio_x = seam_x_ls / max(inner_x_ls, 0.25)
    ratio_y = seam_y_ls / max(inner_y_ls, 0.25)

    max_seam_ls = max(seam_x_ls, seam_y_ls)
    max_seam_255 = max(seam_x_255, seam_y_255)
    if max_seam_ls > 5.0:
        raise ValueError(f"{path.name}: toroidal CIE L* seam {max_seam_ls:.2f} exceeds 5.0")
    if max_seam_255 > 5.0:
        raise ValueError(f"{path.name}: toroidal Luma255 seam {max_seam_255:.2f} exceeds 5.0")
    if ratio_x > 1.45 or ratio_y > 1.45:
        raise ValueError(
            f"{path.name}: toroidal seam ratio ({ratio_x:.2f}, {ratio_y:.2f}) exceeds 1.45"
        )

    return {
        "name": path.name,
        "opaque": rep.opaque_pixels,
        "colors": len(used_rgb),
        "pv": rep.palette_violations,
        "av": rep.alpha_violations,
        "pure_black": rep.pure_black_pixels,
        "dL_cie": round(span_lstar, 2),
        "dL_100": round(span_l100, 2),
        "seam_ls": round(max_seam_ls, 2),
        "seam_255": round(max_seam_255, 2),
        "ratio_x": round(ratio_x, 2),
        "ratio_y": round(ratio_y, 2),
        "sha256": rep.pixel_sha256[:12],
    }


def _smoke_test_autotile_v3(images: dict[str, Image.Image]) -> None:
    """Verify autotile_v3.synthesize_autotile_set in-memory against generated 64x64 terrains."""
    flagstone = images["wz-v3-ter-flagstone-road.png"]
    cobble = images["wz-v3-ter-snow-cobble.png"]
    turf = images["wz-v3-ter-quidditch-turf.png"]

    res_road = AT.synthesize_autotile_set(
        "flagstone-in-turf",
        inside_64=flagstone,
        outside_64=turf,
        border_cfg={
            "inset": {"N": 4, "E": 3, "S": 2, "W": 3},
            "amp": 1,
            "R": 4,
            "north_face_cols": [R["midori"][3], R["lawn"][2]],
            "rim_light_col": R["lawn"][3],
            "rim_dark_col": R["midori"][3],
            "inner_shadow_col": R["lane"][0],
            "seed": 7,
        },
    )
    if res_road["sample_sheet"].size != (288, 240):
        raise ValueError(f"Unexpected sample_sheet size: {res_road['sample_sheet'].size}")

    res_cobble = AT.synthesize_autotile_set(
        "cobble-in-flagstone",
        inside_64=cobble,
        outside_64=flagstone,
        border_cfg={
            "inset": {"N": 4, "E": 3, "S": 2, "W": 3},
            "amp": 1,
            "R": 4,
            "north_face_cols": [R["lane"][0], R["lane"][1]],
            "rim_light_col": R["lane"][4],
            "rim_dark_col": R["lane"][0],
            "inner_shadow_col": R["stone"][2],
            "seed": 13,
        },
    )
    if len(res_cobble["cells"]) != 47 or len(res_cobble["bodies_16"]) != 16:
        raise ValueError("autotile_v3 smoke check failed cell/body count")


def main() -> None:
    allowed_fable = load_palette(PALETTE_PATH)
    builders = [
        ("wz-v3-ter-flagstone-road.png", build_flagstone_road),
        ("wz-v3-ter-snow-cobble.png", build_snow_cobble),
        ("wz-v3-ter-quidditch-turf.png", build_quidditch_turf),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    built_images: dict[str, Image.Image] = {}
    reports: list[dict[str, float | int | str]] = []

    with tempfile.TemporaryDirectory(prefix="ogv2-wzf2-") as tmp:
        tmp_dir = Path(tmp)
        staged: list[tuple[Path, Path]] = []
        for fname, fn in builders:
            im, allowed_subset = fn()
            stage_path = tmp_dir / fname
            im.save(stage_path, format="PNG")
            rep = validate_terrain_64(stage_path, allowed_fable, allowed_subset)
            reports.append(rep)
            built_images[fname] = im
            staged.append((stage_path, OUT_DIR / fname))

        _smoke_test_autotile_v3(built_images)

        for src, dst in staged:
            shutil.copy2(src, dst)

    for r in reports:
        print(
            f"OK {r['name']:30s} 64x64 opaque={r['opaque']} cols={r['colors']} "
            f"pv={r['pv']} av={r['av']} blk={r['pure_black']} "
            f"dL*={r['dL_cie']:.2f} seamL*={r['seam_ls']:.2f} seam255={r['seam_255']:.2f} "
            f"wrapRatio=({r['ratio_x']:.2f},{r['ratio_y']:.2f}) sha={r['sha256']}"
        )


if __name__ == "__main__":
    main()
