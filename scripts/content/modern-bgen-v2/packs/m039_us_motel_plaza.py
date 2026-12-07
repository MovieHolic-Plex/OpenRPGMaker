"""Pack `m039_us_motel_plaza` — American Strip Malls, Cinemas, Supermarkets & Commercial Plazas (20 Buildings).

Authors 6 bespoke signature hero parts (`m039_*`) into
`tiledata/modern-city/global2000/packs/m039_us_motel_plaza/parts/` and compiles
20 distinct 3/4 top-down American commercial plaza, cinema, supermarket, hotel,
and retail buildings (widths 6..15, heights 5..11) into
`tiledata/modern-city/global2000/packs/m039_us_motel_plaza/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop equipment strictly placed on solid roof deck cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m039_us_motel_plaza.py
"""
from __future__ import annotations

from collections import deque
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

PACK_ID = "m039_us_motel_plaza"
PACK_CODE = "m039"
REGION = "us"
PACK_TITLE = "미국 쇼핑플라자·극장·마트 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Drawing Helpers & Single-Component Sanity Check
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
# 6 Bespoke Signature Hero Parts (`m039_*`)
# ---------------------------------------------------------------------------

def _make_m039_sign_cinema_marquee_3x1() -> Image.Image:
    """48x16 Classic American Art Deco movie theater cantilevered marquee with chasing bulbs."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    br_lo, br_mid, br_hi = rc("orange", 2), rc("yellow", 3), rc("yellow", 5)
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    st_out, st_mid = rc("steel", 0), rc("steel", 2)
    ink_lo = rc("ink", 1)

    # Stepped Art Deco ruby & gold crown crest (x=14..34, y=0..2)
    _fill(im, 16, 0, 32, 1, rd_out)
    _fill(im, 14, 1, 34, 3, rd_out)
    _fill(im, 17, 1, 31, 2, br_hi)
    _fill(im, 15, 2, 33, 3, rd_hi)
    _fill(im, 21, 0, 27, 2, br_hi)
    _set(im, 23, 0, cr_hi)
    _set(im, 24, 0, cr_hi)

    # Outer cantilevered crimson & brass marquee housing (x=1..47, y=2..14)
    _fill(im, 1, 2, 47, 14, rd_out)
    _fill(im, 2, 3, 46, 13, rd_mid)
    _fill(im, 2, 3, 46, 4, rd_hi)
    _fill(im, 2, 12, 46, 13, rd_dk)

    # Chasing warm-gold marquee border bulbs along top & bottom edges (y=3 and y=12)
    for bx in range(3, 45, 2):
        _set(im, bx, 3, br_hi if (bx // 2) % 2 == 0 else br_mid)
        _set(im, bx, 12, br_hi if (bx // 2) % 2 == 1 else br_mid)
    for by in (5, 7, 9, 11):
        _set(im, 2, by, br_hi)
        _set(im, 45, by, br_hi)

    # Glowing cream backlit letterboard panel (x=4..44, y=4..12)
    _fill(im, 4, 4, 44, 12, br_lo)
    _fill(im, 5, 5, 43, 11, cr_hi)
    _fill(im, 5, 5, 43, 6, cr_mid)
    # Horizontal letter-track grooves
    _fill(im, 5, 8, 43, 9, cr_lo)
    # Abstract crisp marquee movie-title glyph bars (no real brand text)
    for gx, gw in ((7, 3), (11, 4), (16, 2), (20, 4), (25, 3), (29, 4), (34, 3), (38, 3)):
        _fill(im, gx, 6, gx + gw, 8, rd_out)
    for gx, gw in ((9, 4), (14, 3), (19, 5), (26, 3), (31, 4), (36, 3)):
        _fill(im, gx, 9, gx + gw, 11, ink_lo)

    # Underside cantilevered steel soffit & drop shadow (y=13..15)
    _fill(im, 2, 13, 46, 14, st_mid)
    _fill(im, 3, 14, 45, 15, st_out)
    return im


def _make_m039_sign_stripmall_fascia_3x1() -> Image.Image:
    """48x16 Suburban American strip-mall illuminated channel-letter fascia signband."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("coolwhite", 5)
    nv_out, nv_dk, nv_mid, nv_hi = rc("navy", 0), rc("navy", 1), rc("navy", 2), rc("navy", 4)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    wh_hi, yl_hi = rc("white", 6), rc("yellow", 5)

    # Top anodized aluminum fascia cornice & mounting brackets (y=1..3)
    _fill(im, 6, 1, 9, 3, st_out)
    _fill(im, 39, 1, 42, 3, st_out)
    _fill(im, 1, 2, 47, 14, st_out)
    _fill(im, 2, 3, 46, 4, st_hi)
    _fill(im, 2, 4, 46, 13, nv_dk)
    _fill(im, 2, 4, 46, 5, nv_hi)

    # Left bright coral-red & teal retail plaza emblem block (x=3..11, y=5..12)
    _fill(im, 3, 5, 11, 12, rd_mid)
    _fill(im, 3, 5, 11, 6, rd_hi)
    _fill(im, 5, 7, 9, 10, wh_hi)
    _fill(im, 6, 8, 8, 9, tl_mid)

    # Accent vertical teal light bar separating emblem from lettering (x=12..13)
    _fill(im, 12, 5, 13, 12, tl_hi)

    # Illuminated channel-letter rhythm on deep navy backing (x=15..44, y=6..11)
    _fill(im, 14, 5, 45, 12, nv_mid)
    for gx, gw, col in (
        (15, 3, wh_hi), (19, 3, wh_hi), (23, 2, yl_hi), (26, 3, wh_hi),
        (30, 3, wh_hi), (34, 3, yl_hi), (38, 3, wh_hi), (42, 2, tl_hi),
    ):
        _fill(im, gx, 6, gx + gw, 10, col)
        if gw >= 3:
            _set(im, gx + 1, 8, nv_dk)
    # Crisp glowing underline strip (y=11)
    _fill(im, 15, 11, 44, 12, rd_hi)

    # Lower aluminum fascia lip & subtle cast shadow (y=12..15)
    _fill(im, 2, 12, 46, 13, st_mid)
    _fill(im, 2, 13, 46, 14, st_lo)
    _fill(im, 3, 14, 45, 15, nv_out)
    return im


def _make_m039_door_supermarket_glass_2x1() -> Image.Image:
    """32x16 Suburban big-box supermarket automatic sliding glass entrance with cart bollards."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("coolwhite", 5)
    gn_out, gn_mid, gn_hi = rc("green", 0), rc("green", 3), rc("green", 4)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    yl_hi = rc("yellow", 5)

    # Architectural steel canopy header with fresh-market green stripe (y=0..4)
    _fill(im, 1, 0, 31, 1, st_out)
    _fill(im, 1, 1, 31, 4, st_hi)
    _fill(im, 2, 2, 30, 3, gn_hi)
    _fill(im, 2, 3, 30, 4, gn_mid)
    _fill(im, 1, 4, 31, 5, gn_out)

    # Brushed aluminum vestibule outer frame (x=2..30, y=4..15)
    _fill(im, 2, 4, 30, 15, st_out)
    _fill(im, 3, 5, 29, 14, st_mid)
    _fill(im, 3, 5, 5, 14, st_hi)
    _fill(im, 27, 5, 29, 14, st_lo)

    # Automatic sensor bar centered above doors (x=12..20, y=5)
    _fill(im, 12, 5, 20, 6, st_out)
    _set(im, 15, 5, yl_hi)
    _set(im, 16, 5, gn_hi)

    # Wide twin sliding glass doors (x=5..15 and x=17..27, y=6..14)
    for dx0, dx1 in ((5, 15), (17, 27)):
        _fill(im, dx0, 6, dx1, 14, gl_mid)
        _fill(im, dx0, 6, dx1, 8, gl_dk)
        # Warm lit grocery interior glimpse behind lower glass
        _fill(im, dx0 + 1, 11, dx1 - 1, 13, rc("cream", 4))
        # Mid-height safety push rail & aluminum transom
        _fill(im, dx0, 10, dx1, 11, st_hi)
        _set(im, dx0 + 2, 8, gl_sp)
        _set(im, dx0 + 3, 7, gl_hi)
    # Center sliding door meeting mullion
    _fill(im, 15, 6, 17, 14, st_hi)
    _fill(im, 16, 6, 17, 14, st_out)

    # Twin red shopping-cart guard bollards flanking threshold (x=2..4 and x=28..30)
    for bx in (2, 28):
        _fill(im, bx, 10, bx + 2, 15, st_out)
        _fill(im, bx, 10, bx + 2, 11, st_hi)
        _fill(im, bx, 11, bx + 2, 14, rd_mid)
        _set(im, bx, 11, rd_hi)

    # Flush pale concrete entrance apron (y=14..15)
    _fill(im, 1, 14, 31, 15, rc("concrete", 5))
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_m039_door_cinema_ticket_2x1() -> Image.Image:
    """32x16 Classic movie theater entrance with central brass ticket booth & twin velvet doors."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out, rd_lo, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    br_lo, br_mid, br_hi = rc("orange", 2), rc("yellow", 3), rc("yellow", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    gr_out, gr_mid = rc("asphalt", 0), rc("asphalt", 2)

    # Stepped brass & crimson lobby lintel with glowing soffit bulbs (y=0..3)
    _fill(im, 1, 0, 31, 1, rd_out)
    _fill(im, 1, 1, 31, 3, rd_mid)
    _fill(im, 2, 1, 30, 2, br_hi)
    for lx in range(3, 30, 4):
        _set(im, lx, 2, cr_hi)
    _fill(im, 1, 3, 31, 4, gr_out)

    # Flanking crimson theater entrance doors (x=2..11 and x=21..30, y=4..14)
    _fill(im, 2, 4, 30, 15, gr_out)
    for dx0, dx1 in ((3, 11), (21, 29)):
        _fill(im, dx0, 4, dx1, 14, rd_lo)
        _fill(im, dx0 + 1, 5, dx1 - 1, 13, rd_mid)
        # Tall vertical brass-framed glass door vision panel
        _fill(im, dx0 + 2, 6, dx1 - 2, 11, gl_dk)
        _fill(im, dx0 + 3, 7, dx1 - 3, 10, gl_mid)
        _set(im, dx0 + 3, 7, gl_hi)
        # Brass push bar
        _fill(im, dx0 + 1, 10, dx1 - 1, 11, br_hi)

    # Central protruding Art Deco brass & glass ticket box-office booth (x=11..21, y=3..14)
    _fill(im, 11, 3, 21, 14, br_lo)
    _fill(im, 12, 3, 20, 4, br_hi)
    # Curved backlit ticket window glass
    _fill(im, 12, 4, 20, 10, br_mid)
    _fill(im, 13, 5, 19, 9, cr_mid)
    _fill(im, 14, 5, 18, 8, br_hi)
    _set(im, 15, 6, cr_hi)
    _set(im, 16, 8, gr_out)  # ticket pass-through speaker/slot
    # Fluted crimson & gold booth counter pedestal (y=10..14)
    _fill(im, 12, 10, 20, 14, rd_hi)
    _fill(im, 13, 11, 19, 14, rd_lo)
    _fill(im, 15, 11, 17, 14, br_mid)

    # Warm cream/terrazzo lobby red-carpet threshold flush at y=14..15
    _fill(im, 2, 14, 30, 15, cr_mid)
    _fill(im, 10, 14, 22, 15, rd_mid)
    _fill(im, 1, 15, 31, 16, gr_out)
    return im


def _make_m039_awning_plaza_canopy_2x1() -> Image.Image:
    """32x16 Modern American plaza / bank cantilevered architectural metal canopy with downlights."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_dk, st_lo, st_mid, st_hi = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("coolwhite", 5),
    )
    br_lo, br_mid, br_hi = rc("stone", 2), rc("cream", 4), rc("cream", 6)
    yl_hi = rc("yellow", 5)

    # Wall-mounted steel ledger beam & tension tie-rods (y=2..4)
    _fill(im, 1, 3, 31, 5, st_out)
    _fill(im, 6, 2, 8, 5, st_out)
    _fill(im, 24, 2, 26, 5, st_out)
    _set(im, 7, 2, st_hi)
    _set(im, 25, 2, st_hi)

    # 3/4 sloped architectural standing-seam metallic deck (y=4..10)
    _fill(im, 1, 4, 31, 11, st_out)
    for y in range(5, 10):
        for x in range(2, 30):
            if (x - 2) % 4 == 0:
                col = st_lo
            elif y == 5:
                col = st_hi
            elif y <= 7:
                col = st_mid
            else:
                col = st_lo
            _set(im, x, y, col)

    # Crisp cream/bronze fascia front edge with recessed warm LED soffit downlights (y=10..13)
    _fill(im, 1, 10, 31, 11, br_hi)
    _fill(im, 1, 11, 31, 12, br_mid)
    _fill(im, 1, 12, 31, 13, br_lo)
    _fill(im, 2, 13, 30, 14, st_dk)
    for lx in (6, 15, 16, 25):
        _set(im, lx, 13, yl_hi)
    _fill(im, 3, 14, 29, 15, st_out)
    return im


def _make_m039_win_mall_display_2x1() -> Image.Image:
    """32x16 American plaza / department-store panoramic display showcase window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    br_out, br_lo, br_mid, br_hi = rc("darkwood", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    rd_mid, bl_mid, yl_hi = rc("red", 3), rc("blue", 4), rc("yellow", 5)

    # Outer bronze-anodized storefront framing (x=1..31, y=1..14)
    _fill(im, 1, 1, 31, 14, br_out)
    _fill(im, 2, 2, 30, 13, br_mid)
    _fill(im, 2, 2, 30, 3, br_hi)

    # Upper transom skylight strip (y=3..5)
    _fill(im, 3, 3, 29, 5, gl_dk)
    _fill(im, 4, 3, 15, 4, gl_hi)
    _fill(im, 17, 3, 28, 4, gl_mid)
    _fill(im, 3, 5, 29, 6, br_lo)

    # Main illuminated showroom bay (x=3..29, y=6..12)
    _fill(im, 3, 6, 29, 12, gl_mid)
    _fill(im, 4, 7, 28, 12, cr_mid)
    # Overhead gallery spotlights (y=6..7)
    for sx in (7, 15, 24):
        _fill(im, sx, 6, sx + 2, 7, yl_hi)
        _set(im, sx, 7, cr_hi)
    # Stylized display merchandise silhouettes (apparel/home accents)
    _fill(im, 6, 8, 9, 12, rd_mid)
    _set(im, 7, 8, cr_hi)
    _fill(im, 12, 9, 15, 12, bl_mid)
    _fill(im, 19, 8, 22, 12, rc("teal", 3))
    _fill(im, 24, 9, 27, 12, rc("orange", 3))
    # Crisp vertical center aluminum mullion & diagonal glass glint
    _fill(im, 15, 3, 17, 13, br_lo)
    _fill(im, 15, 3, 16, 13, br_hi)
    _set(im, 5, 7, gl_sp)
    _set(im, 6, 8, gl_hi)
    _set(im, 18, 7, gl_sp)

    # Projecting architectural stone sill & cast shadow (y=12..15)
    _fill(im, 1, 12, 31, 13, cr_lo)
    _fill(im, 1, 13, 31, 14, br_lo)
    _fill(im, 2, 14, 30, 15, br_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m039_sign_cinema_marquee_3x1": _make_m039_sign_cinema_marquee_3x1(),
        "m039_sign_stripmall_fascia_3x1": _make_m039_sign_stripmall_fascia_3x1(),
        "m039_door_supermarket_glass_2x1": _make_m039_door_supermarket_glass_2x1(),
        "m039_door_cinema_ticket_2x1": _make_m039_door_cinema_ticket_2x1(),
        "m039_awning_plaza_canopy_2x1": _make_m039_awning_plaza_canopy_2x1(),
        "m039_win_mall_display_2x1": _make_m039_win_mall_display_2x1(),
    }
    saved: list[str] = []
    for pid, im in parts.items():
        _check_single_component(im, pid)
        verify_modern_part(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        saved.append(pid)
    return saved


# ---------------------------------------------------------------------------
# Architectural Stamp Helpers (Guaranteed >= 2-row 3/4 Roof Depth)
# ---------------------------------------------------------------------------

def flat_deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"flat_deck requires w>=2, h>=2 (got {w}x{h})"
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
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 2) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped_roof requires rows>=2, w>=2 (got rows={rows}, w={w})"
    out: list[dict[str, Any]] = [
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
    for ry in range(y + 1, y + rows - 1):
        out.append({
            "macro": "wall_span",
            "x": x,
            "y": ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return out


def wall_span(prefix: str, x: int, y: int, w: int, *, gf: bool = False) -> dict[str, Any]:
    assert w >= 2, f"wall_span requires w>=2 (got {w})"
    if gf:
        return {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{prefix}_gf_l",
            "mids": [f"{prefix}_gf_m"],
            "right": f"{prefix}_gf_r",
        }
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{prefix}_l",
        "mids": [f"{prefix}_mA", f"{prefix}_mB"],
        "right": f"{prefix}_r",
    }


def wall_block(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, bottom_gf: bool = True) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        out.append(wall_span(prefix, x, y, w, gf=(bottom_gf and y == y1_excl - 1)))
    return out


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct American Strip Malls, Cinemas, Supermarkets & Commercial Plazas
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Classic Marquee Movie Theater (9x8) — Art Deco stepped auditorium + cantilevered marquee & ticket booth
        {
            "id": "m039_classic_cinema",
            "nameKo": "클래식 마키 영화관",
            "nameEn": "Classic Marquee Movie Theater",
            "category": "commercial",
            "style": "us-artdeco",
            "interior": "cinema",
            "width": 9,
            "height": 8,
            "tags": ["cinema", "theater", "movie", "marquee", "entertainment", "영화관", "극장", "시네마"],
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Left & right recessed brick wings (y=1..3 deck, y=3..8 walls)
                flat_deck("us_deck_tar", 0, 1, 2, 2),
                *wall_block("us_wall_brownstone", 0, 3, 8, 2),
                flat_deck("us_deck_tar", 7, 1, 2, 2),
                *wall_block("us_wall_brownstone", 7, 3, 8, 2),
                # Tall central Art Deco auditorium & marquee bay (y=0..3 deck, y=3..8 walls)
                flat_deck("us_deck_conc", 2, 0, 5, 3),
                st("us_prop_skylight_2x1", 3, 0),
                st("us_prop_hvac", 2, 1),
                st("us_prop_hvac", 5, 1),
                *wall_block("us_wall_artdeco", 2, 3, 8, 5),
                # Upper facade + vertical neon theater blade sign
                st("us_sign_motel_1x2", 1, 3),
                st("us_win_arched", 3, 3),
                st("us_win_arched", 4, 3),
                st("us_win_arched", 5, 3),
                st("us_win_sash_lit", 7, 4),
                # Iconic centered marquee & flanking poster display boxes
                st("m039_sign_cinema_marquee_3x1", 3, 5),
                st("us_awning_red_2x1", 1, 6),
                st("us_awning_red_2x1", 6, 6),
                st("us_win_sash_lit", 1, 7),
                st("us_win_sash_lit", 2, 7),
                st("m039_door_cinema_ticket_2x1", 3, 7),
                st("m039_win_mall_display_2x1", 5, 7),
                st("us_win_sash_lit", 7, 7),
            ],
        },

        # 2. Suburban Big-Box Supermarket (13x7) — Raised central entry pylon, solar roof & dual sliding doors
        {
            "id": "m039_bigbox_supermarket",
            "nameKo": "교외 대형 슈퍼마켓",
            "nameEn": "Suburban Big-Box Supermarket",
            "category": "commercial",
            "style": "us-suburban",
            "interior": "supermarket",
            "width": 13,
            "height": 7,
            "tags": ["supermarket", "grocery", "mart", "bigbox", "슈퍼마켓", "대형마트", "식료품점"],
            "doorEvents": [
                {"x": 5, "y": 6, "w": 2, "h": 1},
                {"x": 10, "y": 6, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left & right flat grocery warehouse wings (y=1..3 deck, y=3..7 walls)
                flat_deck("us_deck_conc", 0, 1, 4, 2),
                st("gl_prop_solar_2x1", 1, 1),
                *wall_block("gl_wall_civic_white", 0, 3, 5, 4, bottom_gf=False),
                *wall_block("us_wall_brownstone", 0, 5, 7, 4),
                flat_deck("us_deck_conc", 9, 1, 4, 2),
                st("gl_prop_solar_2x1", 10, 1),
                *wall_block("gl_wall_civic_white", 9, 3, 5, 4, bottom_gf=False),
                *wall_block("us_wall_brownstone", 9, 5, 7, 4),
                # Raised central supermarket vestibule pylon (y=0..2 deck, y=2..7 walls)
                flat_deck("us_deck_metal", 4, 0, 5, 2),
                st("us_prop_skylight_2x1", 5, 0),
                st("us_prop_hvac", 7, 1),
                *wall_block("gl_wall_civic_white", 4, 2, 5, 5, bottom_gf=False),
                *wall_block("us_wall_artdeco", 4, 5, 7, 5),
                # Commercial fascia, fresh-market green awnings & storefront glass
                st("m039_sign_stripmall_fascia_3x1", 5, 3),
                st("us_win_ribbon", 1, 4),
                st("us_win_ribbon", 2, 4),
                st("us_win_ribbon", 10, 4),
                st("us_win_ribbon", 11, 4),
                st("us_awning_green_2x1", 1, 5),
                st("m039_awning_plaza_canopy_2x1", 5, 5),
                st("us_awning_green_2x1", 10, 5),
                st("m039_win_mall_display_2x1", 1, 6),
                st("us_win_sash_lit", 3, 6),
                st("m039_door_supermarket_glass_2x1", 5, 6),
                st("us_win_shop_2x1", 7, 6),
                st("m039_door_supermarket_glass_2x1", 10, 6),
            ],
        },

        # 3. 3-Bay Strip-Mall Retail Plaza (14x6) — Classic 3-tenant suburban strip mall with stepped center anchor
        {
            "id": "m039_stripmall_3bay",
            "nameKo": "3베이 스트립몰 플라자",
            "nameEn": "3-Bay Strip-Mall Retail Plaza",
            "category": "commercial",
            "style": "us-suburban",
            "interior": "shop",
            "width": 14,
            "height": 6,
            "tags": ["stripmall", "plaza", "retail", "shopping", "스트립몰", "쇼핑플라자", "상가"],
            "doorEvents": [
                {"x": 1, "y": 5, "w": 2, "h": 1},
                {"x": 5, "y": 5, "w": 2, "h": 1},
                {"x": 11, "y": 5, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left & right pitched red-tile retail bays (y=1..3 roof, y=3..6 walls)
                *sloped_roof("us_roof_red", 0, 1, 4, rows=2),
                *wall_block("gl_wall_sandstone", 0, 3, 6, 4),
                *sloped_roof("us_roof_red", 10, 1, 4, rows=2),
                *wall_block("gl_wall_sandstone", 10, 3, 6, 4),
                # Taller central anchor bay (y=0..2 deck, y=2..6 walls)
                flat_deck("us_deck_conc", 4, 0, 6, 2),
                st("us_prop_hvac", 5, 0),
                st("us_prop_skylight_2x1", 7, 0),
                *wall_block("gl_wall_sandstone", 4, 2, 6, 6),
                # 3 distinct tenant signs, awnings & entrances
                st("m039_sign_stripmall_fascia_3x1", 5, 2),
                st("us_sign_diner_2x1", 1, 3),
                st("gl_sign_civic_2x1", 11, 3),
                st("us_awning_blue_2x1", 1, 4),
                st("m039_awning_plaza_canopy_2x1", 5, 4),
                st("m039_awning_plaza_canopy_2x1", 7, 4),
                st("us_awning_red_2x1", 11, 4),
                st("us_door_diner_2x1", 1, 5),
                st("us_win_sash_lit", 3, 5),
                st("m039_door_supermarket_glass_2x1", 5, 5),
                st("m039_win_mall_display_2x1", 7, 5),
                st("us_door_lobby_2x1", 11, 5),
            ],
        },

        # 4. Corner Drugstore & Drive-Thru (9x6) — Brick pharmacy + white drive-thru service canopy annex
        {
            "id": "m039_corner_drugstore",
            "nameKo": "코너 드러그스토어·드라이브스루",
            "nameEn": "Corner Drugstore & Drive-Thru",
            "category": "commercial",
            "style": "us-suburban",
            "interior": "pharmacy",
            "width": 9,
            "height": 6,
            "tags": ["drugstore", "pharmacy", "drivethru", "corner", "드러그스토어", "약국", "드라이브스루"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Main red-brick pharmacy block (x=0..7, y=0..2 deck, y=2..6 walls)
                flat_deck("us_deck_conc", 0, 0, 7, 2),
                st("us_prop_hvac", 1, 0),
                st("us_prop_skylight_2x1", 4, 0),
                *wall_block("us_wall_brownstone", 0, 2, 6, 7),
                # Right drive-thru pharmacy wing (x=7..9, y=1..3 deck, y=3..6 walls)
                flat_deck("us_deck_metal", 7, 1, 2, 2),
                *wall_block("gl_wall_civic_white", 7, 3, 6, 2),
                # Pharmacy emblem, strip fascia & drive-thru window
                st("gl_sign_hospital_1x1", 1, 2),
                st("m039_sign_stripmall_fascia_3x1", 3, 2),
                st("us_awning_red_2x1", 1, 4),
                st("us_awning_red_2x1", 4, 4),
                st("m039_door_supermarket_glass_2x1", 1, 5),
                st("m039_win_mall_display_2x1", 4, 5),
                st("us_win_garage_2x1", 7, 5),
            ],
        },

        # 5. Suburban Fitness & Gym Club (10x7) — 2F blue glass cardio studio over industrial steel lobby
        {
            "id": "m039_fitness_gym_club",
            "nameKo": "교외 피트니스·헬스 클럽",
            "nameEn": "Suburban Fitness & Gym Club",
            "category": "commercial",
            "style": "us-modern",
            "interior": "gym",
            "width": 10,
            "height": 7,
            "tags": ["fitness", "gym", "club", "health", "피트니스", "헬스장", "스포츠클럽"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("us_deck_metal", 0, 0, 10, 2),
                st("gl_prop_solar_2x1", 1, 0),
                st("us_prop_skylight_2x1", 4, 0),
                st("gl_prop_solar_2x1", 7, 0),
                *wall_block("us_wall_glass", 0, 2, 5, 10, bottom_gf=False),
                *wall_block("gl_wall_industrial", 0, 5, 7, 10),
                st("m039_sign_stripmall_fascia_3x1", 3, 2),
                st("us_win_ribbon", 1, 3),
                st("us_win_ribbon", 2, 3),
                st("us_win_ribbon", 3, 3),
                st("us_win_ribbon", 4, 3),
                st("us_win_ribbon", 5, 3),
                st("us_win_ribbon", 6, 3),
                st("us_win_ribbon", 7, 3),
                st("us_win_ribbon", 8, 3),
                st("gl_awning_teal_2x1", 1, 5),
                st("m039_awning_plaza_canopy_2x1", 4, 5),
                st("gl_awning_teal_2x1", 7, 5),
                st("m039_win_mall_display_2x1", 1, 6),
                st("m039_door_supermarket_glass_2x1", 4, 6),
                st("m039_win_mall_display_2x1", 7, 6),
            ],
        },

        # 6. 2F Boutique Hotel (10x8) — Slate-roofed American roadside/plaza boutique motor hotel
        {
            "id": "m039_boutique_hotel_2f",
            "nameKo": "2층 부티크 호텔",
            "nameEn": "2F Boutique Hotel",
            "category": "commercial",
            "style": "us-suburban",
            "interior": "hotel",
            "width": 10,
            "height": 8,
            "tags": ["hotel", "motel", "boutique", "inn", "호텔", "모텔", "부티크호텔", "숙박"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 10, rows=2),
                st("us_prop_chimney", 8, 0),
                *wall_block("us_wall_clapboard", 0, 2, 6, 10, bottom_gf=False),
                *wall_block("us_wall_brownstone", 0, 6, 8, 10),
                st("us_sign_motel_1x2", 0, 2),
                st("us_win_bay_2x1", 2, 3),
                st("us_win_sash_lit", 4, 3),
                st("us_win_sash", 5, 3),
                st("us_win_bay_2x1", 6, 3),
                st("us_win_sash_lit", 8, 3),
                st("us_win_sash", 1, 5),
                st("us_win_sash_lit", 3, 5),
                st("us_win_sash_lit", 6, 5),
                st("us_win_sash", 8, 5),
                st("us_awning_blue_2x1", 1, 6),
                st("m039_awning_plaza_canopy_2x1", 4, 6),
                st("us_awning_blue_2x1", 7, 6),
                st("us_win_shop_2x1", 1, 7),
                st("us_door_lobby_2x1", 4, 7),
                st("us_win_shop_2x1", 7, 7),
            ],
        },

        # 7. Hardware & Garden Center (12x7) — Warehouse hardware box + teal-roofed glass garden greenhouse
        {
            "id": "m039_hardware_garden",
            "nameKo": "하드웨어·가든 센터",
            "nameEn": "Hardware & Garden Center",
            "category": "commercial",
            "style": "us-industrial",
            "interior": "shop",
            "width": 12,
            "height": 7,
            "tags": ["hardware", "garden", "diy", "homeimprovement", "철물점", "하드웨어", "가든센터"],
            "doorEvents": [
                {"x": 1, "y": 6, "w": 2, "h": 1},
                {"x": 4, "y": 6, "w": 2, "h": 1},
                {"x": 9, "y": 6, "w": 2, "h": 1},
            ],
            "stamps": [
                # Main hardware & lumber warehouse (x=0..8, y=0..2 deck, y=2..7 walls)
                flat_deck("us_deck_metal", 0, 0, 8, 2),
                st("us_prop_hvac", 1, 0),
                st("us_prop_skylight_2x1", 3, 0),
                st("us_prop_hvac", 6, 1),
                *wall_block("gl_wall_industrial", 0, 2, 7, 8),
                # Attached glass garden greenhouse wing (x=8..12, y=1..3 roof, y=3..7 walls)
                *sloped_roof("gl_roof_teal", 8, 1, 4, rows=2),
                *wall_block("us_wall_glass", 8, 3, 7, 4),
                st("m039_sign_stripmall_fascia_3x1", 2, 2),
                st("gl_win_factory_2x1", 1, 4),
                st("gl_win_factory_2x1", 4, 4),
                st("us_win_ribbon", 9, 4),
                st("us_win_ribbon", 10, 4),
                st("us_awning_red_2x1", 1, 5),
                st("us_awning_green_2x1", 9, 5),
                st("m039_door_supermarket_glass_2x1", 1, 6),
                st("us_door_warehouse_2x1", 4, 6),
                st("us_win_sash", 6, 6),
                st("gl_door_terminal_2x1", 9, 6),
            ],
        },

        # 8. Electronics Superstore (11x7) — Stepped blue-glass corner entry tower + white retail megabox
        {
            "id": "m039_electronics_superstore",
            "nameKo": "대형 전자제품 매장",
            "nameEn": "Electronics Superstore",
            "category": "commercial",
            "style": "us-modern",
            "interior": "shop",
            "width": 11,
            "height": 7,
            "tags": ["electronics", "tech", "superstore", "appliance", "전자상가", "가전매장", "일렉트로닉스"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Left taller blue-glass corner pylon (x=0..4, y=0..2 deck, y=2..7 walls)
                flat_deck("gl_deck_steel", 0, 0, 4, 2),
                st("gl_prop_sat_dish", 1, 0),
                st("us_prop_antenna", 2, 0),
                *wall_block("us_wall_glass", 0, 2, 7, 4),
                # Right white megastore box (x=4..11, y=1..3 deck, y=3..7 walls)
                flat_deck("us_deck_conc", 4, 1, 7, 2),
                st("us_prop_hvac", 5, 1),
                st("gl_prop_solar_2x1", 8, 1),
                *wall_block("gl_wall_civic_white", 4, 3, 7, 7),
                st("us_win_ribbon", 1, 3),
                st("us_win_ribbon", 2, 3),
                st("m039_sign_stripmall_fascia_3x1", 6, 3),
                st("us_awning_blue_2x1", 1, 5),
                st("m039_awning_plaza_canopy_2x1", 5, 5),
                st("us_awning_blue_2x1", 8, 5),
                st("m039_door_supermarket_glass_2x1", 1, 6),
                st("m039_win_mall_display_2x1", 4, 6),
                st("m039_win_mall_display_2x1", 6, 6),
                st("us_win_shop_2x1", 8, 6),
            ],
        },

        # 9. Family Steakhouse & Grill (8x5) — Warm wood-shingle pitched roadhouse grill with brick facade
        {
            "id": "m039_family_steakhouse",
            "nameKo": "패밀리 스테이크하우스·그릴",
            "nameEn": "Family Steakhouse & Grill",
            "category": "commercial",
            "style": "us-roadhouse",
            "interior": "restaurant",
            "width": 8,
            "height": 5,
            "tags": ["steakhouse", "grill", "restaurant", "dining", "스테이크하우스", "패밀리레스토랑", "그릴"],
            "doorEvents": [{"x": 3, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_shingle", 0, 0, 8, rows=2),
                st("us_prop_chimney", 6, 0),
                *wall_block("us_wall_brownstone", 0, 2, 5, 8),
                st("us_win_sash_lit", 1, 2),
                st("us_sign_diner_2x1", 3, 2),
                st("us_win_sash_lit", 6, 2),
                st("us_awning_red_2x1", 1, 3),
                st("us_awning_red_2x1", 5, 3),
                st("us_win_bay_2x1", 1, 4),
                st("us_door_diner_2x1", 3, 4),
                st("us_win_bay_2x1", 5, 4),
            ],
        },

        # 10. Corner Sports-Bar Plaza (8x7) — 2F brick bar over chrome-striped lounge with satellite dish & neon
        {
            "id": "m039_sports_bar_plaza",
            "nameKo": "코너 스포츠바 플라자",
            "nameEn": "Corner Sports-Bar Plaza",
            "category": "commercial",
            "style": "us-urban",
            "interior": "tavern",
            "width": 8,
            "height": 7,
            "tags": ["sportsbar", "pub", "grill", "bar", "plaza", "스포츠바", "펍", "호프"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("us_deck_tar", 0, 0, 8, 2),
                st("us_prop_hvac", 1, 0),
                st("gl_prop_sat_dish", 6, 0),
                *wall_block("us_wall_brownstone", 0, 2, 5, 8, bottom_gf=False),
                *wall_block("us_wall_diner", 0, 5, 7, 8),
                st("us_win_sash_lit", 1, 3),
                st("us_win_sash_lit", 3, 3),
                st("us_win_sash_lit", 5, 3),
                st("us_sign_motel_1x2", 7, 2),
                st("us_sign_diner_2x1", 2, 4),
                st("us_awning_green_2x1", 1, 5),
                st("us_awning_red_2x1", 4, 5),
                st("us_door_diner_2x1", 1, 6),
                st("m039_win_mall_display_2x1", 4, 6),
                st("us_win_sash_lit", 6, 6),
            ],
        },

        # 11. Bookstore & Cafe Megastore (10x8) — Brick slate-roofed book hall + limestone cafe wing
        {
            "id": "m039_bookstore_cafe",
            "nameKo": "대형 서점·북카페",
            "nameEn": "Bookstore & Cafe Megastore",
            "category": "commercial",
            "style": "us-classic",
            "interior": "bookstore",
            "width": 10,
            "height": 8,
            "tags": ["bookstore", "cafe", "books", "library", "서점", "북카페", "대형서점"],
            "doorEvents": [
                {"x": 4, "y": 7, "w": 2, "h": 1},
                {"x": 7, "y": 7, "w": 2, "h": 1},
            ],
            "stamps": [
                # Main 3-row pitched slate brick bookstore (x=0..7)
                *sloped_roof("us_roof_slate", 0, 0, 7, rows=3),
                *wall_block("us_wall_brownstone", 0, 3, 8, 7),
                # Right stepped limestone cafe terrace annex (x=7..10)
                flat_deck("us_deck_conc", 7, 1, 3, 2),
                st("us_prop_skylight_2x1", 7, 1),
                *wall_block("us_wall_artdeco", 7, 3, 8, 3),
                # Arched literary windows + green canopies
                st("us_win_arched", 1, 3),
                st("us_win_arched", 3, 3),
                st("us_win_arched", 5, 3),
                st("us_win_bay_2x1", 7, 3),
                st("m039_sign_stripmall_fascia_3x1", 2, 4),
                st("us_win_sash_lit", 1, 5),
                st("us_win_sash_lit", 5, 5),
                st("us_win_sash_lit", 8, 5),
                st("us_awning_green_2x1", 1, 6),
                st("us_awning_green_2x1", 4, 6),
                st("us_awning_green_2x1", 7, 6),
                st("m039_win_mall_display_2x1", 1, 7),
                st("us_door_lobby_2x1", 4, 7),
                st("us_door_diner_2x1", 7, 7),
            ],
        },

        # 12. Self-Storage Facility Building (9x8) — Multi-story industrial self-storage with roll-up bays
        {
            "id": "m039_self_storage",
            "nameKo": "셀프 스토리지 창고빌딩",
            "nameEn": "Self-Storage Facility Building",
            "category": "industrial",
            "style": "us-industrial",
            "interior": "warehouse",
            "width": 9,
            "height": 8,
            "tags": ["storage", "self-storage", "warehouse", "lockers", "셀프스토리지", "보관창고", "물류"],
            "doorEvents": [
                {"x": 1, "y": 7, "w": 1, "h": 1},
                {"x": 3, "y": 7, "w": 2, "h": 1},
                {"x": 6, "y": 7, "w": 2, "h": 1},
            ],
            "stamps": [
                flat_deck("us_deck_metal", 0, 0, 9, 2),
                st("us_prop_hvac", 1, 0),
                st("gl_prop_solar_2x1", 3, 0),
                st("us_prop_hvac", 7, 0),
                *wall_block("gl_wall_industrial", 0, 2, 8, 9),
                st("m039_sign_stripmall_fascia_3x1", 3, 2),
                st("us_win_ribbon", 1, 3),
                st("us_win_ribbon", 2, 3),
                st("us_win_ribbon", 3, 3),
                st("us_win_ribbon", 5, 3),
                st("us_win_ribbon", 6, 3),
                st("us_win_ribbon", 7, 3),
                st("gl_win_factory_2x1", 1, 5),
                st("us_win_ribbon", 4, 5),
                st("gl_win_factory_2x1", 6, 5),
                st("gl_door_apt_1x1", 1, 7),
                st("us_door_warehouse_2x1", 3, 7),
                st("us_door_warehouse_2x1", 6, 7),
            ],
        },

        # 13. Arcade & Laser-Tag Entertainment Hall (10x7) — Neon marquee fun center with twin vertical blades
        {
            "id": "m039_arcade_lasertag",
            "nameKo": "아케이드·레이저태그 엔터홀",
            "nameEn": "Arcade & Laser-Tag Entertainment Hall",
            "category": "commercial",
            "style": "us-neon",
            "interior": "arcade",
            "width": 10,
            "height": 7,
            "tags": ["arcade", "lasertag", "entertainment", "gamecenter", "아케이드", "오락실", "레이저태그"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("us_deck_tar", 0, 0, 10, 2),
                st("us_prop_penthouse_2x2", 1, 0),
                st("us_prop_hvac", 5, 0),
                st("us_prop_antenna", 8, 0),
                *wall_block("us_wall_diner", 0, 2, 4, 10, bottom_gf=False),
                *wall_block("us_wall_suburb_blue", 0, 4, 7, 10),
                st("m039_sign_cinema_marquee_3x1", 3, 2),
                st("us_sign_motel_1x2", 0, 3),
                st("us_sign_motel_1x2", 9, 3),
                st("us_win_sash_lit", 2, 4),
                st("us_win_sash_lit", 7, 4),
                st("us_awning_blue_2x1", 1, 5),
                st("us_awning_red_2x1", 4, 5),
                st("us_awning_blue_2x1", 7, 5),
                st("m039_win_mall_display_2x1", 1, 6),
                st("m039_door_cinema_ticket_2x1", 4, 6),
                st("us_win_shop_2x1", 7, 6),
            ],
        },

        # 14. Suburban Bank Branch with Canopy (9x6) — Civic white pitched main bank + drive-thru teller wing
        {
            "id": "m039_suburban_bank",
            "nameKo": "캐노피 교외 은행 지점",
            "nameEn": "Suburban Bank Branch with Canopy",
            "category": "civic",
            "style": "us-suburban",
            "interior": "bank",
            "width": 9,
            "height": 6,
            "tags": ["bank", "finance", "drivethru", "canopy", "은행", "지점", "금융"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Main civic-white pitched bank hall (x=0..6)
                *sloped_roof("us_roof_slate", 0, 0, 6, rows=2),
                *wall_block("gl_wall_civic_white", 0, 2, 6, 6),
                # Right drive-thru teller canopy annex (x=6..9)
                flat_deck("gl_deck_conc", 6, 1, 3, 2),
                st("us_prop_hvac", 7, 1),
                *wall_block("us_wall_artdeco", 6, 3, 6, 3),
                st("gl_sign_civic_2x1", 2, 2),
                st("us_win_arched", 1, 3),
                st("us_win_arched", 4, 3),
                st("m039_awning_plaza_canopy_2x1", 2, 4),
                st("m039_awning_plaza_canopy_2x1", 6, 4),
                st("us_win_sash", 1, 5),
                st("gl_door_civic_2x1", 2, 5),
                st("us_win_sash", 4, 5),
                st("us_win_garage_2x1", 6, 5),
            ],
        },

        # 15. Pet-Supply Superstore (9x6) — Red-roofed coastal-blue & sandstone suburban pet superstore
        {
            "id": "m039_pet_superstore",
            "nameKo": "펫서플라이 슈퍼스토어",
            "nameEn": "Pet-Supply Superstore",
            "category": "commercial",
            "style": "us-suburban",
            "interior": "shop",
            "width": 9,
            "height": 6,
            "tags": ["pet", "petshop", "superstore", "grooming", "펫샵", "반려동물", "애견용품"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_red", 0, 0, 9, rows=2),
                *wall_block("us_wall_suburb_blue", 0, 2, 4, 9, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 4, 6, 9),
                st("us_win_sash_lit", 1, 2),
                st("m039_sign_stripmall_fascia_3x1", 3, 2),
                st("us_win_sash_lit", 7, 2),
                st("gl_awning_teal_2x1", 1, 4),
                st("us_awning_blue_2x1", 3, 4),
                st("gl_awning_teal_2x1", 6, 4),
                st("us_win_shop_2x1", 1, 5),
                st("m039_door_supermarket_glass_2x1", 3, 5),
                st("m039_win_mall_display_2x1", 6, 5),
            ],
        },

        # 16. Furniture & Home-Goods Outlet (12x7) — Wide sandstone 2F showroom with panoramic display bays
        {
            "id": "m039_furniture_outlet",
            "nameKo": "가구·홈굿즈 아울렛",
            "nameEn": "Furniture & Home-Goods Outlet",
            "category": "commercial",
            "style": "us-suburban",
            "interior": "shop",
            "width": 12,
            "height": 7,
            "tags": ["furniture", "homegoods", "outlet", "showroom", "가구점", "홈굿즈", "아울렛"],
            "doorEvents": [
                {"x": 4, "y": 6, "w": 2, "h": 1},
                {"x": 9, "y": 6, "w": 2, "h": 1},
            ],
            "stamps": [
                flat_deck("gl_deck_sand", 0, 0, 12, 2),
                st("us_prop_skylight_2x1", 2, 0),
                st("us_prop_hvac", 5, 0),
                st("us_prop_hvac", 6, 0),
                st("us_prop_skylight_2x1", 8, 0),
                *wall_block("gl_wall_sandstone", 0, 2, 7, 12),
                st("m039_sign_stripmall_fascia_3x1", 4, 2),
                st("m039_win_mall_display_2x1", 1, 4),
                st("m039_win_mall_display_2x1", 4, 4),
                st("m039_win_mall_display_2x1", 7, 4),
                st("us_win_shop_2x1", 9, 4),
                st("m039_awning_plaza_canopy_2x1", 4, 5),
                st("m039_awning_plaza_canopy_2x1", 6, 5),
                st("m039_win_mall_display_2x1", 1, 6),
                st("m039_door_supermarket_glass_2x1", 4, 6),
                st("m039_win_mall_display_2x1", 7, 6),
                st("us_door_warehouse_2x1", 9, 6),
            ],
        },

        # 17. Music-Instrument Emporium (6x6) — Compact brick & limestone music store with rooftop water tower
        {
            "id": "m039_music_emporium",
            "nameKo": "악기·뮤직 엠포리엄",
            "nameEn": "Music-Instrument Emporium",
            "category": "commercial",
            "style": "us-classic",
            "interior": "shop",
            "width": 6,
            "height": 6,
            "tags": ["music", "instruments", "guitar", "record", "악기점", "뮤직샵", "음반매장"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("us_deck_tar", 0, 0, 6, 2),
                st("us_prop_hvac", 1, 1),
                st("us_prop_water_tower_2x2", 3, 0),
                *wall_block("us_wall_artdeco", 0, 2, 4, 6, bottom_gf=False),
                *wall_block("us_wall_brownstone", 0, 4, 6, 6),
                st("us_win_arched", 1, 2),
                st("us_win_arched", 4, 2),
                st("us_sign_diner_2x1", 2, 3),
                st("us_awning_red_2x1", 1, 4),
                st("us_awning_red_2x1", 3, 4),
                st("us_door_lobby_2x1", 1, 5),
                st("m039_win_mall_display_2x1", 3, 5),
            ],
        },

        # 18. Outpatient Medical Plaza (12x8) — Clean 3F civic-white clinic with symmetric glass central atrium
        {
            "id": "m039_outpatient_medical",
            "nameKo": "외래 메디컬 플라자",
            "nameEn": "Outpatient Medical Plaza",
            "category": "civic",
            "style": "us-modern",
            "interior": "hospital",
            "width": 12,
            "height": 8,
            "tags": ["medical", "clinic", "outpatient", "hospital", "plaza", "병원", "클리닉", "메디컬플라자"],
            "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("gl_deck_conc", 0, 0, 12, 2),
                st("gl_prop_penthouse_2x2", 1, 0),
                st("gl_prop_solar_2x1", 5, 0),
                st("gl_prop_solar_2x1", 8, 0),
                st("us_prop_hvac", 10, 1),
                *wall_block("gl_wall_civic_white", 0, 2, 8, 12),
                *wall_block("us_wall_glass", 4, 2, 8, 4),
                st("gl_sign_hospital_1x1", 1, 2),
                st("gl_sign_hospital_1x1", 10, 2),
                st("gl_win_ribbon", 1, 3),
                st("gl_win_ribbon", 2, 3),
                st("gl_sign_civic_2x1", 5, 3),
                st("gl_win_ribbon", 9, 3),
                st("gl_win_ribbon", 10, 3),
                st("us_win_ribbon", 1, 5),
                st("us_win_ribbon", 2, 5),
                st("us_win_ribbon", 4, 5),
                st("us_win_ribbon", 5, 5),
                st("us_win_ribbon", 6, 5),
                st("us_win_ribbon", 7, 5),
                st("us_win_ribbon", 9, 5),
                st("us_win_ribbon", 10, 5),
                st("gl_awning_blue_2x1", 1, 6),
                st("m039_awning_plaza_canopy_2x1", 5, 6),
                st("gl_awning_blue_2x1", 9, 6),
                st("us_win_shop_2x1", 1, 7),
                st("gl_door_terminal_2x1", 5, 7),
                st("us_win_shop_2x1", 9, 7),
            ],
        },

        # 19. Suburban Convention Hotel (13x10) — 4F Art Deco central tower flanked by glass ballroom wings
        {
            "id": "m039_convention_hotel",
            "nameKo": "교외 컨벤션 호텔",
            "nameEn": "Suburban Convention Hotel",
            "category": "commercial",
            "style": "us-artdeco",
            "interior": "hotel",
            "width": 13,
            "height": 10,
            "tags": ["hotel", "convention", "conference", "resort", "컨벤션호텔", "대형호텔", "비즈니스호텔"],
            "doorEvents": [
                {"x": 4, "y": 9, "w": 2, "h": 1},
                {"x": 7, "y": 9, "w": 2, "h": 1},
            ],
            "stamps": [
                # Flanking lower glass conference/ballroom wings (x=0..3 and x=10..13)
                flat_deck("us_deck_tar", 0, 2, 3, 2),
                st("us_prop_hvac", 1, 2),
                *wall_block("us_wall_glass", 0, 4, 10, 3),
                flat_deck("us_deck_tar", 10, 2, 3, 2),
                st("us_prop_hvac", 11, 2),
                *wall_block("us_wall_glass", 10, 4, 10, 3),
                # Central 4-story Art Deco limestone hotel tower (x=3..10, y=0..3 deck, y=3..10 walls)
                flat_deck("us_deck_conc", 3, 0, 7, 3),
                st("us_prop_antenna", 3, 0),
                st("us_prop_penthouse_2x2", 4, 0),
                st("gl_prop_cooling_tower_2x2", 7, 0),
                *wall_block("us_wall_artdeco", 3, 3, 10, 7),
                # Guestroom & ballroom facade rhythm
                st("us_win_sash_lit", 4, 4),
                st("us_win_sash", 5, 4),
                st("us_win_sash_lit", 6, 4),
                st("us_win_sash", 7, 4),
                st("us_win_sash_lit", 8, 4),
                st("us_win_ribbon", 1, 5),
                st("us_win_ribbon", 11, 5),
                st("us_win_sash", 4, 6),
                st("us_win_sash_lit", 5, 6),
                st("us_win_sash_lit", 6, 6),
                st("us_win_sash", 7, 6),
                st("us_win_sash_lit", 8, 6),
                st("us_win_ribbon", 1, 7),
                st("us_win_ribbon", 11, 7),
                st("m039_sign_stripmall_fascia_3x1", 5, 7),
                # Grand porte-cochere & twin revolving lobby portals
                st("us_awning_blue_2x1", 1, 8),
                st("m039_awning_plaza_canopy_2x1", 4, 8),
                st("m039_awning_plaza_canopy_2x1", 7, 8),
                st("us_awning_blue_2x1", 10, 8),
                st("us_win_shop_2x1", 1, 9),
                st("us_door_lobby_2x1", 4, 9),
                st("us_door_lobby_2x1", 7, 9),
                st("us_win_shop_2x1", 10, 9),
            ],
        },

        # 20. Flagship Suburban Shopping Mall (15x11) — Grand XL mall with skylight atrium, dept-store & cinema wings
        {
            "id": "m039_flagship_shopping_mall",
            "nameKo": "플래그십 교외 쇼핑몰",
            "nameEn": "Flagship Suburban Shopping Mall",
            "category": "commercial",
            "style": "us-modern",
            "interior": "mall",
            "width": 15,
            "height": 11,
            "tags": ["mall", "shopping", "flagship", "plaza", "department-store", "쇼핑몰", "복합쇼핑몰", "백화점"],
            "doorEvents": [
                {"x": 1, "y": 10, "w": 2, "h": 1},
                {"x": 5, "y": 10, "w": 2, "h": 1},
                {"x": 8, "y": 10, "w": 2, "h": 1},
                {"x": 12, "y": 10, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left department-store anchor wing (x=0..4, y=2..4 deck, y=4..11 walls)
                flat_deck("us_deck_tar", 0, 2, 4, 2),
                st("us_prop_hvac", 1, 2),
                st("gl_prop_solar_2x1", 1, 3),
                *wall_block("us_wall_artdeco", 0, 4, 11, 4),
                # Right cinema & dining anchor wing (x=11..15, y=2..4 deck, y=4..11 walls)
                flat_deck("us_deck_tar", 11, 2, 4, 2),
                st("us_prop_hvac", 13, 2),
                st("gl_prop_solar_2x1", 12, 3),
                *wall_block("us_wall_artdeco", 11, 4, 11, 4),
                # Grand central glass skylight atrium gallery (x=4..11, y=0..3 deck, y=3..11 walls)
                flat_deck("gl_deck_conc", 4, 0, 7, 3),
                st("gl_prop_skylight_2x1", 5, 0),
                st("us_prop_antenna", 7, 0),
                st("gl_prop_skylight_2x1", 8, 0),
                st("gl_prop_skylight_2x1", 5, 1),
                st("gl_prop_skylight_2x1", 8, 1),
                st("us_prop_hvac", 4, 1),
                st("us_prop_hvac", 10, 1),
                *wall_block("gl_wall_glass_dubai", 4, 3, 8, 7, bottom_gf=False),
                *wall_block("gl_wall_civic_white", 4, 8, 11, 7),
                # Upper gallery ribbon glazing & arched anchor wing windows
                st("gl_win_ribbon", 5, 4),
                st("gl_win_ribbon", 6, 4),
                st("gl_win_ribbon", 7, 4),
                st("gl_win_ribbon", 8, 4),
                st("gl_win_ribbon", 9, 4),
                st("us_win_arched", 1, 5),
                st("us_win_arched", 2, 5),
                st("us_win_arched", 12, 5),
                st("us_win_arched", 13, 5),
                st("gl_win_ribbon", 5, 6),
                st("gl_win_ribbon", 6, 6),
                st("gl_win_ribbon", 7, 6),
                st("gl_win_ribbon", 8, 6),
                st("gl_win_ribbon", 9, 6),
                # Multi-anchor signage (department store fascia, central mall sign, cinema wing marquee)
                st("m039_sign_stripmall_fascia_3x1", 1, 7),
                st("m039_sign_stripmall_fascia_3x1", 6, 7),
                st("m039_sign_cinema_marquee_3x1", 11, 7),
                # Ground-floor canopies & 4 flush entrances
                st("us_awning_blue_2x1", 1, 9),
                st("m039_awning_plaza_canopy_2x1", 5, 9),
                st("m039_awning_plaza_canopy_2x1", 8, 9),
                st("us_awning_red_2x1", 12, 9),
                st("us_door_lobby_2x1", 1, 10),
                st("us_win_sash_lit", 3, 10),
                st("m039_door_supermarket_glass_2x1", 5, 10),
                st("gl_door_terminal_2x1", 8, 10),
                st("us_win_sash_lit", 11, 10),
                st("m039_door_cinema_ticket_2x1", 12, 10),
            ],
        },
    ]
    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] Built {len(bespoke)} bespoke hero parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
