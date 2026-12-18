"""Global Modern 2,000 Pack `m010_jp_school_hospital` — Japanese Schools, Hospitals & Municipal Buildings (20 buildings).

Generates:
- 6 bespoke verified 16px modular parts (`m010_*`) into
  `tiledata/modern-city/global2000/packs/m010_jp_school_hospital/parts/`
- 20 distinct compiled 2-layer Japanese educational, medical, and municipal buildings into
  `tiledata/modern-city/global2000/packs/m010_jp_school_hospital/` (assembled PNGs, manifest.json, contact_sheet.png)

Strict guarantees:
- Locked `fable-city.json` palette: pv=0, av=0, #000000=0px, pixelDiff=0.
- >= 2 roof rows on every building; grounded props only on solid roof cells; zero floating pixels.
- Flush bottom-row `doorEvents` & zero opening overlaps.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m010_jp_school_hospital.py
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from building_gen.modern2000_lib import (
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
    verify_modern_part,
)

PACK_ID = "m010_jp_school_hospital"
PACK_CODE = "m010"
REGION = "jp"
PACK_TITLE = "일본 학교·병원·관공서 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Drawing Helpers
# ---------------------------------------------------------------------------

def _fill(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    px = im.load()
    w, h = im.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[x, y] = col


def _set(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = im.size
    if 0 <= x < w and 0 <= y < h:
        im.putpixel((x, y), col)


def _check_single_component(im: Image.Image, pid: str) -> None:
    """Verify opaque pixels form a single 8-connected component (zero floating pixels)."""
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=np.bool_)
    comps = 0
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or visited[sy, sx]:
                continue
            comps += 1
            q = deque([(sy, sx)])
            visited[sy, sx] = True
            while q:
                y, x = q.popleft()
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Parts (`m010_*`)
# ---------------------------------------------------------------------------

def _make_school_clock_2x1() -> Image.Image:
    """32x16 iconic Japanese school facade circular clock (校舎の丸時計) on architectural frieze."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_hi = rc("coolwhite", 2), rc("coolwhite", 5)
    nv_out, nv_mid, nv_hi = rc("navy", 0), rc("navy", 2), rc("navy", 4)
    cr_hi, yl_hi = rc("cream", 6), rc("yellow", 4)
    wh_top = rc("white", 6)

    # Horizontal mounted concrete/steel fascia bar (x=2..30, y=5..12)
    _fill(im, 2, 5, 30, 12, st_out)
    _fill(im, 3, 6, 29, 11, cw_hi)
    _fill(im, 3, 6, 29, 7, wh_top)
    _fill(im, 3, 10, 29, 11, cw_lo)
    # Decorative recessed navy relief stripes flanking the circular clock
    _fill(im, 4, 8, 9, 9, nv_mid)
    _fill(im, 23, 8, 28, 9, nv_mid)

    # Central circular clock housing (center 15.5, 7.5, outer radius 6.5)
    cx, cy = 15.5, 7.5
    for y in range(1, 15):
        for x in range(9, 23):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= 43.0:
                if d2 >= 31.0:
                    _set(im, x, y, nv_out)
                elif d2 >= 22.0:
                    _set(im, x, y, yl_hi if (x + y) < 23 else nv_hi)
                else:
                    _set(im, x, y, wh_top if y < 6 else cr_hi)

    # 12, 3, 6, 9 clock hour markers
    _set(im, 15, 3, nv_out)
    _set(im, 16, 3, nv_out)
    _set(im, 15, 12, nv_out)
    _set(im, 16, 12, nv_out)
    _set(im, 11, 7, nv_out)
    _set(im, 20, 7, nv_out)

    # Clock hands (~10:10 / school chime posture) + center pin
    _set(im, 15, 7, st_out)
    _set(im, 16, 7, st_out)
    _set(im, 15, 8, st_out)
    _set(im, 14, 6, nv_out)
    _set(im, 13, 5, nv_out)
    _set(im, 17, 6, nv_out)
    _set(im, 18, 5, nv_out)
    _set(im, 19, 4, st_mid)
    return im


def _make_door_school_genkan_2x1() -> Image.Image:
    """32x16 Japanese school shōkōguchi/genkan wide 4-panel sliding aluminum-glass entrance."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_hi, wh_top = rc("coolwhite", 2), rc("coolwhite", 5), rc("white", 6)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 2), rc("glass", 4), rc("glass", 6)
    cd_lo, cd_mid = rc("cedar", 2), rc("cedar", 4)
    cn_mid, cn_hi = rc("concrete", 4), rc("concrete", 6)

    # Cantilevered concrete school porch canopy (y=0..4)
    _fill(im, 0, 0, 32, 4, st_out)
    _fill(im, 1, 1, 31, 3, wh_top)
    _fill(im, 1, 2, 31, 3, cw_hi)
    _fill(im, 1, 3, 31, 4, cw_lo)

    # Outer aluminum portal jamb (x=2..30, y=4..16)
    _fill(im, 2, 4, 30, 16, st_out)
    _fill(im, 3, 4, 29, 15, st_hi)

    # Four sliding glass panels with warm interior shoe-locker hint at lower edge
    for px0 in (4, 10, 16, 22):
        pw = 5
        _fill(im, px0, 5, px0 + pw, 14, gl_mid)
        _fill(im, px0, 5, px0 + pw, 7, gl_dk)
        # Diagonal daylight reflection
        _set(im, px0 + 1, 8, gl_hi)
        _set(im, px0 + 2, 7, gl_sp)
        # Warm wooden getabako / corridor glimpse along bottom
        _fill(im, px0, 11, px0 + pw, 14, cd_lo)
        _fill(im, px0 + 1, 11, px0 + pw - 1, 13, cd_mid)
        # Vertical aluminum stile divider
        _fill(im, px0 + pw, 5, px0 + pw + 1, 14, st_lo)

    # Center pair meeting mullion
    _fill(im, 15, 5, 17, 14, st_out)
    _fill(im, 15, 6, 16, 13, st_mid)

    # Stepped concrete threshold flush on bottom row (y=14..16)
    _fill(im, 1, 14, 31, 15, cn_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    _fill(im, 3, 15, 29, 16, cn_mid)
    return im


def _make_sign_clinic_cross_2x1() -> Image.Image:
    """32x16 Japanese neighborhood clinic/hospital signboard with medical cross emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid = rc("steel", 0), rc("steel", 4)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    rd_dk, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    nv_mid = rc("navy", 2)

    # Outer steel lightbox frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, wh_hi)
    # Crisp teal top & bottom medical accent header/footer bars
    _fill(im, 2, 3, 30, 4, tl_hi)
    _fill(im, 2, 12, 30, 13, tl_mid)
    _fill(im, 2, 11, 30, 12, wh_mid)

    # Bold red medical cross emblem on left (x=4..11, y=4..11)
    _fill(im, 6, 4, 9, 11, rd_mid)
    _fill(im, 4, 6, 11, 9, rd_mid)
    _fill(im, 6, 4, 9, 5, rd_hi)
    _fill(im, 4, 6, 11, 7, rd_hi)
    _fill(im, 6, 10, 9, 11, rd_dk)

    # Vertical divider + crisp abstract Japanese clinic title bars on right
    _fill(im, 12, 5, 13, 11, tl_dk)
    for gx in (14, 18, 22, 26):
        _fill(im, gx, 5, gx + 3, 7, nv_mid)
    _fill(im, 14, 8, 27, 10, tl_mid)
    _fill(im, 16, 8, 17, 10, wh_hi)
    _fill(im, 21, 8, 22, 10, wh_hi)

    # Bottom steel mounting brackets
    _fill(im, 5, 14, 8, 15, st_out)
    _fill(im, 24, 14, 27, 15, st_out)
    _set(im, 6, 14, st_mid)
    _set(im, 25, 14, st_mid)
    return im


def _make_door_emergency_2x1() -> Image.Image:
    """32x16 hospital emergency/ambulance automatic entrance with crimson canopy & beacon."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    rd_out, rd_lo, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    wh_hi = rc("white", 6)
    yl_hi = rc("yellow", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 2), rc("glass", 5)
    cn_hi = rc("concrete", 5)

    # Bold cantilevered red emergency canopy (x=0..32, y=0..5)
    _fill(im, 0, 0, 32, 5, rd_out)
    _fill(im, 1, 1, 31, 4, rd_mid)
    _fill(im, 1, 1, 31, 2, rd_hi)
    _fill(im, 1, 3, 31, 4, rd_lo)
    # Central white medical cross badge on canopy fascia
    _fill(im, 13, 1, 19, 4, wh_hi)
    _fill(im, 15, 1, 17, 4, rd_mid)
    _fill(im, 14, 2, 18, 3, rd_mid)
    # Glowing amber/yellow emergency beacon lamps at corners
    _fill(im, 2, 2, 4, 3, yl_hi)
    _fill(im, 28, 2, 30, 3, yl_hi)

    # Wide steel automatic ambulance bay door frame (x=2..30, y=5..16)
    _fill(im, 2, 5, 30, 16, st_out)
    _fill(im, 3, 5, 29, 14, st_hi)
    _fill(im, 4, 6, 28, 14, gl_mid)
    _fill(im, 4, 6, 28, 8, gl_dk)
    # Center sliding seam + red hospital safety strip across doors (y=10)
    _fill(im, 15, 6, 17, 14, st_mid)
    _fill(im, 4, 10, 15, 11, rd_hi)
    _fill(im, 17, 10, 28, 11, rd_hi)
    # Glass reflection highlights
    for k in range(3):
        _set(im, 6 + k, 9 - k, gl_hi)
        _set(im, 20 + k, 9 - k, gl_hi)
    # Steel bumper guards at lower panels
    _fill(im, 4, 12, 15, 14, st_lo)
    _fill(im, 17, 12, 28, 14, st_lo)

    # Flush accessibility concrete ramp curb (y=14..16)
    _fill(im, 1, 14, 31, 15, cn_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_planetarium_dome_4x2() -> Image.Image:
    """64x32 grounded 3/4 geodesic silver-white science planetarium dome."""
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    st_out, st_dk, st_lo, st_mid, st_hi, st_top = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("steel", 6)
    )
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 2), rc("coolwhite", 4), rc("coolwhite", 5)
    wh_hi = rc("white", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 2), rc("glass", 3), rc("glass", 5)

    # Grounded cylindrical steel drum base (x=5..59, y=22..31)
    _fill(im, 5, 22, 59, 31, st_out)
    _fill(im, 6, 23, 58, 30, st_mid)
    _fill(im, 6, 23, 36, 29, st_hi)
    _fill(im, 46, 23, 58, 30, st_lo)
    # Illuminated observation glass band around drum (y=25..27)
    _fill(im, 9, 25, 55, 28, st_dk)
    for gx in range(10, 54, 4):
        _fill(im, gx, 25, gx + 3, 27, gl_hi if gx < 32 else gl_mid)
        _set(im, gx + 2, 26, gl_dk)
    # Grounding shadow rim along base y=30..31
    _fill(im, 4, 30, 60, 32, st_out)
    _fill(im, 6, 29, 58, 30, st_dk)

    # Smooth 3/4 hemispherical geodesic dome (center x=31.5, y=23.0, rx=25, ry=20)
    cx, cy = 31.5, 23.0
    rx, ry = 25.0, 20.0
    for y in range(2, 24):
        for x in range(5, 59):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            if r2 >= 0.90:
                col = st_out
            else:
                # Top-left directional light vector
                nz = (1.0 - r2) ** 0.5
                lit = (-0.52 * nx) + (-0.48 * ny) + (0.70 * nz)
                # Geodesic latitude + meridian seam lines
                is_lat = y in (8, 14, 19)
                is_mer = abs(nx) < 0.04 or abs(abs(nx) - 0.38 * (1.0 - 0.25 * ny)) < 0.035 or abs(abs(nx) - 0.72 * (1.0 - 0.2 * ny)) < 0.035
                if is_lat or is_mer:
                    col = cw_lo if lit > 0.55 else st_lo
                elif lit > 0.92:
                    col = wh_hi
                elif lit > 0.74:
                    col = cw_hi
                elif lit > 0.54:
                    col = cw_mid
                elif lit > 0.34:
                    col = st_top
                elif lit > 0.16:
                    col = st_mid
                else:
                    col = st_lo
            _set(im, x, y, col)

    # Crisp apex cap beacon finial grounded onto dome crown (y=1..4)
    _fill(im, 30, 1, 34, 4, st_out)
    _fill(im, 31, 2, 33, 3, wh_hi)
    return im


def _make_rooftop_fence_2x1() -> Image.Image:
    """32x16 classic anime Japanese school rooftop safety wire-mesh fence (屋上フェンス)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    cn_lo, cn_mid, cn_hi = rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)

    # Continuous grounded concrete curb along bottom (y=13..16)
    _fill(im, 0, 13, 32, 16, st_out)
    _fill(im, 0, 13, 32, 14, cn_hi)
    _fill(im, 0, 14, 32, 15, cn_mid)
    _fill(im, 0, 15, 32, 16, cn_lo)

    # Top galvanized pipe rail (y=3..5) & mid horizontal brace (y=8..9)
    _fill(im, 0, 3, 32, 4, st_out)
    _fill(im, 0, 4, 32, 5, st_hi)
    _fill(im, 0, 8, 32, 9, st_mid)

    # Chain-link diamond wire mesh between top rail and curb (y=5..13)
    for y in range(5, 13):
        for x in range(0, 32):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                _set(im, x, y, cw_hi if y < 8 else cw_mid)

    # Sturdy vertical steel posts grounded into curb at x=2, 11, 20, 29
    for px0 in (2, 11, 20, 29):
        _fill(im, px0, 2, px0 + 2, 14, st_out)
        _fill(im, px0, 3, px0 + 1, 13, st_hi)
        _fill(im, px0 + 1, 3, px0 + 2, 13, st_lo)
    return im


def build_bespoke_parts() -> list[str]:
    """Generate, validate, and save the 6 bespoke `m010_*` parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m010_prop_school_clock_2x1": _make_school_clock_2x1(),
        "m010_door_school_genkan_2x1": _make_door_school_genkan_2x1(),
        "m010_sign_clinic_cross_2x1": _make_sign_clinic_cross_2x1(),
        "m010_door_emergency_2x1": _make_door_emergency_2x1(),
        "m010_crown_planetarium_dome_4x2": _make_planetarium_dome_4x2(),
        "m010_prop_rooftop_fence_2x1": _make_rooftop_fence_2x1(),
    }
    created: list[str] = []
    for pid, im in parts.items():
        _check_single_component(im, pid)
        verify_modern_part(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png")
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Stamp Composition Helpers
# ---------------------------------------------------------------------------

def deck_macro(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck_9slice requires w>=2, h>=2 (got {w}x{h})"
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": f"{prefix}_nw",
        "n": f"{prefix}_n",
        "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
    }


def sloped_roof_stamps(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2 and w >= 2, f"sloped_roof requires w>=2, h>=2 (got {w}x{h})"
    stamps: list[dict[str, Any]] = [
        {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{prefix}_ridge_l",
            "mids": [f"{prefix}_ridge_m"],
            "right": f"{prefix}_ridge_r",
        }
    ]
    for ry in range(y + 1, y + h - 1):
        stamps.append({
            "macro": "wall_span",
            "x": x,
            "y": ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    stamps.append({
        "macro": "wall_span",
        "x": x,
        "y": y + h - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return stamps


def wall_block_stamps(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, include_gf: bool = True) -> list[dict[str, Any]]:
    stamps: list[dict[str, Any]] = []
    upper_end = y1_excl - 1 if include_gf else y1_excl
    for ry in range(y0, upper_end):
        stamps.append({
            "macro": "wall_span",
            "x": x,
            "y": ry,
            "w": w,
            "left": f"{prefix}_l",
            "mids": [f"{prefix}_mA", f"{prefix}_mB"],
            "right": f"{prefix}_r",
        })
    if include_gf:
        stamps.append({
            "macro": "wall_span",
            "x": x,
            "y": y1_excl - 1,
            "w": w,
            "left": f"{prefix}_gf_l",
            "mids": [f"{prefix}_gf_m"],
            "right": f"{prefix}_gf_r",
        })
    return stamps


def row_windows(part: str, xs: list[int], y: int) -> list[dict[str, Any]]:
    return [{"part": part, "x": x, "y": y} for x in xs]


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Japanese Educational, Medical & Municipal Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic anime-style 3F high school classroom block (16x8)
    s1: list[dict[str, Any]] = [
        deck_macro("jp_deck_conc", 0, 0, 16, 3),
        *wall_block_stamps("gl_wall_civic_white", 0, 3, 8, 16),
        # Grounded rooftop elements on solid y=0..2 deck
        p("jp_prop_penthouse_2x2", 2, 0),
        p("jp_prop_tank", 13, 0),
        p("jp_prop_hvac", 11, 1),
        p("jp_prop_hvac", 12, 1),
        p("jp_prop_solar_2x1", 5, 0),
        p("jp_prop_solar_2x1", 8, 0),
        # Iconic school rooftop safety wire fence along south parapet (y=2)
        p("m010_prop_rooftop_fence_2x1", 1, 2),
        p("m010_prop_rooftop_fence_2x1", 3, 2),
        p("m010_prop_rooftop_fence_2x1", 5, 2),
        p("m010_prop_rooftop_fence_2x1", 9, 2),
        p("m010_prop_rooftop_fence_2x1", 11, 2),
        p("m010_prop_rooftop_fence_2x1", 13, 2),
        # Iconic circular school clock centered over main facade
        p("m010_prop_school_clock_2x1", 7, 2),
        # 3F..1F long classroom ribbon windows (skip central stair bay x=7..8 on y=3..5 for stairwell casements)
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 10, 11, 12, 13, 14], 3),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 10, 11, 12, 13, 14], 4),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 10, 11, 12, 13, 14], 5),
        *row_windows("jp_win_casement_lit", [7, 8], 3),
        *row_windows("jp_win_casement", [7, 8], 4),
        *row_windows("jp_win_casement_lit", [7, 8], 5),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 11, 12, 13, 14], 6),
        p("gl_sign_civic_2x1", 7, 6),
        # Ground floor: twin shōkōguchi genkan entrances + classroom windows + twin vending machines
        *row_windows("jp_win_casement", [1, 2, 6, 9, 13, 14], 7),
        p("m010_door_school_genkan_2x1", 3, 7),
        p("m010_door_school_genkan_2x1", 11, 7),
        p("jp_prop_vending_1x1", 7, 7),
        p("jp_prop_vending_1x1", 8, 7),
    ]
    buildings.append({
        "id": "m010_jp_high_school_block",
        "nameKo": "일본 고등학교 본관",
        "nameEn": "Classic Japanese 3F High School Block",
        "category": "education",
        "style": "jp_school",
        "interior": "school",
        "width": 16,
        "height": 8,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["학교", "고등학교", "교사", "본관", "옥상", "시계", "school", "high-school", "classroom", "anime-school", "civic"],
        "stamps": s1,
    })

    # 2. School gymnasium hall (14x7)
    s2: list[dict[str, Any]] = [
        *sloped_roof_stamps("gl_roof_steel", 0, 0, 14, 3),
        *wall_block_stamps("jp_wall_stucco", 0, 3, 7, 14),
        # High clerestory gym windows along y=3 + tall gym bays along y=4
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 8, 9, 10, 11, 12], 3),
        p("m010_prop_school_clock_2x1", 6, 3),
        *row_windows("jp_win_casement", [1, 3, 5, 8, 10, 12], 4),
        *row_windows("jp_win_casement", [1, 3, 10, 12], 5),
        p("gl_sign_civic_2x1", 6, 5),
        # Ground floor: main school gym entrance + equipment shutter + vending machine
        p("m010_door_school_genkan_2x1", 6, 6),
        p("jp_door_shutter_2x1", 11, 6),
        p("jp_prop_vending_1x1", 2, 6),
        p("jp_prop_hvac", 1, 6),
    ]
    buildings.append({
        "id": "m010_jp_school_gym",
        "nameKo": "학교 체육관",
        "nameEn": "Japanese School Gymnasium Hall",
        "category": "education",
        "style": "jp_school",
        "interior": "gym",
        "width": 14,
        "height": 7,
        "doorEvents": [
            {"x": 6, "y": 6, "w": 2, "h": 1},
            {"x": 11, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["학교", "체육관", "강당", "school", "gymnasium", "sports-hall", "taiikukan"],
        "stamps": s2,
    })

    # 3. School clubroom annex (10x6)
    s3: list[dict[str, Any]] = [
        deck_macro("jp_deck_metal", 0, 0, 10, 2),
        *wall_block_stamps("jp_wall_tile", 0, 2, 6, 10),
        # Grounded rooftop equipment on y=0..1
        p("jp_prop_tank", 1, 0),
        p("jp_prop_hvac", 7, 0),
        p("jp_prop_hvac", 8, 0),
        p("m010_prop_rooftop_fence_2x1", 3, 1),
        p("m010_prop_rooftop_fence_2x1", 5, 1),
        # Upper clubroom exterior walkway balconies & lit evening club windows
        *row_windows("jp_win_balc", [1, 2, 3, 6, 7, 8], 2),
        *row_windows("jp_win_casement_lit", [4, 5], 2),
        *row_windows("jp_win_casement_lit", [1, 3, 6, 8], 3),
        *row_windows("jp_win_casement", [2, 4, 5, 7], 3),
        *row_windows("jp_win_casement", [1, 2, 7, 8], 4),
        p("jp_sign_horiz_2x1", 4, 4),
        # Ground floor: club annex sliding entrance + side locker door + vending machine
        p("m010_door_school_genkan_2x1", 4, 5),
        p("jp_door_apt_1x1", 8, 5),
        p("jp_prop_vending_1x1", 1, 5),
        p("jp_prop_vending_1x1", 2, 5),
    ]
    buildings.append({
        "id": "m010_jp_school_clubhouse",
        "nameKo": "학교 동아리 별관",
        "nameEn": "School Clubroom Annex (Bukatsu-tou)",
        "category": "education",
        "style": "jp_school",
        "interior": "school",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 4, "y": 5, "w": 2, "h": 1},
            {"x": 8, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["학교", "동아리", "부실", "별관", "school", "clubhouse", "clubroom", "bukatsu"],
        "stamps": s3,
    })

    # 4. Kindergarten building (12x6)
    s4: list[dict[str, Any]] = [
        *sloped_roof_stamps("gl_roof_terra", 0, 0, 12, 3),
        *wall_block_stamps("jp_wall_stucco", 0, 3, 6, 12),
        # Warm cheerful playroom windows + school clock
        *row_windows("jp_win_casement_lit", [1, 2, 3, 8, 9, 10], 3),
        p("m010_prop_school_clock_2x1", 5, 3),
        # Colorful striped awnings above ground play-porch windows
        p("jp_awning_red_2x1", 1, 4),
        p("jp_awning_green_2x1", 9, 4),
        *row_windows("jp_win_casement", [4, 7], 4),
        p("jp_sign_horiz_2x1", 5, 4),
        # Ground floor: playroom display windows + wide kindergarten entrance
        p("jp_win_shop_2x1", 1, 5),
        p("m010_door_school_genkan_2x1", 5, 5),
        p("jp_win_shop_2x1", 9, 5),
    ]
    buildings.append({
        "id": "m010_jp_kindergarten",
        "nameKo": "일본 유치원",
        "nameEn": "Japanese Kindergarten (Youchien)",
        "category": "education",
        "style": "jp_school",
        "interior": "school",
        "width": 12,
        "height": 6,
        "doorEvents": [{"x": 5, "y": 5, "w": 2, "h": 1}],
        "tags": ["유치원", "보육원", "어린이집", "학교", "kindergarten", "preschool", "youchien", "education"],
        "stamps": s4,
    })

    # 5. Cram school juku building (8x9)
    s5: list[dict[str, Any]] = [
        deck_macro("jp_deck_conc", 0, 0, 8, 2),
        *wall_block_stamps("jp_wall_tile", 0, 2, 9, 8),
        # Grounded rooftop billboard & AC condensers on y=0..1
        p("jp_prop_billboard_2x1", 1, 0),
        p("jp_prop_hvac", 5, 0),
        p("jp_prop_antenna", 6, 0),
        # Multi-story vertical Tokyo juku with glowing evening study windows & vertical blade signs
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5], 2),
        *row_windows("jp_win_casement_lit", [1, 2, 3, 4, 5], 3),
        *row_windows("jp_win_casement_lit", [1, 2, 3, 4, 5], 4),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5], 5),
        *row_windows("jp_win_casement_lit", [1, 2, 3, 4, 5], 6),
        p("jp_sign_neon_v2_1x2", 6, 2),
        p("jp_sign_neon_v_1x2", 6, 4),
        p("jp_sign_horiz_2x1", 2, 7),
        p("jp_sign_horiz_2x1", 4, 7),
        # Ground floor: glass automatic entrance + display window + vending machine
        p("jp_prop_vending_1x1", 1, 8),
        p("jp_door_konbini_2x1", 2, 8),
        p("jp_win_shop_2x1", 5, 8),
    ]
    buildings.append({
        "id": "m010_jp_cram_school",
        "nameKo": "일본 입시 학원",
        "nameEn": "Cram School Building (Juku)",
        "category": "education",
        "style": "jp_commercial",
        "interior": "school",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "tags": ["학원", "입시학원", "주쿠", "교육", "cram-school", "juku", "academy", "education"],
        "stamps": s5,
    })

    # 6. University science lab (14x10) — asymmetric stepped tower + right solar terrace
    s6: list[dict[str, Any]] = [
        # Wide lower podium first (x=0..13, roof y=5..6, walls y=7..9)
        deck_macro("jp_deck_conc", 0, 5, 14, 2),
        *wall_block_stamps("gl_wall_civic_white", 0, 7, 10, 14),
        # Upper glass-and-steel science tower overlapping left/center (x=0..9, roof y=0..1, walls y=2..6)
        deck_macro("jp_deck_metal", 0, 0, 10, 2),
        *wall_block_stamps("jp_wall_glass", 0, 2, 7, 10, include_gf=False),
        # Grounded rooftop laboratory chillers, satellite dish, and solar panels
        p("gl_prop_cooling_tower_2x2", 1, 0),
        p("jp_prop_hvac", 4, 0),
        p("jp_prop_hvac", 5, 0),
        p("gl_prop_sat_dish", 7, 0),
        p("jp_prop_antenna", 8, 0),
        p("jp_prop_solar_2x1", 11, 5),
        # Upper tower ribbon lab windows (seamless down to podium)
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 2),
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 3),
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 4),
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 5),
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 6),
        # Podium research facade windows
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 8, 9, 10, 11, 12], 7),
        *row_windows("jp_win_casement_lit", [1, 2, 3, 10, 11, 12], 8),
        p("gl_sign_civic_2x1", 6, 8),
        # Ground floor: glass lab atrium entrance + service loading shutter
        p("jp_win_shop_2x1", 1, 9),
        p("gl_door_terminal_2x1", 6, 9),
        p("jp_door_shutter_2x1", 11, 9),
        p("jp_prop_vending_1x1", 4, 9),
    ]
    buildings.append({
        "id": "m010_jp_univ_science_lab",
        "nameKo": "대학교 이공학 연구동",
        "nameEn": "University Science & Engineering Lab",
        "category": "education",
        "style": "jp_modern",
        "interior": "lab",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["대학교", "연구동", "실험실", "과학관", "university", "science-lab", "laboratory", "campus"],
        "stamps": s6,
    })

    # 7. University lecture hall (14x8)
    s7: list[dict[str, Any]] = [
        *sloped_roof_stamps("jp_roof_copper", 0, 0, 14, 3),
        *wall_block_stamps("gl_wall_sandstone", 0, 3, 8, 14),
        # Iconic university clock + arched auditorium windows
        p("m010_prop_school_clock_2x1", 6, 3),
        *row_windows("gl_win_arched", [1, 2, 4, 9, 11, 12], 3),
        *row_windows("gl_win_arched", [1, 2, 4, 6, 7, 9, 11, 12], 4),
        *row_windows("jp_win_casement_lit", [1, 2, 4, 9, 11, 12], 5),
        p("gl_sign_civic_2x1", 6, 5),
        *row_windows("jp_win_casement", [1, 2, 11, 12], 6),
        # Ground floor: grand double civic portals
        *row_windows("gl_win_arched", [1, 2, 11, 12], 7),
        p("gl_door_civic_2x1", 4, 7),
        p("gl_door_civic_2x1", 8, 7),
    ]
    buildings.append({
        "id": "m010_jp_univ_lecture_hall",
        "nameKo": "대학교 대강당",
        "nameEn": "University Lecture Hall (Koudou)",
        "category": "education",
        "style": "jp_classic",
        "interior": "auditorium",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["대학교", "강당", "강의동", "캠퍼스", "university", "lecture-hall", "auditorium", "koudou"],
        "stamps": s7,
    })

    # 8. Brick university library (12x8)
    s8: list[dict[str, Any]] = [
        *sloped_roof_stamps("jp_roof_kawara", 0, 0, 12, 3),
        *wall_block_stamps("jp_wall_brick", 0, 3, 8, 12),
        # Historic Akarenga university library arched reading windows + clock
        p("m010_prop_school_clock_2x1", 5, 3),
        *row_windows("gl_win_arched", [1, 2, 3, 8, 9, 10], 3),
        *row_windows("gl_win_arched", [1, 2, 3, 5, 6, 8, 9, 10], 4),
        *row_windows("jp_win_casement_lit", [1, 2, 3, 8, 9, 10], 5),
        p("gl_sign_civic_2x1", 5, 5),
        *row_windows("jp_win_casement_lit", [1, 3, 8, 10], 6),
        # Ground floor: classic arched entrance + flanking reading windows
        *row_windows("gl_win_arched", [1, 2, 9, 10], 7),
        p("gl_door_civic_2x1", 5, 7),
    ]
    buildings.append({
        "id": "m010_jp_univ_brick_library",
        "nameKo": "대학교 적벽돌 도서관",
        "nameEn": "Meiji Brick University Library",
        "category": "education",
        "style": "jp_brick",
        "interior": "library",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["대학교", "도서관", "적벽돌", "메이지", "university", "library", "brick", "akarenga"],
        "stamps": s8,
    })

    # 9. City ward office kuyakusho (14x10)
    s9: list[dict[str, Any]] = [
        deck_macro("jp_deck_conc", 0, 0, 14, 3),
        *wall_block_stamps("jp_wall_tile", 0, 3, 9, 14, include_gf=False),
        *wall_block_stamps("gl_wall_civic_white", 0, 9, 10, 14, include_gf=True),
        # Grounded rooftop penthouse, solar panels, HVAC, antenna on y=0..2
        p("jp_prop_penthouse_2x2", 2, 0),
        p("jp_prop_solar_2x1", 6, 0),
        p("jp_prop_solar_2x1", 9, 0),
        p("jp_prop_antenna", 12, 0),
        p("jp_prop_hvac", 5, 1),
        p("jp_prop_hvac", 11, 1),
        # Ordered municipal office ribbon window grid (y=3..7)
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 3),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 4),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 5),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 6),
        *row_windows("jp_win_casement_lit", [1, 2, 3, 4, 9, 10, 11, 12], 7),
        p("gl_sign_civic_2x1", 6, 7),
        *row_windows("jp_win_ribbon", [1, 2, 3, 10, 11, 12], 8),
        p("jp_sign_horiz_2x1", 6, 8),
        # Ground floor: wide municipal lobby + twin civic/terminal entrances
        p("jp_win_shop_2x1", 1, 9),
        p("gl_door_civic_2x1", 4, 9),
        p("gl_door_terminal_2x1", 8, 9),
        p("jp_win_shop_2x1", 11, 9),
    ]
    buildings.append({
        "id": "m010_jp_ward_office",
        "nameKo": "일본 구청 (쿠야쿠쇼)",
        "nameEn": "Japanese City Ward Office (Kuyakusho)",
        "category": "civic",
        "style": "jp_civic",
        "interior": "office",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 4, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["구청", "관공서", "쿠야쿠쇼", "행정", "ward-office", "kuyakusho", "civic", "municipal"],
        "stamps": s9,
    })

    # 10. Municipal city hall (16x12) — monumental stepped tower + twin rooftop garden wings
    s10: list[dict[str, Any]] = [
        # Wide civic podium (x=0..15, green roof wings y=6..7, walls y=8..11)
        deck_macro("jp_deck_garden", 0, 6, 16, 2),
        *wall_block_stamps("gl_wall_civic_white", 0, 8, 12, 16),
        # Central glass-and-concrete municipal tower (x=4..11, roof y=0..2, walls y=3..7)
        deck_macro("jp_deck_conc", 4, 0, 8, 3),
        *wall_block_stamps("jp_wall_glass", 4, 3, 8, 8, include_gf=False),
        # Grounded rooftop penthouse, antenna, dish on tower roof (x=4..11, y=0..2)
        p("jp_prop_penthouse_2x2", 5, 0),
        p("gl_prop_sat_dish", 8, 0),
        p("jp_prop_antenna", 10, 0),
        p("jp_prop_hvac", 9, 1),
        p("m010_prop_school_clock_2x1", 7, 2),
        # Tower curtain-wall ribbon windows (x=5..10, y=3..7, seamless to podium)
        *row_windows("gl_win_ribbon", [5, 6, 7, 8, 9, 10], 3),
        *row_windows("gl_win_ribbon", [5, 6, 7, 8, 9, 10], 4),
        *row_windows("gl_win_ribbon", [5, 6, 7, 8, 9, 10], 5),
        *row_windows("gl_win_ribbon", [5, 6, 7, 8, 9, 10], 6),
        *row_windows("gl_win_ribbon", [5, 6, 7, 8, 9, 10], 7),
        # Wide podium council chambers & public counter floors (y=8..10)
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], 8),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 10, 11, 12, 13, 14], 9),
        p("gl_sign_civic_2x1", 7, 9),
        *row_windows("jp_win_casement_lit", [1, 2, 3, 4, 11, 12, 13, 14], 10),
        # Ground floor: grand twin civic entrances + display concourse
        p("jp_win_shop_2x1", 1, 11),
        p("gl_door_civic_2x1", 5, 11),
        p("gl_door_civic_2x1", 9, 11),
        p("jp_win_shop_2x1", 13, 11),
    ]
    buildings.append({
        "id": "m010_jp_city_hall",
        "nameKo": "일본 시청사 본관",
        "nameEn": "Municipal City Hall (Shiyakusho)",
        "category": "civic",
        "style": "jp_civic",
        "interior": "office",
        "width": 16,
        "height": 12,
        "doorEvents": [
            {"x": 5, "y": 11, "w": 2, "h": 1},
            {"x": 9, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["시청", "시청사", "관공서", "시야쿠쇼", "city-hall", "shiyakusho", "civic", "municipal", "landmark"],
        "stamps": s10,
    })

    # 11. Prefectural courthouse (14x9)
    s11: list[dict[str, Any]] = [
        deck_macro("gl_deck_conc", 0, 0, 14, 3),
        *wall_block_stamps("gl_wall_sandstone", 0, 3, 9, 14),
        # Grounded rooftop courtroom skylights & HVAC on y=0..2
        p("gl_prop_skylight_2x1", 4, 1),
        p("gl_prop_skylight_2x1", 8, 1),
        p("jp_prop_hvac", 1, 1),
        p("jp_prop_hvac", 12, 1),
        # Dignified stone facade with upper arched courtroom gallery & judicial offices
        *row_windows("gl_win_arched", [1, 2, 4, 6, 7, 9, 11, 12], 3),
        *row_windows("gl_win_arched", [1, 2, 4, 6, 7, 9, 11, 12], 4),
        *row_windows("jp_win_casement", [1, 2, 4, 9, 11, 12], 5),
        p("gl_sign_civic_2x1", 6, 5),
        *row_windows("jp_win_casement", [1, 2, 4, 9, 11, 12], 6),
        *row_windows("jp_win_casement_lit", [1, 2, 11, 12], 7),
        # Ground floor: imposing central civic court portal + symmetrical flanking windows
        *row_windows("gl_win_arched", [1, 2, 4, 9, 11, 12], 8),
        p("gl_door_civic_2x1", 6, 8),
    ]
    buildings.append({
        "id": "m010_jp_courthouse",
        "nameKo": "지방재판소",
        "nameEn": "Prefectural Courthouse (Saibansho)",
        "category": "civic",
        "style": "jp_civic",
        "interior": "court",
        "width": 14,
        "height": 9,
        "doorEvents": [{"x": 6, "y": 8, "w": 2, "h": 1}],
        "tags": ["법원", "재판소", "관공서", "사법", "courthouse", "saibansho", "court", "civic"],
        "stamps": s11,
    })

    # 12. General hospital tower with helipad (16x13) — flagship medical landmark
    s12: list[dict[str, Any]] = [
        # Wide lower clinical podium (x=0..15, roof y=8..9, walls y=10..12)
        deck_macro("jp_deck_conc", 0, 8, 16, 2),
        *wall_block_stamps("gl_wall_civic_white", 0, 10, 13, 16),
        # Tall main hospital inpatient tower (x=2..13, roof y=0..2, walls y=3..9)
        deck_macro("jp_deck_conc", 2, 0, 12, 3),
        *wall_block_stamps("gl_wall_civic_white", 2, 3, 10, 12, include_gf=False),
        # Rooftop medical helipad (3x3 at x=6..8, y=0..2 — 100% on solid 3-row tower deck!)
        p("gl_prop_helipad_3x3", 6, 0),
        p("jp_prop_penthouse_2x2", 3, 0),
        p("jp_prop_hvac", 10, 0),
        p("jp_prop_hvac", 11, 0),
        p("jp_prop_antenna", 12, 0),
        p("jp_prop_tank", 10, 1),
        # Tower inpatient ward windows (y=3..8) + hospital cross badges
        p("gl_sign_hospital_1x1", 7, 3),
        p("gl_sign_hospital_1x1", 8, 3),
        *row_windows("jp_win_ribbon", [3, 4, 5, 6, 9, 10, 11, 12], 3),
        *row_windows("jp_win_ribbon", [3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 4),
        *row_windows("jp_win_ribbon", [3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 5),
        *row_windows("jp_win_casement_lit", [3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 6),
        *row_windows("jp_win_ribbon", [3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 7),
        *row_windows("jp_win_ribbon", [3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 8),
        # Podium outpatient & emergency signage band (y=10..11)
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 10, 11, 12, 13, 14], 10),
        p("m010_sign_clinic_cross_2x1", 7, 10),
        *row_windows("jp_win_casement_lit", [1, 2, 4, 5, 10, 11, 13, 14], 11),
        p("gl_sign_hospital_1x1", 3, 11),
        p("gl_sign_hospital_1x1", 12, 11),
        # Ground floor: emergency ambulance bay (left) + main hospital lobby (center) + outpatient pharmacy glass
        p("m010_door_emergency_2x1", 2, 12),
        p("gl_door_terminal_2x1", 7, 12),
        p("jp_win_shop_2x1", 11, 12),
        p("jp_prop_vending_1x1", 14, 12),
    ]
    buildings.append({
        "id": "m010_jp_general_hospital",
        "nameKo": "종합병원 본관",
        "nameEn": "General Hospital Tower with Helipad",
        "category": "medical",
        "style": "jp_medical",
        "interior": "hospital",
        "width": 16,
        "height": 13,
        "doorEvents": [
            {"x": 2, "y": 12, "w": 2, "h": 1},
            {"x": 7, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["병원", "종합병원", "응급실", "헬리패드", "의료", "hospital", "general-hospital", "helipad", "emergency", "medical"],
        "stamps": s12,
    })

    # 13. Neighborhood dental clinic (7x6)
    s13: list[dict[str, Any]] = [
        deck_macro("jp_deck_conc", 0, 0, 7, 2),
        *wall_block_stamps("gl_wall_civic_white", 0, 2, 6, 7),
        # Grounded rooftop AC & small water tank on y=0..1
        p("jp_prop_hvac", 1, 0),
        p("jp_prop_tank", 5, 0),
        # Clean bright 2F dental treatment rooms + teal awning + clinic cross sign
        *row_windows("jp_win_casement_lit", [1, 2, 4, 5], 2),
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5], 3),
        p("m010_sign_clinic_cross_2x1", 1, 4),
        p("gl_awning_teal_2x1", 4, 4),
        # Ground floor: bright glass clinic door + reception window
        p("jp_door_konbini_2x1", 1, 5),
        p("jp_win_shop_2x1", 4, 5),
    ]
    buildings.append({
        "id": "m010_jp_dental_clinic",
        "nameKo": "동네 치과 의원",
        "nameEn": "Neighborhood Dental Clinic (Shika)",
        "category": "medical",
        "style": "jp_medical",
        "interior": "clinic",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["치과", "의원", "병원", "클리닉", "dental", "clinic", "shika", "medical"],
        "stamps": s13,
    })

    # 14. Internal medicine clinic (8x7)
    s14: list[dict[str, Any]] = [
        *sloped_roof_stamps("jp_roof_blue", 0, 0, 8, 3),
        *wall_block_stamps("jp_wall_stucco", 0, 3, 7, 8),
        # Warm residential-area Japanese naika clinic with glazed blue roof
        *row_windows("jp_win_casement", [1, 2, 5, 6], 3),
        p("gl_sign_hospital_1x1", 3, 3),
        *row_windows("jp_win_casement_lit", [1, 2, 5, 6], 4),
        p("m010_sign_clinic_cross_2x1", 3, 4),
        p("gl_awning_blue_2x1", 2, 5),
        p("jp_win_casement", 5, 5),
        p("jp_win_casement", 6, 5),
        # Ground floor: sliding automatic door + waiting-room window + vending machine
        p("jp_prop_vending_1x1", 1, 6),
        p("jp_door_konbini_2x1", 2, 6),
        p("jp_win_shop_2x1", 5, 6),
    ]
    buildings.append({
        "id": "m010_jp_internal_clinic",
        "nameKo": "내과 의원",
        "nameEn": "Internal Medicine Clinic (Naika)",
        "category": "medical",
        "style": "jp_medical",
        "interior": "clinic",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["내과", "의원", "동네병원", "클리닉", "clinic", "internal-medicine", "naika", "medical"],
        "stamps": s14,
    })

    # 15. Maternity clinic (10x7)
    s15: list[dict[str, Any]] = [
        deck_macro("jp_deck_garden", 0, 0, 10, 2),
        *wall_block_stamps("jp_wall_stucco", 0, 2, 7, 10),
        # Healing rooftop garden with skylight & HVAC on y=0..1
        p("gl_prop_skylight_2x1", 4, 0),
        p("jp_prop_hvac", 1, 0),
        p("jp_prop_hvac", 8, 0),
        # Warm patient ward balconies + gentle lit rooms
        *row_windows("jp_win_balc", [1, 2, 3, 6, 7, 8], 2),
        *row_windows("jp_win_casement_lit", [4, 5], 2),
        *row_windows("jp_win_casement_lit", [1, 2, 7, 8], 3),
        p("m010_sign_clinic_cross_2x1", 4, 3),
        *row_windows("jp_win_casement", [1, 2, 7, 8], 4),
        p("jp_awning_red_2x1", 4, 5),
        *row_windows("jp_win_casement", [1, 8], 5),
        # Ground floor: main welcoming entrance + after-hours emergency access
        p("m010_door_emergency_2x1", 1, 6),
        p("jp_door_konbini_2x1", 4, 6),
        p("jp_win_shop_2x1", 7, 6),
    ]
    buildings.append({
        "id": "m010_jp_maternity_clinic",
        "nameKo": "산부인과 병원",
        "nameEn": "Maternity Clinic (Sanfujinka)",
        "category": "medical",
        "style": "jp_medical",
        "interior": "clinic",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["산부인과", "여성병원", "병원", "클리닉", "maternity", "clinic", "sanfujinka", "medical"],
        "stamps": s15,
    })

    # 16. Veterinary clinic (6x6)
    s16: list[dict[str, Any]] = [
        *sloped_roof_stamps("gl_roof_teal", 0, 0, 6, 3),
        *wall_block_stamps("jp_wall_machiya", 0, 3, 6, 6),
        # Cozy neighborhood pet hospital with teal roof & cedar/plaster walls
        *row_windows("jp_win_casement_lit", [1, 4], 3),
        p("m010_sign_clinic_cross_2x1", 2, 3),
        p("jp_awning_green_2x1", 1, 4),
        p("jp_win_casement", 4, 4),
        # Ground floor: wood sliding entry + pet-view window
        p("jp_door_sliding_1x1", 1, 5),
        p("jp_win_shop_2x1", 3, 5),
    ]
    buildings.append({
        "id": "m010_jp_vet_clinic",
        "nameKo": "동물병원",
        "nameEn": "Veterinary Clinic (Doubutsu Byouin)",
        "category": "medical",
        "style": "jp_medical",
        "interior": "clinic",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["동물병원", "수의사", "병원", "클리닉", "veterinary", "vet-clinic", "animal-hospital", "medical"],
        "stamps": s16,
    })

    # 17. Public library (12x8)
    s17: list[dict[str, Any]] = [
        deck_macro("jp_deck_garden", 0, 0, 12, 3),
        *wall_block_stamps("jp_wall_glass", 0, 3, 6, 12, include_gf=False),
        *wall_block_stamps("jp_wall_brick", 0, 6, 8, 12, include_gf=True),
        # Green reading roof with twin atrium skylights & solar array on y=0..2
        p("gl_prop_skylight_2x1", 2, 1),
        p("gl_prop_skylight_2x1", 8, 1),
        p("jp_prop_solar_2x1", 5, 0),
        p("jp_prop_hvac", 1, 0),
        # Bright glass reading hall upper floors (y=3..5)
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 3),
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 4),
        *row_windows("jp_win_casement_lit", [1, 2, 3, 4, 7, 8, 9, 10], 5),
        p("gl_sign_civic_2x1", 5, 5),
        # Brick lower reading gallery & transparent concourse
        *row_windows("gl_win_arched", [1, 2, 3, 8, 9, 10], 6),
        p("jp_win_shop_2x1", 1, 7),
        p("gl_door_terminal_2x1", 5, 7),
        p("jp_win_shop_2x1", 9, 7),
    ]
    buildings.append({
        "id": "m010_jp_public_library",
        "nameKo": "시립 도서관",
        "nameEn": "Municipal Public Library (Toshokan)",
        "category": "civic",
        "style": "jp_modern",
        "interior": "library",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["도서관", "시립도서관", "공공도서관", "문화시설", "library", "public-library", "toshokan", "civic"],
        "stamps": s17,
    })

    # 18. Civic sports arena (16x9)
    s18: list[dict[str, Any]] = [
        deck_macro("jp_deck_metal", 0, 0, 16, 3),
        *wall_block_stamps("gl_wall_industrial", 0, 3, 7, 16, include_gf=False),
        *wall_block_stamps("gl_wall_civic_white", 0, 7, 9, 16, include_gf=True),
        # Large standing-seam metal arena roof with cooling tower, twin skylights, solar arrays
        p("gl_prop_cooling_tower_2x2", 1, 0),
        p("gl_prop_skylight_2x1", 5, 1),
        p("gl_prop_skylight_2x1", 9, 1),
        p("jp_prop_solar_2x1", 5, 0),
        p("jp_prop_solar_2x1", 9, 0),
        p("jp_prop_hvac", 13, 0),
        p("jp_prop_hvac", 14, 0),
        p("jp_prop_antenna", 14, 1),
        # Upper arena clerestory ribbon & structural factory glass bays
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], 3),
        p("gl_win_factory_2x1", 1, 5),
        p("gl_win_factory_2x1", 4, 5),
        p("gl_win_factory_2x1", 10, 5),
        p("gl_win_factory_2x1", 13, 5),
        p("gl_sign_civic_2x1", 7, 5),
        # Concourse glass level
        *row_windows("jp_win_ribbon", [1, 2, 3, 4, 5, 10, 11, 12, 13, 14], 7),
        p("jp_sign_horiz_2x1", 7, 7),
        # Ground floor: wide twin spectator portals + ticket windows + vending machines
        p("jp_prop_vending_1x1", 1, 8),
        p("jp_win_shop_2x1", 2, 8),
        p("gl_door_terminal_2x1", 5, 8),
        p("gl_door_terminal_2x1", 9, 8),
        p("jp_win_shop_2x1", 12, 8),
        p("jp_prop_vending_1x1", 14, 8),
    ]
    buildings.append({
        "id": "m010_jp_civic_arena",
        "nameKo": "시민 체육관 아레나",
        "nameEn": "Civic Sports Arena (Shimin Taiikukan)",
        "category": "civic",
        "style": "jp_modern",
        "interior": "arena",
        "width": 16,
        "height": 9,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["체육관", "아레나", "스포츠센터", "시민회관", "sports-arena", "gym", "stadium", "civic"],
        "stamps": s18,
    })

    # 19. Senior welfare center (10x7)
    s19: list[dict[str, Any]] = [
        *sloped_roof_stamps("jp_roof_kawara", 0, 0, 10, 3),
        *wall_block_stamps("jp_wall_machiya", 0, 3, 5, 10, include_gf=False),
        *wall_block_stamps("jp_wall_stucco", 0, 5, 7, 10, include_gf=True),
        # Serene Japanese community & senior care center with shoji & veranda balconies
        *row_windows("jp_win_shoji", [1, 2, 7, 8], 3),
        *row_windows("jp_win_balc", [3, 4, 5, 6], 3),
        *row_windows("jp_win_casement_lit", [1, 2, 7, 8], 4),
        p("m010_sign_clinic_cross_2x1", 4, 4),
        p("jp_awning_green_2x1", 4, 5),
        *row_windows("jp_win_shoji", [1, 2, 7, 8], 5),
        # Ground floor: wide barrier-free automatic sliding entrance + lounge window + vending machine
        p("jp_win_shop_2x1", 1, 6),
        p("jp_door_konbini_2x1", 4, 6),
        p("jp_win_casement_lit", 7, 6),
        p("jp_prop_vending_1x1", 8, 6),
    ]
    buildings.append({
        "id": "m010_jp_senior_welfare",
        "nameKo": "노인 복지관",
        "nameEn": "Senior Welfare & Community Center",
        "category": "civic",
        "style": "jp_traditional_modern",
        "interior": "community",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["복지관", "노인복지관", "주민센터", "요양원", "welfare-center", "senior-center", "community", "civic"],
        "stamps": s19,
    })

    # 20. Science planetarium hall (12x9) — geodesic planetarium dome crown
    s20: list[dict[str, Any]] = [
        deck_macro("gl_deck_steel", 0, 0, 12, 3),
        *wall_block_stamps("jp_wall_glass", 0, 3, 7, 12, include_gf=False),
        *wall_block_stamps("gl_wall_civic_white", 0, 7, 9, 12, include_gf=True),
        # Bespoke 4x2 geodesic planetarium dome firmly grounded on solid 3-row steel deck (x=4..7, y=0..1)
        p("m010_crown_planetarium_dome_4x2", 4, 0),
        p("jp_prop_solar_2x1", 1, 1),
        p("gl_prop_sat_dish", 9, 1),
        p("jp_prop_antenna", 10, 1),
        # Sleek science exhibit glass curtain levels (y=3..6)
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 3),
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 4),
        *row_windows("gl_win_ribbon", [1, 2, 3, 8, 9, 10], 5),
        p("gl_sign_civic_2x1", 5, 5),
        *row_windows("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 6),
        *row_windows("jp_win_ribbon", [1, 2, 3, 8, 9, 10], 7),
        p("jp_sign_horiz_2x1", 5, 7),
        # Ground floor: science museum lobby entrance + exhibit showcase windows
        p("jp_win_shop_2x1", 1, 8),
        p("gl_door_terminal_2x1", 5, 8),
        p("jp_win_shop_2x1", 9, 8),
    ]
    buildings.append({
        "id": "m010_jp_planetarium",
        "nameKo": "과학관 플라네타리움",
        "nameEn": "Science Museum & Planetarium Hall",
        "category": "civic",
        "style": "jp_modern",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["과학관", "플라네타리움", "천문관", "박물관", "planetarium", "science-museum", "dome", "civic"],
        "stamps": s20,
    })

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] Built & verified {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
