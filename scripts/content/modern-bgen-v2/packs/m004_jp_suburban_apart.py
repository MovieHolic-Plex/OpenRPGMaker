"""Global Modern 2,000 Pack `m004_jp_suburban_apart` — Japanese Suburban Houses & 2F Wooden Apato (20 buildings).

Generates 6 bespoke Japanese suburban residential 16px modular parts (`m004_*`) into
`tiledata/modern-city/global2000/packs/m004_jp_suburban_apart/parts/` and compiles 20 distinct
Japanese suburban houses & 2F wooden apato (`widths 5..10`, `heights 5..9`) using shared `jp_*`
and `gl_*` parts + bespoke `m004_*` parts.

Strict guarantees:
- Locked `fable-city.json` palette: pv=0, av=0, #000000=0px, pixelDiff=0.
- Every building has >= 2 roof rows, grounded rooftop props on solid roof cells only,
  zero floating parts (8-connected grounding gate), and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m004_jp_suburban_apart.py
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
)

PACK_ID = "m004_jp_suburban_apart"
PACK_CODE = "m004"
REGION = "jp"
TITLE = "일본 교외 주택·목조 아파토 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel helpers + single-component sanity check for bespoke parts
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Japanese Suburban Residential Parts (`m004_*`)
# ---------------------------------------------------------------------------

def _make_m004_door_genkan_1x1() -> Image.Image:
    """16x16 Japanese suburban house genkan insulated cedar/wood door with aluminum hisashi canopy."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 2), rc("glass", 4), rc("glass", 6)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    sn_lo, sn_mid, sn_hi = rc("stone", 1), rc("stone", 3), rc("stone", 5)

    # Slim projecting aluminum rain canopy (hisashi) at top (y=0..2)
    _fill(im, 1, 0, 15, 1, st_out)
    _fill(im, 1, 1, 15, 2, st_hi)
    _fill(im, 2, 2, 14, 3, st_lo)

    # Outer door frame (x=2..14, y=3..14)
    _fill(im, 2, 3, 14, 15, dw_out)
    # Warm cedar insulated door slab (x=3..13, y=4..14)
    _fill(im, 3, 4, 13, 14, cd_mid)
    _fill(im, 3, 4, 13, 5, cd_lo)      # canopy shadow on door top
    _fill(im, 7, 5, 12, 13, cd_mid)
    # Vertical plank accent grooves
    _fill(im, 8, 5, 9, 13, cd_hi)
    _fill(im, 10, 5, 11, 13, cd_lo)

    # Narrow vertical frosted glass sidelight slit (x=4..6, y=5..12)
    _fill(im, 4, 5, 6, 12, dw_lo)
    _fill(im, 4, 6, 6, 11, gl_mid)
    _set(im, 4, 6, gl_hi)
    _set(im, 5, 8, cr_hi)
    _set(im, 4, 10, gl_dk)

    # Lever handle & tiny silver intercom / nameplate
    _fill(im, 11, 9, 13, 10, st_hi)
    _set(im, 11, 7, cr_mid)

    # Flush ceramic-tiled genkan step threshold (y=14..15)
    _fill(im, 1, 14, 15, 15, sn_hi)
    _fill(im, 2, 14, 14, 15, sn_mid)
    _fill(im, 1, 15, 15, 16, sn_lo)
    return im


def _make_m004_door_garage_2x1() -> Image.Image:
    """32x16 Japanese suburban compact built-in 1F car garage roll-up shutter door."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    cn_lo, cn_mid, cn_hi = rc("concrete", 1), rc("concrete", 3), rc("concrete", 5)

    # Recessed structural surround portal (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, st_out)
    # Overhead shutter housing fascia (y=1..3)
    _fill(im, 2, 1, 30, 3, cn_hi)
    _fill(im, 2, 1, 30, 2, cw_hi)
    _fill(im, 2, 3, 30, 4, st_lo)  # deep housing shadow lip

    # Vertical jamb side pillars
    _fill(im, 2, 4, 4, 14, cn_mid)
    _fill(im, 28, 4, 30, 14, cn_mid)
    _fill(im, 3, 4, 4, 14, st_lo)
    _fill(im, 28, 4, 29, 14, st_lo)

    # Corrugated ivory/silver garage shutter slats (x=4..28, y=4..14)
    for y in range(4, 14):
        if y == 4:
            col = cw_lo
        elif y % 2 == 0:
            col = cw_hi
        else:
            col = cw_mid
        _fill(im, 4, y, 28, y + 1, col)
    # Subtle vertical reinforcement ribs + center recessed lock handle
    for rx in (10, 21):
        _fill(im, rx, 5, rx + 1, 13, cn_mid)
    _fill(im, 14, 11, 18, 13, st_lo)
    _fill(im, 15, 11, 17, 12, st_hi)
    # Bottom weather seal strip
    _fill(im, 4, 13, 28, 14, st_mid)

    # Flush concrete driveway apron lip at y=14..15
    _fill(im, 1, 14, 31, 15, cn_hi)
    _fill(im, 1, 15, 31, 16, cn_lo)
    return im


def _make_m004_win_veranda_2x1() -> Image.Image:
    """32x16 Japanese suburban 2F beranda balcony with sliding glass & airing futon on rail."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    pk_lo, pk_mid, pk_hi = rc("pink", 2), rc("pink", 4), rc("pink", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)

    # Recessed double sliding glass terrace doors (x=2..30, y=1..9)
    _fill(im, 2, 1, 30, 9, st_out)
    _fill(im, 3, 2, 29, 8, gl_mid)
    _fill(im, 3, 2, 29, 3, gl_dk)
    # Warm sunlit lace curtain peek inside left pane
    _fill(im, 4, 3, 9, 8, cr_mid)
    _fill(im, 4, 3, 6, 8, cr_hi)
    # Aluminum mullions (center + quarter divisions)
    for mx in (11, 15, 16, 21):
        _fill(im, mx, 2, mx + 1, 8, st_mid)
    # Glass specular glints
    _set(im, 12, 4, gl_top)
    _set(im, 13, 3, gl_top)
    _set(im, 24, 4, gl_hi)
    _set(im, 25, 3, gl_hi)

    # Overhead monohoshi-zao silver laundry rod spanning balcony (y=5)
    _fill(im, 1, 5, 31, 6, st_hi)
    _set(im, 1, 6, st_out)
    _set(im, 30, 6, st_out)

    # Projecting 3/4 balcony railing frame (x=0..31, y=7..15)
    _fill(im, 0, 7, 32, 8, st_out)       # top handrail dark outline
    _fill(im, 1, 8, 31, 9, cd_hi)        # warm wood/bronze top handrail
    _fill(im, 0, 8, 1, 15, st_out)       # left end post
    _fill(im, 31, 8, 32, 15, st_out)     # right end post
    # Slatted balcony privacy rail & steel pickets (y=9..13)
    _fill(im, 1, 9, 31, 13, cw_mid)
    for bx in range(3, 30, 3):
        _fill(im, bx, 9, bx + 1, 13, cd_lo)
    _fill(im, 1, 9, 31, 10, cw_hi)

    # Iconic folded pink/cream Japanese futon airing over right side of railing (x=18..27, y=7..13)
    _fill(im, 18, 7, 28, 13, pk_lo)
    _fill(im, 19, 7, 27, 12, pk_mid)
    _fill(im, 19, 8, 27, 9, pk_hi)
    _fill(im, 20, 10, 26, 11, cr_hi)     # quilted stripe highlight
    _fill(im, 19, 12, 27, 13, pk_lo)

    # Concrete balcony floor slab front lip + cast shadow (y=13..15)
    _fill(im, 0, 13, 32, 15, cw_lo)
    _fill(im, 1, 13, 31, 14, cw_hi)
    _fill(im, 0, 15, 32, 16, st_out)
    return im


def _make_m004_prop_apato_stair_1x2() -> Image.Image:
    """16x32 Japanese 2F wooden apato / corpo exterior open steel staircase."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    cn_lo, cn_mid, cn_hi = rc("concrete", 1), rc("concrete", 3), rc("concrete", 5)

    # Upper landing safety handrail (x=1..15, y=1..9)
    _fill(im, 1, 1, 15, 2, st_out)
    _fill(im, 1, 2, 15, 3, tl_hi)
    # Landing vertical pickets & corner posts
    for px in (1, 4, 7, 10, 13):
        _fill(im, px, 3, px + 1, 9, tl_dk)
    _fill(im, 14, 2, 15, 10, st_out)
    # Upper landing steel deck slab (y=8..10)
    _fill(im, 1, 8, 15, 9, cn_hi)
    _fill(im, 1, 9, 15, 11, tl_mid)
    _fill(im, 1, 10, 15, 11, st_out)

    # Vertical rear support steel column connecting landing to ground footing (x=12..14, y=10..30)
    _fill(im, 12, 10, 15, 30, st_out)
    _fill(im, 13, 10, 14, 30, tl_mid)

    # Diagonal outer steel handrail & stair stringer descending from top-right to bottom-left (y=11..29)
    steps = [
        (9, 12),
        (7, 15),
        (5, 18),
        (3, 21),
        (1, 24),
        (1, 27),
    ]
    for sx, sy in steps:
        # Steel tread (horizontal) + riser backing
        ex = min(13, sx + 5)
        _fill(im, sx, sy, ex, sy + 1, cn_hi)
        _fill(im, sx, sy + 1, ex, sy + 3, tl_dk)
        _fill(im, sx, sy + 2, ex, sy + 3, st_out)
        # Handrail stanchion rising 5px above tread outer edge
        _fill(im, sx, max(3, sy - 5), sx + 2, sy + 1, tl_mid)
        _set(im, sx, max(3, sy - 5), st_hi)

    # Continuous diagonal handrail bar tying all stanchions together
    for i in range(11):
        hx = max(1, 11 - i)
        hy = min(23, 8 + int(i * 1.5))
        _fill(im, hx, hy, hx + 2, hy + 2, tl_hi)
        _set(im, hx, hy, st_out)

    # Grounded concrete base footing pad flush at y=29..31
    _fill(im, 0, 29, 16, 30, cn_hi)
    _fill(im, 0, 30, 16, 31, cn_mid)
    _fill(im, 0, 31, 16, 32, cn_lo)
    return im


def _make_m004_prop_mailbox_1x1() -> Image.Image:
    """16x16 Japanese suburban residential mailbox post + terracotta potted shrub, flush grounded."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    rd_dk, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 5)
    fg_dk, fg_mid, fg_hi = rc("foliage", 1), rc("foliage", 3), rc("foliage", 5)
    br_lo, br_mid, br_hi = rc("brick", 1), rc("brick", 3), rc("brick", 5)
    cn_lo, cn_hi = rc("concrete", 1), rc("concrete", 4)

    # Slim cedar gatepost (monbashira) on left (x=2..6, y=2..15)
    _fill(im, 2, 2, 7, 15, dw_out)
    _fill(im, 3, 3, 6, 14, cd_mid)
    _fill(im, 3, 3, 4, 14, cd_hi)
    _fill(im, 2, 2, 7, 3, cd_hi)  # cap top
    # Tiny white house nameplate on post
    _fill(im, 3, 4, 6, 6, rc("cream", 5))
    _set(im, 4, 5, dw_mid)

    # Classic red Japanese suburban wall/post mailbox mounted at x=4..10, y=6..11
    _fill(im, 4, 6, 10, 11, dw_out)
    _fill(im, 5, 7, 9, 10, rd_mid)
    _fill(im, 5, 7, 9, 8, rd_hi)
    _fill(im, 6, 8, 8, 9, rd_dk)  # mail slot

    # Potted evergreen shrub sitting beside post (x=8..14, y=8..15)
    _fill(im, 9, 8, 14, 12, fg_dk)
    _fill(im, 10, 8, 13, 11, fg_mid)
    _set(im, 10, 8, fg_hi)
    _set(im, 12, 9, fg_hi)
    # Terracotta planter pot (x=9..14, y=11..15)
    _fill(im, 9, 11, 14, 15, br_lo)
    _fill(im, 10, 12, 13, 14, br_mid)
    _fill(im, 9, 11, 14, 12, br_hi)

    # Grounded concrete curb base unifying post & pot flush at y=14..15
    _fill(im, 2, 14, 14, 15, cn_hi)
    _fill(im, 2, 15, 14, 16, cn_lo)
    return im


def _make_m004_prop_ac_pipes_1x1() -> Image.Image:
    """16x16 Japanese residential outdoor AC condenser (shitsugaiki) + vertical white PVC pipe duct."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    cn_lo, cn_hi = rc("concrete", 1), rc("concrete", 4)

    # Vertical white PVC refrigerant pipe conduit running up right side (x=11..14, y=0..11)
    _fill(im, 11, 0, 14, 11, st_lo)
    _fill(im, 12, 0, 13, 11, cw_hi)
    # Pipe wall-mount clamp bands
    _fill(im, 11, 2, 14, 3, st_mid)
    _fill(im, 11, 6, 14, 7, st_mid)

    # Ground-mounted AC condenser housing (x=1..13, y=7..14)
    _fill(im, 1, 7, 13, 15, st_out)
    _fill(im, 2, 8, 12, 14, cw_mid)
    _fill(im, 2, 8, 12, 9, cw_hi)  # top bevel highlight
    # Circular fan louver grille on left (x=3..8, y=9..13)
    _fill(im, 3, 9, 8, 13, st_lo)
    _fill(im, 4, 10, 7, 12, st_out)
    _set(im, 5, 10, st_mid)  # fan hub
    _set(im, 4, 9, st_mid)
    _set(im, 7, 12, st_mid)
    # Right side brand-free vent slots
    _fill(im, 9, 10, 11, 11, cw_lo)
    _fill(im, 9, 12, 11, 13, cw_lo)

    # Concrete mounting feet flush at y=14..15
    _fill(im, 2, 14, 12, 15, cn_hi)
    _fill(im, 2, 15, 12, 16, cn_lo)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m004_door_genkan_1x1": _make_m004_door_genkan_1x1,
        "m004_door_garage_2x1": _make_m004_door_garage_2x1,
        "m004_win_veranda_2x1": _make_m004_win_veranda_2x1,
        "m004_prop_apato_stair_1x2": _make_m004_prop_apato_stair_1x2,
        "m004_prop_mailbox_1x1": _make_m004_prop_mailbox_1x1,
        "m004_prop_ac_pipes_1x1": _make_m004_prop_ac_pipes_1x1,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        _check_single_component(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Reusable Stamp Macro Builders
# ---------------------------------------------------------------------------

def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int) -> list[dict[str, Any]]:
    """Sloped 3/4 roof span with >= 2 rows (ridge + optional slope rows + eave)."""
    assert rows >= 2, f"Sloped roof must have >= 2 rows, got {rows}"
    out: list[dict[str, Any]] = [
        {
            "macro": "wall_span", "x": x, "y": y, "w": w,
            "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r",
        },
    ]
    for ry in range(y + 1, y + rows - 1):
        out.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span", "x": x, "y": y + rows - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return out


def flat_deck(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    """Flat 3/4 parapet roof deck with >= 2 rows."""
    assert h >= 2, f"Flat deck must have >= 2 rows, got {h}"
    return [{
        "macro": "deck_9slice", "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }]


def wall_rows(prefix: str, x: int, y_start: int, y_end_excl: int, w: int, *, ground_floor: bool = False) -> list[dict[str, Any]]:
    """Wall block from y_start to y_end_excl - 1; bottom row uses gf_* if ground_floor=True."""
    out: list[dict[str, Any]] = []
    for ry in range(y_start, y_end_excl):
        if ground_floor and ry == y_end_excl - 1:
            out.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Japanese Suburban Houses & 2F Wooden Apato
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    return [
        # 01. Classic 2F wooden apato with exterior balcony & steel stair (9x6)
        {
            "id": "m004_01_wood_apato_balcony",
            "nameKo": "목조 2층 베란다 아파토",
            "nameEn": "Classic 2F Wooden Apato with Exterior Balcony",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "apartment",
            "width": 9,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}, {"x": 6, "y": 5, "w": 1, "h": 1}],
            "tags": ["주택", "아파토", "목조아파트", "베란다", "교외", "apato", "wooden-apartment", "balcony"],
            "stamps": [
                *sloped_roof("jp_roof_kawara", 0, 0, 9, 3),
                *wall_rows("jp_wall_machiya", 0, 3, 4, 9, ground_floor=False),
                *wall_rows("jp_wall_stucco", 0, 4, 6, 9, ground_floor=True),
                # Rooftop antenna on solid slope cell
                p("jp_prop_antenna", 4, 1),
                # 2F wooden veranda balconies & apartment windows
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_casement_lit", 4, 3),
                p("m004_win_veranda_2x1", 5, 3),
                # 1F twin unit entries + windows + mailboxes + right exterior stair
                p("jp_win_casement", 1, 5),
                p("jp_door_apt_1x1", 2, 5),
                p("m004_prop_mailbox_1x1", 3, 5),
                p("jp_win_casement_lit", 5, 5),
                p("jp_door_apt_1x1", 6, 5),
                p("m004_prop_ac_pipes_1x1", 7, 5),
                p("m004_prop_apato_stair_1x2", 8, 4),
            ],
        },

        # 02. Suburban stucco detached house (6x6)
        {
            "id": "m004_02_stucco_detached_house",
            "nameKo": "교외 스터코 단독주택",
            "nameEn": "Suburban Stucco Detached House",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
            "tags": ["단독주택", "교외주택", "스터코", "detached-house", "suburban", "stucco"],
            "stamps": [
                *sloped_roof("jp_roof_kawara", 0, 0, 6, 3),
                *wall_rows("jp_wall_stucco", 0, 3, 6, 6, ground_floor=True),
                p("jp_prop_antenna", 3, 1),
                # 2F family veranda & lit bedroom window
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_casement_lit", 4, 3),
                # 1F genkan entrance, mailbox planter, living window, AC unit
                p("m004_prop_mailbox_1x1", 1, 5),
                p("m004_door_genkan_1x1", 2, 5),
                p("jp_win_casement", 3, 5),
                p("m004_prop_ac_pipes_1x1", 4, 5),
            ],
        },

        # 03. Compact garage-under house (6x6)
        {
            "id": "m004_03_compact_garage_house",
            "nameKo": "1층 빌트인 차고 주택",
            "nameEn": "Compact Garage-Under Suburban House",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 4, "y": 5, "w": 1, "h": 1}],
            "tags": ["차고주택", "빌트인차고", "단독주택", "garage-house", "suburban"],
            "stamps": [
                *sloped_roof("gl_roof_steel", 0, 0, 6, 3),
                *wall_rows("gl_wall_civic_white", 0, 3, 4, 6, ground_floor=False),
                *wall_rows("jp_wall_tile", 0, 4, 6, 6, ground_floor=True),
                # 2F cantilevered living room over garage
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_ribbon", 4, 3),
                # 1F compact built-in garage + genkan + AC
                p("m004_door_garage_2x1", 1, 5),
                p("m004_door_genkan_1x1", 4, 5),
                p("m004_prop_ac_pipes_1x1", 5, 5),
            ],
        },

        # 04. Solar-roof eco home (7x6)
        {
            "id": "m004_04_solar_eco_home",
            "nameKo": "태양광 에코 주택",
            "nameEn": "Solar-Roof Eco Home",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 7,
            "height": 6,
            "doorEvents": [{"x": 3, "y": 5, "w": 1, "h": 1}],
            "tags": ["태양광", "에코주택", "친환경주택", "solar-home", "eco-house"],
            "stamps": [
                *sloped_roof("gl_roof_steel", 0, 0, 7, 3),
                *wall_rows("gl_wall_civic_white", 0, 3, 4, 7, ground_floor=False),
                *wall_rows("jp_wall_stucco", 0, 4, 6, 7, ground_floor=True),
                # Twin solar arrays grounded on solid slope row
                p("jp_prop_solar_2x1", 1, 1),
                p("jp_prop_solar_2x1", 4, 1),
                # 2F eco veranda & windows
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_casement_lit", 4, 3),
                p("jp_win_casement", 5, 3),
                # 1F centered genkan + flanked windows & mailbox
                p("jp_win_casement", 1, 5),
                p("m004_prop_mailbox_1x1", 2, 5),
                p("m004_door_genkan_1x1", 3, 5),
                p("jp_win_casement_lit", 4, 5),
                p("m004_prop_ac_pipes_1x1", 5, 5),
            ],
        },

        # 05. Modern boxy minimalist house (6x6)
        {
            "id": "m004_05_boxy_minimalist_house",
            "nameKo": "모던 박스 미니멀 주택",
            "nameEn": "Modern Boxy Minimalist House",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
            "tags": ["미니멀주택", "박스주택", "모던주택", "minimalist-house", "box-house"],
            "stamps": [
                *flat_deck("jp_deck_metal", 0, 0, 6, 3),
                *wall_rows("gl_wall_civic_white", 0, 3, 6, 6, ground_floor=True),
                # Flat roof solar & HVAC cleanly grounded inside recessed center deck (y=1)
                p("jp_prop_solar_2x1", 1, 1),
                p("jp_prop_hvac", 4, 1),
                # Minimalist clean ribbon & balcony fenestration on 2F
                p("jp_win_ribbon", 1, 3),
                p("jp_win_ribbon", 2, 3),
                p("jp_win_balc", 4, 3),
                # 1F recessed genkan + mailbox + compact garage bay
                p("m004_door_genkan_1x1", 1, 5),
                p("m004_prop_mailbox_1x1", 2, 5),
                p("m004_door_garage_2x1", 3, 5),
            ],
        },

        # 06. Blue-kawara family house (7x6)
        {
            "id": "m004_06_blue_kawara_family",
            "nameKo": "청기와 가족 단독주택",
            "nameEn": "Blue-Kawara Showa Family House",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 7,
            "height": 6,
            "doorEvents": [{"x": 3, "y": 5, "w": 1, "h": 1}],
            "tags": ["청기와", "쇼와주택", "가족주택", "blue-kawara", "showa-house"],
            "stamps": [
                *sloped_roof("jp_roof_blue", 0, 0, 7, 3),
                *wall_rows("jp_wall_stucco", 0, 3, 6, 7, ground_floor=True),
                p("jp_prop_antenna", 2, 1),
                # 2F traditional veranda + shoji windows
                p("jp_win_shoji", 1, 3),
                p("m004_win_veranda_2x1", 3, 3),
                p("jp_win_shoji", 5, 3),
                # 1F wooden sliding hikido door + lattice koushi & mailbox
                p("jp_win_lattice", 1, 5),
                p("m004_prop_mailbox_1x1", 2, 5),
                p("jp_door_sliding_1x1", 3, 5),
                p("jp_win_shoji", 4, 5),
                p("jp_win_lattice", 5, 5),
            ],
        },

        # 07. Corner suburban residence (8x7) — L-stepped corner silhouette
        {
            "id": "m004_07_corner_suburban_res",
            "nameKo": "코너형 교외 저택",
            "nameEn": "Corner Suburban Residence",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 8,
            "height": 7,
            "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 1}],
            "tags": ["코너주택", "교외저택", "단독주택", "corner-residence", "suburban-villa"],
            "stamps": [
                # Main 2F volume (x=0..4, y=0..6) with 3-row kawara roof
                *sloped_roof("jp_roof_kawara", 0, 0, 5, 3),
                *wall_rows("gl_wall_sandstone", 0, 3, 5, 5, ground_floor=False),
                *wall_rows("jp_wall_stucco", 0, 5, 7, 5, ground_floor=True),
                # Lower right garage/den wing (x=5..7, y=2..6) with 2-row kawara roof
                *sloped_roof("jp_roof_kawara", 5, 2, 3, 2),
                *wall_rows("jp_wall_stucco", 5, 4, 7, 3, ground_floor=True),
                # Roof antenna on main slope
                p("jp_prop_antenna", 2, 1),
                # Main 2F veranda + lit casement
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_casement_lit", 3, 3),
                # Main 1F genkan + mailbox + parlor window
                p("m004_prop_mailbox_1x1", 1, 6),
                p("m004_door_genkan_1x1", 2, 6),
                p("jp_win_casement", 3, 6),
                # Lower right wing upper transom + 1F built-in garage
                p("jp_win_casement_lit", 6, 4),
                p("m004_door_garage_2x1", 5, 6),
            ],
        },

        # 08. Narrow pencil house (5x8) — tall 3F kyosho-jutaku
        {
            "id": "m004_08_narrow_pencil_house",
            "nameKo": "협소 필지 펜슬 하우스",
            "nameEn": "Narrow Suburban Pencil House",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 5,
            "height": 8,
            "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1}],
            "tags": ["협소주택", "펜슬하우스", "3층주택", "pencil-house", "narrow-home"],
            "stamps": [
                *flat_deck("jp_deck_conc", 0, 0, 5, 3),
                *wall_rows("gl_wall_civic_white", 0, 3, 6, 5, ground_floor=False),
                *wall_rows("jp_wall_tile", 0, 6, 8, 5, ground_floor=True),
                # Rooftop HVAC + TV antenna cleanly inside center parapet deck (y=1)
                p("jp_prop_hvac", 1, 1),
                p("jp_prop_antenna", 3, 1),
                # 3F narrow balcony & lit bedroom
                p("jp_win_balc", 1, 3),
                p("jp_win_casement_lit", 3, 3),
                # 2F main veranda & ribbon stair window
                p("m004_win_veranda_2x1", 1, 5),
                p("jp_win_ribbon", 3, 5),
                # 1F tight genkan + compact garage + AC duct
                p("m004_door_genkan_1x1", 1, 7),
                p("m004_door_garage_2x1", 2, 7),
                p("m004_prop_ac_pipes_1x1", 4, 7),
            ],
        },

        # 09. 2F steel-stair corpo apartment (10x6)
        {
            "id": "m004_09_steel_stair_corpo",
            "nameKo": "철제계단 2층 코포 아파트",
            "nameEn": "2F Steel-Stair Corpo Apartment",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "apartment",
            "width": 10,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}, {"x": 6, "y": 5, "w": 1, "h": 1}],
            "tags": ["코포", "아파토", "철제계단", "임대아파트", "corpo", "steel-stair-apartment"],
            "stamps": [
                *flat_deck("jp_deck_conc", 0, 0, 10, 3),
                *wall_rows("gl_wall_panelka", 0, 3, 6, 10, ground_floor=True),
                # Rooftop FRP tank, HVAC, antenna cleanly inside recessed concrete deck (y=1)
                p("jp_prop_tank", 1, 1),
                p("jp_prop_hvac", 4, 1),
                p("jp_prop_antenna", 7, 1),
                # 2F apartment balconies & windows aligned directly above stair landing
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_balc", 4, 3),
                p("m004_win_veranda_2x1", 6, 3),
                p("jp_win_casement_lit", 8, 3),
                # 1F street vending machine, dual apt doors, mailbox, AC, exterior steel stair
                p("jp_prop_vending_1x1", 0, 5),
                p("jp_door_apt_1x1", 2, 5),
                p("jp_win_casement", 3, 5),
                p("m004_prop_mailbox_1x1", 4, 5),
                p("jp_door_apt_1x1", 6, 5),
                p("jp_win_casement_lit", 7, 5),
                p("m004_prop_ac_pipes_1x1", 8, 5),
                p("m004_prop_apato_stair_1x2", 9, 4),
            ],
        },

        # 10. Duplex rental villa (8x6)
        {
            "id": "m004_10_duplex_rental_villa",
            "nameKo": "듀플렉스 임대 연립주택",
            "nameEn": "Suburban Duplex Rental Villa",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}, {"x": 5, "y": 5, "w": 1, "h": 1}],
            "tags": ["듀플렉스", "연립주택", "임대빌라", "duplex", "rental-villa"],
            "stamps": [
                *sloped_roof("jp_roof_blue", 0, 0, 8, 3),
                *wall_rows("jp_wall_stucco", 0, 3, 6, 8, ground_floor=True),
                # Shared center solar panel on solid slope row
                p("jp_prop_solar_2x1", 3, 1),
                # Symmetrical 2F twin verandas
                p("m004_win_veranda_2x1", 1, 3),
                p("m004_win_veranda_2x1", 5, 3),
                # Symmetrical 1F duplex entrances, mailboxes & parlor windows
                p("jp_win_casement_lit", 1, 5),
                p("m004_door_genkan_1x1", 2, 5),
                p("m004_prop_mailbox_1x1", 3, 5),
                p("m004_prop_ac_pipes_1x1", 4, 5),
                p("m004_door_genkan_1x1", 5, 5),
                p("jp_win_casement", 6, 5),
            ],
        },

        # 11. Garden terrace home (7x7)
        {
            "id": "m004_11_garden_terrace_home",
            "nameKo": "옥상 정원 테라스 하우스",
            "nameEn": "Rooftop Garden Terrace Home",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 7,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1}],
            "tags": ["옥상정원", "테라스하우스", "정원주택", "garden-terrace", "rooftop-garden"],
            "stamps": [
                *flat_deck("jp_deck_garden", 0, 0, 7, 3),
                *wall_rows("gl_wall_sandstone", 0, 3, 5, 7, ground_floor=False),
                *wall_rows("jp_wall_stucco", 0, 5, 7, 7, ground_floor=True),
                # Rooftop skylight + solar on solid garden deck
                p("gl_prop_skylight_2x1", 1, 1),
                p("jp_prop_solar_2x1", 4, 1),
                # 2F sunroom balcony & lit window
                p("jp_win_balc", 1, 3),
                p("m004_win_veranda_2x1", 3, 3),
                p("jp_win_casement_lit", 5, 3),
                # 1F genkan + green garden awning over wide terrace lounge glass
                p("m004_door_genkan_1x1", 1, 6),
                p("m004_prop_mailbox_1x1", 2, 6),
                p("jp_awning_green_2x1", 4, 5),
                p("jp_win_shop_2x1", 4, 6),
            ],
        },

        # 12. L-plan suburban house (8x7)
        {
            "id": "m004_12_lplan_suburban_house",
            "nameKo": "L자형 교외 주택",
            "nameEn": "L-Plan Suburban Family House",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 8,
            "height": 7,
            "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 1}],
            "tags": ["L자주택", "교외주택", "정원주택", "l-plan", "suburban-house"],
            "stamps": [
                # Left 2F main wing (x=0..4, y=0..6)
                *sloped_roof("jp_roof_kawara", 0, 0, 5, 3),
                *wall_rows("jp_wall_stucco", 0, 3, 5, 5, ground_floor=False),
                *wall_rows("jp_wall_machiya", 0, 5, 7, 5, ground_floor=True),
                # Right lower 1F tatami annex (x=5..7, y=2..6) with 2-row kawara roof
                *sloped_roof("jp_roof_kawara", 5, 2, 3, 2),
                *wall_rows("jp_wall_machiya", 5, 4, 7, 3, ground_floor=True),
                # Roof antenna on solid main slope
                p("jp_prop_antenna", 2, 1),
                # Main 2F veranda + shoji
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_shoji", 3, 3),
                # Main 1F genkan + lattice + mailbox
                p("m004_prop_mailbox_1x1", 1, 6),
                p("m004_door_genkan_1x1", 2, 6),
                p("jp_win_lattice", 3, 6),
                # Annex tatami shoji window & garden sliding door
                p("jp_win_shoji", 6, 4),
                p("jp_win_lattice", 5, 6),
                p("jp_win_shoji", 6, 6),
                p("m004_prop_ac_pipes_1x1", 7, 6),
            ],
        },

        # 13. Studio loft house (6x7)
        {
            "id": "m004_13_studio_loft_house",
            "nameKo": "스튜디오 로프트 주택",
            "nameEn": "Suburban Studio Loft House",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 6,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1}],
            "tags": ["로프트", "스튜디오주택", "아틀리에", "studio-loft", "atelier-home"],
            "stamps": [
                *sloped_roof("gl_roof_steel", 0, 0, 6, 3),
                *wall_rows("gl_wall_civic_white", 0, 3, 5, 6, ground_floor=False),
                *wall_rows("jp_wall_brick", 0, 5, 7, 6, ground_floor=True),
                # Rooftop studio skylight on solid slope row
                p("gl_prop_skylight_2x1", 2, 1),
                # Upper loft ribbon band
                p("jp_win_ribbon", 1, 3),
                p("jp_win_ribbon", 2, 3),
                p("jp_win_ribbon", 3, 3),
                p("jp_win_balc", 4, 3),
                # Lower studio awning + wide display window + genkan
                p("m004_door_genkan_1x1", 1, 6),
                p("m004_prop_mailbox_1x1", 2, 6),
                p("jp_awning_navy_2x1", 3, 5),
                p("jp_win_shop_2x1", 3, 6),
            ],
        },

        # 14. Commuter rowhouse (9x6)
        {
            "id": "m004_14_commuter_rowhouse",
            "nameKo": "통근자 타운하우스 연립",
            "nameEn": "Suburban Commuter Rowhouse",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 9,
            "height": 6,
            "doorEvents": [
                {"x": 1, "y": 5, "w": 1, "h": 1},
                {"x": 4, "y": 5, "w": 1, "h": 1},
                {"x": 7, "y": 5, "w": 1, "h": 1},
            ],
            "tags": ["타운하우스", "연립주택", "통근주택", "rowhouse", "townhouse"],
            "stamps": [
                *sloped_roof("jp_roof_kawara", 0, 0, 9, 3),
                *wall_rows("jp_wall_tile", 0, 3, 6, 9, ground_floor=True),
                p("jp_prop_antenna", 4, 1),
                # 3-unit 2F upper balconies & alternating lit windows with crisp spandrel below
                p("jp_win_balc", 1, 3),
                p("jp_win_casement_lit", 2, 3),
                p("jp_win_balc", 4, 3),
                p("jp_win_casement", 5, 3),
                p("jp_win_balc", 7, 3),
                p("jp_win_casement_lit", 8, 3),
                # 3 commuter front genkan doors + mailboxes + AC units
                p("m004_door_genkan_1x1", 1, 5),
                p("m004_prop_mailbox_1x1", 2, 5),
                p("m004_prop_ac_pipes_1x1", 3, 5),
                p("m004_door_genkan_1x1", 4, 5),
                p("m004_prop_mailbox_1x1", 5, 5),
                p("m004_prop_ac_pipes_1x1", 6, 5),
                p("m004_door_genkan_1x1", 7, 5),
                p("m004_prop_mailbox_1x1", 8, 5),
            ],
        },

        # 15. Brick-accent suburban home (7x6)
        {
            "id": "m004_15_brick_accent_home",
            "nameKo": "벽돌 포인트 교외 주택",
            "nameEn": "Brick-Accent Suburban Home",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 7,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
            "tags": ["벽돌주택", "양풍주택", "교외주택", "brick-accent", "yofu-house"],
            "stamps": [
                *sloped_roof("gl_roof_terra", 0, 0, 7, 3),
                *wall_rows("jp_wall_stucco", 0, 3, 4, 7, ground_floor=False),
                *wall_rows("jp_wall_brick", 0, 4, 6, 7, ground_floor=True),
                p("gl_prop_sat_dish", 5, 1),
                # 2F stucco veranda + warm casement
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_casement_lit", 4, 3),
                p("jp_win_casement", 5, 3),
                # 1F red-brick base + genkan + red awning garden bay
                p("m004_prop_mailbox_1x1", 1, 5),
                p("m004_door_genkan_1x1", 2, 5),
                p("jp_awning_red_2x1", 4, 4),
                p("jp_win_casement_lit", 4, 5),
                p("jp_win_casement", 5, 5),
            ],
        },

        # 16. Tiled-roof corner cottage (6x5)
        {
            "id": "m004_16_tiled_corner_cottage",
            "nameKo": "기와 코너 코티지 주택",
            "nameEn": "Tiled-Roof Suburban Corner Cottage",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 6,
            "height": 5,
            "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
            "tags": ["코티지", "소형주택", "단층주택", "cottage", "compact-house"],
            "stamps": [
                *sloped_roof("jp_roof_copper", 0, 0, 6, 2),
                *wall_rows("gl_wall_sandstone", 0, 2, 3, 6, ground_floor=False),
                *wall_rows("jp_wall_brick", 0, 3, 5, 6, ground_floor=True),
                # Upper attic/mezzanine cozy windows
                p("jp_win_shoji", 1, 2),
                p("jp_win_casement_lit", 3, 2),
                p("jp_win_shoji", 4, 2),
                # Ground floor hikido sliding entry + mailbox + cozy parlor window + AC
                p("m004_prop_mailbox_1x1", 1, 4),
                p("jp_door_sliding_1x1", 2, 4),
                p("jp_win_casement_lit", 3, 4),
                p("m004_prop_ac_pipes_1x1", 4, 4),
            ],
        },

        # 17. Hillside stepped home (8x8)
        {
            "id": "m004_17_hillside_stepped_home",
            "nameKo": "언덕 단차 스텝 주택",
            "nameEn": "Hillside Stepped Suburban Home",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 8,
            "height": 8,
            "doorEvents": [{"x": 5, "y": 7, "w": 1, "h": 1}],
            "tags": ["언덕주택", "단차주택", "스텝하우스", "hillside-home", "stepped-house"],
            "stamps": [
                # Upper left tall volume (x=0..4, y=0..7) with 3-row metal deck
                *flat_deck("jp_deck_metal", 0, 0, 5, 3),
                *wall_rows("gl_wall_sandstone", 0, 3, 6, 5, ground_floor=False),
                *wall_rows("jp_wall_tile", 0, 6, 8, 5, ground_floor=True),
                # Stepped right garden terrace wing (x=5..7, y=2..7) with 3-row garden deck
                *flat_deck("jp_deck_garden", 5, 2, 3, 3),
                *wall_rows("jp_wall_stucco", 5, 5, 6, 3, ground_floor=False),
                *wall_rows("jp_wall_tile", 5, 6, 8, 3, ground_floor=True),
                # Rooftop solar cleanly inside upper solid metal deck (y=1)
                p("jp_prop_solar_2x1", 1, 1),
                # Upper floor windows on main volume
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_casement_lit", 3, 3),
                p("jp_win_ribbon", 1, 5),
                p("jp_win_ribbon", 2, 5),
                p("jp_win_casement", 3, 5),
                # Right terrace wing mid-level window
                p("jp_win_balc", 6, 5),
                # Ground-level concrete plinth: garage under main + genkan on stepped wing
                p("m004_door_garage_2x1", 1, 7),
                p("m004_prop_ac_pipes_1x1", 3, 7),
                p("m004_door_genkan_1x1", 5, 7),
                p("m004_prop_mailbox_1x1", 6, 7),
            ],
        },

        # 18. Modern cedar-trim residence (7x6)
        {
            "id": "m004_18_cedar_trim_residence",
            "nameKo": "모던 삼나무 트림 주택",
            "nameEn": "Modern Cedar-Trim Suburban Residence",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 7,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
            "tags": ["목재주택", "삼나무", "모던주택", "cedar-trim", "modern-jp-house"],
            "stamps": [
                *sloped_roof("gl_roof_steel", 0, 0, 7, 3),
                *wall_rows("jp_wall_machiya", 0, 3, 4, 7, ground_floor=False),
                *wall_rows("gl_wall_civic_white", 0, 4, 6, 7, ground_floor=True),
                p("gl_prop_skylight_2x1", 2, 1),
                # Warm cedar 2F upper floor with veranda & koushi lattice
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_lattice", 4, 3),
                p("jp_win_casement_lit", 5, 3),
                # Crisp white modern 1F with genkan, mailbox & wide garden living window
                p("m004_prop_mailbox_1x1", 1, 5),
                p("m004_door_genkan_1x1", 2, 5),
                p("jp_win_shop_2x1", 4, 5),
                p("m004_prop_ac_pipes_1x1", 6, 5),
            ],
        },

        # 19. 3F narrow family home (5x9)
        {
            "id": "m004_19_narrow_3f_family",
            "nameKo": "3층 협소 가족 주택",
            "nameEn": "3F Narrow Suburban Family Home",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "house",
            "width": 5,
            "height": 9,
            "doorEvents": [{"x": 3, "y": 8, "w": 1, "h": 1}],
            "tags": ["3층주택", "협소가족주택", "도시주택", "3f-family-home", "narrow-3f"],
            "stamps": [
                *sloped_roof("jp_roof_blue", 0, 0, 5, 2),
                *wall_rows("jp_wall_tile", 0, 2, 6, 5, ground_floor=False),
                *wall_rows("jp_wall_stucco", 0, 6, 9, 5, ground_floor=True),
                # 3F bedrooms
                p("jp_win_balc", 1, 2),
                p("jp_win_casement_lit", 3, 2),
                # 2F main family living floor with veranda
                p("m004_win_veranda_2x1", 1, 4),
                p("jp_win_casement", 3, 4),
                # Mezzanine stair landing window
                p("jp_win_casement_lit", 1, 6),
                p("jp_win_casement", 3, 6),
                # 1F built-in garage + genkan + mailbox
                p("m004_door_garage_2x1", 1, 8),
                p("m004_door_genkan_1x1", 3, 8),
                p("m004_prop_mailbox_1x1", 4, 8),
            ],
        },

        # 20. Suburban 4-unit flat (10x6)
        {
            "id": "m004_20_suburban_4unit_flat",
            "nameKo": "교외 4세대 연립 아파토",
            "nameEn": "Suburban 4-Unit Wooden Apato Flat",
            "category": "residential",
            "style": "jp_suburban",
            "interior": "apartment",
            "width": 10,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}, {"x": 7, "y": 5, "w": 1, "h": 1}],
            "tags": ["4세대아파토", "연립아파토", "교외아파트", "4-unit-flat", "suburban-apato"],
            "stamps": [
                *sloped_roof("jp_roof_kawara", 0, 0, 10, 3),
                *wall_rows("jp_wall_stucco", 0, 3, 4, 10, ground_floor=False),
                *wall_rows("jp_wall_tile", 0, 4, 6, 10, ground_floor=True),
                # Grounded rooftop antenna & sat dish on solid slope row
                p("jp_prop_antenna", 2, 1),
                p("gl_prop_sat_dish", 7, 1),
                # 2F twin units (left & right wings flanking central exterior stair landing)
                p("m004_win_veranda_2x1", 1, 3),
                p("jp_win_casement_lit", 3, 3),
                p("jp_win_ribbon", 4, 3),
                p("jp_win_ribbon", 5, 3),
                p("jp_win_casement", 6, 3),
                p("m004_win_veranda_2x1", 7, 3),
                # 1F twin units + central exterior stair connected flush to 2F + mailboxes + AC units
                p("m004_prop_ac_pipes_1x1", 0, 5),
                p("jp_win_casement", 1, 5),
                p("jp_door_apt_1x1", 2, 5),
                p("jp_win_casement_lit", 3, 5),
                p("m004_prop_apato_stair_1x2", 4, 4),
                p("m004_prop_mailbox_1x1", 5, 5),
                p("jp_win_casement", 6, 5),
                p("jp_door_apt_1x1", 7, 5),
                p("jp_win_casement_lit", 8, 5),
                p("m004_prop_ac_pipes_1x1", 9, 5),
            ],
        },
    ]


def main() -> None:
    created_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Created {len(created_parts)} bespoke parts: {', '.join(created_parts)}")
    buildings = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, TITLE, buildings)


if __name__ == "__main__":
    main()
