"""Global Modern 2,000 Pack `m035_us_artdeco_towers` — USA Manhattan/Chicago Art Deco Towers & Skyscrapers (20 buildings).

Generates 6 bespoke Manhattan/Chicago Art Deco & skyscraper modular architectural parts (`m035_*`)
into `tiledata/modern-city/global2000/packs/m035_us_artdeco_towers/parts/`, then compiles, verifies,
and renders 20 distinct American skyscrapers, Art Deco landmarks, neoclassical banks & highrises
using `building_gen.modern2000_lib`.

Strict guarantees:
- Locked `fable-city.json` palette: pv=0, av=0, #000000=0px, pixelDiff=0, dark0Ratio <= 0.32.
- >= 2 roof rows on every massing volume; all rooftop props grounded strictly on solid roof cells.
- Zero floating parts (8-connected component check), zero opening overlaps, flush bottom-row `doorEvents`.
- Zero real brand logos.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m035_us_artdeco_towers.py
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

PACK_ID = "m035_us_artdeco_towers"
PACK_CODE = "m035"
REGION = "us"
PACK_TITLE = "미국 맨해튼 아트데코·마천루 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Drawing & Integrity Helpers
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
# 6 Bespoke Manhattan / Chicago Art Deco & Skyscraper Parts (`m035_*`)
# ---------------------------------------------------------------------------

def _make_crown_artdeco_spire_3x2() -> Image.Image:
    """48x32 Chrysler/Empire State stepped stainless-steel & gold Art Deco sunburst crown + spire."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st0, st1, st2, st3, st4, st5, st6 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 3),
        rc("steel", 4), rc("steel", 5), rc("steel", 6),
    )
    cw3, cw4, cw5 = rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5)
    cr2, cr4, cr5, cr6 = rc("cream", 2), rc("cream", 4), rc("cream", 5), rc("cream", 6)
    au1, au2, au3, au4, au5 = (
        rc("yellow", 1), rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5),
    )
    gl1, gl3, gl5 = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Tier 1: Wide grounded Art Deco limestone & brass ziggurat plinth (x=4..44, y=22..31)
    _fill(im, 4, 22, 44, 31, st1)
    _fill(im, 5, 22, 43, 23, cr6)        # top-left sunlit coping
    _fill(im, 5, 23, 43, 30, cr4)        # warm limestone crown drum
    _fill(im, 5, 23, 6, 30, cr6)         # sunlit left bevel
    _fill(im, 42, 23, 43, 30, cr2)       # shaded right bevel
    _fill(im, 5, 29, 43, 30, cr2)        # base shadow lip
    _fill(im, 4, 30, 44, 31, st0)        # grounded contact plinth line
    # Brass chevron frieze & recessed vertical Art Deco slits along Tier 1
    _fill(im, 6, 23, 42, 24, au4)
    for sx in range(8, 41, 4):
        _fill(im, sx, 25, sx + 2, 29, gl1)
        _set(im, sx, 26, au5)
        _set(im, sx + 1, 25, gl5)
    # Corner gilded eagle-fin finials on Tier 1 shoulders
    for fx in (5, 41):
        _fill(im, fx, 20, fx + 2, 23, au3)
        _set(im, fx, 20, au5)

    # Tier 2: Terraced sunburst stainless-steel arch tier (x=10..38, y=15..22)
    _fill(im, 10, 15, 38, 22, st1)
    _fill(im, 11, 15, 37, 16, cw5)
    _fill(im, 11, 16, 37, 22, st4)
    _fill(im, 11, 16, 13, 22, cw4)       # left metallic sheen
    _fill(im, 35, 16, 37, 22, st2)       # right metallic shade
    # Scalloped radiating Chrysler-style triangular sunburst windows
    for wx in (14, 19, 24, 29, 34):
        _fill(im, wx - 1, 18, wx + 1, 21, gl1)
        _set(im, wx - 1, 17, cw5)
        _set(im, wx, 18, gl5)
        _set(im, wx - 1, 19, au4)
    _fill(im, 11, 21, 37, 22, au3)       # gold belt separating tiers

    # Tier 3: Upper tapered scalloped stainless cap (x=16..32, y=10..15)
    _fill(im, 16, 10, 32, 15, st1)
    _fill(im, 17, 10, 31, 11, st6)
    _fill(im, 17, 11, 31, 15, st5)
    _fill(im, 17, 11, 20, 15, cw5)
    _fill(im, 29, 11, 31, 15, st2)
    for wx in (20, 24, 28):
        _fill(im, wx - 1, 12, wx + 1, 14, gl3)
        _set(im, wx, 12, au5)

    # Tier 4: Crown lantern drum (x=20..28, y=6..10)
    _fill(im, 20, 6, 28, 10, st1)
    _fill(im, 21, 7, 27, 10, cw5)
    _fill(im, 22, 7, 26, 9, au5)         # illuminated observation beacon band
    _fill(im, 25, 7, 27, 10, st3)

    # Central stainless needle spire + aviation tip (x=23..25, y=0..6)
    _fill(im, 22, 4, 26, 6, st4)
    _set(im, 22, 4, cw5)
    _fill(im, 23, 1, 25, 6, cw5)
    _fill(im, 24, 1, 25, 6, st3)
    _set(im, 23, 0, rc("red", 5))        # crisp rooftop beacon light
    _set(im, 24, 0, au5)
    return im


def _make_door_artdeco_revolving_3x1() -> Image.Image:
    """48x16 Grand Manhattan Art Deco limestone & brushed-brass revolving-door lobby entrance."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st2, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5),
    )
    cr2, cr4, cr5, cr6 = rc("cream", 2), rc("cream", 4), rc("cream", 5), rc("cream", 6)
    au1, au2, au3, au4, au5 = (
        rc("yellow", 1), rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5),
    )
    gl1, gl2, gl3, gl5, gl6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3), rc("glass", 5), rc("glass", 6),
    )
    sn1, sn4, sn6 = rc("stone", 1), rc("stone", 4), rc("stone", 6)
    or4 = rc("orange", 4)

    # Outer dark bronze & limestone stepped Art Deco portal surround
    _fill(im, 1, 0, 47, 16, st0)
    _fill(im, 2, 0, 46, 15, cr4)
    _fill(im, 2, 0, 3, 15, cr6)          # sunlit left fluted limestone pilaster
    _fill(im, 45, 0, 46, 15, cr2)        # shaded right pilaster

    # Geometric Art Deco brass & black-granite chevron transom frieze (y=1..4)
    _fill(im, 3, 1, 45, 4, st1)
    _fill(im, 3, 1, 45, 2, au4)
    for x in range(4, 44, 4):
        _set(im, x, 2, au5)
        _set(im, x + 1, 2, au3)
        _set(im, x + 2, 3, au4)
        _set(im, x + 3, 2, au2)
    # Central sunburst medallion above revolving door
    _fill(im, 20, 1, 28, 4, au3)
    _fill(im, 22, 1, 26, 3, au5)
    _set(im, 23, 2, cr6)
    _set(im, 24, 2, cr6)

    # Flanking tall bronze-framed Art Deco lobby doors (x=4..14 and x=34..44, y=4..14)
    for bx0, bx1 in ((4, 14), (34, 44)):
        _fill(im, bx0, 4, bx1, 14, au2)
        _fill(im, bx0 + 1, 5, bx1 - 1, 14, gl2)
        _fill(im, bx0 + 1, 5, bx1 - 1, 7, gl1)
        # Warm golden lobby glow inside
        _fill(im, bx0 + 2, 9, bx1 - 2, 13, or4)
        _fill(im, bx0 + 3, 10, bx1 - 3, 12, au5)
        # Brass vertical center stile & decorative grille bar
        mid = (bx0 + bx1) // 2
        _fill(im, mid, 5, mid + 1, 14, au3)
        _fill(im, bx0 + 1, 8, bx1 - 1, 9, au4)
        for k in range(3):
            _set(im, bx0 + 2 + k, 7 - k, gl5)
        _set(im, bx0 + 2, 5, gl6)

    # Fluted limestone piers framing revolving drum
    for px0 in (14, 32):
        _fill(im, px0, 4, px0 + 2, 14, cr5)
        _fill(im, px0 + 1, 4, px0 + 2, 14, cr2)

    # Central curved brass-and-glass Art Deco revolving drum (x=16..32, y=4..14)
    _fill(im, 16, 4, 32, 14, au2)
    _fill(im, 17, 4, 31, 5, au5)         # curved drum brass header
    _fill(im, 17, 5, 31, 14, gl1)
    # Left & right curved glass wings
    _fill(im, 18, 6, 23, 14, gl3)
    _fill(im, 25, 6, 30, 14, gl3)
    # Warm Art Deco lobby chandelier glow behind blades
    _fill(im, 19, 8, 22, 13, or4)
    _fill(im, 26, 8, 29, 13, or4)
    _fill(im, 20, 9, 22, 12, au5)
    _fill(im, 26, 9, 28, 12, au5)
    # Diagonal specular glints on drum glass
    for k in range(4):
        _set(im, 18 + k, 10 - k, gl5)
        _set(im, 26 + k, 10 - k, gl5)
    _set(im, 19, 6, gl6)
    _set(im, 29, 6, gl6)
    # Central brushed-brass pivot spindle & horizontal push bars
    _fill(im, 23, 5, 25, 14, au3)
    _fill(im, 23, 6, 24, 13, au5)
    _fill(im, 18, 10, 23, 11, au4)
    _fill(im, 25, 10, 30, 11, au4)

    # Flush marble threshold step + dark bronze runner mat (y=14..15)
    _fill(im, 1, 14, 47, 15, sn6)
    _fill(im, 16, 14, 32, 15, rc("red", 2))
    _fill(im, 1, 15, 47, 16, sn1)
    return im


def _make_door_neoclassical_portico_3x1() -> Image.Image:
    """48x16 Wall Street neoclassical bank / historic exchange marble colonnade portico."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st3 = rc("steel", 0), rc("steel", 1), rc("steel", 3)
    wh2, wh4, wh5, wh6 = rc("white", 2), rc("white", 4), rc("white", 5), rc("white", 6)
    cw1, cw3, cw5 = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    sn1, sn3, sn5 = rc("stone", 1), rc("stone", 3), rc("stone", 5)
    au2, au4, au5 = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    gl1, gl3, gl5 = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    wd2, wd4 = rc("wood", 2), rc("wood", 4)

    # Outer classical stone entablature & recess frame
    _fill(im, 1, 0, 47, 16, st0)
    # Carved marble triangular-accented pediment cornice & frieze (y=0..4)
    _fill(im, 2, 0, 46, 1, wh6)
    _fill(im, 2, 1, 46, 3, wh4)
    _fill(im, 14, 0, 34, 2, wh6)         # raised classical center pediment crest
    # Dentil molding along cornice soffit
    for dx in range(3, 45, 2):
        _set(im, dx, 2, cw1)
        _set(im, dx + 1, 2, wh6)
    _fill(im, 2, 3, 46, 4, cw1)          # shadow beneath entablature

    # Deep recessed portico shadow wall behind columns (x=3..45, y=4..14)
    _fill(im, 3, 4, 45, 14, st1)

    # Side tall neoclassical banking hall windows (x=6..14 and x=34..42)
    for wx0, wx1 in ((7, 14), (34, 41)):
        _fill(im, wx0, 5, wx1, 13, sn3)
        _fill(im, wx0 + 1, 6, wx1 - 1, 12, gl3)
        _fill(im, wx0 + 1, 6, wx1 - 1, 8, gl1)
        _set(im, wx0 + 2, 9, gl5)
        _set(im, wx0 + 3, 8, gl5)
        _fill(im, wx0 + 1, 12, wx1 - 1, 13, wh5)

    # Center monumental bronze double bank portal (x=18..30, y=4..14)
    _fill(im, 18, 4, 30, 14, au2)
    _fill(im, 19, 5, 29, 7, gl1)         # classical fanlight transom
    _fill(im, 21, 5, 27, 6, au4)
    _fill(im, 19, 7, 29, 14, wd2)        # heavy dark bronze/mahogany double doors
    _fill(im, 20, 8, 23, 13, wd4)
    _fill(im, 25, 8, 28, 13, wd4)
    _fill(im, 23, 7, 25, 14, au2)        # center bronze astragal
    _set(im, 22, 10, au5)                # brass door handles
    _set(im, 25, 10, au5)
    # Warm banking hall lantern glow in transom
    _fill(im, 22, 6, 26, 7, au5)

    # 4 Fluted classical marble Ionic columns (x=3..6, x=14..17, x=31..34, x=42..45)
    for cx in (3, 14, 31, 42):
        _fill(im, cx, 4, cx + 3, 5, wh6)       # capital abacus
        _set(im, cx, 5, au4)                   # subtle gilded volute touch
        _set(im, cx + 2, 5, au4)
        _fill(im, cx, 5, cx + 1, 13, wh6)      # sunlit left flute
        _fill(im, cx + 1, 5, cx + 2, 13, wh4)  # mid shaft
        _fill(im, cx + 2, 5, cx + 3, 13, cw3)  # shaded right flute
        _fill(im, cx, 13, cx + 3, 14, wh5)     # moulded column base

    # Wide flush marble temple steps (y=14..15)
    _fill(im, 1, 14, 47, 15, wh6)
    _fill(im, 2, 15, 46, 16, cw3)
    _fill(im, 18, 14, 30, 15, sn5)
    return im


def _make_win_artdeco_brass_2x1() -> Image.Image:
    """32x16 Tall Art Deco bronze-spandrel & limestone-fin double skyscraper window bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st0, st1, st2 = rc("steel", 0), rc("steel", 1), rc("steel", 2)
    cr2, cr4, cr6 = rc("cream", 2), rc("cream", 4), rc("cream", 6)
    au1, au2, au3, au4, au5 = (
        rc("yellow", 1), rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5),
    )
    gl1, gl2, gl3, gl5, gl6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3), rc("glass", 5), rc("glass", 6),
    )
    tl2, tl3 = rc("teal", 2), rc("teal", 3)
    or4 = rc("orange", 4)

    # Outer limestone & dark-bronze recessed bay casing (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, st1)
    # Sunlit top limestone lintel + Art Deco brass spandrel strip
    _fill(im, 1, 1, 31, 2, cr6)
    _fill(im, 2, 2, 30, 4, au2)
    for x in range(3, 29, 3):
        _set(im, x, 2, au4)
        _set(im, x + 1, 3, au3)

    # Twin recessed tall glass bays (x=3..14 and x=18..29, y=4..13)
    for bx0, bx1 in ((3, 14), (18, 29)):
        _fill(im, bx0, 4, bx1, 13, gl2)
        _fill(im, bx0, 4, bx1, 6, gl1)
        _fill(im, bx0, 6, bx1, 9, tl2)
        # Crisp diagonal sky reflection
        for k in range(4):
            _set(im, bx0 + 1 + k, 9 - k, gl5)
            _set(im, bx0 + 2 + k, 9 - k, tl3)
        _set(im, bx0 + 2, 5, gl6)
        # Warm amber executive-office desk glow on lower right pane
        if bx0 == 3:
            _fill(im, bx0 + 6, 10, bx1 - 1, 12, or4)
            _fill(im, bx0 + 7, 10, bx1 - 2, 11, au5)
        else:
            _fill(im, bx0 + 1, 10, bx0 + 5, 12, or4)
            _set(im, bx0 + 2, 10, au5)
        # Vertical brass casement mullion + horizontal transom bar
        mid = (bx0 + bx1) // 2
        _fill(im, mid, 4, mid + 1, 13, au2)
        _fill(im, bx0, 8, bx1, 9, st2)

    # Vertical Art Deco fluted limestone piers (left, center fin, right)
    _fill(im, 1, 2, 3, 14, cr4)
    _fill(im, 1, 2, 2, 14, cr6)
    _fill(im, 14, 2, 18, 14, cr4)
    _fill(im, 15, 2, 16, 14, cr6)        # raised center Art Deco vertical fin
    _fill(im, 17, 2, 18, 14, cr2)
    _fill(im, 29, 2, 31, 14, cr4)
    _fill(im, 30, 2, 31, 14, cr2)

    # Bottom bronze sill + under-sill shadow
    _fill(im, 1, 13, 31, 14, au4)
    _fill(im, 1, 14, 31, 15, st0)
    return im


def _make_prop_marquee_broadway_3x1() -> Image.Image:
    """48x16 Classic Midtown Broadway theater / Fifth Ave hotel illuminated marquee canopy."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st3 = rc("steel", 0), rc("steel", 1), rc("steel", 3)
    rd1, rd2, rd3, rd4, rd5 = (
        rc("red", 1), rc("red", 2), rc("red", 3), rc("red", 4), rc("red", 5),
    )
    au2, au3, au4, au5 = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    cr5, cr6 = rc("cream", 5), rc("cream", 6)
    wh6 = rc("white", 6)
    or4 = rc("orange", 4)

    # Outer cantilevered Art Deco marquee cornice & crimson/gold body (x=1..47, y=2..14)
    _fill(im, 1, 2, 47, 14, st0)
    # Raised decorative Art Deco stepped crown crest centered on marquee top (x=15..33, y=0..3)
    _fill(im, 15, 1, 33, 3, st0)
    _fill(im, 19, 0, 29, 2, au4)
    _fill(im, 16, 1, 32, 3, rd3)
    _fill(im, 21, 0, 27, 2, au5)

    # Upper brushed-gold bezel + chased marquee light bulbs along y=3
    _fill(im, 2, 2, 46, 3, au4)
    _fill(im, 2, 3, 46, 4, rd2)
    for bx in range(3, 46, 3):
        _set(im, bx, 3, wh6)
        if bx + 1 < 46:
            _set(im, bx + 1, 3, au5)

    # Bright backlit cream marquee reader-board fascia (x=4..44, y=4..10) — abstract bars, zero logos
    _fill(im, 2, 4, 46, 10, rd3)
    _fill(im, 4, 4, 44, 10, cr6)
    _fill(im, 4, 4, 44, 5, cr5)
    # Abstract geometric pixel marquee headline rhythm (zero real brand text)
    for x0, x1, col in (
        (6, 11, rd3), (12, 16, rd2), (18, 25, rd3), (27, 32, rd2), (34, 42, rd3),
    ):
        _fill(im, x0, 5, x1, 7, col)
        _set(im, x0 + 1, 5, cr6)
    for x0, x1, col in (
        (8, 14, st1), (16, 22, rd4), (24, 31, st1), (33, 40, rd4),
    ):
        _fill(im, x0, 8, x1, 9, col)

    # Side crimson & gold Art Deco chevron end-caps
    for ex in (2, 44):
        _fill(im, ex, 4, ex + 2, 10, rd4)
        _set(im, ex, 5, au5)
        _set(im, ex + 1, 7, au5)
        _set(im, ex, 9, au5)

    # Lower chased gold bulb trim (y=10..12) + glowing warm underside soffit (y=12..14)
    _fill(im, 2, 10, 46, 11, au3)
    for bx in range(3, 46, 3):
        _set(im, bx, 10, wh6)
    _fill(im, 3, 11, 45, 13, or4)
    for lx in range(6, 43, 6):
        _fill(im, lx, 11, lx + 2, 13, au5)
    _fill(im, 2, 13, 46, 14, st1)        # bottom lip shadow
    return im


def _make_prop_broadcast_spire_2x2() -> Image.Image:
    """32x32 Grounded Manhattan rooftop equipment plinth + red/white aviation lattice broadcast mast."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st0, st1, st2, st3, st4, st5, st6 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 3),
        rc("steel", 4), rc("steel", 5), rc("steel", 6),
    )
    cn2, cn4, cn5, cn6 = rc("concrete", 2), rc("concrete", 4), rc("concrete", 5), rc("concrete", 6)
    rd2, rd4, rd5 = rc("red", 2), rc("red", 4), rc("red", 5)
    wh4, wh5, wh6 = rc("white", 4), rc("white", 5), rc("white", 6)
    au5 = rc("yellow", 5)

    # Grounded concrete & steel rooftop transmission house plinth (x=4..28, y=23..31)
    _fill(im, 4, 23, 28, 31, st0)
    _fill(im, 5, 24, 27, 26, cn6)        # sunlit top slab
    _fill(im, 5, 26, 27, 30, cn4)        # front concrete face
    _fill(im, 5, 26, 7, 30, cn5)         # sunlit left edge
    _fill(im, 25, 26, 27, 30, cn2)       # shaded right edge
    # Louvered transmitter vent grilles on plinth face
    for vx in (7, 13, 19):
        _fill(im, vx, 27, vx + 4, 29, st1)
        _fill(im, vx + 1, 27, vx + 3, 28, st4)

    # Heavy steel A-frame lattice base rising from plinth (y=13..24)
    for y in range(13, 24):
        half = 2 + (y - 13) // 2         # widens from half=2 at y=13 to half=7 at y=23
        lx = 16 - half
        rx = 15 + half
        band_red = ((y // 3) % 2 == 0)
        col_hi = rd5 if band_red else wh6
        col_mid = rd4 if band_red else wh4
        col_lo = rd2 if band_red else st3
        _fill(im, lx, y, lx + 2, y + 1, col_hi)
        _fill(im, rx - 1, y, rx + 1, y + 1, col_lo)
        if y % 3 == 0:
            _fill(im, lx + 1, y, rx, y + 1, col_mid)
        else:
            # Diagonal steel cross-bracing
            t = (y - 13) % 3
            cx1 = lx + 1 + t
            cx2 = rx - 1 - t
            _set(im, cx1, y, st4)
            _set(im, cx2, y, st2)

    # Mid-height microwave broadcast gallery ring (x=10..22, y=12..15)
    _fill(im, 10, 12, 22, 15, st1)
    _fill(im, 11, 12, 21, 13, st6)
    _fill(im, 11, 13, 21, 14, st4)
    # Flanking compact microwave drums attached directly to gallery ring
    _fill(im, 8, 12, 11, 15, st1)
    _fill(im, 9, 13, 10, 14, wh6)
    _fill(im, 21, 12, 24, 15, st1)
    _fill(im, 22, 13, 23, 14, wh5)

    # Upper tapered red-and-white broadcast spire mast (x=14..18, y=2..12)
    for y in range(2, 12):
        band_red = ((y // 2) % 2 == 0)
        c_l = rd5 if band_red else wh6
        c_r = rd2 if band_red else st4
        if y >= 7:
            _fill(im, 14, y, 16, y + 1, c_l)
            _fill(im, 16, y, 18, y + 1, c_r)
        else:
            _set(im, 15, y, c_l)
            _set(im, 16, y, c_r)
    # Secondary upper cross-bar & glowing red aviation warning beacon at tip (y=0..2)
    _fill(im, 13, 6, 19, 7, st5)
    _set(im, 15, 1, rd5)
    _set(im, 16, 1, rd4)
    _set(im, 15, 0, au5)
    _set(im, 16, 0, rd5)
    return im


def build_bespoke_parts() -> list[str]:
    builders = {
        "m035_crown_artdeco_spire_3x2": _make_crown_artdeco_spire_3x2,
        "m035_door_artdeco_revolving_3x1": _make_door_artdeco_revolving_3x1,
        "m035_door_neoclassical_portico_3x1": _make_door_neoclassical_portico_3x1,
        "m035_win_artdeco_brass_2x1": _make_win_artdeco_brass_2x1,
        "m035_prop_marquee_broadway_3x1": _make_prop_marquee_broadway_3x1,
        "m035_prop_broadcast_spire_2x2": _make_prop_broadcast_spire_2x2,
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
    """Declarative stamp builder enforcing >=2 roof rows, grounded rooftop props, and flush doors."""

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
        """Stamp wall spans for rows y0..y1 (inclusive). Bottom building row uses gf_* if include_gf=True."""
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
# 20 Distinct Manhattan / Chicago Art Deco Towers, Glass Skyscrapers & Banks
# ---------------------------------------------------------------------------

def build_all_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Stepped Limestone Art Deco Skyscraper (11x14) — 3-tier classic Manhattan ziggurat
    b = TowerBuilder("m035_stepped_artdeco_tower", 11, 14)
    # Tier 1: Base 11w (y=9..13, 2-row deck y=9..10)
    b.deck("us_deck_conc", 0, 9, 11, 2)
    b.wall_rows("us_wall_artdeco", 0, 11, 13, 11, include_gf=True)
    # Tier 2: Mid shaft 9w (x=1..9, y=5..10, 2-row deck y=5..6)
    b.deck("us_deck_conc", 1, 5, 9, 2)
    b.wall_rows("us_wall_artdeco", 1, 7, 10, 9)
    # Tier 3: Upper crown shaft 7w (x=2..8, y=0..6, 3-row crown deck y=0..2)
    b.deck("us_deck_conc", 2, 0, 7, 3)
    b.wall_rows("us_wall_artdeco", 2, 3, 6, 7)
    # Grounded crown spire + setback mechanicals
    b.roof_prop("m035_crown_artdeco_spire_3x2", 4, 0, 3, 2)
    b.roof_prop("us_prop_antenna", 3, 1, 1, 1)
    b.roof_prop("us_prop_antenna", 7, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 0, 9, 1, 1)
    b.roof_prop("us_prop_hvac", 10, 9, 1, 1)
    # Vertical Art Deco brass windows across all 3 tiers (symmetric around x=5)
    for y in (3, 4, 5):
        b.win_row("m035_win_artdeco_brass_2x1", [3, 6], y)
    for y in (7, 8, 9):
        b.win_row("m035_win_artdeco_brass_2x1", [2, 7], y)
        b.win_row("us_win_sash_lit", [5], y)
        b.win_row("us_win_sash", [4, 6], y)
    b.win_row("us_win_arched", [1, 2, 4, 5, 6, 8, 9], 11)
    b.win_row("us_win_sash_lit", [1, 9], 12)
    b.win_row("m035_win_artdeco_brass_2x1", [2, 7], 12)
    b.win_row("us_win_arched", [4, 5, 6], 12)
    b.stamp("us_win_shop_2x1", 1, 13)
    b.stamp("us_win_shop_2x1", 8, 13)
    b.door("m035_door_artdeco_revolving_3x1", 4, dw=3)
    buildings.append(b.build(
        name_ko="맨해튼 계단식 아트데코 마천루",
        name_en="Stepped Limestone Art Deco Skyscraper",
        category="office", style="us_artdeco", interior="office",
        tags=["아트데코", "마천루", "계단식타워", "석회암", "맨해튼", "art-deco", "skyscraper", "setback", "manhattan"],
    ))

    # 2. Glass-and-Steel Midtown HQ (12x13) — Sleek Park Ave curtain-wall corporate headquarters
    b = TowerBuilder("m035_midtown_glass_hq", 12, 13)
    b.deck("us_deck_metal", 0, 0, 12, 3)
    b.wall_rows("us_wall_glass", 0, 3, 11, 12)
    b.wall_rows("gl_wall_civic_white", 0, 12, 12, 12, include_gf=True)
    # Grounded mechanical penthouse + HVAC bank + antenna
    b.roof_prop("us_prop_penthouse_2x2", 5, 0, 2, 2)
    b.roof_prop("us_prop_hvac", 2, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 3, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 8, 1, 1, 1)
    b.roof_prop("us_prop_antenna", 9, 0, 1, 1)
    b.roof_prop("gl_prop_sat_dish", 1, 0, 1, 1)
    # Alternating gleaming steel ribbon windows and executive brass-framed glass bays
    for y in (4, 6, 8, 10):
        b.win_row("us_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], y)
    for y in (5, 7, 9):
        b.win_row("m035_win_artdeco_brass_2x1", [1, 4, 6, 9], y)
    b.win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 11)
    b.stamp("gl_win_shop_2x1", 2, 12)
    b.stamp("gl_win_shop_2x1", 8, 12)
    b.door("gl_door_terminal_2x1", 5, dw=2)
    buildings.append(b.build(
        name_ko="미드타운 글래스 본사 타워",
        name_en="Glass-and-Steel Midtown HQ",
        category="office", style="us_midtown", interior="office",
        tags=["미드타운", "유리빌딩", "본사", "오피스", "커튼월", "midtown", "glass-tower", "corporate-hq", "park-ave"],
    ))

    # 3. Wall Street Neoclassical Bank (13x10) — Monumental marble temple of finance
    b = TowerBuilder("m035_wall_street_bank", 13, 10)
    b.deck("gl_deck_conc", 0, 0, 13, 3)
    b.wall_rows("gl_wall_civic_white", 0, 3, 9, 13, include_gf=True)
    # Classical rooftop rotunda dome flanked by skylights & mechanicals
    b.roof_prop("gl_prop_dome_2x2", 5, 0, 2, 2)
    b.roof_prop("us_prop_skylight_2x1", 2, 1, 2, 1)
    b.roof_prop("us_prop_skylight_2x1", 9, 1, 2, 1)
    b.roof_prop("us_prop_hvac", 1, 0, 1, 1)
    b.roof_prop("us_prop_hvac", 11, 0, 1, 1)
    # Classical civic plaque + grand arched temple colonnade windows
    b.stamp("gl_sign_civic_2x1", 5, 3)
    b.win_row("us_win_sash", [1, 2, 3, 9, 10, 11], 4)
    for y in (5, 6, 7):
        b.win_row("us_win_arched", [1, 3, 5, 7, 9, 11], y)
    b.win_row("us_win_arched", [1, 2, 4, 8, 10, 11], 8)
    b.stamp("us_win_arched", 1, 9)
    b.stamp("us_win_arched", 3, 9)
    b.stamp("us_win_arched", 9, 9)
    b.stamp("us_win_arched", 11, 9)
    b.door("m035_door_neoclassical_portico_3x1", 5, dw=3)
    buildings.append(b.build(
        name_ko="월스트리트 신고전주의 은행",
        name_en="Wall Street Neoclassical Bank",
        category="civic", style="us_neoclassical", interior="bank",
        tags=["월스트리트", "은행", "금융", "신고전주의", "대리석", "wall-street", "bank", "neoclassical", "finance"],
    ))

    # 4. Chicago Red-Brick & Terracotta Highrise (10x12) — Early Chicago School masonry tower
    b = TowerBuilder("m035_chicago_brick_highrise", 10, 12)
    b.deck("us_deck_tar", 0, 0, 10, 3)
    b.wall_rows("us_wall_brownstone", 0, 3, 10, 10)
    b.wall_rows("gl_wall_sandstone", 0, 11, 11, 10, include_gf=True)
    # Iconic American rooftop wooden water tower + brick chimney + skylight
    b.roof_prop("us_prop_water_tower_2x2", 1, 0, 2, 2)
    b.roof_prop("us_prop_skylight_2x1", 4, 1, 2, 1)
    b.roof_prop("us_prop_chimney", 8, 0, 1, 1)
    b.roof_prop("us_prop_hvac", 7, 1, 1, 1)
    # Signature Chicago School projecting bay windows + classic double-hung sash windows
    for y in (4, 6, 8):
        b.win_row("us_win_bay_2x1", [1, 4, 7], y)
    for y in (5, 7, 9):
        b.win_row("us_win_sash", [1, 2, 5, 7], y)
        b.win_row("us_win_sash_lit", [4, 8] if y % 2 == 1 else [3, 6], y)
    # Exterior wrought-iron fire escape on right bay
    b.stamp("us_prop_fire_escape_1x2", 9, 5)
    b.stamp("us_prop_fire_escape_1x2", 9, 8)
    b.win_row("us_win_arched", [1, 2, 7, 8], 10)
    b.stamp("us_win_shop_2x1", 1, 11)
    b.stamp("us_win_shop_2x1", 7, 11)
    b.stamp("us_awning_green_2x1", 4, 10)
    b.door("us_door_lobby_2x1", 4, dw=2)
    buildings.append(b.build(
        name_ko="시카고 적벽돌 테라코타 고층빌딩",
        name_en="Chicago Red-Brick & Terracotta Highrise",
        category="office", style="us_chicago", interior="office",
        tags=["시카고", "적벽돌", "테라코타", "고층빌딩", "비상계단", "chicago", "brick-highrise", "terracotta", "office"],
    ))

    # 5. Fifth Avenue Flagship Department Store (15x10) — Opulent Manhattan retail palace
    b = TowerBuilder("m035_fifth_ave_flagship", 15, 10)
    b.deck("us_deck_conc", 0, 0, 15, 3)
    b.wall_rows("gl_wall_sandstone", 0, 3, 9, 15, include_gf=True)
    # Central Art Deco limestone flagship frontispiece (x=4..10, width 7 centered)
    b.wall_rows("us_wall_artdeco", 4, 3, 9, 7, include_gf=True)
    # Rooftop penthouse + twin skylights + HVAC
    b.roof_prop("us_prop_penthouse_2x2", 6, 0, 2, 2)
    b.roof_prop("us_prop_skylight_2x1", 2, 1, 2, 1)
    b.roof_prop("us_prop_skylight_2x1", 11, 1, 2, 1)
    b.roof_prop("us_prop_hvac", 1, 0, 1, 1)
    b.roof_prop("us_prop_hvac", 13, 0, 1, 1)
    # Upper gallery brass windows & arched salon windows (symmetric around x=7)
    for y in (4, 5, 6):
        b.win_row("m035_win_artdeco_brass_2x1", [5, 8], y)
        b.win_row("us_win_arched", [1, 3, 7, 11, 13], y)
    b.win_row("us_win_sash_lit", [1, 3, 11, 13], 7)
    b.win_row("us_win_arched", [5, 7, 9], 7)
    # Grand Broadway/Fifth Ave marquee over central revolving entrance + striped luxury awnings
    b.stamp("m035_prop_marquee_broadway_3x1", 6, 8)
    b.stamp("us_awning_red_2x1", 1, 8)
    b.stamp("us_awning_red_2x1", 12, 8)
    b.stamp("us_win_shop_2x1", 3, 9)
    b.stamp("us_win_shop_2x1", 10, 9)
    b.door("us_door_lobby_2x1", 1, dw=2)
    b.door("m035_door_artdeco_revolving_3x1", 6, dw=3)
    b.door("us_door_lobby_2x1", 12, dw=2)
    buildings.append(b.build(
        name_ko="피프스 애비뉴 플래그십 백화점",
        name_en="Fifth Avenue Flagship Department Store",
        category="commercial", style="us_artdeco", interior="shop",
        tags=["피프스애비뉴", "백화점", "플래그십", "명품", "쇼핑", "fifth-avenue", "department-store", "flagship", "retail"],
    ))

    # 6. Grand Art Deco Luxury Hotel (13x13) — Waldorf-Astoria inspired grand setback hotel
    b = TowerBuilder("m035_artdeco_luxury_hotel", 13, 13)
    # Broad hotel ballroom podium (13w, y=7..12, 2-row deck y=7..8)
    b.deck("us_deck_conc", 0, 7, 13, 2)
    b.wall_rows("gl_wall_sandstone", 0, 9, 12, 13, include_gf=True)
    # Rising Art Deco guestroom tower (9w, x=2..10, y=0..8, 3-row crown deck y=0..2)
    b.deck("us_deck_conc", 2, 0, 9, 3)
    b.wall_rows("us_wall_artdeco", 2, 3, 8, 9)
    # Grounded centered Art Deco crown + terrace HVACs
    b.roof_prop("m035_crown_artdeco_spire_3x2", 5, 0, 3, 2)
    b.roof_prop("us_prop_hvac", 3, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 9, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 1, 7, 1, 1)
    b.roof_prop("us_prop_hvac", 11, 7, 1, 1)
    # Warm lit luxury guest suites (symmetric around x=6)
    for y in (3, 5, 7):
        b.win_row("m035_win_artdeco_brass_2x1", [3, 8], y)
        b.win_row("us_win_sash_lit", [6], y)
        b.win_row("us_win_sash", [5, 7], y)
    for y in (4, 6):
        b.win_row("us_win_sash", [3, 5, 7, 9], y)
        b.win_row("us_win_sash_lit", [4, 6, 8], y)
    # Ballroom arched windows on podium
    for y in (9, 10):
        b.win_row("us_win_arched", [1, 3, 5, 7, 9, 11], y)
    # Valet hotel marquee canopy + flanking boutique awnings
    b.stamp("m035_prop_marquee_broadway_3x1", 5, 11)
    b.stamp("us_awning_green_2x1", 1, 11)
    b.stamp("us_awning_green_2x1", 10, 11)
    b.stamp("us_win_shop_2x1", 1, 12)
    b.stamp("us_win_shop_2x1", 10, 12)
    b.door("m035_door_artdeco_revolving_3x1", 5, dw=3)
    buildings.append(b.build(
        name_ko="그랜드 아트데코 럭셔리 호텔",
        name_en="Grand Art Deco Luxury Hotel",
        category="hotel", style="us_artdeco", interior="hotel",
        tags=["럭셔리호텔", "아트데코", "맨해튼", "특급호텔", "월도프", "luxury-hotel", "art-deco", "manhattan", "hotel"],
    ))

    # 7. Media & Newspaper Skyscraper (10x13) — Midtown/Times Square press tower
    b = TowerBuilder("m035_media_newspaper_tower", 10, 13)
    # Lower newsroom & press hall (10w, y=7..12, 2-row deck y=7..8)
    b.deck("us_deck_tar", 0, 7, 10, 2)
    b.wall_rows("us_wall_artdeco", 0, 9, 12, 10, include_gf=True)
    # Stepped editorial tower (8w, x=1..8, y=0..8, 3-row roof deck y=0..2)
    b.deck("us_deck_conc", 1, 0, 8, 3)
    b.wall_rows("us_wall_artdeco", 1, 3, 8, 8)
    # Vertical glass newsroom elevator spine (x=4..5)
    b.wall_rows("us_wall_glass", 4, 3, 10, 2)
    # Grounded broadcast mast + satellite dish + HVAC
    b.roof_prop("m035_prop_broadcast_spire_2x2", 4, 0, 2, 2)
    b.roof_prop("gl_prop_sat_dish", 2, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 7, 1, 1, 1)
    b.roof_prop("us_prop_antenna", 7, 0, 1, 1)
    # Editorial & glass-core windows
    for y in (3, 5, 7):
        b.win_row("us_win_sash_lit", [2, 7], y)
        b.win_row("us_win_ribbon", [4, 5], y)
    for y in (4, 6, 8):
        b.win_row("us_win_sash", [2, 7], y)
        b.win_row("us_win_ribbon", [4, 5], y)
    b.win_row("m035_win_artdeco_brass_2x1", [1, 7], 9)
    b.win_row("us_win_ribbon", [4, 5], 9)
    b.win_row("us_win_sash_lit", [1, 2, 7, 8], 10)
    # Illuminated press marquee over main lobby
    b.stamp("m035_prop_marquee_broadway_3x1", 3, 11)
    b.stamp("us_win_shop_2x1", 1, 12)
    b.stamp("us_win_shop_2x1", 7, 12)
    b.door("us_door_lobby_2x1", 4, dw=2)
    buildings.append(b.build(
        name_ko="미드타운 미디어·신문사 타워",
        name_en="Media & Newspaper Skyscraper",
        category="office", style="us_artdeco", interior="office",
        tags=["신문사", "미디어", "방송", "언론", "마천루", "media", "newspaper", "press-tower", "times-square"],
    ))

    # 8. Twin-Setback Corporate Tower (13x13) — Shared neoclassical podium + twin rising towers
    b = TowerBuilder("m035_twin_setback_corporate", 13, 13)
    # Wide 13w granite & limestone corporate podium (y=7..12, 2-row deck y=7..8)
    b.deck("gl_deck_conc", 0, 7, 13, 2)
    b.wall_rows("gl_wall_civic_white", 0, 9, 12, 13, include_gf=True)
    # Left & right twin 5w rising setback towers (x=0..4 and x=8..12, y=0..8, 3-row roof decks)
    b.deck("us_deck_conc", 0, 0, 5, 3)
    b.wall_rows("us_wall_artdeco", 0, 3, 8, 5)
    b.deck("us_deck_conc", 8, 0, 5, 3)
    b.wall_rows("us_wall_artdeco", 8, 3, 8, 5)
    # Grounded twin tower rooftop crowns/penthouses + central podium skylight
    b.roof_prop("us_prop_penthouse_2x2", 1, 0, 2, 2)
    b.roof_prop("us_prop_antenna", 3, 0, 1, 1)
    b.roof_prop("us_prop_penthouse_2x2", 10, 0, 2, 2)
    b.roof_prop("us_prop_antenna", 9, 0, 1, 1)
    b.roof_prop("us_prop_skylight_2x1", 5, 7, 2, 1)
    # Synchronized Art Deco windows on both towers
    for y in (3, 5, 7):
        b.win_row("m035_win_artdeco_brass_2x1", [1, 9], y)
        b.win_row("us_win_sash_lit", [3, 11], y)
    for y in (4, 6):
        b.win_row("us_win_sash", [1, 2, 3, 9, 10, 11], y)
    # Podium executive colonnade
    for y in (9, 10):
        b.win_row("us_win_arched", [1, 3, 5, 7, 9, 11], y)
    b.stamp("us_win_shop_2x1", 3, 12)
    b.stamp("us_win_shop_2x1", 8, 12)
    b.door("us_door_lobby_2x1", 1, dw=2)
    b.door("m035_door_artdeco_revolving_3x1", 5, dw=3)
    b.door("us_door_lobby_2x1", 10, dw=2)
    buildings.append(b.build(
        name_ko="트윈 셋백 코퍼레이트 타워",
        name_en="Twin-Setback Corporate Tower",
        category="office", style="us_artdeco", interior="office",
        tags=["쌍둥이빌딩", "트윈타워", "코퍼레이트", "오피스", "기업본사", "twin-tower", "corporate", "setback", "office"],
    ))

    # 9. Rooftop-Helipad Financial HQ (13x13) — PanAm / Wall St financial tower with 3x3 helipad
    b = TowerBuilder("m035_helipad_financial_hq", 13, 13)
    # Wide 4-row steel flight deck (y=0..3) so 3x3 helipad sits safely inside parapet
    b.deck("gl_deck_steel", 0, 0, 13, 4)
    b.wall_rows("gl_wall_glass_dubai", 0, 4, 11, 13)
    b.wall_rows("gl_wall_civic_white", 0, 12, 12, 13, include_gf=True)
    # Grounded 3x3 helipad centered on flight deck + flanking mechanicals & comms
    b.roof_prop("gl_prop_helipad_3x3", 5, 0, 3, 3)
    b.roof_prop("us_prop_hvac", 1, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 2, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 10, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 11, 1, 1, 1)
    b.roof_prop("us_prop_antenna", 2, 0, 1, 1)
    b.roof_prop("gl_prop_sat_dish", 10, 0, 1, 1)
    # Gleaming Wall Street trading-floor curtain-wall bands
    for y in (5, 7, 9):
        b.win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], y)
    for y in (6, 8, 10):
        b.win_row("m035_win_artdeco_brass_2x1", [1, 4, 7, 10], y)
    b.win_row("us_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 11)
    # Triple financial lobby entrances
    b.stamp("gl_win_shop_2x1", 3, 12)
    b.stamp("gl_win_shop_2x1", 8, 12)
    b.door("gl_door_terminal_2x1", 1, dw=2)
    b.door("m035_door_artdeco_revolving_3x1", 5, dw=3)
    b.door("gl_door_terminal_2x1", 10, dw=2)
    buildings.append(b.build(
        name_ko="헬기장 금융 본사 타워",
        name_en="Rooftop-Helipad Financial HQ",
        category="office", style="us_midtown", interior="bank",
        tags=["헬기장", "금융본사", "월스트리트", "초고층", "오피스", "helipad", "financial-hq", "skyscraper", "wall-street"],
    ))

    # 10. Broadway Theater & Office Tower (11x12) — Historic theater marquee base + office shaft
    b = TowerBuilder("m035_broadway_theater_tower", 11, 12)
    # Theater auditorium podium (11w, y=7..11, 2-row tar deck y=7..8)
    b.deck("us_deck_tar", 0, 7, 11, 2)
    b.wall_rows("us_wall_brownstone", 0, 9, 11, 11, include_gf=True)
    # Setback limestone office tower above theater (7w, x=2..8, y=0..8, 2-row deck y=0..1)
    b.deck("us_deck_tar", 2, 0, 7, 2)
    b.wall_rows("us_wall_artdeco", 2, 2, 8, 7)
    # Grounded NYC wooden water tower + HVAC + antenna
    b.roof_prop("us_prop_water_tower_2x2", 3, 0, 2, 2)
    b.roof_prop("us_prop_hvac", 6, 0, 1, 1)
    b.roof_prop("us_prop_antenna", 7, 0, 1, 1)
    b.roof_prop("us_prop_hvac", 1, 7, 1, 1)
    b.roof_prop("us_prop_hvac", 9, 7, 1, 1)
    # Office shaft windows
    for y in (3, 5, 7):
        b.win_row("m035_win_artdeco_brass_2x1", [3, 6], y)
    for y in (4, 6):
        b.win_row("us_win_sash_lit", [3, 5, 7], y)
        b.win_row("us_win_sash", [4, 6], y)
    # Theater facade mezzanine + iconic Broadway illuminated marquee & crimson awnings
    b.win_row("us_win_arched", [1, 3, 5, 7, 9], 9)
    b.stamp("m035_prop_marquee_broadway_3x1", 4, 10)
    b.stamp("us_awning_red_2x1", 1, 10)
    b.stamp("us_awning_red_2x1", 8, 10)
    b.stamp("us_win_shop_2x1", 1, 11)
    b.stamp("us_win_shop_2x1", 8, 11)
    b.door("m035_door_artdeco_revolving_3x1", 4, dw=3)
    buildings.append(b.build(
        name_ko="브로드웨이 극장·오피스 타워",
        name_en="Broadway Theater & Office Tower",
        category="entertainment", style="us_broadway", interior="shop",
        tags=["브로드웨이", "극장", "뮤지컬", "마키간판", "복합타워", "broadway", "theater", "marquee", "manhattan"],
    ))

    # 11. Modern Tech-Hub Glass Tower (11x12) — Asymmetric stepped Hudson Yards / Silicon Alley tower
    b = TowerBuilder("m035_tech_hub_glass_tower", 11, 12)
    # Lower full-width innovation podium (11w, y=5..11, 2-row metal deck y=5..6)
    b.deck("us_deck_metal", 0, 5, 11, 2)
    b.wall_rows("us_wall_glass", 0, 7, 11, 11, include_gf=True)
    # Asymmetric right-offset sleek glass tower (7w, x=4..10, y=0..6, 3-row steel deck y=0..2)
    b.deck("gl_deck_steel", 4, 0, 7, 3)
    b.wall_rows("gl_wall_glass_dubai", 4, 3, 6, 7)
    # Eco-solar arrays, rooftop skylight & comms on both roof levels
    b.roof_prop("gl_prop_solar_2x1", 5, 1, 2, 1)
    b.roof_prop("gl_prop_solar_2x1", 8, 1, 2, 1)
    b.roof_prop("gl_prop_sat_dish", 5, 0, 1, 1)
    b.roof_prop("us_prop_antenna", 9, 0, 1, 1)
    b.roof_prop("gl_prop_skylight_2x1", 1, 5, 2, 1)
    # Continuous high-tech curtain glass bands
    for y in (3, 4, 5):
        b.win_row("gl_win_ribbon", [5, 6, 7, 8, 9], y)
    for y in (7, 9):
        b.win_row("us_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], y)
    for y in (8, 10):
        b.win_row("gl_win_factory_2x1", [1, 4, 7], y)
    b.stamp("gl_win_shop_2x1", 1, 11)
    b.stamp("gl_win_shop_2x1", 8, 11)
    b.stamp("gl_awning_teal_2x1", 4, 10)
    b.door("gl_door_terminal_2x1", 4, dw=2)
    buildings.append(b.build(
        name_ko="실리콘 앨리 테크허브 글래스 타워",
        name_en="Modern Tech-Hub Glass Tower",
        category="office", style="us_modern", interior="office",
        tags=["테크허브", "IT사옥", "유리타워", "허드슨야드", "친환경", "tech-hub", "glass-tower", "modern", "silicon-alley"],
    ))

    # 12. Sleek Black-Steel Miesian Tower (10x14) — Seagram / Chicago Lake Shore black-steel monolith
    b = TowerBuilder("m035_miesian_black_steel_tower", 10, 14)
    b.deck("gl_deck_steel", 0, 0, 10, 3)
    b.wall_rows("gl_wall_industrial", 0, 3, 12, 10)
    b.wall_rows("gl_wall_civic_white", 0, 13, 13, 10, include_gf=True)
    # Disciplined centered Miesian rooftop mechanical box & twin steel vents
    b.roof_prop("us_prop_penthouse_2x2", 4, 0, 2, 2)
    b.roof_prop("gl_prop_hvac", 1, 1, 1, 1)
    b.roof_prop("gl_prop_hvac", 8, 1, 1, 1)
    b.roof_prop("us_prop_antenna", 7, 0, 1, 1)
    # Strict modular International Style bronze/steel I-beam window grid
    for y in (4, 6, 8, 10, 12):
        b.win_row("us_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], y)
    for y in (5, 7, 9, 11):
        b.win_row("gl_win_factory_2x1", [1, 4, 7], y)
    # Clean symmetric recessed plaza colonnade lobby
    b.stamp("gl_win_shop_2x1", 1, 13)
    b.stamp("gl_win_shop_2x1", 7, 13)
    b.door("gl_door_terminal_2x1", 4, dw=2)
    buildings.append(b.build(
        name_ko="미스 양식 블랙스틸 모놀리스 타워",
        name_en="Sleek Black-Steel Miesian Tower",
        category="office", style="us_miesian", interior="office",
        tags=["미스반데어로에", "블랙스틸", "국제주의", "모놀리스", "마천루", "miesian", "black-steel", "seagram", "skyscraper"],
    ))

    # 13. Historic Exchange Building (15x11) — NYSE / Chicago Board of Trade monumental exchange
    b = TowerBuilder("m035_historic_exchange", 15, 11)
    # Broad 15w neoclassical exchange hall (y=5..10, 2-row deck y=5..6)
    b.deck("gl_deck_conc", 0, 5, 15, 2)
    b.wall_rows("gl_wall_civic_white", 0, 7, 10, 15, include_gf=True)
    # Upper stepped Art Deco trading-council attic (9w, x=3..11, y=0..6, 3-row deck y=0..2)
    b.deck("us_deck_conc", 3, 0, 9, 3)
    b.wall_rows("us_wall_artdeco", 3, 3, 6, 9)
    # Grounded exchange twin skylights + central cupola dome + terrace HVACs
    b.roof_prop("gl_prop_dome_2x2", 6, 0, 2, 2)
    b.roof_prop("us_prop_skylight_2x1", 4, 1, 2, 1)
    b.roof_prop("us_prop_skylight_2x1", 9, 1, 2, 1)
    b.roof_prop("us_prop_hvac", 1, 5, 1, 1)
    b.roof_prop("us_prop_hvac", 13, 5, 1, 1)
    # Upper Art Deco attic bays + civic crest (symmetric around x=7)
    b.win_row("m035_win_artdeco_brass_2x1", [4, 9], 3)
    b.win_row("us_win_arched", [7], 3)
    b.win_row("us_win_arched", [4, 6, 8, 10], 5)
    b.stamp("gl_sign_civic_2x1", 6, 7)
    # Monumental lower colonnade windows
    for y in (8, 9):
        b.win_row("us_win_arched", [1, 2, 4, 6, 8, 10, 12, 13], y)
    b.stamp("us_win_arched", 4, 10)
    b.stamp("us_win_arched", 10, 10)
    # Triple ceremonial entrances (perfectly centered portico + twin civic side portals)
    b.door("gl_door_civic_2x1", 1, dw=2)
    b.door("m035_door_neoclassical_portico_3x1", 6, dw=3)
    b.door("gl_door_civic_2x1", 12, dw=2)
    buildings.append(b.build(
        name_ko="역사적 증권거래소 빌딩",
        name_en="Historic Exchange Building",
        category="civic", style="us_neoclassical", interior="bank",
        tags=["증권거래소", "월스트리트", "금융", "신고전주의", "랜드마크", "exchange", "stock-exchange", "wall-street", "historic"],
    ))

    # 14. Penthouse Luxury Condominium Tower (8x14) — Slender Central Park South residential tower
    b = TowerBuilder("m035_penthouse_condo_tower", 8, 14)
    # Lower 8w limestone residential shaft (y=5..13, 2-row terrace deck y=5..6)
    b.deck("us_deck_conc", 0, 5, 8, 2)
    b.wall_rows("us_wall_artdeco", 0, 7, 13, 8, include_gf=True)
    # Recessed 6w penthouse duplex tier (x=1..6, y=0..6, 3-row crown deck y=0..2)
    b.deck("us_deck_conc", 1, 0, 6, 3)
    b.wall_rows("us_wall_glass", 1, 3, 6, 6)
    # Rooftop penthouse mechanical + antenna
    b.roof_prop("us_prop_penthouse_2x2", 3, 0, 2, 2)
    b.roof_prop("us_prop_hvac", 2, 1, 1, 1)
    b.roof_prop("us_prop_antenna", 5, 0, 1, 1)
    # Panoramic glass penthouse levels
    for y in (3, 4, 5):
        b.win_row("m035_win_artdeco_brass_2x1", [2, 4], y)
    # Warm lit luxury condo windows below
    for y in (7, 9, 11):
        b.win_row("m035_win_artdeco_brass_2x1", [1, 5], y)
        b.win_row("us_win_sash_lit", [3, 4], y)
    for y in (8, 10):
        b.win_row("us_win_sash", [1, 4, 6], y)
        b.win_row("us_win_sash_lit", [2, 3, 5], y)
    b.win_row("us_win_arched", [1, 6], 12)
    # Classic Manhattan residential canopy awning & doorman lobby
    b.stamp("us_awning_blue_2x1", 3, 12)
    b.stamp("us_win_sash_lit", 1, 13)
    b.stamp("us_win_sash_lit", 6, 13)
    b.door("us_door_lobby_2x1", 3, dw=2)
    buildings.append(b.build(
        name_ko="센트럴파크 펜트하우스 콘도 타워",
        name_en="Penthouse Luxury Condominium Tower",
        category="residential", style="us_artdeco", interior="apartment",
        tags=["펜트하우스", "럭셔리콘도", "고급아파트", "맨해튼", "주거타워", "penthouse", "condominium", "luxury-apt", "manhattan"],
    ))

    # 15. Corner Stone Insurance Building (9x11) — Solid early-20th-c. granite & sandstone block
    b = TowerBuilder("m035_corner_stone_insurance", 9, 11)
    b.deck("us_deck_tar", 0, 0, 9, 3)
    b.wall_rows("gl_wall_sandstone", 0, 3, 9, 9)
    b.wall_rows("gl_wall_civic_white", 0, 10, 10, 9, include_gf=True)
    # Grounded wooden water tower + stone chimney + HVAC
    b.roof_prop("us_prop_water_tower_2x2", 1, 0, 2, 2)
    b.roof_prop("us_prop_chimney", 7, 0, 1, 1)
    b.roof_prop("us_prop_hvac", 5, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 6, 1, 1, 1)
    # Heavy stone office block rhythm: arched top & mezzanine, sash mid floors
    b.win_row("us_win_arched", [1, 3, 5, 7], 4)
    for y in (5, 6, 7, 8):
        b.win_row("us_win_sash", [1, 3, 7] if y % 2 == 1 else [2, 4, 6], y)
        b.win_row("us_win_sash_lit", [2, 5, 6] if y % 2 == 1 else [1, 5, 7], y)
    b.win_row("us_win_arched", [1, 2, 4, 6, 7], 9)
    b.stamp("us_win_arched", 1, 10)
    b.stamp("us_win_arched", 7, 10)
    b.door("m035_door_neoclassical_portico_3x1", 3, dw=3)
    buildings.append(b.build(
        name_ko="코너 스톤 보험회사 빌딩",
        name_en="Corner Stone Insurance Building",
        category="office", style="us_chicago", interior="office",
        tags=["보험회사", "석조빌딩", "코너빌딩", "금융", "클래식오피스", "insurance", "stone-building", "corner-office", "classic"],
    ))

    # 16. Boutique Law-Firm Tower (7x11) — Narrow prestigious Midtown / LaSalle St limestone tower
    b = TowerBuilder("m035_boutique_law_tower", 7, 11)
    b.deck("us_deck_conc", 0, 0, 7, 2)
    b.wall_rows("us_wall_artdeco", 0, 2, 10, 7, include_gf=True)
    # Compact rooftop mechanicals on 2-row deck
    b.roof_prop("us_prop_hvac", 1, 0, 1, 1)
    b.roof_prop("us_prop_hvac", 2, 0, 1, 1)
    b.roof_prop("us_prop_antenna", 5, 0, 1, 1)
    # Crisp slender brass & sash bays (symmetric around x=3)
    for y in (3, 5, 7):
        b.win_row("m035_win_artdeco_brass_2x1", [1, 4], y)
    for y in (4, 6, 8):
        b.win_row("us_win_sash", [1, 3, 5], y)
        b.win_row("us_win_sash_lit", [2, 4], y)
    b.win_row("us_win_arched", [1, 3, 5], 9)
    b.stamp("us_win_sash_lit", 1, 10)
    b.stamp("us_win_sash_lit", 5, 10)
    b.door("m035_door_artdeco_revolving_3x1", 2, dw=3)
    buildings.append(b.build(
        name_ko="부티크 로펌 석조 타워",
        name_en="Boutique Law-Firm Tower",
        category="office", style="us_artdeco", interior="office",
        tags=["로펌", "법률사무소", "협소타워", "아트데코", "오피스", "law-firm", "boutique-tower", "limestone", "midtown"],
    ))

    # 17. Publishing House Midrise (10x8) — Literary Gramercy / Midtown brick & brownstone midrise
    b = TowerBuilder("m035_publishing_house_midrise", 10, 8)
    b.deck("us_deck_tar", 0, 0, 10, 2)
    b.wall_rows("us_wall_brownstone", 0, 2, 6, 10)
    b.wall_rows("gl_wall_sandstone", 0, 7, 7, 10, include_gf=True)
    # Grounded NYC water tower + skylight + chimney on 2-row roof
    b.roof_prop("us_prop_water_tower_2x2", 1, 0, 2, 2)
    b.roof_prop("us_prop_skylight_2x1", 4, 0, 2, 1)
    b.roof_prop("us_prop_chimney", 8, 0, 1, 1)
    # Warm literary editorial bays + wrought-iron fire escape
    b.win_row("us_win_bay_2x1", [1, 4, 7], 3)
    b.win_row("us_win_sash", [1, 3, 5, 7], 4)
    b.win_row("us_win_sash_lit", [2, 6, 8], 4)
    b.win_row("us_win_bay_2x1", [1, 4, 7], 5)
    b.stamp("us_prop_fire_escape_1x2", 9, 3)
    b.win_row("us_win_arched", [1, 2, 7, 8], 6)
    b.stamp("us_awning_blue_2x1", 4, 6)
    b.stamp("us_win_shop_2x1", 1, 7)
    b.stamp("us_win_shop_2x1", 7, 7)
    b.door("us_door_stoop_2x1", 4, dw=2)
    buildings.append(b.build(
        name_ko="미드타운 출판사 중층 빌딩",
        name_en="Publishing House Midrise",
        category="office", style="us_brownstone", interior="office",
        tags=["출판사", "적벽돌", "중층빌딩", "그라머시", "오피스", "publishing-house", "midrise", "brownstone", "literary"],
    ))

    # 18. Financial Plaza Atrium Tower (14x12) — Brookfield/WFC granite wings + glazed atrium + upper tower
    b = TowerBuilder("m035_financial_plaza_atrium", 14, 12)
    # Wide granite plaza podium (14w, y=6..11, 2-row deck y=6..7)
    b.deck("gl_deck_conc", 0, 6, 14, 2)
    b.wall_rows("gl_wall_sandstone", 0, 8, 11, 14, include_gf=True)
    # Central glazed winter-garden atrium core (x=4..9, y=8..11)
    b.wall_rows("us_wall_glass", 4, 8, 11, 6, include_gf=True)
    # Upper left-shifted glass corporate tower (7w, x=0..6, y=0..7, 3-row metal deck y=0..2)
    b.deck("us_deck_metal", 0, 0, 7, 3)
    b.wall_rows("us_wall_glass", 0, 3, 7, 7)
    # Grounded upper tower penthouse + lower plaza winter-garden dome & skylight
    b.roof_prop("us_prop_penthouse_2x2", 2, 0, 2, 2)
    b.roof_prop("us_prop_hvac", 5, 1, 1, 1)
    b.roof_prop("us_prop_antenna", 1, 0, 1, 1)
    b.roof_prop("gl_prop_dome_2x2", 8, 6, 2, 2)
    b.roof_prop("gl_prop_skylight_2x1", 11, 6, 2, 1)
    # Upper tower curtain bays
    for y in (3, 5):
        b.win_row("m035_win_artdeco_brass_2x1", [1, 4], y)
    for y in (4, 6):
        b.win_row("us_win_ribbon", [1, 2, 3, 4, 5], y)
    # Lower plaza atrium + sandstone wings
    for y in (8, 9, 10):
        b.win_row("us_win_arched", [1, 2, 11, 12], y)
        b.win_row("gl_win_ribbon", [5, 6, 7, 8], y)
    b.stamp("gl_win_shop_2x1", 3, 11)
    b.stamp("gl_win_shop_2x1", 9, 11)
    b.door("gl_door_terminal_2x1", 1, dw=2)
    b.door("m035_door_artdeco_revolving_3x1", 5, dw=3)
    b.door("gl_door_terminal_2x1", 11, dw=2)
    buildings.append(b.build(
        name_ko="파이낸셜 플라자 아트리움 타워",
        name_en="Financial Plaza Atrium Tower",
        category="commercial", style="us_midtown", interior="office",
        tags=["파이낸셜플라자", "아트리움", "복합오피스", "유리돔", "금융", "financial-plaza", "atrium", "winter-garden", "tower"],
    ))

    # 19. Broadcast Spire Highrise (9x14) — Rockefeller/Hancock-style broadcast spire skyscraper
    b = TowerBuilder("m035_broadcast_spire_highrise", 9, 14)
    # Lower Art Deco limestone broadcast base (9w, y=8..13, 2-row deck y=8..9)
    b.deck("us_deck_conc", 0, 8, 9, 2)
    b.wall_rows("us_wall_artdeco", 0, 10, 13, 9, include_gf=True)
    # Sleek tapered dark-steel upper broadcast tower (7w, x=1..7, y=0..9, 3-row steel deck y=0..2)
    b.deck("gl_deck_steel", 1, 0, 7, 3)
    b.wall_rows("gl_wall_industrial", 1, 3, 9, 7)
    # Prominent grounded red/white broadcast mast + flanking relay dishes & antennas
    b.roof_prop("m035_prop_broadcast_spire_2x2", 3, 0, 2, 2)
    b.roof_prop("us_prop_antenna", 2, 0, 1, 1)
    b.roof_prop("gl_prop_sat_dish", 6, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 6, 0, 1, 1)
    b.roof_prop("us_prop_hvac", 0, 8, 1, 1)
    b.roof_prop("us_prop_hvac", 8, 8, 1, 1)
    # Illuminated studio & steel ribbon bays
    for y in (3, 5, 7):
        b.win_row("m035_win_artdeco_brass_2x1", [2, 5], y)
    for y in (4, 6, 8):
        b.win_row("us_win_ribbon", [2, 3, 4, 5, 6], y)
    for y in (10, 11):
        b.win_row("us_win_arched", [1, 3, 5, 7], y)
    b.stamp("m035_prop_marquee_broadway_3x1", 3, 12)
    b.stamp("us_win_shop_2x1", 1, 13)
    b.stamp("us_win_shop_2x1", 6, 13)
    b.door("m035_door_artdeco_revolving_3x1", 3, dw=3)
    buildings.append(b.build(
        name_ko="브로드캐스트 첨탑 초고층 타워",
        name_en="Broadcast Spire Highrise",
        category="office", style="us_artdeco", interior="office",
        tags=["방송타워", "송신탑", "첨탑", "초고층", "록펠러", "broadcast-spire", "highrise", "telecom", "skyscraper"],
    ))

    # 20. Iconic Manhattan Landmark Tower (15x14) — Grand Empire State / Chrysler 3-tier supertall
    b = TowerBuilder("m035_manhattan_landmark_tower", 15, 14)
    # Tier 1: Monumental 15w Art Deco limestone base (y=9..13, 2-row deck y=9..10)
    b.deck("us_deck_conc", 0, 9, 15, 2)
    b.wall_rows("us_wall_artdeco", 0, 11, 13, 15, include_gf=True)
    # Tier 2: Grand 11w mid-shaft (x=2..12, y=5..10, 2-row deck y=5..6)
    b.deck("us_deck_conc", 2, 5, 11, 2)
    b.wall_rows("us_wall_artdeco", 2, 7, 10, 11)
    # Tier 3: Slender 7w iconic upper spire shaft (x=4..10, y=0..6, 3-row crown deck y=0..2)
    b.deck("us_deck_conc", 4, 0, 7, 3)
    b.wall_rows("us_wall_artdeco", 4, 3, 6, 7)
    # Iconic grounded Art Deco sunburst spire crown + observatory antennas + setback terraces
    b.roof_prop("m035_crown_artdeco_spire_3x2", 6, 0, 3, 2)
    b.roof_prop("us_prop_antenna", 5, 1, 1, 1)
    b.roof_prop("us_prop_antenna", 9, 1, 1, 1)
    b.roof_prop("us_prop_hvac", 3, 5, 1, 1)
    b.roof_prop("us_prop_hvac", 11, 5, 1, 1)
    b.roof_prop("us_prop_hvac", 1, 9, 1, 1)
    b.roof_prop("us_prop_hvac", 13, 9, 1, 1)
    # Vertical Art Deco brass fenestration unifying all three tiers (symmetric around x=7)
    for y in (3, 4, 5):
        b.win_row("m035_win_artdeco_brass_2x1", [5, 8], y)
    for y in (7, 8, 9):
        b.win_row("m035_win_artdeco_brass_2x1", [3, 5, 8, 10], y)
    b.win_row("us_win_arched", [1, 2, 4, 6, 8, 10, 12, 13], 11)
    b.win_row("m035_win_artdeco_brass_2x1", [1, 3, 10, 12], 12)
    b.stamp("m035_prop_marquee_broadway_3x1", 6, 12)
    # Grand triple-portal Fifth Avenue / 34th St lobby facade
    b.stamp("us_win_shop_2x1", 3, 13)
    b.stamp("us_win_shop_2x1", 10, 13)
    b.door("us_door_lobby_2x1", 1, dw=2)
    b.door("m035_door_artdeco_revolving_3x1", 6, dw=3)
    b.door("us_door_lobby_2x1", 12, dw=2)
    buildings.append(b.build(
        name_ko="맨해튼 아이코닉 랜드마크 타워",
        name_en="Iconic Manhattan Landmark Tower",
        category="landmark", style="us_artdeco", interior="office",
        tags=["맨해튼", "랜드마크", "엠파이어", "크라이슬러", "아트데코", "초고층", "landmark", "manhattan", "art-deco", "supertall"],
    ))

    return buildings


def main() -> None:
    created = build_bespoke_parts()
    print(f"[{PACK_ID}] Created {len(created)} bespoke parts: {', '.join(created)}")
    buildings = build_all_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
