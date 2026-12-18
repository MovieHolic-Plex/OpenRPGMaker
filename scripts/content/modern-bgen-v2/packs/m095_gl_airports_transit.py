"""Pack `m095_gl_airports_transit` — 글로벌 공항 터미널·관제탑·고속철 허브·지하철/버스 터미널·항만 여객터미널 20종.

Global Modern 2,000 (`modern_city`) pack for region `global` (`packCode="m095"`).
Generates 6 bespoke 16px modular architectural parts (`m095_*`) into:
  tiledata/modern-city/global2000/packs/m095_gl_airports_transit/parts/
and compiles 20 distinct international airport terminals, ATC control towers, aviation
hangars, high-speed rail hubs, subway entrances, intercity bus terminals, ferry passenger
terminals, and elevated monorail transfer stations via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m095_gl_airports_transit/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Single 8-connected component on every bespoke part
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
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

PACK_ID = "m095_gl_airports_transit"
PACK_CODE = "m095"
REGION = "global"
PACK_TITLE = "글로벌 공항 터미널·관제탑·고속철 허브·지하철/버스 터미널·항만 여객터미널 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Connectivity Gate for Bespoke Modular Parts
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Global Airport & Transit Architectural Parts (`m095_*`)
# ---------------------------------------------------------------------------

def make_m095_prop_atc_radome_2x2() -> Image.Image:
    """32x32 Airport ATC wrap-around glass control cab, geodesic radar dome & beacon mast."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_lo = rc("coolwhite", 1)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_out = rc("glass", 0)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_hi = rc("teal", 4)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 5)

    # 1. Red-and-white aviation obstruction mast on right & white ASR radome dome (y=1..12)
    _fill(im, 24, 1, 26, 12, st_out)
    _set(im, 25, 1, rd_hi)
    _set(im, 25, 2, rd_md)
    _set(im, 25, 4, wh_top)
    _set(im, 25, 6, rd_hi)
    _set(im, 25, 8, wh_top)
    _set(im, 25, 10, st_hi)

    # Geodesic white ASR radar dome (x=9..21, y=2..12)
    dome_rows = [
        (2, 12, 18),
        (3, 10, 20),
        (4, 9, 21),
        (5, 8, 22),
        (6, 8, 22),
        (7, 8, 22),
        (8, 9, 21),
        (9, 10, 20),
        (10, 11, 19),
    ]
    for y, x0, x1 in dome_rows:
        _fill(im, x0, y, x1, y + 1, st_out)
        for x in range(x0 + 1, x1 - 1):
            if x < 14 and y < 6:
                col = wh_top
            elif x < 16 and y < 8:
                col = cw_top
            elif x < 18:
                col = cw_hi
            else:
                col = cw_md
            _set(im, x, y, col)
    # Subtle geodesic facet seam lines on radome
    for sx, sy in ((13, 4), (16, 4), (11, 6), (15, 6), (18, 6), (13, 8), (16, 8)):
        _set(im, sx, sy, cw_lo)
    # Radome collar base
    _fill(im, 10, 10, 20, 12, st_out)
    _fill(im, 11, 10, 19, 11, st_hi)
    _fill(im, 11, 11, 19, 12, st_md)

    # 2. Overhanging circular ATC cab roof deck (x=2..30, y=12..16)
    _fill(im, 3, 12, 29, 14, st_out)
    _fill(im, 2, 13, 30, 16, st_out)
    _fill(im, 4, 13, 28, 14, wh_top)
    _fill(im, 3, 14, 29, 15, cw_top)
    _fill(im, 3, 15, 29, 16, cw_md)
    # Left VHF whip antenna grounded to cab roof
    _fill(im, 5, 6, 7, 13, st_out)
    _set(im, 6, 6, cw_top)
    _set(im, 6, 8, st_hi)
    _set(im, 6, 10, st_md)

    # 3. Slanted 360-degree tinted ATC wrap-around observation glass (x=3..29, y=16..24)
    _fill(im, 3, 16, 29, 24, gl_out)
    _fill(im, 4, 17, 28, 23, gl_dk)
    _fill(im, 5, 17, 27, 22, gl_md)
    # Crisp upward sky reflection & teal-cyan anti-glare tint band
    _fill(im, 5, 17, 21, 19, gl_hi)
    _fill(im, 6, 17, 14, 18, gl_lt)
    _fill(im, 16, 19, 26, 21, tl_hi)
    # Angled dark steel structural window mullions (4 panoramic facets)
    for mx in (9, 15, 16, 22):
        _fill(im, mx, 16, mx + 1, 24, st_out)
    # Interior warm console glow specks behind glass
    for gx in (7, 12, 19, 24):
        _set(im, gx, 21, rc("yellow", 4))

    # 4. Exterior steel safety catwalk railing & flared concrete cab console (y=24..28)
    _fill(im, 2, 24, 30, 27, st_out)
    _fill(im, 3, 24, 29, 25, wh_top)
    _fill(im, 3, 25, 29, 26, cw_hi)
    for rx in range(4, 29, 3):
        _set(im, rx, 25, st_lo)
        _set(im, rx, 26, st_dk)

    # 5. Grounded tapered concrete neck collar (x=6..26, y=27..32)
    _fill(im, 6, 27, 26, 32, st_out)
    _fill(im, 7, 27, 25, 31, cw_hi)
    _fill(im, 7, 27, 13, 31, cw_top)
    _fill(im, 21, 27, 25, 31, cw_lo)
    for vx in (10, 15, 20):
        _fill(im, vx, 28, vx + 2, 30, st_lo)
    _fill(im, 7, 31, 25, 32, st_md)
    return im


def make_m095_prop_wave_skylight_4x2() -> Image.Image:
    """64x32 Sweeping double-wave steel-and-glass airport/HSR concourse skylight vault."""
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 4)
    gl_br = rc("glass", 5)
    gl_lt = rc("glass", 6)

    # Undulating twin-crest wave roof silhouette across x=2..62
    # Crest 1 around x=18, gentle saddle at x=32, Crest 2 around x=46
    for x in range(2, 62):
        t = (x - 2) / 59.0
        # Smooth architectural gull-wing / double-wave profile
        edge_lift = 1.0 - (2.0 * t - 1.0) ** 2
        wave = 0.5 + 0.5 * np.cos((t - 0.25) * 4.0 * np.pi)
        top_y = int(round(12 - 7.5 * edge_lift - 2.2 * wave * edge_lift))
        top_y = max(3, min(14, top_y))
        bot_y = 26

        # Crisp steel outline at top edge & side ends
        _set(im, x, top_y, st_out)
        _set(im, x, top_y + 1, wh_top if x < 42 else cw_top)
        _set(im, x, top_y + 2, cw_hi if x < 48 else cw_md)

        # Diagonal/vertical structural steel rib every 6px
        is_rib = (x - 2) % 6 == 0
        is_subrib = (x - 2) % 6 == 1

        for y in range(top_y + 3, bot_y):
            if x in (2, 61):
                _set(im, x, y, st_out)
            elif is_rib:
                _set(im, x, y, cw_top if y < 16 else cw_hi)
            elif is_subrib:
                _set(im, x, y, st_lo)
            else:
                # Glazed skylight panels with 3/4 top-left sunlit gradient + specular diagonal
                rel = (y - top_y) / max(1, (bot_y - top_y))
                if (x + y) % 11 in (0, 1) and rel < 0.65:
                    col = gl_lt
                elif rel < 0.28:
                    col = gl_br if x < 44 else gl_hi
                elif rel < 0.55:
                    col = gl_hi if x < 46 else gl_md
                elif rel < 0.80:
                    col = gl_md if x < 50 else gl_lo
                else:
                    col = gl_lo
                _set(im, x, y, col)

        # Horizontal steel purlin beams curving with the wave
        mid_y1 = min(bot_y - 3, top_y + 7)
        mid_y2 = min(bot_y - 2, top_y + 13)
        if 3 <= x <= 60:
            _set(im, x, mid_y1, st_hi if x < 45 else st_md)
            _set(im, x, mid_y2, st_md if x < 45 else st_lo)

    # Front eaves truss fascia & grounded steel box-girder skirt (y=25..32)
    _fill(im, 1, 25, 63, 31, st_out)
    _fill(im, 2, 26, 62, 27, wh_top)
    _fill(im, 2, 27, 62, 29, cw_hi)
    _fill(im, 2, 29, 62, 30, st_md)
    # Recessed under-skylight louver vents along plinth base
    for gx in range(5, 59, 6):
        _fill(im, gx, 27, gx + 3, 29, gl_dk)
        _set(im, gx, 27, gl_md)
    _fill(im, 2, 30, 62, 31, st_dk)
    _fill(im, 3, 31, 61, 32, st_out)
    return im


def make_m095_awning_hsr_canopy_3x1() -> Image.Image:
    """48x16 High-speed rail & international airport glazed cantilevered entrance canopy."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 4)
    gl_br = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_hi = rc("yellow", 5)
    bl_md = rc("blue", 3)

    # Diagonal tension tie-rod struts anchoring canopy to facade (y=1..5)
    for tx in (8, 23, 38):
        _fill(im, tx, 1, tx + 2, 5, st_out)
        _set(im, tx, 1, cw_top)
        _set(im, tx, 2, st_hi)
        _set(im, tx, 3, cw_top)
        _set(im, tx + 1, 2, st_md)
        _set(im, tx + 1, 3, st_lo)

    # Sweeping aerodynamic glazed canopy roof deck (x=1..47, y=4..12)
    _fill(im, 2, 4, 46, 12, st_out)
    _fill(im, 1, 6, 47, 13, st_out)
    # Top bright white-steel mounting cornice
    _fill(im, 3, 5, 45, 6, wh_top)
    # Glazed louver panels between crisp steel ribs
    for x in range(3, 45):
        rib = (x - 3) % 7 == 0
        for y in range(6, 11):
            if rib:
                _set(im, x, y, cw_top if y < 9 else st_hi)
            else:
                if y == 6:
                    col = gl_lt if x % 5 == 0 else gl_br
                elif y <= 8:
                    col = gl_br if (x + y) % 6 == 0 else gl_hi
                else:
                    col = gl_md
                _set(im, x, y, col)

    # Sleek tapered silver-white front nose fascia & blue transit accent band (y=11..14)
    _fill(im, 2, 11, 46, 12, wh_top)
    _fill(im, 2, 12, 46, 13, cw_hi)
    _fill(im, 4, 12, 44, 13, bl_md)
    # Warm glowing recessed downlights along soffit underside (y=13..15)
    _fill(im, 3, 13, 45, 15, st_dk)
    for lx in range(6, 43, 6):
        _fill(im, lx, 13, lx + 2, 14, yl_hi)
    _fill(im, 4, 14, 44, 15, st_out)
    return im


def make_m095_sign_metro_hood_2x1() -> Image.Image:
    """32x16 Global metro / subway portal entrance fascia signboard hood."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_top = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    nv_dk = rc("navy", 1)
    nv_md = rc("navy", 2)
    bl_lo = rc("blue", 2)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    tl_hi = rc("teal", 4)
    yl_hi = rc("yellow", 5)
    rd_hi = rc("red", 4)
    gr_hi = rc("green", 4)

    # Brushed steel weatherproof hood rim (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 4, cw_top)
    _fill(im, 2, 4, 30, 13, nv_dk)
    _fill(im, 2, 12, 30, 13, bl_lo)

    # Left circular metro roundel emblem with crisp white 'M' (x=3..11, y=5..11)
    _fill(im, 4, 5, 10, 11, bl_hi)
    _fill(im, 3, 6, 11, 10, bl_hi)
    _fill(im, 4, 6, 10, 10, tl_hi)
    # Stylized 'M' icon in white
    for dx, dy in (
        (4, 6), (4, 7), (4, 8), (4, 9),
        (5, 7), (6, 8), (7, 7),
        (8, 6), (8, 7), (8, 8), (8, 9),
    ):
        _set(im, dx, dy, wh_top)

    # Center backlit route-line indicator strip & white transit bar (x=13..24, y=5..11)
    _fill(im, 13, 5, 24, 8, nv_md)
    _fill(im, 14, 6, 23, 7, wh_top)
    # Four color-coded metro line badges (Red / Yellow / Green / Blue)
    _fill(im, 13, 9, 15, 11, rd_hi)
    _fill(im, 16, 9, 18, 11, yl_hi)
    _fill(im, 19, 9, 21, 11, gr_hi)
    _fill(im, 22, 9, 24, 11, bl_hi)

    # Right luminous yellow exit/down-stair chevron badge (x=25..29, y=5..11)
    _fill(im, 25, 5, 29, 11, yl_hi)
    _set(im, 27, 6, nv_dk)
    _set(im, 27, 7, nv_dk)
    _set(im, 26, 8, nv_dk)
    _set(im, 27, 8, nv_dk)
    _set(im, 28, 8, nv_dk)
    _set(im, 27, 9, nv_dk)

    # Under-hood shadow lip
    _fill(im, 2, 13, 30, 15, st_dk)
    _fill(im, 3, 14, 29, 15, st_md)
    _fill(im, 3, 3, 29, 4, st_hi)
    return im


def make_m095_prop_marine_radar_2x1() -> Image.Image:
    """32x16 Ferry-terminal marine X-band radar scanner, VHF masts & louvered bridge unit."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    bl_lo = rc("blue", 2)
    bl_hi = rc("blue", 4)
    nv_md = rc("navy", 2)
    or_hi = rc("orange", 4)
    rd_hi = rc("red", 4)

    # 1. Rotating horizontal white marine X-band radar scanner bar (x=4..18, y=1..4)
    _fill(im, 4, 1, 18, 4, st_out)
    _fill(im, 5, 2, 17, 3, wh_top)
    _fill(im, 10, 2, 12, 3, bl_hi)
    # Tapered radar pedestal mast (x=9..13, y=4..8)
    _fill(im, 9, 4, 13, 8, st_out)
    _fill(im, 10, 4, 12, 8, cw_top)
    _set(im, 11, 5, cw_md)
    _set(im, 11, 6, st_md)

    # 2. Twin maritime VHF communication mast & red/orange navigation beacon (x=22..26, y=1..8)
    _fill(im, 23, 1, 25, 8, st_out)
    _set(im, 24, 1, rd_hi)
    _set(im, 24, 2, or_hi)
    _set(im, 24, 4, wh_top)
    _set(im, 24, 6, st_hi)
    # Cross-yardarm bar connecting radar & VHF mast at y=5
    _fill(im, 12, 5, 24, 7, st_out)
    _fill(im, 13, 5, 23, 6, st_hi)

    # 3. Louvered white-and-navy marine gangway / control penthouse housing (x=3..29, y=7..15)
    _fill(im, 3, 7, 29, 15, st_out)
    _fill(im, 4, 8, 28, 9, wh_top)
    _fill(im, 4, 9, 28, 13, cw_hi)
    # Nautical navy trim band along upper housing
    _fill(im, 4, 9, 28, 10, bl_lo)
    # Crisp air-intake marine louver vents on left and right
    for lx in (6, 7, 8, 9, 10, 11):
        _set(im, lx, 11, nv_md)
        _set(im, lx, 12, st_lo)
    for rx in (19, 20, 21, 22, 23, 24):
        _set(im, rx, 11, nv_md)
        _set(im, rx, 12, st_lo)
    # Center glazed marine signal porthole + orange lifebuoy beacon accent
    _fill(im, 13, 10, 17, 13, nv_md)
    _fill(im, 14, 11, 16, 12, rc("glass", 5))
    _set(im, 26, 11, or_hi)
    _set(im, 26, 12, rd_hi)
    # Grounded steel mounting base skirt (y=13..16)
    _fill(im, 2, 13, 30, 16, st_out)
    _fill(im, 3, 14, 29, 15, st_md)
    _fill(im, 4, 15, 28, 16, st_dk)
    return im


def make_m095_awning_bus_bay_2x1() -> Image.Image:
    """32x16 Cantilevered bus/BRT departure bay shelter canopy with amber bay indicator."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_hi = rc("orange", 4)

    # Twin cantilevered rooftop bracket arms (y=1..4)
    for bx in (5, 25):
        _fill(im, bx, 1, bx + 2, 4, st_out)
        _set(im, bx, 2, cw_top)
        _set(im, bx + 1, 2, st_md)

    # Sloped composite coolwhite & teal bus bay wing roof (x=1..31, y=3..11)
    _fill(im, 1, 3, 31, 12, st_out)
    _fill(im, 2, 4, 30, 6, wh_top)
    _fill(im, 2, 6, 30, 9, cw_top)
    # Subtle corrugated roof ribs
    for rx in range(5, 29, 4):
        _fill(im, rx, 5, rx + 1, 9, cw_hi)
        _set(im, rx + 1, 6, st_hi)
    # Vibrant teal transit fascia bar with amber digital bay number readout (y=9..12)
    _fill(im, 2, 9, 30, 12, tl_lo)
    _fill(im, 2, 9, 30, 10, tl_hi)
    _fill(im, 2, 10, 30, 11, tl_md)
    # Digital bay LED readout board in center (x=9..23, y=9..12)
    _fill(im, 9, 9, 23, 12, st_dk)
    _fill(im, 10, 10, 13, 11, yl_hi)
    _set(im, 15, 10, or_hi)
    _fill(im, 17, 10, 22, 11, yl_md)
    # Shadowed cantilevered soffit underside (y=12..15)
    _fill(im, 2, 12, 30, 14, st_dk)
    _fill(im, 4, 12, 28, 13, st_lo)
    for lx in (6, 15, 24):
        _fill(im, lx, 12, lx + 2, 13, yl_hi)
    _fill(im, 3, 14, 29, 15, st_out)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m095_prop_atc_radome_2x2": make_m095_prop_atc_radome_2x2,
        "m095_prop_wave_skylight_4x2": make_m095_prop_wave_skylight_4x2,
        "m095_awning_hsr_canopy_3x1": make_m095_awning_hsr_canopy_3x1,
        "m095_sign_metro_hood_2x1": make_m095_sign_metro_hood_2x1,
        "m095_prop_marine_radar_2x1": make_m095_prop_marine_radar_2x1,
        "m095_awning_bus_bay_2x1": make_m095_awning_bus_bay_2x1,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        _assert_single_8conn(im, pid)
        saved.append(save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Compact Composition Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2"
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


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped_roof {prefix} must be >= 2 rows"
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
    for ry in range(1, rows - 1):
        out.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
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


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, ground_row: bool = False) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        if ground_row and y == y1_excl - 1:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Global Airports, ATC Towers, Hangars, HSR Hubs, Metro,
# Bus Terminals, Ferry Passenger Terminals & Monorail Stations
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. International Airport Main Terminal T1 (16x11)
    buildings.append({
        "id": "m095_intl_airport_terminal_t1",
        "nameKo": "국제공항 제1여객터미널",
        "nameEn": "International Airport Main Terminal T1",
        "category": "transit",
        "style": "gl-airport-mega",
        "interior": "airport_terminal",
        "width": 16,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
            {"x": 13, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "airport", "terminal", "international-airport", "aviation",
            "공항", "국제공항", "여객터미널", "터미널", "출국장", "교통허브",
        ],
        "stamps": [
            # Tall central sweeping glass departure hall (x=3..13, y=0..11)
            deck("gl_deck_steel", 3, 0, 10, 3),
            *wall_rows("gl_wall_glass_dubai", 3, 3, 9, 10, ground_row=False),
            *wall_rows("gl_wall_civic_white", 3, 9, 11, 10, ground_row=True),
            # Flanking lower boarding concourse piers (x=0..3 and x=13..16, y=3..11)
            deck("gl_deck_steel", 0, 3, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 11, 3, ground_row=True),
            deck("gl_deck_steel", 13, 3, 3, 2),
            *wall_rows("gl_wall_civic_white", 13, 5, 11, 3, ground_row=True),
            # Grounded roof vault skylight & flanking concourse skylights on solid deck cells
            p("m095_prop_wave_skylight_4x2", 6, 0),
            p("gl_prop_skylight_2x1", 4, 1),
            p("gl_prop_skylight_2x1", 10, 1),
            p("gl_prop_hvac", 1, 3),
            p("gl_prop_hvac", 14, 3),
            # Concourse panoramic windows & arrival signage
            *[p("gl_win_ribbon", x, 6) for x in (1, 14)],
            *[p("gl_win_ribbon", x, 8) for x in (1, 14)],
            p("gl_sign_civic_2x1", 7, 8),
            p("m095_awning_hsr_canopy_3x1", 6, 9),
            p("m095_awning_bus_bay_2x1", 1, 9),
            p("m095_awning_bus_bay_2x1", 13, 9),
            # Ground-floor terminal entrances & check-in vitrines
            p("gl_door_terminal_2x1", 1, 10),
            p("gl_win_shop_2x1", 4, 10),
            p("gl_door_terminal_2x1", 7, 10),
            p("gl_win_shop_2x1", 10, 10),
            p("gl_door_terminal_2x1", 13, 10),
        ],
    })

    # 2. Airport Air Traffic Control Tower (8x12)
    buildings.append({
        "id": "m095_atc_control_tower",
        "nameKo": "공항 항공관제탑",
        "nameEn": "Airport Air Traffic Control Tower",
        "category": "transit",
        "style": "gl-atc-tower",
        "interior": "control_tower",
        "width": 8,
        "height": 12,
        "doorEvents": [{"x": 3, "y": 11, "w": 2, "h": 1}],
        "tags": [
            "region:global", "transit", "airport", "atc", "control-tower", "radar", "aviation",
            "관제탑", "항공관제탑", "공항", "레이더", "타워",
        ],
        "stamps": [
            # Base radar operations podium (x=0..8, y=7..12) stamped first so tower shaft rises cleanly
            deck("gl_deck_conc", 0, 7, 8, 2),
            *wall_rows("gl_wall_civic_white", 0, 9, 12, 8, ground_row=True),
            # Tall slender concrete & glass ATC tower shaft (x=1..7, y=0..8)
            deck("gl_deck_steel", 1, 0, 6, 2),
            *wall_rows("gl_wall_glass_dubai", 1, 2, 4, 6, ground_row=False),
            *wall_rows("gl_wall_civic_white", 1, 4, 8, 6, ground_row=False),
            # Grounded wrap-around ATC glass cab + ASR radome + radar dish + VHF antenna on top deck
            p("gl_prop_sat_dish", 1, 0),
            p("m095_prop_atc_radome_2x2", 3, 0),
            p("gl_prop_antenna", 6, 0),
            # Tower shaft symmetrical service & stairwell glazing
            p("gl_win_casement_lit", 3, 4),
            p("gl_win_casement_lit", 4, 4),
            p("gl_win_casement_lit", 3, 5),
            p("gl_win_casement_lit", 4, 5),
            p("gl_win_casement", 3, 6),
            p("gl_win_casement", 4, 6),
            # Operations podium windows, signage & secure terminal entry
            p("gl_win_ribbon", 1, 9),
            p("gl_sign_civic_2x1", 3, 9),
            p("gl_win_ribbon", 6, 9),
            p("gl_awning_blue_2x1", 3, 10),
            p("gl_win_casement_lit", 1, 11),
            p("gl_door_terminal_2x1", 3, 11),
            p("gl_win_casement_lit", 6, 11),
        ],
    })

    # 3. Regional Airport Departure Concourse with Integrated ATC Tower (14x9)
    buildings.append({
        "id": "m095_regional_airport_concourse",
        "nameKo": "지방공항 여객청사·소형관제탑",
        "nameEn": "Regional Airport Concourse & Integrated ATC Tower",
        "category": "transit",
        "style": "gl-regional-airport",
        "interior": "airport_terminal",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "airport", "regional-airport", "concourse", "atc",
            "지방공항", "공항청사", "여객청사", "관제탑", "터미널",
        ],
        "stamps": [
            # Right sloped-steel regional departure concourse (x=4..14, y=2..9)
            *sloped_roof("gl_roof_steel", 4, 2, 10, 2),
            *wall_rows("gl_wall_glass_dubai", 4, 4, 7, 10, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 7, 9, 10, ground_row=True),
            # Left integrated 4-wide ATC operations tower (x=0..4, y=0..9)
            deck("gl_deck_steel", 0, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 4, ground_row=True),
            # Grounded ATC radome cab on solid left tower roof
            p("m095_prop_atc_radome_2x2", 1, 0),
            # Tower windows
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("gl_win_casement_lit", 1, 5),
            p("gl_win_casement_lit", 2, 5),
            # Concourse canopy, signage & entrances
            p("gl_sign_civic_2x1", 8, 6),
            p("gl_awning_teal_2x1", 1, 7),
            p("m095_awning_hsr_canopy_3x1", 7, 7),
            p("gl_door_terminal_2x1", 1, 8),
            p("gl_win_shop_2x1", 5, 8),
            p("gl_door_terminal_2x1", 8, 8),
            p("gl_win_shop_2x1", 11, 8),
        ],
    })

    # 4. Desert Hub International Airport Terminal (16x10)
    buildings.append({
        "id": "m095_desert_hub_airport_terminal",
        "nameKo": "글로벌 사막 허브 공항 터미널",
        "nameEn": "Desert Hub International Airport Terminal",
        "category": "transit",
        "style": "gl-mena-airport",
        "interior": "airport_terminal",
        "width": 16,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
            {"x": 13, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "airport", "desert-hub", "dome", "mena", "terminal",
            "사막공항", "허브공항", "중동공항", "국제터미널", "돔",
        ],
        "stamps": [
            # Grand central domed sandstone & glass atrium (x=4..12, y=0..10)
            deck("gl_deck_sand", 4, 0, 8, 3),
            *wall_rows("gl_wall_glass_dubai", 4, 3, 7, 8, ground_row=False),
            *wall_rows("gl_wall_sandstone", 4, 7, 10, 8, ground_row=True),
            # Flanking sandstone sun-screen boarding wings (x=0..4 and x=12..16, y=2..10)
            deck("gl_deck_sand", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 10, 4, ground_row=True),
            deck("gl_deck_sand", 12, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 12, 4, 10, 4, ground_row=True),
            # Grounded centered terminal dome + wing solar arrays
            p("gl_prop_dome_2x2", 7, 0),
            p("gl_prop_solar_2x1", 1, 2),
            p("gl_prop_solar_2x1", 13, 2),
            # Mashrabiya geometric sun-screen facade windows on wings
            p("gl_win_mashrabiya", 1, 5),
            p("gl_win_mashrabiya", 2, 5),
            p("gl_win_mashrabiya", 13, 5),
            p("gl_win_mashrabiya", 14, 5),
            p("gl_win_arched", 1, 7),
            p("gl_win_arched", 2, 7),
            p("gl_win_arched", 13, 7),
            p("gl_win_arched", 14, 7),
            # Glazed arrival canopy & symmetrical triple portals
            p("gl_sign_civic_2x1", 7, 7),
            p("gl_awning_teal_2x1", 7, 8),
            p("gl_door_souq_2x1", 1, 9),
            p("gl_win_arched", 5, 9),
            p("gl_door_terminal_2x1", 7, 9),
            p("gl_win_arched", 10, 9),
            p("gl_door_souq_2x1", 13, 9),
        ],
    })

    # 5. Wide-Body Aviation Maintenance Hangar (14x9)
    buildings.append({
        "id": "m095_aviation_maintenance_hangar",
        "nameKo": "대형 항공기 정비 격납고",
        "nameEn": "Wide-Body Aviation Maintenance Hangar",
        "category": "industrial",
        "style": "gl-aviation-hangar",
        "interior": "hangar",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 12, "y": 8, "w": 1, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "airport", "hangar", "aviation", "maintenance", "industrial",
            "격납고", "항공기정비", "비행기격납고", "공항시설",
        ],
        "stamps": [
            # Main wide-span corrugated steel hangar hall (x=0..10, y=0..9)
            *sloped_roof("gl_roof_steel", 0, 0, 10, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 9, 10, ground_row=True),
            # Attached 2-story avionics & engineering office annex (x=10..14, y=2..9)
            deck("gl_deck_conc", 10, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 10, 4, 9, 4, ground_row=True),
            # Grounded HVAC & comms antenna on flat annex deck
            p("gl_prop_hvac", 11, 2),
            p("gl_prop_antenna", 12, 2),
            # High-bay hangar clerestory windows
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("gl_sign_civic_2x1", 4, 6),
            # Annex office glazing
            p("gl_win_ribbon", 11, 5),
            p("gl_win_ribbon", 12, 5),
            p("gl_win_casement_lit", 11, 7),
            p("gl_win_casement_lit", 12, 7),
            # Twin wide hangar doors + crew access door
            p("gl_door_loading_2x1", 2, 8),
            p("gl_door_loading_2x1", 6, 8),
            p("gl_door_apt_1x1", 12, 8),
        ],
    })

    # 6. Executive Private Jet FBO Terminal (10x8)
    buildings.append({
        "id": "m095_vip_private_jet_fbo",
        "nameKo": "비즈니스 제트기 전용 터미널(FBO)",
        "nameEn": "Executive Private Jet FBO Terminal",
        "category": "transit",
        "style": "gl-executive-fbo",
        "interior": "airport_lounge",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:global", "transit", "airport", "fbo", "private-jet", "helipad", "vip",
            "전용기터미널", "비즈니스제트", "VIP터미널", "헬리패드", "공항",
        ],
        "stamps": [
            # Executive 3-row steel rooftop deck supporting a helipad + skylight (x=0..10, y=0..8)
            deck("gl_deck_steel", 0, 0, 10, 3),
            *wall_rows("gl_wall_glass_dubai", 0, 3, 6, 10, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 6, 8, 10, ground_row=True),
            # Grounded rooftop helipad + executive lounge skylight
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_helipad_3x3", 6, 0),
            # Glazed arrival canopy & centered VIP lobby portal
            p("m095_awning_hsr_canopy_3x1", 3, 6),
            p("gl_win_shop_2x1", 1, 7),
            p("gl_door_terminal_2x1", 4, 7),
            p("gl_win_shop_2x1", 7, 7),
        ],
    })

    # 7. Airport Air Cargo Logistics Hub (13x8)
    buildings.append({
        "id": "m095_airport_air_cargo_hub",
        "nameKo": "공항 국제 항공화물 터미널",
        "nameEn": "Airport Air Cargo Logistics Hub",
        "category": "industrial",
        "style": "gl-air-cargo",
        "interior": "cargo_warehouse",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 10, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "airport", "cargo", "freight", "logistics", "customs",
            "항공화물", "화물터미널", "물류허브", "공항화물", "세관",
        ],
        "stamps": [
            # Wide air-freight sorting bay (x=0..9, y=1..8)
            deck("gl_deck_steel", 0, 1, 9, 2),
            *wall_rows("gl_wall_industrial", 0, 3, 8, 9, ground_row=True),
            # Taller customs & flight-dispatch block (x=9..13, y=0..8)
            deck("gl_deck_conc", 9, 0, 4, 2),
            *wall_rows("gl_wall_panelka", 9, 2, 8, 4, ground_row=True),
            # Grounded rooftop cooling unit, solar array & satellite dish
            p("gl_prop_cooling_tower_2x2", 1, 1),
            p("gl_prop_solar_2x1", 5, 1),
            p("gl_prop_sat_dish", 10, 0),
            p("gl_prop_hvac", 11, 0),
            # Cargo clerestory & customs office windows
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 6, 4),
            p("gl_win_ribbon", 10, 3),
            p("gl_win_ribbon", 11, 3),
            p("gl_sign_civic_2x1", 10, 5),
            # Dual cargo loading doors + customs glass entrance
            p("gl_door_loading_2x1", 1, 7),
            p("gl_door_loading_2x1", 5, 7),
            p("gl_door_terminal_2x1", 10, 7),
        ],
    })

    # 8. High-Speed Rail Central Mega Hub (16x11)
    buildings.append({
        "id": "m095_hsr_central_mega_station",
        "nameKo": "초고속철도 중앙 메가 터미널",
        "nameEn": "High-Speed Rail Central Mega Hub",
        "category": "transit",
        "style": "gl-hsr-megahub",
        "interior": "train_station",
        "width": 16,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
            {"x": 13, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "rail", "hsr", "high-speed-rail", "central-station", "hub",
            "고속철도", "고속철역", "중앙역", "기차역", "철도허브", "KTX", "신칸센", "TGV",
        ],
        "stamps": [
            # Tall central vaulted HSR concourse hall (x=3..13, y=0..11)
            deck("gl_deck_steel", 3, 0, 10, 3),
            *wall_rows("gl_wall_glass_dubai", 3, 3, 8, 10, ground_row=False),
            *wall_rows("gl_wall_civic_white", 3, 8, 11, 10, ground_row=True),
            # Symmetrical ticketing & rail-mall wings (x=0..3 and x=13..16, y=2..11)
            deck("gl_deck_conc", 0, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 11, 3, ground_row=True),
            deck("gl_deck_conc", 13, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 13, 4, 11, 3, ground_row=True),
            # Sweeping wave skylight + flanking glazed monitors on solid roof decks
            p("m095_prop_wave_skylight_4x2", 6, 0),
            p("gl_prop_skylight_2x1", 4, 1),
            p("gl_prop_skylight_2x1", 10, 1),
            p("gl_prop_hvac", 1, 2),
            p("gl_prop_hvac", 14, 2),
            # Wing windows + transit transfer signage + wide HSR glazed canopies
            p("gl_win_ribbon", 1, 5),
            p("gl_win_ribbon", 14, 5),
            p("gl_win_casement_lit", 1, 7),
            p("gl_win_casement_lit", 14, 7),
            p("m095_sign_metro_hood_2x1", 4, 8),
            p("gl_sign_civic_2x1", 7, 8),
            p("m095_sign_metro_hood_2x1", 10, 8),
            p("m095_awning_hsr_canopy_3x1", 6, 9),
            p("gl_awning_blue_2x1", 1, 9),
            p("gl_awning_blue_2x1", 13, 9),
            # Ground-floor triple portals & concourse vitrines
            p("gl_door_terminal_2x1", 1, 10),
            p("gl_win_shop_2x1", 4, 10),
            p("gl_door_civic_2x1", 7, 10),
            p("gl_win_shop_2x1", 10, 10),
            p("gl_door_terminal_2x1", 13, 10),
        ],
    })

    # 9. High-Speed Rail Glazed Arch Station (13x9)
    buildings.append({
        "id": "m095_hsr_glass_concourse_station",
        "nameKo": "고속철도 유리 웨이브 아치 역사",
        "nameEn": "High-Speed Rail Glazed Wave-Arch Station",
        "category": "transit",
        "style": "gl-hsr-glass",
        "interior": "train_station",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "rail", "hsr", "glass-station", "skylight",
            "고속철역", "유리역사", "철도역", "기차역", "아치역사",
        ],
        "stamps": [
            # Full-span steel roof deck supporting twin sweeping wave skylights (x=0..13, y=0..9)
            deck("gl_deck_steel", 0, 0, 13, 3),
            *wall_rows("gl_wall_glass_dubai", 0, 3, 7, 13, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 9, 13, ground_row=True),
            # Twin wave-arch skylights grounded side-by-side
            p("m095_prop_wave_skylight_4x2", 1, 0),
            p("gl_prop_hvac", 6, 1),
            p("m095_prop_wave_skylight_4x2", 8, 0),
            # Twin HSR glazed canopies & station signage
            p("gl_sign_civic_2x1", 5, 6),
            p("m095_awning_hsr_canopy_3x1", 1, 7),
            p("m095_awning_hsr_canopy_3x1", 9, 7),
            p("gl_door_terminal_2x1", 2, 8),
            p("gl_win_shop_2x1", 5, 8),
            p("gl_win_ribbon", 7, 8),
            p("gl_door_terminal_2x1", 9, 8),
        ],
    })

    # 10. Grand Heritage Central Rail Terminus (14x10)
    buildings.append({
        "id": "m095_historic_grand_rail_terminus",
        "nameKo": "근대 아치형 중앙 기차역",
        "nameEn": "Grand Heritage Central Rail Terminus",
        "category": "transit",
        "style": "gl-heritage-rail",
        "interior": "train_station",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "rail", "heritage-station", "grand-central", "terminus",
            "중앙역", "근대역사", "기차역", "철도터미널", "아치역",
        ],
        "stamps": [
            # Grand central copper-teal mansard pavilion (x=4..10, y=0..10)
            *sloped_roof("gl_roof_teal", 4, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 4, 3, 10, 6, ground_row=True),
            # Flanking 2-row teal mansard station wings (x=0..4 and x=10..14, y=2..10)
            *sloped_roof("gl_roof_teal", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 10, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 10, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 10, 4, 10, 4, ground_row=True),
            # Rhythmic grand arched station windows
            *[p("gl_win_arched", x, 4) for x in (5, 6, 7, 8)],
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 2, 5),
            p("gl_win_arched", 11, 5),
            p("gl_win_arched", 12, 5),
            p("gl_win_arched", 5, 6),
            p("gl_win_arched", 8, 6),
            p("gl_sign_civic_2x1", 6, 7),
            p("gl_win_casement_lit", 1, 7),
            p("gl_win_casement_lit", 2, 7),
            p("gl_win_casement_lit", 11, 7),
            p("gl_win_casement_lit", 12, 7),
            # Modern glazed entry addition canopy + triple portals
            p("m095_awning_hsr_canopy_3x1", 5, 8),
            p("gl_awning_teal_2x1", 1, 8),
            p("gl_awning_teal_2x1", 11, 8),
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_win_arched", 4, 9),
            p("gl_door_civic_2x1", 6, 9),
            p("gl_win_arched", 9, 9),
            p("gl_door_terminal_2x1", 11, 9),
        ],
    })

    # 11. Suburban Commuter Rail Station (10x7)
    buildings.append({
        "id": "m095_suburban_commuter_rail_station",
        "nameKo": "교외 광역전철·통근열차역",
        "nameEn": "Suburban Commuter Rail Station",
        "category": "transit",
        "style": "gl-commuter-rail",
        "interior": "train_station",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "region:global", "transit", "rail", "commuter-station", "suburban-rail", "station",
            "전철역", "광역전철", "통근역", "교외역", "기차역",
        ],
        "stamps": [
            # Terracotta pitched station roof (x=0..10, y=0..7)
            *sloped_roof("gl_roof_terra", 0, 0, 10, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 7, 10, ground_row=True),
            # Ticket hall windows, metro/rail emblem hood & feeder bus bay canopy
            p("gl_win_casement_lit", 1, 3),
            p("gl_win_casement_lit", 2, 3),
            p("m095_sign_metro_hood_2x1", 4, 3),
            p("gl_win_casement_lit", 7, 3),
            p("gl_win_casement_lit", 8, 3),
            p("m095_awning_bus_bay_2x1", 1, 5),
            p("gl_awning_blue_2x1", 4, 5),
            p("gl_awning_teal_2x1", 7, 5),
            p("gl_win_shop_2x1", 1, 6),
            p("gl_door_terminal_2x1", 4, 6),
            p("gl_win_shop_2x1", 7, 6),
        ],
    })

    # 12. Metropolitan Grand Subway Entrance Pavilion (8x6)
    buildings.append({
        "id": "m095_metro_grand_subway_entrance",
        "nameKo": "도심 지하철 대형 유리 출입구",
        "nameEn": "Metropolitan Grand Subway Entrance Pavilion",
        "category": "transit",
        "style": "gl-metro-glass",
        "interior": "subway_entrance",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "region:global", "transit", "metro", "subway", "underground", "entrance", "portal",
            "지하철", "지하철출입구", "지하철역", "메트로", "도시철도",
        ],
        "stamps": [
            # Sleek glass-and-steel metro headhouse (x=0..8, y=0..6)
            deck("gl_deck_steel", 0, 0, 8, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 6, 8, ground_row=True),
            # Twin symmetrical rooftop daylight wells
            p("gl_prop_skylight_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            # Centered metro portal sign hood + glazed entry canopy
            p("m095_sign_metro_hood_2x1", 3, 3),
            p("gl_awning_blue_2x1", 3, 4),
            p("gl_door_terminal_2x1", 3, 5),
        ],
    })

    # 13. Compact Metro & Tram Portal Kiosk (6x6)
    buildings.append({
        "id": "m095_metro_compact_kiosk_portal",
        "nameKo": "역세권 지하철·트램 출입구 키오스크",
        "nameEn": "Compact Metro & Tram Portal Kiosk",
        "category": "transit",
        "style": "gl-metro-kiosk",
        "interior": "subway_entrance",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "region:global", "transit", "metro", "subway", "tram", "kiosk", "entrance",
            "지하철출구", "트램역", "소형역사", "출입구", "메트로",
        ],
        "stamps": [
            # Compact teal-roofed civic subway entrance pavilion (x=0..6, y=0..6)
            *sloped_roof("gl_roof_teal", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 6, ground_row=True),
            # Metro emblem hood & sheltered portal
            p("m095_sign_metro_hood_2x1", 2, 3),
            p("gl_awning_blue_2x1", 2, 4),
            p("gl_win_ribbon", 1, 5),
            p("gl_door_terminal_2x1", 2, 5),
            p("gl_win_ribbon", 4, 5),
        ],
    })

    # 14. Interchange Metro & Concourse Transfer Hub (11x8)
    buildings.append({
        "id": "m095_metro_underground_transfer_hub",
        "nameKo": "지하철 환승센터·역세권 복합출입구",
        "nameEn": "Interchange Metro & Concourse Transfer Hub",
        "category": "transit",
        "style": "gl-metro-interchange",
        "interior": "subway_station",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "metro", "subway", "interchange", "transfer-hub",
            "환승역", "지하철환승", "환승센터", "메트로허브", "도시철도",
        ],
        "stamps": [
            # Left main ventilation & elevator shaft block (x=0..7, y=0..8)
            deck("gl_deck_conc", 0, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 8, 7, ground_row=True),
            # Right glazed transfer atrium wing (x=7..11, y=2..8)
            deck("gl_deck_steel", 7, 2, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 7, 4, 8, 4, ground_row=True),
            # Grounded mechanical penthouse + skylight + solar roof
            p("gl_prop_penthouse_2x2", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("gl_prop_solar_2x1", 8, 2),
            # Facade windows & dual metro sign hoods
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("gl_win_ribbon", 4, 3),
            p("gl_win_ribbon", 5, 3),
            p("m095_sign_metro_hood_2x1", 2, 5),
            p("m095_sign_metro_hood_2x1", 8, 5),
            p("m095_awning_hsr_canopy_3x1", 1, 6),
            p("m095_awning_bus_bay_2x1", 8, 6),
            p("gl_door_terminal_2x1", 2, 7),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_door_terminal_2x1", 8, 7),
        ],
    })

    # 15. Intercity Express Bus Terminal Hub (14x9)
    buildings.append({
        "id": "m095_intercity_bus_terminal_hub",
        "nameKo": "고속·시외버스 종합터미널",
        "nameEn": "Intercity Express Bus Terminal Hub",
        "category": "transit",
        "style": "gl-bus-terminal",
        "interior": "bus_terminal",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "bus", "bus-terminal", "express-bus", "coach-station",
            "버스터미널", "고속버스터미널", "시외버스터미널", "종합터미널", "승차장",
        ],
        "stamps": [
            # Wide concrete-deck express bus terminal (x=0..14, y=0..9)
            deck("gl_deck_conc", 0, 0, 14, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 14, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 6, 9, 14, ground_row=True),
            # Grounded solar arrays, central waiting-hall skylight & HVAC units
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_hvac", 4, 0),
            p("gl_prop_skylight_2x1", 6, 0),
            p("gl_prop_hvac", 9, 0),
            p("gl_prop_solar_2x1", 11, 0),
            # Upper concourse & ticketing lounge ribbon windows
            *[p("gl_win_ribbon", x, 3) for x in (1, 2, 4, 5, 8, 9, 11, 12)],
            p("gl_sign_civic_2x1", 6, 4),
            p("gl_win_shop_2x1", 1, 5),
            p("gl_win_shop_2x1", 11, 5),
            # Triple cantilevered bus-bay departure shelters
            p("m095_awning_bus_bay_2x1", 1, 7),
            p("m095_awning_bus_bay_2x1", 6, 7),
            p("m095_awning_bus_bay_2x1", 11, 7),
            # Flanking coach bays + central passenger hall entrance
            p("gl_door_loading_2x1", 1, 8),
            p("gl_win_shop_2x1", 4, 8),
            p("gl_door_terminal_2x1", 6, 8),
            p("gl_win_shop_2x1", 9, 8),
            p("gl_door_loading_2x1", 11, 8),
        ],
    })

    # 16. Urban BRT Rapid Bus Transfer Station (9x7)
    buildings.append({
        "id": "m095_brt_urban_bus_depot",
        "nameKo": "도심 BRT 간선급행버스 환승정류장",
        "nameEn": "Urban BRT Rapid Bus Transfer Station",
        "category": "transit",
        "style": "gl-brt-station",
        "interior": "bus_station",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "bus", "brt", "rapid-transit", "bus-station",
            "BRT", "간선급행버스", "버스환승장", "도심버스", "정류장",
        ],
        "stamps": [
            # Sleek glass-and-steel BRT corridor station (x=0..9, y=0..7)
            deck("gl_deck_steel", 0, 0, 9, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 7, 9, ground_row=True),
            # Grounded eco-solar panels, skylight & dispatch mast
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("gl_prop_antenna", 7, 0),
            # Transit emblem & twin bus bay shelters
            p("m095_sign_metro_hood_2x1", 3, 3),
            p("m095_awning_bus_bay_2x1", 1, 5),
            p("m095_awning_bus_bay_2x1", 6, 5),
            p("gl_door_terminal_2x1", 1, 6),
            p("gl_win_shop_2x1", 3, 6),
            p("gl_door_terminal_2x1", 6, 6),
        ],
    })

    # 17. International Cruise & Ferry Passenger Terminal (15x10)
    buildings.append({
        "id": "m095_intl_ferry_passenger_terminal",
        "nameKo": "국제 항만 크루즈·여객터미널",
        "nameEn": "International Cruise & Ferry Passenger Terminal",
        "category": "transit",
        "style": "gl-cruise-terminal",
        "interior": "ferry_terminal",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "ferry", "cruise", "port", "harbor", "maritime", "terminal",
            "항만여객터미널", "여객터미널", "크루즈터미널", "국제여객선", "항구", "선착장",
        ],
        "stamps": [
            # Wide sweeping waterfront passenger concourse (x=4..15, y=1..10)
            deck("gl_deck_steel", 4, 1, 11, 3),
            *wall_rows("gl_wall_glass_dubai", 4, 4, 8, 11, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 8, 10, 11, ground_row=True),
            # Left taller harbor-master & marine radar tower wing (x=0..4, y=0..10)
            deck("gl_deck_steel", 0, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 10, 4, ground_row=True),
            # Grounded marine X-band radar + wave skylight + concourse skylight
            p("m095_prop_marine_radar_2x1", 1, 0),
            p("m095_prop_wave_skylight_4x2", 6, 1),
            p("gl_prop_skylight_2x1", 11, 2),
            # Marine bridge windows
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("gl_win_casement_lit", 1, 5),
            p("gl_win_casement_lit", 2, 5),
            p("gl_sign_civic_2x1", 7, 7),
            # Boarding canopies & triple portals (customs, main cruise hall, ferry vehicle gate)
            p("gl_awning_blue_2x1", 1, 8),
            p("m095_awning_hsr_canopy_3x1", 7, 8),
            p("gl_awning_teal_2x1", 12, 8),
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_win_shop_2x1", 4, 9),
            p("gl_door_terminal_2x1", 7, 9),
            p("gl_win_shop_2x1", 10, 9),
            p("gl_door_loading_2x1", 12, 9),
        ],
    })

    # 18. Coastal Ferry & Island Pier Terminal (9x8)
    buildings.append({
        "id": "m095_coastal_ferry_pier_house",
        "nameKo": "연안 여객선·도선 선착장 터미널",
        "nameEn": "Coastal Ferry & Island Pier Terminal",
        "category": "transit",
        "style": "gl-coastal-ferry",
        "interior": "ferry_terminal",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "ferry", "pier", "coastal", "harbor", "boat",
            "연안여객터미널", "선착장", "도선장", "여객선", "부두",
        ],
        "stamps": [
            # Right nautical teal-roofed waiting hall (x=3..9, y=1..8)
            *sloped_roof("gl_roof_teal", 3, 1, 6, 2),
            *wall_rows("gl_wall_civic_white", 3, 3, 8, 6, ground_row=True),
            # Left concrete marine radar lookout block (x=0..4, y=0..8)
            deck("gl_deck_conc", 0, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 8, 4, ground_row=True),
            # Grounded marine radar unit on solid lookout deck
            p("m095_prop_marine_radar_2x1", 1, 0),
            # Nautical windows, signage & gangway awning
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("gl_win_arched", 5, 4),
            p("gl_win_arched", 6, 4),
            p("gl_win_arched", 7, 4),
            p("gl_sign_civic_2x1", 1, 5),
            p("gl_awning_blue_2x1", 1, 6),
            p("m095_awning_bus_bay_2x1", 6, 6),
            # Passenger hall + car-ferry boarding gate
            p("gl_door_terminal_2x1", 1, 7),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_door_loading_2x1", 6, 7),
        ],
    })

    # 19. Elevated Monorail & Skytrain Transfer Station (12x9)
    buildings.append({
        "id": "m095_monorail_sky_transfer_station",
        "nameKo": "모노레일·경전철 고가 환승역",
        "nameEn": "Elevated Monorail & Skytrain Transfer Station",
        "category": "transit",
        "style": "gl-monorail-station",
        "interior": "monorail_station",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "monorail", "skytrain", "lrt", "elevated-station", "transfer",
            "모노레일", "경전철", "고가역", "스카이트레인", "환승역",
        ],
        "stamps": [
            # Futuristic elevated steel-deck & glass concourse (x=0..12, y=0..9)
            deck("gl_deck_steel", 0, 0, 12, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 6, 12, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 6, 9, 12, ground_row=True),
            # Sweeping wave skylight + flanking solar arrays on solid 12x2 roof deck
            p("gl_prop_solar_2x1", 1, 0),
            p("m095_prop_wave_skylight_4x2", 4, 0),
            p("gl_prop_solar_2x1", 9, 0),
            # Symmetrical station signage, metro transfer hood & arrival canopies
            p("m095_sign_metro_hood_2x1", 5, 6),
            p("m095_awning_bus_bay_2x1", 1, 7),
            p("m095_awning_hsr_canopy_3x1", 4, 7),
            p("m095_awning_bus_bay_2x1", 9, 7),
            # Symmetrical triple station portals
            p("gl_door_terminal_2x1", 1, 8),
            p("gl_door_terminal_2x1", 5, 8),
            p("gl_door_terminal_2x1", 9, 8),
        ],
    })

    # 20. Urban Heliport & Multimodal Transit Center (12x10)
    buildings.append({
        "id": "m095_multimodal_heliport_transit_hub",
        "nameKo": "도심 헬리포트·복합 환승 터미널",
        "nameEn": "Urban Heliport & Multimodal Transit Center",
        "category": "transit",
        "style": "gl-multimodal-hub",
        "interior": "transit_hub",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "transit", "heliport", "vertiport", "multimodal", "atc", "transfer-hub",
            "헬리포트", "도심항공", "복합환승센터", "환승터미널", "버티포트", "관제",
        ],
        "stamps": [
            # Tall 3-row concrete rooftop flight deck + glass concourse + civic podium (x=0..12, y=0..10)
            deck("gl_deck_conc", 0, 0, 12, 3),
            *wall_rows("gl_wall_glass_dubai", 0, 3, 7, 12, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 12, ground_row=True),
            # Grounded rooftop helipad (3x3), skylight & mini ATC radome cab (2x2)
            p("gl_prop_helipad_3x3", 1, 0),
            p("gl_prop_skylight_2x1", 5, 1),
            p("m095_prop_atc_radome_2x2", 8, 0),
            # Multimodal metro + HSR + bus transfer canopies & triple portals
            p("m095_sign_metro_hood_2x1", 1, 7),
            p("gl_sign_civic_2x1", 5, 7),
            p("gl_win_ribbon", 9, 7),
            p("gl_win_ribbon", 10, 7),
            p("gl_awning_blue_2x1", 1, 8),
            p("m095_awning_hsr_canopy_3x1", 4, 8),
            p("m095_awning_bus_bay_2x1", 9, 8),
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("gl_door_terminal_2x1", 9, 9),
        ],
    })

    return buildings


def main() -> None:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(saved_parts)} bespoke parts -> {PARTS_DIR.relative_to(REPO)}")
    buildings = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
