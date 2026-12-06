"""Pack `m100_gl_stadiums_landmarks` — 글로벌 실내 스타디움·아레나·수영장·식물원 온실·방송타워·랜드마크 복합관 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m100_*`) into:
  tiledata/modern-city/global2000/packs/m100_gl_stadiums_landmarks/parts/
and compiles 20 distinct indoor sports stadiums, basketball/esports/ice arenas,
Olympic aquatic centers, botanical glass conservatories, broadcast/observation towers,
expo pavilions, aquariums, and landmark civic complexes via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m100_gl_stadiums_landmarks/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Single 8-connected component on every bespoke part
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
"""
from __future__ import annotations

import math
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

PACK_ID = "m100_gl_stadiums_landmarks"
PACK_CODE = "m100"
REGION = "global"
PACK_TITLE = "글로벌 실내 스타디움·아레나·수영장·식물원 온실·방송타워·랜드마크 복합관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Strict Single-Component Gate for Bespoke Parts
# ---------------------------------------------------------------------------

def _assert_single_component(im: Image.Image, label: str) -> None:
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
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{label}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Architectural Modular Parts (`m100_*`)
# ---------------------------------------------------------------------------

def make_m100_crown_stadium_dome_4x2() -> Image.Image:
    """64x32 Geodesic stadium retractable dome oculus with glowing clerestory ring."""
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 4)
    cw_lo = rc("coolwhite", 1)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_md = rc("white", 4)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 4)
    gl_lt = rc("glass", 5)
    gl_br = rc("glass", 6)
    tl_hi = rc("teal", 4)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)

    cx, cy = 31.5, 21.5
    rx, ry = 29.5, 19.5

    # 1. Sweeping elliptical PTFE membrane dome shell (y=2..24)
    for y in range(2, 24):
        for x in range(2, 62):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.90 or y == 2:
                    _set(im, x, y, st_out)
                else:
                    # Top-left sunlight shading across curved dome surface
                    light = -nx * 0.55 - ny * 0.65
                    if light > 0.55:
                        col = wh_top
                    elif light > 0.25:
                        col = wh_hi
                    elif light > -0.05:
                        col = cw_hi
                    elif light > -0.35:
                        col = cw_md
                    else:
                        col = cw_lo
                    _set(im, x, y, col)

    # 2. Geodesic structural steel meridian ribs & concentric tension rings
    for y in range(3, 24):
        for x in range(3, 61):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d >= 0.89:
                continue
            ang = math.atan2(ny, nx)
            # 10 geodesic ribs radiating from oculus
            sector = abs(((ang + math.pi) / (math.pi / 5.0)) % 1.0 - 0.5)
            ring = abs(math.sqrt(d) - 0.68) < 0.035
            if (sector < 0.055 and d > 0.22) or ring:
                _set(im, x, y, st_hi if x < 32 else st_md)

    # 3. Retractable stadium oculus skylight & curved sliding steel rails (x=18..46, y=5..15)
    ocx, ocy = 31.5, 10.2
    orx, ory = 12.5, 4.6
    for y in range(5, 16):
        for x in range(18, 46):
            nx = (x - ocx) / orx
            ny = (y - ocy) / ory
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.78:
                    _set(im, x, y, st_out if y > 10 else st_lo)
                elif d >= 0.62:
                    _set(im, x, y, cw_top if x < 34 else st_hi)
                else:
                    # Translucent stadium interior glow + geodesic lattice across oculus
                    if (x + y) % 5 == 0:
                        _set(im, x, y, gl_br)
                    elif y <= 8:
                        _set(im, x, y, gl_dk)
                    elif y == 9:
                        _set(im, x, y, gl_md)
                    elif y <= 11:
                        _set(im, x, y, tl_hi if abs(x - 31.5) < 6 else gl_hi)
                    else:
                        _set(im, x, y, yl_top if abs(x - 31.5) < 5 else gl_lt)
    # Twin parallel retractable roof track rails flanking oculus
    _fill(im, 14, 9, 20, 11, st_lo)
    _fill(im, 14, 9, 20, 10, wh_top)
    _fill(im, 44, 9, 50, 11, st_lo)
    _fill(im, 44, 9, 50, 10, cw_top)

    # 4. Curved compression ring clerestory & grounded steel plinth (y=23..32)
    _fill(im, 2, 23, 62, 32, st_out)
    _fill(im, 3, 23, 61, 25, wh_top)
    _fill(im, 3, 24, 61, 25, cw_md)
    # Illuminated stadium bowl clerestory bays
    _fill(im, 4, 25, 60, 29, gl_dk)
    for bx in range(5, 58, 5):
        _fill(im, bx, 26, bx + 3, 29, gl_hi if (bx // 5) % 2 == 0 else gl_lt)
        _set(im, bx, 26, gl_br)
        _set(im, bx + 1, 28, yl_hi)
        _fill(im, bx + 3, 25, bx + 5, 29, cw_hi if bx < 32 else st_hi)
    # Grounded reinforced ring beam touching bottom y=31
    _fill(im, 3, 29, 61, 31, cn_md)
    _fill(im, 4, 29, 60, 30, wh_md)
    _fill(im, 4, 31, 60, 32, cn_lo)
    return im


def make_m100_crown_greenhouse_vault_3x2() -> Image.Image:
    """48x32 Botanical conservatory arched glass greenhouse vault with visible tropical canopy."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_md = rc("steel", 3)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 4)
    gl_lt = rc("glass", 5)
    gl_br = rc("glass", 6)
    tl_hi = rc("teal", 4)
    fg_dk = rc("foliage", 2)
    fg_md = rc("foliage", 3)
    fg_hi = rc("foliage", 4)
    fg_lt = rc("foliage", 5)
    gn_hi = rc("green", 4)
    ms_hi = rc("moss", 4)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)

    # 1. Raised crystal ridge cupola lantern (x=12..36, y=1..6)
    _fill(im, 12, 1, 36, 6, st_out)
    _fill(im, 13, 2, 35, 3, wh_top)
    _fill(im, 13, 3, 35, 5, gl_lt)
    for rx in (16, 21, 26, 31):
        _fill(im, rx, 2, rx + 1, 6, cw_hi)

    # 2. Semicircular arched glass barrel vault silhouette (x=2..46, y=5..26)
    cx, cy = 23.5, 25.0
    rx, ry = 21.5, 19.5
    for y in range(5, 26):
        for x in range(2, 46):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.89:
                    _set(im, x, y, st_out)
                else:
                    # Glass tint gradient with top-left sky reflection
                    if y < 10:
                        col = gl_br if x < 24 else gl_lt
                    elif y < 15:
                        col = gl_lt if x < 22 else gl_hi
                    else:
                        col = gl_hi if x < 20 else gl_md
                    _set(im, x, y, col)

    # 3. Lush layered tropical botanical foliage & palm domes glowing inside glass (y=11..26)
    trees = [
        (13, 19, 6.5, 6.0),
        (23, 16, 7.5, 7.0),
        (34, 19, 6.5, 6.0),
        (18, 22, 5.5, 4.5),
        (29, 22, 5.5, 4.5),
    ]
    for tx, ty, trx, try_ in trees:
        for y in range(max(7, int(ty - try_)), 26):
            for x in range(max(4, int(tx - trx)), min(44, int(tx + trx + 1))):
                # Stay strictly inside the glass vault interior
                vnx = (x - cx) / (rx - 2.0)
                vny = (y - cy) / (ry - 2.0)
                if vnx * vnx + vny * vny > 0.92:
                    continue
                fnx = (x - tx) / trx
                fny = (y - ty) / try_
                fd = fnx * fnx + fny * fny
                if fd <= 1.0:
                    h = (x * 7 + y * 13) % 11
                    if fny < -0.25 and fnx < 0.25:
                        col = fg_lt if h > 4 else ms_hi
                    elif fd < 0.45:
                        col = gn_hi if h % 2 == 0 else fg_hi
                    elif fny > 0.35:
                        col = fg_dk
                    else:
                        col = fg_md if h < 5 else fg_hi
                    _set(im, x, y, col)

    # 4. Crisp white arched conservatory ironwork ribs & horizontal purlins
    for rib_x in (8, 15, 23, 24, 32, 39):
        for y in range(6, 26):
            vnx = (rib_x - cx) / rx
            vny = (y - cy) / ry
            if vnx * vnx + vny * vny <= 0.92:
                _set(im, rib_x, y, wh_top if rib_x <= 24 else cw_hi)
    for py in (11, 17, 22):
        for x in range(3, 45):
            vnx = (x - cx) / rx
            vny = (py - cy) / ry
            if vnx * vnx + vny * vny <= 0.90:
                _set(im, x, py, cw_hi if x < 26 else cw_md)
    # Specular diagonal glass catchlights over the foliage
    for k in range(5):
        _set(im, 10 + k, 13 - k, wh_top)
        _set(im, 26 + k, 12 - k, gl_br)
        _set(im, 17 + k, 10 - k, tl_hi)

    # 5. Grounded stone & steel conservatory plinth base (y=26..32)
    _fill(im, 2, 26, 46, 32, st_out)
    _fill(im, 3, 26, 45, 28, wh_top)
    _fill(im, 3, 28, 45, 31, cn_hi)
    for px in (8, 15, 23, 32, 39):
        _fill(im, px, 27, px + 2, 31, cn_md)
        _set(im, px, 27, st_md)
    _fill(im, 3, 31, 45, 32, cn_lo)
    _set(im, 4, 26, gl_dk)  # subtle shadow anchor
    return im


def make_m100_crown_telecom_spire_2x2() -> Image.Image:
    """32x32 Broadcast telecom tower observation pod, microwave gallery & beacon spire."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 4)
    cw_lo = rc("coolwhite", 2)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 4)
    gl_br = rc("glass", 6)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)

    # 1. Red-and-white aviation broadcast spire needle (x=15..17, y=0..11)
    _fill(im, 15, 0, 17, 11, st_out)
    _set(im, 15, 0, rd_hi)
    _set(im, 16, 0, yl_top)
    _set(im, 15, 1, rd_hi)
    _set(im, 16, 1, rd_md)
    for y in range(2, 11):
        band = (y // 2) % 2 == 0
        _set(im, 15, y, wh_top if band else rd_hi)
        _set(im, 16, y, cw_hi if band else rd_md)
    # Cross-dipole broadcast antenna wings (attached directly to mast)
    _fill(im, 12, 4, 20, 5, st_md)
    _set(im, 12, 4, cw_hi)
    _set(im, 19, 4, cw_hi)
    _fill(im, 11, 7, 21, 8, st_md)
    _fill(im, 13, 7, 19, 8, wh_top)

    # 2. Upper microwave & radar equipment collar (x=11..21, y=10..14)
    _fill(im, 11, 10, 21, 14, st_out)
    _fill(im, 12, 11, 20, 12, wh_top)
    _fill(im, 12, 12, 20, 13, cw_md)
    _set(im, 12, 12, gl_br)
    _set(im, 19, 12, gl_br)

    # 3. Iconic beveled saucer observation deck pod (x=3..29, y=14..25)
    # Upper tapered conical silver-white roof cap
    _fill(im, 7, 14, 25, 16, st_out)
    _fill(im, 8, 14, 24, 15, wh_top)
    _fill(im, 8, 15, 24, 16, cw_hi)
    _fill(im, 4, 16, 28, 18, st_out)
    _fill(im, 5, 16, 27, 17, wh_top)
    _fill(im, 5, 17, 27, 18, cw_hi)

    # Panoramic 360-degree glazed observation window gallery (y=18..22)
    _fill(im, 3, 18, 29, 23, st_out)
    _fill(im, 4, 18, 28, 22, gl_dk)
    for gx in range(5, 27, 3):
        _fill(im, gx, 18, gx + 2, 22, gl_hi if gx < 18 else gl_md)
        _set(im, gx, 18, gl_br)
        if gx in (8, 14, 20):
            _set(im, gx + 1, 20, yl_top)
        else:
            _set(im, gx + 1, 20, yl_hi)
        _fill(im, gx + 2, 18, gx + 3, 22, cw_hi if gx < 16 else st_hi)
    # Aviation warning lights at left/right pod rims
    _set(im, 4, 19, rd_hi)
    _set(im, 27, 19, rd_hi)

    # Beveled metallic lower saucer bowl tapering into tower core (y=22..27)
    _fill(im, 5, 22, 27, 24, st_out)
    _fill(im, 6, 22, 26, 23, wh_top)
    _fill(im, 6, 23, 26, 24, cw_lo)
    _fill(im, 8, 24, 24, 27, st_out)
    _fill(im, 9, 24, 23, 26, cw_md)
    _fill(im, 9, 24, 14, 26, cw_hi)

    # 4. Grounded reinforced concrete/steel pedestal base (x=8..24, y=27..32)
    _fill(im, 8, 27, 24, 32, st_out)
    _fill(im, 9, 27, 23, 29, wh_top)
    _fill(im, 9, 29, 23, 31, cn_md)
    for rx in (11, 15, 19):
        _fill(im, rx, 27, rx + 2, 31, st_lo)
    _fill(im, 9, 31, 23, 32, cn_lo)
    return im


def make_m100_crown_aquatic_wave_3x2() -> Image.Image:
    """48x32 Olympic aquatic center wave-ribbed translucent ETFE roof."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_md = rc("steel", 3)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 4)
    gl_lt = rc("glass", 5)
    gl_br = rc("glass", 6)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)

    # 1. Undulating double-crest Olympic wave roof profile (x=2..46)
    def top_y(x: int) -> int:
        # Smooth twin wave crests: high crest at x=13, saddle at x=26, secondary crest at x=36
        t = (x - 2) / 44.0
        crest1 = 11.5 * math.exp(-((t - 0.27) / 0.22) ** 2)
        crest2 = 9.0 * math.exp(-((t - 0.76) / 0.20) ** 2)
        val = 15.0 - crest1 - crest2
        # Gentle taper down at far ends
        edge = 3.0 * ((2.0 * t - 1.0) ** 4)
        return max(3, min(17, int(round(val + edge))))

    for x in range(2, 46):
        y0 = top_y(x)
        # Top wave crest lip (3px curved sculptural fascia)
        _set(im, x, y0, st_out)
        _set(im, x, y0 + 1, wh_top)
        _set(im, x, y0 + 2, cw_hi if x < 28 else cw_md)
        # Translucent ETFE wave-ribbed pillow panels (y0+3 .. 24)
        rib = (x - 2) % 6 == 0
        rib_hi = (x - 2) % 6 == 1
        for y in range(y0 + 3, 24):
            if x in (2, 45):
                _set(im, x, y, st_out)
            elif rib:
                _set(im, x, y, cw_md if y > 17 else wh_top)
            elif rib_hi:
                _set(im, x, y, cw_hi if y < 16 else gl_br)
            else:
                # Shimmering azure/teal cushion gradient
                frac = (y - (y0 + 3)) / max(1, 21 - y0)
                if frac < 0.28:
                    col = gl_br if x < 26 else gl_lt
                elif frac < 0.55:
                    col = gl_lt if x < 24 else tl_lt
                elif frac < 0.80:
                    col = gl_hi if (x // 6) % 2 == 0 else tl_hi
                else:
                    col = tl_md if (x // 6) % 2 == 0 else gl_md
                _set(im, x, y, col)

    # 2. Curved sweeping south canopy soffit & glowing turquoise pool clerestory (y=23..29)
    _fill(im, 2, 23, 46, 32, st_out)
    _fill(im, 3, 23, 45, 25, wh_top)
    _fill(im, 3, 24, 45, 25, cw_hi)
    # Pool-lit natatorium strip windows
    _fill(im, 4, 25, 44, 29, gl_dk)
    for wx in range(5, 42, 6):
        _fill(im, wx, 26, wx + 4, 29, tl_hi if wx < 26 else gl_hi)
        _fill(im, wx, 26, wx + 4, 27, gl_br)
        _set(im, wx + 2, 28, tl_lt)
        _fill(im, wx + 4, 25, wx + 6, 29, wh_hi if wx < 26 else cw_md)

    # 3. Grounded concrete ring beam base (y=29..32)
    _fill(im, 3, 29, 45, 31, cn_md)
    _fill(im, 4, 29, 44, 30, wh_top)
    for px in (8, 14, 20, 26, 32, 38):
        _set(im, px, 30, st_md)
    _fill(im, 4, 31, 44, 32, cn_lo)
    _set(im, 3, 28, tl_lo)
    return im


def make_m100_door_arena_gate_3x1() -> Image.Image:
    """48x16 Arena grand illuminated concourse entry gate (flush bottom row y=15)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 4)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 4)
    gl_br = rc("glass", 6)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    or_hi = rc("orange", 4)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)

    # 1. Sweeping cantilevered illuminated stadium concourse canopy (y=0..4)
    _fill(im, 1, 0, 47, 4, st_out)
    _fill(im, 2, 1, 46, 2, wh_top)
    # Glowing cyan + warm gold architectural stadium LED light bar (purely geometric)
    _fill(im, 2, 2, 46, 3, tl_hi)
    _fill(im, 6, 2, 16, 3, gl_br)
    _fill(im, 19, 2, 29, 3, yl_top)
    _fill(im, 32, 2, 42, 3, gl_br)
    _fill(im, 2, 3, 46, 4, st_lo)

    # 2. Structural portal surround & 3 wide backlit glass concourse door bays (y=4..14)
    _fill(im, 1, 4, 47, 16, st_out)
    # Four sleek brushed-white vertical portal piers
    for px0, px1 in ((2, 5), (16, 18), (30, 32), (43, 46)):
        _fill(im, px0, 4, px1, 14, cw_hi if px0 < 24 else cw_md)
        _fill(im, px0, 4, px0 + 1, 14, wh_top)

    # Three recessed automatic concourse glass entrances
    for bx0, bx1 in ((5, 16), (18, 30), (32, 43)):
        _fill(im, bx0, 4, bx1, 14, gl_dk)
        # Warm glowing arena concourse interior visible through doors
        _fill(im, bx0 + 1, 5, bx1 - 1, 14, gl_lo)
        _fill(im, bx0 + 1, 5, bx1 - 1, 7, yl_top)
        _fill(im, bx0 + 1, 7, bx1 - 1, 9, or_hi)
        _fill(im, bx0 + 1, 9, bx1 - 1, 13, gl_md)
        # Center automatic sliding glass door seam + vertical glass reflection glints
        mid = (bx0 + bx1) // 2
        _fill(im, mid, 5, mid + 1, 14, st_md)
        _set(im, bx0 + 2, 10, gl_br)
        _set(im, bx0 + 3, 9, gl_hi)
        _set(im, mid + 2, 10, tl_lt)
        # Twin brushed-steel push bars
        _fill(im, bx0 + 2, 11, mid, 12, cw_hi)
        _fill(im, mid + 1, 11, bx1 - 2, 12, cw_hi)

    # 3. Grounded granite entrance steps flush to bottom y=15 (y=14..16)
    _fill(im, 1, 14, 47, 16, st_out)
    _fill(im, 2, 14, 46, 15, wh_top)
    _fill(im, 2, 15, 46, 16, cn_md)
    for sx in (10, 23, 36):
        _set(im, sx, 15, cn_lo)
    _set(im, 24, 15, st_hi)
    return im


def make_m100_prop_floodlight_mast_1x2() -> Image.Image:
    """16x32 Stadium floodlight lattice truss mast grounded on concrete footing."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 4)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    wh_top = rc("white", 6)
    gl_br = rc("glass", 6)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)

    # 1. Tilted upper stadium floodlight lamp head bank (x=2..14, y=1..10)
    _fill(im, 2, 1, 14, 10, st_out)
    # Protective aluminum hood visor
    _fill(im, 3, 2, 13, 3, wh_top)
    # Dark reflector interior
    _fill(im, 3, 3, 13, 9, st_lo)
    # 3x2 dazzling halogen/LED stadium lamp matrix
    for ly in (3, 6):
        for lx in (3, 7, 10):
            _fill(im, lx, ly, lx + 2, ly + 2, yl_top if ly == 3 else wh_top)
            _set(im, lx, ly, gl_br if lx == 3 else wh_top)
            _set(im, lx + 1, ly + 1, yl_hi)
    # Bottom lamp yoke bar connecting head solidly to mast
    _fill(im, 4, 9, 12, 11, st_out)
    _fill(im, 5, 9, 11, 10, cw_hi)

    # 2. Open steel X-braced lattice truss pylon (x=5..11, y=11..27)
    # Left & right vertical steel chords
    _fill(im, 5, 11, 7, 27, st_out)
    _fill(im, 5, 11, 6, 27, cw_hi)
    _fill(im, 9, 11, 11, 27, st_out)
    _fill(im, 9, 11, 10, 27, st_hi)
    # Horizontal ladder rungs + diagonal X-bracing (every pixel 8-connected!)
    for ry in (12, 16, 20, 24):
        _fill(im, 6, ry, 10, ry + 1, st_md)
        _set(im, 7, ry, cw_md)
    for by in (12, 16, 20):
        _set(im, 6, by + 1, st_hi)
        _set(im, 7, by + 2, cw_hi)
        _set(im, 8, by + 3, st_md)
        _set(im, 9, by + 1, st_md)
        _set(im, 8, by + 2, st_hi)
        _set(im, 7, by + 3, st_md)

    # 3. Grounded bolted concrete & steel mounting footing (x=3..13, y=27..32)
    _fill(im, 3, 27, 13, 32, st_out)
    _fill(im, 4, 27, 12, 29, wh_top)
    _fill(im, 4, 29, 12, 31, cn_hi)
    _fill(im, 4, 31, 12, 32, cn_lo)
    # Anchor bolt heads
    _set(im, 5, 28, st_lo)
    _set(im, 10, 28, st_lo)
    _set(im, 7, 30, cn_md)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m100_crown_stadium_dome_4x2": make_m100_crown_stadium_dome_4x2,
        "m100_crown_greenhouse_vault_3x2": make_m100_crown_greenhouse_vault_3x2,
        "m100_crown_telecom_spire_2x2": make_m100_crown_telecom_spire_2x2,
        "m100_crown_aquatic_wave_3x2": make_m100_crown_aquatic_wave_3x2,
        "m100_door_arena_gate_3x1": make_m100_door_arena_gate_3x1,
        "m100_prop_floodlight_mast_1x2": make_m100_prop_floodlight_mast_1x2,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        _assert_single_component(im, pid)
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
# 20 Distinct Global Indoor Stadiums, Arenas, Aquatic Centers,
# Botanical Conservatories, Broadcast Towers, Aquariums & Landmark Complexes
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Grand Retractable Geodesic Dome Stadium (16x11)
    buildings.append({
        "id": "m100_grand_geodesic_dome_stadium",
        "nameKo": "글로벌 개폐식 지오데식 돔 스타디움",
        "nameEn": "Grand Retractable Geodesic Dome Stadium",
        "category": "stadium",
        "style": "gl-geodesic-stadium",
        "interior": "stadium_bowl",
        "width": 16,
        "height": 11,
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 3, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "stadium", "dome-stadium", "sports-venue",
            "스타디움", "돔구장", "개폐식돔", "종합경기장", "랜드마크",
            "retractable-dome", "geodesic", "floodlight", "arena",
        ],
        "stamps": [
            # Main stadium bowl drum (x=2..14, y=0..11)
            deck("gl_deck_steel", 2, 0, 12, 3),
            *wall_rows("gl_wall_glass_dubai", 2, 3, 6, 12, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 6, 11, 12, ground_row=True),
            # Flanking stepped ticket concourse wings (x=0..2 and x=14..16, y=4..11)
            deck("gl_deck_conc", 0, 4, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 6, 11, 2, ground_row=True),
            deck("gl_deck_conc", 14, 4, 2, 2),
            *wall_rows("gl_wall_civic_white", 14, 6, 11, 2, ground_row=True),
            # Grounded geodesic dome oculus + twin floodlight masts + skylights on solid deck
            p("m100_prop_floodlight_mast_1x2", 3, 0),
            p("m100_crown_stadium_dome_4x2", 6, 0),
            p("m100_prop_floodlight_mast_1x2", 12, 0),
            p("gl_prop_skylight_2x1", 4, 1),
            p("gl_prop_skylight_2x1", 10, 1),
            # Facade openings & concourse banners
            p("gl_win_ribbon", 0, 7),
            p("gl_win_factory_2x1", 3, 7),
            p("gl_win_factory_2x1", 7, 7),
            p("gl_win_factory_2x1", 11, 7),
            p("gl_win_ribbon", 15, 7),
            p("gl_sign_civic_2x1", 7, 8),
            p("gl_awning_blue_2x1", 2, 9),
            p("gl_awning_blue_2x1", 12, 9),
            # Ground-row entrances & concourse bays
            p("gl_door_terminal_2x1", 2, 10),
            p("gl_win_shop_2x1", 4, 10),
            p("m100_door_arena_gate_3x1", 6, 10),
            p("gl_win_ribbon", 9, 10),
            p("gl_win_shop_2x1", 10, 10),
            p("gl_door_terminal_2x1", 12, 10),
        ],
    })

    # 2. Olympic Wave-Roof Aquatic Center (15x10)
    buildings.append({
        "id": "m100_olympic_aquatic_center",
        "nameKo": "올림픽 웨이브 루프 아쿠아틱 수영장",
        "nameEn": "Olympic Wave-Roof Aquatic Center",
        "category": "stadium",
        "style": "gl-aquatic-wave",
        "interior": "aquatic_center",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 3, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "stadium", "aquatic-center", "swimming-pool",
            "수영장", "올림픽수영장", "아쿠아틱센터", "실내수영장", "랜드마크",
            "olympic", "natatorium", "wave-roof", "sports",
        ],
        "stamps": [
            # Main sweeping natatorium hall (x=2..13, y=0..10)
            deck("gl_deck_steel", 2, 0, 11, 3),
            *wall_rows("gl_wall_glass_dubai", 2, 3, 6, 11, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 6, 10, 11, ground_row=True),
            # Flanking teal-roofed diving & locker wings (x=0..2 and x=13..15, y=3..10)
            *sloped_roof("gl_roof_teal", 0, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 10, 2, ground_row=True),
            *sloped_roof("gl_roof_teal", 13, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 13, 5, 10, 2, ground_row=True),
            # Twin wave-ribbed translucent aquatic roofs + center skylight
            p("m100_crown_aquatic_wave_3x2", 3, 0),
            p("gl_prop_skylight_2x1", 6, 1),
            p("m100_crown_aquatic_wave_3x2", 9, 0),
            # Glazed natatorium facade
            p("gl_win_casement_lit", 1, 6),
            p("gl_win_factory_2x1", 3, 6),
            p("gl_win_factory_2x1", 6, 6),
            p("gl_win_factory_2x1", 10, 6),
            p("gl_win_casement_lit", 13, 6),
            p("gl_sign_civic_2x1", 6, 7),
            p("gl_awning_teal_2x1", 2, 8),
            p("gl_awning_teal_2x1", 11, 8),
            # Ground-row triple entrances
            p("gl_door_terminal_2x1", 2, 9),
            p("gl_win_ribbon", 4, 9),
            p("m100_door_arena_gate_3x1", 6, 9),
            p("gl_win_ribbon", 9, 9),
            p("gl_door_terminal_2x1", 11, 9),
        ],
    })

    # 3. Metropolitan Indoor Basketball & Multi-Event Arena (14x10)
    buildings.append({
        "id": "m100_metro_basketball_arena",
        "nameKo": "메트로폴리탄 농구·멀티 실내 아레나",
        "nameEn": "Metropolitan Indoor Basketball & Multi-Event Arena",
        "category": "stadium",
        "style": "gl-indoor-arena",
        "interior": "indoor_arena",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 3, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "stadium", "arena", "basketball-arena",
            "아레나", "농구경기장", "실내체육관", "공연장", "랜드마크",
            "basketball", "concert-arena", "indoor-sports",
        ],
        "stamps": [
            # Tall central arena drum (x=3..11, y=0..10)
            deck("gl_deck_conc", 3, 0, 8, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 6, 8, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 3, 6, 8, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 3, 8, 10, 8, ground_row=True),
            # Flanking VIP & box-office wings (x=0..3 and x=11..14, y=3..10)
            deck("gl_deck_steel", 0, 3, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 10, 3, ground_row=True),
            deck("gl_deck_steel", 11, 3, 3, 2),
            *wall_rows("gl_wall_civic_white", 11, 5, 10, 3, ground_row=True),
            # Dome crown, twin floodlight masts, wing HVAC
            p("m100_prop_floodlight_mast_1x2", 3, 0),
            p("m100_crown_stadium_dome_4x2", 5, 0),
            p("m100_prop_floodlight_mast_1x2", 10, 0),
            p("gl_prop_hvac", 1, 3),
            p("gl_prop_hvac", 12, 3),
            # Upper concourse ribbon windows & team awnings
            *[p("gl_win_ribbon", x, 4) for x in (4, 6, 7, 9)],
            p("gl_win_shop_2x1", 1, 6),
            p("gl_win_shop_2x1", 11, 6),
            p("gl_sign_civic_2x1", 6, 8),
            p("gl_awning_red_2x1", 1, 8),
            p("gl_awning_red_2x1", 11, 8),
            # Ground-row entrances
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_win_ribbon", 4, 9),
            p("m100_door_arena_gate_3x1", 5, 9),
            p("gl_win_ribbon", 8, 9),
            p("gl_win_ribbon", 9, 9),
            p("gl_door_terminal_2x1", 11, 9),
        ],
    })

    # 4. Global Esports Cyber Dome Arena (12x9)
    buildings.append({
        "id": "m100_esports_cyber_arena",
        "nameKo": "글로벌 e스포츠 사이버 돔 아레나",
        "nameEn": "Global Esports Cyber Dome Arena",
        "category": "stadium",
        "style": "gl-cyber-arena",
        "interior": "esports_arena",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 0, "y": 8, "w": 1, "h": 1},
            {"x": 4, "y": 8, "w": 3, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "stadium", "esports", "arena",
            "e스포츠", "이스포츠", "게임경기장", "사이버아레나", "돔아레나",
            "esports-arena", "cyber-dome", "broadcast", "gaming",
        ],
        "stamps": [
            # Full curtain-glass cyber arena core (x=2..10, y=0..9)
            deck("gl_deck_steel", 2, 0, 8, 3),
            *wall_rows("gl_wall_glass_dubai", 2, 3, 9, 8, ground_row=True),
            # Flanking broadcast uplink wings (x=0..2 and x=10..12, y=2..9)
            deck("gl_deck_steel", 0, 2, 2, 2),
            *wall_rows("gl_wall_industrial", 0, 4, 9, 2, ground_row=True),
            deck("gl_deck_steel", 10, 2, 2, 2),
            *wall_rows("gl_wall_industrial", 10, 4, 9, 2, ground_row=True),
            # Geodesic arena dome + satellite/antenna broadcast uplinks
            p("m100_crown_stadium_dome_4x2", 4, 0),
            p("gl_prop_hvac", 2, 1),
            p("gl_prop_hvac", 9, 1),
            p("gl_prop_sat_dish", 0, 2),
            p("gl_prop_antenna", 11, 2),
            # Facade glazing & illuminated concourse signage
            p("gl_win_factory_2x1", 3, 5),
            p("gl_win_factory_2x1", 7, 5),
            p("gl_sign_civic_2x1", 5, 6),
            p("gl_awning_blue_2x1", 2, 7),
            p("gl_awning_teal_2x1", 8, 7),
            # Ground-row entrances
            p("gl_door_apt_1x1", 0, 8),
            p("gl_win_shop_2x1", 2, 8),
            p("m100_door_arena_gate_3x1", 4, 8),
            p("gl_door_terminal_2x1", 8, 8),
        ],
    })

    # 5. Grand Arched-Glass Botanical Conservatory (15x10)
    buildings.append({
        "id": "m100_botanical_glass_conservatory",
        "nameKo": "대형 유리 아치 식물원 온실관",
        "nameEn": "Grand Arched-Glass Botanical Conservatory",
        "category": "landmark",
        "style": "gl-botanical-glass",
        "interior": "botanical_conservatory",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "botanical-garden", "greenhouse", "conservatory",
            "식물원", "유리온실", "대형온실", "보타닉가든", "랜드마크",
            "glasshouse", "palm-house", "arboretum", "park",
        ],
        "stamps": [
            # Tall central palm-house conservatory (x=4..11, y=0..10)
            deck("gl_deck_steel", 4, 0, 7, 3),
            *wall_rows("gl_wall_glass_dubai", 4, 3, 8, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 8, 10, 7, ground_row=True),
            # Flanking symmetrical orchid & fern glasshouse wings (x=0..4 and x=11..15, y=2..10)
            deck("gl_deck_steel", 0, 2, 4, 3),
            *wall_rows("gl_wall_glass_dubai", 0, 5, 8, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 8, 10, 4, ground_row=True),
            deck("gl_deck_steel", 11, 2, 4, 3),
            *wall_rows("gl_wall_glass_dubai", 11, 5, 8, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 11, 8, 10, 4, ground_row=True),
            # Triple arched glass greenhouse vaults
            p("m100_crown_greenhouse_vault_3x2", 6, 0),
            p("m100_crown_greenhouse_vault_3x2", 1, 2),
            p("m100_crown_greenhouse_vault_3x2", 11, 2),
            # Arched botanical conservatory windows
            *[p("gl_win_arched", x, 4) for x in (5, 7, 9)],
            *[p("gl_win_arched", x, 6) for x in (1, 2, 5, 9, 12, 13)],
            p("gl_sign_civic_2x1", 6, 8),
            # Ground-row entrances & conservatory display bays
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_win_shop_2x1", 4, 9),
            p("gl_door_civic_2x1", 6, 9),
            p("gl_win_shop_2x1", 9, 9),
            p("gl_door_terminal_2x1", 12, 9),
        ],
    })

    # 6. Tropical Ecological Biodome Garden (11x9)
    buildings.append({
        "id": "m100_tropical_biodome_garden",
        "nameKo": "열대 생태 바이오돔 식물원",
        "nameEn": "Tropical Ecological Biodome Garden",
        "category": "landmark",
        "style": "gl-oasis-biodome",
        "interior": "biodome",
        "width": 11,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "region:global", "landmark", "biodome", "botanical-garden", "greenhouse",
            "바이오돔", "열대식물원", "생태관", "온실", "오아시스",
            "tropical-conservatory", "eco-dome", "glass-vault",
        ],
        "stamps": [
            # Central sandstone & glass biome conservatory (x=2..9, y=0..9)
            deck("gl_deck_sand", 2, 0, 7, 3),
            *wall_rows("gl_wall_glass_dubai", 2, 3, 6, 7, ground_row=False),
            *wall_rows("gl_wall_sandstone", 2, 6, 9, 7, ground_row=True),
            # Flanking teal-roofed garden gallery wings (x=0..2 and x=9..11, y=3..9)
            *sloped_roof("gl_roof_teal", 0, 3, 2, 2),
            *wall_rows("gl_wall_sandstone", 0, 5, 9, 2, ground_row=True),
            *sloped_roof("gl_roof_teal", 9, 3, 2, 2),
            *wall_rows("gl_wall_sandstone", 9, 5, 9, 2, ground_row=True),
            # Arched glass greenhouse vault grounded on sandstone deck
            p("m100_crown_greenhouse_vault_3x2", 4, 0),
            # Arched & mashrabiya shaded conservatory apertures
            *[p("gl_win_arched", x, 4) for x in (3, 5, 7)],
            *[p("gl_win_mashrabiya", x, 6) for x in (0, 3, 7, 10)],
            p("gl_awning_teal_2x1", 4, 7),
            # Ground-row carved portal entrance
            p("gl_win_arched", 2, 8),
            p("gl_door_souq_2x1", 4, 8),
            p("gl_win_arched", 8, 8),
        ],
    })

    # 7. Skyline Broadcast & Observation Telecom Tower (10x14)
    buildings.append({
        "id": "m100_sky_broadcast_telecom_tower",
        "nameKo": "초고층 스카이 방송·전망 타워",
        "nameEn": "Skyline Broadcast & Observation Telecom Tower",
        "category": "landmark",
        "style": "gl-broadcast-tower",
        "interior": "observation_tower",
        "width": 10,
        "height": 14,
        "doorEvents": [{"x": 4, "y": 13, "w": 2, "h": 1}],
        "tags": [
            "region:global", "landmark", "broadcast-tower", "observation-tower", "telecom-tower",
            "방송타워", "전망타워", "전파탑", "스카이타워", "랜드마크",
            "skyline-tower", "spire", "tv-tower",
        ],
        "stamps": [
            # Stepped broadcast lobby podium (x=0..10, y=9..14)
            deck("gl_deck_conc", 0, 9, 10, 2),
            *wall_rows("gl_wall_civic_white", 0, 11, 14, 10, ground_row=True),
            # Soaring central telecom tower shaft (x=3..7, y=0..14 — dead-center spire)
            deck("gl_deck_steel", 3, 0, 4, 3),
            *wall_rows("gl_wall_glass_dubai", 3, 3, 6, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 3, 6, 8, 4, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 3, 8, 11, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 3, 11, 14, 4, ground_row=True),
            # Centered observation pod & aviation beacon spire + podium uplink relays
            p("m100_crown_telecom_spire_2x2", 4, 0),
            p("gl_prop_sat_dish", 1, 9),
            p("gl_prop_antenna", 8, 9),
            # Tower elevator glazing & podium broadcast windows
            p("gl_win_ribbon", 4, 4),
            p("gl_win_ribbon", 5, 4),
            p("gl_win_casement_lit", 4, 7),
            p("gl_win_casement_lit", 5, 7),
            p("gl_win_ribbon", 4, 9),
            p("gl_win_ribbon", 5, 9),
            p("gl_win_casement_lit", 1, 11),
            p("gl_sign_civic_2x1", 4, 11),
            p("gl_win_casement_lit", 8, 11),
            # Ground-row grand broadcast lobby entrance
            p("gl_win_shop_2x1", 1, 13),
            p("gl_door_terminal_2x1", 4, 13),
            p("gl_win_shop_2x1", 7, 13),
        ],
    })

    # 8. Global Broadcast Headquarters & Twin-Spire Media Center (14x13)
    buildings.append({
        "id": "m100_twin_spire_media_center",
        "nameKo": "글로벌 방송국·쌍둥이 송신타워 미디어센터",
        "nameEn": "Global Broadcast Headquarters & Twin-Spire Media Center",
        "category": "landmark",
        "style": "gl-media-complex",
        "interior": "broadcast_studio",
        "width": 14,
        "height": 13,
        "doorEvents": [
            {"x": 2, "y": 12, "w": 2, "h": 1},
            {"x": 5, "y": 12, "w": 3, "h": 1},
            {"x": 10, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "broadcast-tower", "media-center", "tv-station",
            "방송국", "미디어센터", "송신타워", "전파탑", "복합관",
            "twin-tower", "telecom", "studio",
        ],
        "stamps": [
            # Wide broadcast studio podium (x=0..14, y=7..13)
            deck("gl_deck_conc", 0, 7, 14, 2),
            *wall_rows("gl_wall_civic_white", 0, 9, 13, 14, ground_row=True),
            # Central master-control atrium bridge (x=5..9, y=5..13)
            deck("gl_deck_steel", 5, 5, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 5, 7, 10, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 5, 10, 13, 4, ground_row=True),
            # Twin symmetrical telecom broadcast towers (x=1..5 and x=9..13, y=0..13)
            deck("gl_deck_steel", 1, 0, 4, 3),
            *wall_rows("gl_wall_glass_dubai", 1, 3, 9, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 1, 9, 13, 4, ground_row=True),
            deck("gl_deck_steel", 9, 0, 4, 3),
            *wall_rows("gl_wall_glass_dubai", 9, 3, 9, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 9, 9, 13, 4, ground_row=True),
            # Twin broadcast observation spires + center bridge uplink deck
            p("m100_crown_telecom_spire_2x2", 2, 0),
            p("m100_crown_telecom_spire_2x2", 10, 0),
            p("gl_prop_sat_dish", 5, 5),
            p("gl_prop_skylight_2x1", 6, 5),
            p("gl_prop_antenna", 8, 5),
            # Studio facade glazing
            *[p("gl_win_ribbon", x, 4) for x in (2, 3, 10, 11)],
            *[p("gl_win_ribbon", x, 6) for x in (2, 3, 10, 11)],
            p("gl_win_factory_2x1", 6, 8),
            *[p("gl_win_casement_lit", x, 10) for x in (2, 3, 10, 11)],
            p("gl_sign_civic_2x1", 6, 10),
            # Triple ground-row studio & atrium entrances
            p("gl_door_terminal_2x1", 2, 12),
            p("m100_door_arena_gate_3x1", 5, 12),
            p("gl_door_terminal_2x1", 10, 12),
        ],
    })

    # 9. Oceanic Wave Grand Aquarium (14x9)
    buildings.append({
        "id": "m100_oceanic_grand_aquarium",
        "nameKo": "오션 웨이브 대형 아쿠아리움 수족관",
        "nameEn": "Oceanic Wave Grand Aquarium",
        "category": "landmark",
        "style": "gl-ocean-aquarium",
        "interior": "aquarium",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "aquarium", "oceanarium", "marine-park",
            "아쿠아리움", "수족관", "해양관", "웨이브루프", "랜드마크",
            "wave-roof", "waterfront", "exhibition",
        ],
        "stamps": [
            # Central deep-sea tank pavilion (x=3..11, y=0..9)
            deck("gl_deck_steel", 3, 0, 8, 3),
            *wall_rows("gl_wall_glass_dubai", 3, 3, 7, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 3, 7, 9, 8, ground_row=True),
            # Flanking teal-roofed coral reef gallery wings (x=0..3 and x=11..14, y=2..9)
            *sloped_roof("gl_roof_teal", 0, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 9, 3, ground_row=True),
            *sloped_roof("gl_roof_teal", 11, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 11, 4, 9, 3, ground_row=True),
            # Undulating aquatic wave roof + flanking tank skylights
            p("gl_prop_skylight_2x1", 3, 1),
            p("m100_crown_aquatic_wave_3x2", 5, 0),
            p("gl_prop_skylight_2x1", 9, 1),
            # Deep blue panoramic tank galleries
            p("gl_win_arched", 1, 5),
            p("gl_win_factory_2x1", 4, 5),
            p("gl_win_factory_2x1", 8, 5),
            p("gl_win_arched", 12, 5),
            p("gl_awning_blue_2x1", 1, 7),
            p("gl_sign_civic_2x1", 6, 7),
            p("gl_awning_teal_2x1", 11, 7),
            # Ground-row entrances & gift gallery
            p("gl_door_terminal_2x1", 1, 8),
            p("gl_win_ribbon", 4, 8),
            p("m100_door_arena_gate_3x1", 5, 8),
            p("gl_win_ribbon", 9, 8),
            p("gl_win_shop_2x1", 11, 8),
        ],
    })

    # 10. World Expo Grand Landmark Pavilion (16x11)
    buildings.append({
        "id": "m100_world_expo_grand_pavilion",
        "nameKo": "월드 엑스포 랜드마크 대형 전시관",
        "nameEn": "World Expo Grand Landmark Pavilion",
        "category": "landmark",
        "style": "gl-world-expo",
        "interior": "expo_hall",
        "width": 16,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 3, "h": 1},
            {"x": 13, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "expo-pavilion", "convention-center", "exhibition-hall",
            "엑스포", "월드엑스포", "전시관", "파빌리온", "박람회장", "복합관",
            "world-fair", "dome", "civic-complex",
        ],
        "stamps": [
            # Monumental central expo rotunda (x=5..11, y=0..11)
            deck("gl_deck_conc", 5, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 5, 3, 6, 6, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 5, 6, 9, 6, ground_row=False),
            *wall_rows("gl_wall_civic_white", 5, 9, 11, 6, ground_row=True),
            # Left ocean-future expo wing (x=0..5, y=3..11)
            deck("gl_deck_steel", 0, 3, 5, 3),
            *wall_rows("gl_wall_glass_dubai", 0, 6, 9, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 9, 11, 5, ground_row=True),
            # Right green-botanical expo wing (x=11..16, y=3..11)
            deck("gl_deck_steel", 11, 3, 5, 3),
            *wall_rows("gl_wall_glass_dubai", 11, 6, 9, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 11, 9, 11, 5, ground_row=True),
            # Signature triple themed crowns: wave + geodesic dome + greenhouse vault
            p("m100_crown_stadium_dome_4x2", 6, 0),
            p("m100_crown_aquatic_wave_3x2", 1, 3),
            p("m100_crown_greenhouse_vault_3x2", 12, 3),
            # Pavilion facade rhythm
            *[p("gl_win_ribbon", x, 4) for x in (6, 7, 8, 9)],
            p("gl_win_factory_2x1", 1, 7),
            p("gl_win_factory_2x1", 13, 7),
            p("gl_awning_blue_2x1", 1, 9),
            p("gl_sign_civic_2x1", 7, 9),
            p("gl_awning_teal_2x1", 13, 9),
            # Triple monumental entrances
            p("gl_door_civic_2x1", 1, 10),
            p("gl_win_ribbon", 4, 10),
            p("gl_win_ribbon", 5, 10),
            p("m100_door_arena_gate_3x1", 6, 10),
            p("gl_win_ribbon", 9, 10),
            p("gl_win_ribbon", 11, 10),
            p("gl_door_civic_2x1", 13, 10),
        ],
    })

    # 11. Indoor Cycling Velodrome Arena (13x9)
    buildings.append({
        "id": "m100_indoor_velodrome_arena",
        "nameKo": "실내 사이클 벨로드롬 경기장",
        "nameEn": "Indoor Cycling Velodrome Arena",
        "category": "stadium",
        "style": "gl-velodrome",
        "interior": "velodrome",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 3, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "stadium", "velodrome", "arena",
            "벨로드롬", "사이클경기장", "실내경기장", "자전거경기장", "스타디움",
            "cycling-arena", "track-cycling", "sports-hall",
        ],
        "stamps": [
            # Main corrugated-steel & white aerodynamic track bowl (x=2..11, y=0..9)
            deck("gl_deck_steel", 2, 0, 9, 3),
            *wall_rows("gl_wall_industrial", 2, 3, 6, 9, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 6, 9, 9, ground_row=True),
            # Flanking team paddock & bike pit wings (x=0..2 and x=11..13, y=3..9)
            *sloped_roof("gl_roof_steel", 0, 3, 2, 2),
            *wall_rows("gl_wall_industrial", 0, 5, 9, 2, ground_row=True),
            *sloped_roof("gl_roof_steel", 11, 3, 2, 2),
            *wall_rows("gl_wall_industrial", 11, 5, 9, 2, ground_row=True),
            # Sculpted wave roof, floodlight masts & solar array
            p("m100_prop_floodlight_mast_1x2", 2, 0),
            p("gl_prop_solar_2x1", 3, 1),
            p("m100_crown_aquatic_wave_3x2", 5, 0),
            p("gl_prop_solar_2x1", 8, 1),
            p("m100_prop_floodlight_mast_1x2", 10, 0),
            # Upper clerestory track glazing & concourse
            p("gl_win_factory_2x1", 3, 4),
            p("gl_win_factory_2x1", 8, 4),
            p("gl_win_ribbon", 3, 6),
            p("gl_win_ribbon", 4, 6),
            p("gl_sign_civic_2x1", 5, 6),
            p("gl_win_ribbon", 8, 6),
            p("gl_win_ribbon", 9, 6),
            # Ground-row spectator gate + team equipment loading bay
            p("gl_win_factory_2x1", 2, 8),
            p("m100_door_arena_gate_3x1", 5, 8),
            p("gl_door_loading_2x1", 9, 8),
        ],
    })

    # 12. Ice Hockey & Figure Skating Palace Arena (13x10)
    buildings.append({
        "id": "m100_ice_hockey_skating_palace",
        "nameKo": "빙상 아이스하키·피겨 팰리스 아레나",
        "nameEn": "Ice Hockey & Figure Skating Palace Arena",
        "category": "stadium",
        "style": "gl-ice-arena",
        "interior": "ice_rink",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "stadium", "ice-arena", "ice-rink",
            "아이스링크", "빙상경기장", "아이스하키", "피겨스케이팅", "실내아레나",
            "skating-palace", "hockey-arena", "winter-sports",
        ],
        "stamps": [
            # Main chilled ice-palace arena (x=2..11, y=0..10)
            deck("gl_deck_steel", 2, 0, 9, 3),
            *wall_rows("gl_wall_civic_white", 2, 3, 6, 9, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 2, 6, 8, 9, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 8, 10, 9, ground_row=True),
            # Flanking skate-rental & warm-up lounge wings (x=0..2 and x=11..13, y=3..10)
            *sloped_roof("gl_roof_teal", 0, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 10, 2, ground_row=True),
            *sloped_roof("gl_roof_teal", 11, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 11, 5, 10, 2, ground_row=True),
            # Ice dome + refrigeration chiller cooling tower & HVAC
            p("gl_prop_hvac", 2, 1),
            p("m100_crown_stadium_dome_4x2", 4, 0),
            p("gl_prop_cooling_tower_2x2", 9, 0),
            # Facade glazing
            *[p("gl_win_ribbon", x, 4) for x in (3, 5, 6, 7, 9)],
            p("gl_win_casement_lit", 1, 6),
            p("gl_win_casement_lit", 11, 6),
            p("gl_awning_blue_2x1", 2, 8),
            p("gl_sign_civic_2x1", 5, 8),
            # Ground-row entrances
            p("gl_door_terminal_2x1", 2, 9),
            p("m100_door_arena_gate_3x1", 5, 9),
            p("gl_win_shop_2x1", 9, 9),
        ],
    })

    # 13. Harborfront Observation Needle & Skydeck Tower (8x14)
    buildings.append({
        "id": "m100_harbor_observation_needle",
        "nameKo": "하버프론트 전망 니들·스카이데크 타워",
        "nameEn": "Harborfront Observation Needle & Skydeck Tower",
        "category": "landmark",
        "style": "gl-observation-needle",
        "interior": "skydeck_tower",
        "width": 8,
        "height": 14,
        "doorEvents": [{"x": 3, "y": 13, "w": 2, "h": 1}],
        "tags": [
            "region:global", "landmark", "observation-tower", "skydeck", "harbor-tower",
            "전망대", "스카이데크", "전망타워", "하버타워", "랜드마크",
            "needle-tower", "waterfront", "spire",
        ],
        "stamps": [
            # Broad waterfront lobby podium (x=0..8, y=10..14)
            deck("gl_deck_conc", 0, 10, 8, 2),
            *wall_rows("gl_wall_civic_white", 0, 12, 14, 8, ground_row=True),
            # Mid-tier cantilevered-look viewing collar (x=1..7, y=6..14)
            deck("gl_deck_steel", 1, 6, 6, 2),
            *wall_rows("gl_wall_glass_dubai", 1, 8, 12, 6, ground_row=False),
            *wall_rows("gl_wall_civic_white", 1, 12, 14, 6, ground_row=True),
            # Slender upper skydeck glass needle (x=2..6, y=0..14)
            deck("gl_deck_steel", 2, 0, 4, 3),
            *wall_rows("gl_wall_glass_dubai", 2, 3, 12, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 12, 14, 4, ground_row=True),
            # Observation pod & spire + flanking relays on solid top deck
            p("m100_crown_telecom_spire_2x2", 3, 0),
            p("gl_prop_antenna", 2, 1),
            p("gl_prop_sat_dish", 5, 1),
            # Panoramic viewing ribbons & lobby glazing
            p("gl_win_ribbon", 3, 4),
            p("gl_win_ribbon", 4, 4),
            *[p("gl_win_ribbon", x, 9) for x in (2, 3, 4, 5)],
            p("gl_win_casement_lit", 0, 12),
            p("gl_sign_civic_2x1", 3, 12),
            p("gl_win_casement_lit", 7, 12),
            # Ground-row entrance
            p("gl_win_ribbon", 1, 13),
            p("gl_door_terminal_2x1", 3, 13),
            p("gl_win_ribbon", 6, 13),
        ],
    })

    # 14. Planetarium & Science Discovery Landmark (12x10)
    buildings.append({
        "id": "m100_planetarium_science_dome",
        "nameKo": "천문대 플래네타리움·과학관 랜드마크",
        "nameEn": "Planetarium & Science Discovery Landmark",
        "category": "landmark",
        "style": "gl-planetarium",
        "interior": "planetarium",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "planetarium", "science-museum", "observatory",
            "천문대", "플래네타리움", "과학관", "우주관", "돔과학관",
            "astronomy", "dome", "civic-landmark",
        ],
        "stamps": [
            # Left grand planetarium theater drum (x=0..7, y=0..10)
            deck("gl_deck_conc", 0, 0, 7, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 10, 7, ground_row=True),
            # Right stepped science & observatory wing (x=7..12, y=2..10)
            deck("gl_deck_steel", 7, 2, 5, 3),
            *wall_rows("gl_wall_glass_dubai", 7, 5, 8, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 7, 8, 10, 5, ground_row=True),
            # Main geodesic projection dome + secondary observatory dome & dish
            p("m100_crown_stadium_dome_4x2", 1, 0),
            p("gl_prop_sat_dish", 5, 1),
            p("gl_prop_dome_2x2", 8, 2),
            p("gl_prop_antenna", 10, 3),
            # Exhibition gallery windows
            *[p("gl_win_ribbon", x, 4) for x in (1, 2, 4, 5)],
            p("gl_win_factory_2x1", 1, 6),
            p("gl_win_factory_2x1", 4, 6),
            p("gl_win_factory_2x1", 8, 6),
            p("gl_sign_civic_2x1", 2, 8),
            p("gl_awning_blue_2x1", 8, 8),
            # Ground-row dual museum entrances
            p("gl_door_civic_2x1", 2, 9),
            p("gl_win_ribbon", 5, 9),
            p("gl_door_terminal_2x1", 8, 9),
            p("gl_win_ribbon", 10, 9),
        ],
    })

    # 15. Civic Indoor Natatorium & Diving Center (10x8)
    buildings.append({
        "id": "m100_regional_indoor_natatorium",
        "nameKo": "시민 실내 수영장·다이빙 스포츠센터",
        "nameEn": "Civic Indoor Natatorium & Diving Center",
        "category": "stadium",
        "style": "gl-civic-pool",
        "interior": "swimming_pool",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 3, "h": 1}],
        "tags": [
            "region:global", "landmark", "stadium", "swimming-pool", "natatorium",
            "실내수영장", "시민수영장", "다이빙풀", "스포츠센터", "수영장",
            "aquatic-center", "diving", "community-sports",
        ],
        "stamps": [
            # Unified modern natatorium hall (x=0..10, y=0..8)
            deck("gl_deck_conc", 0, 0, 10, 3),
            *wall_rows("gl_wall_glass_dubai", 0, 3, 5, 10, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 8, 10, ground_row=True),
            # Wave-ribbed pool roof + flanking solar water-heating arrays
            p("gl_prop_solar_2x1", 1, 1),
            p("m100_crown_aquatic_wave_3x2", 3, 0),
            p("gl_prop_solar_2x1", 7, 1),
            # Pool hall facade windows & teal awnings
            p("gl_win_factory_2x1", 1, 5),
            p("gl_sign_civic_2x1", 4, 5),
            p("gl_win_factory_2x1", 7, 5),
            p("gl_awning_teal_2x1", 1, 6),
            p("gl_awning_teal_2x1", 7, 6),
            # Ground-row grand arena entrance & viewing windows
            p("gl_win_shop_2x1", 1, 7),
            p("m100_door_arena_gate_3x1", 4, 7),
            p("gl_win_shop_2x1", 7, 7),
        ],
    })

    # 16. Urban Winter Garden Glasshouse Atrium (9x8)
    buildings.append({
        "id": "m100_urban_winter_garden_glasshouse",
        "nameKo": "도심 윈터가든 유리온실 아트리움",
        "nameEn": "Urban Winter Garden Glasshouse Atrium",
        "category": "landmark",
        "style": "gl-winter-garden",
        "interior": "winter_garden",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:global", "landmark", "greenhouse", "winter-garden", "botanical-garden",
            "윈터가든", "유리온실", "도심식물원", "아트리움", "온실카페",
            "conservatory", "glasshouse", "atrium",
        ],
        "stamps": [
            # Central arched glass conservatory (x=2..7, y=0..8)
            deck("gl_deck_steel", 2, 0, 5, 3),
            *wall_rows("gl_wall_glass_dubai", 2, 3, 6, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 2, 6, 8, 5, ground_row=True),
            # Flanking terracotta-roofed tea-room wings (x=0..2 and x=7..9, y=2..8)
            *sloped_roof("gl_roof_terra", 0, 2, 2, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 8, 2, ground_row=True),
            *sloped_roof("gl_roof_terra", 7, 2, 2, 2),
            *wall_rows("gl_wall_sandstone", 7, 4, 8, 2, ground_row=True),
            # Arched glass greenhouse vault
            p("m100_crown_greenhouse_vault_3x2", 3, 0),
            # Arched glass apertures & conservatory entrance
            p("gl_win_arched", 3, 4),
            p("gl_win_arched", 5, 4),
            p("gl_win_arched", 0, 5),
            p("gl_win_arched", 8, 5),
            p("gl_awning_teal_2x1", 3, 6),
            p("gl_win_casement_lit", 1, 7),
            p("gl_door_civic_2x1", 3, 7),
            p("gl_win_casement_lit", 7, 7),
        ],
    })

    # 17. Multipurpose Civic Indoor Coliseum & Concert Hall (15x11)
    buildings.append({
        "id": "m100_multipurpose_civic_coliseum",
        "nameKo": "다목적 시민 실내 콜로세움·공연장",
        "nameEn": "Multipurpose Civic Indoor Coliseum & Concert Hall",
        "category": "stadium",
        "style": "gl-civic-coliseum",
        "interior": "coliseum",
        "width": 15,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 3, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "stadium", "coliseum", "concert-hall",
            "콜로세움", "다목적경기장", "실내공연장", "시민체육관", "스타디움",
            "arena", "amphitheater", "civic-hall",
        ],
        "stamps": [
            # Monumental warm-sandstone & white coliseum drum (x=3..12, y=0..11)
            deck("gl_deck_sand", 3, 0, 9, 3),
            *wall_rows("gl_wall_sandstone", 3, 3, 7, 9, ground_row=False),
            *wall_rows("gl_wall_civic_white", 3, 7, 11, 9, ground_row=True),
            # Flanking terracotta colonnade foyer pavilions (x=0..3 and x=12..15, y=3..11)
            *sloped_roof("gl_roof_terra", 0, 3, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 5, 11, 3, ground_row=True),
            *sloped_roof("gl_roof_terra", 12, 3, 3, 2),
            *wall_rows("gl_wall_sandstone", 12, 5, 11, 3, ground_row=True),
            # Geodesic arena dome + twin stadium floodlight masts
            p("m100_prop_floodlight_mast_1x2", 3, 0),
            p("gl_prop_hvac", 4, 1),
            p("m100_crown_stadium_dome_4x2", 5, 0),
            p("gl_prop_hvac", 10, 1),
            p("m100_prop_floodlight_mast_1x2", 11, 0),
            # Classical arched coliseum galleries
            *[p("gl_win_arched", x, 4) for x in (4, 6, 8, 10)],
            p("gl_win_arched", 1, 6),
            p("gl_win_mashrabiya", 5, 6),
            p("gl_win_mashrabiya", 9, 6),
            p("gl_win_arched", 13, 6),
            p("gl_win_factory_2x1", 4, 8),
            p("gl_sign_civic_2x1", 6, 8),
            p("gl_win_factory_2x1", 9, 8),
            # Triple ceremonial portals
            p("gl_door_souq_2x1", 1, 10),
            p("gl_win_arched", 4, 10),
            p("m100_door_arena_gate_3x1", 6, 10),
            p("gl_win_arched", 10, 10),
            p("gl_door_souq_2x1", 12, 10),
        ],
    })

    # 18. National Indoor Gymnastics & Badminton Hall (11x8)
    buildings.append({
        "id": "m100_national_gymnastics_hall",
        "nameKo": "국립 실내 체조·배드민턴 종합체육관",
        "nameEn": "National Indoor Gymnastics & Badminton Hall",
        "category": "stadium",
        "style": "gl-gymnastics-hall",
        "interior": "gymnasium",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 3, "h": 1}],
        "tags": [
            "region:global", "landmark", "stadium", "gymnasium", "sports-hall",
            "체조경기장", "종합체육관", "배드민턴장", "실내체육관", "스타디움",
            "gymnastics", "indoor-arena", "athletic-center",
        ],
        "stamps": [
            # Central high-bay competition hall (x=3..8, y=0..8)
            deck("gl_deck_steel", 3, 0, 5, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 8, 5, ground_row=True),
            # Flanking sloped-steel warm-up hall wings (x=0..3 and x=8..11, y=2..8)
            *sloped_roof("gl_roof_steel", 0, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 8, 3, ground_row=True),
            *sloped_roof("gl_roof_steel", 8, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 8, 4, 8, 3, ground_row=True),
            # Wave roof crown flanked by twin stadium floodlights
            p("m100_prop_floodlight_mast_1x2", 3, 0),
            p("m100_crown_aquatic_wave_3x2", 4, 0),
            p("m100_prop_floodlight_mast_1x2", 7, 0),
            # Competition hall windows & arena gate
            *[p("gl_win_ribbon", x, 4) for x in (4, 5, 6)],
            p("gl_win_factory_2x1", 1, 5),
            p("gl_win_factory_2x1", 8, 5),
            p("gl_sign_civic_2x1", 4, 6),
            p("gl_win_shop_2x1", 1, 7),
            p("m100_door_arena_gate_3x1", 4, 7),
            p("gl_win_shop_2x1", 8, 7),
        ],
    })

    # 19. Urban Radio & Weather Broadcast Relay Tower (7x12)
    buildings.append({
        "id": "m100_radio_metro_relay_tower",
        "nameKo": "도심 라디오·기상 관측 중계타워",
        "nameEn": "Urban Radio & Weather Broadcast Relay Tower",
        "category": "landmark",
        "style": "gl-relay-tower",
        "interior": "broadcast_tower",
        "width": 7,
        "height": 12,
        "doorEvents": [{"x": 2, "y": 11, "w": 2, "h": 1}],
        "tags": [
            "region:global", "landmark", "broadcast-tower", "radio-tower", "weather-tower",
            "중계타워", "라디오타워", "기상관측탑", "전파탑", "통신타워",
            "telecom-tower", "observation-pod", "spire",
        ],
        "stamps": [
            # Stepped broadcast equipment podium (x=0..7, y=7..12)
            deck("gl_deck_steel", 0, 7, 7, 2),
            *wall_rows("gl_wall_panelka", 0, 9, 12, 7, ground_row=True),
            # Tall brutalist concrete & glass relay tower shaft (x=1..6, y=0..12)
            deck("gl_deck_conc", 1, 0, 5, 3),
            *wall_rows("gl_wall_panelka", 1, 3, 5, 5, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 1, 5, 7, 5, ground_row=False),
            *wall_rows("gl_wall_panelka", 1, 7, 12, 5, ground_row=True),
            # Broadcast spire pod, weather dish & radio mast
            p("gl_prop_antenna", 1, 1),
            p("m100_crown_telecom_spire_2x2", 2, 0),
            p("gl_prop_sat_dish", 4, 1),
            # Tower control glazing & base entrance
            *[p("gl_win_ribbon", x, 4) for x in (2, 3, 4)],
            p("gl_win_casement_lit", 2, 8),
            p("gl_win_casement_lit", 4, 8),
            p("gl_sign_civic_2x1", 2, 10),
            p("gl_win_casement", 0, 11),
            p("gl_door_civic_2x1", 2, 11),
            p("gl_win_casement", 6, 11),
        ],
    })

    # 20. International Landmark Stadium, Conservatory & Tower Complex (16x13)
    buildings.append({
        "id": "m100_international_landmark_complex",
        "nameKo": "글로벌 랜드마크 스타디움·온실·타워 복합관",
        "nameEn": "International Landmark Stadium, Conservatory & Tower Complex",
        "category": "landmark",
        "style": "gl-mega-landmark",
        "interior": "landmark_complex",
        "width": 16,
        "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 6, "y": 12, "w": 3, "h": 1},
            {"x": 13, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "landmark", "stadium", "landmark-complex", "civic-complex",
            "랜드마크복합관", "스타디움", "식물원온실", "전망타워", "복합문화공간",
            "dome-stadium", "conservatory", "broadcast-tower", "mega-complex",
        ],
        "stamps": [
            # Left soaring observation & broadcast tower (x=0..4, y=0..13)
            deck("gl_deck_steel", 0, 0, 4, 3),
            *wall_rows("gl_wall_glass_dubai", 0, 3, 10, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 10, 13, 4, ground_row=True),
            # Center grand domed stadium & congress hall (x=4..12, y=2..13)
            deck("gl_deck_conc", 4, 2, 8, 3),
            *wall_rows("gl_wall_civic_white", 4, 5, 8, 8, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 4, 8, 10, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 10, 13, 8, ground_row=True),
            # Right attached botanical glass conservatory wing (x=12..16, y=4..13)
            deck("gl_deck_steel", 12, 4, 4, 3),
            *wall_rows("gl_wall_glass_dubai", 12, 7, 10, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 12, 10, 13, 4, ground_row=True),
            # Signature landmark skyline: telecom spire + geodesic dome + floodlights + greenhouse vault
            p("gl_prop_sat_dish", 0, 1),
            p("m100_crown_telecom_spire_2x2", 1, 0),
            p("gl_prop_antenna", 3, 1),
            p("m100_prop_floodlight_mast_1x2", 4, 2),
            p("m100_crown_stadium_dome_4x2", 6, 2),
            p("m100_prop_floodlight_mast_1x2", 11, 2),
            p("m100_crown_greenhouse_vault_3x2", 12, 4),
            # Unified multi-venue architectural facade
            p("gl_win_ribbon", 1, 4),
            p("gl_win_ribbon", 2, 4),
            p("gl_win_ribbon", 1, 6),
            p("gl_win_ribbon", 2, 6),
            p("gl_win_factory_2x1", 5, 6),
            p("gl_win_factory_2x1", 9, 6),
            p("gl_win_arched", 13, 8),
            p("gl_win_arched", 14, 8),
            p("gl_awning_blue_2x1", 1, 11),
            p("gl_sign_civic_2x1", 7, 11),
            p("gl_awning_teal_2x1", 13, 11),
            # Triple ground-row entrances across tower, stadium & conservatory
            p("gl_door_terminal_2x1", 1, 12),
            p("gl_win_ribbon", 4, 12),
            p("gl_win_ribbon", 5, 12),
            p("m100_door_arena_gate_3x1", 6, 12),
            p("gl_win_ribbon", 9, 12),
            p("gl_win_ribbon", 10, 12),
            p("gl_door_civic_2x1", 13, 12),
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
