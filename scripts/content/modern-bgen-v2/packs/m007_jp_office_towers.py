"""Global Modern 2,000 Pack `m007_jp_office_towers` — Japan Tokyo Office & Commercial Towers (20 buildings).

Generates 6 bespoke Tokyo Marunouchi/Shinjuku/Ginza modular architectural parts (`m007_*`) into
`tiledata/modern-city/global2000/packs/m007_jp_office_towers/parts/`, then compiles, verifies,
and renders 20 distinct Tokyo office & commercial towers using `building_gen.modern2000_lib`.

Strict guarantees:
- Locked `fable-city.json` palette: pv=0, av=0, #000000=0px, pixelDiff=0.
- >= 2 roof rows on every massing volume; all rooftop props grounded strictly on solid roof cells.
- Zero floating parts (8-connected component check), zero opening overlaps, flush bottom-row `doorEvents`.
- Zero real brand logos.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m007_jp_office_towers.py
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

PACK_ID = "m007_jp_office_towers"
PACK_CODE = "m007"
REGION = "jp"
PACK_TITLE = "일본 도쿄 오피스·백화점 20종"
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
    """Assert opaque pixels of a bespoke part form a single 8-connected component."""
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
# 6 Bespoke Tokyo Marunouchi/Shinjuku/Ginza Parts (`m007_*`)
# ---------------------------------------------------------------------------

def _make_door_revolving_3x1() -> Image.Image:
    """48x16 Grand Marunouchi/Shinjuku corporate skyscraper revolving-door lobby entrance."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out, st_dk, st_lo, st_mid, st_hi, st_top = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("steel", 6)
    )
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    sn_lo, sn_hi = rc("stone", 2), rc("stone", 5)

    # Full-width outer architectural portal surround
    _fill(im, 1, 0, 47, 16, st_out)

    # Cantilevered brushed steel & granite marquee canopy (y=0..4)
    _fill(im, 2, 1, 46, 2, cw_hi)      # crisp sunlit top bezel
    _fill(im, 2, 2, 46, 3, st_hi)      # brushed stainless fascia
    _fill(im, 2, 3, 46, 4, st_dk)      # canopy soffit shadow
    # Recessed warm soffit downlights
    for lx in (6, 12, 20, 24, 28, 36, 42):
        _set(im, lx, 3, yl_hi)

    # Flanking automatic glass doors (x=3..14 and x=34..45, y=4..14)
    for bx0, bx1 in ((3, 14), (34, 45)):
        _fill(im, bx0, 4, bx1, 14, st_lo)
        _fill(im, bx0 + 1, 5, bx1 - 1, 13, gl_mid)
        _fill(im, bx0 + 1, 5, bx1 - 1, 7, gl_dk)
        # Warm interior lobby glow near lower half
        _fill(im, bx0 + 2, 9, bx1 - 2, 12, cr_lo)
        _fill(im, bx0 + 3, 10, bx1 - 3, 11, cr_mid)
        # Center sliding seam + handles
        mid = (bx0 + bx1) // 2
        _fill(im, mid, 5, mid + 1, 13, st_dk)
        _set(im, mid - 1, 9, st_top)
        _set(im, mid + 1, 9, st_top)
        # Diagonal sky reflection
        for k in range(3):
            _set(im, bx0 + 2 + k, 8 - k, gl_hi)
        _set(im, bx0 + 4, 5, gl_top)

    # Center stainless-steel curved revolving door drum (x=15..33, y=4..14)
    _fill(im, 15, 4, 33, 14, st_mid)
    _fill(im, 16, 4, 32, 5, cw_hi)     # curved drum header rim
    _fill(im, 16, 5, 32, 13, gl_dk)
    # Left & right curved glass wings
    _fill(im, 17, 6, 23, 13, gl_mid)
    _fill(im, 25, 6, 31, 13, gl_mid)
    # Warm lobby interior behind revolving blades
    _fill(im, 18, 8, 22, 12, cr_mid)
    _fill(im, 26, 8, 30, 12, cr_mid)
    _fill(im, 19, 9, 21, 11, cr_hi)
    _fill(im, 27, 9, 29, 11, cr_hi)
    # Angled specular reflections on drum glass
    for k in range(4):
        _set(im, 17 + k, 10 - k, gl_hi)
        _set(im, 26 + k, 10 - k, gl_hi)
    _set(im, 18, 6, gl_top)
    _set(im, 29, 6, gl_top)
    # Center brass-accented steel pivot spindle (x=23..25)
    _fill(im, 23, 5, 25, 13, st_hi)
    _fill(im, 23, 6, 24, 12, yl_mid)
    _set(im, 23, 7, yl_hi)
    _set(im, 23, 10, yl_hi)
    # Push bars across revolving wings
    _fill(im, 17, 9, 23, 10, st_top)
    _fill(im, 25, 9, 31, 10, st_top)

    # Flush granite threshold & dark recessed lobby mat (y=14..15)
    _fill(im, 1, 14, 47, 15, sn_hi)
    _fill(im, 16, 14, 32, 15, rc("asphalt", 2))
    _fill(im, 1, 15, 47, 16, sn_lo)
    return im


def _make_door_dept_marquee_4x1() -> Image.Image:
    """64x16 Grand Ginza department store (Hyakkaten) navy-and-gold marquee entrance."""
    im = Image.new("RGBA", (64, 16), TRANSPARENT)
    st_out, st_dk, st_mid, st_hi = rc("steel", 0), rc("steel", 1), rc("steel", 4), rc("steel", 6)
    nv_dk, nv_mid, nv_hi = rc("navy", 1), rc("navy", 2), rc("navy", 4)
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    or_mid, or_hi = rc("orange", 4), rc("orange", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    sn_lo, sn_mid, sn_hi = rc("stone", 1), rc("stone", 4), rc("stone", 6)

    # Outer dark bronze/steel structural portal
    _fill(im, 1, 0, 63, 16, st_out)

    # Deep navy & brushed gold cantilevered department store marquee (y=0..5)
    _fill(im, 2, 1, 62, 2, yl_hi)      # top gold coping trim
    _fill(im, 2, 2, 62, 4, nv_mid)     # rich navy fascia
    _fill(im, 2, 2, 62, 3, nv_hi)      # subtle upper bevel
    _fill(im, 2, 4, 62, 5, yl_mid)     # lower gold pinstripe
    # Abstract geometric gold centerpiece emblem (zero brand logos)
    _fill(im, 28, 1, 36, 5, nv_dk)
    _fill(im, 29, 2, 35, 4, yl_mid)
    _fill(im, 31, 2, 33, 4, yl_hi)
    # Recessed illuminated marquee soffit line
    _fill(im, 3, 5, 61, 6, cr_mid)
    for lx in range(6, 60, 6):
        _set(im, lx, 5, cr_hi)

    # Flanking luxury boutique showcase vitrines (x=3..14 and x=50..61, y=6..14)
    for vx0, vx1 in ((3, 14), (50, 61)):
        _fill(im, vx0, 6, vx1, 14, nv_dk)
        _fill(im, vx0 + 1, 7, vx1 - 1, 13, or_mid)
        _fill(im, vx0 + 2, 8, vx1 - 2, 12, cr_hi)
        # Subtle boutique mannequin/display silhouette
        cx = (vx0 + vx1) // 2
        _fill(im, cx - 1, 9, cx + 1, 12, rc("red", 3))
        _set(im, cx, 8, yl_hi)
        # Diagonal glass glint
        for k in range(3):
            _set(im, vx0 + 2 + k, 10 - k, gl_top)

    # Twin grand brass-framed double automatic portals (x=16..30 and x=34..48)
    for px0, px1 in ((16, 30), (34, 48)):
        _fill(im, px0, 6, px1, 14, yl_lo)
        _fill(im, px0 + 1, 7, px1 - 1, 13, gl_mid)
        _fill(im, px0 + 1, 7, px1 - 1, 9, gl_dk)
        _fill(im, px0 + 2, 10, px1 - 2, 13, or_hi)
        _fill(im, px0 + 3, 11, px1 - 3, 12, cr_hi)
        mid = (px0 + px1) // 2
        _fill(im, mid, 7, mid + 1, 13, st_dk)
        _fill(im, mid - 1, 9, mid, 12, yl_hi)
        _fill(im, mid + 1, 9, mid + 2, 12, yl_hi)
        for k in range(3):
            _set(im, px0 + 2 + k, 10 - k, gl_hi)

    # Polished center granite pier & flanking pilasters
    for cx0, cx1 in ((14, 16), (30, 34), (48, 50)):
        _fill(im, cx0, 6, cx1, 14, sn_mid)
        _fill(im, cx0, 6, cx0 + 1, 14, sn_hi)
        _fill(im, cx1 - 1, 6, cx1, 14, sn_lo)

    # Flush marble/granite entry step along y=14..15
    _fill(im, 1, 14, 63, 15, sn_hi)
    _fill(im, 16, 14, 30, 15, rc("red", 2))   # crimson welcome runner mat
    _fill(im, 34, 14, 48, 15, rc("red", 2))
    _fill(im, 1, 15, 63, 16, sn_lo)
    return im


def _make_prop_broadcast_mast_2x2() -> Image.Image:
    """32x32 Grounded Tokyo broadcasting center rooftop lattice steel mast & microwave deck."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_dk, st_lo, st_mid, st_hi, st_top = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("steel", 6)
    )
    cn_lo, cn_mid, cn_hi, cn_top = rc("concrete", 2), rc("concrete", 4), rc("concrete", 5), rc("concrete", 6)
    rd_lo, rd_mid, rd_hi = rc("red", 2), rc("red", 4), rc("red", 5)
    wh_lo, wh_mid, wh_hi = rc("white", 3), rc("white", 5), rc("white", 6)
    or_hi = rc("orange", 5)

    # Heavy bolted concrete rooftop equipment plinth (x=4..28, y=23..31) — grounded cleanly on deck
    _fill(im, 4, 23, 28, 31, st_out)
    _fill(im, 5, 24, 27, 26, cn_top)    # sunlit top slab of plinth
    _fill(im, 5, 26, 27, 30, cn_mid)    # front face of plinth
    _fill(im, 5, 29, 27, 30, cn_lo)     # lower plinth bevel
    _fill(im, 3, 30, 29, 31, st_dk)     # grounded base cast shadow lip
    # Equipment cabinet louvered vents on plinth face
    for vx in (7, 13, 20):
        _fill(im, vx, 26, vx + 4, 29, st_dk)
        _fill(im, vx + 1, 27, vx + 3, 28, st_mid)

    # Tapered steel lattice legs rising from plinth (y=12..24)
    for step, y in enumerate(range(23, 11, -1)):
        inset = step // 3
        lx = 8 + inset
        rx = 23 - inset
        _fill(im, lx, y, lx + 2, y + 1, st_out)
        _set(im, lx + 1, y, st_hi)
        _fill(im, rx - 1, y, rx + 1, y + 1, st_out)
        _set(im, rx - 1, y, st_mid)
        # Horizontal tie-beams every 4px
        if y in (12, 16, 20):
            _fill(im, lx, y, rx + 1, y + 1, st_hi)
            _fill(im, lx + 1, y + 1, rx, y + 2, st_dk)
        else:
            # Diagonal lattice X-struts (connected cleanly to legs & center)
            dx1 = lx + 1 + ((23 - y) % max(1, (rx - lx - 2)))
            dx2 = rx - 1 - ((23 - y) % max(1, (rx - lx - 2)))
            _set(im, dx1, y, st_mid)
            _set(im, dx2, y, st_lo)
    # Center vertical cable riser conduit (guarantees crisp single-component spine)
    _fill(im, 15, 11, 17, 25, st_dk)
    _fill(im, 15, 11, 16, 24, st_hi)

    # Upper microwave relay platform & twin parabolic drums (y=10..15)
    _fill(im, 8, 12, 24, 15, st_out)
    _fill(im, 9, 13, 23, 14, st_top)
    # Left & right white microwave relay drums
    for dx0 in (7, 21):
        _fill(im, dx0, 10, dx0 + 4, 14, st_out)
        _fill(im, dx0 + 1, 11, dx0 + 3, 13, wh_hi)
        _set(im, dx0 + 2, 12, wh_lo)

    # Red-and-white aviation-striped broadcast antenna spire (x=15..17, y=1..12)
    _fill(im, 14, 7, 18, 12, st_out)
    _fill(im, 15, 2, 17, 12, wh_hi)
    # Alternating aviation red/white bands
    for ry in (3, 4, 7, 8, 10, 11):
        _fill(im, 15, ry, 17, ry + 1, rd_mid)
        _set(im, 15, ry, rd_hi)
    # Horizontal dipole broadcast arms at y=5 and y=8
    _fill(im, 11, 5, 21, 6, st_hi)
    _fill(im, 12, 8, 20, 9, st_hi)
    _set(im, 11, 5, st_out)
    _set(im, 20, 5, st_out)
    # Glowing top aviation beacon at y=0..2
    _fill(im, 15, 0, 17, 2, rd_lo)
    _set(im, 15, 0, rd_hi)
    _set(im, 16, 1, or_hi)
    return im


def _make_prop_dept_clock_2x1() -> Image.Image:
    """32x16 Ginza/Marunouchi architectural bronze & gold facade clock frieze."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_dk = rc("steel", 0), rc("steel", 1)
    sn_lo, sn_mid, sn_hi = rc("stone", 1), rc("stone", 4), rc("stone", 6)
    nv_dk, nv_mid = rc("navy", 0), rc("navy", 1)
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)

    # Sculpted stone & bronze architectural frieze plaque (x=1..31, y=1..15)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, nv_mid)
    _fill(im, 2, 3, 30, 4, yl_mid)     # upper bronze cornice
    _fill(im, 2, 12, 30, 13, yl_lo)    # lower bronze sill
    _fill(im, 1, 14, 31, 15, st_dk)    # facade cast shadow

    # Flanking classical fluted pilasters & gold laurel accents
    for px0 in (3, 25):
        _fill(im, px0, 4, px0 + 4, 12, sn_mid)
        _fill(im, px0, 4, px0 + 1, 12, sn_hi)
        _fill(im, px0 + 3, 4, px0 + 4, 12, sn_lo)
        _fill(im, px0 + 1, 6, px0 + 3, 10, yl_mid)
        _set(im, px0 + 1, 6, yl_hi)

    # Circular gold clock bezel & glowing ivory dial (x=10..22, y=1..14)
    _fill(im, 11, 1, 21, 14, st_out)
    _fill(im, 10, 3, 22, 12, st_out)
    _fill(im, 12, 2, 20, 13, yl_mid)
    _fill(im, 11, 3, 21, 12, yl_mid)
    _fill(im, 12, 2, 20, 3, yl_hi)     # top-left bezel sheen
    _fill(im, 11, 3, 12, 9, yl_hi)
    # Ivory clock dial
    _fill(im, 13, 3, 19, 12, cr_mid)
    _fill(im, 12, 4, 20, 11, cr_mid)
    _fill(im, 13, 4, 18, 9, cr_hi)
    # 12/3/6/9 hour ticks + crisp 10:10 clock hands
    _set(im, 16, 4, nv_dk)
    _set(im, 16, 10, nv_dk)
    _set(im, 13, 7, nv_dk)
    _set(im, 19, 7, nv_dk)
    # Center hub & hands (10:10 classic display)
    _set(im, 16, 7, yl_lo)
    _set(im, 15, 6, nv_dk)
    _set(im, 14, 5, nv_dk)
    _set(im, 17, 6, nv_dk)
    _set(im, 18, 5, nv_dk)
    return im


def _make_prop_rooftop_crown_3x1() -> Image.Image:
    """48x16 Shinjuku/Marunouchi corporate skyscraper rooftop architectural louver crown."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out, st_dk, st_lo, st_mid, st_hi, st_top = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("steel", 6)
    )
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    nv_dk, nv_mid = rc("navy", 0), rc("navy", 2)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Outer architectural louver screen housing (x=2..46, y=1..14)
    _fill(im, 2, 1, 46, 14, st_out)
    _fill(im, 3, 2, 45, 3, cw_hi)      # sunlit top crown rail
    _fill(im, 3, 3, 45, 13, st_lo)

    # Horizontal brushed-aluminum architectural louvers across wings
    for y in (4, 6, 8, 10):
        _fill(im, 4, y, 44, y + 1, st_hi)
        _fill(im, 4, y + 1, 44, y + 2, st_dk)
    # Vertical structural mullions
    for mx in (3, 11, 36, 44):
        _fill(im, mx, 3, mx + 1, 13, cw_mid)

    # Center illuminated corporate crown fascia (x=13..35, y=3..12) — abstract geometric bars only
    _fill(im, 13, 3, 35, 12, st_out)
    _fill(im, 14, 4, 34, 11, nv_mid)
    _fill(im, 14, 4, 34, 5, cw_hi)     # top illumination bar
    _fill(im, 14, 10, 34, 11, nv_dk)
    # Abstract geometric emblem bars (cyan + gold corporate accent, zero logos)
    _fill(im, 16, 6, 20, 9, tl_mid)
    _fill(im, 16, 6, 19, 7, tl_hi)
    _fill(im, 21, 6, 32, 7, cw_hi)
    _fill(im, 21, 8, 29, 9, yl_mid)
    _set(im, 21, 8, yl_hi)

    # Grounded steel mounting plinth & rooftop cast shadow along bottom (y=13..15)
    _fill(im, 2, 13, 46, 15, st_dk)
    for px in (4, 13, 23, 33, 42):
        _fill(im, px, 13, px + 2, 15, st_mid)
    _fill(im, 1, 15, 47, 16, st_out)
    return im


def _make_win_curtain_lit_2x1() -> Image.Image:
    """32x16 Wide Tokyo corporate executive-floor / sky-lounge illuminated panoramic window bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_dk, st_mid, st_hi = rc("steel", 0), rc("steel", 1), rc("steel", 4), rc("steel", 6)
    cw_hi = rc("coolwhite", 5)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)
    or_mid = rc("orange", 4)

    # Dark anodized aluminum curtain bay frame
    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 13, gl_dk)

    # 3 panoramic glass panes (x=2..10, x=12..20, x=22..30)
    panes = ((2, 10), (12, 20), (22, 30))
    for idx, (x0, x1) in enumerate(panes):
        # Upper cool tinted glass ceiling reflection
        _fill(im, x0, 2, x1, 5, gl_mid)
        # Glowing office ceiling light strip
        _fill(im, x0 + 1, 4, x1 - 1, 5, cr_hi)
        # Warm lit interior office workspace glow
        _fill(im, x0, 5, x1, 11, cr_mid if idx == 1 else cr_lo)
        _fill(im, x0 + 1, 6, x1 - 1, 9, yl_hi if idx == 1 else cr_mid)
        # Subtle interior desk/workstation silhouette along bottom of glass
        _fill(im, x0, 10, x1, 13, or_mid)
        _fill(im, x0 + 2, 9, x0 + 5, 12, gl_dk)
        # Crisp diagonal sky specular streak
        for k in range(4):
            _set(im, x0 + 1 + k, 8 - k, gl_hi)
        _set(im, x0 + 4, 3, gl_top)

    # Vertical anodized curtain mullions between panes
    for mx in (10, 20):
        _fill(im, mx, 2, mx + 2, 13, st_dk)
        _fill(im, mx, 2, mx + 1, 13, st_mid)

    # Brushed aluminum spandrel sill + subtle underside shadow
    _fill(im, 1, 13, 31, 14, cw_hi)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def build_bespoke_parts() -> list[str]:
    """Generate and validate all 6 bespoke `m007_*` parts into the pack parts folder."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m007_door_revolving_3x1": _make_door_revolving_3x1,
        "m007_door_dept_marquee_4x1": _make_door_dept_marquee_4x1,
        "m007_prop_broadcast_mast_2x2": _make_prop_broadcast_mast_2x2,
        "m007_prop_dept_clock_2x1": _make_prop_dept_clock_2x1,
        "m007_prop_rooftop_crown_3x1": _make_prop_rooftop_crown_3x1,
        "m007_win_curtain_lit_2x1": _make_win_curtain_lit_2x1,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        _check_single_component(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Strict Grounded Tower Recipe Builder
# ---------------------------------------------------------------------------

class TowerBuilder:
    """Declarative stamp builder that enforces >=2 roof rows, grounded rooftop props, and flush doors."""

    def __init__(self, bid: str, width: int, height: int) -> None:
        assert 7 <= width <= 15, f"{bid}: width {width} outside 7..15"
        assert 8 <= height <= 14, f"{bid}: height {height} outside 8..14"
        self.bid = bid
        self.w = width
        self.h = height
        self.stamps: list[dict[str, Any]] = []
        self.door_events: list[dict[str, int]] = []
        self.solid_roof: set[tuple[int, int]] = set()
        self.used_roof_props: set[tuple[int, int]] = set()

    def deck(self, fam: str, x: int, y: int, w: int, h: int) -> None:
        assert h >= 2, f"{self.bid}: deck at ({x},{y}) height={h} < 2"
        assert 0 <= x and x + w <= self.w and 0 <= y and y + h <= self.h, (
            f"{self.bid}: deck ({x},{y},{w}x{h}) out of bounds {self.w}x{self.h}"
        )
        self.stamps.append({
            "macro": "deck_9slice",
            "x": x, "y": y, "w": w, "h": h,
            "nw": f"{fam}_nw", "n": f"{fam}_n", "ne": f"{fam}_ne",
            "w_edge": f"{fam}_w", "center": [f"{fam}_cA", f"{fam}_cB"], "e_edge": f"{fam}_e",
            "sw": f"{fam}_sw", "s": f"{fam}_s", "se": f"{fam}_se",
        })
        for gy in range(y, y + h):
            for gx in range(x, x + w):
                self.solid_roof.add((gx, gy))

    def wall_rows(self, fam: str, x: int, y0: int, y1: int, w: int, *, include_gf: bool = False) -> None:
        """Stamp wall spans for rows y0..y1 (inclusive). Last row uses gf_* if include_gf=True."""
        assert 0 <= x and x + w <= self.w and 0 <= y0 <= y1 < self.h
        for gy in range(y0, y1 + 1):
            is_gf = include_gf and (gy == self.h - 1)
            if is_gf:
                self.stamps.append({
                    "macro": "wall_span", "x": x, "y": gy, "w": w,
                    "left": f"{fam}_gf_l", "mids": [f"{fam}_gf_m"], "right": f"{fam}_gf_r",
                })
            else:
                mids = [f"{fam}_mA", f"{fam}_mB"] if gy % 2 == 0 else [f"{fam}_mB", f"{fam}_mA"]
                self.stamps.append({
                    "macro": "wall_span", "x": x, "y": gy, "w": w,
                    "left": f"{fam}_l", "mids": mids, "right": f"{fam}_r",
                })
            for gx in range(x, x + w):
                self.solid_roof.discard((gx, gy))

    def wall_column_strip(self, fam: str, x: int, y0: int, y1: int, w: int, *, include_gf: bool = False) -> None:
        """Overlay a contrasting facade zone (e.g., glass atrium core or corner wrap) on wall rows."""
        self.wall_rows(fam, x, y0, y1, w, include_gf=include_gf)

    def stamp(self, part: str, x: int, y: int) -> None:
        self.stamps.append({"part": part, "x": x, "y": y})

    def roof_prop(self, part: str, x: int, y: int, pw: int = 1, ph: int = 1) -> None:
        """Place a rooftop prop strictly inside solid roof deck cells with zero overlap."""
        for dy in range(ph):
            for dx in range(pw):
                cell = (x + dx, y + dy)
                assert cell in self.solid_roof, (
                    f"{self.bid}: roof prop {part} cell {cell} is NOT on a solid roof cell!"
                )
                assert cell not in self.used_roof_props, (
                    f"{self.bid}: roof prop {part} overlaps another roof prop at {cell}"
                )
                self.used_roof_props.add(cell)
        self.stamps.append({"part": part, "x": x, "y": y})

    def door(self, part: str, x: int, dw: int = 2, dh: int = 1) -> None:
        y = self.h - dh
        assert 0 <= x and x + dw <= self.w
        self.stamps.append({"part": part, "x": x, "y": y})
        self.door_events.append({"x": x, "y": y, "w": dw, "h": dh})

    def win_row(self, part: str, xs: list[int], y: int) -> None:
        for x in xs:
            self.stamps.append({"part": part, "x": x, "y": y})

    def build(
        self,
        *,
        name_ko: str,
        name_en: str,
        category: str,
        style: str,
        interior: str,
        tags: list[str],
    ) -> dict[str, Any]:
        assert self.door_events, f"{self.bid}: missing doorEvents"
        return {
            "id": self.bid,
            "nameKo": name_ko,
            "nameEn": name_en,
            "category": category,
            "style": style,
            "interior": interior,
            "width": self.w,
            "height": self.h,
            "doorEvents": self.door_events,
            "tags": tags,
            "stamps": self.stamps,
        }


# ---------------------------------------------------------------------------
# 20 Distinct Tokyo Marunouchi / Shinjuku / Ginza Office & Commercial Towers
# ---------------------------------------------------------------------------

def build_all_20_towers() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Glass Headquarters Tower (11x13)
    b = TowerBuilder("m007_glass_hq_tower", 11, 13)
    b.deck("jp_deck_metal", 0, 0, 11, 3)
    b.wall_rows("jp_wall_glass", 0, 3, 11, 11)
    b.wall_rows("gl_wall_civic_white", 0, 12, 12, 11, include_gf=True)
    b.roof_prop("m007_prop_rooftop_crown_3x1", 4, 0, 3, 1)
    b.roof_prop("jp_prop_antenna", 2, 0, 1, 1)
    b.roof_prop("jp_prop_hvac", 1, 1, 1, 1)
    b.roof_prop("jp_prop_hvac", 9, 1, 1, 1)
    b.roof_prop("gl_prop_sat_dish", 8, 0, 1, 1)
    for y in (4, 6, 8, 10):
        b.win_row("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], y)
    for y in (5, 7, 9):
        b.stamp("m007_win_curtain_lit_2x1", 2, y)
        b.stamp("jp_win_ribbon", 5, y)
        b.stamp("m007_win_curtain_lit_2x1", 7, y)
    b.stamp("jp_win_shop_2x1", 1, 12)
    b.stamp("jp_win_shop_2x1", 8, 12)
    b.door("m007_door_revolving_3x1", 4, dw=3)
    buildings.append(b.build(
        name_ko="마루노우치 유리 본사 타워",
        name_en="Marunouchi Glass HQ Tower",
        category="office", style="jp_marunouchi", interior="office",
        tags=["오피스", "본사", "유리타워", "마루노우치", "고층빌딩", "office", "headquarters", "glass-tower", "marunouchi"],
    ))

    # 2. Marunouchi Stone-Base Office (12x12) — historic granite podium + recessed modern glass shaft
    b = TowerBuilder("m007_marunouchi_stone_office", 12, 12)
    b.deck("jp_deck_conc", 0, 6, 12, 2)
    b.wall_rows("gl_wall_sandstone", 0, 8, 11, 12, include_gf=True)
    b.deck("jp_deck_metal", 2, 0, 8, 3)
    b.wall_rows("jp_wall_glass", 2, 3, 7, 8)
    b.roof_prop("jp_prop_penthouse_2x2", 5, 0, 2, 2)
    b.roof_prop("jp_prop_hvac", 3, 1, 1, 1)
    b.roof_prop("jp_prop_hvac", 8, 1, 1, 1)
    b.roof_prop("jp_prop_hvac", 1, 6, 1, 1)
    b.roof_prop("jp_prop_hvac", 10, 6, 1, 1)
    for y in (4, 6):
        b.win_row("jp_win_ribbon", [3, 4, 5, 6, 7, 8], y)
    b.stamp("m007_win_curtain_lit_2x1", 3, 5)
    b.stamp("m007_win_curtain_lit_2x1", 7, 5)
    for y in (8, 9, 10):
        b.win_row("gl_win_arched", [1, 3, 5, 6, 8, 10], y)
    b.stamp("jp_win_shop_2x1", 1, 11)
    b.stamp("jp_win_shop_2x1", 9, 11)
    b.door("gl_door_civic_2x1", 5, dw=2)
    buildings.append(b.build(
        name_ko="마루노우치 석조 기단 오피스",
        name_en="Marunouchi Stone-Base Office",
        category="office", style="jp_marunouchi", interior="office",
        tags=["마루노우치", "석조기단", "오피스", "복합빌딩", "marunouchi", "stone-base", "podium-tower", "office"],
    ))

    # 3. Regional Bank HQ (11x11)
    b = TowerBuilder("m007_regional_bank_hq", 11, 11)
    b.deck("jp_deck_conc", 0, 0, 11, 3)
    b.wall_rows("gl_wall_civic_white", 0, 3, 10, 11, include_gf=True)
    b.roof_prop("jp_prop_penthouse_2x2", 2, 0, 2, 2)
    b.roof_prop("jp_prop_solar_2x1", 6, 1, 2, 1)
    b.roof_prop("jp_prop_hvac", 9, 1, 1, 1)
    b.stamp("gl_sign_civic_2x1", 4, 3)
    for y in (4, 5, 6, 7):
        b.win_row("jp_win_casement", [1, 2, 4, 6, 8, 9], y)
        b.win_row("jp_win_casement_lit", [3, 7] if y % 2 == 0 else [5], y)
    for y in (8, 9):
        b.win_row("gl_win_arched", [1, 3, 5, 7, 9], y)
    b.stamp("jp_win_shop_2x1", 1, 10)
    b.stamp("jp_win_shop_2x1", 8, 10)
    b.door("m007_door_revolving_3x1", 4, dw=3)
    buildings.append(b.build(
        name_ko="도쿄 지방은행 본점",
        name_en="Tokyo Regional Bank HQ",
        category="civic", style="jp_marunouchi", interior="bank",
        tags=["은행", "본점", "금융", "오피스", "bank", "financial", "headquarters", "tokyo"],
    ))

    # 4. Broadcasting Center with Antenna Mast (13x14)
    b = TowerBuilder("m007_broadcasting_center", 13, 14)
    b.deck("jp_deck_conc", 0, 8, 13, 2)
    b.wall_rows("jp_wall_tile", 0, 10, 13, 13, include_gf=True)
    b.deck("gl_deck_steel", 2, 0, 9, 3)
    b.wall_rows("jp_wall_glass", 2, 3, 9, 9)
    b.wall_column_strip("gl_wall_glass_dubai", 5, 3, 9, 3)
    b.roof_prop("m007_prop_broadcast_mast_2x2", 5, 1, 2, 2)
    b.roof_prop("gl_prop_sat_dish", 3, 1, 1, 1)
    b.roof_prop("gl_prop_sat_dish", 9, 1, 1, 1)
    b.roof_prop("jp_prop_antenna", 8, 0, 1, 1)
    b.roof_prop("jp_prop_hvac", 1, 8, 1, 1)
    b.roof_prop("jp_prop_hvac", 11, 8, 1, 1)
    for y in (4, 6, 8):
        b.stamp("m007_win_curtain_lit_2x1", 3, y)
        b.stamp("m007_win_curtain_lit_2x1", 8, y)
    for y in (5, 7):
        b.win_row("jp_win_ribbon", [3, 4, 5, 6, 7, 8, 9], y)
    for y in (10, 11):
        b.win_row("gl_win_ribbon", [1, 2, 4, 5, 7, 8, 10, 11], y)
    b.stamp("jp_sign_horiz_2x1", 5, 12)
    b.stamp("jp_win_shop_2x1", 1, 13)
    b.door("m007_door_revolving_3x1", 5, dw=3)
    b.door("gl_door_loading_2x1", 10, dw=2)
    buildings.append(b.build(
        name_ko="도쿄 방송센터 빌딩",
        name_en="Tokyo Broadcasting Center",
        category="civic", style="jp_shinjuku", interior="office",
        tags=["방송국", "안테나", "송신탑", "미디어", "broadcasting", "tv-station", "antenna", "media"],
    ))

    # 5. IT Startup Glass Block (8x10)
    b = TowerBuilder("m007_it_startup_glass_block", 8, 10)
    b.deck("jp_deck_garden", 0, 0, 8, 3)
    b.wall_rows("gl_wall_glass_dubai", 0, 3, 9, 8, include_gf=True)
    b.roof_prop("gl_prop_skylight_2x1", 2, 1, 2, 1)
    b.roof_prop("jp_prop_solar_2x1", 5, 1, 2, 1)
    b.roof_prop("jp_prop_hvac", 1, 1, 1, 1)
    for y in (4, 6, 8):
        b.stamp("m007_win_curtain_lit_2x1", 1, y)
        b.stamp("m007_win_curtain_lit_2x1", 5, y)
    for y in (5, 7):
        b.win_row("jp_win_ribbon", [1, 2, 3, 4, 5, 6], y)
    b.stamp("jp_sign_neon_v2_1x2", 7, 6)
    b.stamp("jp_prop_vending_1x1", 1, 9)
    b.door("gl_door_terminal_2x1", 3, dw=2)
    b.stamp("jp_win_casement_lit", 6, 9)
    buildings.append(b.build(
        name_ko="시부야 IT 스타트업 글래스 블록",
        name_en="Shibuya IT Startup Glass Block",
        category="office", style="jp_modern", interior="office",
        tags=["IT", "스타트업", "유리빌딩", "시부야", "오피스", "startup", "tech", "glass-block", "shibuya"],
    ))

    # 6. Grand Ginza Department Store (14x12) — perfectly symmetrical Hyakkaten flagship
    b = TowerBuilder("m007_ginza_dept_store", 14, 12)
    b.deck("jp_deck_garden", 0, 0, 14, 3)
    b.wall_rows("jp_wall_tile", 0, 3, 9, 14)
    b.wall_rows("gl_wall_sandstone", 0, 10, 11, 14, include_gf=True)
    b.roof_prop("jp_prop_penthouse_2x2", 2, 0, 2, 2)
    b.roof_prop("gl_prop_skylight_2x1", 6, 1, 2, 1)
    b.roof_prop("jp_prop_billboard_2x1", 10, 0, 2, 1)
    b.roof_prop("jp_prop_hvac", 12, 1, 1, 1)
    b.stamp("m007_prop_dept_clock_2x1", 6, 3)
    b.stamp("jp_sign_neon_v_1x2", 0, 5)
    b.stamp("jp_sign_neon_v2_1x2", 13, 5)
    for y in (5, 6, 7, 8):
        b.win_row("jp_win_casement", [2, 4, 6, 7, 9, 11], y)
        b.win_row("jp_win_casement_lit", [3, 10] if y % 2 == 0 else [5, 8], y)
    b.stamp("m007_win_curtain_lit_2x1", 2, 9)
    b.stamp("m007_win_curtain_lit_2x1", 6, 9)
    b.stamp("m007_win_curtain_lit_2x1", 10, 9)
    b.stamp("jp_awning_navy_2x1", 2, 10)
    b.stamp("jp_awning_red_2x1", 10, 10)
    b.stamp("jp_win_shop_2x1", 2, 11)
    b.stamp("jp_win_shop_2x1", 10, 11)
    b.door("m007_door_dept_marquee_4x1", 5, dw=4)
    buildings.append(b.build(
        name_ko="긴자 그랜드 백화점",
        name_en="Grand Ginza Department Store",
        category="commercial", style="jp_ginza", interior="shop",
        tags=["백화점", "긴자", "상업시설", "쇼핑", "옥상정원", "department-store", "ginza", "hyakkaten", "shopping"],
    ))

    # 7. Business Hotel Tower (9x13)
    b = TowerBuilder("m007_business_hotel_tower", 9, 13)
    b.deck("jp_deck_conc", 0, 0, 9, 2)
    b.wall_rows("jp_wall_tile", 0, 2, 11, 9)
    b.wall_rows("jp_wall_glass", 0, 12, 12, 9, include_gf=True)
    b.roof_prop("jp_prop_tank", 1, 0, 1, 1)
    b.roof_prop("jp_prop_billboard_2x1", 3, 0, 2, 1)
    b.roof_prop("jp_prop_hvac", 7, 0, 1, 1)
    for y in range(3, 11):
        lit_xs = [x for x in (1, 2, 3, 4, 5, 6, 7) if (x * 3 + y * 5) % 4 == 0]
        dark_xs = [x for x in (1, 2, 3, 4, 5, 6, 7) if x not in lit_xs]
        b.win_row("jp_win_casement", dark_xs, y)
        b.win_row("jp_win_casement_lit", lit_xs, y)
    b.stamp("jp_sign_neon_v2_1x2", 8, 9)
    b.stamp("jp_prop_vending_1x1", 1, 12)
    b.door("m007_door_revolving_3x1", 3, dw=3)
    b.stamp("jp_win_casement_lit", 7, 12)
    buildings.append(b.build(
        name_ko="신주쿠 비즈니스 호텔 타워",
        name_en="Shinjuku Business Hotel Tower",
        category="hotel", style="jp_shinjuku", interior="hotel",
        tags=["호텔", "비즈니스호텔", "신주쿠", "숙박", "hotel", "business-hotel", "shinjuku", "tower"],
    ))

    # 8. Trading Company Office (13x13) — perfectly symmetrical corporate monolith
    b = TowerBuilder("m007_trading_company_office", 13, 13)
    b.deck("gl_deck_steel", 0, 0, 13, 3)
    b.wall_rows("gl_wall_civic_white", 0, 3, 12, 13, include_gf=True)
    b.wall_column_strip("jp_wall_glass", 2, 3, 11, 9)
    b.roof_prop("gl_prop_cooling_tower_2x2", 1, 0, 2, 2)
    b.roof_prop("m007_prop_rooftop_crown_3x1", 5, 0, 3, 1)
    b.roof_prop("jp_prop_hvac", 10, 1, 1, 1)
    b.roof_prop("jp_prop_antenna", 11, 0, 1, 1)
    for y in (4, 6, 8, 10):
        b.win_row("jp_win_ribbon", [2, 3, 4, 5, 6, 7, 8, 9, 10], y)
    for y in (5, 7, 9):
        b.stamp("m007_win_curtain_lit_2x1", 3, y)
        b.stamp("jp_win_ribbon", 6, y)
        b.stamp("m007_win_curtain_lit_2x1", 8, y)
    b.stamp("gl_win_shop_2x1", 2, 12)
    b.stamp("gl_win_shop_2x1", 9, 12)
    b.door("m007_door_revolving_3x1", 5, dw=3)
    buildings.append(b.build(
        name_ko="오테마치 종합상사 빌딩",
        name_en="Otemachi Trading Company HQ",
        category="office", style="jp_marunouchi", interior="office",
        tags=["종합상사", "오테마치", "기업본사", "오피스", "trading-company", "sogo-shosha", "otemachi", "office"],
    ))

    # 9. Media Press Building (10x11)
    b = TowerBuilder("m007_media_press_building", 10, 11)
    b.deck("jp_deck_conc", 0, 0, 10, 3)
    b.wall_rows("jp_wall_stucco", 0, 3, 7, 10)
    b.wall_rows("jp_wall_brick", 0, 8, 10, 10, include_gf=True)
    b.roof_prop("jp_prop_antenna", 1, 0, 1, 1)
    b.roof_prop("gl_prop_sat_dish", 3, 1, 1, 1)
    b.roof_prop("jp_prop_penthouse_2x2", 6, 0, 2, 2)
    for y in (4, 5, 6):
        b.win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], y)
    b.win_row("gl_win_arched", [1, 3, 6, 8], 8)
    b.stamp("jp_sign_horiz_2x1", 4, 9)
    b.stamp("jp_sign_neon_v_1x2", 9, 5)
    b.stamp("jp_win_shop_2x1", 1, 10)
    b.stamp("jp_win_shop_2x1", 7, 10)
    b.door("gl_door_civic_2x1", 4, dw=2)
    buildings.append(b.build(
        name_ko="도쿄 신문사·프레스 빌딩",
        name_en="Tokyo Media Press Building",
        category="office", style="jp_retro_modern", interior="office",
        tags=["신문사", "언론사", "프레스", "미디어", "벽돌기단", "media", "press", "newspaper", "publishing"],
    ))

    # 10. Setback Corporate Highrise (13x14) — 3-tier Shinjuku stepped skyscraper
    b = TowerBuilder("m007_setback_corporate_highrise", 13, 14)
    # Tier 1 podium
    b.deck("jp_deck_conc", 0, 9, 13, 2)
    b.wall_rows("gl_wall_civic_white", 0, 11, 13, 13, include_gf=True)
    # Tier 2 mid shaft
    b.deck("jp_deck_metal", 2, 4, 9, 2)
    b.wall_rows("jp_wall_glass", 2, 6, 10, 9)
    # Tier 3 crown shaft
    b.deck("gl_deck_steel", 4, 0, 5, 2)
    b.wall_rows("gl_wall_glass_dubai", 4, 2, 5, 5)
    # Grounded rooftop equipment on each tier's exposed deck
    b.roof_prop("m007_prop_rooftop_crown_3x1", 5, 0, 3, 1)
    b.roof_prop("jp_prop_hvac", 3, 4, 1, 1)
    b.roof_prop("jp_prop_hvac", 9, 4, 1, 1)
    b.roof_prop("jp_prop_hvac", 1, 9, 1, 1)
    b.roof_prop("jp_prop_tank", 11, 9, 1, 1)
    # Upper crown windows
    b.win_row("jp_win_ribbon", [5, 6, 7], 3)
    b.win_row("jp_win_ribbon", [5, 6, 7], 4)
    # Mid shaft windows
    for y in (6, 8):
        b.win_row("jp_win_ribbon", [3, 4, 5, 6, 7, 8, 9], y)
    b.stamp("m007_win_curtain_lit_2x1", 3, 7)
    b.stamp("m007_win_curtain_lit_2x1", 8, 7)
    b.stamp("m007_win_curtain_lit_2x1", 3, 9)
    b.stamp("m007_win_curtain_lit_2x1", 8, 9)
    # Podium windows
    b.win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 11)
    b.stamp("jp_win_shop_2x1", 1, 13)
    b.stamp("jp_win_shop_2x1", 10, 13)
    b.door("m007_door_revolving_3x1", 5, dw=3)
    buildings.append(b.build(
        name_ko="니시신주쿠 단차 초고층 오피스",
        name_en="Nishi-Shinjuku Setback Highrise",
        category="office", style="jp_shinjuku", interior="office",
        tags=["초고층", "단차빌딩", "니시신주쿠", "오피스", "setback", "highrise", "skyscraper", "shinjuku"],
    ))

    # 11. Twin-Wing Office Complex (15x13)
    b = TowerBuilder("m007_twin_wing_office_complex", 15, 13)
    # Recessed center atrium bridge stamped first (edges hidden cleanly by twin towers)
    b.deck("jp_deck_garden", 5, 5, 5, 2)
    b.wall_rows("gl_wall_glass_dubai", 5, 7, 12, 5, include_gf=True)
    # Left & right twin towers
    b.deck("jp_deck_metal", 0, 0, 6, 2)
    b.wall_rows("jp_wall_glass", 0, 2, 12, 6, include_gf=True)
    b.deck("jp_deck_metal", 9, 0, 6, 2)
    b.wall_rows("jp_wall_glass", 9, 2, 12, 6, include_gf=True)
    # Grounded rooftop props on left, right, and center bridge roofs
    b.roof_prop("jp_prop_penthouse_2x2", 2, 0, 2, 2)
    b.roof_prop("jp_prop_antenna", 1, 0, 1, 1)
    b.roof_prop("gl_prop_cooling_tower_2x2", 11, 0, 2, 2)
    b.roof_prop("jp_prop_hvac", 10, 1, 1, 1)
    b.roof_prop("jp_prop_hvac", 7, 5, 1, 1)
    # Twin wing windows
    for y in (3, 5, 7, 9):
        b.win_row("jp_win_ribbon", [1, 2, 3, 4], y)
        b.win_row("jp_win_ribbon", [10, 11, 12, 13], y)
    for y in (4, 8):
        b.stamp("m007_win_curtain_lit_2x1", 2, y)
        b.stamp("m007_win_curtain_lit_2x1", 11, y)
    # Symmetrical central atrium windows (cols 6, 7, 8)
    for y in (7, 9):
        b.win_row("jp_win_ribbon", [6, 7, 8], y)
    for y in (8, 10):
        b.win_row("jp_win_casement_lit", [6, 7, 8], y)
    # Triple lobby entrances
    b.door("gl_door_terminal_2x1", 2, dw=2)
    b.door("m007_door_revolving_3x1", 6, dw=3)
    b.door("gl_door_terminal_2x1", 11, dw=2)
    buildings.append(b.build(
        name_ko="시오도메 트윈윙 오피스 컴플렉스",
        name_en="Shiodome Twin-Wing Office Complex",
        category="office", style="jp_shinjuku", interior="office",
        tags=["트윈타워", "복합오피스", "시오도메", "스카이브리지", "twin-tower", "office-complex", "shiodome"],
    ))

    # 12. Rooftop-Helipad Corporate Tower (11x14)
    b = TowerBuilder("m007_helipad_corporate_tower", 11, 14)
    b.deck("gl_deck_steel", 0, 0, 11, 4)
    b.wall_rows("jp_wall_glass", 0, 4, 13, 11, include_gf=True)
    # Prominent 3x3 Tokyo high-rise fire-code helipad centered inside 4-row deck
    b.roof_prop("gl_prop_helipad_3x3", 4, 1, 3, 3)
    b.roof_prop("jp_prop_antenna", 2, 0, 1, 1)
    b.roof_prop("jp_prop_antenna", 8, 0, 1, 1)
    b.roof_prop("jp_prop_hvac", 1, 2, 1, 1)
    b.roof_prop("jp_prop_hvac", 9, 2, 1, 1)
    for y in (5, 7, 9, 11):
        b.win_row("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], y)
    for y in (6, 8, 10):
        b.stamp("m007_win_curtain_lit_2x1", 2, y)
        b.stamp("jp_win_ribbon", 5, y)
        b.stamp("m007_win_curtain_lit_2x1", 7, y)
    b.stamp("jp_win_shop_2x1", 1, 13)
    b.stamp("jp_win_shop_2x1", 8, 13)
    b.door("m007_door_revolving_3x1", 4, dw=3)
    buildings.append(b.build(
        name_ko="롯폰기 헬리패드 오피스 타워",
        name_en="Roppongi Helipad Corporate Tower",
        category="office", style="jp_modern", interior="office",
        tags=["헬리패드", "고층오피스", "롯폰기", "기업타워", "helipad", "corporate-tower", "roppongi", "skyscraper"],
    ))

    # 13. Insurance HQ (12x12)
    b = TowerBuilder("m007_insurance_hq", 12, 12)
    b.deck("gl_deck_conc", 0, 0, 12, 3)
    b.wall_rows("jp_wall_tile", 0, 3, 7, 12)
    b.wall_rows("jp_wall_brick", 0, 8, 11, 12, include_gf=True)
    b.roof_prop("jp_prop_penthouse_2x2", 5, 0, 2, 2)
    b.roof_prop("jp_prop_solar_2x1", 2, 1, 2, 1)
    b.roof_prop("jp_prop_solar_2x1", 8, 1, 2, 1)
    b.roof_prop("jp_prop_tank", 10, 0, 1, 1)
    for y in (4, 5, 6):
        b.win_row("jp_win_casement", [1, 2, 4, 5, 6, 7, 9, 10], y)
        b.win_row("jp_win_casement_lit", [3, 8] if y == 5 else [], y)
    b.stamp("m007_prop_dept_clock_2x1", 5, 8)
    b.win_row("gl_win_arched", [1, 3, 8, 10], 9)
    b.win_row("gl_win_arched", [1, 3, 8, 10], 10)
    b.stamp("jp_win_shop_2x1", 1, 11)
    b.stamp("jp_win_shop_2x1", 9, 11)
    b.door("gl_door_civic_2x1", 5, dw=2)
    buildings.append(b.build(
        name_ko="마루노우치 손해보험 본사",
        name_en="Marunouchi Insurance HQ",
        category="office", style="jp_marunouchi", interior="office",
        tags=["보험사", "금융", "마루노우치", "본사", "insurance", "finance", "headquarters", "marunouchi"],
    ))

    # 14. Design Studio Midrise (7x8)
    b = TowerBuilder("m007_design_studio_midrise", 7, 8)
    b.deck("jp_deck_garden", 0, 0, 7, 2)
    b.wall_rows("jp_wall_stucco", 0, 2, 7, 7, include_gf=True)
    b.roof_prop("gl_prop_skylight_2x1", 2, 0, 2, 1)
    b.roof_prop("jp_prop_hvac", 5, 0, 1, 1)
    b.stamp("m007_win_curtain_lit_2x1", 1, 3)
    b.stamp("jp_win_casement", 4, 3)
    b.stamp("jp_win_casement_lit", 5, 3)
    b.win_row("jp_win_ribbon", [1, 2, 3, 4, 5], 4)
    b.stamp("jp_win_casement", 1, 5)
    b.stamp("m007_win_curtain_lit_2x1", 3, 5)
    b.stamp("jp_sign_neon_v2_1x2", 6, 4)
    b.stamp("jp_awning_green_2x1", 1, 6)
    b.stamp("jp_win_shop_2x1", 1, 7)
    b.door("gl_door_terminal_2x1", 4, dw=2)
    buildings.append(b.build(
        name_ko="아오야마 디자인 스튜디오 빌딩",
        name_en="Aoyama Design Studio Midrise",
        category="office", style="jp_modern", interior="office",
        tags=["디자인", "스튜디오", "아오야마", "중층오피스", "갤러리", "design-studio", "aoyama", "midrise", "creative"],
    ))

    # 15. Conference Hotel (14x12) — wide banquet podium + guestroom tower with balconies
    b = TowerBuilder("m007_conference_hotel", 14, 12)
    b.deck("jp_deck_garden", 0, 6, 14, 2)
    b.wall_rows("gl_wall_sandstone", 0, 8, 11, 14, include_gf=True)
    b.deck("jp_deck_conc", 2, 0, 10, 2)
    b.wall_rows("jp_wall_stucco", 2, 2, 7, 10)
    b.roof_prop("jp_prop_penthouse_2x2", 6, 0, 2, 2)
    b.roof_prop("jp_prop_hvac", 3, 0, 1, 1)
    b.roof_prop("jp_prop_hvac", 10, 0, 1, 1)
    for y in (3, 4, 5, 6):
        b.win_row("jp_win_balc", [3, 4, 5, 6, 7, 8, 9, 10], y)
    b.stamp("m007_win_curtain_lit_2x1", 3, 8)
    b.stamp("m007_win_curtain_lit_2x1", 6, 8)
    b.stamp("m007_win_curtain_lit_2x1", 9, 8)
    b.stamp("jp_awning_navy_2x1", 1, 10)
    b.stamp("jp_awning_navy_2x1", 11, 10)
    b.stamp("jp_win_shop_2x1", 1, 11)
    b.stamp("jp_win_shop_2x1", 11, 11)
    b.door("m007_door_dept_marquee_4x1", 5, dw=4)
    buildings.append(b.build(
        name_ko="도쿄 컨퍼런스 호텔",
        name_en="Tokyo Conference Hotel",
        category="hotel", style="jp_marunouchi", interior="hotel",
        tags=["컨퍼런스", "그랜드호텔", "연회장", "호텔", "conference-hotel", "banquet", "grand-hotel", "tokyo"],
    ))

    # 16. Financial Exchange Hall (14x10)
    b = TowerBuilder("m007_financial_exchange_hall", 14, 10)
    b.deck("jp_deck_conc", 0, 0, 14, 3)
    b.wall_rows("gl_wall_civic_white", 0, 3, 7, 14)
    b.wall_rows("gl_wall_sandstone", 0, 8, 9, 14, include_gf=True)
    b.roof_prop("gl_prop_dome_2x2", 6, 0, 2, 2)
    b.roof_prop("gl_prop_skylight_2x1", 2, 1, 2, 1)
    b.roof_prop("gl_prop_skylight_2x1", 10, 1, 2, 1)
    b.stamp("m007_prop_dept_clock_2x1", 6, 3)
    for y in (5, 6, 7):
        b.win_row("gl_win_arched", [1, 3, 5, 8, 10, 12], y)
    b.stamp("gl_sign_civic_2x1", 6, 8)
    b.stamp("jp_win_shop_2x1", 1, 9)
    b.stamp("jp_win_shop_2x1", 11, 9)
    b.door("m007_door_dept_marquee_4x1", 5, dw=4)
    buildings.append(b.build(
        name_ko="가부토초 증권거래소 빌딩",
        name_en="Kabutocho Financial Exchange Hall",
        category="civic", style="jp_marunouchi", interior="bank",
        tags=["증권거래소", "금융", "가부토초", "거래소", "financial-exchange", "stock-exchange", "kabutocho", "civic"],
    ))

    # 17. Commercial Atrium Building (12x11)
    b = TowerBuilder("m007_commercial_atrium_bldg", 12, 11)
    b.deck("jp_deck_metal", 0, 0, 12, 3)
    b.wall_rows("jp_wall_tile", 0, 3, 10, 12, include_gf=True)
    # Dramatic 6-tile recessed blue glass atrium core
    b.wall_column_strip("gl_wall_glass_dubai", 3, 3, 9, 6)
    b.roof_prop("gl_prop_skylight_2x1", 3, 1, 2, 1)
    b.roof_prop("gl_prop_skylight_2x1", 5, 1, 2, 1)
    b.roof_prop("gl_prop_skylight_2x1", 7, 1, 2, 1)
    b.roof_prop("jp_prop_hvac", 1, 1, 1, 1)
    b.roof_prop("jp_prop_hvac", 10, 1, 1, 1)
    for y in (4, 6, 8):
        b.stamp("jp_win_casement", 1, y)
        b.stamp("jp_win_casement", 10, y)
        b.stamp("m007_win_curtain_lit_2x1", 4, y)
        b.stamp("m007_win_curtain_lit_2x1", 6, y)
    for y in (5, 7):
        b.win_row("jp_win_ribbon", [3, 4, 5, 6, 7, 8], y)
    b.stamp("jp_awning_red_2x1", 1, 9)
    b.stamp("jp_awning_red_2x1", 9, 9)
    b.stamp("jp_win_shop_2x1", 1, 10)
    b.stamp("jp_win_shop_2x1", 9, 10)
    b.door("m007_door_dept_marquee_4x1", 4, dw=4)
    buildings.append(b.build(
        name_ko="유라쿠초 커머셜 아트리움 빌딩",
        name_en="Yurakucho Commercial Atrium Building",
        category="commercial", style="jp_ginza", interior="shop",
        tags=["아트리움", "상업빌딩", "쇼핑몰", "유라쿠초", "atrium", "commercial", "shopping-center", "yurakucho"],
    ))

    # 18. Railway Company HQ (14x11)
    b = TowerBuilder("m007_railway_company_hq", 14, 11)
    b.deck("jp_deck_metal", 0, 0, 14, 3)
    b.wall_rows("jp_wall_tile", 0, 3, 6, 14)
    b.wall_rows("jp_wall_brick", 0, 7, 10, 14, include_gf=True)
    b.roof_prop("jp_prop_penthouse_2x2", 2, 0, 2, 2)
    b.roof_prop("gl_prop_skylight_2x1", 6, 1, 2, 1)
    b.roof_prop("jp_prop_solar_2x1", 10, 1, 2, 1)
    b.roof_prop("jp_prop_antenna", 12, 0, 1, 1)
    b.stamp("m007_prop_dept_clock_2x1", 6, 3)
    for y in (4, 5):
        b.win_row("jp_win_ribbon", [1, 2, 3, 4, 9, 10, 11, 12], y)
    b.win_row("gl_win_arched", [1, 3, 5, 8, 10, 12], 7)
    b.win_row("gl_win_arched", [1, 3, 5, 8, 10, 12], 8)
    b.stamp("gl_sign_civic_2x1", 6, 9)
    b.stamp("jp_win_shop_2x1", 1, 10)
    b.door("gl_door_terminal_2x1", 3, dw=2)
    b.door("jp_door_konbini_2x1", 6, dw=2)
    b.door("gl_door_terminal_2x1", 9, dw=2)
    b.stamp("jp_win_shop_2x1", 11, 10)
    buildings.append(b.build(
        name_ko="도쿄 철도공사 본사 빌딩",
        name_en="Tokyo Railway Company HQ",
        category="civic", style="jp_marunouchi", interior="office",
        tags=["철도", "철도공사", "본사", "역사빌딩", "붉은벽돌", "railway-hq", "station-office", "tokyo"],
    ))

    # 19. Glass-Corner Office Block (9x11)
    b = TowerBuilder("m007_glass_corner_office", 9, 11)
    b.deck("jp_deck_conc", 0, 0, 9, 3)
    b.wall_rows("gl_wall_civic_white", 0, 3, 10, 9, include_gf=True)
    # Asymmetric cantilevered blue glass corner wrap on right 4 tiles
    b.wall_column_strip("gl_wall_glass_dubai", 5, 3, 10, 4, include_gf=True)
    b.roof_prop("jp_prop_penthouse_2x2", 1, 0, 2, 2)
    b.roof_prop("jp_prop_hvac", 4, 1, 1, 1)
    b.roof_prop("jp_prop_billboard_2x1", 6, 0, 2, 1)
    for y in (4, 6, 8):
        b.win_row("jp_win_casement", [1, 3], y)
        b.win_row("jp_win_casement_lit", [2] if y == 6 else [], y)
        b.stamp("m007_win_curtain_lit_2x1", 6, y)
    for y in (5, 7):
        b.win_row("jp_win_casement", [1, 2, 3], y)
        b.win_row("jp_win_ribbon", [5, 6, 7], y)
    b.stamp("jp_sign_neon_v2_1x2", 8, 7)
    b.stamp("jp_win_shop_2x1", 1, 10)
    b.door("gl_door_terminal_2x1", 6, dw=2)
    buildings.append(b.build(
        name_ko="긴자 글래스 코너 오피스",
        name_en="Ginza Glass-Corner Office Block",
        category="office", style="jp_ginza", interior="office",
        tags=["코너빌딩", "유리코너", "오피스", "긴자", "glass-corner", "office-block", "ginza", "modern"],
    ))

    # 20. Skyscraper Landmark (13x14)
    b = TowerBuilder("m007_skyscraper_landmark", 13, 14)
    # Wide granite & glass plaza podium
    b.deck("jp_deck_metal", 0, 8, 13, 2)
    b.wall_rows("gl_wall_civic_white", 0, 10, 13, 13, include_gf=True)
    # Supertall curtain-glass landmark shaft with blue central spine
    b.deck("gl_deck_steel", 2, 0, 9, 3)
    b.wall_rows("jp_wall_glass", 2, 3, 12, 9)
    b.wall_column_strip("gl_wall_glass_dubai", 5, 3, 12, 3)
    # Iconic landmark crown, broadcast mast, and cooling tower strictly inside deck parapet
    b.roof_prop("m007_prop_broadcast_mast_2x2", 3, 1, 2, 2)
    b.roof_prop("m007_prop_rooftop_crown_3x1", 5, 0, 3, 1)
    b.roof_prop("gl_prop_cooling_tower_2x2", 8, 1, 2, 2)
    b.roof_prop("jp_prop_hvac", 1, 8, 1, 1)
    b.roof_prop("jp_prop_hvac", 11, 8, 1, 1)
    # Rhythmic landmark glass facade
    for y in (4, 6, 8, 10):
        b.win_row("jp_win_ribbon", [3, 4, 5, 6, 7, 8, 9], y)
    for y in (5, 7, 9, 11):
        b.stamp("m007_win_curtain_lit_2x1", 3, y)
        b.stamp("m007_win_curtain_lit_2x1", 8, y)
        b.stamp("jp_win_ribbon", 6, y)
    # Podium flanks + grand lobby entrance
    b.win_row("gl_win_arched", [1, 11], 11)
    b.stamp("jp_win_shop_2x1", 1, 13)
    b.stamp("jp_win_shop_2x1", 10, 13)
    b.door("m007_door_revolving_3x1", 5, dw=3)
    buildings.append(b.build(
        name_ko="도쿄 스카이스크래퍼 랜드마크",
        name_en="Tokyo Skyscraper Landmark",
        category="office", style="jp_shinjuku", interior="office",
        tags=["랜드마크", "초고층빌딩", "스카이스크래퍼", "마루노우치", "신주쿠", "landmark", "skyscraper", "supertall", "tokyo"],
    ))

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] Bespoke parts OK ({len(bespoke)}): {', '.join(bespoke)}")
    buildings = build_all_20_towers()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
