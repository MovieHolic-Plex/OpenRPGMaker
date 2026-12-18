"""Pack `m087_latam_cbd_towers` — 남미 금융구 유리 마천루·은행·백화점·비즈니스 호텔·쇼핑몰 20종 (Global Modern 2,000).

Authors 6 bespoke 16px modular architectural parts (`m087_*`) into:
  tiledata/modern-city/global2000/packs/m087_latam_cbd_towers/parts/
and compiles 20 distinct São Paulo, Santiago, Mexico City, Panama City, and Buenos Aires
CBD glass skyscrapers, corporate banks, luxury department stores, executive business hotels,
and contemporary urban shopping centers via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m087_latam_cbd_towers/

Strict invariants:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio <= 0.32)
  - Every bespoke part is a single 8-connected component
  - True 2-layer RPG Maker cell compilation (0px diff vs flat)
  - >= 2 roof rows on every volume; grounded props strictly on solid roof cells
  - Zero floating 8-connected components; zero overlapping openings
  - Flush bottom-row `doorEvents` matching every street entrance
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

PACK_ID = "m087_latam_cbd_towers"
PACK_CODE = "m087"
REGION = "latam"
PACK_TITLE = "남미 금융구 유리 마천루·은행·백화점·비즈니스 호텔·쇼핑몰 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def assert_single_8conn(im: Image.Image, label: str) -> None:
    """Guarantee a bespoke part is a single 8-connected opaque component."""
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
    assert comps == 1, f"{label}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Latin American CBD Modular Architectural Parts (`m087_*`)
# ---------------------------------------------------------------------------

def make_m087_prop_paulista_helipad_3x2() -> Image.Image:
    """48x32 Avenida Paulista elevated steel-truss rooftop helipad deck with H marking."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st0, st1, st2, st3, st4, st5, st6 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 3),
        rc("steel", 4), rc("steel", 5), rc("steel", 6),
    )
    as1, as2, as3, as4, as5 = (
        rc("asphalt", 1), rc("asphalt", 2), rc("asphalt", 3), rc("asphalt", 4), rc("asphalt", 5),
    )
    cn2, cn3, cn4, cn5 = (
        rc("concrete", 2), rc("concrete", 3), rc("concrete", 4), rc("concrete", 5),
    )
    yl2, yl3, yl4, yl5 = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    rd3, rd4 = rc("red", 3), rc("red", 4)
    or4 = rc("orange", 4)
    wh5, wh6 = rc("white", 5), rc("white", 6)

    # 1. Grounded structural base plate & central access shaft (y=20..32)
    _fill(im, 4, 29, 44, 32, st1)
    _fill(im, 5, 29, 43, 30, cn5)
    _fill(im, 5, 30, 43, 31, cn3)
    # Central concrete elevator/stair mechanical shaft
    _fill(im, 18, 20, 30, 30, st1)
    _fill(im, 19, 21, 29, 29, cn3)
    _fill(im, 19, 21, 22, 29, cn4)
    _fill(im, 22, 23, 26, 29, st2)
    _fill(im, 23, 24, 25, 28, st4)

    # Flanking Avenida Paulista diagonal steel-truss support legs (x=6..18 and x=30..42)
    for leg_x in (6, 12, 34, 40):
        _fill(im, leg_x, 20, leg_x + 2, 30, st1)
        _fill(im, leg_x, 21, leg_x + 1, 29, st4)
    # Cross-bracing X-trusses between outer legs and core
    for k in range(8):
        # Left bay X-brace
        _set(im, 8 + k, 21 + k, st3)
        _set(im, 9 + k, 21 + k, st5)
        _set(im, 16 - k, 21 + k, st2)
        _set(im, 17 - k, 21 + k, st4)
        # Right bay X-brace
        _set(im, 31 + k, 21 + k, st3)
        _set(im, 32 + k, 21 + k, st5)
        _set(im, 39 - k, 21 + k, st2)
        _set(im, 40 - k, 21 + k, st4)
    # Horizontal steel tie beam
    _fill(im, 6, 25, 42, 26, st2)
    _fill(im, 7, 24, 41, 25, st4)

    # 2. Cantilevered octagonal helipad deck slab & perimeter safety netting (y=2..21)
    # Perimeter steel safety net frame
    _fill(im, 4, 2, 44, 21, st1)
    _fill(im, 2, 4, 46, 19, st1)
    # Outer safety netting bevel rim (alternating steel mesh & hazard ticks)
    _fill(im, 5, 3, 43, 20, st4)
    _fill(im, 3, 5, 45, 18, st4)
    for nx in range(5, 43, 3):
        _set(im, nx, 3, st6)
        _set(im, nx, 19, st2)
    for ny in range(5, 18, 2):
        _set(im, 3, ny, st6)
        _set(im, 44, ny, st3)

    # Dark asphalt landing surface (x=5..43, y=4..18)
    _fill(im, 5, 4, 43, 18, as2)
    _fill(im, 6, 5, 42, 17, as3)
    # Subtle expansion grid & bevel rim
    _fill(im, 5, 4, 43, 5, as5)
    _fill(im, 5, 17, 43, 18, as1)
    for gx in (13, 34):
        _fill(im, gx, 5, gx + 1, 17, as2)

    # 3. Crisp yellow elliptical touchdown circle & bold white 'H' marking
    # Touchdown ring (centered at x=23.5, y=10.5, rx=11, ry=5)
    for y in range(5, 17):
        for x in range(11, 37):
            dx = (x - 23.5) / 11.2
            dy = (y - 10.5) / 5.2
            r2 = dx * dx + dy * dy
            if 0.72 <= r2 <= 1.05:
                _set(im, x, y, yl5 if y < 10 else yl4)
            elif 0.58 <= r2 < 0.72:
                _set(im, x, y, as2)
    # Bold 'H' helipad lettering (x=19..29, y=7..15)
    _fill(im, 19, 7, 21, 15, wh6)
    _fill(im, 27, 7, 29, 15, wh6)
    _fill(im, 20, 10, 28, 12, wh6)
    _fill(im, 20, 11, 28, 12, wh5)
    _set(im, 19, 14, yl3)
    _set(im, 28, 14, yl3)

    # 4. Corner aviation warning beacons (red/amber) & deck fascia band
    for bx, by in ((4, 4), (42, 4), (4, 16), (42, 16)):
        _fill(im, bx, by, bx + 2, by + 2, rd3)
        _set(im, bx, by, or4 if by < 10 else rd4)
    # Thick steel slab front fascia at y=19..21
    _fill(im, 4, 19, 44, 21, st2)
    _fill(im, 5, 19, 43, 20, st5)
    for hx in range(7, 41, 4):
        _fill(im, hx, 20, hx + 2, 21, yl4)
    return im


def make_m087_crown_atrium_stepped_3x2() -> Image.Image:
    """48x32 Costanera / Faria Lima stepped glass-and-steel sky-atrium crown pinnacle."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st0, st1, st2, st3, st4, st5, st6 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 3),
        rc("steel", 4), rc("steel", 5), rc("steel", 6),
    )
    cw3, cw4, cw5 = rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5)
    g1, g2, g3, g4, g5, g6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3),
        rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    bl2, bl3, bl4 = rc("blue", 2), rc("blue", 3), rc("blue", 4)
    tl3, tl4 = rc("teal", 3), rc("teal", 4)
    yl3, yl4, yl5 = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    or4 = rc("orange", 4)
    rd4 = rc("red", 4)

    # 1. Sleek twin-fin brushed-steel pinnacle spire & aviation beacon (y=1..7)
    _fill(im, 23, 1, 25, 7, st1)
    _set(im, 23, 1, rd4)
    _set(im, 24, 1, or4)
    _fill(im, 23, 2, 24, 7, cw5)
    _fill(im, 24, 2, 25, 7, st4)
    _fill(im, 19, 5, 29, 8, st1)
    _fill(im, 20, 6, 28, 7, cw5)

    # 2. Upper stepped glass lantern tier (x=12..36, y=7..15)
    _fill(im, 12, 7, 36, 15, st1)
    _fill(im, 13, 8, 35, 9, cw5)
    _fill(im, 13, 9, 35, 14, bl3)
    _fill(im, 13, 11, 35, 14, g3)
    # Diagonal sky sheen across upper lantern
    for y in range(9, 14):
        for x in range(13, 35):
            d = x + y
            if d in (25, 26, 36, 37):
                _set(im, x, y, g6 if y < 11 else g5)
            elif d in (27, 38):
                _set(im, x, y, tl4)
    # Vertical aluminum mullions on upper lantern
    for mx in (17, 23, 24, 30):
        _fill(im, mx, 8, mx + 1, 14, st2 if mx in (17, 30) else st5)

    # 3. Main faceted glass sky-atrium drum (x=5..43, y=14..27)
    _fill(im, 5, 14, 43, 27, st1)
    # Crisp silver-white stepped cornice cap
    _fill(im, 6, 15, 42, 16, cw5)
    _fill(im, 6, 16, 42, 17, st4)
    # Reflective faceted curtain glass panes
    _fill(im, 6, 17, 42, 26, g2)
    _fill(im, 6, 17, 42, 21, bl3)
    _fill(im, 6, 21, 42, 24, g3)
    # Warm backlit panoramic sky-lounge strip at y=23..25
    _fill(im, 8, 23, 40, 25, or4)
    _fill(im, 10, 23, 38, 24, yl5)
    # Diagonal glass catchlights across main drum
    for y in range(17, 26):
        for x in range(6, 42):
            d = x + y
            if d in (28, 29, 40, 41, 52, 53):
                _set(im, x, y, g6 if y < 21 else g5)
            elif d in (30, 42, 54):
                _set(im, x, y, tl3)
    # Rhythmic steel vertical fins & gold-bronze spandrel accent
    for mx in (11, 17, 23, 24, 30, 36):
        _fill(im, mx, 16, mx + 1, 26, st2)
        if mx not in (23,):
            _fill(im, mx + 1, 17, mx + 2, 26, st5 if mx < 24 else st4)
    _fill(im, 6, 20, 42, 21, st2)
    _fill(im, 6, 25, 42, 26, yl3)

    # 4. Grounded stepped parapet base plinth (x=3..45, y=26..32)
    _fill(im, 3, 26, 45, 32, st1)
    _fill(im, 4, 27, 44, 28, cw5)
    _fill(im, 4, 28, 44, 30, cw3)
    _fill(im, 4, 30, 44, 31, st3)
    for px in (9, 18, 29, 38):
        _fill(im, px, 28, px + 2, 31, st2)
    _fill(im, 4, 31, 44, 32, st2)
    return im


def make_m087_win_diagrid_bay_2x1() -> Image.Image:
    """32x16 Diagonal braced curtain-wall window bay (Torre Reforma / Paulista CBD style)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st1, st2, st3, st4, st5, st6 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3),
        rc("steel", 4), rc("steel", 5), rc("steel", 6),
    )
    g1, g2, g3, g4, g5, g6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3),
        rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    bl2, bl3, bl4 = rc("blue", 2), rc("blue", 3), rc("blue", 4)
    tl3, tl4 = rc("teal", 3), rc("teal", 4)
    yl3, yl4, yl5 = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    cr4 = rc("cream", 4)

    # Anodized steel structural frame & bronze lower spandrel trim
    _fill(im, 1, 1, 31, 15, st1)
    _fill(im, 1, 1, 31, 2, st4)
    _fill(im, 1, 14, 31, 15, yl3)

    # High-altitude Latin American sky curtain glass gradient
    _fill(im, 2, 2, 30, 6, bl3)
    _fill(im, 2, 6, 30, 10, g3)
    _fill(im, 2, 10, 30, 14, g2)

    # Diagonal sky sheen reflections
    for y in range(2, 14):
        for x in range(2, 30):
            d = x + y
            if d in (9, 10, 24, 25):
                _set(im, x, y, g6 if y < 7 else g5)
            elif d in (11, 26):
                _set(im, x, y, tl4 if y < 8 else bl4)
            elif d in (19, 20):
                _set(im, x, y, g4)

    # Warm sunlit executive floor interior accents
    _fill(im, 5, 11, 10, 13, cr4)
    _fill(im, 14, 11, 18, 13, yl5)
    _fill(im, 22, 11, 27, 13, cr4)

    # Central horizontal transom
    _fill(im, 2, 7, 30, 8, st2)

    # Signature diagonal steel X-bracing trusses (left half + right half diagrid chevrons)
    for k in range(12):
        y = 2 + k
        # Main broad X across full 2x1 bay
        lx = 3 + int(round(k * 24 / 11))
        rx = 27 - int(round(k * 24 / 11))
        for bx in (lx, rx):
            _set(im, bx, y, st1)
            if bx + 1 < 30:
                _set(im, bx + 1, y, st5 if y < 8 else st4)
            if bx - 1 >= 2:
                _set(im, bx - 1, y, st2)

    # Central bolted steel diagrid structural node (x=14..18, y=6..10)
    _fill(im, 14, 6, 18, 10, st1)
    _fill(im, 15, 7, 17, 9, st6)
    _set(im, 16, 8, yl4)
    return im


def make_m087_door_marble_podium_3x1() -> Image.Image:
    """48x16 Grand marble-and-glass financial podium entrance with bronze marquee & planters."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st1, st2, st3, st4, st5 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    g1, g2, g3, g4, g5, g6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3),
        rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    wh4, wh5, wh6 = rc("white", 4), rc("white", 5), rc("white", 6)
    cr3, cr4, cr5, cr6 = rc("cream", 3), rc("cream", 4), rc("cream", 5), rc("cream", 6)
    sn2, sn3 = rc("stone", 2), rc("stone", 3)
    yl2, yl3, yl4, yl5 = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    or3, or4 = rc("orange", 3), rc("orange", 4)
    fg2, fg3, fg4, fg5 = rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5)

    # 1. Cantilevered brushed-bronze financial podium marquee canopy (x=1..47, y=0..4)
    _fill(im, 1, 0, 47, 16, st1)
    _fill(im, 1, 0, 47, 4, yl2)
    _fill(im, 2, 0, 46, 2, yl4)
    _fill(im, 2, 1, 46, 2, yl5)
    _fill(im, 2, 3, 46, 4, st2)
    # Recessed LED canopy soffit downlights
    for lx in (5, 11, 18, 24, 30, 36, 42):
        _set(im, lx, 2, wh6)
        _set(im, lx + 1, 2, yl5)

    # 2. Grand cream-white travertine marble piers (x=2..6 and x=42..46)
    for px0 in (2, 42):
        _fill(im, px0, 4, px0 + 4, 14, cr5)
        _fill(im, px0, 4, px0 + 2, 14, wh6)
        _fill(im, px0 + 3, 4, px0 + 4, 14, cr3)
        # Marble veining ticks
        _set(im, px0 + 1, 7, cr4)
        _set(im, px0 + 2, 10, cr4)

    # 3. Flanking automatic frameless glass lobby wings (x=6..17 and x=31..42)
    for bx0, bx1 in ((6, 17), (31, 42)):
        _fill(im, bx0, 4, bx1, 14, g1)
        _fill(im, bx0 + 1, 4, bx1 - 1, 14, g2)
        _fill(im, bx0 + 2, 5, bx1 - 2, 13, g3)
        # Warm marble-lit interior lobby depth
        _fill(im, bx0 + 3, 6, bx1 - 3, 12, or4)
        _fill(im, bx0 + 4, 7, bx1 - 4, 11, yl5)
        # Diagonal sky reflection sheen
        for k in range(5):
            _set(im, bx0 + 1 + k, 10 - k, g6 if k < 2 else g5)
            _set(im, bx0 + 2 + k, 10 - k, g4)
        # Center sliding seam & bronze push-bars
        mid = (bx0 + bx1) // 2
        _fill(im, mid, 4, mid + 1, 14, st2)
        _fill(im, mid - 1, 9, mid, 11, yl4)
        _fill(im, mid + 1, 9, mid + 2, 11, yl4)

    # 4. Central monumental revolving glass vestibule (x=17..31)
    _fill(im, 17, 3, 31, 15, st1)
    _fill(im, 18, 4, 30, 14, g1)
    _fill(im, 18, 3, 30, 5, yl3)
    _fill(im, 20, 3, 28, 4, wh6)
    _fill(im, 19, 5, 29, 14, g2)
    _fill(im, 20, 6, 28, 13, or3)
    _fill(im, 21, 6, 27, 12, yl5)
    _fill(im, 22, 7, 26, 11, cr6)
    # Revolving bronze center mullion & horizontal brass bars
    _fill(im, 23, 5, 25, 14, yl2)
    _fill(im, 24, 5, 25, 14, yl5)
    _fill(im, 19, 10, 23, 11, yl4)
    _fill(im, 25, 10, 29, 11, yl4)
    for k in range(4):
        _set(im, 19 + k, 9 - k, g6)
        _set(im, 26 + k, 9 - k, g5)

    # 5. Tropical lobby planter boxes flanking entrance (grounded at base)
    for pl_x in (3, 42):
        _fill(im, pl_x, 12, pl_x + 3, 14, sn2)
        _fill(im, pl_x, 10, pl_x + 3, 12, fg2)
        _set(im, pl_x, 10, fg4)
        _set(im, pl_x + 1, 9, fg5)
        _set(im, pl_x + 2, 10, fg3)

    # 6. Flush polished granite & travertine threshold steps (y=14..16)
    _fill(im, 1, 14, 47, 15, wh6)
    _fill(im, 1, 15, 47, 16, wh4)
    _fill(im, 17, 14, 31, 15, cr6)
    for sx in (6, 17, 31, 41):
        _set(im, sx, 15, sn3)
    return im


def make_m087_sign_bank_bronze_2x1() -> Image.Image:
    """32x16 Brushed-bronze corporate bank & hotel fascia sign plaque (purely geometric)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st1, st2, st3 = rc("steel", 1), rc("steel", 2), rc("steel", 3)
    nv0, nv1, nv2 = rc("navy", 0), rc("navy", 1), rc("navy", 2)
    yl1, yl2, yl3, yl4, yl5 = (
        rc("yellow", 1), rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5),
    )
    or3 = rc("orange", 3)
    tl3, tl4 = rc("teal", 3), rc("teal", 4)
    wh5, wh6 = rc("white", 5), rc("white", 6)

    # Outer architectural brushed-bronze mitered housing (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, st1)
    _fill(im, 2, 3, 30, 13, yl3)
    _fill(im, 2, 3, 30, 4, yl5)
    _fill(im, 2, 12, 30, 13, yl1)
    # Recessed mounting brackets at bottom edge
    _fill(im, 5, 13, 9, 15, st2)
    _fill(im, 23, 13, 27, 15, st2)

    # Deep anodized obsidian-navy signboard face (x=3..29, y=4..12)
    _fill(im, 3, 4, 29, 12, nv0)
    _fill(im, 4, 5, 28, 11, nv1)
    _fill(im, 4, 5, 28, 6, nv2)

    # Left geometric financial crest emblem (abstract diamond-in-frame, x=5..11, y=5..11)
    _fill(im, 5, 5, 11, 11, yl2)
    _fill(im, 6, 6, 10, 10, nv1)
    _set(im, 8, 6, yl5)
    _fill(im, 7, 7, 10, 9, tl4)
    _set(im, 8, 7, wh6)
    _set(im, 8, 9, yl4)
    _set(im, 7, 8, tl3)

    # Right illuminated abstract architectural bar motif (zero real logos/text)
    _fill(im, 13, 6, 18, 8, wh6)
    _fill(im, 19, 6, 23, 8, yl5)
    _fill(im, 24, 6, 27, 8, wh5)
    _fill(im, 13, 9, 25, 10, or3)
    _fill(im, 14, 9, 24, 10, yl4)
    return im


def make_m087_crown_solar_penthouse_2x2() -> Image.Image:
    """32x32 Rooftop solar-louver mechanical penthouse grounded on modern roof decks."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st0, st1, st2, st3, st4, st5, st6 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 3),
        rc("steel", 4), rc("steel", 5), rc("steel", 6),
    )
    cn2, cn3, cn4, cn5 = (
        rc("concrete", 2), rc("concrete", 3), rc("concrete", 4), rc("concrete", 5),
    )
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    bl1, bl2, bl3, bl4, bl5 = (
        rc("blue", 1), rc("blue", 2), rc("blue", 3), rc("blue", 4), rc("blue", 5),
    )
    g5, g6 = rc("glass", 5), rc("glass", 6)
    tl3, tl4 = rc("teal", 3), rc("teal", 4)
    yl3, yl4, yl5 = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)

    # 1. Angled photovoltaic solar-louver canopy (x=3..29, y=3..11)
    _fill(im, 3, 3, 29, 11, st1)
    _fill(im, 4, 4, 28, 10, bl2)
    for sy in range(4, 10):
        for sx in range(4, 28):
            if (sx - 4) % 6 == 0:
                _set(im, sx, sy, st5)
            elif sy in (6, 9):
                _set(im, sx, sy, bl1)
            elif (sx + sy) % 7 == 0:
                _set(im, sx, sy, g6 if sy < 6 else bl5)
            else:
                _set(im, sx, sy, bl3 if sy < 7 else bl2)
    # Top bright aluminum solar rail
    _fill(im, 3, 3, 29, 4, cw5)
    _fill(im, 3, 10, 29, 11, st4)

    # 2. Brushed-concrete & aluminum mechanical penthouse box (x=4..28, y=11..27)
    _fill(im, 4, 11, 28, 27, st1)
    _fill(im, 5, 12, 27, 26, cn4)
    _fill(im, 5, 12, 9, 26, cw5)
    _fill(im, 23, 12, 27, 26, cn3)
    # Cantilever overhang shadow under solar louvers
    _fill(im, 5, 12, 27, 13, st3)

    # Twin recessed horizontal HVAC louver grilles (x=6..13 and x=19..26, y=15..24)
    for gx0 in (6, 19):
        _fill(im, gx0, 15, gx0 + 7, 24, st1)
        for ly in range(16, 23):
            col = st4 if ly % 2 == 0 else st2
            _fill(im, gx0 + 1, ly, gx0 + 6, ly + 1, col)
        _fill(im, gx0 + 1, 15, gx0 + 6, 16, st5)

    # Center bronze-trimmed glass service door / control bay (x=14..18, y=14..26)
    _fill(im, 14, 14, 18, 26, yl3)
    _fill(im, 15, 15, 17, 25, bl2)
    _set(im, 15, 16, g6)
    _set(im, 16, 17, g5)
    _set(im, 15, 20, tl4)
    _set(im, 16, 20, yl5)
    _fill(im, 15, 23, 17, 25, st3)

    # 3. Grounded stepped concrete rooftop curb plinth (x=2..30, y=27..32)
    _fill(im, 2, 27, 30, 32, st1)
    _fill(im, 3, 27, 29, 28, cw5)
    _fill(im, 3, 28, 29, 30, cn4)
    _fill(im, 3, 30, 29, 31, cn2)
    for px in (7, 15, 23):
        _fill(im, px, 28, px + 2, 31, st2)
    _fill(im, 3, 31, 29, 32, st2)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m087_prop_paulista_helipad_3x2": make_m087_prop_paulista_helipad_3x2,
        "m087_crown_atrium_stepped_3x2": make_m087_crown_atrium_stepped_3x2,
        "m087_win_diagrid_bay_2x1": make_m087_win_diagrid_bay_2x1,
        "m087_door_marble_podium_3x1": make_m087_door_marble_podium_3x1,
        "m087_sign_bank_bronze_2x1": make_m087_sign_bank_bronze_2x1,
        "m087_crown_solar_penthouse_2x2": make_m087_crown_solar_penthouse_2x2,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        assert_single_8conn(im, pid)
        saved.append(save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Compact Composition Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2 (got {w}x{h})"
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


def walls(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, gf_rows: int = 1) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    gf_start = max(y0, y1_excl - gf_rows)
    for y in range(y0, y1_excl):
        if y >= gf_start:
            ops.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })
    return ops


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def win_2x1(part: str, xs: list[int], ys: list[int]) -> list[dict[str, Any]]:
    return [p(part, x, y) for y in ys for x in xs]


def win_1x1(part: str, xs: list[int], ys: list[int], *, lit_part: str | None = None) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in ys:
        for x in xs:
            use_lit = lit_part is not None and ((x * 3 + y * 5) % 4 == 0)
            out.append(p(lit_part if use_lit else part, x, y))
    return out


# ---------------------------------------------------------------------------
# 20 Distinct Latin American CBD Glass Skyscrapers, Banks, Department Stores,
# Luxury Business Hotels & Contemporary Urban Shopping Centers
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. São Paulo Avenida Paulista Helipad Glass Skyscraper (11x14)
    buildings.append({
        "id": "m087_paulista_helipad_skyscraper",
        "nameKo": "아베니다 파울리스타 헬리패드 유리 마천루",
        "nameEn": "Avenida Paulista Helipad Glass Skyscraper",
        "category": "office",
        "style": "latam-cbd-skyscraper",
        "interior": "office",
        "width": 11,
        "height": 14,
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:br", "상파울루", "아베니다파울리스타", "마천루", "유리빌딩",
            "헬리패드", "금융구", "오피스", "sao-paulo", "avenida-paulista", "skyscraper", "helipad", "cbd",
        ],
        "stamps": [
            # Full 11w marble-and-glass podium with 2-row concrete terrace at y=7..8
            deck("la_deck_conc", 0, 7, 11, 2),
            *walls("la_wall_modern", 0, 9, 12, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 11, gf_rows=2),
            # Tall 7w Avenida Paulista central curtain-glass shaft (x=2..8, y=0..8) with 3-row steel deck
            deck("gl_deck_steel", 2, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 9, 7, gf_rows=0),
            # Grounded Avenida Paulista rooftop helipad + flank comms on 3-row top deck
            p("m087_prop_paulista_helipad_3x2", 4, 0),
            p("la_prop_hvac", 3, 1),
            p("la_prop_antenna", 7, 1),
            # Shoulder terrace mechanicals on solid y=7..8 deck
            p("la_prop_hvac", 1, 7),
            p("la_prop_sat_dish", 9, 7),
            # Upper tower diagrid & ribbon glass rhythm
            *win_2x1("m087_win_diagrid_bay_2x1", [3, 6], [3, 5, 7]),
            *win_1x1("gl_win_ribbon", [3, 4, 5, 6, 7], [4, 6, 8]),
            # Lower podium executive glass bays
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 7], [9, 11]),
            *win_1x1("la_win_brise", [9], [9, 11]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], [10]),
            # Grand marble lobby podium & bronze bank sign
            *win_1x1("la_win_arched", [1, 2, 8, 9], [12]),
            p("m087_sign_bank_bronze_2x1", 4, 12),
            p("la_win_shop_2x1", 1, 13),
            p("m087_door_marble_podium_3x1", 4, 13),
            p("la_win_shop_2x1", 8, 13),
        ],
    })

    # 2. Santiago Costanera Stepped Glass Tower (12x14)
    buildings.append({
        "id": "m087_costanera_atrium_tower",
        "nameKo": "산티아고 코스타네라 스텝 유리 타워",
        "nameEn": "Santiago Costanera Stepped Glass Tower",
        "category": "office",
        "style": "latam-cbd-skyscraper",
        "interior": "office",
        "width": 12,
        "height": 14,
        "doorEvents": [
            {"x": 4, "y": 13, "w": 3, "h": 1},
            {"x": 9, "y": 13, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:cl", "산티아고", "코스타네라", "산하탄", "마천루", "유리타워",
            "아트리움", "금융구", "santiago", "costanera", "sanhattan", "skyscraper", "atrium-tower", "cbd",
        ],
        "stamps": [
            # Base 12w retail & corporate podium (y=8..14) with 2-row modern deck
            deck("la_deck_modern", 0, 8, 12, 2),
            *walls("la_wall_modern", 0, 10, 12, 12, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 12, gf_rows=2),
            # Mid 10w tapered glass shaft (x=1..10, y=4..9) with 2-row steel deck
            deck("gl_deck_steel", 1, 4, 10, 2),
            *walls("gl_wall_glass_dubai", 1, 6, 10, 10, gf_rows=0),
            # Top 6w signature stepped glass crown shaft (x=3..8, y=0..5) with 3-row steel deck
            deck("gl_deck_steel", 3, 0, 6, 3),
            *walls("la_wall_glass", 3, 3, 6, 6, gf_rows=0),
            # Grounded stepped glass atrium pinnacle on top deck
            p("m087_crown_atrium_stepped_3x2", 4, 0),
            p("gl_prop_antenna", 7, 1),
            p("la_prop_hvac", 2, 4),
            p("la_prop_hvac", 9, 4),
            p("la_prop_bougainvillea_2x1", 0, 8),
            p("la_prop_bougainvillea_2x1", 10, 8),
            # Facade glazing
            *win_2x1("m087_win_diagrid_bay_2x1", [4, 6], [3, 5]),
            *win_1x1("gl_win_ribbon", [4, 5, 6, 7], [4]),
            *win_2x1("m087_win_diagrid_bay_2x1", [2, 5, 8], [6, 8]),
            *win_1x1("gl_win_ribbon", [2, 3, 4, 5, 6, 7, 8, 9], [7, 9]),
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 7, 9], [10]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [11]),
            *win_1x1("la_win_brise", [1, 2, 8, 9, 10], [12]),
            p("m087_sign_bank_bronze_2x1", 4, 12),
            # Ground floor dual entrances
            p("la_win_shop_2x1", 1, 13),
            p("m087_door_marble_podium_3x1", 4, 13),
            p("la_door_glass_2x1", 9, 13),
        ],
    })

    # 3. Mexico City Paseo de la Reforma Diagrid HQ Tower (10x14)
    buildings.append({
        "id": "m087_reforma_diagrid_hq",
        "nameKo": "멕시코시티 레포르마 다이아그리드 본사 타워",
        "nameEn": "Mexico City Reforma Diagrid HQ Tower",
        "category": "office",
        "style": "latam-cbd-diagrid",
        "interior": "office",
        "width": 10,
        "height": 14,
        "doorEvents": [{"x": 3, "y": 13, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:mx", "멕시코시티", "레포르마", "다이아그리드", "본사타워",
            "마천루", "오피스", "mexico-city", "reforma", "diagrid", "skyscraper", "corporate-hq", "cbd",
        ],
        "stamps": [
            # Full 10w seismic-braced modern concrete & glass base (y=6..14)
            deck("la_deck_conc", 0, 6, 10, 2),
            *walls("la_wall_modern", 0, 8, 12, 10, gf_rows=0),
            *walls("gl_wall_sandstone", 0, 12, 14, 10, gf_rows=2),
            # Asymmetric left-shifted 7w Reforma glass tower shaft (x=0..6, y=0..7)
            deck("la_deck_modern", 0, 0, 7, 3),
            *walls("la_wall_glass", 0, 3, 8, 7, gf_rows=0),
            # Grounded solar-louver mechanical penthouse + comms + terrace greenery
            p("m087_crown_solar_penthouse_2x2", 2, 0),
            p("gl_prop_antenna", 5, 1),
            p("la_prop_hvac", 1, 1),
            p("la_prop_solar_2x1", 7, 6),
            # Bold seismic diagrid curtain wall rhythm
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4], [3, 5, 7]),
            *win_1x1("la_win_brise", [3], [3, 5, 7]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 4, 5], [4, 6]),
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 7], [8, 10]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], [9, 11]),
            *win_1x1("la_win_arched", [1, 2, 7, 8], [12]),
            p("m087_sign_bank_bronze_2x1", 4, 12),
            p("gl_win_shop_2x1", 1, 13),
            p("m087_door_marble_podium_3x1", 3, 13),
            p("gl_win_shop_2x1", 7, 13),
        ],
    })

    # 4. Panama City Avenida Balboa Waterfront Skyscraper (11x14)
    buildings.append({
        "id": "m087_panama_balboa_sail_tower",
        "nameKo": "파나마 아베니다 발보아 해안 마천루",
        "nameEn": "Panama City Avenida Balboa Waterfront Skyscraper",
        "category": "office",
        "style": "latam-cbd-waterfront",
        "interior": "office",
        "width": 11,
        "height": 14,
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:pa", "파나마시티", "아베니다발보아", "해안마천루", "유리빌딩",
            "금융타워", "panama-city", "avenida-balboa", "waterfront", "skyscraper", "glass-tower", "cbd",
        ],
        "stamps": [
            # Right stepped panoramic sky-garden wing (x=6..10, y=5..14) with 2-row deck
            deck("la_deck_modern", 6, 5, 5, 2),
            *walls("la_wall_glass", 6, 7, 12, 5, gf_rows=0),
            *walls("gl_wall_civic_white", 6, 12, 14, 5, gf_rows=2),
            # Left soaring 7w ocean-glass tower (x=0..6, y=0..14) with 3-row steel deck
            deck("gl_deck_steel", 0, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 12, 7, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 7, gf_rows=2),
            # Grounded atrium crown on tall shaft + tropical sky terrace on right wing
            p("m087_crown_atrium_stepped_3x2", 2, 0),
            p("la_prop_hvac", 1, 1),
            p("la_prop_bougainvillea_2x1", 8, 5),
            p("gl_prop_skylight_2x1", 8, 6),
            # Soaring ocean-reflective glazing
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4], [3, 5, 7, 9, 11]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 4, 5], [4, 6, 8, 10]),
            *win_2x1("m087_win_diagrid_bay_2x1", [7], [7, 9, 11]),
            *win_1x1("la_win_brise", [9], [7, 9, 11]),
            *win_1x1("gl_win_ribbon", [7, 8, 9], [8, 10]),
            # Ground lobby & bronze signage
            *win_1x1("gl_win_ribbon", [1, 2, 8, 9], [12]),
            p("m087_sign_bank_bronze_2x1", 4, 12),
            p("la_win_shop_2x1", 1, 13),
            p("m087_door_marble_podium_3x1", 4, 13),
            p("la_win_shop_2x1", 8, 13),
        ],
    })

    # 5. São Paulo Faria Lima Investment Bank HQ (12x12)
    buildings.append({
        "id": "m087_faria_lima_investment_bank",
        "nameKo": "상파울루 파리아 리마 투자은행 본점",
        "nameEn": "Sao Paulo Faria Lima Investment Bank HQ",
        "category": "bank",
        "style": "latam-cbd-bank",
        "interior": "bank",
        "width": 12,
        "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:br", "상파울루", "파리아리마", "투자은행", "은행", "금융본점",
            "헬리패드", "sao-paulo", "faria-lima", "investment-bank", "bank", "financial-hq", "cbd",
        ],
        "stamps": [
            # Full 12w monumental white-marble banking podium (y=6..12)
            deck("gl_deck_conc", 0, 6, 12, 2),
            *walls("gl_wall_civic_white", 0, 8, 12, 12, gf_rows=2),
            # 8w dark-glass investment banking shaft (x=2..9, y=0..7) with 3-row modern deck
            deck("la_deck_modern", 2, 0, 8, 3),
            *walls("la_wall_glass", 2, 3, 8, 8, gf_rows=0),
            # Grounded Paulista helipad + solar array on roof deck
            p("m087_prop_paulista_helipad_3x2", 4, 0),
            p("la_prop_solar_2x1", 7, 1),
            p("gl_prop_hvac", 3, 1),
            p("la_prop_sat_dish", 1, 6),
            p("la_prop_hvac", 10, 6),
            # Upper banking curtain bays
            *win_2x1("m087_win_diagrid_bay_2x1", [3, 5, 7], [3, 5, 7]),
            *win_1x1("gl_win_ribbon", [3, 4, 5, 6, 7, 8], [4, 6]),
            # Lower marble banking hall facade
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 9], [8]),
            *win_1x1("gl_win_arched", [4, 5, 6, 7], [8]),
            *win_1x1("la_win_brise", [1, 2, 9, 10], [9]),
            *win_1x1("gl_win_ribbon", [4, 5, 6, 7], [9]),
            p("m087_sign_bank_bronze_2x1", 5, 10),
            *win_1x1("gl_win_arched", [1, 2, 9, 10], [10]),
            # Monumental financial entrance
            p("la_win_shop_2x1", 1, 11),
            p("m087_door_marble_podium_3x1", 4, 11),
            p("la_win_shop_2x1", 8, 11),
        ],
    })

    # 6. Buenos Aires Microcentro Central Bank (13x10)
    buildings.append({
        "id": "m087_buenos_aires_central_bank",
        "nameKo": "부에노스아이레스 미크로센트로 중앙은행",
        "nameEn": "Buenos Aires Microcentro Central Bank",
        "category": "bank",
        "style": "latam-civic-bank",
        "interior": "bank",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 3, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:ar", "부에노스아이레스", "미크로센트로", "중앙은행", "은행",
            "금융청사", "buenos-aires", "microcentro", "central-bank", "bank", "financial-district", "cbd",
        ],
        "stamps": [
            # Full 13w classical-modern travertine banking block (y=3..10) with 2-row sand deck
            deck("gl_deck_sand", 0, 3, 13, 2),
            *walls("gl_wall_sandstone", 0, 5, 8, 13, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 8, 10, 13, gf_rows=2),
            # Recessed 7w executive glass attic penthouse (x=3..9, y=0..4) with 2-row steel deck
            deck("gl_deck_steel", 3, 0, 7, 2),
            *walls("la_wall_glass", 3, 2, 5, 7, gf_rows=0),
            # Grounded skylights, solar panels & comms on decks
            p("gl_prop_skylight_2x1", 4, 0),
            p("gl_prop_skylight_2x1", 7, 0),
            p("la_prop_hvac", 1, 3),
            p("la_prop_sat_dish", 11, 3),
            # Attic executive glazing
            *win_2x1("m087_win_diagrid_bay_2x1", [4, 7], [2]),
            *win_1x1("gl_win_ribbon", [4, 5, 6, 7, 8], [3]),
            # Grand rhythmic arched banking hall windows
            *win_1x1("la_win_arched", [1, 2, 4, 5, 6, 7, 8, 10, 11], [5, 7]),
            *win_1x1("gl_win_casement_lit", [1, 2, 4, 5, 7, 8, 10, 11], [6]),
            p("m087_sign_bank_bronze_2x1", 5, 8),
            p("gl_sign_civic_2x1", 1, 8),
            p("gl_sign_civic_2x1", 10, 8),
            # Triple banking portals
            p("gl_door_civic_2x1", 1, 9),
            p("m087_door_marble_podium_3x1", 5, 9),
            p("gl_door_civic_2x1", 10, 9),
        ],
    })

    # 7. Santiago Las Condes Private Wealth Bank (9x11)
    buildings.append({
        "id": "m087_santiago_andes_private_bank",
        "nameKo": "산티아고 라스콘데스 프라이빗 뱅크",
        "nameEn": "Santiago Las Condes Private Wealth Bank",
        "category": "bank",
        "style": "latam-cbd-bank",
        "interior": "bank",
        "width": 9,
        "height": 11,
        "doorEvents": [{"x": 3, "y": 10, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:cl", "산티아고", "라스콘데스", "프라이빗뱅크", "은행", "금융빌딩",
            "santiago", "las-condes", "private-bank", "bank", "wealth-management", "cbd",
        ],
        "stamps": [
            # Sleek 9x11 white-concrete & glass private banking tower with 3-row modern deck
            deck("la_deck_modern", 0, 0, 9, 3),
            *walls("la_wall_modern", 0, 3, 9, 9, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 9, 11, 9, gf_rows=2),
            # Grounded solar-louver penthouse + solar array
            p("m087_crown_solar_penthouse_2x2", 3, 0),
            p("la_prop_solar_2x1", 6, 1),
            p("la_prop_hvac", 1, 1),
            # Refined alternating diagrid & brise-soleil banking facade
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 6], [3, 5, 7]),
            *win_1x1("la_win_brise", [1, 2, 3, 4, 5, 6, 7], [4, 6, 8]),
            # Bronze fascia plaque & grand marble entrance
            *win_1x1("gl_win_arched", [1, 7], [9]),
            p("m087_sign_bank_bronze_2x1", 3, 9),
            p("la_win_shop_2x1", 1, 10),
            p("m087_door_marble_podium_3x1", 3, 10),
            p("la_win_shop_2x1", 6, 10),
        ],
    })

    # 8. Panama City International Banking Center Tower (11x13)
    buildings.append({
        "id": "m087_panama_offshore_bank_plaza",
        "nameKo": "파나마 국제금융센터 은행 타워",
        "nameEn": "Panama International Banking Center Tower",
        "category": "bank",
        "style": "latam-cbd-bank",
        "interior": "bank",
        "width": 11,
        "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:pa", "파나마시티", "국제금융센터", "은행타워", "은행", "마천루",
            "panama-city", "banking-center", "bank-tower", "bank", "financial-tower", "cbd",
        ],
        "stamps": [
            # Full 11w sandstone banking podium (y=7..13) with 2-row terrace deck
            deck("gl_deck_sand", 0, 7, 11, 2),
            *walls("gl_wall_sandstone", 0, 9, 13, 11, gf_rows=2),
            # Central 7w international azure glass shaft (x=2..8, y=0..8) with 3-row steel deck
            deck("gl_deck_steel", 2, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 9, 7, gf_rows=0),
            # Grounded rooftop helipad + satellite dish + podium planters
            p("m087_prop_paulista_helipad_3x2", 4, 0),
            p("gl_prop_sat_dish", 3, 1),
            p("la_prop_bougainvillea_2x1", 0, 7),
            p("la_prop_bougainvillea_2x1", 9, 7),
            # Glass banking tower rhythm
            *win_2x1("m087_win_diagrid_bay_2x1", [3, 6], [3, 5, 7]),
            *win_1x1("gl_win_ribbon", [3, 4, 5, 6, 7], [4, 6]),
            # Podium banking windows & bronze bank sign
            *win_1x1("la_win_arched", [1, 2, 4, 5, 6, 8, 9], [9]),
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 8], [10]),
            *win_1x1("gl_win_ribbon", [1, 2, 8, 9], [11]),
            p("m087_sign_bank_bronze_2x1", 4, 11),
            p("gl_win_shop_2x1", 1, 12),
            p("m087_door_marble_podium_3x1", 4, 12),
            p("gl_win_shop_2x1", 8, 12),
        ],
    })

    # 9. São Paulo Paulista Flagship Department Store (14x10)
    buildings.append({
        "id": "m087_paulista_flagship_dept_store",
        "nameKo": "상파울루 파울리스타 플래그십 백화점",
        "nameEn": "Sao Paulo Paulista Flagship Department Store",
        "category": "commercial",
        "style": "latam-cbd-department-store",
        "interior": "department_store",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 3, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:br", "상파울루", "파울리스타", "백화점", "플래그십", "상업",
            "sao-paulo", "paulista", "department-store", "flagship", "retail", "cbd",
        ],
        "stamps": [
            # Wide 14w symmetrical department store wings (y=2..10) with 2-row concrete deck
            deck("la_deck_conc", 0, 2, 14, 2),
            *walls("la_wall_modern", 0, 4, 8, 14, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 8, 10, 14, gf_rows=2),
            # Central 6w raised glass atrium pavilion (x=4..9, y=0..4) with 2-row steel deck
            deck("gl_deck_steel", 4, 0, 6, 2),
            *walls("la_wall_glass", 4, 2, 5, 6, gf_rows=0),
            # Grounded atrium crown & wing skylights on solid decks
            p("m087_crown_atrium_stepped_3x2", 5, 0),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_skylight_2x1", 11, 2),
            # Luxury multi-floor department display bays
            *win_2x1("m087_win_diagrid_bay_2x1", [5, 7], [2, 4]),
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 11], [4, 6]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 5, 6, 7, 8, 10, 11, 12], [5]),
            *win_2x1("m087_win_diagrid_bay_2x1", [4, 8], [6]),
            *win_1x1("la_win_brise", [3, 10], [6]),
            # Fascia sign, boutique awnings & triple street portals
            p("m087_sign_bank_bronze_2x1", 6, 7),
            p("la_awning_teal_2x1", 1, 8),
            p("la_awning_teal_2x1", 11, 8),
            *win_1x1("gl_win_ribbon", [3, 4, 9, 10], [8]),
            p("la_door_glass_2x1", 1, 9),
            p("la_win_shop_2x1", 3, 9),
            p("m087_door_marble_podium_3x1", 5, 9),
            p("la_win_shop_2x1", 8, 9),
            p("la_door_glass_2x1", 11, 9),
        ],
    })

    # 10. Mexico City Polanco Luxury Department Store (13x11)
    buildings.append({
        "id": "m087_polanco_palacio_dept_store",
        "nameKo": "멕시코시티 폴랑코 럭셔리 백화점",
        "nameEn": "Mexico City Polanco Luxury Department Store",
        "category": "commercial",
        "style": "latam-cbd-department-store",
        "interior": "department_store",
        "width": 13,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 3, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:mx", "멕시코시티", "폴랑코", "럭셔리백화점", "백화점", "명품관",
            "mexico-city", "polanco", "department-store", "luxury-retail", "palacio", "cbd",
        ],
        "stamps": [
            # Full 13w sculptural sandstone luxury department store (y=3..11)
            deck("gl_deck_sand", 0, 3, 13, 2),
            *walls("gl_wall_sandstone", 0, 5, 9, 13, gf_rows=0),
            *walls("la_wall_modern", 0, 9, 11, 13, gf_rows=2),
            # Stepped central 7w Polanco atrium penthouse (x=3..9, y=0..4)
            deck("la_deck_modern", 3, 0, 7, 2),
            *walls("gl_wall_glass_dubai", 3, 2, 5, 7, gf_rows=0),
            # Grounded solar-louver penthouse, comms & tropical terrace planters
            p("m087_crown_solar_penthouse_2x2", 5, 0),
            p("la_prop_bougainvillea_2x1", 1, 3),
            p("la_prop_bougainvillea_2x1", 10, 3),
            p("la_prop_hvac", 4, 0),
            p("gl_prop_skylight_2x1", 7, 0),
            # Sculptural arched + diagrid showcase levels
            *win_2x1("m087_win_diagrid_bay_2x1", [4, 7], [2, 4]),
            *win_1x1("gl_win_ribbon", [4, 5, 6, 7, 8], [3]),
            *win_1x1("la_win_arched", [1, 2, 4, 5, 6, 7, 8, 10, 11], [5, 7]),
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 7, 10], [6]),
            *win_1x1("la_win_brise", [1, 2, 10, 11], [8]),
            p("m087_sign_bank_bronze_2x1", 5, 8),
            p("la_awning_orange_2x1", 1, 9),
            p("la_awning_orange_2x1", 10, 9),
            *win_1x1("gl_win_ribbon", [3, 4, 8, 9], [9]),
            # Triple retail portals & showcase vitrines
            p("la_door_glass_2x1", 1, 10),
            p("gl_win_shop_2x1", 3, 10),
            p("m087_door_marble_podium_3x1", 5, 10),
            p("gl_win_shop_2x1", 8, 10),
            p("la_door_glass_2x1", 10, 10),
        ],
    })

    # 11. Buenos Aires Recoleta Atrium Department Store (12x9)
    buildings.append({
        "id": "m087_recoleta_galerias_dept_store",
        "nameKo": "부에노스아이레스 레콜레타 아트리움 백화점",
        "nameEn": "Buenos Aires Recoleta Atrium Department Store",
        "category": "commercial",
        "style": "latam-heritage-dept-store",
        "interior": "department_store",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 4, "y": 8, "w": 3, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:ar", "부에노스아이레스", "레콜레타", "백화점", "아트리움", "갤러리아",
            "buenos-aires", "recoleta", "department-store", "galerias", "atrium", "retail", "cbd",
        ],
        "stamps": [
            # Grand 12x9 Porteño sandstone & dome department emporium (2-row top deck)
            deck("la_deck_terra", 0, 0, 12, 2),
            *walls("gl_wall_sandstone", 0, 2, 7, 12, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 7, 9, 12, gf_rows=2),
            # Grounded heritage cupola dome & twin skylights on 2-row deck
            p("gl_prop_dome_2x2", 5, 0),
            p("gl_prop_skylight_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 9, 0),
            # Elegant arched gallery facade & warm interior displays
            *win_1x1("la_win_arched", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [3, 5]),
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 7, 9], [4]),
            *win_1x1("la_win_colonial_balc", [1, 3, 8, 10], [6]),
            p("m087_sign_bank_bronze_2x1", 5, 6),
            p("la_awning_red_2x1", 1, 7),
            p("la_awning_red_2x1", 9, 7),
            # Ground-floor grand marble entrance & display windows
            p("la_win_shop_2x1", 1, 8),
            p("la_win_arched", 3, 8),
            p("m087_door_marble_podium_3x1", 4, 8),
            p("la_win_arched", 7, 8),
            p("la_win_arched", 8, 8),
            p("la_door_colonial_2x1", 9, 8),
        ],
    })

    # 12. São Paulo Berrini 5-Star Business Hotel (11x13)
    buildings.append({
        "id": "m087_berrini_executive_hotel",
        "nameKo": "상파울루 베리니 5성급 비즈니스 호텔",
        "nameEn": "Sao Paulo Berrini 5-Star Business Hotel",
        "category": "hotel",
        "style": "latam-cbd-hotel",
        "interior": "hotel",
        "width": 11,
        "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:br", "상파울루", "베리니", "비즈니스호텔", "호텔", "5성급호텔",
            "헬리패드", "sao-paulo", "berrini", "business-hotel", "luxury-hotel", "hotel", "cbd",
        ],
        "stamps": [
            # Full 11w luxury hotel porte-cochere & ballroom podium (y=9..13)
            deck("la_deck_conc", 0, 9, 11, 2),
            *walls("gl_wall_civic_white", 0, 11, 13, 11, gf_rows=2),
            # Tall 9w guestroom slab (x=1..9, y=0..10) with 3-row modern deck
            deck("la_deck_modern", 1, 0, 9, 3),
            *walls("la_wall_modern", 1, 3, 11, 9, gf_rows=0),
            # Grounded rooftop helipad + cooling tower on 3-row hotel roof
            p("m087_prop_paulista_helipad_3x2", 2, 0),
            p("la_prop_hvac", 5, 1),
            p("gl_prop_cooling_tower_2x2", 7, 0),
            # Sunlit executive suite window grid with warm lit rooms
            *win_1x1("la_win_casement", [2, 3, 4, 5, 6, 7, 8], [3, 5, 7, 9], lit_part="la_win_casement_lit"),
            *win_2x1("m087_win_diagrid_bay_2x1", [2, 5, 7], [4, 6, 8]),
            # Grand porte-cochere lobby & bronze hotel plaque
            *win_1x1("gl_win_arched", [1, 2, 8, 9], [11]),
            p("m087_sign_bank_bronze_2x1", 4, 11),
            p("gl_win_shop_2x1", 1, 12),
            p("m087_door_marble_podium_3x1", 4, 12),
            p("gl_win_shop_2x1", 8, 12),
        ],
    })

    # 13. Buenos Aires Puerto Madero Grand Hotel (13x12)
    buildings.append({
        "id": "m087_puerto_madero_grand_hotel",
        "nameKo": "부에노스아이레스 푸에르토 마데로 그랜드 호텔",
        "nameEn": "Buenos Aires Puerto Madero Grand Hotel",
        "category": "hotel",
        "style": "latam-waterfront-hotel",
        "interior": "hotel",
        "width": 13,
        "height": 12,
        "doorEvents": [
            {"x": 5, "y": 11, "w": 3, "h": 1},
            {"x": 10, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:ar", "부에노스아이레스", "푸에르토마데로", "그랜드호텔", "비즈니스호텔",
            "호텔", "워터프론트", "buenos-aires", "puerto-madero", "grand-hotel", "business-hotel", "cbd",
        ],
        "stamps": [
            # Full 13w Puerto Madero red-brick heritage dockland podium (y=7..12)
            deck("la_deck_terra", 0, 7, 13, 2),
            *walls("la_wall_brick", 0, 9, 12, 13, gf_rows=2),
            # Sleek 9w contemporary glass hotel tower rising from dockland base (x=2..10, y=0..8)
            deck("gl_deck_steel", 2, 0, 9, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 9, 9, gf_rows=0),
            # Grounded stepped sky-lounge crown + rooftop garden planters
            p("m087_crown_atrium_stepped_3x2", 5, 0),
            p("la_prop_hvac", 3, 1),
            p("la_prop_antenna", 9, 1),
            p("la_prop_bougainvillea_2x1", 0, 7),
            p("la_prop_bougainvillea_2x1", 11, 7),
            # Contemporary glazed suite tower
            *win_2x1("m087_win_diagrid_bay_2x1", [3, 6, 8], [3, 5, 7]),
            *win_1x1("gl_win_casement", [3, 4, 5, 6, 7, 8, 9], [4, 6], lit_part="gl_win_casement_lit"),
            # Brick dockland arched lounge & twin entrances
            *win_1x1("la_win_arched", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], [9]),
            *win_1x1("la_win_colonial_balc", [1, 2, 9, 11], [10]),
            p("m087_sign_bank_bronze_2x1", 5, 10),
            p("la_win_shop_2x1", 1, 11),
            p("m087_door_marble_podium_3x1", 5, 11),
            p("la_door_glass_2x1", 10, 11),
        ],
    })

    # 14. Santiago Sanhattan Convention Business Hotel (12x13)
    buildings.append({
        "id": "m087_sanhattan_convention_hotel",
        "nameKo": "산티아고 산하탄 컨벤션 비즈니스 호텔",
        "nameEn": "Santiago Sanhattan Convention Business Hotel",
        "category": "hotel",
        "style": "latam-cbd-hotel",
        "interior": "hotel",
        "width": 12,
        "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 5, "y": 12, "w": 3, "h": 1},
        ],
        "tags": [
            "region:latam", "country:cl", "산티아고", "산하탄", "컨벤션호텔", "비즈니스호텔", "호텔",
            "santiago", "sanhattan", "convention-hotel", "business-hotel", "hotel", "cbd",
        ],
        "stamps": [
            # Full 12w convention ballroom podium (y=7..13) with 2-row concrete deck
            deck("gl_deck_conc", 0, 7, 12, 2),
            *walls("la_wall_modern", 0, 9, 11, 12, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 11, 13, 12, gf_rows=2),
            # Right-offset 8w high-rise guest tower (x=4..11, y=0..8) with 3-row steel deck
            deck("gl_deck_steel", 4, 0, 8, 3),
            *walls("la_wall_glass", 4, 3, 9, 8, gf_rows=0),
            # Grounded solar-louver penthouse + skylights on convention deck
            p("m087_crown_solar_penthouse_2x2", 7, 0),
            p("gl_prop_hvac", 5, 1),
            p("gl_prop_skylight_2x1", 1, 7),
            # High-rise executive hotel rooms & panoramic sky-bar floor
            *win_2x1("m087_win_diagrid_bay_2x1", [5, 8], [3, 7]),
            *win_1x1("gl_win_casement", [5, 6, 7, 8, 9, 10], [4, 5, 6], lit_part="gl_win_casement_lit"),
            *win_1x1("la_win_brise", [10], [3, 7]),
            # Convention podium glazing & vertical hotel sign
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 7, 9], [9]),
            *win_1x1("gl_win_ribbon", [1, 2, 4, 5, 6, 7, 8, 9, 10], [10]),
            p("la_sign_vert_1x2", 3, 9),
            *win_1x1("gl_win_arched", [1, 2, 9, 10], [11]),
            p("m087_sign_bank_bronze_2x1", 5, 11),
            # Ballroom entrance + main marble hotel lobby
            p("gl_door_terminal_2x1", 1, 12),
            p("m087_door_marble_podium_3x1", 5, 12),
            p("la_win_shop_2x1", 9, 12),
        ],
    })

    # 15. Mexico City Santa Fe Boutique Business Hotel (8x11)
    buildings.append({
        "id": "m087_santa_fe_boutique_hotel",
        "nameKo": "멕시코시티 산타페 부티크 비즈니스 호텔",
        "nameEn": "Mexico City Santa Fe Boutique Business Hotel",
        "category": "hotel",
        "style": "latam-cbd-boutique-hotel",
        "interior": "hotel",
        "width": 8,
        "height": 11,
        "doorEvents": [{"x": 2, "y": 10, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:mx", "멕시코시티", "산타페", "부티크호텔", "비즈니스호텔", "호텔",
            "mexico-city", "santa-fe", "boutique-hotel", "business-hotel", "hotel", "cbd",
        ],
        "stamps": [
            # Slim 8x11 vertical Santa Fe executive hotel with 3-row modern deck
            deck("la_deck_modern", 0, 0, 8, 3),
            *walls("la_wall_teal", 0, 3, 9, 8, gf_rows=0),
            *walls("la_wall_modern", 0, 9, 11, 8, gf_rows=2),
            # Grounded solar-louver mechanical penthouse + comms
            p("m087_crown_solar_penthouse_2x2", 3, 0),
            p("la_prop_hvac", 1, 1),
            p("la_prop_antenna", 6, 1),
            # Boutique sunlit suite bays
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 5], [3, 5, 7]),
            *win_1x1("la_win_casement_lit", [3, 4], [3, 5, 7]),
            *win_1x1("la_win_brise", [1, 2, 3, 4, 5, 6], [4, 6, 8]),
            # Bronze marquee plaque & marble podium lobby
            p("m087_sign_bank_bronze_2x1", 3, 9),
            *win_1x1("gl_win_ribbon", [1, 6], [9]),
            p("la_win_brise", 1, 10),
            p("m087_door_marble_podium_3x1", 2, 10),
            p("la_win_shop_2x1", 5, 10),
        ],
    })

    # 16. Panama City Punta Pacífica Oceanview Hotel Tower (10x13)
    buildings.append({
        "id": "m087_panama_oceanview_hotel",
        "nameKo": "파나마 푼타파시피카 오션뷰 호텔 타워",
        "nameEn": "Panama Punta Pacifica Oceanview Hotel Tower",
        "category": "hotel",
        "style": "latam-cbd-resort-hotel",
        "interior": "hotel",
        "width": 10,
        "height": 13,
        "doorEvents": [{"x": 3, "y": 12, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:pa", "파나마시티", "푼타파시피카", "오션뷰호텔", "비즈니스호텔",
            "호텔타워", "panama-city", "punta-pacifica", "oceanview-hotel", "business-hotel", "cbd",
        ],
        "stamps": [
            # Full 10w tropical resort-business podium (y=8..13) with 2-row deck
            deck("la_deck_conc", 0, 8, 10, 2),
            *walls("gl_wall_civic_white", 0, 10, 13, 10, gf_rows=2),
            # Recessed 8w ocean-glass hotel shaft (x=1..8, y=0..9) with 3-row steel deck
            deck("gl_deck_steel", 1, 0, 8, 3),
            *walls("gl_wall_glass_dubai", 1, 3, 10, 8, gf_rows=0),
            # Grounded helipad + penthouse + comms on 3-row hotel roof
            p("m087_prop_paulista_helipad_3x2", 2, 0),
            p("la_prop_antenna", 5, 1),
            p("gl_prop_penthouse_2x2", 6, 0),
            # Panoramic oceanfront suite balconies & diagrid lounges
            *win_2x1("m087_win_diagrid_bay_2x1", [2, 6], [3, 6]),
            *win_1x1("la_win_colonial_balc", [4, 5], [3, 6]),
            *win_1x1("gl_win_casement", [2, 3, 4, 5, 6, 7], [4, 5, 7, 8], lit_part="gl_win_casement_lit"),
            # Ground-level resort-business marble podium
            *win_1x1("la_win_arched", [1, 2, 7, 8], [10]),
            p("m087_sign_bank_bronze_2x1", 4, 10),
            p("la_awning_teal_2x1", 1, 11),
            p("la_awning_teal_2x1", 7, 11),
            p("la_win_shop_2x1", 1, 12),
            p("m087_door_marble_podium_3x1", 3, 12),
            p("la_win_shop_2x1", 7, 12),
        ],
    })

    # 17. São Paulo Iguatemi Contemporary Urban Shopping Mall (15x9)
    buildings.append({
        "id": "m087_iguatemi_urban_shopping_mall",
        "nameKo": "상파울루 이구아테미 어반 쇼핑몰",
        "nameEn": "Sao Paulo Iguatemi Urban Shopping Mall",
        "category": "commercial",
        "style": "latam-cbd-shopping-mall",
        "interior": "shopping_mall",
        "width": 15,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 3, "h": 1},
            {"x": 12, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:br", "상파울루", "이구아테미", "쇼핑몰", "복합쇼핑센터", "상업",
            "sao-paulo", "iguatemi", "shopping-mall", "urban-mall", "retail-center", "cbd",
        ],
        "stamps": [
            # Wide 15w symmetrical contemporary mall wings (y=2..9) with 2-row concrete deck
            deck("la_deck_conc", 0, 2, 15, 2),
            *walls("la_wall_modern", 0, 4, 7, 15, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 7, 9, 15, gf_rows=2),
            # Central 7w raised glass atrium hall (x=4..10, y=0..4) with 2-row steel deck
            deck("gl_deck_steel", 4, 0, 7, 2),
            *walls("gl_wall_glass_dubai", 4, 2, 5, 7, gf_rows=0),
            # Grounded atrium crown + wing skylights & solar arrays
            p("m087_crown_atrium_stepped_3x2", 6, 0),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_solar_2x1", 12, 2),
            # Atrium & gallery facades
            *win_2x1("m087_win_diagrid_bay_2x1", [5, 8], [2, 4]),
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 12], [4, 6]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 5, 6, 7, 8, 9, 11, 12, 13], [5]),
            *win_2x1("m087_win_diagrid_bay_2x1", [4, 9], [6]),
            p("m087_sign_bank_bronze_2x1", 6, 6),
            # Awnings & triple mall entrances
            p("gl_awning_teal_2x1", 1, 7),
            p("gl_awning_blue_2x1", 3, 7),
            p("gl_awning_blue_2x1", 10, 7),
            p("gl_awning_teal_2x1", 12, 7),
            p("la_door_glass_2x1", 1, 8),
            p("gl_win_shop_2x1", 3, 8),
            p("m087_door_marble_podium_3x1", 6, 8),
            p("gl_win_shop_2x1", 9, 8),
            p("la_door_glass_2x1", 12, 8),
        ],
    })

    # 18. Santiago Parque Arauco Terraced Shopping Galleria (14x9)
    buildings.append({
        "id": "m087_parque_arauco_galleria_mall",
        "nameKo": "산티아고 파르케 아라우코 테라스 쇼핑몰",
        "nameEn": "Santiago Parque Arauco Terraced Shopping Galleria",
        "category": "commercial",
        "style": "latam-cbd-shopping-mall",
        "interior": "shopping_mall",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 3, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:cl", "산티아고", "파르케아라우코", "테라스쇼핑몰", "쇼핑몰", "갤러리아",
            "santiago", "parque-arauco", "shopping-mall", "galleria", "terrace-mall", "cbd",
        ],
        "stamps": [
            # Full 14w sunlit open-air lifestyle mall lower block (y=3..9)
            deck("la_deck_terra", 0, 3, 14, 2),
            *walls("gl_wall_sandstone", 0, 5, 7, 14, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 7, 9, 14, gf_rows=2),
            # Stepped 8w upper glass promenade pavilion (x=3..10, y=0..4)
            deck("la_deck_modern", 3, 0, 8, 2),
            *walls("la_wall_glass", 3, 2, 5, 8, gf_rows=0),
            # Grounded solar penthouse, skylights & Andean boulevard garden terraces
            p("m087_crown_solar_penthouse_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("gl_prop_skylight_2x1", 8, 0),
            p("la_prop_bougainvillea_2x1", 1, 3),
            p("la_prop_bougainvillea_2x1", 11, 3),
            # Upper promenade & lower luxury retail bays
            *win_2x1("m087_win_diagrid_bay_2x1", [4, 6, 8], [2]),
            *win_1x1("gl_win_ribbon", [4, 5, 6, 7, 8, 9], [3]),
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 8, 11], [5]),
            *win_1x1("la_win_brise", [3, 6, 7, 10], [5]),
            *win_1x1("la_win_arched", [1, 2, 4, 9, 11, 12], [6]),
            p("m087_sign_bank_bronze_2x1", 6, 6),
            p("la_awning_orange_2x1", 1, 7),
            p("la_awning_teal_2x1", 11, 7),
            # Triple street-level galleria entrances
            p("la_door_glass_2x1", 1, 8),
            p("la_win_shop_2x1", 3, 8),
            p("m087_door_marble_podium_3x1", 5, 8),
            p("la_win_shop_2x1", 8, 8),
            p("la_door_glass_2x1", 11, 8),
        ],
    })

    # 19. Mexico City Reforma 222 Mixed-Use Shopping & Office Mall (13x12)
    buildings.append({
        "id": "m087_reforma_222_mixed_mall",
        "nameKo": "멕시코시티 레포르마 복합 쇼핑·오피스몰",
        "nameEn": "Mexico City Reforma Mixed-Use Shopping & Office Mall",
        "category": "commercial",
        "style": "latam-cbd-mixed-mall",
        "interior": "shopping_mall",
        "width": 13,
        "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 3, "h": 1},
            {"x": 10, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:mx", "멕시코시티", "레포르마222", "복합쇼핑몰", "쇼핑몰", "오피스몰",
            "mexico-city", "reforma-222", "mixed-use", "shopping-mall", "office-mall", "cbd",
        ],
        "stamps": [
            # Full 13w 4-story glass shopping podium (y=6..12) with 2-row concrete deck
            deck("la_deck_conc", 0, 6, 13, 2),
            *walls("la_wall_modern", 0, 8, 10, 13, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 10, 12, 13, gf_rows=2),
            # Left-offset 7w Reforma glass office tower rising above mall (x=1..7, y=0..7)
            deck("gl_deck_steel", 1, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 1, 3, 8, 7, gf_rows=0),
            # Grounded solar penthouse on tower + mall terrace skylights & garden
            p("m087_crown_solar_penthouse_2x2", 3, 0),
            p("la_prop_hvac", 2, 1),
            p("gl_prop_antenna", 6, 1),
            p("gl_prop_skylight_2x1", 9, 6),
            p("la_prop_bougainvillea_2x1", 11, 6),
            # Upper office shaft glazing
            *win_2x1("m087_win_diagrid_bay_2x1", [2, 5], [3, 5]),
            *win_1x1("gl_win_ribbon", [2, 3, 4, 5, 6], [4, 6]),
            # Lower multi-anchor shopping podium facade
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4, 7, 10], [8]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], [9]),
            p("m087_sign_bank_bronze_2x1", 5, 10),
            p("la_awning_red_2x1", 1, 10),
            p("la_awning_red_2x1", 10, 10),
            # Triple shopping center entrances & vitrines
            p("gl_door_terminal_2x1", 1, 11),
            p("la_win_shop_2x1", 3, 11),
            p("m087_door_marble_podium_3x1", 5, 11),
            p("la_win_shop_2x1", 8, 11),
            p("gl_door_terminal_2x1", 10, 11),
        ],
    })

    # 20. São Paulo Vila Olímpia Slim Fintech Tower (7x12)
    buildings.append({
        "id": "m087_vila_olimpia_fintech_tower",
        "nameKo": "상파울루 빌라 올림피아 핀테크 슬림 타워",
        "nameEn": "Sao Paulo Vila Olimpia Slim Fintech Tower",
        "category": "office",
        "style": "latam-cbd-fintech",
        "interior": "office",
        "width": 7,
        "height": 12,
        "doorEvents": [{"x": 2, "y": 11, "w": 3, "h": 1}],
        "tags": [
            "region:latam", "country:br", "상파울루", "빌라올림피아", "핀테크", "슬림타워", "유리빌딩",
            "은행", "오피스", "sao-paulo", "vila-olimpia", "fintech", "slim-tower", "office", "cbd",
        ],
        "stamps": [
            # Sleek narrow-lot 7x12 Brazilian fintech glass tower with 3-row modern deck
            deck("la_deck_modern", 0, 0, 7, 3),
            *walls("la_wall_glass", 0, 3, 10, 7, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 10, 12, 7, gf_rows=2),
            # Grounded solar-louver mechanical penthouse + comms dish
            p("m087_crown_solar_penthouse_2x2", 2, 0),
            p("la_prop_antenna", 5, 1),
            p("la_prop_hvac", 1, 1),
            # Crisp narrow-lot diagrid + brise-soleil vertical rhythm
            *win_2x1("m087_win_diagrid_bay_2x1", [1, 4], [3, 5, 7, 9]),
            *win_1x1("la_win_brise", [3], [3, 5, 7, 9]),
            *win_1x1("gl_win_ribbon", [1, 2, 3, 4, 5], [4, 6, 8]),
            # Bronze fintech sign & grand 3x1 marble podium lobby
            p("m087_sign_bank_bronze_2x1", 2, 10),
            *win_1x1("gl_win_ribbon", [1, 5], [10]),
            p("m087_door_marble_podium_3x1", 2, 11),
            p("la_win_brise", 1, 11),
            p("la_win_brise", 5, 11),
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
