"""Pack `m065_kp_cultural_palaces` — North Korea Pyongyang Cultural Palaces, Green-Giwa Libraries, Theaters & Museums (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `kp` (`packCode="m065"`).
Generates 6 strictly architectural bespoke `m065_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m065_kp_cultural_palaces/parts/
and compiles 20 distinct Pyongyang & provincial cultural palaces, tiered green-giwa
libraries, grand theaters, domed circus/planetarium arenas, science centers,
symphony halls, galleries, and flagship palaces via `build_modern_pack`.

Architectural scope (strictly architectural — zero political portraits, zero real slogans):
- Tiered glazed jade-green cheonggiwa (`kp_roof_green`) monumental stone palaces
- Fluted cream-marble colonnade porticos & double-height arched gallery bays
- Modernist ribbed theatrical/circus/planetarium domes & geodesic science spheres
- Geometric traditional-modern Korean dancheong ceramic friezes & pastel concrete halls

Strict guarantees:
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

PACK_ID = "m065_kp_cultural_palaces"
PACK_CODE = "m065"
REGION = "kp"
TITLE = "북한 청기와 문화궁전·극장·박물관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def _check_single_8conn(im: Image.Image, pid: str) -> None:
    """Verify a bespoke prop is a single grounded 8-connected opaque mass."""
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
    assert comps == 1, f"{pid}: expected 1 connected component, found {comps}"


# ---------------------------------------------------------------------------
# 6 Strictly Architectural Bespoke Cultural Palace Parts (`m065_*`)
# ---------------------------------------------------------------------------

def make_m065_prop_giwa_pavilion_2x2() -> Image.Image:
    """Tiered jade-green cheonggiwa rooftop palace pavilion cupola (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    cr_mid, cr_hi, cr_top = rc("cream", 4), rc("cream", 5), rc("cream", 6)
    m_out, m_dk, m_lo, m_mid, m_hi, m_top = (
        rc("midori", 0), rc("midori", 1), rc("midori", 2), rc("midori", 4), rc("midori", 6), rc("midori", 7)
    )
    w_out, w_mid, w_hi, w_top = rc("white", 1), rc("white", 3), rc("white", 5), rc("white", 6)
    aka_mid, aka_hi = rc("aka", 3), rc("aka", 5)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Grounded stepped cream-granite plinth base (y=25..31, x=3..29)
    _fill(im, 3, 25, 29, 31, st_out)
    _fill(im, 4, 26, 28, 28, cr_top)
    _fill(im, 4, 28, 28, 30, cr_mid)
    for bx in (7, 12, 16, 20, 25):
        _fill(im, bx, 28, bx + 1, 30, st_mid)
    _fill(im, 3, 30, 29, 31, st_out)

    # Colonnaded gallery lantern drum (y=17..25, x=5..27)
    _fill(im, 5, 17, 27, 26, st_out)
    _fill(im, 6, 18, 26, 25, cr_hi)
    # Recessed dark-glass bays separated by cream columns
    for gx in (8, 13, 18, 22):
        _fill(im, gx, 19, gx + 3, 25, gl_dk)
        _fill(im, gx + 1, 20, gx + 2, 24, gl_mid)
        _set(im, gx + 1, 20, gl_hi)
    # Geometric dancheong eaves frieze band right below roof (y=17..19)
    _fill(im, 6, 17, 26, 19, m_dk)
    for bx in range(7, 25, 4):
        _fill(im, bx, 17, bx + 2, 18, aka_hi)
        _set(im, bx + 2, 17, yl_hi)
        _set(im, bx + 1, 18, aka_mid)

    # Sweeping hipped jade-green cheonggiwa pavilion roof (y=7..17)
    # Wide upturned eave brim (y=14..17, x=1..31)
    _fill(im, 2, 14, 30, 17, m_out)
    _set(im, 1, 14, m_out); _set(im, 1, 15, m_out)
    _set(im, 30, 14, m_out); _set(im, 30, 15, m_out)
    _fill(im, 3, 14, 29, 16, m_mid)
    _fill(im, 2, 14, 4, 15, m_top)
    _fill(im, 28, 14, 30, 15, m_hi)
    # Eave medallions (makae)
    for ex in range(4, 28, 4):
        _set(im, ex, 15, w_top)
        _set(im, ex + 1, 15, m_top)
        _set(im, ex, 16, m_dk)

    # Sloped jade tile courses stepping inward from y=14 up to y=8
    for dy, (x0, x1) in enumerate([(4, 28), (5, 27), (6, 26), (7, 25), (8, 24), (9, 23)]):
        ry = 13 - dy
        _fill(im, x0 - 1, ry, x1 + 1, ry + 1, m_out)
        for rx in range(x0, x1):
            if rx == x0 or rx == x0 + 1:
                col = m_hi
            elif rx == x1 - 1:
                col = m_dk
            elif (rx - x0) % 4 == 0:
                col = m_top if dy % 2 == 0 else m_hi
            elif (rx - x0) % 4 == 2:
                col = m_lo
            else:
                col = m_mid
            _set(im, rx, ry, col)

    # Crisp whitewashed yongmaru ridge beam + upturned ridge ends (y=5..8)
    _fill(im, 8, 5, 24, 8, w_out)
    _fill(im, 9, 6, 23, 7, w_top)
    _fill(im, 9, 7, 23, 8, w_hi)
    _set(im, 7, 5, w_out); _set(im, 8, 5, w_top)
    _set(im, 24, 5, w_out); _set(im, 23, 5, w_mid)

    # Gilded geometric lotus-bud roof finial (y=2..6, x=14..18)
    _fill(im, 14, 4, 18, 6, st_out)
    _fill(im, 15, 4, 17, 6, yl_mid)
    _fill(im, 15, 2, 17, 4, yl_hi)
    _set(im, 16, 2, yl_mid)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, yl_mid)
    return im


def make_m065_prop_circus_dome_3x2() -> Image.Image:
    """Monumental modernist ribbed circus/theater/planetarium dome (48x32, prop_addon)."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    cw_lo, cw_mid, cw_hi, cw_top = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5)
    wh_hi, wh_top = rc("white", 5), rc("white", 6)
    tl_out, tl_lo, tl_mid, tl_hi, tl_top = (
        rc("teal", 1), rc("teal", 2), rc("teal", 3), rc("teal", 4), rc("teal", 5)
    )
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)

    # Grounded circular-stepped granite & teal drum base (y=22..31, x=2..46)
    _fill(im, 2, 22, 46, 31, st_out)
    _fill(im, 3, 23, 45, 24, wh_top)
    _fill(im, 3, 24, 45, 30, cw_hi)
    # Recessed clerestory glass strip with rhythm buttresses
    for gx in range(5, 42, 6):
        _fill(im, gx, 25, gx + 4, 29, gl_dk)
        _fill(im, gx + 1, 25, gx + 3, 28, gl_mid)
        _set(im, gx + 1, 26, gl_hi)
    _fill(im, 3, 29, 45, 30, st_mid)
    _fill(im, 2, 30, 46, 31, st_out)

    # Sweeping ribbed concrete-and-teal dome shell (elliptical profile, y=7..23, cx=24)
    cx = 23.5
    for y in range(7, 23):
        t = (y - 7) / 15.0  # 0 at apex -> 1 at rim
        half_w = int(round(7 + 14.5 * (t ** 0.55)))
        x0 = max(3, int(round(cx - half_w)))
        x1 = min(45, int(round(cx + half_w + 1)))
        _set(im, x0 - 1, y, st_out)
        _set(im, x1, y, st_out)
        for x in range(x0, x1):
            rel = (x - cx) / max(1.0, half_w)  # -1..1
            # 6 radial architectural ribs across the dome curvature
            rib_pos = abs(((rel + 1.0) * 3.0) % 1.0 - 0.5)
            is_rib = rib_pos < 0.14
            if y == 22:
                col = tl_out
            elif y == 21:
                col = tl_hi if rel < 0.25 else tl_mid
            elif is_rib:
                if rel < -0.2:
                    col = wh_top
                elif rel < 0.35:
                    col = cw_top
                else:
                    col = cw_mid
            else:
                if rel < -0.35:
                    col = cw_top
                elif rel < 0.05:
                    col = tl_top if y % 3 != 0 else cw_hi
                elif rel < 0.5:
                    col = tl_hi if y % 3 != 0 else tl_mid
                else:
                    col = tl_lo if rel > 0.78 else tl_mid
            _set(im, x, y, col)

    # Upper glazed lantern oculus ring (y=3..8, x=17..31)
    _fill(im, 17, 4, 31, 8, st_out)
    _fill(im, 18, 5, 30, 7, tl_hi)
    for gx in range(19, 29, 3):
        _fill(im, gx, 5, gx + 2, 7, gl_hi if gx < 24 else gl_mid)
    _fill(im, 19, 3, 29, 5, st_out)
    _fill(im, 20, 4, 28, 5, wh_top)

    # Geometric gilded apex cap (y=1..4, x=22..26)
    _fill(im, 22, 2, 26, 4, st_out)
    _fill(im, 23, 2, 25, 4, yl_hi)
    _set(im, 23, 1, yl_hi)
    _set(im, 24, 1, yl_mid)
    return im


def make_m065_door_palace_portico_3x1() -> Image.Image:
    """Monumental 3-tile wide fluted cream-marble colonnade palace portico (48x16, door_cavity)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    cr_mid, cr_hi, cr_top = rc("cream", 4), rc("cream", 5), rc("cream", 6)
    wh_mid, wh_top = rc("white", 4), rc("white", 6)
    m_out, m_mid, m_hi = rc("midori", 1), rc("midori", 4), rc("midori", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 2)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Grand jade-green & cream classical entablature lintel (y=0..4, x=1..47)
    _fill(im, 1, 0, 47, 4, st_out)
    _fill(im, 2, 1, 46, 2, cr_top)
    _fill(im, 2, 2, 46, 3, m_mid)
    for fx in range(4, 44, 4):
        _fill(im, fx, 2, fx + 2, 3, yl_hi)
        _set(im, fx + 2, 2, m_hi)
    _fill(im, 2, 3, 46, 4, cr_mid)

    # Recessed monumental triple-bay bronze-and-glass doorway backing (x=6..42, y=4..14)
    _fill(im, 6, 4, 42, 14, dw_out)
    _fill(im, 7, 4, 41, 14, dw_mid)
    # Left & right flanking gallery doors (x=7..12, x=36..41)
    for dx0 in (7, 36):
        _fill(im, dx0, 5, dx0 + 5, 13, gl_dk)
        _fill(im, dx0 + 1, 6, dx0 + 4, 12, gl_mid)
        _fill(im, dx0 + 1, 6, dx0 + 3, 9, gl_hi)
        _fill(im, dx0 + 1, 9, dx0 + 4, 10, yl_mid)
    # Central wide double ceremonial bronze-glass doors (x=17..31)
    for dx0 in (17, 25):
        _fill(im, dx0, 5, dx0 + 6, 13, gl_dk)
        _fill(im, dx0 + 1, 6, dx0 + 5, 12, gl_mid)
        _fill(im, dx0 + 1, 6, dx0 + 3, 9, gl_hi)
        _fill(im, dx0 + 1, 9, dx0 + 5, 10, yl_hi)
    # Center vertical door mullion + brass handles
    _fill(im, 23, 4, 25, 14, dw_out)
    _set(im, 23, 9, yl_hi)
    _set(im, 24, 9, yl_hi)

    # Four fluted white-marble colonnade pillars (x=2..6, 13..17, 31..35, 42..46)
    for cx in (2, 13, 31, 42):
        _fill(im, cx, 4, cx + 4, 14, st_out)
        _fill(im, cx + 1, 4, cx + 3, 14, wh_mid)
        _fill(im, cx + 1, 4, cx + 2, 14, wh_top)
        # Capital & base molding
        _fill(im, cx, 4, cx + 4, 5, cr_top)
        _set(im, cx + 1, 4, yl_hi); _set(im, cx + 2, 4, yl_hi)
        _fill(im, cx, 13, cx + 4, 14, st_hi)

    # Flush stepped granite ceremonial threshold at y=14..16
    _fill(im, 1, 14, 47, 15, st_hi)
    _fill(im, 2, 14, 46, 15, cr_hi)
    _fill(im, 1, 15, 47, 16, st_out)
    _fill(im, 15, 14, 33, 15, st_lo)
    _fill(im, 17, 15, 31, 16, m_out)
    return im


def make_m065_prop_dancheong_frieze_2x1() -> Image.Image:
    """Strictly geometric traditional-modern Korean dancheong eaves frieze (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    cr_top = rc("cream", 6)
    m_dk, m_mid, m_hi = rc("midori", 1), rc("midori", 4), rc("midori", 6)
    aka_lo, aka_mid, aka_hi = rc("aka", 2), rc("aka", 4), rc("aka", 5)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)
    wh_top = rc("white", 6)

    # Carved cream-stone cornice frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 4, cr_top)
    _fill(im, 2, 12, 30, 13, st_hi)
    _fill(im, 2, 14, 30, 15, st_out)

    # Inner recessed jade-green dancheong decorative band (x=2..30, y=4..12)
    _fill(im, 2, 4, 30, 12, m_dk)
    _fill(im, 2, 4, 30, 5, m_hi)
    _fill(im, 2, 11, 30, 12, m_mid)

    # Four purely geometric traditional lotus-diamond fretwork medallions (zero text)
    for bx in (4, 11, 18, 25):
        _fill(im, bx, 6, bx + 5, 10, aka_lo)
        _fill(im, bx + 1, 5, bx + 4, 11, aka_mid)
        _fill(im, bx + 1, 6, bx + 4, 10, aka_hi)
        _fill(im, bx + 2, 7, bx + 3, 9, yl_hi)
        _set(im, bx + 2, 6, wh_top)
        _set(im, bx + 2, 9, yl_mid)
        # Bracket scroll corners
        _set(im, bx, 5, m_hi)
        _set(im, bx + 4, 5, m_hi)
        _set(im, bx, 10, yl_mid)
        _set(im, bx + 4, 10, yl_mid)
    return im


def make_m065_win_colonnade_tall_1x2() -> Image.Image:
    """Double-height fluted marble pilaster & tall arched gallery window (16x32, window)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    cr_mid, cr_hi, cr_top = rc("cream", 4), rc("cream", 5), rc("cream", 6)
    wh_top = rc("white", 6)
    gl_out, gl_dk, gl_mid, gl_hi, gl_top = (
        rc("glass", 0), rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    )
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    tl_mid = rc("teal", 3)

    # Outer carved cream-stone frame & fluted flanking pilasters (x=1..15, y=1..31)
    _fill(im, 1, 1, 15, 31, st_out)
    _fill(im, 2, 2, 14, 30, cr_hi)
    # Left & right fluted pilasters
    _fill(im, 2, 2, 4, 29, wh_top)
    _fill(im, 3, 4, 4, 28, cr_mid)
    _fill(im, 12, 2, 14, 29, cr_mid)
    _fill(im, 13, 4, 14, 28, st_mid)
    # Crown architrave & keystone
    _fill(im, 2, 2, 14, 4, cr_top)
    _fill(im, 6, 2, 10, 4, wh_top)
    _fill(im, 7, 3, 9, 5, yl_mid)

    # Tall arched glass recess (x=4..12, y=5..28)
    _fill(im, 4, 5, 12, 29, gl_out)
    _fill(im, 5, 5, 11, 28, gl_dk)
    # Arch top corners chamfered with stone
    _set(im, 4, 5, cr_hi); _set(im, 11, 5, cr_mid)
    _set(im, 4, 6, st_mid); _set(im, 11, 6, st_lo)

    # Upper cool sky reflection panes (y=6..18)
    _fill(im, 5, 6, 11, 12, gl_mid)
    _fill(im, 5, 6, 8, 10, gl_hi)
    _set(im, 6, 7, gl_top)
    _fill(im, 5, 13, 11, 19, gl_mid)
    _fill(im, 6, 14, 9, 17, gl_hi)

    # Lower warm illuminated gallery interior panes (y=20..28)
    _fill(im, 5, 20, 11, 28, yl_lo)
    _fill(im, 6, 21, 10, 27, yl_mid)
    _fill(im, 6, 21, 9, 24, yl_hi)
    _set(im, 7, 22, cr_top)

    # Crisp horizontal bronze/steel transom mullions + central vertical mullion
    _fill(im, 7, 5, 9, 29, gl_out)
    _fill(im, 8, 5, 9, 28, tl_mid)
    for my in (12, 19, 25):
        _fill(im, 4, my, 12, my + 1, st_out)
        _fill(im, 5, my, 11, my + 1, cr_mid)

    # Bottom projecting marble sill plinth (y=29..31)
    _fill(im, 1, 29, 15, 30, wh_top)
    _fill(im, 1, 30, 15, 31, st_out)
    return im


def make_m065_prop_science_globe_2x2() -> Image.Image:
    """Modernist glass-and-steel astronomical/science sphere crown (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi, st_top = (
        rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("steel", 6)
    )
    cw_mid, cw_top = rc("coolwhite", 3), rc("coolwhite", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 2), rc("teal", 4), rc("teal", 5)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)

    # Grounded stepped modernist concrete & teal pedestal base (y=24..31, x=4..28)
    _fill(im, 4, 24, 28, 31, st_out)
    _fill(im, 5, 25, 27, 27, cw_top)
    _fill(im, 5, 27, 27, 28, tl_hi)
    _fill(im, 5, 28, 27, 30, cw_mid)
    _fill(im, 4, 30, 28, 31, st_out)
    # Brushed steel Y-cradle struts anchoring sphere to plinth (y=20..25)
    _fill(im, 11, 21, 21, 25, st_out)
    _fill(im, 12, 22, 20, 25, st_mid)
    _fill(im, 14, 22, 18, 25, st_top)

    # Faceted geodesic glass-and-steel globe (center=(15.5, 13.5), radius=8.5)
    cx, cy, r = 15.5, 13.5, 8.6
    for y in range(4, 23):
        for x in range(6, 26):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 <= r * r:
                if d2 >= (r - 1.1) ** 2:
                    col = st_out
                else:
                    # Geodesic latitude & longitude rib lines
                    lat_rib = abs(dy) < 0.7 or abs(abs(dy) - 4.2) < 0.65
                    lon_rib = abs(dx) < 0.7 or abs(abs(dx) - 4.2) < 0.65
                    if lat_rib or lon_rib:
                        col = st_top if dx < 1.5 and dy < 1.5 else st_mid
                    else:
                        # 3/4 sphere shading (bright top-left specular -> deep bottom-right)
                        lit = -dx * 0.65 - dy * 0.75
                        if lit > 4.5:
                            col = gl_top
                        elif lit > 1.5:
                            col = gl_hi
                        elif lit > -2.5:
                            col = gl_mid if (x + y) % 3 != 0 else tl_hi
                        else:
                            col = gl_dk if lit < -5.0 else tl_lo
                _set(im, x, y, col)

    # Inclined gilded-steel orbital architectural ring sweeping diagonally across sphere
    for x in range(4, 28):
        ry = int(round(cy + (x - cx) * 0.42))
        if 5 <= ry <= 22:
            if x <= 6 or x >= 25:
                _fill(im, x, ry - 1, x + 1, ry + 2, st_out)
                _set(im, x, ry, yl_hi if x < 16 else yl_mid)
            else:
                # Front half of ring passes across sphere
                _set(im, x, ry - 1, st_lo)
                _set(im, x, ry, yl_hi if x < 18 else yl_mid)
                _set(im, x, ry + 1, st_out)

    # Grounded apex telemetry finial (y=1..5, x=14..18)
    _fill(im, 14, 3, 18, 5, st_out)
    _fill(im, 15, 2, 17, 5, st_top)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, yl_mid)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m065_prop_giwa_pavilion_2x2", make_m065_prop_giwa_pavilion_2x2(), True),
        ("m065_prop_circus_dome_3x2", make_m065_prop_circus_dome_3x2(), True),
        ("m065_door_palace_portico_3x1", make_m065_door_palace_portico_3x1(), False),
        ("m065_prop_dancheong_frieze_2x1", make_m065_prop_dancheong_frieze_2x1(), True),
        ("m065_win_colonnade_tall_1x2", make_m065_win_colonnade_tall_1x2(), False),
        ("m065_prop_science_globe_2x2", make_m065_prop_science_globe_2x2(), True),
    ]
    ids: list[str] = []
    for pid, im, check_conn in specs:
        if check_conn:
            _check_single_8conn(im, pid)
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
# 20 Distinct Pyongyang Cultural Palaces, Green-Giwa Libraries, Theaters & Museums
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Grand People's Study House Inspired Tiered Green-Giwa Stone Palace (16x11)
    st: list[dict[str, Any]] = []
    # Tier 1 wide flanking library wings
    add_sloped_roof(st, "kp_roof_green", 0, 4, 16, 2)
    add_walls(st, "kp_wall_cream", 0, 6, 16, 5, ground_y=10)
    # Tier 2 elevated main study hall
    add_sloped_roof(st, "kp_roof_green", 2, 2, 12, 2)
    add_walls(st, "kp_wall_cream", 2, 4, 12, 7, ground_y=10)
    # Tier 3 central grand reading pavilion
    add_sloped_roof(st, "kp_roof_green", 5, 0, 6, 3)
    add_walls(st, "gl_wall_civic_white", 5, 3, 6, 8, ground_y=10)
    # Grounded rooftop jade-green pavilion cupola crowning the top roof
    put(st, "m065_prop_giwa_pavilion_2x2", 7, 0)
    # Architectural dancheong frieze & colonnaded study-hall windows
    put_row(st, "kp_win_monument_arch", [6, 7, 8, 9], 3)
    put(st, "m065_prop_dancheong_frieze_2x1", 7, 4)
    put_row(st, "kp_win_monument_arch", [3, 4, 11, 12], 5)
    put_row(st, "m065_win_colonnade_tall_1x2", [6, 9], 5)
    put_row(st, "kp_win_casement_lit", [7, 8], 5)
    put_row(st, "kp_win_monument_arch", [7, 8], 6)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 3, 12, 14], 7)
    put_row(st, "kp_win_monument_arch", [4, 6, 9, 11], 7)
    put_row(st, "kp_win_casement_lit", [4, 11], 8)
    put(st, "m065_prop_dancheong_frieze_2x1", 7, 8)
    put(st, "kp_prop_mosaic_2x1", 1, 9)
    put(st, "kp_prop_mosaic_2x1", 13, 9)
    put(st, "kp_door_colonnade_2x1", 1, 10)
    put(st, "kp_win_monument_arch", 4, 10)
    put(st, "kp_door_colonnade_2x1", 6, 10)
    put(st, "kp_door_colonnade_2x1", 8, 10)
    put(st, "kp_win_monument_arch", 11, 10)
    put(st, "kp_door_colonnade_2x1", 13, 10)
    buildings.append({
        "id": "m065_kp_grand_study_house",
        "nameKo": "청기와 대도서관·학습궁전",
        "nameEn": "Grand Tiered Green-Giwa Study Palace",
        "category": "civic",
        "style": "kp_cheonggiwa_palace",
        "interior": "library",
        "width": 16, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 8, "y": 10, "w": 2, "h": 1},
            {"x": 13, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["인민대학습당", "대도서관", "청기와궁전", "학습전당", "grand-study-house", "library-palace", "cheonggiwa"],
        "stamps": st,
    })

    # 2. Grand National Drama Theater (14x10)
    st = []
    add_deck(st, "kp_deck_cream", 0, 3, 14, 2)
    add_walls(st, "kp_wall_cream", 0, 5, 14, 5, ground_y=9)
    add_sloped_roof(st, "kp_roof_green", 3, 0, 8, 3)
    add_walls(st, "kp_wall_cream", 3, 3, 8, 7, ground_y=9)
    # Grounded wing roof skylights
    put(st, "gl_prop_skylight_2x1", 1, 3)
    put(st, "gl_prop_skylight_2x1", 11, 3)
    # Dancheong cornice frieze & double-height foyer colonnade
    put(st, "m065_prop_dancheong_frieze_2x1", 6, 3)
    put_row(st, "kp_win_monument_arch", [4, 5, 8, 9], 4)
    put(st, "kp_prop_mosaic_2x1", 6, 4)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 4, 6, 7, 9, 12], 5)
    put_row(st, "kp_win_casement_lit", [2, 11], 6)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 9, 11, 12], 7)
    put(st, "kp_prop_mosaic_2x1", 6, 7)
    put(st, "kp_awning_red_2x1", 1, 8)
    put(st, "m065_prop_dancheong_frieze_2x1", 6, 8)
    put(st, "kp_awning_red_2x1", 11, 8)
    put(st, "kp_door_colonnade_2x1", 1, 9)
    put(st, "kp_win_monument_arch", 4, 9)
    put(st, "kp_door_colonnade_2x1", 5, 9)
    put(st, "kp_door_colonnade_2x1", 7, 9)
    put(st, "kp_win_monument_arch", 9, 9)
    put(st, "kp_door_colonnade_2x1", 11, 9)
    buildings.append({
        "id": "m065_kp_national_drama_theater",
        "nameKo": "국립 대극장",
        "nameEn": "Grand National Drama Theater",
        "category": "culture",
        "style": "kp_neoclassical_theater",
        "interior": "theater",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["대극장", "국립극장", "연극극장", "예술극장", "drama-theater", "national-theater", "performing-arts"],
        "stamps": st,
    })

    # 3. Circus & Acrobatics Domed Arena (13x10)
    st = []
    add_deck(st, "kp_deck_teal", 0, 4, 13, 2)
    add_walls(st, "kp_wall_mint", 0, 6, 13, 4, ground_y=9)
    add_deck(st, "kp_deck_cream", 2, 1, 9, 3)
    add_walls(st, "gl_wall_civic_white", 2, 4, 9, 6, ground_y=9)
    # Monumental modernist ribbed circus dome grounded on upper cream deck
    put(st, "m065_prop_circus_dome_3x2", 5, 1)
    put(st, "gl_prop_skylight_2x1", 3, 2)
    put(st, "gl_prop_skylight_2x1", 8, 2)
    # Sweeping modern arena clerestory & colorful mosaic trim
    put_row(st, "kp_win_ribbon", range(3, 10), 4)
    put_row(st, "kp_win_ribbon", range(3, 10), 5)
    put_row(st, "kp_win_casement_lit", [1, 11], 6)
    put(st, "kp_prop_mosaic_2x1", 3, 6)
    put(st, "kp_prop_mosaic_2x1", 8, 6)
    put_row(st, "kp_win_monument_arch", [5, 6, 7], 6)
    put_row(st, "kp_win_ribbon", [1, 3, 4, 8, 9, 11], 7)
    put(st, "kp_awning_teal_2x1", 1, 8)
    put(st, "kp_awning_red_2x1", 5, 8)
    put(st, "kp_awning_teal_2x1", 10, 8)
    put(st, "gl_door_terminal_2x1", 1, 9)
    put(st, "m065_door_palace_portico_3x1", 5, 9)
    put(st, "gl_door_terminal_2x1", 10, 9)
    buildings.append({
        "id": "m065_kp_circus_domed_arena",
        "nameKo": "교예·서커스 돔 극장",
        "nameEn": "Circus & Acrobatics Domed Arena",
        "category": "culture",
        "style": "kp_modernist_dome",
        "interior": "arena",
        "width": 13, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 3, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["교예극장", "서커스", "돔극장", "공연장", "circus-theater", "acrobatics-arena", "domed-hall"],
        "stamps": st,
    })

    # 4. Modern Glass-and-Concrete Science Center (14x11)
    st = []
    add_deck(st, "gl_deck_steel", 0, 4, 14, 2)
    add_walls(st, "kp_wall_panel", 0, 6, 14, 5, ground_y=10)
    add_deck(st, "kp_deck_teal", 3, 0, 8, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 8, 8, ground_y=10)
    # Grounded astronomical/science sphere crown + solar arrays & skylights
    put(st, "m065_prop_science_globe_2x2", 6, 0)
    put(st, "kp_prop_solar_2x1", 4, 1)
    put(st, "kp_prop_solar_2x1", 8, 1)
    put(st, "gl_prop_skylight_2x1", 1, 4)
    put(st, "gl_prop_skylight_2x1", 11, 4)
    # Sleek curtain-glass ribbon bays
    for ry in (3, 4, 5):
        put_row(st, "gl_win_ribbon", range(4, 10), ry)
    put_row(st, "kp_win_ribbon", [1, 2, 11, 12], 6)
    put_row(st, "gl_win_ribbon", range(4, 10), 6)
    put_row(st, "kp_win_ribbon", [1, 2, 11, 12], 7)
    put_row(st, "gl_win_ribbon", [4, 5, 8, 9], 7)
    put(st, "kp_prop_mosaic_2x1", 6, 7)
    put_row(st, "kp_win_casement_lit", [1, 2, 11, 12], 8)
    put(st, "kp_win_shop_2x1", 4, 8)
    put(st, "kp_win_shop_2x1", 8, 8)
    put(st, "kp_awning_teal_2x1", 1, 9)
    put(st, "gl_awning_blue_2x1", 5, 9)
    put(st, "gl_awning_blue_2x1", 7, 9)
    put(st, "kp_awning_teal_2x1", 11, 9)
    put(st, "gl_door_terminal_2x1", 1, 10)
    put(st, "gl_door_terminal_2x1", 5, 10)
    put(st, "gl_door_terminal_2x1", 7, 10)
    put(st, "gl_door_terminal_2x1", 11, 10)
    buildings.append({
        "id": "m065_kp_science_center",
        "nameKo": "과학기술전당",
        "nameEn": "Modern Glass-and-Concrete Science Center",
        "category": "civic",
        "style": "kp_modern_science",
        "interior": "museum",
        "width": 14, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["과학기술전당", "과학관", "유리전당", "기술전시관", "science-center", "tech-complex", "modernist"],
        "stamps": st,
    })

    # 5. Fine Arts & Ceramics Museum (12x9)
    st = []
    add_deck(st, "kp_deck_cream", 0, 2, 12, 2)
    add_walls(st, "kp_wall_cream", 0, 4, 12, 5, ground_y=8)
    add_deck(st, "kp_deck_teal", 3, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 3, 2, 6, 7, ground_y=8)
    # Stepped spire finial + gallery skylights grounded on parapet decks
    put(st, "kp_prop_spire_2x2", 5, 0)
    put(st, "gl_prop_skylight_2x1", 1, 2)
    put(st, "gl_prop_skylight_2x1", 9, 2)
    # Neoclassical colonnade art gallery bays
    put(st, "kp_prop_mosaic_2x1", 5, 2)
    put_row(st, "kp_win_monument_arch", [4, 5, 6, 7], 3)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 2, 4, 7, 9, 10], 4)
    put(st, "m065_prop_dancheong_frieze_2x1", 5, 4)
    put_row(st, "kp_win_casement_lit", [5, 6], 5)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 7, 9, 10], 6)
    put(st, "kp_prop_mosaic_2x1", 5, 7)
    put(st, "kp_win_monument_arch", 1, 8)
    put(st, "kp_win_monument_arch", 2, 8)
    put(st, "kp_win_monument_arch", 4, 8)
    put(st, "kp_door_colonnade_2x1", 5, 8)
    put(st, "kp_win_monument_arch", 7, 8)
    put(st, "kp_win_monument_arch", 9, 8)
    put(st, "kp_win_monument_arch", 10, 8)
    buildings.append({
        "id": "m065_kp_fine_arts_museum",
        "nameKo": "미술·도자기 박물관",
        "nameEn": "Fine Arts & Ceramics Museum",
        "category": "culture",
        "style": "kp_neoclassical_museum",
        "interior": "museum",
        "width": 12, "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["미술박물관", "미술관", "도자기박물관", "박물관", "fine-arts-museum", "ceramics-gallery", "art-museum"],
        "stamps": st,
    })

    # 6. Symphony & Orchestral Hall (13x11)
    st = []
    add_deck(st, "kp_deck_cream", 0, 4, 13, 2)
    add_walls(st, "kp_wall_coral", 0, 6, 13, 5, ground_y=10)
    add_deck(st, "kp_deck_teal", 2, 0, 9, 3)
    add_walls(st, "gl_wall_civic_white", 2, 3, 9, 8, ground_y=10)
    # Ribbed acoustic dome crowning central auditorium + wing skylights
    put(st, "m065_prop_circus_dome_3x2", 5, 0)
    put(st, "kp_prop_hvac", 3, 1)
    put(st, "kp_prop_hvac", 9, 1)
    # Tall colonnaded music hall facade
    put_row(st, "kp_win_monument_arch", [3, 4, 5, 6, 7, 8, 9], 3)
    put(st, "kp_prop_mosaic_2x1", 3, 4)
    put(st, "kp_prop_mosaic_2x1", 8, 4)
    put_row(st, "m065_win_colonnade_tall_1x2", [3, 5, 7, 9], 5)
    put_row(st, "kp_win_casement_lit", [4, 6, 8], 5)
    put_row(st, "kp_win_balc_sym", [1, 11], 6)
    put_row(st, "kp_win_monument_arch", [1, 4, 6, 8, 11], 7)
    put_row(st, "kp_win_monument_arch", [3, 4, 8, 9], 8)
    put(st, "kp_prop_mosaic_2x1", 5, 8)
    put(st, "kp_awning_teal_2x1", 1, 9)
    put(st, "kp_awning_teal_2x1", 10, 9)
    put(st, "kp_door_colonnade_2x1", 1, 10)
    put(st, "m065_door_palace_portico_3x1", 5, 10)
    put(st, "kp_door_colonnade_2x1", 10, 10)
    buildings.append({
        "id": "m065_kp_symphony_hall",
        "nameKo": "교향악·관현악당",
        "nameEn": "Symphony & Orchestral Hall",
        "category": "culture",
        "style": "kp_pastel_concert",
        "interior": "theater",
        "width": 13, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 3, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["교향악당", "관현악당", "음악홀", "콘서트홀", "symphony-hall", "orchestral-hall", "concert-venue"],
        "stamps": st,
    })

    # 7. Children's Arts & Music Palace (15x10)
    st = []
    add_deck(st, "kp_deck_teal", 0, 3, 15, 2)
    add_walls(st, "kp_wall_mint", 0, 5, 15, 5, ground_y=9)
    add_deck(st, "kp_deck_cream", 4, 0, 7, 3)
    add_walls(st, "kp_wall_coral", 4, 3, 7, 7, ground_y=9)
    # Stepped Pyongyang palace spire + wing skylights
    put(st, "kp_prop_spire_2x2", 6, 0)
    put(st, "gl_prop_skylight_2x1", 1, 3)
    put(st, "gl_prop_skylight_2x1", 12, 3)
    # Symmetrical balconies, brightly lit classrooms, mosaic friezes
    put_row(st, "kp_win_balc_sym", [5, 6, 7, 8, 9], 3)
    put(st, "kp_prop_mosaic_2x1", 5, 4)
    put(st, "kp_prop_mosaic_2x1", 8, 4)
    put_row(st, "kp_win_balc_sym", [1, 2, 3, 11, 12, 13], 5)
    put_row(st, "kp_win_casement_lit", [5, 6, 7, 8, 9], 5)
    put_row(st, "kp_win_casement_lit", [1, 2, 3, 11, 12, 13], 6)
    put_row(st, "kp_win_monument_arch", [5, 7, 9], 6)
    put_row(st, "kp_win_ribbon", [1, 2, 3, 5, 9, 11, 12, 13], 7)
    put(st, "kp_prop_mosaic_2x1", 6, 7)
    put(st, "kp_awning_teal_2x1", 1, 8)
    put(st, "kp_awning_red_2x1", 6, 8)
    put(st, "kp_awning_teal_2x1", 12, 8)
    put(st, "kp_door_apt_2x1", 1, 9)
    put(st, "m065_door_palace_portico_3x1", 6, 9)
    put(st, "kp_door_apt_2x1", 12, 9)
    buildings.append({
        "id": "m065_kp_childrens_arts_palace",
        "nameKo": "학생소년 예술·음악궁전",
        "nameEn": "Children's Arts & Music Palace",
        "category": "education",
        "style": "kp_pastel_palace",
        "interior": "hall",
        "width": 15, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 3, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["학생소년궁전", "예술궁전", "음악궁전", "청소년문화관", "childrens-palace", "arts-palace", "youth-center"],
        "stamps": st,
    })

    # 8. Cinema & Film House (12x9)
    st = []
    add_deck(st, "kp_deck_conc", 0, 3, 12, 2)
    add_walls(st, "kp_wall_panel", 0, 5, 12, 4, ground_y=8)
    add_deck(st, "kp_deck_teal", 2, 0, 8, 3)
    add_walls(st, "kp_wall_mint", 2, 3, 8, 6, ground_y=8)
    # Mechanical penthouse + rooftop HVAC on solid deck
    put(st, "kp_prop_penthouse_2x2", 5, 0)
    put(st, "kp_prop_hvac", 8, 1)
    put(st, "kp_prop_antenna", 3, 1)
    # Modernist cinema horizontal ribbon windows & geometric marquee
    put_row(st, "kp_win_ribbon", [3, 4, 5, 6, 7, 8], 3)
    put(st, "kp_sign_shop_blue_2x1", 3, 4)
    put(st, "kp_sign_civic_red_2x1", 7, 4)
    put_row(st, "kp_win_ribbon", [1, 3, 4, 5, 6, 7, 8, 10], 5)
    put(st, "kp_win_shop_2x1", 3, 6)
    put(st, "kp_win_shop_2x1", 7, 6)
    put(st, "kp_awning_red_2x1", 1, 7)
    put(st, "kp_awning_teal_2x1", 5, 7)
    put(st, "kp_awning_red_2x1", 9, 7)
    put(st, "kp_door_shop_2x1", 1, 8)
    put(st, "gl_door_terminal_2x1", 5, 8)
    put(st, "kp_door_shop_2x1", 9, 8)
    buildings.append({
        "id": "m065_kp_cinema_film_house",
        "nameKo": "국제영화회관",
        "nameEn": "Cinema & Film House",
        "category": "culture",
        "style": "kp_modernist_cinema",
        "interior": "theater",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["영화회관", "영화관", "극장", "시네마", "cinema", "film-house", "movie-theater"],
        "stamps": st,
    })

    # 9. Historical Archives Stone Hall (10x9)
    st = []
    add_sloped_roof(st, "kp_roof_giwa", 0, 0, 10, 3)
    add_walls(st, "gl_wall_sandstone", 0, 3, 10, 6, ground_y=8)
    # Traditional charcoal-giwa roof + heavy stone archival facade
    put(st, "m065_prop_dancheong_frieze_2x1", 4, 3)
    put_row(st, "kp_win_monument_arch", [1, 2, 7, 8], 4)
    put_row(st, "kp_win_casement", [4, 5], 4)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 3, 6, 8], 5)
    put_row(st, "kp_win_monument_arch", [4, 5], 5)
    put_row(st, "kp_win_casement_lit", [4, 5], 6)
    put_row(st, "kp_win_monument_arch", [1, 2, 7, 8], 7)
    put(st, "kp_prop_mosaic_2x1", 4, 7)
    put(st, "kp_win_casement", 1, 8)
    put(st, "kp_win_casement", 2, 8)
    put(st, "kp_door_colonnade_2x1", 4, 8)
    put(st, "kp_win_casement", 7, 8)
    put(st, "kp_win_casement", 8, 8)
    buildings.append({
        "id": "m065_kp_historical_archives_hall",
        "nameKo": "역사문헌 석조 기록관",
        "nameEn": "Historical Archives Stone Hall",
        "category": "civic",
        "style": "kp_stone_archive",
        "interior": "library",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["역사기록관", "석조전당", "문헌관", "고문서보관소", "historical-archives", "stone-hall", "archive"],
        "stamps": st,
    })

    # 10. Folk Craft & Embroidery Gallery (9x8)
    st = []
    add_sloped_roof(st, "kp_roof_green", 0, 2, 9, 2)
    add_walls(st, "kp_wall_rural", 0, 4, 9, 4, ground_y=7)
    add_sloped_roof(st, "kp_roof_green", 2, 0, 5, 2)
    add_walls(st, "kp_wall_cream", 2, 2, 5, 6, ground_y=7)
    # Double-eaved jade-green roof craft hall with dancheong eaves
    put(st, "m065_prop_dancheong_frieze_2x1", 3, 2)
    put_row(st, "kp_win_casement_lit", [3, 4, 5], 3)
    put_row(st, "kp_win_monument_arch", [1, 3, 5, 7], 4)
    put_row(st, "kp_win_casement_lit", [1, 4, 7], 5)
    put(st, "kp_prop_mosaic_2x1", 3, 6)
    put(st, "kp_win_casement", 1, 7)
    put(st, "m065_door_palace_portico_3x1", 3, 7)
    put(st, "kp_win_casement", 7, 7)
    buildings.append({
        "id": "m065_kp_folk_craft_gallery",
        "nameKo": "민속공예·자수 전시관",
        "nameEn": "Folk Craft & Embroidery Gallery",
        "category": "culture",
        "style": "kp_traditional_gallery",
        "interior": "museum",
        "width": 9, "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 3, "h": 1}],
        "tags": ["민속공예관", "자수전시관", "전통공예", "청기와전시관", "folk-craft", "embroidery-gallery", "craft-museum"],
        "stamps": st,
    })

    # 11. Modern Astronomical Planetarium (11x11)
    st = []
    add_deck(st, "kp_deck_conc", 0, 5, 11, 2)
    add_walls(st, "kp_wall_panel", 0, 7, 11, 4, ground_y=10)
    add_deck(st, "gl_deck_steel", 2, 1, 7, 3)
    add_walls(st, "gl_wall_civic_white", 2, 4, 7, 7, ground_y=10)
    # Grand ribbed planetarium dome + grounded telemetry dishes on concrete wings
    put(st, "m065_prop_circus_dome_3x2", 4, 1)
    put(st, "gl_prop_sat_dish", 1, 5)
    put(st, "kp_prop_antenna", 9, 5)
    # Sleek modern observatory glass facade
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6, 7], 4)
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6, 7], 5)
    put(st, "kp_prop_mosaic_2x1", 4, 6)
    put_row(st, "kp_win_ribbon", [1, 3, 7, 9], 7)
    put_row(st, "gl_win_ribbon", [4, 5, 6], 7)
    put_row(st, "kp_win_casement_lit", [1, 9], 8)
    put(st, "kp_win_shop_2x1", 3, 8)
    put(st, "kp_win_shop_2x1", 6, 8)
    put(st, "kp_prop_mosaic_2x1", 4, 9)
    put(st, "kp_win_ribbon", 1, 10)
    put(st, "m065_door_palace_portico_3x1", 4, 10)
    put(st, "kp_win_ribbon", 9, 10)
    buildings.append({
        "id": "m065_kp_astronomical_planetarium",
        "nameKo": "현대 천문관·플라네타리움",
        "nameEn": "Modern Astronomical Planetarium",
        "category": "culture",
        "style": "kp_modern_observatory",
        "interior": "museum",
        "width": 11, "height": 11,
        "doorEvents": [{"x": 4, "y": 10, "w": 3, "h": 1}],
        "tags": ["천문관", "플라네타리움", "천문대", "과학돔", "planetarium", "observatory", "astronomy"],
        "stamps": st,
    })

    # 12. Riverfront Art Pavilion (10x7)
    st = []
    add_sloped_roof(st, "kp_roof_green", 0, 0, 10, 3)
    add_walls(st, "kp_wall_cream", 0, 3, 10, 4, ground_y=6)
    # Grounded cheonggiwa rooftop belvedere cupola crowning the riverside pavilion
    put(st, "m065_prop_giwa_pavilion_2x2", 4, 0)
    put(st, "m065_prop_dancheong_frieze_2x1", 1, 3)
    put(st, "m065_prop_dancheong_frieze_2x1", 7, 3)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 5, 7, 8], 4)
    put(st, "kp_win_shop_2x1", 1, 5)
    put(st, "kp_prop_mosaic_2x1", 4, 5)
    put(st, "kp_win_shop_2x1", 7, 5)
    put(st, "kp_win_monument_arch", 1, 6)
    put(st, "kp_win_monument_arch", 2, 6)
    put(st, "kp_door_colonnade_2x1", 4, 6)
    put(st, "kp_win_monument_arch", 7, 6)
    put(st, "kp_win_monument_arch", 8, 6)
    buildings.append({
        "id": "m065_kp_riverfront_art_pavilion",
        "nameKo": "강변 청기와 예술전시각",
        "nameEn": "Riverfront Art Pavilion",
        "category": "culture",
        "style": "kp_riverfront_pavilion",
        "interior": "museum",
        "width": 10, "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["강변전시관", "예술정자", "청기와누각", "대동강", "riverfront-pavilion", "art-pavilion", "cheonggiwa"],
        "stamps": st,
    })

    # 13. Puppet & Youth Theater (8x8)
    st = []
    add_sloped_roof(st, "gl_roof_teal", 0, 0, 8, 3)
    add_walls(st, "kp_wall_coral", 0, 3, 8, 5, ground_y=7)
    # Playful pastel-coral facade with ceramic mosaic & balconies
    put(st, "kp_prop_mosaic_2x1", 3, 3)
    put_row(st, "kp_win_balc_sym", [1, 2, 5, 6], 4)
    put_row(st, "kp_win_casement_lit", [3, 4], 4)
    put_row(st, "kp_win_monument_arch", [1, 3, 4, 6], 5)
    put(st, "kp_awning_teal_2x1", 1, 6)
    put(st, "kp_awning_red_2x1", 3, 6)
    put(st, "kp_awning_teal_2x1", 5, 6)
    put(st, "kp_win_casement_lit", 1, 7)
    put(st, "kp_door_colonnade_2x1", 3, 7)
    put(st, "kp_win_casement_lit", 6, 7)
    buildings.append({
        "id": "m065_kp_puppet_youth_theater",
        "nameKo": "인형·청년 소극장",
        "nameEn": "Puppet & Youth Theater",
        "category": "culture",
        "style": "kp_pastel_theater",
        "interior": "theater",
        "width": 8, "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["인형극장", "청년극장", "소극장", "어린이극장", "puppet-theater", "youth-theater", "small-theater"],
        "stamps": st,
    })

    # 14. National Concert House (12x11)
    st = []
    add_deck(st, "kp_deck_cream", 0, 4, 12, 2)
    add_walls(st, "kp_wall_cream", 0, 6, 12, 5, ground_y=10)
    add_deck(st, "kp_deck_cream", 3, 0, 6, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 6, 8, ground_y=10)
    # Monumental spire crown + symmetrical flanking skylights
    put(st, "kp_prop_spire_2x2", 5, 0)
    put(st, "gl_prop_skylight_2x1", 1, 4)
    put(st, "gl_prop_skylight_2x1", 9, 4)
    # Vertical colonnaded acoustic gallery facade
    put_row(st, "kp_win_monument_arch", [4, 5, 6, 7], 3)
    put(st, "kp_prop_mosaic_2x1", 5, 4)
    put_row(st, "m065_win_colonnade_tall_1x2", [4, 5, 6, 7], 5)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 2, 9, 10], 6)
    put_row(st, "m065_win_colonnade_tall_1x2", [4, 7], 7)
    put(st, "m065_prop_dancheong_frieze_2x1", 5, 7)
    put_row(st, "kp_win_casement_lit", [5, 6], 8)
    put_row(st, "kp_win_monument_arch", [1, 2, 9, 10], 8)
    put(st, "kp_awning_red_2x1", 5, 9)
    put(st, "kp_door_colonnade_2x1", 1, 10)
    put(st, "kp_win_monument_arch", 4, 10)
    put(st, "kp_door_colonnade_2x1", 5, 10)
    put(st, "kp_win_monument_arch", 7, 10)
    put(st, "kp_door_colonnade_2x1", 9, 10)
    buildings.append({
        "id": "m065_kp_national_concert_house",
        "nameKo": "국립 음악당",
        "nameEn": "National Concert House",
        "category": "culture",
        "style": "kp_neoclassical_concert",
        "interior": "theater",
        "width": 12, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 2, "h": 1},
            {"x": 9, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["국립음악당", "음악당", "연주회관", "공연장", "concert-house", "music-hall", "philharmonic"],
        "stamps": st,
    })

    # 15. Provincial Culture Hall (10x8)
    st = []
    add_sloped_roof(st, "kp_roof_slate", 0, 1, 10, 2)
    add_walls(st, "kp_wall_mint", 0, 3, 10, 5, ground_y=7)
    add_deck(st, "kp_deck_conc", 3, 0, 4, 2)
    add_walls(st, "kp_wall_rural", 3, 2, 4, 6, ground_y=7)
    # Provincial culture center portico with abstract red fascia trim
    put(st, "kp_prop_hvac", 4, 0)
    put(st, "kp_sign_civic_red_2x1", 4, 2)
    put_row(st, "kp_win_casement", [1, 2, 7, 8], 3)
    put_row(st, "kp_win_monument_arch", [4, 5], 3)
    put_row(st, "kp_win_casement_lit", [1, 2, 4, 5, 7, 8], 4)
    put_row(st, "kp_win_casement", [1, 2, 7, 8], 5)
    put(st, "kp_prop_mosaic_2x1", 4, 5)
    put(st, "kp_awning_teal_2x1", 4, 6)
    put(st, "kp_win_casement", 1, 7)
    put(st, "kp_win_casement", 2, 7)
    put(st, "kp_door_colonnade_2x1", 4, 7)
    put(st, "kp_win_casement", 7, 7)
    put(st, "kp_win_casement", 8, 7)
    buildings.append({
        "id": "m065_kp_provincial_culture_hall",
        "nameKo": "지방 문화회관",
        "nameEn": "Provincial Culture Hall",
        "category": "civic",
        "style": "kp_provincial_civic",
        "interior": "hall",
        "width": 10, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["문화회관", "지방문화관", "군민회관", "강당", "culture-hall", "provincial-hall", "civic-center"],
        "stamps": st,
    })

    # 16. Marble-Column Exhibition Pavilion (11x8)
    st = []
    add_deck(st, "kp_deck_cream", 0, 2, 11, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 11, 4, ground_y=7)
    add_deck(st, "kp_deck_cream", 3, 0, 5, 2)
    add_walls(st, "kp_wall_cream", 3, 2, 5, 6, ground_y=7)
    # Classical dome lantern + skylights on broad white-marble terrace
    put(st, "gl_prop_dome_2x2", 4, 0)
    put(st, "gl_prop_skylight_2x1", 1, 2)
    put(st, "gl_prop_skylight_2x1", 8, 2)
    # Rhythmic marble-column colonnade facade
    put(st, "kp_prop_mosaic_2x1", 4, 2)
    put_row(st, "kp_win_monument_arch", [4, 5, 6], 3)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 2, 4, 6, 8, 9], 4)
    put(st, "kp_win_casement_lit", 5, 4)
    put(st, "kp_win_monument_arch", 5, 5)
    put(st, "m065_prop_dancheong_frieze_2x1", 4, 6)
    put(st, "kp_win_monument_arch", 1, 7)
    put(st, "kp_win_monument_arch", 2, 7)
    put(st, "m065_door_palace_portico_3x1", 4, 7)
    put(st, "kp_win_monument_arch", 8, 7)
    put(st, "kp_win_monument_arch", 9, 7)
    buildings.append({
        "id": "m065_kp_marble_exhibition_pavilion",
        "nameKo": "대리석 열주 전시관",
        "nameEn": "Marble-Column Exhibition Pavilion",
        "category": "culture",
        "style": "kp_marble_colonnade",
        "interior": "museum",
        "width": 11, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 3, "h": 1}],
        "tags": ["열주전시관", "대리석전당", "전시관", "박물관", "exhibition-pavilion", "marble-colonnade", "gallery"],
        "stamps": st,
    })

    # 17. Traditional-Modern Opera Hall (13x12)
    st = []
    # Broad granite lower auditorium base + jade-green eave
    add_sloped_roof(st, "kp_roof_green", 0, 5, 13, 2)
    add_walls(st, "kp_wall_cream", 0, 7, 13, 5, ground_y=11)
    # Soaring upper opera fly-tower with double-tiered cheonggiwa roof
    add_sloped_roof(st, "kp_roof_green", 2, 0, 9, 3)
    add_walls(st, "kp_wall_mint", 2, 3, 9, 9, ground_y=11)
    # Grounded cheonggiwa belvedere cupola crowning upper opera roof
    put(st, "m065_prop_giwa_pavilion_2x2", 5, 0)
    # Ornate dancheong eaves + double-height opera foyer colonnade
    put(st, "m065_prop_dancheong_frieze_2x1", 3, 3)
    put(st, "m065_prop_dancheong_frieze_2x1", 8, 3)
    put_row(st, "m065_win_colonnade_tall_1x2", [3, 5, 7, 9], 4)
    put_row(st, "kp_win_monument_arch", [4, 6, 8], 4)
    put_row(st, "kp_win_casement_lit", [4, 6, 8], 5)
    put_row(st, "kp_win_monument_arch", [3, 4, 5, 6, 7, 8, 9], 6)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 3, 9, 11], 7)
    put(st, "kp_prop_mosaic_2x1", 5, 7)
    put_row(st, "m065_win_colonnade_tall_1x2", [5, 7], 8)
    put(st, "kp_win_casement_lit", 6, 8)
    put(st, "kp_win_monument_arch", 6, 9)
    put_row(st, "kp_win_monument_arch", [1, 3, 9, 11], 9)
    put(st, "kp_awning_red_2x1", 1, 10)
    put(st, "m065_prop_dancheong_frieze_2x1", 5, 10)
    put(st, "kp_awning_red_2x1", 10, 10)
    put(st, "kp_door_colonnade_2x1", 1, 11)
    put(st, "m065_door_palace_portico_3x1", 5, 11)
    put(st, "kp_door_colonnade_2x1", 10, 11)
    buildings.append({
        "id": "m065_kp_traditional_opera_hall",
        "nameKo": "전통현대 가극장",
        "nameEn": "Traditional-Modern Opera Hall",
        "category": "culture",
        "style": "kp_cheonggiwa_opera",
        "interior": "theater",
        "width": 13, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 3, "h": 1},
            {"x": 10, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["가극장", "오페라극장", "청기와극장", "대예술극장", "opera-hall", "traditional-modern", "grand-theater"],
        "stamps": st,
    })

    # 18. Sculpture & Design Gallery (7x9)
    st = []
    add_deck(st, "kp_deck_teal", 0, 0, 7, 2)
    add_walls(st, "kp_wall_mint", 0, 2, 7, 7, ground_y=8)
    # Rooftop skylight penthouse + clean vertical modern gallery facade
    put(st, "kp_prop_penthouse_2x2", 2, 0)
    put(st, "kp_prop_hvac", 5, 1)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4, 5], 2)
    put(st, "kp_prop_mosaic_2x1", 2, 3)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 5], 4)
    put_row(st, "gl_win_ribbon", [2, 3, 4], 4)
    put_row(st, "kp_win_casement_lit", [2, 3, 4], 5)
    put(st, "kp_win_shop_2x1", 1, 6)
    put(st, "kp_win_shop_2x1", 4, 6)
    put(st, "kp_awning_teal_2x1", 2, 7)
    put(st, "kp_win_monument_arch", 1, 8)
    put(st, "m065_door_palace_portico_3x1", 2, 8)
    put(st, "kp_win_monument_arch", 5, 8)
    buildings.append({
        "id": "m065_kp_sculpture_design_gallery",
        "nameKo": "조각·디자인 미술관",
        "nameEn": "Sculpture & Design Gallery",
        "category": "culture",
        "style": "kp_modern_gallery",
        "interior": "museum",
        "width": 7, "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 3, "h": 1}],
        "tags": ["조각미술관", "디자인미술관", "현대미술관", "갤러리", "sculpture-gallery", "design-museum", "gallery"],
        "stamps": st,
    })

    # 19. International Friendship Hall (14x12)
    st = []
    # Tier 1 wide sandstone & cream exhibition wings with green-giwa roofs
    add_sloped_roof(st, "kp_roof_green", 0, 4, 14, 2)
    add_walls(st, "gl_wall_sandstone", 0, 6, 14, 6, ground_y=11)
    # Tier 2 palatial central jade-green roof museum pavilion
    add_sloped_roof(st, "kp_roof_green", 3, 0, 8, 3)
    add_walls(st, "kp_wall_cream", 3, 3, 8, 9, ground_y=11)
    # Grounded rooftop cheonggiwa pavilion crown
    put(st, "m065_prop_giwa_pavilion_2x2", 6, 0)
    # Ornate dancheong eaves + monumental colonnade gallery bays
    put(st, "m065_prop_dancheong_frieze_2x1", 4, 3)
    put(st, "m065_prop_dancheong_frieze_2x1", 8, 3)
    put_row(st, "kp_win_monument_arch", [4, 5, 6, 7, 8, 9], 4)
    put_row(st, "m065_win_colonnade_tall_1x2", [4, 6, 7, 9], 5)
    put_row(st, "kp_win_casement_lit", [5, 8], 5)
    put_row(st, "kp_win_monument_arch", [1, 2, 5, 8, 11, 12], 6)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 2, 4, 9, 11, 12], 7)
    put(st, "kp_prop_mosaic_2x1", 6, 7)
    put_row(st, "kp_win_monument_arch", [5, 6, 7, 8], 8)
    put_row(st, "kp_win_casement_lit", [1, 2, 4, 9, 11, 12], 9)
    put(st, "m065_prop_dancheong_frieze_2x1", 6, 9)
    put(st, "kp_prop_mosaic_2x1", 1, 10)
    put(st, "kp_prop_mosaic_2x1", 11, 10)
    put(st, "kp_door_colonnade_2x1", 1, 11)
    put(st, "kp_win_monument_arch", 4, 11)
    put(st, "kp_door_colonnade_2x1", 5, 11)
    put(st, "kp_door_colonnade_2x1", 7, 11)
    put(st, "kp_win_monument_arch", 9, 11)
    put(st, "kp_door_colonnade_2x1", 11, 11)
    buildings.append({
        "id": "m065_kp_international_friendship_hall",
        "nameKo": "국제친선 청기와 전람관",
        "nameEn": "International Friendship Hall",
        "category": "culture",
        "style": "kp_cheonggiwa_museum",
        "interior": "museum",
        "width": 14, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 2, "h": 1},
            {"x": 7, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["국제친선전람관", "청기와전람관", "대박물관", "전람관", "friendship-hall", "exhibition-palace", "cheonggiwa"],
        "stamps": st,
    })

    # 20. Flagship Grand Cultural Palace (16x13)
    st = []
    # Tier 1 monumental wide flanking green-giwa gallery wings
    add_sloped_roof(st, "kp_roof_green", 0, 5, 16, 2)
    add_walls(st, "kp_wall_cream", 0, 7, 16, 6, ground_y=12)
    # Tier 2 elevated grand pastel-coral & marble ceremonial hall
    add_deck(st, "kp_deck_cream", 2, 3, 12, 2)
    add_walls(st, "kp_wall_coral", 2, 5, 12, 8, ground_y=12)
    # Tier 3 soaring central cultural palace crown tower
    add_deck(st, "kp_deck_teal", 5, 0, 6, 3)
    add_walls(st, "gl_wall_civic_white", 5, 3, 6, 10, ground_y=12)
    # Grounded flagship rooftop ensemble: central spire + twin flanking cheonggiwa cupolas on cream terrace
    put(st, "kp_prop_spire_2x2", 7, 0)
    put(st, "m065_prop_giwa_pavilion_2x2", 3, 3)
    put(st, "m065_prop_giwa_pavilion_2x2", 11, 3)
    # Rich symmetrical palace facade with dancheong friezes, mosaics & double-height colonnades
    put(st, "m065_prop_dancheong_frieze_2x1", 7, 3)
    put_row(st, "kp_win_monument_arch", [6, 7, 8, 9], 4)
    put_row(st, "m065_win_colonnade_tall_1x2", [6, 9], 5)
    put(st, "kp_prop_mosaic_2x1", 7, 5)
    put_row(st, "kp_win_monument_arch", [3, 4, 11, 12], 5)
    put_row(st, "kp_win_casement_lit", [7, 8], 6)
    put_row(st, "kp_win_monument_arch", [3, 4, 11, 12], 6)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 3, 6, 9, 12, 14], 7)
    put_row(st, "kp_win_monument_arch", [4, 7, 8, 11], 7)
    put_row(st, "kp_win_casement_lit", [4, 7, 8, 11], 8)
    put_row(st, "m065_win_colonnade_tall_1x2", [1, 4, 11, 14], 9)
    put(st, "m065_prop_dancheong_frieze_2x1", 7, 9)
    put_row(st, "kp_win_monument_arch", [3, 6, 9, 12], 9)
    put_row(st, "kp_win_casement_lit", [3, 6, 9, 12], 10)
    put(st, "kp_prop_mosaic_2x1", 7, 10)
    put(st, "kp_awning_red_2x1", 1, 11)
    put(st, "kp_prop_mosaic_2x1", 3, 11)
    put(st, "m065_prop_dancheong_frieze_2x1", 7, 11)
    put(st, "kp_prop_mosaic_2x1", 11, 11)
    put(st, "kp_awning_red_2x1", 13, 11)
    put(st, "kp_door_colonnade_2x1", 1, 12)
    put(st, "kp_win_monument_arch", 4, 12)
    put(st, "kp_door_colonnade_2x1", 6, 12)
    put(st, "kp_door_colonnade_2x1", 8, 12)
    put(st, "kp_win_monument_arch", 11, 12)
    put(st, "kp_door_colonnade_2x1", 13, 12)
    buildings.append({
        "id": "m065_kp_flagship_cultural_palace",
        "nameKo": "평양 대문화궁전",
        "nameEn": "Flagship Grand Cultural Palace",
        "category": "civic",
        "style": "kp_flagship_palace",
        "interior": "hall",
        "width": 16, "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 6, "y": 12, "w": 2, "h": 1},
            {"x": 8, "y": 12, "w": 2, "h": 1},
            {"x": 13, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["대문화궁전", "평양문화궁전", "플래그십궁전", "청기와대전당", "flagship-palace", "cultural-palace", "landmark"],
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
