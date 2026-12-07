"""Pack `m070_kp_monument_plaza` — Pyongyang Grand Plaza Colonnade Halls, Stepped Spire Landmarks & Taedong Riverfront Pavilions (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `kp` (`packCode="m070"`).
Generates 6 bespoke strictly-architectural `m070_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m070_kp_monument_plaza/parts/
and compiles 20 distinct North Korean / Pyongyang grand plaza colonnade halls,
stepped granite spire landmarks, Taedong riverfront observatory hotels, pastel
recreation & wellness pavilions, futurist stepped-pyramid towers, twin-spire
boulevard gateways, and riverfront civic landmarks via `build_modern_pack`.

Architectural scope (strictly architectural — zero political portraits, zero real slogans):
  - Cream granite neoclassical colonnades, marble archways & carved dentil porticos
  - Stepped granite obelisk spires & modernist stepped-pyramid glass-and-stone crowns
  - Glazed jade-green (cheonggiwa) & traditional grey giwa double-tiered palace roofs
  - Luminous pastel-teal & salmon-coral precast facades with geometric ceramic-tile wave friezes
  - Taedong riverfront belvedere cupolas, promenade cafes, bath/waterpark & boat-cruise halls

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

PACK_ID = "m070_kp_monument_plaza"
PACK_CODE = "m070"
REGION = "kp"
TITLE = "북한 대광장 열주관·대동강변 랜드마크 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Strictly-Architectural Pyongyang Monument & Riverfront Parts
# ---------------------------------------------------------------------------

def make_m070_prop_colonnade_portico_3x1() -> Image.Image:
    """Grand neoclassical marble colonnade portico frieze with 4 fluted capitals & geometric pediment (48x16, prop_addon)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 6)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_md = rc("white", 4)
    wh_hi = rc("white", 6)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 4)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Central low neoclassical pediment gable ridge (y=0..4, x=12..36)
    _fill(im, 18, 0, 30, 2, st_out)
    _fill(im, 14, 1, 34, 3, st_out)
    _fill(im, 10, 2, 38, 4, st_out)
    _fill(im, 19, 1, 29, 2, cr_top)
    _fill(im, 15, 2, 33, 3, cr_hi)
    _fill(im, 12, 3, 36, 4, cr_md)
    # Strictly geometric gilded diamond boss inside tympanum
    _fill(im, 22, 2, 26, 4, yl_md)
    _fill(im, 23, 2, 25, 3, yl_hi)

    # Full-width carved marble entablature beam (y=3..9, x=1..47)
    _fill(im, 1, 3, 47, 9, st_out)
    _fill(im, 2, 4, 46, 5, wh_hi)      # sunlit upper cornice lip
    _fill(im, 2, 5, 46, 7, cr_hi)      # architrave frieze band
    _fill(im, 2, 7, 46, 8, st_hi)      # carved lower molding
    # Geometric teal-and-gold dentil rhythm across entablature
    for dx in range(4, 44, 4):
        _fill(im, dx, 5, dx + 2, 7, tl_lo)
        _set(im, dx, 5, tl_md)
        _set(im, dx + 2, 6, yl_hi)
    # Recessed tympanum diamond center accent
    _fill(im, 21, 5, 27, 7, cr_top)
    _fill(im, 23, 5, 25, 7, yl_hi)

    # Shadowed colonnade soffit bar (y=8..10) & 4 grounded fluted marble column capitals + shafts (y=9..15)
    _fill(im, 2, 8, 46, 10, st_lo)
    # Continuous grounded marble balustrade rail connecting all 4 columns (guarantees single 8-conn mass)
    _fill(im, 3, 13, 45, 16, st_out)
    _fill(im, 4, 13, 44, 14, cr_top)
    _fill(im, 4, 14, 44, 15, st_md)
    for bx in range(6, 42, 3):
        _set(im, bx, 14, cr_lo)

    for cx in (4, 15, 29, 40):
        # Capital abacus
        _fill(im, cx - 1, 9, cx + 5, 11, st_out)
        _fill(im, cx, 9, cx + 4, 10, yl_hi)
        _fill(im, cx, 10, cx + 4, 11, wh_hi)
        # Fluted marble shaft down to balustrade plinth
        _fill(im, cx, 11, cx + 4, 15, st_out)
        _fill(im, cx + 1, 11, cx + 3, 15, wh_md)
        _fill(im, cx + 1, 11, cx + 2, 15, wh_hi)
        _set(im, cx + 2, 12, st_hi)
    return im


def make_m070_prop_granite_obelisk_2x2() -> Image.Image:
    """Monumental stepped granite obelisk spire & observation lantern crown (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_hi = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    rd_md = rc("red", 3)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Tier 1: Wide carved granite stepped base terrace (x=2..30, y=24..31)
    _fill(im, 2, 24, 30, 31, st_out)
    _fill(im, 3, 25, 29, 27, cr_top)    # sunlit 3/4 top plinth ledge
    _fill(im, 3, 27, 29, 30, st_hi)     # granite front ashlar
    for bx in (7, 12, 19, 24):
        _fill(im, bx, 27, bx + 1, 30, st_md)
    _fill(im, 13, 27, 19, 30, tl_md)    # recessed central relief bay
    _fill(im, 14, 28, 18, 29, tl_hi)
    _fill(im, 2, 30, 30, 31, st_out)

    # Tier 2: Stepped colonnaded granite pedestal drum (x=6..26, y=18..25)
    _fill(im, 6, 18, 26, 25, st_out)
    _fill(im, 7, 19, 25, 20, wh_hi)
    _fill(im, 7, 20, 25, 24, cr_hi)
    for gx in (9, 13, 17, 21):
        _fill(im, gx, 20, gx + 2, 24, gl_dk)
        _set(im, gx, 21, gl_hi)
    _fill(im, 7, 24, 25, 25, st_lo)

    # Tier 3: Fluted cream-granite tapered obelisk shaft (x=9..23 -> x=12..20, y=7..19)
    _fill(im, 9, 14, 23, 19, st_out)
    _fill(im, 10, 15, 22, 18, cr_top)
    _fill(im, 16, 15, 22, 18, cr_md)    # subtle right-side directional shading
    _fill(im, 11, 10, 21, 15, st_out)
    _fill(im, 12, 10, 20, 15, wh_hi)
    _fill(im, 16, 10, 20, 15, cr_hi)
    # Recessed aqua-glass vertical slit & observation collar
    _fill(im, 15, 11, 17, 17, gl_md)
    _set(im, 15, 12, gl_hi)
    _fill(im, 11, 14, 21, 15, st_md)    # horizontal stone rib ring

    # Tier 4: Upper glass viewing lantern (x=12..20, y=5..10)
    _fill(im, 12, 5, 20, 10, st_out)
    _fill(im, 13, 6, 19, 9, gl_md)
    _fill(im, 13, 6, 16, 8, gl_hi)
    _fill(im, 12, 5, 20, 6, yl_md)      # gilded cornice band

    # Tier 5: Strictly geometric stepped coral-gold crystal spire finial (y=1..5)
    _fill(im, 14, 2, 18, 5, st_out)
    _fill(im, 15, 2, 17, 5, rd_md)
    _fill(im, 15, 1, 17, 3, yl_hi)
    _set(im, 15, 3, yl_hi)
    _set(im, 16, 4, yl_md)
    return im


def make_m070_prop_pyramid_crown_3x2() -> Image.Image:
    """Futurist stepped-pyramid glass-and-granite landmark apex crown (48x32, prop_addon)."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 6)
    cw_lo = rc("coolwhite", 2)
    cw_md = rc("coolwhite", 4)
    cw_hi = rc("coolwhite", 5)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    yl_hi = rc("yellow", 5)

    # Wide grounded steel-and-granite triangular pyramid podium (y=24..31, x=2..46)
    _fill(im, 2, 24, 46, 31, st_out)
    _fill(im, 3, 25, 45, 27, cw_hi)     # 3/4 stepped roof shelf
    _fill(im, 3, 27, 45, 30, gl_dk)     # continuous glass ribbon skirt
    for gx in range(5, 43, 4):
        _fill(im, gx, 27, gx + 3, 30, gl_md)
        _set(im, gx, 27, gl_hi)
    _fill(im, 2, 30, 46, 31, st_out)

    # Tapered triangular futurist pyramid slopes (y=7..25)
    # 3 stepped triangular facets converging smoothly to the apex observatory ring
    for row in range(18):
        y = 24 - row
        inset = 3 + (row * 16) // 18
        x0 = inset
        x1 = 48 - inset
        _fill(im, x0, y, x1, y + 1, st_out)
        if x1 - x0 >= 4:
            # Left sunlit glazed facet, central structural fin, right shaded glass facet
            mid = 24
            _fill(im, x0 + 1, y, mid, y + 1, gl_hi if row % 3 == 0 else gl_md)
            _fill(im, mid, y, x1 - 1, y + 1, gl_dk if row % 2 == 0 else tl_md)
            # Crisp bright coolwhite structural diagonal edge ribs
            _set(im, x0 + 1, y, cw_hi)
            _set(im, x1 - 2, y, cw_md)
            # Central vertical triangular concrete spine
            _set(im, mid - 1, y, cw_hi)
            _set(im, mid, y, st_hi)
            # Horizontal observation floor bands every 4px
            if row in (4, 8, 12):
                _fill(im, x0 + 1, y, x1 - 1, y + 1, cw_lo)
                _fill(im, x0 + 2, y, mid, y + 1, cw_hi)

    # Circular top observatory sky-ring (y=5..9, x=17..31)
    _fill(im, 17, 6, 31, 10, st_out)
    _fill(im, 18, 7, 30, 9, gl_top)
    _fill(im, 24, 7, 30, 9, tl_hi)
    _fill(im, 18, 6, 30, 7, cw_hi)

    # Apex geometric steel spire needle & beacon (y=1..6, x=22..26)
    _fill(im, 22, 4, 26, 7, st_out)
    _fill(im, 23, 4, 25, 6, st_hi)
    _fill(im, 23, 1, 25, 4, st_out)
    _set(im, 23, 1, yl_hi)
    _set(im, 24, 1, yl_hi)
    _set(im, 23, 2, st_hi)
    _set(im, 24, 3, st_md)
    return im


def make_m070_prop_river_mosaic_3x1() -> Image.Image:
    """Taedong riverfront wide geometric ceramic-tile wave & sunburst frieze (48x16, prop_addon)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 6)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    bl_lo = rc("blue", 2)
    bl_hi = rc("blue", 4)
    cr_md = rc("cream", 4)
    cr_top = rc("cream", 6)
    pk_md = rc("pink", 4)
    pk_hi = rc("pink", 5)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Carved granite cornice frame (x=1..47, y=2..14)
    _fill(im, 1, 2, 47, 14, st_out)
    _fill(im, 2, 3, 46, 13, st_hi)
    _fill(im, 3, 4, 45, 12, tl_lo)

    # Geometric river-wave & central sunburst ceramic mosaic pattern (strictly abstract/non-textual)
    px = im.load()
    for y in range(4, 12):
        for x in range(3, 45):
            # Central geometric sunburst diamond medallion (x=18..29)
            if 18 <= x <= 29:
                dist = abs(x - 23.5) * 0.8 + abs(y - 7.5)
                if dist <= 1.6:
                    px[x, y] = yl_hi
                elif dist <= 2.7:
                    px[x, y] = pk_hi if y <= 7 else pk_md
                elif dist <= 3.8:
                    px[x, y] = cr_top if y <= 7 else cr_md
                elif dist <= 5.0:
                    px[x, y] = tl_hi if y <= 7 else tl_md
                else:
                    px[x, y] = bl_lo
            else:
                # Flanking stylized Taedong river wave chevrons
                wave = ((x % 6) if (x // 6) % 2 == 0 else (5 - (x % 6))) // 2
                wy = (y - 4 + wave) % 4
                if wy == 0:
                    px[x, y] = cr_top if y < 8 else tl_hi
                elif wy == 1:
                    px[x, y] = tl_hi if y < 8 else bl_hi
                elif wy == 2:
                    px[x, y] = tl_md
                else:
                    px[x, y] = bl_lo
                # Gold square tile corner studs
                if x in (4, 16, 31, 43) and y in (5, 10):
                    px[x, y] = yl_md

    # Grounded lower stone molding shelf
    _fill(im, 1, 13, 47, 14, st_md)
    _fill(im, 2, 14, 46, 15, st_out)
    return im


def make_m070_door_monument_arch_2x1() -> Image.Image:
    """Monumental cream-marble semicircular archway portal with bronze-glass doors (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_hi = rc("white", 6)
    dw_out = rc("darkwood", 0)
    dw_md = rc("darkwood", 2)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # Outer monumental granite arch surround (x=1..31, y=0..15)
    _fill(im, 1, 0, 31, 15, st_out)
    _fill(im, 2, 1, 30, 14, cr_hi)
    _fill(im, 2, 1, 30, 2, wh_hi)      # sunlit architrave cap

    # Coffered semicircular arch recess (x=6..26, y=2..14)
    _fill(im, 9, 2, 23, 14, st_out)
    _fill(im, 7, 3, 25, 14, st_out)
    _fill(im, 6, 5, 26, 14, st_out)

    # Arched transom fanlight glass & radial mullions (y=3..6)
    _fill(im, 10, 3, 22, 6, gl_dk)
    _fill(im, 8, 4, 24, 6, gl_md)
    _fill(im, 11, 3, 21, 5, gl_hi)
    _fill(im, 15, 2, 17, 6, yl_hi)     # gilded arch keystone & mullion
    _fill(im, 8, 5, 24, 6, dw_out)     # transom bar

    # Recessed bronze-and-glass double doors (x=7..25, y=6..14)
    _fill(im, 7, 6, 25, 14, dw_md)
    for dx0 in (8, 17):
        _fill(im, dx0, 6, dx0 + 7, 13, gl_dk)
        _fill(im, dx0 + 1, 7, dx0 + 6, 12, gl_md)
        _fill(im, dx0 + 1, 7, dx0 + 3, 10, gl_hi)
        _fill(im, dx0 + 1, 10, dx0 + 6, 11, yl_md)  # brass push bar
    _fill(im, 15, 6, 17, 14, dw_out)
    _set(im, 15, 10, yl_hi)
    _set(im, 16, 10, yl_hi)

    # Twin flanking fluted marble pilasters (x=2..6 and x=26..30)
    for cx in (2, 26):
        _fill(im, cx, 2, cx + 4, 14, st_out)
        _fill(im, cx + 1, 2, cx + 3, 14, cr_top)
        _fill(im, cx + 1, 2, cx + 2, 14, wh_hi)
        _fill(im, cx, 2, cx + 4, 3, yl_hi)   # gilded capital band
        _fill(im, cx, 13, cx + 4, 14, st_hi) # plinth base

    # Flush stepped granite civic threshold at y=14..15
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 2, 14, 30, 15, cr_md)
    _fill(im, 7, 14, 25, 15, st_lo)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def make_m070_prop_belvedere_cupola_2x2() -> Image.Image:
    """Taedong riverfront domed belvedere & glazed jade-green cupola pavilion (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 6)
    cr_md = rc("cream", 4)
    cr_top = rc("cream", 6)
    wh_hi = rc("white", 6)
    md_out = rc("midori", 0)
    md_dk = rc("midori", 2)
    md_md = rc("midori", 4)
    md_hi = rc("midori", 6)
    md_top = rc("midori", 7)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Grounded octagonal cream-granite terrace base (x=3..29, y=24..31)
    _fill(im, 3, 24, 29, 31, st_out)
    _fill(im, 4, 25, 28, 27, wh_hi)
    _fill(im, 4, 27, 28, 30, cr_md)
    for bx in (8, 13, 18, 23):
        _fill(im, bx, 27, bx + 1, 30, st_md)
    _fill(im, 3, 30, 29, 31, st_out)

    # Arched colonnade observatory drum (x=5..27, y=15..25)
    _fill(im, 5, 15, 27, 25, st_out)
    _fill(im, 6, 16, 26, 24, cr_top)
    _fill(im, 6, 16, 26, 17, wh_hi)
    # 4 arched panoramic viewing bays
    for gx in (7, 12, 17, 22):
        _fill(im, gx, 17, gx + 3, 24, gl_dk)
        _fill(im, gx + 1, 18, gx + 2, 23, gl_md)
        _set(im, gx + 1, 18, gl_hi)
    _fill(im, 6, 23, 26, 24, st_hi)

    # Wide overhanging glazed jade-green pagoda-dome cornice (y=12..16, x=3..29)
    _fill(im, 3, 13, 29, 16, md_out)
    _fill(im, 4, 14, 28, 15, md_hi)
    _fill(im, 4, 13, 28, 14, md_top)
    for rx in range(5, 27, 3):
        _set(im, rx, 15, wh_hi)

    # Stepped curved jade-green ribbed dome (y=5..13)
    dome_rows = [
        (12, 5, 27),
        (11, 6, 26),
        (10, 7, 25),
        (9, 8, 24),
        (8, 10, 22),
        (7, 11, 21),
        (6, 13, 19),
    ]
    for y, x0, x1 in dome_rows:
        _fill(im, x0, y, x1, y + 1, md_out)
        if x1 - x0 >= 4:
            _fill(im, x0 + 1, y, 16, y + 1, md_hi)
            _fill(im, 16, y, x1 - 1, y + 1, md_md)
            _set(im, x0 + 2, y, md_top)
            _set(im, x1 - 2, y, md_dk)

    # Bronze & gold cupola lantern pinnacle (y=1..6, x=14..18)
    _fill(im, 14, 4, 18, 6, st_out)
    _fill(im, 15, 4, 17, 6, yl_md)
    _fill(im, 15, 1, 17, 4, st_out)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, yl_hi)
    _set(im, 15, 2, yl_hi)
    _set(im, 16, 3, yl_md)
    return im


def _check_single_8conn(im: Image.Image, pid: str) -> None:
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


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in PARTS_DIR.glob("*.png"):
        old_png.unlink()
    specs = [
        ("m070_prop_colonnade_portico_3x1", make_m070_prop_colonnade_portico_3x1()),
        ("m070_prop_granite_obelisk_2x2", make_m070_prop_granite_obelisk_2x2()),
        ("m070_prop_pyramid_crown_3x2", make_m070_prop_pyramid_crown_3x2()),
        ("m070_prop_river_mosaic_3x1", make_m070_prop_river_mosaic_3x1()),
        ("m070_door_monument_arch_2x1", make_m070_door_monument_arch_2x1()),
        ("m070_prop_belvedere_cupola_2x2", make_m070_prop_belvedere_cupola_2x2()),
    ]
    ids: list[str] = []
    for pid, im in specs:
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
# 20 Distinct Pyongyang Grand Plaza Colonnade Halls, Spires & Riverfront Landmarks
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Grand Neoclassical Plaza Colonnade Hall (15x10)
    st: list[dict[str, Any]] = []
    add_deck(st, "kp_deck_cream", 0, 3, 15, 2)
    add_walls(st, "kp_wall_cream", 0, 5, 15, 5, ground_y=9)
    add_sloped_roof(st, "kp_roof_green", 3, 0, 9, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 9, 7, ground_y=9)
    # Grounded wing roof accents
    put(st, "gl_prop_skylight_2x1", 1, 3)
    put(st, "gl_prop_skylight_2x1", 12, 3)
    # Central neoclassical portico & monumental colonnade bays
    put(st, "kp_win_monument_arch", 4, 3)
    put(st, "m070_prop_colonnade_portico_3x1", 6, 3)
    put(st, "kp_win_monument_arch", 10, 3)
    for ry in (4, 5, 6):
        put_row(st, "kp_win_monument_arch", [4, 5, 6, 7, 8, 9, 10], ry)
    for ry in (5, 6, 7):
        put_row(st, "kp_win_monument_arch", [1, 2, 12, 13], ry)
    put_row(st, "kp_win_casement_lit", [4, 5, 9, 10], 7)
    put(st, "kp_prop_mosaic_2x1", 6, 7)
    put(st, "kp_win_monument_arch", 8, 7)
    put_row(st, "kp_win_casement_lit", [1, 2, 12, 13], 8)
    put(st, "kp_sign_civic_red_2x1", 6, 8)
    put(st, "kp_door_colonnade_2x1", 1, 9)
    put(st, "kp_win_monument_arch", 4, 9)
    put(st, "m070_door_monument_arch_2x1", 6, 9)
    put(st, "kp_win_monument_arch", 10, 9)
    put(st, "kp_door_colonnade_2x1", 12, 9)
    buildings.append({
        "id": "m070_kp_plaza_colonnade_hall",
        "nameKo": "평양 대광장 열주관",
        "nameEn": "Grand Neoclassical Plaza Colonnade Hall",
        "category": "civic",
        "style": "kp_monument_neoclassical",
        "interior": "hall",
        "width": 15, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["대광장", "열주관", "신고전", "궁전", "기념관", "plaza", "colonnade", "neoclassical", "landmark"],
        "stamps": st,
    })

    # 2. Stepped Granite Spire Landmark Building (10x13)
    st = []
    # 3-tier stepped cream-granite monument tower
    add_deck(st, "kp_deck_cream", 0, 8, 10, 2)
    add_walls(st, "kp_wall_cream", 0, 10, 10, 3, ground_y=12)
    add_deck(st, "kp_deck_cream", 1, 4, 8, 2)
    add_walls(st, "kp_wall_cream", 1, 6, 8, 3, ground_y=12)
    add_deck(st, "kp_deck_cream", 2, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 2, 2, 6, 3, ground_y=12)
    # Summit granite obelisk grounded cleanly on top deck (x=4..5, y=0..1)
    put(st, "m070_prop_granite_obelisk_2x2", 4, 0)
    # Upper shaft bays
    put_row(st, "kp_win_monument_arch", [3, 4, 5, 6], 2)
    put(st, "kp_win_monument_arch", 3, 3)
    put(st, "kp_prop_mosaic_2x1", 4, 3)
    put(st, "kp_win_monument_arch", 6, 3)
    # Mid tier bays
    for ry in (6, 7):
        put_row(st, "kp_win_monument_arch", [2, 3, 4, 5, 6, 7], ry)
    # Lower podium colonnade & grand arch portal
    put_row(st, "kp_win_monument_arch", [1, 2, 7, 8], 10)
    put(st, "m070_prop_colonnade_portico_3x1", 3, 10)
    put_row(st, "kp_win_casement_lit", [1, 2, 7, 8], 11)
    put(st, "kp_sign_civic_red_2x1", 4, 11)
    put(st, "kp_win_monument_arch", 1, 12)
    put(st, "m070_door_monument_arch_2x1", 4, 12)
    put(st, "kp_win_monument_arch", 8, 12)
    buildings.append({
        "id": "m070_kp_granite_spire_landmark",
        "nameKo": "화강암 계단식 첨탑 랜드마크",
        "nameEn": "Stepped Granite Spire Landmark Building",
        "category": "landmark",
        "style": "kp_monument_spire",
        "interior": "hall",
        "width": 10, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["화강암", "첨탑", "오벨리스크", "계단식타워", "랜드마크", "spire", "obelisk", "granite", "landmark"],
        "stamps": st,
    })

    # 3. Taedong Riverfront Observatory Hotel (12x14)
    st = []
    # Wide riverfront podium (12 wide) + tall pastel-mint hotel tower (8 wide) + summit observatory (6 wide)
    add_deck(st, "kp_deck_teal", 0, 9, 12, 2)
    add_walls(st, "kp_wall_cream", 0, 11, 12, 3, ground_y=13)
    add_deck(st, "kp_deck_teal", 2, 3, 8, 2)
    add_walls(st, "kp_wall_mint", 2, 5, 8, 9, ground_y=13)
    add_deck(st, "kp_deck_teal", 3, 0, 6, 2)
    add_walls(st, "gl_wall_glass_dubai", 3, 2, 6, 2, ground_y=13)
    # Summit belvedere cupola grounded on top deck (x=5..6, y=0..1) + wing deck props
    put(st, "m070_prop_belvedere_cupola_2x2", 5, 0)
    put(st, "kp_prop_hvac", 0, 9)
    put(st, "kp_prop_antenna", 1, 9)
    put(st, "kp_prop_solar_2x1", 10, 9)
    # Panoramic top sky-lounge glass
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7], 2)
    # Guest room floors with symmetrical Pyongyang balconies & lit central spine
    for ry in (5, 6, 7, 8, 9, 10):
        put_row(st, "kp_win_balc_sym", [3, 4, 7, 8], ry)
        put_row(st, "kp_win_ribbon" if ry % 2 == 1 else "kp_win_casement_lit", [5, 6], ry)
    # Podium wings & riverfront mosaic
    put_row(st, "kp_win_monument_arch", [1, 10], 11)
    put_row(st, "kp_win_casement_lit", [3, 4, 7, 8], 11)
    put(st, "kp_prop_mosaic_2x1", 5, 11)
    put(st, "kp_awning_teal_2x1", 0, 12)
    put(st, "kp_sign_shop_blue_2x1", 5, 12)
    put(st, "kp_awning_teal_2x1", 10, 12)
    put(st, "kp_win_shop_2x1", 0, 13)
    put(st, "kp_door_colonnade_2x1", 5, 13)
    put(st, "kp_win_shop_2x1", 10, 13)
    buildings.append({
        "id": "m070_kp_taedong_observatory_hotel",
        "nameKo": "대동강변 전망 호텔",
        "nameEn": "Taedong Riverfront Observatory Hotel",
        "category": "hospitality",
        "style": "kp_riverfront_tower",
        "interior": "hotel",
        "width": 12, "height": 14,
        "doorEvents": [{"x": 5, "y": 13, "w": 2, "h": 1}],
        "tags": ["대동강", "전망호텔", "강변호텔", "고층호텔", "taedong", "riverfront", "observatory", "hotel"],
        "stamps": st,
    })

    # 4. Pastel-Teal Riverside Recreation Pavilion (11x8)
    st = []
    add_deck(st, "kp_deck_teal", 0, 2, 11, 2)
    add_walls(st, "kp_wall_mint", 0, 4, 11, 4, ground_y=7)
    add_sloped_roof(st, "kp_roof_green", 2, 0, 7, 2)
    add_walls(st, "kp_wall_mint", 2, 2, 7, 6, ground_y=7)
    # Wing rooftop solar & vent on solid deck
    put(st, "kp_prop_hvac", 0, 2)
    put(st, "kp_prop_tank", 10, 2)
    # Central glazed pavilion facade
    put(st, "kp_win_balc_sym", 3, 2)
    put(st, "m070_prop_river_mosaic_3x1", 4, 2)
    put(st, "kp_win_balc_sym", 7, 2)
    put_row(st, "kp_win_balc_sym", [3, 4, 5, 6, 7], 4)
    put_row(st, "kp_win_casement_lit", [1, 9], 5)
    put_row(st, "kp_win_ribbon", [3, 4, 5, 6, 7], 5)
    put(st, "kp_awning_teal_2x1", 1, 6)
    put(st, "kp_sign_shop_blue_2x1", 4, 6)
    put(st, "kp_awning_teal_2x1", 8, 6)
    put(st, "kp_win_shop_2x1", 1, 7)
    put(st, "kp_door_colonnade_2x1", 4, 7)
    put(st, "kp_win_shop_2x1", 8, 7)
    buildings.append({
        "id": "m070_kp_teal_riverside_pavilion",
        "nameKo": "민트 강변 문화휴양관",
        "nameEn": "Pastel-Teal Riverside Recreation Pavilion",
        "category": "cultural",
        "style": "kp_pastel_riverfront",
        "interior": "hall",
        "width": 11, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["민트", "강변", "문화휴양관", "파빌리온", "pastel-teal", "riverside", "recreation", "pavilion"],
        "stamps": st,
    })

    # 5. Monumental Marble Archway Hall (13x10)
    st = []
    # Twin marble wing blocks + raised central vaulted arch pavilion
    add_deck(st, "kp_deck_cream", 0, 2, 13, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 13, 6, ground_y=9)
    add_deck(st, "kp_deck_cream", 3, 0, 7, 2)
    add_walls(st, "kp_wall_cream", 3, 2, 7, 8, ground_y=9)
    # Grounded wing rooftop skylights & central portico crown
    put(st, "gl_prop_skylight_2x1", 1, 2)
    put(st, "gl_prop_skylight_2x1", 10, 2)
    put(st, "kp_prop_spire_2x2", 5, 0)
    # Upper central portico + arched colonnade rhythm
    put(st, "kp_win_monument_arch", 4, 3)
    put(st, "m070_prop_colonnade_portico_3x1", 5, 3)
    put(st, "kp_win_monument_arch", 8, 3)
    for ry in (5, 6):
        put_row(st, "kp_win_monument_arch", [1, 2, 10, 11], ry)
        put_row(st, "kp_win_monument_arch", [4, 5, 6, 7, 8], ry)
    put_row(st, "kp_win_casement_lit", [1, 2, 10, 11], 7)
    put_row(st, "kp_win_monument_arch", [4, 8], 7)
    put(st, "kp_prop_mosaic_2x1", 5, 7)
    put(st, "kp_sign_civic_red_2x1", 5, 8)
    put(st, "kp_door_colonnade_2x1", 1, 9)
    put(st, "m070_door_monument_arch_2x1", 5, 9)
    put(st, "kp_door_colonnade_2x1", 10, 9)
    buildings.append({
        "id": "m070_kp_marble_archway_hall",
        "nameKo": "대리석 개선 아치 홀",
        "nameEn": "Monumental Marble Archway Hall",
        "category": "civic",
        "style": "kp_monument_neoclassical",
        "interior": "hall",
        "width": 13, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["대리석", "아치홀", "열주", "개선문풍", "기념홀", "marble", "archway", "monumental", "hall"],
        "stamps": st,
    })

    # 6. Grand Twin-Wing Boulevard Showcase Building (16x10)
    st = []
    # Central pastel-mint showcase gallery (x=4..11) + twin elevated jade-roofed flanking wings (x=0..4, x=11..15)
    add_deck(st, "kp_deck_teal", 4, 2, 8, 2)
    add_walls(st, "kp_wall_mint", 4, 4, 8, 6, ground_y=9)
    add_sloped_roof(st, "kp_roof_green", 0, 0, 5, 3)
    add_walls(st, "kp_wall_cream", 0, 3, 5, 7, ground_y=9)
    add_sloped_roof(st, "kp_roof_green", 11, 0, 5, 3)
    add_walls(st, "kp_wall_cream", 11, 3, 5, 7, ground_y=9)
    # Central spire grounded on center teal deck (x=7..8, y=2..3)
    put(st, "kp_prop_spire_2x2", 7, 2)
    # Symmetrical facade fenestration
    for ry in (4, 5, 6):
        put_row(st, "kp_win_monument_arch", [1, 2, 3, 12, 13, 14], ry)
    put(st, "kp_win_balc_sym", 5, 4)
    put(st, "m070_prop_river_mosaic_3x1", 6, 4)
    put(st, "kp_win_balc_sym", 10, 4)
    for ry in (5, 6):
        put_row(st, "kp_win_ribbon", [5, 6, 7, 8, 9, 10], ry)
    put_row(st, "kp_win_casement_lit", [1, 3, 12, 14], 7)
    put_row(st, "kp_win_balc_sym", [5, 6, 9, 10], 7)
    put(st, "kp_sign_civic_red_2x1", 7, 7)
    put(st, "kp_awning_teal_2x1", 1, 8)
    put(st, "kp_awning_red_2x1", 7, 8)
    put(st, "kp_awning_teal_2x1", 13, 8)
    put(st, "kp_door_colonnade_2x1", 1, 9)
    put(st, "kp_win_shop_2x1", 5, 9)
    put(st, "m070_door_monument_arch_2x1", 7, 9)
    put(st, "kp_win_shop_2x1", 9, 9)
    put(st, "kp_door_colonnade_2x1", 13, 9)
    buildings.append({
        "id": "m070_kp_twin_wing_boulevard",
        "nameKo": "대로변 쌍익 전시관",
        "nameEn": "Grand Twin-Wing Boulevard Showcase Building",
        "category": "civic",
        "style": "kp_boulevard_showcase",
        "interior": "hall",
        "width": 16, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
            {"x": 13, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["대로변", "쌍익", "전시관", "청기와", "대칭건물", "twin-wing", "boulevard", "showcase"],
        "stamps": st,
    })

    # 7. Geometric-Mosaic Exhibition Hall (13x9)
    st = []
    add_deck(st, "kp_deck_teal", 0, 0, 13, 3)
    add_walls(st, "gl_wall_civic_white", 0, 3, 13, 6, ground_y=8)
    # Grounded exhibition skylights & mechanical penthouse on solid deck
    put(st, "gl_prop_skylight_2x1", 1, 1)
    put(st, "kp_prop_penthouse_2x2", 5, 0)
    put(st, "gl_prop_skylight_2x1", 10, 1)
    # Prominent continuous symmetrical geometric ceramic-tile frieze band along upper gallery
    put(st, "kp_prop_mosaic_2x1", 1, 3)
    put(st, "m070_prop_river_mosaic_3x1", 5, 3)
    put(st, "kp_prop_mosaic_2x1", 10, 3)
    # Clean modernist gallery ribbon glass
    for ry in (4, 5):
        put_row(st, "kp_win_ribbon", range(1, 12), ry)
    put_row(st, "kp_win_casement_lit", [1, 2, 10, 11], 6)
    put(st, "m070_prop_colonnade_portico_3x1", 5, 6)
    put(st, "kp_awning_teal_2x1", 1, 7)
    put(st, "kp_sign_shop_blue_2x1", 5, 7)
    put(st, "kp_awning_teal_2x1", 10, 7)
    put(st, "kp_win_shop_2x1", 1, 8)
    put(st, "kp_door_colonnade_2x1", 5, 8)
    put(st, "kp_win_shop_2x1", 10, 8)
    buildings.append({
        "id": "m070_kp_mosaic_exhibition_hall",
        "nameKo": "기하 모자이크 전시회관",
        "nameEn": "Geometric-Mosaic Exhibition Hall",
        "category": "cultural",
        "style": "kp_modern_mosaic",
        "interior": "museum",
        "width": 13, "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["모자이크", "전시회관", "타일벽화", "갤러리", "박물관", "mosaic", "exhibition", "gallery", "cultural"],
        "stamps": st,
    })

    # 8. Riverside Indoor Waterpark & Bath Hall (14x9)
    st = []
    # Sloped aqua-teal side natatorium roofs + raised central glazed atrium deck with cupola
    add_sloped_roof(st, "gl_roof_teal", 0, 2, 14, 2)
    add_walls(st, "kp_wall_mint", 0, 4, 14, 5, ground_y=8)
    add_deck(st, "kp_deck_teal", 3, 0, 8, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 8, 6, ground_y=8)
    # Central belvedere dome cupola + twin sunlit atrium skylights grounded on deck
    put(st, "m070_prop_belvedere_cupola_2x2", 6, 0)
    put(st, "gl_prop_skylight_2x1", 4, 1)
    put(st, "gl_prop_skylight_2x1", 8, 1)
    # Glass atrium + symmetrical pastel-teal mosaic facade
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], 3)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], 4)
    put_row(st, "kp_win_balc_sym", [1, 2, 11, 12], 5)
    put_row(st, "gl_win_ribbon", [4, 5, 8, 9], 5)
    put(st, "kp_prop_mosaic_2x1", 6, 5)
    put_row(st, "kp_win_casement_lit", [1, 2, 11, 12], 6)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], 6)
    put(st, "kp_awning_teal_2x1", 1, 7)
    put(st, "kp_sign_shop_blue_2x1", 6, 7)
    put(st, "kp_awning_teal_2x1", 11, 7)
    put(st, "kp_door_shop_2x1", 1, 8)
    put(st, "gl_door_terminal_2x1", 6, 8)
    put(st, "kp_door_shop_2x1", 11, 8)
    buildings.append({
        "id": "m070_kp_riverside_waterpark_hall",
        "nameKo": "대동강 실내 물놀이·목욕관",
        "nameEn": "Riverside Indoor Waterpark & Bath Hall",
        "category": "leisure",
        "style": "kp_riverfront_leisure",
        "interior": "bath",
        "width": 14, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["물놀이장", "목욕관", "실내수영장", "워터파크", "대동강", "waterpark", "bathhouse", "leisure", "riverside"],
        "stamps": st,
    })

    # 9. Neoclassical Riverside Promenade Cafe (8x7)
    st = []
    add_sloped_roof(st, "kp_roof_green", 0, 0, 8, 2)
    add_walls(st, "kp_wall_cream", 0, 2, 8, 5, ground_y=6)
    put(st, "kp_win_monument_arch", 1, 2)
    put(st, "kp_prop_mosaic_2x1", 3, 2)
    put(st, "kp_win_monument_arch", 6, 2)
    put_row(st, "kp_win_monument_arch", [1, 2, 3, 4, 5, 6], 3)
    put_row(st, "kp_win_casement_lit", [1, 6], 4)
    put(st, "kp_sign_shop_blue_2x1", 3, 4)
    put(st, "kp_awning_red_2x1", 1, 5)
    put(st, "kp_awning_teal_2x1", 5, 5)
    put(st, "kp_win_shop_2x1", 1, 6)
    put(st, "kp_door_shop_2x1", 3, 6)
    put(st, "kp_win_shop_2x1", 5, 6)
    buildings.append({
        "id": "m070_kp_promenade_cafe",
        "nameKo": "강변 산책로 신고전 카페",
        "nameEn": "Neoclassical Riverside Promenade Cafe",
        "category": "commercial",
        "style": "kp_riverfront_cafe",
        "interior": "cafe",
        "width": 8, "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["강변카페", "산책로", "신고전카페", "찻집", "대동강", "promenade", "cafe", "neoclassical", "riverside"],
        "stamps": st,
    })

    # 10. Stepped-Pyramid Modern Futurist Landmark Tower (13x14)
    st = []
    # Dramatic 4-tier tapering pyramid silhouette (13 -> 11 -> 9 -> 5) crowned by futurist pyramid apex
    add_deck(st, "gl_deck_steel", 0, 10, 13, 2)
    add_walls(st, "kp_wall_panel", 0, 12, 13, 2, ground_y=13)
    add_deck(st, "gl_deck_steel", 1, 7, 11, 2)
    add_walls(st, "gl_wall_glass_dubai", 1, 9, 11, 2, ground_y=13)
    add_deck(st, "gl_deck_steel", 2, 4, 9, 2)
    add_walls(st, "gl_wall_glass_dubai", 2, 6, 9, 2, ground_y=13)
    add_deck(st, "gl_deck_steel", 4, 0, 5, 3)
    add_walls(st, "gl_wall_glass_dubai", 4, 3, 5, 2, ground_y=13)
    # Iconic 3x2 triangular futurist pyramid crown grounded on summit deck (x=5..7, y=0..1)
    put(st, "m070_prop_pyramid_crown_3x2", 5, 0)
    # Tiered curtain-wall ribbon fenestration
    put_row(st, "gl_win_ribbon", [5, 6, 7], 3)
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6, 7, 8, 9], 6)
    put_row(st, "gl_win_ribbon", [2, 3, 4, 5, 6, 7, 8, 9, 10], 9)
    # Grounded monumental podium lobby
    put_row(st, "kp_win_ribbon", [1, 2, 3, 9, 10, 11], 12)
    put(st, "m070_prop_river_mosaic_3x1", 5, 12)
    put(st, "gl_win_shop_2x1", 1, 13)
    put(st, "gl_door_terminal_2x1", 4, 13)
    put(st, "gl_door_terminal_2x1", 7, 13)
    put(st, "gl_win_shop_2x1", 10, 13)
    buildings.append({
        "id": "m070_kp_futurist_pyramid_tower",
        "nameKo": "계단식 피라미드 미래형 랜드마크 타워",
        "nameEn": "Stepped-Pyramid Modern Futurist Landmark Tower",
        "category": "landmark",
        "style": "kp_futurist_pyramid",
        "interior": "hotel",
        "width": 13, "height": 14,
        "doorEvents": [
            {"x": 4, "y": 13, "w": 2, "h": 1},
            {"x": 7, "y": 13, "w": 2, "h": 1},
        ],
        "tags": ["피라미드타워", "미래형", "초고층", "평양스카이라인", "랜드마크", "pyramid", "futurist", "tower", "landmark"],
        "stamps": st,
    })

    # 11. Monumental Symmetry Forum Building (15x11)
    st = []
    add_deck(st, "kp_deck_cream", 0, 3, 15, 2)
    add_walls(st, "kp_wall_cream", 0, 5, 15, 6, ground_y=10)
    add_deck(st, "kp_deck_cream", 3, 0, 9, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 9, 8, ground_y=10)
    # Summit spire & flanking skylights grounded on upper & wing decks
    put(st, "kp_prop_spire_2x2", 6, 0)
    put(st, "gl_prop_skylight_2x1", 4, 1)
    put(st, "gl_prop_skylight_2x1", 9, 1)
    put(st, "kp_prop_solar_2x1", 1, 3)
    put(st, "kp_prop_solar_2x1", 12, 3)
    # Formal symmetrical neoclassical colonnade elevations
    put(st, "kp_win_monument_arch", 4, 3)
    put(st, "m070_prop_colonnade_portico_3x1", 6, 3)
    put(st, "kp_win_monument_arch", 10, 3)
    for ry in (4, 5, 6, 7):
        put_row(st, "kp_win_monument_arch", [4, 5, 6, 7, 8, 9, 10], ry)
    for ry in (5, 6, 7, 8):
        put_row(st, "kp_win_monument_arch", [1, 2, 12, 13], ry)
    put_row(st, "kp_win_casement_lit", [4, 5, 9, 10], 8)
    put(st, "kp_prop_mosaic_2x1", 6, 8)
    put(st, "kp_sign_civic_red_2x1", 6, 9)
    put(st, "kp_door_colonnade_2x1", 1, 10)
    put(st, "kp_win_monument_arch", 4, 10)
    put(st, "m070_door_monument_arch_2x1", 6, 10)
    put(st, "kp_win_monument_arch", 10, 10)
    put(st, "kp_door_colonnade_2x1", 12, 10)
    buildings.append({
        "id": "m070_kp_symmetry_forum_hall",
        "nameKo": "대칭 기념 포럼 의사당",
        "nameEn": "Monumental Symmetry Forum Building",
        "category": "civic",
        "style": "kp_monument_forum",
        "interior": "hall",
        "width": 15, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["포럼", "의사당", "대칭건물", "열주", "광장청사", "forum", "symmetry", "monumental", "civic"],
        "stamps": st,
    })

    # 12. Granite Memorial Museum Pavilion (11x9)
    st = []
    # Double-tiered charcoal-grey traditional giwa palace roof over carved granite museum halls
    add_sloped_roof(st, "kp_roof_giwa", 0, 3, 11, 2)
    add_walls(st, "kp_wall_cream", 0, 5, 11, 4, ground_y=8)
    add_sloped_roof(st, "kp_roof_giwa", 2, 0, 7, 2)
    add_walls(st, "kp_wall_cream", 2, 2, 7, 7, ground_y=8)
    # Upper cornice portico + dignified arched exhibition halls
    put(st, "kp_win_monument_arch", 3, 2)
    put(st, "m070_prop_colonnade_portico_3x1", 4, 2)
    put(st, "kp_win_monument_arch", 7, 2)
    put_row(st, "kp_win_monument_arch", [3, 4, 5, 6, 7], 4)
    put_row(st, "kp_win_monument_arch", [1, 3, 4, 5, 6, 7, 9], 5)
    put_row(st, "kp_win_casement_lit", [1, 3, 7, 9], 6)
    put(st, "kp_prop_mosaic_2x1", 4, 6)
    put(st, "kp_sign_civic_red_2x1", 4, 7)
    put(st, "kp_win_monument_arch", 1, 8)
    put(st, "m070_door_monument_arch_2x1", 4, 8)
    put(st, "kp_win_monument_arch", 9, 8)
    buildings.append({
        "id": "m070_kp_granite_museum_pavilion",
        "nameKo": "화강암 기념 박물관",
        "nameEn": "Granite Memorial Museum Pavilion",
        "category": "cultural",
        "style": "kp_giwa_monument",
        "interior": "museum",
        "width": 11, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["박물관", "기념관", "화강암", "기와지붕", "전시관", "granite", "memorial", "museum", "pavilion"],
        "stamps": st,
    })

    # 13. Riverside Boat-Cruise Terminal Hall (12x8)
    st = []
    add_deck(st, "kp_deck_teal", 0, 2, 12, 2)
    add_walls(st, "kp_wall_mint", 0, 4, 12, 4, ground_y=7)
    add_sloped_roof(st, "gl_roof_steel", 2, 0, 8, 2)
    add_walls(st, "gl_wall_glass_dubai", 2, 2, 8, 6, ground_y=7)
    # Marine antenna & deck vent on solid side terraces
    put(st, "kp_prop_antenna", 0, 2)
    put(st, "kp_prop_hvac", 11, 2)
    # Panoramic river-cruise boarding concourse
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6, 7, 8], 2)
    put_row(st, "gl_win_ribbon", [3, 4, 7, 8], 3)
    put(st, "kp_prop_mosaic_2x1", 5, 3)
    put_row(st, "kp_win_balc_sym", [1, 10], 4)
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6, 7, 8], 4)
    put_row(st, "kp_win_casement_lit", [1, 10], 5)
    put(st, "kp_sign_shop_blue_2x1", 5, 5)
    put(st, "gl_awning_blue_2x1", 2, 6)
    put(st, "gl_awning_blue_2x1", 8, 6)
    put(st, "kp_win_monument_arch", 1, 7)
    put(st, "gl_door_terminal_2x1", 2, 7)
    put(st, "gl_win_shop_2x1", 5, 7)
    put(st, "gl_door_terminal_2x1", 8, 7)
    put(st, "kp_win_monument_arch", 10, 7)
    buildings.append({
        "id": "m070_kp_river_cruise_terminal",
        "nameKo": "대동강 유람선 터미널",
        "nameEn": "Riverside Boat-Cruise Terminal Hall",
        "category": "transit",
        "style": "kp_riverfront_transit",
        "interior": "station",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["유람선", "선착장", "대동강", "터미널", "강변역", "boat-cruise", "river-terminal", "ferry", "transit"],
        "stamps": st,
    })

    # 14. Hillside Terraced Belvedere Pavilion (9x10)
    st = []
    # 3-tier terraced stone pavilion stepping up a hillside (9 -> 7 -> 5) with domed belvedere cupola
    add_deck(st, "kp_deck_cream", 0, 6, 9, 2)
    add_walls(st, "kp_wall_cream", 0, 8, 9, 2, ground_y=9)
    add_deck(st, "kp_deck_cream", 1, 3, 7, 2)
    add_walls(st, "kp_wall_cream", 1, 5, 7, 2, ground_y=9)
    add_deck(st, "kp_deck_teal", 2, 0, 5, 2)
    add_walls(st, "kp_wall_mint", 2, 2, 5, 2, ground_y=9)
    # Summit jade-domed belvedere cupola grounded on top terrace (x=3..4, y=0..1)
    put(st, "m070_prop_belvedere_cupola_2x2", 3, 0)
    # Stepped panoramic belvedere arches
    put_row(st, "kp_win_monument_arch", [3, 4, 5], 2)
    put_row(st, "kp_win_monument_arch", [2, 3, 4, 5, 6], 5)
    put_row(st, "kp_win_balc_sym", [1, 2, 6, 7], 8)
    put(st, "kp_prop_mosaic_2x1", 3, 8)
    put(st, "kp_win_monument_arch", 1, 9)
    put(st, "m070_door_monument_arch_2x1", 3, 9)
    put(st, "kp_win_monument_arch", 7, 9)
    buildings.append({
        "id": "m070_kp_hillside_belvedere",
        "nameKo": "언덕 계단식 전망 정자관",
        "nameEn": "Hillside Terraced Belvedere Pavilion",
        "category": "landmark",
        "style": "kp_hillside_belvedere",
        "interior": "hall",
        "width": 9, "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}],
        "tags": ["전망대", "정자관", "언덕", "계단식", "벨베데레", "hillside", "terraced", "belvedere", "pavilion"],
        "stamps": st,
    })

    # 15. Grand Avenue Symphony & Banquet Hall (14x11)
    st = []
    # Grand double-tiered glazed jade-green palace roof over warm coral-and-cream concert hall
    add_sloped_roof(st, "kp_roof_green", 0, 3, 14, 2)
    add_walls(st, "kp_wall_coral", 0, 5, 14, 6, ground_y=10)
    add_sloped_roof(st, "kp_roof_green", 3, 0, 8, 3)
    add_walls(st, "kp_wall_cream", 3, 3, 8, 8, ground_y=10)
    # Central symphony hall portico & illuminated concert facade
    put(st, "kp_win_monument_arch", 4, 3)
    put(st, "m070_prop_colonnade_portico_3x1", 5, 3)
    put_row(st, "kp_win_monument_arch", [8, 9], 3)
    for ry in (4, 5, 6):
        put_row(st, "kp_win_monument_arch", [4, 5, 6, 7, 8, 9], ry)
    for ry in (5, 6, 7):
        put_row(st, "kp_win_balc_sym", [1, 2, 11, 12], ry)
    put_row(st, "kp_win_casement_lit", [4, 5, 8, 9], 7)
    put(st, "kp_prop_mosaic_2x1", 6, 7)
    put_row(st, "kp_win_casement_lit", [1, 2, 11, 12], 8)
    put(st, "kp_sign_civic_red_2x1", 6, 8)
    put(st, "kp_awning_red_2x1", 1, 9)
    put(st, "kp_awning_red_2x1", 11, 9)
    put(st, "kp_door_colonnade_2x1", 1, 10)
    put(st, "kp_win_monument_arch", 4, 10)
    put(st, "m070_door_monument_arch_2x1", 6, 10)
    put(st, "kp_win_monument_arch", 9, 10)
    put(st, "kp_door_colonnade_2x1", 11, 10)
    buildings.append({
        "id": "m070_kp_avenue_symphony_hall",
        "nameKo": "대로 교향악·연회관",
        "nameEn": "Grand Avenue Symphony & Banquet Hall",
        "category": "cultural",
        "style": "kp_palace_symphony",
        "interior": "theater",
        "width": 14, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["교향악당", "연회관", "극장", "음악당", "청기와", "symphony", "banquet", "concert-hall", "theater"],
        "stamps": st,
    })

    # 16. Pastel-Coral Riverside Wellness Center (10x9)
    st = []
    add_deck(st, "kp_deck_cream", 0, 2, 10, 2)
    add_walls(st, "kp_wall_coral", 0, 4, 10, 5, ground_y=8)
    add_deck(st, "kp_deck_teal", 2, 0, 6, 2)
    add_walls(st, "kp_wall_coral", 2, 2, 6, 7, ground_y=8)
    # Grounded rooftop penthouse & solar arrays on solid decks
    put(st, "kp_prop_penthouse_2x2", 4, 0)
    put(st, "kp_prop_solar_2x1", 0, 2)
    put(st, "kp_prop_solar_2x1", 8, 2)
    # Pastel coral facade with crisp symmetrical balconies & mosaic frieze
    put_row(st, "kp_win_balc_sym", [3, 4, 5, 6], 2)
    put_row(st, "kp_win_balc_sym", [3, 6], 4)
    put(st, "kp_prop_mosaic_2x1", 4, 4)
    put_row(st, "kp_win_balc_sym", [1, 8], 5)
    put_row(st, "kp_win_ribbon", [3, 4, 5, 6], 5)
    put_row(st, "kp_win_casement_lit", [1, 3, 6, 8], 6)
    put(st, "kp_sign_shop_blue_2x1", 4, 6)
    put(st, "kp_awning_red_2x1", 1, 7)
    put(st, "kp_awning_teal_2x1", 7, 7)
    put(st, "kp_door_apt_2x1", 1, 8)
    put(st, "kp_win_shop_2x1", 4, 8)
    put(st, "kp_door_shop_2x1", 7, 8)
    buildings.append({
        "id": "m070_kp_coral_wellness_center",
        "nameKo": "산호빛 강변 건강문화센터",
        "nameEn": "Pastel-Coral Riverside Wellness Center",
        "category": "civic",
        "style": "kp_pastel_coral",
        "interior": "clinic",
        "width": 10, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["산호빛", "건강센터", "문화센터", "강변", "파스텔", "pastel-coral", "wellness", "riverside", "clinic"],
        "stamps": st,
    })

    # 17. Ceremonial Plaza Tribune Hall (15x8)
    st = []
    # Broad low authoritative stone grandstand & raised central ceremonial rostrum
    add_deck(st, "kp_deck_cream", 0, 2, 15, 2)
    add_walls(st, "kp_wall_cream", 0, 4, 15, 4, ground_y=7)
    add_deck(st, "kp_deck_cream", 4, 0, 7, 2)
    add_walls(st, "gl_wall_civic_white", 4, 2, 7, 6, ground_y=7)
    # Summit obelisk spire grounded on central rostrum deck + flank skylights
    put(st, "m070_prop_granite_obelisk_2x2", 6, 0)
    put(st, "gl_prop_skylight_2x1", 1, 2)
    put(st, "gl_prop_skylight_2x1", 12, 2)
    # Symmetrical rostrum entablature portico & grand plaza viewing colonnade
    put(st, "kp_win_monument_arch", 5, 2)
    put(st, "m070_prop_colonnade_portico_3x1", 6, 2)
    put(st, "kp_win_monument_arch", 9, 2)
    put_row(st, "kp_win_monument_arch", [5, 6, 7, 8, 9], 3)
    put_row(st, "kp_win_monument_arch", [1, 2, 3, 11, 12, 13], 4)
    put_row(st, "kp_win_monument_arch", [5, 6, 7, 8, 9], 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 3, 11, 12, 13], 5)
    put(st, "m070_prop_river_mosaic_3x1", 6, 5)
    put(st, "kp_sign_civic_red_2x1", 6, 6)
    put(st, "kp_door_colonnade_2x1", 1, 7)
    put(st, "m070_door_monument_arch_2x1", 6, 7)
    put(st, "kp_door_colonnade_2x1", 12, 7)
    buildings.append({
        "id": "m070_kp_plaza_tribune_hall",
        "nameKo": "대광장 의전 단상관",
        "nameEn": "Ceremonial Plaza Tribune Hall",
        "category": "civic",
        "style": "kp_plaza_tribune",
        "interior": "hall",
        "width": 15, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 12, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["대광장", "단상관", "의전단상", "열주", "광장", "ceremonial", "plaza", "tribune", "grandstand"],
        "stamps": st,
    })

    # 18. Modern Glass-and-Granite Innovation Tower (11x14)
    st = []
    # Cream-granite 11-wide base podium + 9-wide glass-and-mint innovation shaft + 7-wide steel summit deck
    add_deck(st, "kp_deck_cream", 0, 9, 11, 2)
    add_walls(st, "kp_wall_cream", 0, 11, 11, 3, ground_y=13)
    add_deck(st, "gl_deck_steel", 1, 3, 9, 2)
    add_walls(st, "gl_wall_glass_dubai", 1, 5, 9, 9, ground_y=13)
    add_deck(st, "gl_deck_steel", 2, 0, 7, 2)
    add_walls(st, "kp_wall_mint", 2, 2, 7, 2, ground_y=13)
    # Futurist pyramid apex centered & grounded cleanly on summit deck (x=4..6, y=0..1)
    put(st, "m070_prop_pyramid_crown_3x2", 4, 0)
    put(st, "gl_prop_sat_dish", 1, 3)
    put(st, "gl_prop_antenna", 9, 3)
    # Modern high-tech curtain-wall & ribbon windows
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6, 7], 2)
    for ry in (5, 6, 7, 8, 9, 10):
        put_row(st, "gl_win_ribbon" if ry % 2 == 1 else "kp_win_ribbon", [2, 3, 4, 5, 6, 7, 8], ry)
    put_row(st, "kp_win_monument_arch", [1, 2, 8, 9], 11)
    put(st, "m070_prop_river_mosaic_3x1", 4, 11)
    put(st, "gl_awning_blue_2x1", 4, 12)
    put(st, "gl_win_shop_2x1", 1, 13)
    put(st, "gl_door_terminal_2x1", 4, 13)
    put(st, "gl_win_shop_2x1", 8, 13)
    buildings.append({
        "id": "m070_kp_glass_granite_tower",
        "nameKo": "유리·화강암 미래과학타워",
        "nameEn": "Modern Glass-and-Granite Innovation Tower",
        "category": "office",
        "style": "kp_modern_innovation",
        "interior": "office",
        "width": 11, "height": 14,
        "doorEvents": [{"x": 4, "y": 13, "w": 2, "h": 1}],
        "tags": ["미래과학", "유리타워", "화강암", "혁신타워", "오피스", "glass-granite", "innovation", "tower", "office"],
        "stamps": st,
    })

    # 19. Twin-Spire Avenue Gateway Building (15x12)
    st = []
    # Monumental central cream-granite bridge hall (x=3..11) flanked by twin 4-wide mint spire towers (x=0..3, x=11..14)
    add_deck(st, "kp_deck_cream", 3, 4, 9, 2)
    add_walls(st, "kp_wall_cream", 3, 6, 9, 6, ground_y=11)
    add_deck(st, "kp_deck_teal", 0, 0, 4, 2)
    add_walls(st, "kp_wall_mint", 0, 2, 4, 10, ground_y=11)
    add_deck(st, "kp_deck_teal", 11, 0, 4, 2)
    add_walls(st, "kp_wall_mint", 11, 2, 4, 10, ground_y=11)
    # Twin symmetrical rooftop spires grounded on left & right tower decks
    put(st, "kp_prop_spire_2x2", 1, 0)
    put(st, "kp_prop_spire_2x2", 12, 0)
    # Grounded central bridge rooftop skylights
    put(st, "gl_prop_skylight_2x1", 6, 4)
    # Flanking twin tower symmetrical balcony & lit casement columns
    for ry in (2, 3, 4, 5, 6, 7, 8, 9):
        wpart = "kp_win_balc_sym" if ry % 2 == 0 else "kp_win_casement_lit"
        put_row(st, wpart, [1, 2, 12, 13], ry)
    # Central ceremonial bridge portico (dead center x=6..8) & arched arcade
    put_row(st, "kp_win_monument_arch", [4, 5, 9, 10], 6)
    put(st, "m070_prop_colonnade_portico_3x1", 6, 6)
    for ry in (7, 8):
        put_row(st, "kp_win_monument_arch", [4, 5, 6, 7, 8, 9, 10], ry)
    put_row(st, "kp_win_casement_lit", [4, 5, 9, 10], 9)
    put(st, "m070_prop_river_mosaic_3x1", 6, 9)
    put(st, "kp_sign_civic_red_2x1", 6, 10)
    put(st, "kp_door_apt_2x1", 1, 11)
    put(st, "kp_win_monument_arch", 4, 11)
    put(st, "m070_door_monument_arch_2x1", 6, 11)
    put(st, "kp_win_monument_arch", 10, 11)
    put(st, "kp_door_apt_2x1", 12, 11)
    buildings.append({
        "id": "m070_kp_twin_spire_gateway",
        "nameKo": "쌍첨탑 대로 관문관",
        "nameEn": "Twin-Spire Avenue Gateway Building",
        "category": "landmark",
        "style": "kp_twin_spire_gateway",
        "interior": "hall",
        "width": 15, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 12, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["쌍첨탑", "관문", "대로변", "쌍둥이탑", "랜드마크", "twin-spire", "gateway", "avenue", "landmark"],
        "stamps": st,
    })

    # 20. Flagship Pyongyang Riverfront Grand Landmark (16x13)
    st = []
    # Grand 16-wide showpiece: glazed jade-roofed pastel-mint side pavilions + 10-wide civic-white palace core + 6-wide obelisk summit
    add_sloped_roof(st, "kp_roof_green", 0, 5, 16, 2)
    add_walls(st, "kp_wall_mint", 0, 7, 16, 6, ground_y=12)
    add_deck(st, "kp_deck_cream", 3, 2, 10, 2)
    add_walls(st, "gl_wall_civic_white", 3, 4, 10, 9, ground_y=12)
    add_deck(st, "kp_deck_teal", 5, 0, 6, 2)
    add_walls(st, "kp_wall_cream", 5, 2, 6, 3, ground_y=12)
    # Crowned with monumental granite obelisk grounded on top deck (x=7..8, y=0..1) + flanking cream-deck skylights
    put(st, "m070_prop_granite_obelisk_2x2", 7, 0)
    put(st, "gl_prop_skylight_2x1", 3, 2)
    put(st, "gl_prop_skylight_2x1", 11, 2)
    # Symmetrical upper crown arched gallery & mosaic frieze
    put_row(st, "kp_win_monument_arch", [6, 7, 8, 9], 3)
    # Central civic palace monumental arches & centered mosaic frieze
    for ry in (5, 6):
        put_row(st, "kp_win_monument_arch", [4, 5, 6, 7, 8, 9, 10, 11], ry)
    put_row(st, "kp_win_monument_arch", [4, 5, 6, 9, 10, 11], 7)
    put(st, "kp_prop_mosaic_2x1", 7, 7)
    for ry in (7, 8, 9, 10):
        put_row(st, "kp_win_balc_sym" if ry % 2 == 1 else "kp_win_casement_lit", [1, 2, 13, 14], ry)
    for ry in (8, 9):
        put_row(st, "kp_win_monument_arch", [4, 5, 6, 7, 8, 9, 10, 11], ry)
    put_row(st, "kp_win_casement_lit", [4, 5, 10, 11], 10)
    put(st, "kp_prop_mosaic_2x1", 7, 10)
    put(st, "kp_awning_teal_2x1", 1, 11)
    put(st, "kp_sign_civic_red_2x1", 7, 11)
    put(st, "kp_awning_teal_2x1", 13, 11)
    put(st, "kp_door_colonnade_2x1", 1, 12)
    put(st, "kp_win_shop_2x1", 4, 12)
    put(st, "m070_door_monument_arch_2x1", 7, 12)
    put(st, "kp_win_shop_2x1", 10, 12)
    put(st, "kp_door_colonnade_2x1", 13, 12)
    buildings.append({
        "id": "m070_kp_riverfront_grand_landmark",
        "nameKo": "평양 대동강변 대표 랜드마크",
        "nameEn": "Flagship Pyongyang Riverfront Grand Landmark",
        "category": "landmark",
        "style": "kp_flagship_landmark",
        "interior": "hall",
        "width": 16, "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 7, "y": 12, "w": 2, "h": 1},
            {"x": 13, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["평양", "대동강", "대표랜드마크", "기념궁전", "열주관", "flagship", "riverfront", "grand-landmark", "pyongyang"],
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
