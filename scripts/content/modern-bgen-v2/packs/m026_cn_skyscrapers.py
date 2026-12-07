"""Pack `m026_cn_skyscrapers` — Global Modern 2,000 Catalog (`modern_city`, region=`cn`).

Authors 6 bespoke Shanghai Pudong / Shenzhen / Beijing CBD architectural 16px modular parts
(`m026_*`) and compiles 20 distinct Chinese skyscrapers, financial towers, tech HQs, luxury hotels,
neo-Chinese landmark towers, and atrium mega-malls into:
  `tiledata/modern-city/global2000/packs/m026_cn_skyscrapers/`.

Strict invariants:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio <= 0.32)
  - True 2-layer RPG Maker cell compilation (0px diff vs flat)
  - >= 2 roof rows on every roof/terrace mass, grounded props only on solid roof cells
  - Zero floating 8-connected components, non-overlapping openings, flush bottom-row doorEvents
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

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

PACK_ID = "m026_cn_skyscrapers"
PACK_CODE = "m026"
REGION = "cn"
PACK_TITLE = "중국 상하이·선전 CBD 마천루 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Shanghai Pudong / Shenzhen / Beijing CBD Architectural Parts
# ---------------------------------------------------------------------------

def make_m026_door_grand_lobby_3x1() -> Image.Image:
    """48x16 monumental Chinese CBD financial / 5-star hotel grand revolving portal."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st2, st3, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2),
        rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    g1, g2, g3, g4, g5 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5),
    )
    nv0, nv1 = rc("navy", 0), rc("navy", 1)
    rd1, rd3, rd4 = rc("aka", 1), rc("red", 2), rc("red", 3)
    gd_lo, gd_mid, gd_hi = rc("rooftile", 3), rc("yellow", 4), rc("cream", 5)
    cw3, cw5 = rc("coolwhite", 3), rc("coolwhite", 5)
    warm_lo, warm_hi = rc("orange", 3), rc("yellow", 5)

    # Outer architectural bronze & crimson-accented monumental portal frame
    _fill(im, 2, 1, 46, 16, st1)
    _fill(im, 3, 1, 45, 4, rd3)
    _fill(im, 3, 1, 45, 2, gd_hi)
    _fill(im, 3, 2, 45, 3, gd_mid)
    _fill(im, 3, 3, 45, 4, rd1)
    # Subtle golden Chinese key-pattern studs along lintel
    for lx in range(5, 44, 4):
        _set(im, lx, 2, gd_hi)
        _set(im, lx + 1, 3, gd_lo)

    # Left & right flanking glass side-entry bays
    for bx0, bx1 in ((4, 15), (33, 44)):
        _fill(im, bx0, 4, bx1, 14, nv1)
        _fill(im, bx0 + 1, 4, bx1 - 1, 14, g2)
        _fill(im, bx0 + 2, 5, bx1 - 2, 12, g3)
        _fill(im, bx0 + 3, 6, bx1 - 3, 10, warm_lo)
        _fill(im, bx0 + 4, 7, bx1 - 4, 9, warm_hi)
        for k in range(5):
            _set(im, bx0 + 1 + k, 10 - k, g5)
            _set(im, bx0 + 2 + k, 10 - k, g4)
        mid_x = (bx0 + bx1) // 2
        _fill(im, mid_x, 4, mid_x + 1, 14, st2)
        _fill(im, mid_x - 1, 9, mid_x, 11, gd_hi)
        _fill(im, mid_x + 1, 9, mid_x + 2, 11, gd_hi)

    # Central curved revolving glass vestibule (x=15..33)
    _fill(im, 15, 3, 33, 15, st1)
    _fill(im, 16, 4, 32, 14, nv0)
    _fill(im, 16, 3, 32, 5, gd_mid)
    _fill(im, 18, 3, 30, 4, gd_hi)
    _fill(im, 17, 5, 23, 14, g2)
    _fill(im, 25, 5, 31, 14, g2)
    _fill(im, 20, 6, 28, 13, warm_lo)
    _fill(im, 22, 7, 26, 12, warm_hi)
    _fill(im, 23, 5, 25, 14, gd_mid)
    _fill(im, 24, 5, 25, 14, gd_hi)
    for k in range(6):
        _set(im, 17 + k, 11 - k, g5)
        _set(im, 25 + k, 12 - k, g4)
    _fill(im, 18, 10, 22, 11, gd_hi)
    _fill(im, 26, 10, 30, 11, gd_hi)

    # Flush polished granite lobby threshold step (y=14..15)
    _fill(im, 2, 14, 46, 15, cw5)
    _fill(im, 2, 15, 46, 16, cw3)
    _fill(im, 15, 14, 33, 15, rc("white", 5))
    # Flanking crimson-gold bronze side bollards
    _fill(im, 2, 4, 4, 14, st3)
    _fill(im, 44, 4, 46, 14, st2)
    _fill(im, 2, 4, 3, 14, st5)
    _set(im, 3, 5, rd4)
    _set(im, 44, 5, rd4)
    return im


def make_m026_win_diagrid_2x1() -> Image.Image:
    """32x16 Pudong / Shenzhen skyscraper diagrid blue-teal curtain-wall glass bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st0, st1, st2, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5),
    )
    g1, g2, g3, g4, g5, g6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3),
        rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    bl2, bl3, bl4 = rc("blue", 2), rc("blue", 3), rc("blue", 4)
    tl3 = rc("teal", 3)
    nv1 = rc("navy", 1)
    warm, warm2 = rc("cream", 4), rc("yellow", 4)

    # Outer sleek aluminum structural frame
    _fill(im, 1, 1, 31, 15, st1)
    _fill(im, 1, 1, 31, 2, st0)
    _fill(im, 1, 14, 31, 15, st4)

    # Shimmering cyan-blue sky glass gradient
    _fill(im, 2, 2, 30, 5, bl2)
    _fill(im, 2, 5, 30, 10, g2)
    _fill(im, 2, 10, 30, 14, nv1)

    # Crisp diagonal sky sheen bands across glazing
    for y in range(2, 14):
        for x in range(2, 30):
            d = x + y
            if d in (9, 10, 23, 24):
                _set(im, x, y, g6 if y < 6 else g5)
            elif d in (11, 25):
                _set(im, x, y, g4 if y < 9 else bl4)
            elif d in (12, 26, 33):
                _set(im, x, y, tl3 if y < 8 else bl3)

    # Warm lit executive interior strips in lower zone
    _fill(im, 4, 11, 8, 13, warm)
    _fill(im, 14, 12, 18, 13, warm2)
    _fill(im, 24, 11, 28, 13, warm)

    # Horizontal transom & central vertical mullion
    _fill(im, 2, 7, 30, 8, st1)
    _fill(im, 15, 2, 17, 14, st1)
    _fill(im, 16, 2, 17, 14, st4)

    # Signature Pudong / Shenzhen diamond diagrid structural X-bracing
    for i in range(12):
        y = 2 + i
        # Left diamond diagonal (x=3..14)
        lx1 = 3 + i
        lx2 = 14 - i
        if 2 <= lx1 < 15:
            _set(im, lx1, y, st2)
            if lx1 + 1 < 15:
                _set(im, lx1 + 1, y, st5 if i % 2 == 0 else st4)
        if 2 <= lx2 < 15:
            _set(im, lx2, y, st1)
        # Right diamond diagonal (x=17..28)
        rx1 = 17 + i
        rx2 = 28 - i
        if 17 <= rx1 < 30:
            _set(im, rx1, y, st2)
            if rx1 + 1 < 30:
                _set(im, rx1 + 1, y, st5 if i % 2 == 0 else st4)
        if 17 <= rx2 < 30:
            _set(im, rx2, y, st1)

    return im


def make_m026_sign_cbd_led_3x1() -> Image.Image:
    """48x16 Lujiazui / Shenzhen Bay giant LED media billboard & stock-ticker display."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st3, st5 = rc("steel", 0), rc("steel", 1), rc("steel", 3), rc("steel", 5)
    nv0, nv1, nv2 = rc("navy", 0), rc("navy", 1), rc("navy", 2)
    rd3, rd4, rd5 = rc("red", 3), rc("red", 4), rc("red", 5)
    yl4, yl5 = rc("yellow", 4), rc("yellow", 5)
    cy4, cy5 = rc("teal", 4), rc("glass", 5)
    gr4 = rc("green", 4)
    wh = rc("white", 5)

    # Metallic architectural LED bezel
    _fill(im, 1, 1, 47, 15, st1)
    _fill(im, 2, 1, 46, 2, st5)
    _fill(im, 2, 14, 46, 15, st0)
    # Deep night-blue LED diode grid
    _fill(im, 2, 2, 46, 14, nv0)
    for y in range(2, 14, 2):
        _fill(im, 2, y, 46, y + 1, nv1)

    # Left crimson-gold Chinese CBD emblem badge (x=4..11, y=4..12)
    _fill(im, 4, 4, 11, 12, rd3)
    _fill(im, 5, 5, 10, 11, rd4)
    _fill(im, 6, 6, 9, 10, yl5)
    _set(im, 7, 7, rd5)
    _set(im, 7, 8, wh)

    # Center vibrant gold & crimson headline blocks + cyan/green financial ticker
    blocks = [
        (13, 4, 18, 7, yl5),
        (19, 4, 24, 7, rd5),
        (25, 4, 30, 7, yl4),
        (31, 4, 36, 7, wh),
        # Lower digital stock ticker line
        (13, 9, 17, 12, cy5),
        (18, 9, 22, 12, gr4),
        (23, 9, 28, 12, cy4),
        (29, 9, 33, 12, yl5),
        (34, 9, 36, 12, rd4),
    ]
    for x0, y0, x1, y1, col in blocks:
        _fill(im, x0, y0, x1, y1, col)
        _set(im, x0 + 1, y0 + 1, nv0)

    # Right rising financial market chart bars (x=38..45)
    bars = [(38, 10, cy4), (40, 8, cy5), (42, 6, yl5), (44, 4, rd5)]
    for bx, by_top, col in bars:
        _fill(im, bx, by_top, bx + 2, 13, col)
        _set(im, bx, by_top, wh)
    _fill(im, 38, 12, 46, 13, nv2)

    # Side mounting brackets
    _fill(im, 1, 4, 2, 12, st3)
    _fill(im, 46, 4, 47, 12, st3)
    return im


def make_m026_prop_skygarden_2x1() -> Image.Image:
    """32x16 Shenzhen / Pudong rooftop eco-terrace & bamboo sky-garden planter deck."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c1, c3, c4, c5 = rc("concrete", 1), rc("concrete", 3), rc("concrete", 4), rc("concrete", 5)
    w1, w2, w3, w4 = rc("wood", 1), rc("wood", 2), rc("wood", 3), rc("wood", 4)
    f1, f2, f3, f4, f5 = (
        rc("foliage", 1), rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5),
    )
    lw3, lw4, lw5 = rc("lawn", 3), rc("lawn", 4), rc("lawn", 5)
    g4, g5 = rc("glass", 4), rc("glass", 5)
    soil = rc("soil", 1)
    rd4, yl5 = rc("red", 4), rc("yellow", 5)

    # Grounded contact shadow along bottom
    _fill(im, 1, 14, 31, 15, c1)

    # Left modern limestone planter box (x=1..22, y=7..14)
    _fill(im, 1, 7, 22, 14, c3)
    _fill(im, 1, 7, 22, 8, c5)
    _fill(im, 1, 8, 22, 9, c4)
    _fill(im, 2, 8, 21, 11, soil)
    _fill(im, 1, 13, 22, 14, c1)

    # Right warm bamboo-timber lounge deck + glass parapet rail (x=22..31, y=7..14)
    _fill(im, 22, 7, 31, 14, w3)
    for x in range(22, 31, 2):
        _fill(im, x, 7, x + 1, 14, w2)
    _fill(im, 22, 7, 31, 8, w4)
    _fill(im, 22, 13, 31, 14, w1)
    # Sleek glass windbreak rail at back of deck
    _fill(im, 23, 5, 30, 8, g4)
    _fill(im, 23, 5, 30, 6, g5)
    _fill(im, 24, 9, 29, 11, w4)
    _fill(im, 24, 11, 29, 12, w1)

    # Lush sculpted bamboo & ornamental Chinese courtyard hedge
    _fill(im, 2, 5, 21, 11, f2)
    _fill(im, 3, 4, 20, 10, f3)
    # Left tall bamboo-canopy tuft
    _fill(im, 4, 1, 10, 8, f3)
    _fill(im, 5, 1, 9, 6, f4)
    _fill(im, 5, 2, 8, 4, lw5)
    _set(im, 6, 3, f5)
    _set(im, 8, 6, rd4)
    # Center sculpted mound shrub
    _fill(im, 10, 5, 15, 10, lw3)
    _fill(im, 11, 4, 14, 8, lw4)
    _set(im, 12, 6, yl5)
    # Right bamboo crown
    _fill(im, 14, 2, 21, 8, f2)
    _fill(im, 15, 1, 20, 7, f4)
    _fill(im, 16, 2, 19, 5, f5)
    _set(im, 17, 5, rd4)
    _set(im, 19, 3, lw5)
    # Deep shade rim touching planter
    _fill(im, 3, 10, 20, 11, f1)
    return im


def make_m026_crown_pudong_spire_3x2() -> Image.Image:
    """48x32 iconic Shanghai Pudong stepped pagoda-modern glass & steel skyscraper crown.

    Single 8-connected component, grounded cleanly onto >=2 solid roof rows.
    """
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st0, st1, st2, st3, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2),
        rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    g2, g3, g4, g5, g6 = (
        rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    bl2, bl3 = rc("blue", 2), rc("blue", 3)
    gd_lo, gd_mid, gd_hi = rc("rooftile", 3), rc("yellow", 4), rc("cream", 5)
    rd4, rd5 = rc("red", 4), rc("aka", 4)
    wh = rc("white", 5)

    # Tier 1: Grounded lower stepped mechanical & observation crown (x=4..44, y=21..32)
    _fill(im, 4, 21, 44, 31, st2)
    _fill(im, 4, 21, 44, 22, gd_hi)
    _fill(im, 4, 22, 44, 23, gd_mid)
    _fill(im, 4, 30, 44, 31, st0)
    _fill(im, 5, 31, 43, 32, st1)  # grounded contact base
    _fill(im, 6, 23, 42, 30, bl2)
    _fill(im, 6, 23, 42, 26, g3)
    for x in range(8, 41, 4):
        _fill(im, x, 22, x + 1, 30, st1)
        _fill(im, x + 1, 22, x + 2, 30, st4)
        _set(im, x + 2, 24, g5)

    # Tier 2: Jin Mao inspired stepped setback glass lantern tier (x=10..38, y=13..21)
    _fill(im, 10, 13, 38, 21, st3)
    _fill(im, 9, 13, 39, 14, gd_hi)  # projecting pagoda-modern cornice lip
    _fill(im, 10, 14, 38, 15, gd_lo)
    _fill(im, 11, 15, 37, 21, g2)
    _fill(im, 12, 16, 36, 20, g4)
    for x in range(14, 36, 4):
        _fill(im, x, 14, x + 1, 21, st1)
        _fill(im, x + 1, 14, x + 2, 21, cw4)
    # Corner stepped fins connecting Tier 2 down onto Tier 1
    _fill(im, 8, 17, 10, 21, st4)
    _fill(im, 38, 17, 40, 21, st2)

    # Tier 3: Tapered illuminated apex lantern (x=16..32, y=7..13)
    _fill(im, 16, 7, 32, 13, st3)
    _fill(im, 15, 7, 33, 8, gd_hi)
    _fill(im, 17, 8, 31, 12, bl3)
    _fill(im, 19, 8, 29, 12, g5)
    _fill(im, 21, 9, 27, 11, g6)
    _fill(im, 23, 7, 25, 13, cw5)

    # Central Pudong spire mast (x=23..25, y=1..7) + cross-rings + aviation beacon
    _fill(im, 23, 2, 25, 7, st4)
    _fill(im, 24, 2, 25, 7, cw5)
    _fill(im, 21, 5, 27, 6, gd_mid)
    _fill(im, 22, 3, 26, 4, st2)
    _fill(im, 23, 1, 25, 3, rd4)
    _set(im, 23, 1, rd5)
    _set(im, 24, 1, wh)
    return im


def make_m026_crown_neo_cn_3x2() -> Image.Image:
    """48x32 neo-Chinese imperial-modern roof pavilion crown for Beijing / Shanghai towers.

    Single 8-connected component, grounded cleanly onto >=2 solid roof rows.
    """
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st1, st2, st3, st5 = rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 5)
    rd0, rd2, rd3, rd4 = rc("aka", 0), rc("aka", 2), rc("red", 2), rc("red", 3)
    rt0, rt2, rt3, rt4, rt5 = (
        rc("rooftile", 0), rc("rooftile", 2), rc("rooftile", 3),
        rc("rooftile", 4), rc("rooftile", 5),
    )
    yl4, yl5, cr5 = rc("yellow", 4), rc("yellow", 5), rc("cream", 5)
    g2, g4, g5 = rc("glass", 2), rc("glass", 4), rc("glass", 5)

    # Grounded crimson-and-glass observation pavilion drum base (x=6..42, y=20..32)
    _fill(im, 6, 20, 42, 31, rd3)
    _fill(im, 6, 30, 42, 31, rd0)
    _fill(im, 7, 31, 41, 32, st1)  # grounded contact shadow
    _fill(im, 8, 22, 40, 29, g2)
    _fill(im, 9, 23, 39, 27, g4)
    _fill(im, 10, 23, 38, 25, g5)
    # Crimson modern colonnade mullions
    for x in range(10, 39, 5):
        _fill(im, x, 21, x + 2, 30, rd2)
        _set(im, x, 21, yl4)
    # Warm base cornice trim
    _fill(im, 6, 20, 42, 21, yl4)

    # Sweeping golden-glazed upturned lower Chinese eave roof (x=2..46, y=13..20)
    _fill(im, 4, 15, 44, 20, rt3)
    _fill(im, 6, 13, 42, 16, rt4)
    _fill(im, 4, 19, 44, 20, rd0)
    # Vertical golden roof tile ribs
    for x in range(6, 42, 3):
        _fill(im, x, 14, x + 1, 19, rt2)
        _fill(im, x + 1, 14, x + 2, 19, yl4)
    # Upturned eave wing tips strictly attached to main eave
    _fill(im, 2, 15, 5, 19, rt4)
    _fill(im, 2, 14, 4, 16, yl5)
    _set(im, 2, 14, cr5)
    _fill(im, 43, 15, 46, 19, rt2)
    _fill(im, 44, 14, 46, 16, yl4)
    _set(im, 45, 14, yl5)
    # Front eave ornamental ridge highlight
    _fill(im, 4, 18, 44, 19, yl5)

    # Upper neo-Chinese glass lantern cupola (x=13..35, y=8..13)
    _fill(im, 13, 8, 35, 13, rd3)
    _fill(im, 15, 9, 33, 12, g4)
    _fill(im, 17, 9, 31, 11, yl5)
    for x in range(17, 32, 4):
        _fill(im, x, 8, x + 1, 13, rd2)

    # Upper golden pagoda cap roof (x=11..37, y=4..8) + finial spire (y=1..4)
    _fill(im, 11, 6, 37, 8, rt4)
    _fill(im, 14, 4, 34, 6, yl4)
    _fill(im, 11, 5, 14, 7, yl5)
    _fill(im, 34, 5, 37, 7, yl4)
    _fill(im, 16, 4, 32, 5, cr5)
    # Golden ridge finial spire
    _fill(im, 22, 2, 26, 4, yl4)
    _fill(im, 23, 1, 25, 4, cr5)
    _set(im, 23, 1, st5)
    _set(im, 24, 1, yl5)
    _set(im, 22, 3, rt0)
    _set(im, 25, 3, st2)
    _set(im, 21, 4, st3)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m026_door_grand_lobby_3x1": make_m026_door_grand_lobby_3x1,
        "m026_win_diagrid_2x1": make_m026_win_diagrid_2x1,
        "m026_sign_cbd_led_3x1": make_m026_sign_cbd_led_3x1,
        "m026_prop_skygarden_2x1": make_m026_prop_skygarden_2x1,
        "m026_crown_pudong_spire_3x2": make_m026_crown_pudong_spire_3x2,
        "m026_crown_neo_cn_3x2": make_m026_crown_neo_cn_3x2,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Compact Macro Helpers for Clean 2-Layer Recipes
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2, got {w}x{h}"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "e_edge": f"{prefix}_e",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 3) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 3
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for ry in range(y + 1, y + rows - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + rows - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, gf_rows: int = 1) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    gf_start = max(y0, y1_excl - gf_rows)
    for y in range(y0, y1_excl):
        if y >= gf_start:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return ops


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def win_row_2x1(part: str, xs: list[int], ys: list[int]) -> list[dict[str, Any]]:
    return [p(part, x, y) for y in ys for x in xs]


def win_grid(part: str, xs: list[int], ys: list[int], *, lit_part: str | None = None) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in ys:
        for x in xs:
            use_lit = lit_part is not None and ((x * 3 + y * 5) % 4 == 0)
            out.append(p(lit_part if use_lit else part, x, y))
    return out


# ---------------------------------------------------------------------------
# 20 Distinct Shanghai Pudong / Shenzhen / Beijing CBD Skyscrapers & Malls
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Stepped glass financial tower (11x14)
    buildings.append({
        "id": "m026_stepped_glass_financial_tower",
        "nameKo": "푸둥 계단식 유리 금융타워",
        "nameEn": "Stepped Glass Financial Tower",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["푸둥", "루자쭈이", "금융타워", "마천루", "커튼월", "pudong", "lujiazui", "financial", "skyscraper"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Full 11w main tower body with 2-row shoulder roof at y=5..6
            deck("gl_deck_steel", 0, 5, 11, 2),
            *walls("cn_wall_glass", 0, 7, 12, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 11, gf_rows=2),
            # Stepped 7w upper shaft (x=2..8, y=0..6) with 3-row crown deck
            deck("gl_deck_steel", 2, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 7, 7, gf_rows=0),
            # Diagrid glazing across stepped tiers
            *win_row_2x1("m026_win_diagrid_2x1", [3, 6], [3, 4, 5, 6]),
            p("m026_sign_cbd_led_3x1", 4, 7),
            *win_grid("cn_win_ribbon", [1, 2, 8, 9], [7]),
            *win_row_2x1("m026_win_diagrid_2x1", [1, 4, 7], [8, 9, 10, 11]),
            *win_grid("gl_win_ribbon", [9], [8, 9, 10, 11]),
            # Grand granite banking lobby
            p("m026_door_grand_lobby_3x1", 4, 13),
            p("cn_win_shop_2x1", 1, 13),
            p("cn_win_shop_2x1", 8, 13),
            *win_grid("cn_win_arched", [1, 2, 8, 9], [12]),
            p("cn_sign_gold_red_2x1", 4, 12),
            # Grounded Pudong spire crown & shoulder mechanicals (clear of parapet rims)
            p("m026_crown_pudong_spire_3x2", 4, 0),
            p("cn_prop_hvac", 3, 1),
            p("gl_prop_antenna", 7, 1),
            p("cn_prop_hvac", 1, 5),
            p("cn_prop_hvac", 9, 5),
        ],
    })

    # 2. Shenzhen tech-giant HQ (14x12)
    buildings.append({
        "id": "m026_shenzhen_tech_giant_hq",
        "nameKo": "선전 빅테크 본사 캠퍼스",
        "nameEn": "Shenzhen Tech-Giant HQ",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 14,
        "height": 12,
        "tags": ["선전", "빅테크", "IT", "본사", "난산", "shenzhen", "tech-giant", "hq", "campus"],
        "doorEvents": [{"x": 2, "y": 11, "w": 3, "h": 1}, {"x": 10, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            # Wide 14w innovation podium with 2-row sky-terrace roof at y=5..6
            deck("cn_deck_tile", 0, 5, 14, 2),
            *walls("cn_wall_glass", 0, 7, 12, 14, gf_rows=1),
            # Asymmetric 8w left-wing HQ tower (x=0..7, y=0..6) with 3-row roof
            deck("gl_deck_steel", 0, 0, 8, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 7, 8, gf_rows=0),
            # High-tech diagrid facade & LED innovation screen
            *win_row_2x1("m026_win_diagrid_2x1", [1, 3, 5], [3, 4, 5, 6]),
            p("m026_sign_cbd_led_3x1", 2, 7),
            *win_row_2x1("m026_win_diagrid_2x1", [1, 4, 7, 10], [8, 9]),
            *win_grid("gl_win_ribbon", [6, 7, 8, 9, 10, 11, 12], [7]),
            *win_grid("cn_win_ribbon", [12], [8, 9]),
            p("cn_sign_neon_teal_1x2", 12, 9),
            # Ground-level twin entrances + R&D showcase glazing
            p("m026_door_grand_lobby_3x1", 2, 11),
            p("gl_door_terminal_2x1", 10, 11),
            p("gl_win_shop_2x1", 6, 11),
            p("gl_win_shop_2x1", 8, 11),
            p("cn_awning_teal_2x1", 10, 10),
            p("gl_sign_civic_2x1", 6, 10),
            # Grounded rooftop penthouse, solar & right-terrace sky-garden
            p("gl_prop_penthouse_2x2", 1, 0),
            p("cn_prop_solar_2x1", 4, 1),
            p("gl_prop_antenna", 6, 0),
            p("m026_prop_skygarden_2x1", 9, 5),
            p("gl_prop_skylight_2x1", 11, 5),
        ],
    })

    # 3. Pudong helipad skyscraper (11x14)
    buildings.append({
        "id": "m026_pudong_helipad_skyscraper",
        "nameKo": "푸둥 헬기장 초고층 마천루",
        "nameEn": "Pudong Helipad Skyscraper",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["푸둥", "헬기장", "마천루", "초고층", "상하이", "pudong", "helipad", "skyscraper", "tower"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Spacious 4-row concrete roof deck for full grounded 3x3 helipad
            deck("cn_deck_conc", 0, 0, 11, 4),
            *walls("cn_wall_glass", 0, 4, 8, 11, gf_rows=0),
            # Mid-tower dark steel refuge/mechanical floor band (y=8)
            *walls("gl_wall_industrial", 0, 8, 9, 11, gf_rows=0),
            *walls("cn_wall_glass", 0, 9, 12, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 11, gf_rows=2),
            # Diagrid office curtain walls above and below refuge band
            *win_row_2x1("m026_win_diagrid_2x1", [1, 4, 7], [4, 5, 6, 7, 9, 10, 11]),
            *win_grid("cn_win_ribbon", [9], [4, 5, 6, 7, 9, 10, 11]),
            # Grand lobby
            p("m026_door_grand_lobby_3x1", 4, 13),
            p("cn_win_shop_2x1", 1, 13),
            p("cn_win_shop_2x1", 8, 13),
            p("cn_sign_gold_red_2x1", 4, 12),
            *win_grid("gl_win_arched", [1, 2, 8, 9], [12]),
            # Grounded 3x3 helipad + corner aviation/HVAC gear on y=0..3
            p("gl_prop_helipad_3x3", 4, 0),
            p("cn_prop_hvac", 1, 1),
            p("cn_prop_hvac", 8, 1),
            p("gl_prop_antenna", 1, 0),
            p("gl_prop_antenna", 9, 0),
        ],
    })

    # 4. Atrium mega-shopping mall (15x10)
    buildings.append({
        "id": "m026_atrium_mega_mall",
        "nameKo": "상하이 아트리움 초대형 쇼핑몰",
        "nameEn": "Atrium Mega-Shopping Mall",
        "category": "commercial",
        "style": "cn",
        "interior": "shop",
        "width": 15,
        "height": 10,
        "tags": ["쇼핑몰", "아트리움", "복합몰", "상하이", "선전", "shopping-mall", "atrium", "mega-mall", "retail"],
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 3, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "stamps": [
            deck("cn_deck_tile", 0, 0, 15, 3),
            *walls("gl_wall_sandstone", 0, 3, 10, 15, gf_rows=2),
            # Glazed central mall atrium core (x=5..9)
            *walls("gl_wall_glass_dubai", 5, 3, 10, 5, gf_rows=1),
            # Giant LED retail billboard + gallery windows
            p("m026_sign_cbd_led_3x1", 6, 4),
            *win_row_2x1("m026_win_diagrid_2x1", [5, 7], [5, 6, 7]),
            *win_row_2x1("cn_win_shop_2x1", [1, 3, 10, 12], [4, 6]),
            *win_grid("cn_win_ribbon", [1, 2, 3, 4, 10, 11, 12, 13], [5, 7]),
            # Ground floor flagship portals & luxury storefronts
            p("m026_door_grand_lobby_3x1", 6, 9),
            p("cn_door_shop_2x1", 1, 9),
            p("cn_door_shop_2x1", 12, 9),
            p("cn_win_shop_2x1", 3, 9),
            p("cn_win_shop_2x1", 10, 9),
            p("cn_awning_red_2x1", 1, 8),
            p("cn_awning_teal_2x1", 12, 8),
            p("cn_sign_gold_red_2x1", 6, 8),
            # Grounded rooftop glass domes, skylights & bamboo gardens
            p("gl_prop_dome_2x2", 3, 0),
            p("gl_prop_dome_2x2", 10, 0),
            p("gl_prop_skylight_2x1", 6, 1),
            p("m026_prop_skygarden_2x1", 1, 1),
            p("m026_prop_skygarden_2x1", 12, 1),
        ],
    })

    # 5. Luxury 5-star business hotel (11x13)
    buildings.append({
        "id": "m026_luxury_business_hotel",
        "nameKo": "5성급 럭셔리 비즈니스 호텔",
        "nameEn": "Luxury 5-Star Business Hotel",
        "category": "hospitality",
        "style": "cn",
        "interior": "hotel",
        "width": 11,
        "height": 13,
        "tags": ["호텔", "5성급", "럭셔리", "비즈니스호텔", "상하이", "hotel", "five-star", "luxury", "hospitality"],
        "doorEvents": [{"x": 4, "y": 12, "w": 3, "h": 1}],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 11, 3),
            *walls("gl_wall_sandstone", 0, 3, 11, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 11, 13, 11, gf_rows=2),
            # Arched top-floor executive suite band & warm lit guestrooms
            *win_grid("cn_win_arched", [1, 3, 5, 7, 9], [3]),
            *win_grid("cn_win_casement", [1, 2, 4, 5, 6, 8, 9], [4, 5, 6, 7, 8, 9], lit_part="cn_win_casement_lit"),
            *win_grid("cn_win_arched", [1, 2, 8, 9], [10]),
            # Grand hotel drop-off lobby with crimson lanterns & gold plaque
            p("m026_door_grand_lobby_3x1", 4, 12),
            p("cn_win_shop_2x1", 1, 12),
            p("cn_win_shop_2x1", 8, 12),
            p("cn_sign_gold_red_2x1", 4, 11),
            p("cn_prop_lanterns_2x1", 1, 11),
            p("cn_prop_lanterns_2x1", 8, 11),
            # Grounded rooftop penthouse lounge & twin bamboo gardens
            p("gl_prop_penthouse_2x2", 4, 0),
            p("m026_prop_skygarden_2x1", 1, 1),
            p("m026_prop_skygarden_2x1", 8, 1),
            p("cn_prop_hvac", 7, 0),
        ],
    })

    # 6. State bank glass headquarters (12x12)
    buildings.append({
        "id": "m026_state_bank_glass_hq",
        "nameKo": "국영은행 유리 본점",
        "nameEn": "State Bank Glass Headquarters",
        "category": "commercial",
        "style": "cn",
        "interior": "bank",
        "width": 12,
        "height": 12,
        "tags": ["국영은행", "은행", "금융가", "베이징", "본점", "state-bank", "bank", "finance", "hq"],
        "doorEvents": [{"x": 5, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            deck("cn_deck_conc", 0, 0, 12, 3),
            *walls("gl_wall_civic_white", 0, 3, 12, 12, gf_rows=2),
            # Monumental glazed banking atrium core (x=4..7, y=3..9)
            *walls("gl_wall_glass_dubai", 4, 3, 10, 4, gf_rows=0),
            *win_row_2x1("m026_win_diagrid_2x1", [5], [4, 5, 6, 7, 8]),
            # Flanking formal granite windows & arched banking mezzanine
            *win_grid("gl_win_ribbon", [1, 2, 9, 10], [3, 4, 5, 6, 7, 8]),
            *win_grid("gl_win_arched", [1, 2, 3, 8, 9, 10], [9]),
            # Grand bank portal with colonnade columns & gold-red plaque
            p("cn_sign_gold_red_2x1", 5, 10),
            p("gl_door_civic_2x1", 5, 11),
            p("cn_prop_arcade_col_1x1", 4, 11),
            p("cn_prop_arcade_col_1x1", 7, 11),
            p("gl_win_shop_2x1", 1, 11),
            p("gl_win_shop_2x1", 9, 11),
            p("cn_awning_red_2x1", 1, 10),
            p("cn_awning_red_2x1", 9, 10),
            # Grounded roof dome, solar & HVAC (clear of north parapet)
            p("gl_prop_dome_2x2", 5, 0),
            p("cn_prop_solar_2x1", 2, 1),
            p("cn_prop_solar_2x1", 8, 1),
            p("cn_prop_hvac", 1, 1),
            p("cn_prop_hvac", 10, 1),
        ],
    })

    # 7. Twin-tower commercial podium (13x14)
    buildings.append({
        "id": "m026_twin_tower_commercial_podium",
        "nameKo": "CBD 트윈타워 상업 포디움",
        "nameEn": "Twin-Tower Commercial Podium",
        "category": "commercial",
        "style": "cn",
        "interior": "office",
        "width": 13,
        "height": 14,
        "tags": ["트윈타워", "상업포디움", "주상복합", "선전", "상하이", "twin-tower", "podium", "commercial", "cbd"],
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 5, "y": 13, "w": 3, "h": 1},
            {"x": 10, "y": 13, "w": 2, "h": 1},
        ],
        "stamps": [
            # Shared 13w commercial podium (y=7..13) with 2-row deck at y=7..8
            deck("cn_deck_tile", 0, 7, 13, 2),
            *walls("cn_wall_xiaoqu", 0, 9, 14, 13, gf_rows=2),
            # Left glass tower (x=0..4, y=0..8) with 2-row deck
            deck("gl_deck_steel", 0, 0, 5, 2),
            *walls("cn_wall_glass", 0, 2, 9, 5, gf_rows=0),
            # Right glass tower (x=8..12, y=0..8) with 2-row deck
            deck("gl_deck_steel", 8, 0, 5, 2),
            *walls("cn_wall_glass", 8, 2, 9, 5, gf_rows=0),
            # Twin tower windows
            *win_row_2x1("m026_win_diagrid_2x1", [1, 9], [2, 3, 4, 5, 6, 7]),
            *win_grid("cn_win_ribbon", [3, 11], [2, 3, 4, 5, 6, 7]),
            # Podium facade LED & retail gallery windows
            p("m026_sign_cbd_led_3x1", 5, 9),
            *win_row_2x1("m026_win_diagrid_2x1", [1, 10], [10, 11]),
            *win_row_2x1("m026_win_diagrid_2x1", [5], [10, 11]),
            *win_grid("cn_win_ribbon", [3, 4, 8, 9], [10, 11]),
            # Symmetrical triple street-level entrances
            p("m026_door_grand_lobby_3x1", 5, 13),
            p("cn_door_shop_2x1", 1, 13),
            p("cn_door_shop_2x1", 10, 13),
            p("cn_win_shop_2x1", 3, 13),
            p("cn_win_shop_2x1", 8, 13),
            p("cn_awning_red_2x1", 1, 12),
            p("cn_awning_teal_2x1", 10, 12),
            # Grounded twin roof units & center sky-plaza garden
            p("cn_prop_hvac", 1, 0),
            p("gl_prop_antenna", 3, 0),
            p("cn_prop_hvac", 10, 0),
            p("gl_prop_antenna", 9, 0),
            p("m026_prop_skygarden_2x1", 5, 7),
        ],
    })

    # 8. Media & telecom spire tower (11x14)
    buildings.append({
        "id": "m026_media_telecom_spire_tower",
        "nameKo": "미디어·통신 첨탑 타워",
        "nameEn": "Media & Telecom Spire Tower",
        "category": "civic",
        "style": "cn",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["방송국", "미디어", "통신타워", "첨탑", "베이징", "media", "telecom", "spire", "broadcast"],
        "doorEvents": [{"x": 4, "y": 13, "w": 2, "h": 1}, {"x": 8, "y": 13, "w": 2, "h": 1}],
        "stamps": [
            # Base 11w broadcast block (y=6..13) with 2-row equipment deck at y=6..7
            deck("gl_deck_steel", 0, 6, 11, 2),
            *walls("gl_wall_industrial", 0, 8, 14, 11, gf_rows=1),
            # Glazed central studio spine (x=2..8)
            *walls("gl_wall_glass_dubai", 2, 8, 13, 7, gf_rows=0),
            # Upper 7w telecom tower shaft (x=2..8, y=0..7) with 3-row crown deck
            deck("gl_deck_steel", 2, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 8, 7, gf_rows=0),
            # Studio windows & giant media ticker
            *win_row_2x1("m026_win_diagrid_2x1", [3, 6], [3, 4, 5, 6]),
            p("m026_sign_cbd_led_3x1", 4, 8),
            *win_row_2x1("m026_win_diagrid_2x1", [3, 6], [9, 10, 11]),
            *win_grid("gl_win_ribbon", [1, 9], [8, 9, 10, 11]),
            # Ground lobby + broadcast OB van bay
            p("gl_door_terminal_2x1", 4, 13),
            p("gl_door_loading_2x1", 8, 13),
            p("gl_win_shop_2x1", 1, 13),
            p("gl_sign_civic_2x1", 4, 12),
            # Centered grounded crown spire & interior satellite dish array
            p("m026_crown_pudong_spire_3x2", 4, 0),
            p("cn_prop_sat_dish", 3, 1),
            p("cn_prop_sat_dish", 7, 1),
            p("cn_prop_sat_dish", 1, 6),
            p("cn_prop_sat_dish", 9, 6),
        ],
    })

    # 9. Innovation hub glass cube (10x10)
    buildings.append({
        "id": "m026_innovation_hub_glass_cube",
        "nameKo": "이노베이션 허브 글래스 큐브",
        "nameEn": "Innovation Hub Glass Cube",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 10,
        "height": 10,
        "tags": ["이노베이션", "스타트업허브", "글래스큐브", "장장", "선전", "innovation", "hub", "glass-cube", "tech"],
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 10, 3),
            # Crisp dark steel cornice fascia at y=3 over pure glass cube
            *walls("gl_wall_industrial", 0, 3, 4, 10, gf_rows=0),
            *walls("gl_wall_glass_dubai", 0, 4, 10, 10, gf_rows=1),
            # Full geometric diagrid cube facade
            *win_row_2x1("m026_win_diagrid_2x1", [1, 4, 7], [4, 5, 6, 7]),
            *win_grid("gl_win_ribbon", [3, 6], [4, 5, 6, 7]),
            p("cn_sign_neon_teal_1x2", 8, 7),
            # Clean modernist lobby
            p("gl_door_terminal_2x1", 4, 9),
            p("gl_win_shop_2x1", 1, 9),
            p("gl_win_shop_2x1", 6, 9),
            p("gl_sign_civic_2x1", 4, 8),
            # Grounded rooftop skylights & solar array
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 7, 1),
            p("cn_prop_solar_2x1", 4, 0),
            p("cn_prop_hvac", 4, 1),
        ],
    })

    # 10. Green sky-garden office tower (11x13)
    buildings.append({
        "id": "m026_green_skygarden_tower",
        "nameKo": "스카이가든 친환경 오피스 타워",
        "nameEn": "Green Sky-Garden Office Tower",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 11,
        "height": 13,
        "tags": ["스카이가든", "친환경", "그린빌딩", "선전", "오피스", "sky-garden", "green", "eco", "biophilic"],
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "stamps": [
            # Lower 11w eco-podium with 2-row planted terrace at y=5..6
            deck("cn_deck_garden", 0, 5, 11, 2),
            *walls("cn_wall_xiaoqu", 0, 7, 13, 11, gf_rows=1),
            # Upper 7w left-aligned sky-garden tower (x=0..6, y=0..6) with 3-row green roof
            deck("cn_deck_garden", 0, 0, 7, 3),
            *walls("cn_wall_glass", 0, 3, 7, 7, gf_rows=0),
            # Daylight glass & planted balconies
            *win_row_2x1("m026_win_diagrid_2x1", [1, 4], [3, 4]),
            *win_grid("cn_win_balc", [1, 3, 5], [5]),
            *win_row_2x1("m026_win_diagrid_2x1", [1, 4, 8], [7, 8, 9]),
            *win_grid("cn_win_balc", [6, 7], [7, 8, 9, 10]),
            *win_grid("cn_win_ribbon", [1, 2, 3, 4, 8, 9], [10]),
            # Ground-floor green lobby
            p("gl_door_terminal_2x1", 4, 12),
            p("cn_awning_teal_2x1", 4, 11),
            p("cn_win_shop_2x1", 1, 12),
            p("cn_win_shop_2x1", 8, 12),
            p("gl_sign_civic_2x1", 1, 11),
            # Grounded lush bamboo sky-gardens & solar on both roof levels
            p("m026_prop_skygarden_2x1", 1, 1),
            p("cn_prop_solar_2x1", 4, 1),
            p("cn_prop_hvac", 4, 0),
            p("m026_prop_skygarden_2x1", 8, 5),
        ],
    })

    # 11. E-commerce logistics HQ (13x11)
    buildings.append({
        "id": "m026_ecommerce_logistics_hq",
        "nameKo": "이커머스·스마트물류 본사",
        "nameEn": "E-Commerce Logistics HQ",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 13,
        "height": 11,
        "tags": ["이커머스", "물류", "테크본사", "항저우", "선전", "ecommerce", "logistics", "hq", "smart-campus"],
        "doorEvents": [{"x": 5, "y": 10, "w": 3, "h": 1}, {"x": 10, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 13, 3),
            *walls("gl_wall_panelka", 0, 3, 11, 13, gf_rows=2),
            # Central glass corporate headquarters core (x=4..8)
            *walls("cn_wall_glass", 4, 3, 11, 5, gf_rows=1),
            # LED logistics ticker + industrial-modern studio glazing
            p("m026_sign_cbd_led_3x1", 5, 4),
            *win_row_2x1("m026_win_diagrid_2x1", [5], [5, 6, 7]),
            *win_row_2x1("gl_win_factory_2x1", [1, 10], [4, 6, 8]),
            *win_grid("cn_win_ribbon", [1, 2, 3, 9, 10, 11], [5, 7]),
            # Ground floor main HQ portal + automated courier dispatch bay
            p("m026_door_grand_lobby_3x1", 5, 10),
            p("gl_door_loading_2x1", 10, 10),
            p("cn_win_shop_2x1", 1, 10),
            p("gl_sign_civic_2x1", 1, 9),
            p("cn_awning_teal_2x1", 5, 9),
            # Grounded rooftop mechanicals & satellite relay
            p("gl_prop_penthouse_2x2", 1, 0),
            p("gl_prop_cooling_tower_2x2", 10, 0),
            p("cn_prop_solar_2x1", 4, 1),
            p("cn_prop_solar_2x1", 7, 1),
            p("cn_prop_sat_dish", 6, 0),
        ],
    })

    # 12. International trade center (12x14)
    buildings.append({
        "id": "m026_international_trade_center",
        "nameKo": "베이징 국제무역센터 타워",
        "nameEn": "International Trade Center",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 12,
        "height": 14,
        "tags": ["국제무역센터", "궈마오", "베이징", "오피스", "무역", "world-trade-center", "guomao", "beijing", "cbd"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}, {"x": 9, "y": 13, "w": 2, "h": 1}],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 12, 3),
            *walls("gl_wall_civic_white", 0, 3, 14, 12, gf_rows=2),
            # Dual vertical blue-glass curtain-wall shafts framed by granite piers
            *walls("gl_wall_glass_dubai", 2, 3, 8, 8, gf_rows=0),
            *walls("gl_wall_glass_dubai", 2, 9, 12, 8, gf_rows=0),
            # Formal international trade tower fenestration
            *win_row_2x1("m026_win_diagrid_2x1", [2, 5, 8], [3, 4, 5, 6, 7, 9, 10, 11]),
            *win_grid("gl_win_ribbon", [1, 10], [3, 4, 5, 6, 7, 9, 10, 11]),
            # Mid-tower granite mechanical belt windows (y=8)
            *win_grid("gl_win_arched", [1, 3, 5, 6, 8, 10], [8]),
            # Grand lobby & diplomatic trade wing entrance
            p("m026_door_grand_lobby_3x1", 4, 13),
            p("gl_door_civic_2x1", 9, 13),
            p("gl_win_shop_2x1", 1, 13),
            p("cn_sign_gold_red_2x1", 4, 12),
            p("gl_sign_civic_2x1", 9, 12),
            # Grounded Pudong-style finial crown & flanking mechanical penthouses
            p("m026_crown_pudong_spire_3x2", 4, 0),
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_penthouse_2x2", 9, 0),
        ],
    })

    # 13. Stock exchange hall (14x10)
    buildings.append({
        "id": "m026_stock_exchange_hall",
        "nameKo": "상하이·선전 증권거래소",
        "nameEn": "Stock Exchange Hall",
        "category": "civic",
        "style": "cn",
        "interior": "bank",
        "width": 14,
        "height": 10,
        "tags": ["증권거래소", "금융", "주식", "상하이", "선전", "stock-exchange", "finance", "hall", "civic"],
        "doorEvents": [{"x": 5, "y": 9, "w": 3, "h": 1}, {"x": 11, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            deck("cn_deck_conc", 0, 0, 14, 3),
            *walls("gl_wall_civic_white", 0, 3, 10, 14, gf_rows=2),
            # Dark structural steel mezzanine frame
            *walls("gl_wall_industrial", 0, 3, 5, 14, gf_rows=0),
            # Twin live market ticker LED displays
            p("m026_sign_cbd_led_3x1", 2, 3),
            p("m026_sign_cbd_led_3x1", 9, 3),
            *win_row_2x1("m026_win_diagrid_2x1", [6], [3, 4]),
            # Grand arched trading floor gallery
            *win_grid("gl_win_arched", [1, 2, 3, 4, 9, 10, 11, 12], [5, 6]),
            *win_row_2x1("m026_win_diagrid_2x1", [6], [5, 6]),
            p("cn_sign_gold_red_2x1", 6, 7),
            # Monumental colonnade & exchange portals
            p("m026_door_grand_lobby_3x1", 5, 9),
            p("gl_door_civic_2x1", 11, 9),
            p("cn_prop_arcade_col_1x1", 4, 9),
            p("cn_prop_arcade_col_1x1", 8, 9),
            p("gl_win_shop_2x1", 1, 9),
            p("gl_win_shop_2x1", 9, 9),
            # Grounded central trading hall dome & flanking skylights
            p("gl_prop_dome_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 3, 1),
            p("gl_prop_skylight_2x1", 9, 1),
            p("cn_prop_hvac", 1, 1),
            p("cn_prop_hvac", 12, 1),
        ],
    })

    # 14. Convention & expo glass pavilion (15x9)
    buildings.append({
        "id": "m026_convention_expo_pavilion",
        "nameKo": "컨벤션·엑스포 글래스 파빌리온",
        "nameEn": "Convention & Expo Glass Pavilion",
        "category": "civic",
        "style": "cn",
        "interior": "hall",
        "width": 15,
        "height": 9,
        "tags": ["컨벤션", "엑스포", "전시장", "파빌리온", "상하이", "convention", "expo", "pavilion", "exhibition"],
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 3, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "stamps": [
            # Sweeping 3-row architectural teal-glass/metal sloped roof
            *sloped_roof("gl_roof_teal", 0, 0, 15, rows=3),
            *walls("gl_wall_glass_dubai", 0, 3, 9, 15, gf_rows=1),
            # Monumental white granite corner piers
            *walls("gl_wall_civic_white", 0, 3, 9, 2, gf_rows=1),
            *walls("gl_wall_civic_white", 13, 3, 9, 2, gf_rows=1),
            # Panoramic exhibition concourse glass & expo LED banner
            p("m026_sign_cbd_led_3x1", 6, 3),
            *win_row_2x1("m026_win_diagrid_2x1", [2, 4, 9, 11], [4, 5, 6]),
            *win_row_2x1("m026_win_diagrid_2x1", [6], [5, 6]),
            # Triple exhibition portals
            p("m026_door_grand_lobby_3x1", 6, 8),
            p("gl_door_terminal_2x1", 2, 8),
            p("gl_door_terminal_2x1", 11, 8),
            p("gl_win_shop_2x1", 4, 8),
            p("gl_win_shop_2x1", 9, 8),
            p("cn_awning_teal_2x1", 2, 7),
            p("cn_awning_teal_2x1", 11, 7),
            p("cn_sign_gold_red_2x1", 6, 7),
        ],
    })

    # 15. Sleek blue-curtain corporate tower (9x13)
    buildings.append({
        "id": "m026_blue_curtain_corporate_tower",
        "nameKo": "블루 커튼월 기업 타워",
        "nameEn": "Sleek Blue-Curtain Corporate Tower",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 9,
        "height": 13,
        "tags": ["커튼월", "블루글래스", "기업타워", "오피스", "루자쭈이", "blue-curtain", "corporate", "office", "tower"],
        "doorEvents": [{"x": 3, "y": 12, "w": 3, "h": 1}],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 9, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 11, 9, gf_rows=0),
            *walls("cn_wall_glass", 0, 11, 13, 9, gf_rows=2),
            # Continuous shimmering blue diagrid curtain bays
            *win_row_2x1("m026_win_diagrid_2x1", [1, 4, 6], [3, 4, 5, 6, 7, 8, 9]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6], [10]),
            p("cn_sign_neon_teal_1x2", 7, 10),
            # Ground-floor executive lobby (symmetrical)
            p("m026_door_grand_lobby_3x1", 3, 12),
            p("gl_win_shop_2x1", 1, 12),
            p("gl_win_shop_2x1", 6, 12),
            p("gl_sign_civic_2x1", 3, 11),
            # Grounded roof penthouse & mechanicals
            p("gl_prop_penthouse_2x2", 3, 0),
            p("cn_prop_hvac", 1, 1),
            p("cn_prop_hvac", 6, 1),
            p("gl_prop_antenna", 7, 0),
        ],
    })

    # 16. Neo-Chinese crown modern tower (11x14)
    buildings.append({
        "id": "m026_neo_chinese_crown_tower",
        "nameKo": "신중식 크라운 모던 타워",
        "nameEn": "Neo-Chinese Crown Modern Tower",
        "category": "landmark",
        "style": "cn",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["신중식", "크라운", "랜드마크", "베이징", "상하이", "neo-chinese", "crown", "landmark", "tower"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Main 11w tower body with 2-row shoulder roof at y=5..6
            deck("cn_deck_tile", 0, 5, 11, 2),
            *walls("cn_wall_glass", 0, 7, 12, 11, gf_rows=0),
            *walls("cn_wall_shikumen", 0, 12, 14, 11, gf_rows=2),
            # Stepped 7w neo-Chinese upper crown block (x=2..8, y=0..6) with 3-row roof deck
            deck("cn_deck_tile", 2, 0, 7, 3),
            *walls("cn_wall_shikumen", 2, 3, 7, 7, gf_rows=0),
            # Traditional lattice top frieze + modern diagrid lower shaft
            *win_grid("cn_win_lattice", [3, 4, 5, 6, 7], [3, 5]),
            *win_row_2x1("m026_win_diagrid_2x1", [3, 6], [4, 6]),
            *win_row_2x1("m026_win_diagrid_2x1", [1, 4, 7], [7, 8, 9, 10]),
            *win_grid("cn_win_ribbon", [9], [7, 8, 9, 10]),
            *win_grid("cn_win_lattice", [1, 2, 4, 5, 6, 8, 9], [11]),
            # Grand heritage-modern lobby with lanterns & crimson-gold sign
            p("m026_door_grand_lobby_3x1", 4, 13),
            p("cn_win_shop_2x1", 1, 13),
            p("cn_win_shop_2x1", 8, 13),
            p("cn_sign_gold_red_2x1", 4, 12),
            p("cn_prop_lanterns_2x1", 1, 12),
            p("cn_prop_lanterns_2x1", 8, 12),
            # Grounded Neo-Chinese golden roof pavilion crown & shoulder lanterns/HVAC
            p("m026_crown_neo_cn_3x2", 4, 0),
            p("cn_prop_hvac", 1, 5),
            p("cn_prop_hvac", 9, 5),
        ],
    })

    # 17. Luxury fashion department store (13x10)
    buildings.append({
        "id": "m026_luxury_fashion_dept_store",
        "nameKo": "난징시루 럭셔리 패션 백화점",
        "nameEn": "Luxury Fashion Department Store",
        "category": "commercial",
        "style": "cn",
        "interior": "shop",
        "width": 13,
        "height": 10,
        "tags": ["백화점", "럭셔리", "패션", "명품", "난징시루", "department-store", "luxury", "fashion", "boutique"],
        "doorEvents": [{"x": 5, "y": 9, "w": 3, "h": 1}, {"x": 10, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 13, 3),
            *walls("gl_wall_sandstone", 0, 3, 8, 13, gf_rows=0),
            *walls("cn_wall_shikumen", 0, 8, 10, 13, gf_rows=2),
            # Central luxury glass fashion display spine (x=4..8)
            *walls("gl_wall_glass_dubai", 4, 3, 8, 5, gf_rows=0),
            p("m026_sign_cbd_led_3x1", 5, 4),
            *win_row_2x1("m026_win_diagrid_2x1", [5], [5, 6, 7]),
            # Flanking boutique arched showcases & vertical luxury neon
            *win_grid("cn_win_arched", [1, 2, 3, 9, 10, 11], [4, 6]),
            *win_grid("cn_win_casement", [1, 2, 3, 9, 10], [5, 7], lit_part="cn_win_casement_lit"),
            p("cn_sign_neon_hk_1x2", 11, 5),
            # Street-level flagship entrances & crimson boutique awnings
            p("m026_door_grand_lobby_3x1", 5, 9),
            p("cn_door_shop_2x1", 10, 9),
            p("cn_win_shop_2x1", 1, 9),
            p("cn_win_shop_2x1", 3, 9),
            p("cn_awning_red_2x1", 1, 8),
            p("cn_awning_red_2x1", 10, 8),
            p("cn_sign_gold_red_2x1", 5, 8),
            # Grounded neo-Chinese luxury pavilion crown & rooftop gardens
            p("m026_crown_neo_cn_3x2", 5, 0),
            p("m026_prop_skygarden_2x1", 1, 1),
            p("m026_prop_skygarden_2x1", 10, 1),
        ],
    })

    # 18. Co-working glass midrise (7x10)
    buildings.append({
        "id": "m026_coworking_glass_midrise",
        "nameKo": "코워킹 글래스 미드라이즈",
        "nameEn": "Co-Working Glass Midrise",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 7,
        "height": 10,
        "tags": ["코워킹", "공유오피스", "미드라이즈", "징안", "스타트업", "coworking", "midrise", "office", "glass"],
        "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1}, {"x": 5, "y": 9, "w": 1, "h": 1}],
        "stamps": [
            deck("cn_deck_garden", 0, 0, 7, 3),
            *walls("cn_wall_glass", 0, 3, 8, 7, gf_rows=0),
            *walls("cn_wall_shikumen", 0, 8, 10, 7, gf_rows=2),
            # Open loft glazing + vertical teal blade sign
            *win_row_2x1("m026_win_diagrid_2x1", [1, 3], [3, 5]),
            *win_row_2x1("gl_win_factory_2x1", [1, 3], [4, 6]),
            p("cn_sign_neon_teal_1x2", 5, 4),
            *win_grid("cn_win_ribbon", [1, 2, 3, 4], [7]),
            # Ground floor coworking entry + side stairwell door + cafe window
            p("gl_door_terminal_2x1", 1, 9),
            p("cn_door_apt_1x1", 5, 9),
            p("cn_win_casement_lit", 3, 9),
            p("cn_win_casement_lit", 4, 9),
            p("cn_awning_teal_2x1", 1, 8),
            p("gl_sign_civic_2x1", 3, 8),
            # Grounded compact rooftop bamboo deck & mechanicals (inside y=0..2)
            p("m026_prop_skygarden_2x1", 1, 1),
            p("cn_prop_hvac", 4, 1),
            p("gl_prop_antenna", 5, 1),
        ],
    })

    # 19. AI research lab tower (10x12)
    buildings.append({
        "id": "m026_ai_research_lab_tower",
        "nameKo": "중관춘·선전 AI 연구소 타워",
        "nameEn": "AI Research Lab Tower",
        "category": "office",
        "style": "cn",
        "interior": "office",
        "width": 10,
        "height": 12,
        "tags": ["AI", "인공지능", "연구소", "중관춘", "선전", "ai-lab", "research", "science", "tech-tower"],
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            # Lower 10w supercompute podium (y=4..11) with 2-row deck at y=4..5
            deck("gl_deck_steel", 0, 4, 10, 2),
            *walls("gl_wall_industrial", 0, 6, 12, 10, gf_rows=1),
            *walls("gl_wall_glass_dubai", 3, 6, 11, 6, gf_rows=0),
            # Upper 7w right-aligned AI lab tower (x=3..9, y=0..5) with 3-row deck
            deck("gl_deck_steel", 3, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 3, 3, 6, 7, gf_rows=0),
            # Lab curtain-wall bays & live AI telemetry LED screen
            *win_row_2x1("m026_win_diagrid_2x1", [4, 7], [3, 4, 5]),
            p("m026_sign_cbd_led_3x1", 4, 6),
            *win_row_2x1("m026_win_diagrid_2x1", [4, 7], [7, 8, 9]),
            *win_grid("gl_win_ribbon", [1, 2], [6, 7, 8, 9]),
            p("cn_sign_neon_teal_1x2", 1, 9),
            # Ground-floor security lobby & symmetrical robotics showcases
            p("gl_door_terminal_2x1", 4, 11),
            p("gl_win_shop_2x1", 1, 11),
            p("gl_win_shop_2x1", 7, 11),
            p("gl_sign_civic_2x1", 4, 10),
            # Grounded data-center cooling tower, sat dish & shoulder HVAC
            p("gl_prop_cooling_tower_2x2", 4, 0),
            p("cn_prop_sat_dish", 7, 1),
            p("gl_prop_antenna", 8, 1),
            p("cn_prop_hvac", 1, 4),
        ],
    })

    # 20. Flagship CBD super-tower (15x14)
    buildings.append({
        "id": "m026_flagship_cbd_supertower",
        "nameKo": "상하이 CBD 플래그십 슈퍼타워",
        "nameEn": "Flagship CBD Super-Tower",
        "category": "landmark",
        "style": "cn",
        "interior": "office",
        "width": 15,
        "height": 14,
        "tags": ["플래그십", "슈퍼타워", "마천루", "랜드마크", "푸둥", "상하이", "flagship", "supertower", "cbd", "landmark"],
        "doorEvents": [
            {"x": 2, "y": 13, "w": 2, "h": 1},
            {"x": 6, "y": 13, "w": 3, "h": 1},
            {"x": 11, "y": 13, "w": 2, "h": 1},
        ],
        "stamps": [
            # Tier 1 (Base Podium): 15w (x=0..14, y=9..13) with 2-row deck at y=9..10
            deck("gl_deck_steel", 0, 9, 15, 2),
            *walls("gl_wall_civic_white", 0, 11, 14, 15, gf_rows=2),
            # Tier 2 (Mid Shaft): 11w (x=2..12, y=5..11) with 2-row deck at y=5..6
            deck("gl_deck_steel", 2, 5, 11, 2),
            *walls("cn_wall_glass", 2, 7, 11, 11, gf_rows=0),
            # Tier 3 (Upper Super-Tower): 7w (x=4..10, y=0..7) with 3-row crown deck at y=0..2
            deck("gl_deck_steel", 4, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 4, 3, 7, 7, gf_rows=0),
            # Shimmering diagrid glazing across all 3 tiers
            *win_row_2x1("m026_win_diagrid_2x1", [5, 8], [3, 4, 5, 6]),
            *win_row_2x1("m026_win_diagrid_2x1", [3, 6, 9], [7, 8, 9]),
            p("m026_sign_cbd_led_3x1", 6, 10),
            *win_grid("gl_win_ribbon", [3, 4, 10, 11], [10]),
            *win_grid("cn_win_arched", [1, 2, 3, 4, 10, 11, 12, 13], [11]),
            p("cn_sign_gold_red_2x1", 6, 12),
            # Monumental triple-portal lobby
            p("m026_door_grand_lobby_3x1", 6, 13),
            p("gl_door_terminal_2x1", 2, 13),
            p("gl_door_terminal_2x1", 11, 13),
            p("cn_win_shop_2x1", 4, 13),
            p("cn_win_shop_2x1", 9, 13),
            # Grounded flagship Pudong crown spire & setback mechanicals
            p("m026_crown_pudong_spire_3x2", 6, 0),
            p("gl_prop_antenna", 5, 1),
            p("gl_prop_antenna", 9, 1),
            p("cn_prop_hvac", 3, 5),
            p("cn_prop_hvac", 11, 5),
            p("cn_prop_hvac", 1, 9),
            p("cn_prop_hvac", 13, 9),
        ],
    })

    return buildings


def main() -> None:
    created_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Created {len(created_parts)} bespoke parts: {', '.join(created_parts)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
