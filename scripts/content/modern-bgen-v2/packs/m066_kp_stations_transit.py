"""Pack `m066_kp_stations_transit` — North Korean Train Stations, Metro Pavilions, Trolley Depots & Telecom Hubs (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `kp` (`packCode="m066"`).
Generates 6 strictly architectural bespoke `m066_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m066_kp_stations_transit/parts/
and compiles 20 distinct North Korean rail stations, deep-metro pavilions, trolleybus &
tramway depots, intercity bus terminals, post & telegraph halls, telecommunications hubs,
river ferry & coastal port terminals, aviation annex, locomotive repair workshops, and
grand railway headquarters via `build_modern_pack`.

Strict architectural & technical guarantees:
  - Strictly architectural (zero political portraits, zero real slogans)
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32)
  - True 2-layer compilation (`pixelDiff=0`)
  - >= 2 roof rows on every roof segment
  - Grounded rooftop props only on solid roof cells (zero floating islands)
  - Flush bottom-row `doorEvents`, zero opening overlap
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.modern2000_lib import (  # noqa: E402
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
)
from building_gen.modern_art_primitives import _fill, _set  # noqa: E402

PACK_ID = "m066_kp_stations_transit"
PACK_CODE = "m066"
REGION = "kp"
TITLE = "북한 기차역·지하철·우체국·교통 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Strictly Architectural Bespoke Parts (`m066_*`)
# ---------------------------------------------------------------------------

def _assert_single_8conn(im: Image.Image, pid: str) -> None:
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
                    if 0 <= ny < h:
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            nx = x + dx
                            if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 connected component, got {comps}"


def make_m066_prop_clock_tower_2x2() -> Image.Image:
    """Pyongyang-Station inspired neoclassical stone & jade-teal stepped clock turret (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    md_out = rc("midori", 0)
    md_dk = rc("midori", 2)
    md_mid = rc("midori", 4)
    md_hi = rc("midori", 6)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    sr_out = rc("steel", 0)
    sr_mid = rc("steel", 3)
    wh = rc("white", 6)

    # Tier 1: Solid grounded granite-and-cream plinth (x=3..29, y=25..31)
    _fill(im, 3, 25, 29, 31, st_out)
    _fill(im, 4, 25, 28, 27, cr_top)
    _fill(im, 4, 27, 28, 30, cr_mid)
    for bx in (7, 13, 19, 25):
        _fill(im, bx, 27, bx + 1, 30, st_mid)
    _fill(im, 3, 30, 29, 31, st_out)

    # Tier 2: Neoclassical cream limestone clock chamber (x=6..26, y=13..25)
    _fill(im, 6, 13, 26, 25, st_out)
    _fill(im, 7, 14, 25, 24, cr_hi)
    # Sunlit left pilaster & shaded right pilaster
    _fill(im, 7, 14, 9, 24, cr_top)
    _fill(im, 9, 14, 10, 24, cr_lo)
    _fill(im, 22, 14, 23, 24, st_mid)
    _fill(im, 23, 14, 25, 24, cr_mid)
    # Classical cornice collar under cupola
    _fill(im, 5, 12, 27, 14, st_out)
    _fill(im, 6, 12, 26, 13, wh)
    _fill(im, 6, 13, 26, 14, yl_mid)

    # Round gilded-bezel station clock face (center x=16, y=19, radius 4.5)
    _fill(im, 12, 15, 20, 23, yl_lo)
    _fill(im, 11, 16, 21, 22, yl_lo)
    _fill(im, 13, 15, 19, 23, yl_hi)
    _fill(im, 12, 16, 20, 22, yl_mid)
    _fill(im, 13, 16, 19, 22, wh)
    _fill(im, 14, 16, 18, 17, cr_top)
    # Clock hands (10:10) & cardinal ticks
    _set(im, 16, 16, sr_mid)
    _set(im, 16, 21, sr_mid)
    _set(im, 13, 19, sr_mid)
    _set(im, 18, 19, sr_mid)
    _set(im, 15, 19, sr_out)
    _set(im, 16, 19, sr_out)
    _set(im, 14, 18, sr_out)
    _set(im, 17, 18, sr_out)
    _set(im, 18, 17, sr_out)

    # Tier 3: Stepped glazed jade-green pyramidal cupola roof (y=6..12)
    for row in range(6):
        y = 6 + row
        inset = 12 - row
        x0 = max(5, inset)
        x1 = min(27, 32 - inset)
        _fill(im, x0, y, x1, y + 1, md_out)
        if x1 - x0 >= 4:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, md_mid)
            _fill(im, x0 + 1, y, min(x0 + 3, x1 - 1), y + 1, md_hi)
            _fill(im, max(x0 + 1, x1 - 3), y, x1 - 1, y + 1, md_dk)
            # Crisp plastered white central hip rib
            _set(im, 15, y, wh)
            _set(im, 16, y, cr_hi)

    # Tier 4: Strictly geometric gilded architectural spire finial (y=1..6)
    _fill(im, 14, 4, 18, 6, yl_lo)
    _fill(im, 15, 4, 17, 6, yl_hi)
    _fill(im, 15, 1, 17, 4, yl_mid)
    _set(im, 15, 1, wh)
    _set(im, 16, 2, yl_hi)
    return im


def make_m066_sign_station_arch_2x1() -> Image.Image:
    """Monumental cream-granite & jade-teal railway station fascia plaque with geometric rosette (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Stepped classical limestone arch crest (x=8..24, y=1..3)
    _fill(im, 8, 1, 24, 3, st_out)
    _fill(im, 9, 2, 23, 3, cr_hi)
    _fill(im, 13, 1, 19, 2, yl_mid)

    # Main carved cream-granite signboard frame (x=1..31, y=3..14)
    _fill(im, 1, 3, 31, 14, st_out)
    _fill(im, 2, 3, 30, 4, wh)
    _fill(im, 2, 4, 30, 13, cr_mid)
    # Recessed deep jade-teal plaque field
    _fill(im, 3, 4, 29, 12, tl_out)
    _fill(im, 4, 5, 28, 11, tl_dk)
    _fill(im, 4, 5, 28, 6, tl_mid)

    # Central geometric brass transit wheel / clock rosette (x=13..19, y=5..11)
    _fill(im, 14, 5, 18, 11, yl_lo)
    _fill(im, 13, 6, 19, 10, yl_mid)
    _fill(im, 15, 6, 17, 10, yl_hi)
    _set(im, 15, 7, wh)
    _set(im, 16, 8, tl_dk)

    # Flanking purely geometric architectural bars (no real slogans)
    for bx in (5, 8, 10, 21, 23, 26):
        _fill(im, bx, 7, bx + 2, 9, cr_hi)
        _set(im, bx, 7, wh)
    _fill(im, 5, 10, 12, 11, tl_hi)
    _fill(im, 20, 10, 27, 11, tl_hi)

    # Grounded stone mounting corbels flush at bottom (y=13..15)
    _fill(im, 2, 13, 30, 14, st_mid)
    _fill(im, 4, 14, 8, 15, st_lo)
    _fill(im, 24, 14, 28, 15, st_lo)
    return im


def make_m066_sign_metro_m_2x1() -> Image.Image:
    """Classical marble & jade deep-metro entrance fascia with geometric 'M' arch emblem & globe lamps (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    md_dk = rc("midori", 1)
    md_mid = rc("midori", 4)
    rd_dk = rc("red", 1)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Flanking warm amber architectural globe lamps on top marble pedestals (x=3..6 & 26..29)
    for gx in (3, 26):
        _fill(im, gx, 1, gx + 3, 4, st_out)
        _fill(im, gx + 1, 1, gx + 2, 3, yl_hi)
        _set(im, gx + 1, 1, wh)

    # Classical cream-marble fascia housing (x=1..31, y=3..14)
    _fill(im, 1, 3, 31, 14, st_out)
    _fill(im, 2, 3, 30, 5, wh)
    _fill(im, 2, 5, 30, 12, cr_hi)
    _fill(im, 2, 11, 30, 13, md_mid)
    _fill(im, 2, 12, 30, 13, md_dk)

    # Fluted marble side pilasters
    for px in (4, 7, 24, 27):
        _fill(im, px, 5, px + 1, 11, st_mid)
        _fill(im, px + 1, 5, px + 2, 11, wh)

    # Central sculpted metro tunnel arch medallion (x=10..22, y=2..13)
    _fill(im, 11, 2, 21, 13, st_out)
    _fill(im, 10, 4, 22, 13, st_out)
    _fill(im, 12, 3, 20, 12, cr_mid)
    _fill(im, 11, 5, 21, 12, wh)
    # Bold crimson-and-gold geometric 'M' metro emblem (x=13..19, y=5..10)
    for my in range(5, 11):
        _set(im, 13, my, rd_mid)
        _set(im, 19, my, rd_mid)
    _set(im, 13, 5, rd_hi)
    _set(im, 14, 6, rd_hi)
    _set(im, 15, 7, rd_mid)
    _set(im, 16, 8, rd_dk)
    _set(im, 17, 7, rd_mid)
    _set(im, 18, 6, rd_hi)
    _set(im, 19, 5, rd_hi)
    # Gold keystone highlight above arch
    _fill(im, 15, 3, 17, 4, yl_mid)

    # Under-sign marble shadow
    _fill(im, 2, 14, 30, 15, st_lo)
    return im


def make_m066_door_depot_bay_2x1() -> Image.Image:
    """Trolleybus / tramway / locomotive depot wide double steel rolling bay door (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out = rc("concrete", 0)
    cn_lo = rc("concrete", 2)
    cn_mid = rc("concrete", 4)
    cn_hi = rc("concrete", 6)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    tl_dk = rc("teal", 1)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 6)
    yl_mid = rc("yellow", 4)
    as_dk = rc("asphalt", 1)

    # Concrete industrial lintel & overhead wire bracket mounts (y=0..4)
    _fill(im, 1, 0, 31, 4, cn_out)
    _fill(im, 2, 1, 30, 2, cn_hi)
    _fill(im, 2, 2, 30, 3, tl_mid)
    _fill(im, 2, 3, 30, 4, tl_dk)
    # Overhead trolley insulator lugs on top lintel
    _fill(im, 6, 0, 9, 2, st_hi)
    _fill(im, 23, 0, 26, 2, st_hi)

    # Heavy concrete side piers + safety hazard bands (x=1..5 & 27..31, y=4..15)
    _fill(im, 1, 4, 31, 16, st_out)
    _fill(im, 2, 4, 5, 14, cn_mid)
    _fill(im, 2, 4, 3, 14, cn_hi)
    _fill(im, 27, 4, 30, 14, cn_lo)
    for hy in (8, 10, 12):
        _set(im, 4, hy, yl_mid)
        _set(im, 4, hy + 1, as_dk)
        _set(im, 27, hy, yl_mid)
        _set(im, 27, hy + 1, as_dk)

    # Upper industrial multi-pane glazed transom strip (x=5..27, y=4..7)
    _fill(im, 5, 4, 27, 7, st_out)
    for gx in (6, 11, 17, 22):
        _fill(im, gx, 5, gx + 4, 7, gl_mid)
        _fill(im, gx, 5, gx + 4, 6, gl_dk)
        _set(im, gx + 1, 6, gl_hi)

    # Wide corrugated teal-and-steel double rolling doors (x=5..27, y=7..14)
    _fill(im, 5, 7, 27, 14, st_mid)
    for ry in range(7, 14, 2):
        _fill(im, 5, ry, 27, ry + 1, st_lo)
        _fill(im, 5, ry + 1, 27, ry + 2, st_hi)
    # Industrial teal lower door kick-panel band (y=11..13)
    _fill(im, 5, 11, 27, 13, tl_mid)
    _fill(im, 5, 11, 27, 12, tl_hi)
    # Central vertical meeting stile between left & right bay leaves
    _fill(im, 15, 7, 17, 14, st_out)
    _set(im, 14, 10, yl_mid)
    _set(im, 17, 10, yl_mid)

    # Flush concrete driveway apron threshold (y=14..16)
    _fill(im, 1, 14, 31, 15, cn_mid)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def make_m066_prop_radio_mast_2x2() -> Image.Image:
    """Grounded telecommunications & broadcast steel lattice tower on concrete base (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    cn_out = rc("concrete", 0)
    cn_lo = rc("concrete", 2)
    cn_mid = rc("concrete", 4)
    cn_hi = rc("concrete", 6)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    tl_mid = rc("teal", 4)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    cw_hi = rc("coolwhite", 5)
    wh = rc("white", 6)
    or_hi = rc("orange", 5)

    # Grounded concrete transmitter plinth (x=5..27, y=24..31)
    _fill(im, 5, 24, 27, 31, cn_out)
    _fill(im, 6, 25, 26, 27, cn_hi)   # 3/4 top deck
    _fill(im, 6, 27, 26, 28, tl_mid)  # teal fascia band
    _fill(im, 6, 28, 26, 30, cn_mid)
    _fill(im, 13, 27, 19, 30, st_out)  # steel service hatch
    _fill(im, 14, 28, 18, 30, st_mid)
    _fill(im, 5, 30, 27, 31, cn_out)

    # Tapered red-and-white aviation-banded steel lattice mast (y=6..25)
    for y in range(6, 25):
        t = (y - 6) / 18.0
        half_w = int(round(1.5 + t * 5.0))
        x0 = 16 - half_w
        x1 = 16 + half_w
        is_red = ((y - 6) // 4) % 2 == 0
        leg_col = rd_mid if is_red else cw_hi
        hi_col = rd_hi if is_red else wh
        # Left & right structural truss legs
        _set(im, x0, y, st_out)
        _set(im, x0 + 1, y, hi_col)
        _set(im, x1 - 1, y, leg_col)
        _set(im, x1, y, st_out)
        # Horizontal struts every 4px
        if (y - 6) % 4 == 0 or y == 24:
            _fill(im, x0 + 1, y, x1, y + 1, leg_col)
        else:
            # Diagonal X-bracing pixels connecting legs (strictly 8-connected)
            rel = (y - 6) % 4
            span = max(1, (x1 - 1) - (x0 + 1))
            dx1 = x0 + 1 + int(round(span * rel / 4.0))
            dx2 = x1 - 1 - int(round(span * rel / 4.0))
            _set(im, dx1, y, st_mid)
            _set(im, dx2, y, st_lo)
        # Central coaxial vertical riser spine
        _set(im, 16, y, st_lo if y % 2 == 0 else st_hi)

    # Twin horizontal microwave relay dishes mounted onto lattice at y=14..18
    # Horizontal mounting crossbar connecting both dishes cleanly to mast
    _fill(im, 8, 15, 24, 17, st_out)
    _fill(im, 9, 15, 23, 16, st_hi)
    # Left circular relay drum (x=7..11, y=13..18)
    _fill(im, 7, 13, 11, 18, st_out)
    _fill(im, 8, 14, 10, 17, cw_hi)
    _set(im, 8, 14, wh)
    # Right circular relay drum (x=21..25, y=13..18)
    _fill(im, 21, 13, 25, 18, st_out)
    _fill(im, 22, 14, 24, 17, st_hi)
    _set(im, 22, 14, wh)

    # Slim top broadcast needle & aviation warning beacon (y=1..6)
    _fill(im, 15, 2, 17, 6, st_out)
    _fill(im, 16, 2, 17, 6, cw_hi)
    _fill(im, 15, 1, 17, 3, rd_hi)
    _set(im, 15, 1, or_hi)
    return im


def make_m066_prop_post_crest_2x1() -> Image.Image:
    """Classical Post & Telegraph carved stone frieze with gilded envelope-and-wings architectural emblem (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    nv_dk = rc("navy", 1)
    bl_mid = rc("blue", 3)
    tl_mid = rc("teal", 3)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Low triangular stone crest cap (x=8..24, y=1..3)
    _fill(im, 8, 2, 24, 3, st_out)
    _fill(im, 11, 1, 21, 3, st_out)
    _fill(im, 12, 2, 20, 3, cr_hi)

    # Stone cornice frame (x=1..31, y=3..14)
    _fill(im, 1, 3, 31, 14, st_out)
    _fill(im, 2, 3, 30, 4, wh)
    _fill(im, 2, 4, 30, 13, cr_mid)
    # Deep blue-teal enameled interior panel
    _fill(im, 3, 4, 29, 12, nv_dk)
    _fill(im, 4, 5, 28, 11, bl_mid)
    _fill(im, 4, 10, 28, 11, tl_mid)

    # Stylized golden geometric wings flanking central envelope (x=6..12 & x=20..26)
    _fill(im, 6, 6, 12, 7, yl_hi)
    _fill(im, 7, 7, 12, 8, yl_mid)
    _fill(im, 9, 8, 12, 9, yl_lo)
    _fill(im, 20, 6, 26, 7, yl_hi)
    _fill(im, 20, 7, 25, 8, yl_mid)
    _fill(im, 20, 8, 23, 9, yl_lo)

    # Crisp white-and-gold postal envelope icon in center (x=12..20, y=5..10)
    _fill(im, 12, 5, 20, 10, yl_lo)
    _fill(im, 13, 6, 19, 9, wh)
    # Envelope flap V-line
    _set(im, 13, 6, yl_mid)
    _set(im, 14, 7, yl_mid)
    _set(im, 15, 8, yl_lo)
    _set(im, 16, 8, yl_lo)
    _set(im, 17, 7, yl_mid)
    _set(im, 18, 6, yl_mid)

    # Dentil stone sill & shadow underneath
    _fill(im, 2, 13, 30, 14, st_mid)
    _fill(im, 2, 14, 30, 15, st_lo)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m066_prop_clock_tower_2x2", make_m066_prop_clock_tower_2x2()),
        ("m066_sign_station_arch_2x1", make_m066_sign_station_arch_2x1()),
        ("m066_sign_metro_m_2x1", make_m066_sign_metro_m_2x1()),
        ("m066_door_depot_bay_2x1", make_m066_door_depot_bay_2x1()),
        ("m066_prop_radio_mast_2x2", make_m066_prop_radio_mast_2x2()),
        ("m066_prop_post_crest_2x1", make_m066_prop_post_crest_2x1()),
    ]
    ids: list[str] = []
    for pid, im in specs:
        _assert_single_8conn(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Composition Helpers
# ---------------------------------------------------------------------------

def add_deck(stamps: list[dict[str, Any]], deck: str, x: int, y: int, w: int, h: int) -> None:
    assert w >= 2 and h >= 2, f"Deck {deck} must be >= 2x2, got {w}x{h}"
    stamps.append({
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{deck}_nw", "n": f"{deck}_n", "ne": f"{deck}_ne",
        "w_edge": f"{deck}_w", "center": [f"{deck}_cA", f"{deck}_cB"], "e_edge": f"{deck}_e",
        "sw": f"{deck}_sw", "s": f"{deck}_s", "se": f"{deck}_se",
    })


def add_sloped_roof(stamps: list[dict[str, Any]], roof: str, x: int, y: int, w: int, h: int) -> None:
    assert w >= 2 and h >= 2, f"Sloped roof {roof} must have >= 2 rows, got {w}x{h}"
    stamps.append({
        "macro": "wall_span", "x": x, "y": y, "w": w,
        "left": f"{roof}_ridge_l", "mids": [f"{roof}_ridge_m"], "right": f"{roof}_ridge_r",
    })
    for ry in range(y + 1, y + h - 1):
        stamps.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{roof}_slope_l", "mids": [f"{roof}_slope_mA", f"{roof}_slope_mB"], "right": f"{roof}_slope_r",
        })
    stamps.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{roof}_eave_l", "mids": [f"{roof}_eave_m"], "right": f"{roof}_eave_r",
    })


def add_walls(stamps: list[dict[str, Any]], wall: str, x: int, y: int, w: int, h: int, ground_y: int) -> None:
    for ry in range(y, y + h):
        if ry == ground_y:
            stamps.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{wall}_gf_l", "mids": [f"{wall}_gf_m"], "right": f"{wall}_gf_r",
            })
        else:
            stamps.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{wall}_l", "mids": [f"{wall}_mA", f"{wall}_mB"], "right": f"{wall}_r",
            })


def put(stamps: list[dict[str, Any]], part: str, x: int, y: int) -> None:
    stamps.append({"part": part, "x": x, "y": y})


def put_row(stamps: list[dict[str, Any]], part: str, xs: list[int] | range, y: int) -> None:
    for cx in xs:
        stamps.append({"part": part, "x": cx, "y": y})


# ---------------------------------------------------------------------------
# 20 Distinct North Korean Stations, Metro, Trolley Depots & Telecom Hubs
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Pyongyang-Style Neoclassical Clock-Tower Rail Terminal (14x11)
    st: list[dict[str, Any]] = []
    # Broad neoclassical side wings (y=4..10) + raised central hall (x=4..9, y=0..10)
    add_deck(st, "kp_deck_cream", 0, 4, 14, 2)
    add_walls(st, "kp_wall_cream", 0, 6, 14, 5, ground_y=10)
    add_deck(st, "kp_deck_cream", 4, 0, 6, 3)
    add_walls(st, "kp_wall_cream", 4, 3, 6, 8, ground_y=10)
    # Grounded rooftop clock turret on central 6x3 deck + wing rooftop mechanicals
    put(st, "m066_prop_clock_tower_2x2", 6, 0)
    put(st, "kp_prop_hvac", 1, 4)
    put(st, "kp_prop_antenna", 2, 4)
    put(st, "kp_prop_antenna", 11, 4)
    put(st, "kp_prop_hvac", 12, 4)
    # Upper central portico arches & station fascia
    put(st, "kp_win_monument_arch", 5, 3)
    put(st, "m066_sign_station_arch_2x1", 6, 3)
    put(st, "kp_win_monument_arch", 8, 3)
    put_row(st, "kp_win_monument_arch", [5, 6, 7, 8], 4)
    put(st, "kp_prop_mosaic_2x1", 6, 5)
    put(st, "kp_win_casement_lit", 5, 5)
    put(st, "kp_win_casement_lit", 8, 5)
    # Side wings + central grand colonnade floors (y=6..9)
    put_row(st, "kp_win_monument_arch", [1, 2, 3, 5, 6, 7, 8, 10, 11, 12], 6)
    put_row(st, "kp_win_casement_lit", [1, 2, 3, 10, 11, 12], 7)
    put_row(st, "kp_win_monument_arch", [5, 6, 7, 8], 7)
    put_row(st, "kp_win_monument_arch", [1, 2, 3, 10, 11, 12], 8)
    put(st, "kp_sign_civic_red_2x1", 6, 8)
    put(st, "kp_win_monument_arch", 5, 8)
    put(st, "kp_win_monument_arch", 8, 8)
    put(st, "kp_awning_teal_2x1", 1, 9)
    put(st, "kp_prop_mosaic_2x1", 6, 9)
    put(st, "kp_awning_teal_2x1", 11, 9)
    # Ground-floor triple colonnade entrances (flush bottom y=10)
    put(st, "kp_door_colonnade_2x1", 1, 10)
    put(st, "kp_win_monument_arch", 3, 10)
    put(st, "kp_win_monument_arch", 5, 10)
    put(st, "kp_door_colonnade_2x1", 6, 10)
    put(st, "kp_win_monument_arch", 8, 10)
    put(st, "kp_win_monument_arch", 10, 10)
    put(st, "kp_door_colonnade_2x1", 11, 10)
    buildings.append({
        "id": "m066_kp_pyongyang_station",
        "nameKo": "평양역풍 신고전 시계탑 철도역",
        "nameEn": "Pyongyang-Style Neoclassical Clock-Tower Rail Terminal",
        "category": "transit",
        "style": "kp_neoclassical_station",
        "interior": "station",
        "width": 14, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["평양역", "중앙역", "기차역", "시계탑", "신고전주의", "철도터미널", "pyongyang-station", "rail-terminal", "clock-tower"],
        "stamps": st,
    })

    # 2. Provincial Brick-and-Plaster Train Station (10x7)
    st = []
    add_sloped_roof(st, "kp_roof_giwa", 0, 2, 10, 2)
    add_walls(st, "kp_wall_rural", 0, 4, 10, 3, ground_y=6)
    add_sloped_roof(st, "kp_roof_giwa", 3, 0, 4, 2)
    add_walls(st, "kp_wall_coral", 3, 2, 4, 5, ground_y=6)
    # Central symmetrical pediment fascia & windows
    put(st, "kp_win_casement_lit", 4, 2)
    put(st, "kp_win_casement_lit", 5, 2)
    put(st, "m066_sign_station_arch_2x1", 4, 3)
    put_row(st, "kp_win_casement", [1, 2, 7, 8], 4)
    put_row(st, "kp_win_monument_arch", [4, 5], 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 7, 8], 5)
    put(st, "kp_awning_red_2x1", 4, 5)
    put(st, "kp_door_rural_1x1", 1, 6)
    put(st, "kp_win_casement", 2, 6)
    put(st, "kp_door_colonnade_2x1", 4, 6)
    put(st, "kp_win_casement", 7, 6)
    put(st, "kp_door_rural_1x1", 8, 6)
    buildings.append({
        "id": "m066_kp_provincial_station",
        "nameKo": "지방 벽돌·회벽 기차역",
        "nameEn": "Provincial Brick-and-Plaster Train Station",
        "category": "transit",
        "style": "kp_provincial_station",
        "interior": "station",
        "width": 10, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 1, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["지방역", "간이역", "기차역", "기와지붕", "회벽", "철도", "provincial-station", "train-station", "railway"],
        "stamps": st,
    })

    # 3. Deep-Metro Classical Marble Entrance Pavilion (8x7)
    st = []
    add_deck(st, "kp_deck_cream", 0, 0, 8, 3)
    add_walls(st, "kp_wall_cream", 0, 3, 8, 4, ground_y=6)
    # Classical dome rotunda grounded on 8x3 marble deck
    put(st, "gl_prop_dome_2x2", 3, 0)
    put(st, "kp_prop_hvac", 1, 1)
    put(st, "kp_prop_hvac", 6, 1)
    # Marble arcade facade + deep-metro 'M' fascia
    put(st, "kp_win_monument_arch", 1, 3)
    put(st, "m066_sign_metro_m_2x1", 3, 3)
    put(st, "kp_win_monument_arch", 6, 3)
    put_row(st, "kp_win_monument_arch", [1, 2, 5, 6], 4)
    put(st, "kp_prop_mosaic_2x1", 3, 4)
    put_row(st, "kp_win_monument_arch", [1, 2, 5, 6], 5)
    put(st, "kp_awning_teal_2x1", 3, 5)
    put(st, "kp_win_monument_arch", 1, 6)
    put(st, "kp_door_colonnade_2x1", 3, 6)
    put(st, "kp_win_monument_arch", 6, 6)
    buildings.append({
        "id": "m066_kp_deep_metro_marble",
        "nameKo": "심층 지하철 대리석 고전 출입구",
        "nameEn": "Deep-Metro Classical Marble Entrance Pavilion",
        "category": "transit",
        "style": "kp_classical_metro",
        "interior": "station",
        "width": 8, "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["평양지하철", "지하철역", "대리석", "고전누각", "출입구", "metro", "subway-pavilion", "marble"],
        "stamps": st,
    })

    # 4. Modern Glass Metro Headhouse (8x6)
    st = []
    add_deck(st, "gl_deck_steel", 0, 0, 8, 2)
    add_walls(st, "gl_wall_glass_dubai", 0, 2, 8, 4, ground_y=5)
    put(st, "kp_prop_hvac", 1, 0)
    put(st, "gl_prop_skylight_2x1", 3, 0)
    put(st, "kp_prop_antenna", 6, 0)
    put(st, "kp_win_ribbon", 1, 2)
    put(st, "m066_sign_metro_m_2x1", 3, 2)
    put(st, "kp_win_ribbon", 6, 2)
    put_row(st, "kp_win_ribbon", [1, 2, 3, 4, 5, 6], 3)
    put(st, "gl_win_shop_2x1", 1, 4)
    put(st, "kp_awning_teal_2x1", 3, 4)
    put(st, "gl_win_shop_2x1", 5, 4)
    put(st, "kp_win_shop_2x1", 1, 5)
    put(st, "gl_door_terminal_2x1", 3, 5)
    put(st, "kp_win_shop_2x1", 5, 5)
    buildings.append({
        "id": "m066_kp_modern_metro_glass",
        "nameKo": "현대식 유리 지하철 출입구",
        "nameEn": "Modern Glass Metro Headhouse",
        "category": "transit",
        "style": "kp_modern_metro",
        "interior": "station",
        "width": 8, "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["지하철", "유리출입구", "현대역사", "전철", "metro-headhouse", "glass-pavilion", "subway"],
        "stamps": st,
    })

    # 5. Trolleybus Depot & Maintenance Barn (12x7)
    st = []
    add_sloped_roof(st, "kp_roof_slate", 0, 2, 12, 2)
    add_walls(st, "kp_wall_panel", 0, 4, 12, 3, ground_y=6)
    add_deck(st, "gl_deck_steel", 4, 0, 4, 2)
    add_walls(st, "gl_wall_industrial", 4, 2, 4, 5, ground_y=6)
    put(st, "kp_prop_hvac", 5, 0)
    put(st, "kp_prop_antenna", 6, 0)
    put(st, "gl_win_factory_2x1", 5, 2)
    put(st, "kp_sign_civic_red_2x1", 5, 3)
    put(st, "gl_win_factory_2x1", 1, 4)
    put(st, "gl_win_factory_2x1", 5, 4)
    put(st, "gl_win_factory_2x1", 9, 4)
    put(st, "kp_win_casement_lit", 1, 5)
    put(st, "kp_win_casement", 2, 5)
    put(st, "kp_win_ribbon", 5, 5)
    put(st, "kp_win_ribbon", 6, 5)
    put(st, "kp_win_casement", 9, 5)
    put(st, "kp_win_casement_lit", 10, 5)
    # Symmetrical triple wide trolleybus bay doors
    put(st, "m066_door_depot_bay_2x1", 1, 6)
    put(st, "gl_door_loading_2x1", 5, 6)
    put(st, "m066_door_depot_bay_2x1", 9, 6)
    buildings.append({
        "id": "m066_kp_trolleybus_depot",
        "nameKo": "무궤도전차 차고·정비고",
        "nameEn": "Trolleybus Depot & Maintenance Barn",
        "category": "transit",
        "style": "kp_industrial_depot",
        "interior": "garage",
        "width": 12, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["무궤도전차", "트롤리버스", "차고지", "정비고", "버스기지", "trolleybus", "depot", "maintenance-barn"],
        "stamps": st,
    })

    # 6. Tramway Dispatch Station (9x7)
    st = []
    add_deck(st, "kp_deck_teal", 0, 2, 6, 2)
    add_walls(st, "kp_wall_mint", 0, 4, 6, 3, ground_y=6)
    add_deck(st, "kp_deck_conc", 5, 0, 4, 2)
    add_walls(st, "kp_wall_panel", 5, 2, 4, 5, ground_y=6)
    put(st, "kp_prop_antenna", 6, 0)
    put(st, "kp_prop_hvac", 7, 0)
    put(st, "kp_prop_solar_2x1", 1, 2)
    put_row(st, "kp_win_ribbon", [6, 7], 2)
    put_row(st, "kp_win_casement_lit", [6, 7], 3)
    put(st, "m066_sign_station_arch_2x1", 1, 4)
    put(st, "kp_win_casement", 3, 4)
    put_row(st, "kp_win_ribbon", [6, 7], 4)
    put(st, "kp_awning_teal_2x1", 1, 5)
    put(st, "kp_win_casement_lit", 3, 5)
    put_row(st, "kp_win_casement_lit", [6, 7], 5)
    put(st, "m066_door_depot_bay_2x1", 1, 6)
    put(st, "kp_door_apt_2x1", 6, 6)
    buildings.append({
        "id": "m066_kp_tramway_dispatch",
        "nameKo": "노면전차 배차·관제역",
        "nameEn": "Tramway Dispatch Station",
        "category": "transit",
        "style": "kp_pastel_transit",
        "interior": "station",
        "width": 9, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["노면전차", "궤도전차", "배차장", "관제역", "전차기지", "tramway", "dispatch", "transit"],
        "stamps": st,
    })

    # 7. Intercity Bus Terminal Hall (12x8)
    st = []
    add_deck(st, "kp_deck_teal", 0, 2, 12, 2)
    add_walls(st, "kp_wall_mint", 0, 4, 12, 4, ground_y=7)
    add_deck(st, "kp_deck_cream", 3, 0, 6, 2)
    add_walls(st, "kp_wall_cream", 3, 2, 6, 6, ground_y=7)
    put(st, "gl_prop_skylight_2x1", 5, 0)
    put(st, "kp_prop_hvac", 1, 2)
    put(st, "kp_prop_solar_2x1", 9, 2)
    put(st, "kp_win_ribbon", 4, 2)
    put(st, "m066_sign_station_arch_2x1", 5, 2)
    put(st, "kp_win_ribbon", 7, 2)
    put_row(st, "kp_win_ribbon", [4, 5, 6, 7], 3)
    put_row(st, "kp_win_balc_sym", [1, 2, 9, 10], 4)
    put(st, "kp_prop_mosaic_2x1", 5, 4)
    put(st, "kp_win_monument_arch", 4, 4)
    put(st, "kp_win_monument_arch", 7, 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 9, 10], 5)
    put(st, "kp_win_shop_2x1", 4, 5)
    put(st, "kp_win_shop_2x1", 6, 5)
    put(st, "kp_awning_teal_2x1", 1, 6)
    put(st, "kp_awning_red_2x1", 5, 6)
    put(st, "kp_awning_teal_2x1", 9, 6)
    put(st, "gl_door_terminal_2x1", 1, 7)
    put(st, "kp_door_colonnade_2x1", 5, 7)
    put(st, "gl_door_terminal_2x1", 9, 7)
    buildings.append({
        "id": "m066_kp_intercity_bus_terminal",
        "nameKo": "시외버스 종합터미널",
        "nameEn": "Intercity Bus Terminal Hall",
        "category": "transit",
        "style": "kp_modern_terminal",
        "interior": "station",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["시외버스", "버스터미널", "여객터미널", "대합실", "bus-terminal", "intercity", "transit-hall"],
        "stamps": st,
    })

    # 8. Central Post & Telegraph Stone Building (12x10)
    st = []
    add_deck(st, "kp_deck_cream", 0, 3, 12, 2)
    add_walls(st, "kp_wall_cream", 0, 5, 12, 5, ground_y=9)
    add_deck(st, "kp_deck_teal", 3, 0, 6, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 6, 7, ground_y=9)
    # Grounded classical dome & flanking telegraph antennas (distinct from #1 clock tower)
    put(st, "gl_prop_dome_2x2", 5, 0)
    put(st, "kp_prop_antenna", 4, 1)
    put(st, "gl_prop_sat_dish", 7, 1)
    put(st, "kp_prop_hvac", 1, 3)
    put(st, "kp_prop_hvac", 10, 3)
    # Upper central frieze & arched stone windows
    put(st, "kp_win_monument_arch", 4, 3)
    put(st, "m066_prop_post_crest_2x1", 5, 3)
    put(st, "kp_win_monument_arch", 7, 3)
    put_row(st, "kp_win_monument_arch", [4, 5, 6, 7], 4)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 5, 6, 7, 9, 10], 5)
    put_row(st, "kp_win_casement_lit", [1, 2, 9, 10], 6)
    put(st, "kp_prop_mosaic_2x1", 5, 6)
    put(st, "kp_win_monument_arch", 4, 6)
    put(st, "kp_win_monument_arch", 7, 6)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 5, 6, 7, 9, 10], 7)
    put(st, "kp_awning_teal_2x1", 1, 8)
    put(st, "kp_sign_civic_red_2x1", 5, 8)
    put(st, "kp_awning_teal_2x1", 9, 8)
    put(st, "kp_door_shop_2x1", 1, 9)
    put(st, "kp_win_monument_arch", 4, 9)
    put(st, "kp_door_colonnade_2x1", 5, 9)
    put(st, "kp_win_monument_arch", 7, 9)
    put(st, "kp_door_shop_2x1", 9, 9)
    buildings.append({
        "id": "m066_kp_central_post_telegraph",
        "nameKo": "중앙 우편·전신 석조건물",
        "nameEn": "Central Post & Telegraph Stone Building",
        "category": "civic",
        "style": "kp_neoclassical_civic",
        "interior": "office",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["중앙우체국", "전신국", "체신부", "석조건물", "우편국", "post-office", "telegraph", "civic-stone"],
        "stamps": st,
    })

    # 9. Neighborhood Post Office (8x6)
    st = []
    add_sloped_roof(st, "kp_roof_green", 0, 0, 8, 2)
    add_walls(st, "kp_wall_coral", 0, 2, 8, 4, ground_y=5)
    put(st, "kp_win_casement", 1, 2)
    put(st, "m066_prop_post_crest_2x1", 3, 2)
    put(st, "kp_win_casement", 6, 2)
    put_row(st, "kp_win_casement_lit", [1, 2, 5, 6], 3)
    put(st, "kp_win_casement", 1, 4)
    put(st, "kp_awning_red_2x1", 3, 4)
    put(st, "kp_win_casement", 6, 4)
    put(st, "kp_win_casement_lit", 1, 5)
    put(st, "kp_door_shop_2x1", 3, 5)
    put(st, "kp_win_casement_lit", 6, 5)
    buildings.append({
        "id": "m066_kp_neighborhood_post",
        "nameKo": "동네 우체국",
        "nameEn": "Neighborhood Post Office",
        "category": "civic",
        "style": "kp_neighborhood_civic",
        "interior": "office",
        "width": 8, "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["우체국", "동네우체국", "우편분국", "청기와", "post-office", "neighborhood", "postal"],
        "stamps": st,
    })

    # 10. Telecommunications & Radio Tower Building (10x12)
    st = []
    add_deck(st, "kp_deck_conc", 0, 5, 10, 2)
    add_walls(st, "kp_wall_panel", 0, 7, 10, 5, ground_y=11)
    add_deck(st, "kp_deck_teal", 2, 0, 6, 3)
    add_walls(st, "kp_wall_mint", 2, 3, 6, 9, ground_y=11)
    # Tall steel lattice radio tower grounded solidly on 6x3 tower deck
    put(st, "m066_prop_radio_mast_2x2", 4, 0)
    put(st, "gl_prop_sat_dish", 3, 1)
    put(st, "kp_prop_hvac", 6, 1)
    put(st, "kp_prop_antenna", 1, 5)
    put(st, "kp_prop_antenna", 8, 5)
    # Upper comms tower ribbon & balcony cadence
    put_row(st, "kp_win_ribbon", [3, 4, 5, 6], 3)
    put(st, "kp_win_balc_sym", 3, 4)
    put(st, "m066_prop_post_crest_2x1", 4, 4)
    put(st, "kp_win_balc_sym", 6, 4)
    put_row(st, "kp_win_ribbon", [3, 4, 5, 6], 5)
    put_row(st, "kp_win_casement_lit", [3, 4, 5, 6], 6)
    # Podium & main facade (y=7..11)
    put_row(st, "kp_win_ribbon", [1, 3, 4, 5, 6, 8], 7)
    put_row(st, "kp_win_casement_lit", [1, 8], 8)
    put(st, "kp_prop_mosaic_2x1", 4, 8)
    put(st, "kp_win_ribbon", 3, 8)
    put(st, "kp_win_ribbon", 6, 8)
    put_row(st, "kp_win_ribbon", [1, 3, 4, 5, 6, 8], 9)
    put(st, "kp_win_casement", 1, 10)
    put(st, "kp_sign_civic_red_2x1", 4, 10)
    put(st, "kp_win_casement", 8, 10)
    put(st, "kp_win_casement_lit", 1, 11)
    put(st, "kp_door_apt_2x1", 4, 11)
    put(st, "kp_win_casement_lit", 8, 11)
    buildings.append({
        "id": "m066_kp_telecom_radio_tower",
        "nameKo": "체신·방송 통신탑 청사",
        "nameEn": "Telecommunications & Radio Tower Building",
        "category": "civic",
        "style": "kp_telecom_tower",
        "interior": "office",
        "width": 10, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["통신탑", "방송국", "체신국", "전파탑", "중계국", "telecom", "radio-tower", "broadcast"],
        "stamps": st,
    })

    # 11. Railway Freight & Customs Shed (12x7)
    st = []
    add_sloped_roof(st, "gl_roof_steel", 0, 2, 9, 2)
    add_walls(st, "gl_wall_industrial", 0, 4, 9, 3, ground_y=6)
    add_deck(st, "kp_deck_conc", 8, 0, 4, 2)
    add_walls(st, "kp_wall_panel", 8, 2, 4, 5, ground_y=6)
    put(st, "kp_prop_tank", 9, 0)
    put(st, "kp_prop_antenna", 10, 0)
    put_row(st, "kp_win_casement_lit", [9, 10], 2)
    put(st, "kp_sign_civic_red_2x1", 9, 3)
    put(st, "gl_win_factory_2x1", 1, 4)
    put(st, "gl_win_factory_2x1", 4, 4)
    put_row(st, "kp_win_casement", [9, 10], 4)
    put(st, "kp_win_casement", 1, 5)
    put(st, "kp_win_casement", 2, 5)
    put(st, "kp_win_casement_lit", 4, 5)
    put(st, "kp_win_casement_lit", 5, 5)
    put(st, "kp_awning_teal_2x1", 9, 5)
    put(st, "gl_door_loading_2x1", 1, 6)
    put(st, "m066_door_depot_bay_2x1", 4, 6)
    put(st, "kp_door_apt_2x1", 9, 6)
    buildings.append({
        "id": "m066_kp_railway_freight_customs",
        "nameKo": "철도 화물·통관 창고",
        "nameEn": "Railway Freight & Customs Shed",
        "category": "industrial",
        "style": "kp_rail_freight",
        "interior": "warehouse",
        "width": 12, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["화물창고", "철도화물", "통관소", "세관창고", "물류", "freight-shed", "customs", "railway-cargo"],
        "stamps": st,
    })

    # 12. Taedong River Ferry Terminal (12x8)
    st = []
    add_deck(st, "kp_deck_teal", 0, 2, 12, 2)
    add_walls(st, "kp_wall_mint", 0, 4, 12, 4, ground_y=7)
    add_sloped_roof(st, "kp_roof_green", 2, 0, 8, 2)
    add_walls(st, "gl_wall_civic_white", 2, 2, 8, 6, ground_y=7)
    put(st, "kp_prop_hvac", 0, 2)
    put(st, "kp_prop_antenna", 1, 2)
    put(st, "kp_prop_solar_2x1", 10, 2)
    put(st, "kp_win_monument_arch", 3, 2)
    put(st, "kp_win_monument_arch", 4, 2)
    put(st, "m066_sign_station_arch_2x1", 5, 2)
    put(st, "kp_win_monument_arch", 7, 2)
    put(st, "kp_win_monument_arch", 8, 2)
    put_row(st, "kp_win_monument_arch", [3, 4, 5, 6, 7, 8], 3)
    put_row(st, "kp_win_ribbon", [1, 10], 4)
    put(st, "kp_win_shop_2x1", 3, 4)
    put(st, "kp_prop_mosaic_2x1", 5, 4)
    put(st, "kp_win_shop_2x1", 7, 4)
    put_row(st, "kp_win_casement_lit", [1, 10], 5)
    put_row(st, "kp_win_monument_arch", [3, 4, 5, 6, 7, 8], 5)
    put(st, "kp_awning_teal_2x1", 3, 6)
    put(st, "kp_awning_teal_2x1", 7, 6)
    put(st, "kp_win_casement", 1, 7)
    put(st, "gl_door_terminal_2x1", 3, 7)
    put(st, "kp_win_shop_2x1", 5, 7)
    put(st, "gl_door_terminal_2x1", 7, 7)
    put(st, "kp_win_casement", 10, 7)
    buildings.append({
        "id": "m066_kp_taedong_ferry_terminal",
        "nameKo": "대동강 유람선·여객선 터미널",
        "nameEn": "Taedong River Ferry Terminal",
        "category": "transit",
        "style": "kp_riverfront_pavilion",
        "interior": "station",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["대동강", "유람선", "여객선터미널", "선착장", "청기와누각", "ferry-terminal", "river-pier", "taedong"],
        "stamps": st,
    })

    # 13. Coastal Port Passenger Station (12x8)
    st = []
    add_deck(st, "gl_deck_steel", 0, 3, 12, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 12, 3, ground_y=7)
    add_deck(st, "kp_deck_teal", 3, 0, 6, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 6, 5, ground_y=7)
    # Harbor signal mast & radar dish grounded on solid deck
    put(st, "kp_prop_penthouse_2x2", 5, 0)
    put(st, "gl_prop_sat_dish", 4, 1)
    put(st, "kp_prop_antenna", 7, 1)
    put(st, "kp_prop_hvac", 1, 3)
    put(st, "kp_prop_tank", 10, 3)
    put_row(st, "kp_win_ribbon", [4, 5, 6, 7], 3)
    put(st, "kp_win_ribbon", 4, 4)
    put(st, "m066_sign_station_arch_2x1", 5, 4)
    put(st, "kp_win_ribbon", 7, 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 9, 10], 5)
    put_row(st, "kp_win_ribbon", [4, 5, 6, 7], 5)
    put(st, "gl_awning_blue_2x1", 1, 6)
    put(st, "kp_prop_mosaic_2x1", 5, 6)
    put(st, "gl_awning_blue_2x1", 9, 6)
    put(st, "gl_door_terminal_2x1", 1, 7)
    put(st, "gl_win_shop_2x1", 4, 7)
    put(st, "gl_win_shop_2x1", 6, 7)
    put(st, "gl_door_terminal_2x1", 9, 7)
    buildings.append({
        "id": "m066_kp_coastal_port_station",
        "nameKo": "연안 항만 여객터미널",
        "nameEn": "Coastal Port Passenger Station",
        "category": "transit",
        "style": "kp_maritime_terminal",
        "interior": "station",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["항만터미널", "여객선", "부두역사", "연안항", "남포항", "port-station", "ferry", "maritime"],
        "stamps": st,
    })

    # 14. Border-Town Rail Station (12x8)
    st = []
    add_deck(st, "kp_deck_conc", 0, 2, 12, 2)
    add_walls(st, "kp_wall_panel", 0, 4, 12, 4, ground_y=7)
    add_sloped_roof(st, "kp_roof_giwa", 3, 0, 6, 2)
    add_walls(st, "kp_wall_cream", 3, 2, 6, 6, ground_y=7)
    put(st, "kp_prop_antenna", 1, 2)
    put(st, "kp_prop_hvac", 10, 2)
    put_row(st, "kp_win_monument_arch", [4, 5, 6, 7], 2)
    put(st, "kp_win_monument_arch", 4, 3)
    put(st, "m066_sign_station_arch_2x1", 5, 3)
    put(st, "kp_win_monument_arch", 7, 3)
    put_row(st, "kp_win_casement", [1, 2, 9, 10], 4)
    put_row(st, "kp_win_monument_arch", [4, 5, 6, 7], 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 9, 10], 5)
    put(st, "kp_win_monument_arch", 4, 5)
    put(st, "kp_sign_civic_red_2x1", 5, 5)
    put(st, "kp_win_monument_arch", 7, 5)
    put(st, "kp_win_casement", 1, 6)
    put(st, "kp_awning_red_2x1", 5, 6)
    put(st, "kp_win_casement", 10, 6)
    put(st, "kp_door_rural_1x1", 1, 7)
    put(st, "kp_win_casement", 2, 7)
    put(st, "kp_win_monument_arch", 4, 7)
    put(st, "kp_door_colonnade_2x1", 5, 7)
    put(st, "kp_win_monument_arch", 7, 7)
    put(st, "kp_win_casement", 9, 7)
    put(st, "kp_door_rural_1x1", 10, 7)
    buildings.append({
        "id": "m066_kp_border_rail_station",
        "nameKo": "국경 도시 철도역·검문청사",
        "nameEn": "Border-Town Rail Station",
        "category": "transit",
        "style": "kp_border_station",
        "interior": "station",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 10, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["국경역", "신의주역", "세관역", "철도역", "검문청사", "border-station", "rail-customs", "train-station"],
        "stamps": st,
    })

    # 15. Aviation Ticket & Airport Annex (10x8)
    st = []
    add_deck(st, "gl_deck_steel", 0, 2, 10, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 10, 4, ground_y=7)
    add_deck(st, "kp_deck_teal", 2, 0, 6, 2)
    add_walls(st, "gl_wall_glass_dubai", 2, 2, 6, 6, ground_y=7)
    put(st, "gl_prop_sat_dish", 3, 0)
    put(st, "gl_prop_skylight_2x1", 4, 0)
    put(st, "kp_prop_antenna", 6, 0)
    put(st, "kp_prop_hvac", 1, 2)
    put(st, "kp_prop_hvac", 8, 2)
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6], 2)
    put(st, "m066_prop_post_crest_2x1", 4, 3)
    put(st, "gl_win_ribbon", 3, 3)
    put(st, "gl_win_ribbon", 6, 3)
    put_row(st, "kp_win_ribbon", [1, 8], 4)
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6], 4)
    put_row(st, "kp_win_casement_lit", [1, 8], 5)
    put(st, "gl_win_shop_2x1", 3, 5)
    put(st, "gl_win_shop_2x1", 5, 5)
    put(st, "gl_awning_blue_2x1", 2, 6)
    put(st, "gl_awning_blue_2x1", 6, 6)
    put(st, "gl_door_terminal_2x1", 2, 7)
    put(st, "gl_win_shop_2x1", 4, 7)
    put(st, "gl_door_terminal_2x1", 6, 7)
    buildings.append({
        "id": "m066_kp_aviation_ticket_annex",
        "nameKo": "항공 매표소·공항 별관",
        "nameEn": "Aviation Ticket & Airport Annex",
        "category": "transit",
        "style": "kp_aviation_modern",
        "interior": "station",
        "width": 10, "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["공항별관", "항공매표소", "순안공항", "항공청사", "airport-annex", "aviation", "ticket-office"],
        "stamps": st,
    })

    # 16. Municipal Transit Control Center (10x10)
    st = []
    add_deck(st, "kp_deck_conc", 0, 4, 10, 2)
    add_walls(st, "kp_wall_panel", 0, 6, 10, 4, ground_y=9)
    add_deck(st, "kp_deck_conc", 2, 0, 6, 3)
    add_walls(st, "kp_wall_mint", 2, 3, 6, 7, ground_y=9)
    # Comms lattice mast & rooftop cooling grounded on 6x3 command roof
    put(st, "m066_prop_radio_mast_2x2", 4, 0)
    put(st, "kp_prop_hvac", 3, 1)
    put(st, "gl_prop_sat_dish", 6, 1)
    put(st, "kp_prop_hvac", 1, 4)
    put(st, "kp_prop_tank", 8, 4)
    # Upper control-room ribbon windows
    put_row(st, "kp_win_ribbon", [3, 4, 5, 6], 3)
    put_row(st, "kp_win_casement_lit", [3, 4, 5, 6], 4)
    put(st, "kp_win_ribbon", 3, 5)
    put(st, "m066_sign_metro_m_2x1", 4, 5)
    put(st, "kp_win_ribbon", 6, 5)
    put_row(st, "kp_win_ribbon", [1, 3, 4, 5, 6, 8], 6)
    put_row(st, "kp_win_casement_lit", [1, 8], 7)
    put(st, "kp_prop_mosaic_2x1", 4, 7)
    put(st, "kp_win_casement_lit", 3, 7)
    put(st, "kp_win_casement_lit", 6, 7)
    put_row(st, "kp_win_casement", [1, 3, 6, 8], 8)
    put(st, "kp_sign_civic_red_2x1", 4, 8)
    put(st, "kp_win_casement", 1, 9)
    put(st, "gl_door_civic_2x1", 4, 9)
    put(st, "kp_win_casement", 8, 9)
    buildings.append({
        "id": "m066_kp_transit_control_center",
        "nameKo": "시 교통관제·지령센터",
        "nameEn": "Municipal Transit Control Center",
        "category": "civic",
        "style": "kp_transit_command",
        "interior": "office",
        "width": 10, "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": ["교통관제센터", "지령실", "운행통제", "관제탑", "transit-control", "dispatch-center", "command"],
        "stamps": st,
    })

    # 17. Locomotive Repair Hall (14x8)
    st = []
    add_sloped_roof(st, "kp_roof_slate", 0, 2, 14, 3)
    add_walls(st, "gl_wall_industrial", 0, 5, 14, 3, ground_y=7)
    add_deck(st, "gl_deck_steel", 4, 0, 6, 2)
    add_walls(st, "kp_wall_panel", 4, 2, 6, 6, ground_y=7)
    # Workshop rooftop chimney & ventilation grounded on clerestory deck
    put(st, "kp_prop_chimney", 5, 0)
    put(st, "gl_prop_skylight_2x1", 6, 0)
    put(st, "kp_prop_hvac", 8, 0)
    # Clerestory & industrial workshop window banks
    put(st, "gl_win_factory_2x1", 5, 2)
    put(st, "gl_win_factory_2x1", 7, 2)
    put(st, "kp_win_ribbon", 5, 3)
    put(st, "kp_sign_civic_red_2x1", 6, 3)
    put(st, "kp_win_ribbon", 8, 3)
    put(st, "gl_win_factory_2x1", 5, 4)
    put(st, "gl_win_factory_2x1", 7, 4)
    put(st, "gl_win_factory_2x1", 1, 5)
    put(st, "gl_win_factory_2x1", 5, 5)
    put(st, "gl_win_factory_2x1", 7, 5)
    put(st, "gl_win_factory_2x1", 11, 5)
    put_row(st, "kp_win_casement_lit", [1, 2, 5, 8, 11, 12], 6)
    put(st, "m066_sign_station_arch_2x1", 6, 6)
    # Triple locomotive repair bay doors flush at bottom
    put(st, "m066_door_depot_bay_2x1", 1, 7)
    put(st, "m066_door_depot_bay_2x1", 6, 7)
    put(st, "m066_door_depot_bay_2x1", 11, 7)
    buildings.append({
        "id": "m066_kp_locomotive_repair_hall",
        "nameKo": "기관차 수리창·정비창",
        "nameEn": "Locomotive Repair Hall",
        "category": "industrial",
        "style": "kp_heavy_rail_depot",
        "interior": "warehouse",
        "width": 14, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["기관차", "철도정비창", "차량기지", "수리공장", "검수고", "locomotive", "repair-hall", "rail-depot"],
        "stamps": st,
    })

    # 18. Bridgehead Toll & Guard Pavilion (6x6)
    st = []
    add_sloped_roof(st, "kp_roof_green", 0, 0, 6, 2)
    add_walls(st, "kp_wall_cream", 0, 2, 6, 4, ground_y=5)
    put(st, "kp_win_monument_arch", 1, 2)
    put(st, "kp_prop_mosaic_2x1", 2, 2)
    put(st, "kp_win_monument_arch", 4, 2)
    put(st, "kp_win_casement_lit", 1, 3)
    put(st, "kp_sign_civic_red_2x1", 2, 3)
    put(st, "kp_win_casement_lit", 4, 3)
    put(st, "kp_win_monument_arch", 1, 4)
    put(st, "kp_awning_teal_2x1", 2, 4)
    put(st, "kp_win_monument_arch", 4, 4)
    put(st, "kp_win_casement", 1, 5)
    put(st, "kp_door_colonnade_2x1", 2, 5)
    put(st, "kp_win_casement", 4, 5)
    buildings.append({
        "id": "m066_kp_bridgehead_guard_pavilion",
        "nameKo": "교두보 요금소·초소 누각",
        "nameEn": "Bridgehead Toll & Guard Pavilion",
        "category": "transit",
        "style": "kp_bridge_pavilion",
        "interior": "office",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["교두보", "요금소", "초소", "대교관리소", "누각", "bridgehead", "toll-pavilion", "checkpoint"],
        "stamps": st,
    })

    # 19. Taxi & Motor-Pool Garage (9x6)
    st = []
    add_deck(st, "kp_deck_conc", 0, 0, 9, 2)
    add_walls(st, "kp_wall_coral", 0, 2, 9, 4, ground_y=5)
    put(st, "kp_prop_solar_2x1", 1, 0)
    put(st, "kp_prop_tank", 4, 0)
    put(st, "kp_prop_hvac", 7, 0)
    put(st, "kp_win_casement", 1, 2)
    put(st, "kp_sign_shop_blue_2x1", 2, 2)
    put(st, "kp_win_ribbon", 5, 2)
    put(st, "kp_win_ribbon", 6, 2)
    put(st, "kp_win_casement_lit", 7, 2)
    put_row(st, "kp_win_casement_lit", [1, 2, 3, 4], 3)
    put(st, "kp_awning_teal_2x1", 5, 3)
    put(st, "kp_win_casement", 7, 3)
    put(st, "gl_win_factory_2x1", 1, 4)
    put(st, "gl_win_factory_2x1", 4, 4)
    put(st, "kp_win_casement_lit", 7, 4)
    put(st, "m066_door_depot_bay_2x1", 1, 5)
    put(st, "m066_door_depot_bay_2x1", 4, 5)
    put(st, "kp_door_rural_1x1", 7, 5)
    buildings.append({
        "id": "m066_kp_taxi_motorpool_garage",
        "nameKo": "택시·차량기지 차고",
        "nameEn": "Taxi & Motor-Pool Garage",
        "category": "transit",
        "style": "kp_motorpool_garage",
        "interior": "garage",
        "width": 9, "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 4, "y": 5, "w": 2, "h": 1},
            {"x": 7, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["택시차고", "차량기지", "운수사업소", "정비소", "taxi-garage", "motor-pool", "depot"],
        "stamps": st,
    })

    # 20. Grand Railway Headquarters Hall (15x12)
    st = []
    # 3-tier monumental landmark: wide pastel-mint & cream base wings (y=5..11),
    # twin symmetric limestone corner towers (x=1..4 & x=10..13, y=2..11),
    # and grand central jade-tiled palace pavilion crown (x=5..9, y=0..11)
    add_deck(st, "kp_deck_teal", 0, 5, 15, 2)
    add_walls(st, "kp_wall_mint", 0, 7, 15, 5, ground_y=11)
    add_deck(st, "kp_deck_cream", 1, 2, 4, 3)
    add_walls(st, "kp_wall_cream", 1, 5, 4, 7, ground_y=11)
    add_deck(st, "kp_deck_cream", 10, 2, 4, 3)
    add_walls(st, "kp_wall_cream", 10, 5, 4, 7, ground_y=11)
    add_sloped_roof(st, "kp_roof_green", 5, 0, 5, 2)
    add_walls(st, "kp_wall_cream", 5, 2, 5, 10, ground_y=11)
    # Twin grounded rooftop spires on symmetric flanking 4x3 limestone tower decks
    put(st, "kp_prop_spire_2x2", 2, 2)
    put(st, "kp_prop_spire_2x2", 11, 2)
    # Central jade-roofed pavilion upper stories (y=2..4, strictly symmetric on cols 6, 7, 8)
    put_row(st, "kp_win_monument_arch", [6, 7, 8], 2)
    put(st, "kp_win_monument_arch", 6, 3)
    put(st, "kp_win_casement_lit", 7, 3)
    put(st, "kp_win_monument_arch", 8, 3)
    put_row(st, "kp_win_monument_arch", [6, 7, 8], 4)
    # Twin flanking towers + central facade (y=5..10, 100% mirror-symmetric!)
    put(st, "m066_sign_station_arch_2x1", 2, 5)
    put_row(st, "kp_win_monument_arch", [6, 7, 8], 5)
    put(st, "m066_sign_station_arch_2x1", 11, 5)
    put_row(st, "kp_win_casement_lit", [2, 3, 11, 12], 6)
    put_row(st, "kp_win_monument_arch", [6, 7, 8], 6)
    put(st, "kp_prop_mosaic_2x1", 2, 7)
    put_row(st, "kp_win_casement_lit", [6, 7, 8], 7)
    put(st, "kp_prop_mosaic_2x1", 11, 7)
    put_row(st, "kp_win_balc_sym", [2, 3, 11, 12], 8)
    put_row(st, "kp_win_monument_arch", [6, 7, 8], 8)
    put(st, "m066_prop_post_crest_2x1", 2, 9)
    put_row(st, "kp_win_monument_arch", [6, 7, 8], 9)
    put(st, "m066_prop_post_crest_2x1", 11, 9)
    put(st, "kp_awning_teal_2x1", 2, 10)
    put(st, "kp_sign_civic_red_2x1", 5, 10)
    put(st, "kp_win_monument_arch", 7, 10)
    put(st, "kp_sign_civic_red_2x1", 8, 10)
    put(st, "kp_awning_teal_2x1", 11, 10)
    # Symmetric quadruple monumental entrances flush on bottom row (y=11)
    put(st, "kp_door_colonnade_2x1", 2, 11)
    put(st, "kp_door_colonnade_2x1", 5, 11)
    put(st, "kp_win_monument_arch", 7, 11)
    put(st, "kp_door_colonnade_2x1", 8, 11)
    put(st, "kp_door_colonnade_2x1", 11, 11)
    buildings.append({
        "id": "m066_kp_grand_railway_hq",
        "nameKo": "철도총국 대형 청사",
        "nameEn": "Grand Railway Headquarters Hall",
        "category": "civic",
        "style": "kp_monumental_landmark",
        "interior": "office",
        "width": 15, "height": 12,
        "doorEvents": [
            {"x": 2, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 2, "h": 1},
            {"x": 8, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["철도총국", "철도성", "교통본부", "대형청사", "청기와", "랜드마크", "railway-hq", "grand-hall", "landmark"],
        "stamps": st,
    })

    return buildings


def main() -> dict[str, Any]:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    return build_modern_pack(PACK_ID, PACK_CODE, REGION, TITLE, buildings)


if __name__ == "__main__":
    main()
