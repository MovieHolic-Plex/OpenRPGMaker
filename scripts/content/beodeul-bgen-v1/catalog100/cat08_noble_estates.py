#!/usr/bin/env python3
"""Category 08 (`cat08_noble_estates`) — 귀족 저택·별장·대저택 10종.

Authors 8 signature aristocratic 16px modular parts (`c08_*`) strictly in the
locked 91-color `beodeul-city.json` palette (zero `#000000`, binary alpha) and
assembles 10 distinct 2-layer RPG Maker noble estates, villas, and manors.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat08_noble_estates"
PACK_TITLE = "귀족 저택·별장·대저택 10종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# Locked 91-color Beodeul City palette tokens (verified via `pal_color`)
C = {
    # Ivory / Limestone / Ashlar / Dark Iron-Stone
    "st_hi": pal_color("#f7fdff"),
    "st_lt": pal_color("#dee0dd"),
    "st_iv": pal_color("#f4ddcc"),
    "st_cr": pal_color("#e5d4c3"),
    "st_wm": pal_color("#d9d2be"),
    "st_md": pal_color("#c5c7c4"),
    "st_tn": pal_color("#c8b5a8"),
    "st_gy": pal_color("#a8aaa7"),
    "st_sh": pal_color("#929491"),
    "st_dk": pal_color("#797a84"),
    "ir_lt": pal_color("#5a5b62"),
    "ir_md": pal_color("#4b4b52"),
    "ir_dk": pal_color("#37383c"),
    "ir_sh": pal_color("#262729"),
    # Gold / Gilded Bronze / Warm Candlelight / Carved Wood
    "gd_hi": pal_color("#f0df97"),
    "gd_br": pal_color("#fbc10d"),
    "gd_bz": pal_color("#c69250"),
    "gd_wm": pal_color("#c97a33"),
    "gd_dp": pal_color("#ae6930"),
    "wd_lt": pal_color("#885a26"),
    "wd_md": pal_color("#694b05"),
    "wd_dk": pal_color("#573921"),
    "wd_sh": pal_color("#312210"),
    "fl_dk": pal_color("#1e150a"),
    # Terracotta / Brick Chimneys
    "tc_lt": pal_color("#ba7033"),
    "tc_md": pal_color("#9b5d2b"),
    "tc_dk": pal_color("#744c2a"),
    # Topiary & Ivy Greens
    "gr_hi": pal_color("#8bb14e"),
    "gr_lt": pal_color("#84ab52"),
    "gr_md": pal_color("#729c44"),
    "gr_dp": pal_color("#618c3b"),
    "gr_sh": pal_color("#3f723e"),
    "tl_dk": pal_color("#374243"),
    "tl_hi": pal_color("#3fa2ae"),
    # Slate / Sapphire Glass / Water
    "bl_hi": pal_color("#ccc7e6"),
    "bl_lt": pal_color("#cbc6e5"),
    "bl_md": pal_color("#5650b5"),
    "bl_dp": pal_color("#2e2b66"),
    "bl_dk": pal_color("#212d42"),
    "bl_sh": pal_color("#071528"),
    # Aristocratic Crimson / Rose Blossoms
    "rd_hi": pal_color("#e0cbcb"),
    "rd_lt": pal_color("#923b3a"),
    "rd_md": pal_color("#793130"),
    "rd_dk": pal_color("#5f2b45"),
    "rd_sh": pal_color("#341826"),
}


def _put(px: Any, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def _rect(px: Any, w: int, h: int, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for yy in range(max(0, y0), min(h, y1 + 1)):
        for xx in range(max(0, x0), min(w, x1 + 1)):
            px[xx, yy] = col


def _hline(px: Any, w: int, h: int, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    _rect(px, w, h, x0, y, x1, y, col)


def _vline(px: Any, w: int, h: int, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    _rect(px, w, h, x, y0, x, y1, col)


def _assert_overlay_cells_have_transparency(im: Image.Image, name: str) -> None:
    """Ensure every 16x16 cell has >=1 transparent pixel so underlying `lower` tiles stay intact."""
    w, h = im.size
    px = im.load()
    for cy in range(h // 16):
        for cx in range(w // 16):
            has_tr = False
            for dy in range(16):
                for dx in range(16):
                    if px[cx * 16 + dx, cy * 16 + dy][3] == 0:
                        has_tr = True
                        break
                if has_tr:
                    break
            assert has_tr, f"{name}: cell ({cx},{cy}) is 100% opaque and would clobber lower layer!"


# =============================================================================
# PART A — AUTHOR 8 SIGNATURE NOBLE/ESTATE 16px PARTS (`c08_*`)
# =============================================================================


def build_c08_addon_topiary_urn_1x2() -> Image.Image:
    """`1x2` (`16x32`) Manicured two-tier boxwood topiary in a carved limestone Medici urn."""
    w, h = 16, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()

    # 1) Upper sculpted topiary finial ball (center x=7.5, y=4.5, rx=3.2, ry=2.8)
    for y in range(2, 8):
        for x in range(4, 12):
            dx = (x - 7.5) / 3.3
            dy = (y - 4.6) / 2.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                light = -dx * 0.65 - dy * 0.75
                leaf_tex = ((x * 7 + y * 13) % 5) == 0
                if d2 > 0.78 and (dx > 0.2 or dy > 0.3):
                    col = C["tl_dk"] if dy > 0.55 else C["gr_sh"]
                elif light > 0.35:
                    col = C["gr_hi"] if not leaf_tex else C["gr_lt"]
                elif light > -0.10:
                    col = C["gr_md"] if not leaf_tex else C["gr_lt"]
                elif light > -0.48:
                    col = C["gr_dp"]
                else:
                    col = C["gr_sh"]
                _put(px, w, h, x, y, col)

    # 2) Main manicured ovoid boxwood bush (center x=7.5, y=12.2, rx=5.6, ry=5.6)
    for y in range(7, 18):
        for x in range(2, 14):
            dx = (x - 7.5) / 5.6
            dy = (y - 12.2) / 5.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                light = -dx * 0.62 - dy * 0.72
                cluster = ((x * 3 + y * 5) % 4) == 0
                if d2 > 0.80 and (dx > 0.15 or dy > 0.25):
                    col = C["tl_dk"] if dy > 0.5 else C["gr_sh"]
                elif light > 0.42:
                    col = C["gr_hi"] if not cluster else C["gr_lt"]
                elif light > 0.05:
                    col = C["gr_lt"] if cluster else C["gr_md"]
                elif light > -0.32:
                    col = C["gr_dp"] if not cluster else C["gr_md"]
                else:
                    col = C["gr_sh"] if light > -0.68 else C["tl_dk"]
                _put(px, w, h, x, y, col)

    # Subtle aristocratic rose blossoms tucked into the manicured hedge
    for rx, ry, rc in [(5, 10, C["rd_hi"]), (6, 11, C["rd_lt"]), (9, 9, C["gd_hi"]), (10, 13, C["rd_lt"]), (5, 14, C["gd_hi"])]:
        _put(px, w, h, rx, ry, rc)

    # 3) Trimmed central woody trunk & soil mulch (y=17..19)
    _vline(px, w, h, 7, 17, 19, C["wd_lt"])
    _vline(px, w, h, 8, 17, 19, C["wd_sh"])
    _hline(px, w, h, 4, 11, 19, C["wd_dk"])

    # 4) Carved limestone Medici urn with gilded band & square plinth (y=19..31)
    # Molded egg-and-dart rim (y=19..20, x=2..13)
    for x in range(2, 14):
        u = (x - 2) / 11.0
        _put(px, w, h, x, 19, C["st_hi"] if u < 0.45 else (C["st_wm"] if u < 0.78 else C["st_sh"]))
        _put(px, w, h, x, 20, C["gd_hi"] if x in (4, 7, 10) else (C["gd_br"] if u < 0.55 else C["gd_bz"]))

    # Gadrooned chalice body (y=21..24, tapering from x=3..12 to x=5..10)
    row_spans = [(21, 3, 12), (22, 3, 12), (23, 4, 11), (24, 5, 10)]
    for y, x0, x1 in row_spans:
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1.0, float(x1 - x0))
            flute = (x % 2 == 0)
            if u < 0.25:
                col = C["st_hi"] if flute else C["st_cr"]
            elif u < 0.62:
                col = C["st_wm"] if flute else C["st_gy"]
            elif u < 0.85:
                col = C["st_sh"]
            else:
                col = C["st_dk"]
            _put(px, w, h, x, y, col)

    # Narrow stem & collar (y=25..26)
    _hline(px, w, h, 6, 9, 25, C["st_dk"])
    _put(px, w, h, 6, 25, C["st_wm"])
    _hline(px, w, h, 5, 10, 26, C["st_sh"])
    _put(px, w, h, 5, 26, C["st_hi"])
    _put(px, w, h, 6, 26, C["st_cr"])

    # Square carved pedestal plinth (y=27..30, x=3..12) + ground contact shadow (y=31)
    _hline(px, w, h, 3, 12, 27, C["st_hi"])
    _hline(px, w, h, 9, 12, 27, C["st_md"])
    for y in (28, 29):
        for x in range(3, 13):
            if x == 3:
                col = C["st_hi"]
            elif x == 12:
                col = C["ir_dk"]
            elif x in (5, 10):
                col = C["st_sh"]
            elif x < 8:
                col = C["st_cr"] if y == 28 else C["st_wm"]
            else:
                col = C["st_gy"] if y == 28 else C["st_dk"]
            _put(px, w, h, x, y, col)
    _hline(px, w, h, 2, 13, 30, C["ir_dk"])
    _hline(px, w, h, 2, 6, 30, C["ir_lt"])
    _hline(px, w, h, 3, 12, 31, C["ir_sh"])

    _assert_overlay_cells_have_transparency(im, "c08_addon_topiary_urn_1x2")
    return im


def build_c08_addon_garden_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Wrought-iron & climbing-ivy estate garden entrance arch."""
    w, h = 32, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()

    # 1) Twin carved limestone pier bases (x=1..5 & x=26..30, y=22..31)
    for x0, x1 in [(1, 5), (26, 30)]:
        _hline(px, w, h, x0, x1, 22, C["st_hi"])
        _put(px, w, h, x1, 22, C["st_sh"])
        for y in range(23, 30):
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = C["st_hi"]
                elif x == x1:
                    col = C["ir_dk"]
                elif y == 26:
                    col = C["st_sh"]
                elif x - x0 <= 2:
                    col = C["st_cr"] if y < 26 else C["st_wm"]
                else:
                    col = C["st_gy"] if y < 26 else C["st_dk"]
                _put(px, w, h, x, y, col)
        _hline(px, w, h, x0, x1, 30, C["ir_dk"])
        _hline(px, w, h, x0, x1, 31, C["ir_sh"])

    # 2) Wrought-iron double side trellis columns (y=9..21)
    for x_out, x_in in [(2, 4), (27, 29)]:
        _vline(px, w, h, x_out, 9, 21, C["ir_dk"])
        _vline(px, w, h, x_in, 10, 21, C["ir_sh"])
        for ry in range(11, 21, 3):
            _hline(px, w, h, min(x_out, x_in), max(x_out, x_in), ry, C["ir_lt"])
        # Gilded side finials
        _put(px, w, h, x_out, 7, C["gd_hi"])
        _put(px, w, h, x_out, 8, C["gd_br"])

    # 3) Wrought-iron 3/4 elliptical double-ribbed arch (x=2..29, y=2..13)
    cx = 15.5
    for x in range(2, 30):
        nx = (x - cx) / 13.8
        if abs(nx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_outer = int(round(11.5 - 8.2 * arc))
        y_inner = int(round(14.2 - 7.8 * arc))
        _put(px, w, h, x, y_outer, C["ir_lt"] if x < 16 else C["ir_dk"])
        _put(px, w, h, x, y_outer + 1, C["ir_sh"])
        _put(px, w, h, x, y_inner, C["ir_dk"])
        if x % 3 == 0 and y_inner > y_outer + 1:
            for yy in range(y_outer + 1, y_inner):
                _put(px, w, h, x, yy, C["ir_md"] if yy % 2 == 0 else C["ir_sh"])

    # 4) Central gilded fleur-de-lis & scrollwork keystone crest (x=13..18, y=0..6)
    _vline(px, w, h, 15, 0, 5, C["gd_hi"])
    _vline(px, w, h, 16, 1, 5, C["gd_br"])
    _hline(px, w, h, 14, 17, 2, C["gd_hi"])
    _hline(px, w, h, 13, 18, 4, C["gd_bz"])
    _put(px, w, h, 13, 3, C["gd_br"])
    _put(px, w, h, 18, 3, C["gd_bz"])

    # 5) Lush climbing estate ivy & crimson/gold garden roses (hugging outer arch & upper vault)
    ivy_blobs = [
        (3, 19, 2.2), (3, 15, 2.4), (4, 11, 2.5), (6, 8, 2.6), (9, 6, 2.4),
        (28, 18, 2.1), (27, 13, 2.3), (25, 9, 2.5), (22, 6, 2.3),
    ]
    for bx, by, rad in ivy_blobs:
        for y in range(max(1, int(by - rad - 1)), min(h - 2, int(by + rad + 2))):
            for x in range(max(1, int(bx - rad - 1)), min(w - 1, int(bx + rad + 2))):
                # Keep central 16px archway (x=8..23, y=10..31) clear!
                if 8 <= x <= 23 and y >= 10:
                    continue
                d = math.hypot(x - bx, y - by)
                if d <= rad:
                    if x < bx and y <= by:
                        col = C["gr_hi"] if (x + y) % 2 == 0 else C["gr_lt"]
                    elif y <= by + 0.5:
                        col = C["gr_md"]
                    else:
                        col = C["gr_dp"] if d < rad - 0.6 else C["gr_sh"]
                    _put(px, w, h, x, y, col)

    # Rose blossoms & buds along the ivy garland
    roses = [
        (3, 17, C["rd_lt"]), (4, 16, C["rd_hi"]), (5, 10, C["rd_lt"]), (8, 6, C["gd_hi"]),
        (24, 8, C["rd_lt"]), (25, 8, C["rd_hi"]), (28, 16, C["rd_lt"]), (22, 6, C["gd_hi"]),
    ]
    for rx, ry, rc in roses:
        _put(px, w, h, rx, ry, rc)

    _assert_overlay_cells_have_transparency(im, "c08_addon_garden_arch_2x2")
    return im


def build_c08_addon_marble_balustrade_2x1() -> Image.Image:
    """`2x1` (`32x16`) Decorative carved marble terrace balustrade rail with central floral planter."""
    w, h = 32, 16
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()

    # Keep y=0..2 mostly transparent so underlying terrace/courtyard floor stays visible!
    # 1) Molded continuous bottom plinth & ground contact shadow (x=0..31, y=13..15)
    _hline(px, w, h, 0, 31, 13, C["st_hi"])
    _hline(px, w, h, 0, 31, 14, C["st_sh"])
    _hline(px, w, h, 0, 31, 15, C["ir_sh"])

    # 2) Top molded marble handrail across left & right spans (y=5..6)
    for x0, x1 in [(0, 10), (21, 31)]:
        _hline(px, w, h, x0, x1, 5, C["st_hi"])
        _hline(px, w, h, x0, x1, 6, C["st_md"])

    # 3) Outer square marble newel piers (x=0..3 & x=28..31, y=3..14) with sphere finials
    for px0 in (0, 28):
        _hline(px, w, h, px0 + 1, px0 + 2, 3, C["st_hi"])
        _hline(px, w, h, px0, px0 + 3, 4, C["st_cr"])
        _put(px, w, h, px0 + 3, 4, C["st_sh"])
        for y in range(5, 14):
            _put(px, w, h, px0, y, C["st_hi"])
            _put(px, w, h, px0 + 1, y, C["st_cr"] if y < 11 else C["st_wm"])
            _put(px, w, h, px0 + 2, y, C["st_gy"])
            _put(px, w, h, px0 + 3, y, C["st_dk"])

    # 4) Classical turned vase balusters (leaving transparent gaps at x=4, 7, 10, 21, 24, 27!)
    for bx in (5, 8, 22, 25):
        for y in range(7, 13):
            # Vase belly wider at y=9..11
            _put(px, w, h, bx, y, C["st_hi"] if y in (7, 9, 10) else C["st_cr"])
            _put(px, w, h, bx + 1, y, C["st_sh"] if y in (9, 10, 11) else C["st_dk"])

    # 5) Central gilded-trim limestone planter trough + manicured boxwood & blossoms (x=10..21, y=2..14)
    # Lush planter foliage (y=2..6, x=11..20)
    for y in range(2, 7):
        for x in range(11, 21):
            if y == 2 and x in (11, 20):
                continue
            if y <= 3:
                col = C["gr_hi"] if (x + y) % 2 == 0 else C["gr_lt"]
            elif y == 4:
                col = C["gr_md"] if x < 18 else C["gr_dp"]
            else:
                col = C["gr_dp"] if x < 17 else C["gr_sh"]
            _put(px, w, h, x, y, col)
    # Blossoms in planter
    for rx, ry, rc in [(12, 3, C["rd_hi"]), (13, 4, C["rd_lt"]), (16, 3, C["gd_hi"]), (18, 4, C["rd_lt"]), (19, 3, C["gd_br"])]:
        _put(px, w, h, rx, ry, rc)

    # Carved planter box (y=6..13, x=10..21)
    _hline(px, w, h, 10, 21, 6, C["st_hi"])
    _hline(px, w, h, 10, 21, 7, C["gd_br"])
    _hline(px, w, h, 16, 21, 7, C["gd_bz"])
    for y in range(8, 13):
        for x in range(10, 22):
            if x == 10:
                col = C["st_hi"]
            elif x == 21:
                col = C["ir_dk"]
            elif y in (9, 10) and 13 <= x <= 18:
                col = C["gd_hi"] if x in (14, 15) else C["st_wm"]
            else:
                col = C["st_cr"] if x < 16 else C["st_gy"]
            _put(px, w, h, x, y, col)

    _assert_overlay_cells_have_transparency(im, "c08_addon_marble_balustrade_2x1")
    return im


def build_c08_crest_pediment_2x1() -> Image.Image:
    """`2x1` (`32x16`) Gilded noble family coat-of-arms lintel crest & triangular pediment."""
    w, h = 32, 16
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()

    # 1) Triangular classical limestone pediment base (apex at x=15..16, y=1 -> cornice at x=1..30, y=13)
    cx = 15.5
    for y in range(2, 14):
        half_w = 1.5 + (y - 2) * (13.0 / 11.0)
        x0 = max(1, int(round(cx - half_w)))
        x1 = min(30, int(round(cx + half_w)))
        for x in range(x0, x1 + 1):
            d_edge = min(x - x0, x1 - x)
            if y == 13:
                col = C["st_sh"] if x > 16 else C["st_gy"]
            elif y == 12:
                col = C["st_hi"] if x <= 18 else C["st_md"]
            elif d_edge == 0:
                col = C["st_hi"] if x < 16 else C["st_dk"]
            elif d_edge == 1:
                col = C["st_cr"] if x < 16 else C["st_sh"]
            else:
                # Recessed tympanum field
                col = C["st_wm"] if x < 16 else C["st_gy"]
            _put(px, w, h, x, y, col)

    # 1px crisp architectural cast shadow beneath lintel cornice (y=14, x=2..29)
    _hline(px, w, h, 2, 29, 14, C["ir_dk"])

    # 2) Gilded laurel branches / scrollwork flanking the shield (x=6..11 & x=20..25, y=8..11)
    for sx, col in [(7, C["gd_bz"]), (8, C["gd_br"]), (9, C["gd_hi"]), (10, C["gd_br"]), (11, C["gd_bz"])]:
        _put(px, w, h, sx, 10 - (sx - 7) // 2, col)
        _put(px, w, h, sx, 11, C["gd_bz"])
        rx = 31 - sx
        _put(px, w, h, rx, 10 - (sx - 7) // 2, C["gd_bz"] if col == C["gd_hi"] else C["wd_lt"])
        _put(px, w, h, rx, 11, C["wd_lt"])

    # 3) Noble heraldic escutcheon shield + golden coronet (x=12..19, y=1..12)
    # Coronet spikes (y=1..3)
    for kx in (13, 15, 16, 18):
        _put(px, w, h, kx, 1, C["gd_hi"])
    _hline(px, w, h, 13, 18, 2, C["gd_br"])
    _hline(px, w, h, 12, 19, 3, C["gd_bz"])

    # Quartered crimson & sapphire shield framed in gleaming gold (y=4..12)
    for y in range(4, 13):
        taper = max(0, y - 8)
        sx0 = 12 + taper // 2
        sx1 = 19 - taper // 2
        for x in range(sx0, sx1 + 1):
            if x in (sx0, sx1) or y in (4, 12):
                col = C["gd_hi"] if (x <= 15 and y <= 9) else (C["gd_br"] if x <= 17 else C["gd_bz"])
            elif x in (15, 16) and y == 8:
                col = C["gd_hi"]  # central golden cross boss
            elif (x <= 15 and y < 8) or (x >= 16 and y >= 8):
                col = C["rd_lt"] if x <= 15 else C["rd_md"]
            else:
                col = C["bl_md"] if y < 8 else C["bl_dp"]
            _put(px, w, h, x, y, col)

    _assert_overlay_cells_have_transparency(im, "c08_crest_pediment_2x1")
    return im


def build_c08_win_french_balcony_2w() -> Image.Image:
    """`2x2` (`32x32`) Tall aristocratic French balcony double-doors/window with wrought-iron railing."""
    w, h = 32, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()

    # Keep outer edges x=0..2, x=29..31, y=0, y=31 transparent so it mounts cleanly on any wall!
    # 1) Molded projecting stone cornice hood & carved console brackets (x=3..28, y=1..5)
    _hline(px, w, h, 3, 28, 1, C["st_hi"])
    _hline(px, w, h, 20, 28, 1, C["st_lt"])
    _hline(px, w, h, 3, 28, 2, C["st_cr"])
    _hline(px, w, h, 18, 28, 2, C["st_md"])
    _hline(px, w, h, 4, 27, 3, C["ir_dk"])
    # Console brackets at x=4..5 and x=26..27
    for bx in (4, 26):
        _rect(px, w, h, bx, 4, bx + 1, 6, C["st_hi"] if bx == 4 else C["st_gy"])

    # 2) Carved limestone surround pilasters (x=4..27, y=4..26) + 1px right/bottom wall drop shadow
    _rect(px, w, h, 4, 4, 27, 26, C["st_cr"])
    _vline(px, w, h, 4, 4, 26, C["st_hi"])
    _vline(px, w, h, 5, 4, 26, C["st_cr"])
    _vline(px, w, h, 26, 4, 26, C["st_gy"])
    _vline(px, w, h, 27, 4, 26, C["st_dk"])
    _vline(px, w, h, 28, 3, 28, C["ir_dk"])

    # 3) Arched fanlight transom (x=6..25, y=5..9) + warm chandelier-lit French casement panes (y=10..26)
    _rect(px, w, h, 6, 5, 25, 26, C["wd_sh"])
    # Arched transom window (y=5..8)
    for y in range(5, 9):
        inset = 3 if y == 5 else (1 if y == 6 else 0)
        for x in range(7 + inset, 25 - inset):
            if x in (15, 16) or y == 8:
                col = C["st_wm"] if y == 8 else C["wd_dk"]
            elif 11 <= x <= 20 and y in (6, 7):
                col = C["gd_hi"] if y == 6 else C["gd_br"]
            else:
                col = C["gd_wm"]
            _put(px, w, h, x, y, col)

    # Twin tall French glass door leaves (left x=7..14, center astragal x=15..16, right x=17..24, y=9..25)
    for y in range(9, 26):
        for x in range(7, 25):
            if x in (15, 16):
                col = C["wd_lt"] if x == 15 else C["wd_sh"]
            elif y in (13, 18, 22):
                col = C["wd_dk"]
            else:
                # Warm aristocratic candle/chandelier gradient from bright upper-center to amber bottom
                dist_c = abs(x - 15.5)
                if y <= 12:
                    col = C["gd_hi"] if dist_c < 4.5 else C["gd_br"]
                elif y <= 17:
                    col = C["gd_br"] if dist_c < 4.0 else C["gd_wm"]
                else:
                    col = C["gd_wm"] if dist_c < 4.5 else C["gd_dp"]
            _put(px, w, h, x, y, col)

    # 4) Projecting 3/4 wrought-iron Juliette/French balcony railing (x=3..28, y=19..27)
    # Top iron handrail with gilded brass corner finials & central scroll medallion
    _hline(px, w, h, 3, 28, 19, C["ir_lt"])
    _hline(px, w, h, 3, 28, 20, C["ir_sh"])
    _put(px, w, h, 3, 18, C["gd_hi"])
    _put(px, w, h, 28, 18, C["gd_br"])

    # Vertical wrought-iron balusters across y=21..26
    for bx in (3, 6, 9, 12, 19, 22, 25, 28):
        _vline(px, w, h, bx, 21, 26, C["ir_sh"] if bx > 15 else C["ir_dk"])
    # Central gilded iron scrollwork medallion (x=14..17, y=21..25)
    _rect(px, w, h, 14, 21, 17, 25, C["ir_sh"])
    _rect(px, w, h, 15, 22, 16, 24, C["gd_br"])
    _put(px, w, h, 15, 22, C["gd_hi"])
    _put(px, w, h, 13, 23, C["gd_bz"])
    _put(px, w, h, 18, 23, C["gd_bz"])

    # 5) Molded projecting stone balcony slab & corbels (x=3..28, y=27..30)
    _hline(px, w, h, 3, 28, 27, C["st_hi"])
    _hline(px, w, h, 18, 28, 27, C["st_md"])
    _hline(px, w, h, 3, 28, 28, C["st_sh"])
    _hline(px, w, h, 4, 27, 29, C["ir_dk"])
    # Carved stone corbels under slab ends & center
    for cx0 in (5, 15, 25):
        _rect(px, w, h, cx0, 29, cx0 + 1, 30, C["st_gy"] if cx0 < 20 else C["st_dk"])
        _put(px, w, h, cx0 + 2, 30, C["ir_sh"])

    _assert_overlay_cells_have_transparency(im, "c08_win_french_balcony_2w")
    return im


def build_c08_chimney_noble_pair_2x2() -> Image.Image:
    """`2x2` (`32x32`) Tall 3/4 carved ashlar twin-flue manor chimney with terracotta pots."""
    w, h = 32, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()

    # 1) Twin chamfered terracotta chimney pots in 3/4 top-down view (x=7..13 & x=18..24, y=1..9)
    for px0 in (7, 18):
        # Elliptical top rim + dark flue opening (y=1..4)
        _hline(px, w, h, px0 + 1, px0 + 5, 1, C["gd_wm"])
        _hline(px, w, h, px0, px0 + 6, 2, C["tc_lt"])
        _hline(px, w, h, px0 + 1, px0 + 5, 2, C["fl_dk"])
        _hline(px, w, h, px0 + 1, px0 + 5, 3, C["ir_sh"])
        _put(px, w, h, px0, 3, C["gd_wm"])
        _put(px, w, h, px0 + 6, 3, C["tc_dk"])
        _hline(px, w, h, px0, px0 + 6, 4, C["tc_lt"])
        _hline(px, w, h, px0 + 4, px0 + 6, 4, C["tc_md"])
        # Cylindrical pot shaft (y=5..8)
        for y in range(5, 9):
            for dx in range(7):
                col = (
                    C["gd_wm"] if dx <= 1 else
                    (C["tc_lt"] if dx <= 3 else (C["tc_md"] if dx == 4 else C["tc_dk"]))
                )
                if y == 6:
                    col = C["gd_bz"] if dx <= 3 else C["wd_dk"]
                _put(px, w, h, px0 + dx, y, col)

    # 2) Heavy corbelled limestone crown cap with 3/4 top plane visible (x=4..27, y=9..14)
    _hline(px, w, h, 5, 26, 9, C["st_hi"])
    _hline(px, w, h, 4, 27, 10, C["st_iv"])
    _hline(px, w, h, 18, 27, 10, C["st_lt"])
    _hline(px, w, h, 4, 27, 11, C["st_cr"])
    _hline(px, w, h, 20, 27, 11, C["st_md"])
    _hline(px, w, h, 4, 27, 12, C["st_sh"])
    # Dentil corbel row (y=13) + deep overhang shadow (y=14)
    for x in range(5, 27):
        _put(px, w, h, x, 13, (C["st_wm"] if x < 18 else C["st_dk"]) if x % 2 == 1 else C["ir_dk"])
    _hline(px, w, h, 6, 25, 14, C["ir_dk"])

    # 3) Tall dressed ashlar twin-flue shaft with recessed panels & gilded S-iron (x=6..25, y=15..26)
    for y in range(15, 27):
        for x in range(6, 26):
            # Right 3px represents shaded 3/4 east side face (x=22..25)
            if x == 6:
                col = C["st_hi"]
            elif x >= 22:
                if x == 25:
                    col = C["ir_dk"]
                elif y % 4 == 0:
                    col = C["ir_md"]
                else:
                    col = C["st_dk"] if x < 24 else C["ir_lt"]
            elif x in (13, 14):
                # Central vertical pilaster dividing twin flues
                col = C["st_hi"] if x == 13 else C["st_gy"]
            elif (8 <= x <= 11 or 16 <= x <= 19) and 17 <= y <= 24:
                # Carved recessed ashlar flue panels
                col = C["st_gy"] if (x in (8, 16) or y == 17) else C["st_wm"]
            elif y % 4 == 0:
                col = C["st_sh"]
            else:
                col = C["st_cr"] if x < 14 else C["st_wm"]
            _put(px, w, h, x, y, col)

    # Gilded iron anchor tie on central pilaster (x=13..14, y=19..21)
    _vline(px, w, h, 13, 19, 21, C["gd_hi"])
    _put(px, w, h, 12, 20, C["gd_br"])
    _put(px, w, h, 14, 20, C["gd_bz"])

    # 4) Stepped lead roof-flashing saddle skirt (x=5..26, y=27..31, leaving outer corners transparent)
    _hline(px, w, h, 5, 26, 27, C["ir_lt"])
    _hline(px, w, h, 18, 26, 27, C["ir_md"])
    _hline(px, w, h, 5, 26, 28, C["ir_md"])
    _hline(px, w, h, 6, 25, 29, C["ir_dk"])
    _hline(px, w, h, 6, 25, 30, C["ir_dk"])
    _hline(px, w, h, 7, 24, 31, C["ir_sh"])

    _assert_overlay_cells_have_transparency(im, "c08_chimney_noble_pair_2x2")
    return im


def build_c08_crown_estate_cupola_2x2() -> Image.Image:
    """`2x2` (`32x32`) Octagonal indigo-slate & gilded-bronze estate lantern cupola."""
    w, h = 32, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()

    # 1) Gilded bronze spire finial & orb (x=14..17, y=0..6)
    _vline(px, w, h, 15, 0, 5, C["gd_hi"])
    _vline(px, w, h, 16, 1, 5, C["gd_br"])
    _hline(px, w, h, 14, 17, 2, C["gd_br"])
    _rect(px, w, h, 14, 4, 17, 5, C["gd_br"])
    _put(px, w, h, 14, 4, C["gd_hi"])
    _put(px, w, h, 17, 5, C["gd_bz"])

    # 2) 3/4 Octagonal indigo-slate bell dome with gilded ribs (y=6..17, x=4..27)
    cx = 15.5
    for y in range(6, 18):
        t = (y - 6) / 11.0
        half_w = 2.5 + 9.2 * math.sin(t * math.pi * 0.52)
        if y == 17:
            half_w = 12.0
        x0 = max(3, int(round(cx - half_w)))
        x1 = min(28, int(round(cx + half_w)))
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1.0, float(x1 - x0))
            is_rib = abs(u - 0.30) < 0.06 or abs(u - 0.70) < 0.06 or x in (x0, x1)
            if y == 17:
                col = C["gd_hi"] if u < 0.38 else (C["gd_br"] if u < 0.70 else C["gd_bz"])
            elif is_rib:
                col = C["gd_br"] if u < 0.5 else C["gd_bz"]
            elif u < 0.25:
                col = C["bl_hi"] if y < 12 else C["bl_lt"]
            elif u < 0.55:
                col = C["bl_md"] if (x + y) % 2 == 0 else C["bl_dp"]
            elif u < 0.82:
                col = C["bl_dp"] if y < 13 else C["bl_dk"]
            else:
                col = C["bl_sh"]
            _put(px, w, h, x, y, col)

    # 3) Sunlit octagonal limestone lantern drum + warm-lit arched louver windows (x=5..26, y=18..26)
    for y in range(18, 27):
        sag = 1 if 10 <= y <= 26 else 0
        for x in range(6, 26):
            u = (x - 6) / 19.0
            if y == 18:
                col = C["ir_dk"]
            elif x == 6:
                col = C["st_hi"]
            elif x == 25:
                col = C["ir_dk"]
            elif u < 0.35:
                col = C["st_iv"]
            elif u < 0.72:
                col = C["st_wm"]
            else:
                col = C["st_dk"]
            _put(px, w, h, x, y + (sag * 0), col)

    # Twin arched lit lantern windows (x=9..13 & x=18..22, y=19..24)
    for wx0 in (9, 18):
        for y in range(19, 25):
            for dx in range(5):
                if y == 19 and dx in (0, 4):
                    continue
                if dx in (0, 4):
                    col = C["st_hi"] if dx == 0 else C["st_dk"]
                elif y <= 21:
                    col = C["gd_hi"] if dx in (1, 2) else C["gd_br"]
                else:
                    col = C["gd_wm"] if dx <= 2 else C["gd_dp"]
                _put(px, w, h, wx0 + dx, y, col)

    # 4) Molded cornice & curved 3/4 lead roof saddle (x=4..27, y=26..30)
    _hline(px, w, h, 5, 26, 26, C["st_hi"])
    _hline(px, w, h, 18, 26, 26, C["st_md"])
    _hline(px, w, h, 4, 27, 27, C["ir_lt"])
    _hline(px, w, h, 5, 26, 28, C["ir_dk"])
    _hline(px, w, h, 8, 23, 29, C["ir_sh"])

    _assert_overlay_cells_have_transparency(im, "c08_crown_estate_cupola_2x2")
    return im


def build_c08_addon_fountain_basin_2x2() -> Image.Image:
    """`2x2` (`32x32`) Carved marble Cour d'Honneur courtyard fountain basin."""
    w, h = 32, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()

    cx, cy = 15.5, 21.5
    # 1) Outer 3/4 elliptical molded marble basin & water pool (rx=13.2, ry=7.8)
    for y in range(13, 31):
        for x in range(2, 30):
            dx = (x - cx) / 13.2
            dy = (y - cy) / 7.8
            d = math.hypot(dx, dy)
            if d <= 1.08:
                if d > 0.96:
                    col = C["ir_sh"] if dy > 0.25 else C["st_dk"]
                elif d > 0.80:
                    # Carved ivory marble rim (sunlit top-left, shaded bottom-right)
                    col = C["st_hi"] if (dx + dy) < -0.15 else (C["st_cr"] if (dx + dy) < 0.45 else C["st_sh"])
                else:
                    # Shimmering teal-sapphire fountain water with white concentric ripples
                    rip = abs(d - 0.52) < 0.08 and ((x + y) % 2 == 0)
                    if rip:
                        col = C["st_hi"] if dx < 0.2 else C["bl_lt"]
                    elif dy < -0.15:
                        col = C["tl_hi"] if (x + y) % 3 != 0 else C["bl_md"]
                    else:
                        col = C["bl_md"] if dx < 0.2 else C["bl_dp"]
                _put(px, w, h, x, y, col)

    # 2) Central carved marble pedestal, gilded lion spout & upper tier bowl (x=10..21, y=3..20)
    # Pedestal rising out of water (x=13..18, y=11..20)
    for y in range(11, 21):
        for x in range(13, 19):
            col = C["st_hi"] if x <= 14 else (C["st_cr"] if x <= 16 else C["st_sh"])
            _put(px, w, h, x, y, col)
    # Gilded lion-head boss on front pedestal (x=15..16, y=15..16)
    _rect(px, w, h, 15, 15, 16, 16, C["gd_br"])
    _put(px, w, h, 15, 15, C["gd_hi"])

    # Upper scalloped chalice bowl (x=10..21, y=8..11)
    _hline(px, w, h, 10, 21, 8, C["st_hi"])
    _hline(px, w, h, 11, 20, 9, C["tl_hi"])
    _hline(px, w, h, 10, 21, 10, C["st_cr"])
    _hline(px, w, h, 16, 21, 10, C["st_gy"])
    _hline(px, w, h, 12, 19, 11, C["st_dk"])

    # Top pineapple/acorn finial & sparkling water spray arcs (y=2..14)
    _vline(px, w, h, 15, 3, 7, C["st_hi"])
    _vline(px, w, h, 16, 4, 7, C["st_gy"])
    _hline(px, w, h, 14, 17, 2, C["st_hi"])
    # Cascading water droplets from upper bowl into main basin
    for sx, sy in [(11, 6), (13, 4), (18, 4), (20, 6), (10, 11), (10, 13), (21, 11), (21, 13), (14, 18), (17, 18)]:
        _put(px, w, h, sx, sy, C["st_hi"] if sy % 2 == 0 else C["tl_hi"])

    _assert_overlay_cells_have_transparency(im, "c08_addon_fountain_basin_2x2")
    return im


def author_c08_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        ("c08_addon_topiary_urn_1x2.png", build_c08_addon_topiary_urn_1x2()),
        ("c08_addon_garden_arch_2x2.png", build_c08_addon_garden_arch_2x2()),
        ("c08_addon_marble_balustrade_2x1.png", build_c08_addon_marble_balustrade_2x1()),
        ("c08_crest_pediment_2x1.png", build_c08_crest_pediment_2x1()),
        ("c08_win_french_balcony_2w.png", build_c08_win_french_balcony_2w()),
        ("c08_chimney_noble_pair_2x2.png", build_c08_chimney_noble_pair_2x2()),
        ("c08_crown_estate_cupola_2x2.png", build_c08_crown_estate_cupola_2x2()),
        ("c08_addon_fountain_basin_2x2.png", build_c08_addon_fountain_basin_2x2()),
    ]
    saved: list[Path] = []
    for fname, im in builders:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DISTINCT NOBLE ESTATE & MANOR TYPES (`cat: "town"`)
# =============================================================================


def _span_1w(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [{"macro": "wall_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def _band_1w(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [{"macro": "band_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def _ridge_2w_ends(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [{"macro": "ridge_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def _ge_roof_span(x: int, y: int, w: int, *, left: str = "ge_roof_main_l", right: str = "ge_roof_main_r") -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = [{"part": left, "x": x, "y": y}]
    mids = ("ge_roof_main_mA", "ge_roof_main_mB", "ge_roof_main_mA")
    for idx in range(1, w - 1):
        out.append({"part": mids[(idx - 1) % len(mids)], "x": x + idx, "y": y})
    if w >= 2:
        out.append({"part": right, "x": x + w - 1, "y": y})
    return out


def _base_noble_tags(*extra: str) -> list[str]:
    base = [
        "저택", "대저택", "귀족", "별장", "영주관", "장원",
        "mansion", "manor", "estate", "villa", "noble", "aristocratic",
    ]
    return list(dict.fromkeys([*base, *extra]))


def build_10_noble_estates() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. `c08_lords_grand_estate` — 18w 다중매스 영주 대저택 (18x11 = 198 -> xlarge)
    #    100% unified indigo-slate roofs: west slate annex + twin 4w projecting
    #    slate cross-gable wings + central cupola & 4w Doric portico + right spire turret!
    # -------------------------------------------------------------------------
    st_01: list[dict[str, Any]] = [
        # Rear-right 4w cylindrical stone turret with conical blue-slate spire (x=14..17, y=0..8)
        {"part": "sl_tower_conical_spire", "x": 14, "y": 0},
        {"part": "ge_turret_shaft_4x2", "x": 14, "y": 4},
        {"part": "ge_turret_base_4x3", "x": 14, "y": 6},
        {"part": "ge_win_turret_1x2", "x": 16, "y": 4},
        {"part": "ge_win_turret_1x2", "x": 16, "y": 6},

        # Continuous 15w blue-slate main manor roof across x=0..14, y=2..4 + flush chimneys & cupola
        *_ridge_2w_ends(0, 2, 15, "sl_roof_hip_l", ["tc2_roof_main_mA", "tc2_roof_main_mB"], "tc2_roof_main_r"),
        {"part": "c08_chimney_noble_pair_2x2", "x": 2, "y": 1},
        {"part": "c08_crown_estate_cupola_2x2", "x": 7, "y": 1},
        {"part": "c08_chimney_noble_pair_2x2", "x": 11, "y": 1},

        # Continuous 2F/band/1F dressed ashlar backing across x=0..14, y=5..9
        *_span_1w(0, 5, 15, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_band_1w(0, 7, 15, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_span_1w(0, 8, 15, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),

        # West 2w recessed slate-hipped study bay (x=0..1, y=5..9)
        {"part": "sl_win_balustrade_1w", "x": 0, "y": 5},
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 8},
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 8},

        # East 1w recessed turret-link bay (x=14, y=5..9)
        {"part": "c08_addon_topiary_urn_1x2", "x": 14, "y": 8},

        # Central 4w recessed bay + projecting Doric columned portico & family crest (x=6..9, y=5..10)
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 5},
        {"part": "ge_portico_canopy_l", "x": 6, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 7, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 8, "y": 7},
        {"part": "ge_portico_canopy_r", "x": 9, "y": 7},
        {"part": "c08_crest_pediment_2x1", "x": 7, "y": 7},
        {"part": "ge_portico_recess_1x2", "x": 6, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 7, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 8, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 9, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 9},
        {"part": "cavity_arch_2x2", "x": 7, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 9},

        # Twin forward-projecting (+1 tile south to y=10) 4w blue-slate cross-gable wings (x=2..5 & x=10..13)
        {"macro": "gable_wing", "x": 2, "y": 2, "valley": "sl_gable_valley_4w", "slope": "sl_gable_slope_4w", "slopeRows": 0, "front": "sl_gable_front_4w"},
        *_span_1w(2, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 6},
        *_band_1w(2, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_span_1w(2, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 9},

        {"macro": "gable_wing", "x": 10, "y": 2, "valley": "sl_gable_valley_4w", "slope": "sl_gable_slope_4w", "slopeRows": 0, "front": "sl_gable_front_4w"},
        *_span_1w(10, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c08_win_french_balcony_2w", "x": 11, "y": 6},
        *_band_1w(10, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_span_1w(10, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "sl_win_ashlar_lit_2w", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c08_lords_grand_estate",
        "name": "영주의 다중매스 슬레이트 대저택",
        "enName": "Lord's Multi-Mass Grand Estate",
        "description": "전방 돌출 쌍슬레이트 박공익·중앙 쿠폴라와 도리스 열주 포티코·우측 원통 첨탑이 결합된 18칸 규모 영주 대저택.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _base_noble_tags("영주대저택", "슬레이트", "다중매스", "첨탑", "쿠폴라", "lords-estate", "slate-roof", "turret"),
        "width": 18,
        "height": 11,
        "stamps": st_01,
        "doorEvents": [
            {
                "x": 7, "y": 9, "w": 2, "h": 2,
                "cavityPart": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -------------------------------------------------------------------------
    # 2. `c08_twin_pavilion_manor` — 쌍 파빌리온 석조 저택 (14x11 = 154 -> xlarge)
    # -------------------------------------------------------------------------
    st_02: list[dict[str, Any]] = [
        # Central 8w stately chestnut roof (x=3..10, y=2..4) + twin carved chimneys flush on y=2 ridge
        *_ge_roof_span(3, 2, 8),
        {"part": "c08_chimney_noble_pair_2x2", "x": 3, "y": 1},
        {"part": "c08_chimney_noble_pair_2x2", "x": 9, "y": 1},
        {"part": "ge_dormer_1x2", "x": 6, "y": 3},
        {"part": "ge_dormer_1x2", "x": 7, "y": 3},

        # Central 8w recessed 2F ashlar facade (x=3..10, y=5..6) with 3 symmetric French balconies
        *_span_1w(3, 5, 8, "ge_wall_stone_mA", ["ge_wall_stone_mB", "ge_wall_stone_mA"], "ge_wall_stone_mA"),
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 9, "y": 5},

        # Side recessed 2w bays (x=3..4 & x=9..10) + paved forecourt balustrades at y=10
        {"part": "ge_band_stone_m", "x": 3, "y": 7},
        {"part": "ge_band_stone_m", "x": 4, "y": 7},
        {"part": "ge_band_stone_m", "x": 9, "y": 7},
        {"part": "ge_band_stone_m", "x": 10, "y": 7},
        {"part": "ge_wall_plinth_m", "x": 3, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 4, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 9, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 10, "y": 8},
        {"part": "sl_win_ashlar_day_2w", "x": 3, "y": 8},
        {"part": "sl_win_ashlar_day_2w", "x": 9, "y": 8},
        {"part": "tc2_courtyard_floor_mA", "x": 3, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 4, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 9, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 10, "y": 10},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 3, "y": 10},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 9, "y": 10},

        # Central 4w projecting Doric portico (x=5..8, y=7..10) + gilded coat-of-arms crest
        {"part": "ge_portico_canopy_l", "x": 5, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 7, "y": 7},
        {"part": "ge_portico_canopy_r", "x": 8, "y": 7},
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 7},
        {"part": "ge_portico_recess_1x2", "x": 5, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 6, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 7, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 8, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "cavity_double_2x2", "x": 6, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 9},

        # Symmetrical bookending 3w projecting stone pavilions (x=0..2 West & x=11..13 East, y=2..10)
        {"part": "ge_pavilion_finial_3x1", "x": 0, "y": 2},
        {"part": "ge_pavilion_roof_3x3", "x": 0, "y": 3},
        *_span_1w(0, 6, 3, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "ge_win_pavilion_2f_3x2", "x": 0, "y": 6},
        *_band_1w(0, 8, 3, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_span_1w(0, 9, 3, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "ge_win_pavilion_1f_3x2", "x": 0, "y": 9},

        {"part": "ge_pavilion_finial_3x1", "x": 11, "y": 2},
        {"part": "ge_pavilion_roof_3x3", "x": 11, "y": 3},
        *_span_1w(11, 6, 3, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "ge_win_pavilion_2f_3x2", "x": 11, "y": 6},
        *_band_1w(11, 8, 3, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_span_1w(11, 9, 3, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "ge_win_pavilion_1f_3x2", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c08_twin_pavilion_manor",
        "name": "쌍 파빌리온 애슐러 석조 저택",
        "enName": "Twin-Pavilion Ashlar Manor",
        "description": "좌우 대칭 돌출 파빌리온과 중앙 열주 포티코·대리석 난간 화단이 조화를 이루는 정통 석조 매너하우스.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _base_noble_tags("쌍파빌리온", "석조저택", "매너하우스", "포티코", "대칭", "palladian", "twin-pavilion", "ashlar"),
        "width": 14,
        "height": 11,
        "stamps": st_02,
        "doorEvents": [
            {
                "x": 6, "y": 9, "w": 2, "h": 2,
                "cavityPart": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            }
        ],
    })

    # -------------------------------------------------------------------------
    # 3. `c08_marble_townhouse` — 백대리석 귀족 타운하우스 (8x8 = 64 -> medium)
    # -------------------------------------------------------------------------
    st_03: list[dict[str, Any]] = [
        # Mansard slate roof (8w) crowned with central 4w classical marble pediment
        {"part": "rm_roof_l", "x": 0, "y": 0},
        {"part": "rm_roof_mA", "x": 2, "y": 0},
        {"part": "rm_roof_mA", "x": 3, "y": 0},
        {"part": "rm_roof_mA", "x": 4, "y": 0},
        {"part": "rm_roof_mA", "x": 5, "y": 0},
        {"part": "rm_roof_r", "x": 6, "y": 0},
        {"part": "rm_pediment_4w", "x": 2, "y": 1},

        # 2F dressed ivory marble + fluted Corinthian pilasters + French balcony
        {"part": "rm_wall_marble2f_l", "x": 0, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 1, "y": 3},
        {"part": "rm_wall_marble2f_mB", "x": 2, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 3, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 4, "y": 3},
        {"part": "rm_wall_marble2f_mB", "x": 5, "y": 3},
        {"part": "rm_wall_marble2f_mA", "x": 6, "y": 3},
        {"part": "rm_wall_marble2f_r", "x": 7, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 3},
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 6, "y": 3},

        # Gold-trimmed dentil cornice + noble coat-of-arms lintel crest
        *_band_1w(0, 5, 8, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        {"part": "c08_crest_pediment_2x1", "x": 3, "y": 5},

        # 1F rusticated limestone plinth + marble portico + manicured outer topiary urns
        *_span_1w(0, 6, 8, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 6},
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 6},
        {"part": "c08_addon_topiary_urn_1x2", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c08_marble_townhouse",
        "name": "백대리석 귀족 타운하우스",
        "enName": "Royal Marble Noble Townhouse",
        "description": "고전 삼각 페디먼트와 금장 가문 문장, 정교하게 다듬은 토피어리 화분이 현관을 수놓는 도심형 백대리석 귀족 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _base_noble_tags("백대리석", "타운하우스", "페디먼트", "토피어리", "도심저택", "marble", "townhouse", "topiary"),
        "width": 8,
        "height": 8,
        "stamps": st_03,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavityPart": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -------------------------------------------------------------------------
    # 4. `c08_marble_courtyard_villa` — 백대리석 중정 대별장 (14x11 = 154 -> xlarge)
    # -------------------------------------------------------------------------
    st_04: list[dict[str, Any]] = [
        # Recessed central Corps de Logis (x=3..10 backing for zero wing slits; visible x=4..9)
        *_ridge_2w_ends(3, 1, 8, "rm_roof_l", ["rm_roof_mA"], "rm_roof_r"),
        {"part": "sl_crown_royal_dome", "x": 5, "y": 0},
        {"part": "rm_pediment_4w", "x": 5, "y": 2},
        {"part": "rm_wall_marble2f_mA", "x": 3, "y": 4},
        {"part": "rm_wall_marble2f_mB", "x": 4, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 5, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 6, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 7, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 8, "y": 4},
        {"part": "rm_wall_marble2f_mB", "x": 9, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 10, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 4},
        *_band_1w(3, 6, 8, "rm_band_m", ["rm_band_m"], "rm_band_m"),
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 6},
        {"part": "rm_wall_rustic1f_mA", "x": 3, "y": 7},
        {"part": "rm_wall_rustic1f_mB", "x": 4, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 5, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 6, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 7, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 8, "y": 7},
        {"part": "rm_wall_rustic1f_mB", "x": 9, "y": 7},
        {"part": "rm_wall_rustic1f_mA", "x": 10, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 6, "y": 7},
        {"part": "addon_lantern_lit", "x": 8, "y": 7},

        # Paved Cour d'Honneur central courtyard (x=4..9, y=9..10) + fountain on West parterre
        {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 5, "y": 9},
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 9},
        {"part": "tc2_courtyard_floor_mA", "x": 7, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 8, "y": 9},
        {"part": "tc2_courtyard_floor_mA", "x": 9, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 4, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 5, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 7, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 8, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 9, "y": 10},
        {"part": "c08_addon_fountain_basin_2x2", "x": 4, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 9, "y": 8},

        # Forward-projecting (+2 tiles south to y=10) West 4w Royal Marble Wing (x=0..3, y=3..10)
        {"part": "rm_roof_l", "x": 0, "y": 3},
        {"part": "rm_roof_r", "x": 2, "y": 3},
        *_span_1w(0, 6, 4, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_r"),
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 6},
        *_band_1w(0, 8, 4, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_span_1w(0, 9, 4, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 9},

        # Forward-projecting (+2 tiles south to y=10) East 4w Royal Marble Wing (x=10..13, y=3..10)
        {"part": "rm_roof_l", "x": 10, "y": 3},
        {"part": "rm_roof_r", "x": 12, "y": 3},
        *_span_1w(10, 6, 4, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_r"),
        {"part": "rm_win_pediment_day_2w", "x": 11, "y": 6},
        *_band_1w(10, 8, 4, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_span_1w(10, 9, 4, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "rm_win_juliette_lit_2w", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c08_marble_courtyard_villa",
        "name": "백대리석 중정 대별장",
        "enName": "Palatial Marble Courtyard Villa",
        "description": "왕실 돔과 삼각 페디먼트를 얹은 중앙 본관 양옆으로 망사르드 양익이 돌출해 분수 중정(Cour d'Honneur)을 감싸는 백대리석 대별장.",
        "cat": "town",
        "interior": ["great_hall", "house"],
        "tags": _base_noble_tags("백대리석", "중정별장", "분수대", "돔", "망사르드", "marble", "courtyard-villa", "palace", "dome"),
        "width": 14,
        "height": 11,
        "stamps": st_04,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavityPart": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -------------------------------------------------------------------------
    # 5. `c08_turret_noble_house` — 좌측 원통첨탑 귀족관 (12x10 = 120 -> large)
    # -------------------------------------------------------------------------
    st_05: list[dict[str, Any]] = [
        # Main 9w slate & dressed ashlar hall (x=3..11, y=0..8, grounded at y=8)
        *_ridge_2w_ends(3, 1, 9, "tc2_roof_main_l", ["tc2_roof_main_mA", "tc2_roof_main_mB"], "tc2_roof_main_r"),
        {"part": "c08_chimney_noble_pair_2x2", "x": 9, "y": 0},
        {"part": "ge_dormer_1x2", "x": 6, "y": 2},
        {"part": "ge_dormer_1x2", "x": 7, "y": 2},
        *_span_1w(3, 4, 9, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c08_win_french_balcony_2w", "x": 5, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 8, "y": 4},
        *_band_1w(3, 6, 9, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 6},
        *_span_1w(3, 7, 9, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 11, "y": 7},

        # Continuous 2px AO cast shadow along the curved turret seam (x=3)
        {"part": "ao_seam_right_1x6", "x": 3, "y": 2},
        {"part": "ao_seam_right_1x6", "x": 3, "y": 3},

        # Left forward-projecting (+1 tile south to y=9) round limestone turret + conical slate spire (x=0..3, y=1..9)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 7},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 0, "y": 5},
        {"part": "sl_tower_conical_spire", "x": 0, "y": 1},
    ]
    buildings.append({
        "id": "c08_turret_noble_house",
        "name": "좌측 원통첨탑 슬레이트 귀족관",
        "enName": "Turreted Slate Noble House",
        "description": "좌측 전방에 솟은 원통형 석조 첨탑과 청회색 슬레이트 본관, 프렌치 발코니가 위엄을 자아내는 귀족 서재관.",
        "cat": "town",
        "interior": ["study", "house"],
        "tags": _base_noble_tags("원통첨탑", "귀족관", "슬레이트", "서재", "첨탑저택", "turret", "conical-spire", "slate-manor"),
        "width": 12,
        "height": 10,
        "stamps": st_05,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavityPart": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -------------------------------------------------------------------------
    # 6. `c08_terrace_merchant_manor` — 2층 옥상테라스 상인저택 (13x12 / 2 doors = 78 -> large)
    # -------------------------------------------------------------------------
    st_06: list[dict[str, Any]] = [
        # Main 12w steep blue-slate roof (x=0..11, y=0..2) + roof hatch (tc2_wing_outer_r hugs x=11!)
        *_ridge_2w_ends(0, 0, 12, "tc2_roof_main_l", ["tc2_roof_main_mA", "tc2_roof_main_mB"], "tc2_roof_main_r"),
        {"part": "tc2_roof_hatch_2w", "x": 7, "y": 1},

        # 2F cream plaster & half-timber frieze + wall (x=0..11, y=3..5) + terrace access door at x=10
        *_band_1w(0, 3, 12, "tc2_frieze_plaster_l", ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"], "tc2_frieze_plaster_r"),
        *_span_1w(0, 4, 12, "tc2_wall_plaster2f_l", ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "tc2_wall_plaster2f_r"),
        {"part": "c08_win_french_balcony_2w", "x": 2, "y": 4},
        {"part": "tc2_banner_guild_1x2", "x": 4, "y": 3},
        {"part": "tc2_win_guild_flower_2w", "x": 5, "y": 4},
        {"part": "tc2_win_guild_arch_2w", "x": 7, "y": 4},
        {"part": "addon_lantern_lit", "x": 9, "y": 4},
        {"part": "cavity_single_1x2", "x": 10, "y": 4},

        # Left 7w recessed ground merchant hall entrance & flagstone courtyard (x=0..6, y=6..11)
        {"part": "tc2_portico_roof_l", "x": 0, "y": 6},
        {"part": "tc2_portico_roof_mA", "x": 1, "y": 6},
        {"part": "tc2_portico_roof_mB", "x": 2, "y": 6},
        {"part": "tc2_portico_roof_mA", "x": 3, "y": 6},
        {"part": "tc2_portico_roof_mB", "x": 4, "y": 6},
        {"part": "tc2_portico_roof_mA", "x": 5, "y": 6},
        {"part": "tc2_portico_roof_mB", "x": 6, "y": 6},
        {"part": "c08_chimney_noble_pair_2x2", "x": 0, "y": 5},
        *_band_1w(0, 7, 7, "tc2_frieze_brick_l", ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"], "tc2_frieze_brick_r"),
        {"part": "c08_crest_pediment_2x1", "x": 3, "y": 7},
        *_span_1w(0, 8, 7, "tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_r"),
        {"part": "tc2_courtyard_floor_mA", "x": 0, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 1, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 2, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 3, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 4, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 5, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 6, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 0, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 1, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 2, "y": 11},
        {"part": "tc2_courtyard_floor_mB", "x": 3, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 11},
        {"part": "tc2_courtyard_floor_mB", "x": 5, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 11},
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 9},
        {"part": "tc2_portico_pier_1x2", "x": 1, "y": 9},
        {"part": "addon_lantern_lit", "x": 2, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
        {"part": "tc2_portico_pier_1x2", "x": 6, "y": 9},

        # Right 6w elevated 2F walkable rooftop terrace + forward-projecting 1F brick wing (x=7..12, y=4..11)
        {"part": "tc2_valley_hip_r", "x": 7, "y": 6},
        {"part": "tc2_deck_floor_l", "x": 8, "y": 6},
        {"part": "tc2_deck_floor_m", "x": 9, "y": 6},
        {"part": "tc2_deck_floor_m", "x": 10, "y": 6},
        {"part": "tc2_deck_floor_r", "x": 11, "y": 6},
        {"part": "tc2_terrace_rail_3x2", "x": 8, "y": 6},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 10, "y": 7},
        {"part": "tc2_wing_outer_r", "x": 12, "y": 4},
        {"part": "tc2_wing_eave_dormer", "x": 8, "y": 8},
        {"part": "tc2_wing_eave_m", "x": 9, "y": 8},
        {"part": "tc2_wing_eave_m", "x": 10, "y": 8},
        {"part": "tc2_wing_eave_dormer", "x": 11, "y": 8},
        *_band_1w(7, 9, 6, "tc2_frieze_brick_l", ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"], "tc2_frieze_brick_r"),
        *_span_1w(7, 10, 6, "tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_r"),
        {"part": "bg_win_arch_lit_2w", "x": 8, "y": 10},
        {"part": "tc2_vine_climb_2x2", "x": 10, "y": 10},
        {"part": "c08_addon_topiary_urn_1x2", "x": 12, "y": 10},
    ]
    buildings.append({
        "id": "c08_terrace_merchant_manor",
        "name": "2층 옥상테라스 대상인 저택",
        "enName": "Rooftop-Terrace Merchant Manor",
        "description": "적벽돌·반목조 본채와 우측 2층 전망 옥상 테라스, 석조 열주 중정 현관을 갖춘 부유한 대상인의 저택.",
        "cat": "town",
        "interior": ["house", "great_hall"],
        "tags": _base_noble_tags("상인저택", "옥상테라스", "적벽돌", "반목조", "대상인", "merchant-manor", "rooftop-terrace", "brick-timber"),
        "width": 13,
        "height": 12,
        "stamps": st_06,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavityPart": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
            {
                "x": 10, "y": 4, "w": 1, "h": 2,
                "cavityPart": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # -------------------------------------------------------------------------
    # 7. `c08_lshape_stone_terrace` — L자 석조 옥상테라스 저택 (11x10 = 110 -> large)
    # -------------------------------------------------------------------------
    st_07: list[dict[str, Any]] = [
        # West 3/4 sloped hip skirt + 5x3 walkable cobblestone rooftop deck (x=0..6, y=3..7)
        {"part": "rd_deck_west_hip_1x5", "x": 0, "y": 3},
        {"part": "rd_parapet_north_nw_1x1", "x": 1, "y": 3},
        {"part": "rd_parapet_north_m_1x1", "x": 2, "y": 3},
        {"part": "rd_parapet_north_m_1x1", "x": 3, "y": 3},
        {"part": "rd_parapet_north_m_1x1", "x": 4, "y": 3},
        {"part": "rd_parapet_north_ne_1x1", "x": 5, "y": 3},
        # 5x3 cobblestone deck cells (x=1..5, y=4..6)
        {"part": "rd_cobble_deck_mA", "x": 1, "y": 4},
        {"part": "rd_cobble_deck_mC", "x": 2, "y": 4},
        {"part": "rd_cobble_deck_mB", "x": 3, "y": 4},
        {"part": "rd_cobble_deck_mD", "x": 4, "y": 4},
        {"part": "rd_cobble_deck_mA", "x": 5, "y": 4},
        {"part": "rd_cobble_deck_mD", "x": 1, "y": 5},
        {"part": "rd_cobble_deck_mB", "x": 2, "y": 5},
        {"part": "rd_cobble_deck_mA", "x": 3, "y": 5},
        {"part": "rd_cobble_deck_mC", "x": 4, "y": 5},
        {"part": "rd_cobble_deck_mD", "x": 5, "y": 5},
        {"part": "rd_cobble_deck_mB", "x": 1, "y": 6},
        {"part": "rd_cobble_deck_mA", "x": 2, "y": 6},
        {"part": "rd_cobble_deck_mC", "x": 3, "y": 6},
        {"part": "rd_cobble_deck_mB", "x": 4, "y": 6},
        {"part": "rd_cobble_deck_mA", "x": 5, "y": 6},
        # Upper stone parapet walls + decorative marble balustrade planter
        {"part": "rd_parapet_west_1x1", "x": 1, "y": 4},
        {"part": "rd_parapet_west_1x1", "x": 1, "y": 5},
        {"part": "rd_parapet_east_1x1", "x": 5, "y": 4},
        {"part": "rd_parapet_east_1x1", "x": 5, "y": 5},
        {"part": "rd_parapet_south_sw_1x1", "x": 1, "y": 6},
        {"part": "rd_parapet_south_m_1x1", "x": 2, "y": 6},
        {"part": "rd_parapet_south_m_1x1", "x": 3, "y": 6},
        {"part": "rd_parapet_south_m_1x1", "x": 4, "y": 6},
        {"part": "rd_parapet_south_se_1x1", "x": 5, "y": 6},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 2, "y": 6},
        {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 3},
        # Lower front roof eave skirt + crest over doorway
        {"part": "rd_skirt_eave_mA", "x": 1, "y": 7},
        {"part": "rd_skirt_eave_mB", "x": 2, "y": 7},
        {"part": "rd_skirt_eave_mA", "x": 3, "y": 7},
        {"part": "rd_skirt_eave_mB", "x": 4, "y": 7},
        {"part": "rd_skirt_eave_mA", "x": 5, "y": 7},
        {"part": "rd_skirt_eave_r", "x": 6, "y": 7},
        {"part": "c08_crest_pediment_2x1", "x": 3, "y": 7},

        # Elevated 2F terracotta-gable penthouse on Right Wing (x=6..9, y=0..5) + East Hip (x=10, y=3..6)
        {"part": "c08_chimney_noble_pair_2x2", "x": 7, "y": 0},
        {"part": "rd_gable_cap_4x2", "x": 6, "y": 1},
        {"part": "rd_penthouse_back_l_1x1", "x": 6, "y": 4},
        {"part": "rd_penthouse_back_r_1x1", "x": 9, "y": 4},
        {"part": "tc_gable_front_4w", "x": 6, "y": 3},
        {"part": "rd_penthouse_wall_4x1", "x": 6, "y": 5},
        {"part": "rd_wing_east_hip_1x4", "x": 10, "y": 3},
        {"part": "rd_l_valley_step_1x1", "x": 6, "y": 6},
        {"part": "rd_skirt_eave_mA", "x": 7, "y": 6},
        {"part": "rd_skirt_eave_mB", "x": 8, "y": 6},
        {"part": "rd_skirt_eave_mA", "x": 9, "y": 6},

        # Forward Left-Wing 1F dressed ashlar wall (x=0..6, y=8..9, grounded at y=9)
        *_span_1w(0, 8, 7, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 8},
        {"part": "cavity_arch_2x2", "x": 3, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 6, "y": 8},

        # Recessed Right-Wing 1F dressed ashlar wall (x=7..10, y=7..8 — L-footprint!) + garden balustrade
        *_span_1w(7, 7, 4, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 7},
        {"part": "tc2_courtyard_floor_mA", "x": 7, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 8, "y": 9},
        {"part": "tc2_courtyard_floor_mA", "x": 9, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 10, "y": 9},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 8, "y": 9},
    ]
    buildings.append({
        "id": "c08_lshape_stone_terrace",
        "name": "L자 석조 옥상테라스 저택",
        "enName": "L-Shaped Stone Terrace House",
        "description": "좌측 조약돌 옥상 데크와 대리석 난간 화단, 우측 2층 박공 다락동이 L자 단차로 맞물린 애슐러 석조 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _base_noble_tags("L자저택", "옥상데크", "조약돌테라스", "석조난간", "l-shape", "rooftop-deck", "balustrade"),
        "width": 11,
        "height": 10,
        "stamps": st_07,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavityPart": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -------------------------------------------------------------------------
    # 8. `c08_tiered_hip_pavilion` — 2단 계단식 모임지붕 별궁 (12x10 = 120 -> large)
    # -------------------------------------------------------------------------
    st_08: list[dict[str, Any]] = [
        # Upper-tier 8w stepped hip roof (x=2..9, y=1..3) crowned by octagonal slate/gold cupola
        {"part": "rd_upper_hip_l_2x3", "x": 2, "y": 1},
        {"part": "rd_upper_hip_m_1x3", "x": 4, "y": 1},
        {"part": "rd_upper_hip_m_1x3", "x": 5, "y": 1},
        {"part": "rd_upper_hip_m_1x3", "x": 6, "y": 1},
        {"part": "rd_upper_hip_m_1x3", "x": 7, "y": 1},
        {"part": "rd_upper_hip_r_2x3", "x": 8, "y": 1},
        {"part": "c08_crown_estate_cupola_2x2", "x": 5, "y": 0},

        # Lower-tier West & East hip roof wings (x=0..1 & x=10..11, y=4..7)
        {"part": "rd_lower_hip_west_2x4", "x": 0, "y": 4},
        {"part": "rd_lower_hip_east_2x4", "x": 10, "y": 4},

        # Elevated upper belvedere wall (x=2..9, y=4..5) with French balcony windows & rose oculus
        *_span_1w(2, 4, 8, "rd_clerestory_wall_l", ["rd_clerestory_wall_mA", "rd_clerestory_wall_mB"], "rd_clerestory_wall_r"),
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 4},

        # Lower-tier front terracotta eave skirt (x=2..9, y=6..7) + gilded lintel crest
        {"part": "rd_lower_skirt_mid_mA", "x": 2, "y": 6},
        {"part": "rd_lower_skirt_mid_mB", "x": 3, "y": 6},
        {"part": "rd_lower_skirt_mid_mA", "x": 4, "y": 6},
        {"part": "rd_lower_skirt_mid_mB", "x": 5, "y": 6},
        {"part": "rd_lower_skirt_mid_mA", "x": 6, "y": 6},
        {"part": "rd_lower_skirt_mid_mB", "x": 7, "y": 6},
        {"part": "rd_lower_skirt_mid_mA", "x": 8, "y": 6},
        {"part": "rd_lower_skirt_mid_mB", "x": 9, "y": 6},
        {"part": "c08_crest_pediment_2x1", "x": 5, "y": 7},

        # Main 1F summer palace dressed ashlar wall (x=0..11, y=8..9) + French balconies + marble portal
        *_span_1w(0, 8, 12, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 3, "y": 8},
        {"part": "addon_lantern_lit", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 7, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 8, "y": 8},
        {"part": "c08_win_french_balcony_2w", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c08_tiered_hip_pavilion",
        "name": "2단 계단식 모임지붕 여름 별궁",
        "enName": "Tiered Stepped-Hip Summer Pavilion",
        "description": "팔각 슬레이트 쿠폴라를 이고 2단 계단식 모임지붕과 프렌치 발코니 채광층이 겹쳐진 화려한 귀족 여름 별궁.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": _base_noble_tags("별궁", "여름별장", "2단지붕", "모임지붕", "쿠폴라", "프렌치발코니", "summer-palace", "pavilion", "cupola"),
        "width": 12,
        "height": 10,
        "stamps": st_08,
        "doorEvents": [
            {
                "x": 5, "y": 8, "w": 2, "h": 2,
                "cavityPart": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -------------------------------------------------------------------------
    # 9. `c08_hshape_twin_gable_manor` — H자 쌍박공 귀족 장원 (16x11 = 176 -> xlarge)
    # -------------------------------------------------------------------------
    st_09: list[dict[str, Any]] = [
        # Recessed 6w central connecting hall (x=4..11 backing so zero wing seam slits, visible x=5..10)
        *_ge_roof_span(4, 2, 8, left="ge_roof_main_mA", right="ge_roof_main_mA"),
        {"part": "c08_chimney_noble_pair_2x2", "x": 7, "y": 1},
        {"part": "tg_courtyard_roof_shadow_l_2x3", "x": 5, "y": 2},
        {"part": "tg_wall_plaster2f_shaded_m", "x": 4, "y": 5},
        {"part": "tg_wall_plaster2f_mA", "x": 5, "y": 5},
        {"part": "tg_wall_plaster2f_mB", "x": 6, "y": 5},
        {"part": "tg_wall_plaster2f_mA", "x": 7, "y": 5},
        {"part": "tg_wall_plaster2f_mA", "x": 8, "y": 5},
        {"part": "tg_wall_plaster2f_mB", "x": 9, "y": 5},
        {"part": "tg_wall_plaster2f_mA", "x": 10, "y": 5},
        {"part": "tg_wall_plaster2f_shaded_m", "x": 11, "y": 5},
        {"part": "tc2_banner_crest_alt_1x2", "x": 5, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 5},
        {"part": "tc2_banner_crest_alt_1x2", "x": 10, "y": 5},
        {"part": "tg_band_stone_shaded_m", "x": 4, "y": 7},
        {"part": "tg_band_stone_m", "x": 5, "y": 7},
        {"part": "tg_band_stone_m", "x": 6, "y": 7},
        {"part": "tg_band_stone_m", "x": 7, "y": 7},
        {"part": "tg_band_stone_m", "x": 8, "y": 7},
        {"part": "tg_band_stone_m", "x": 9, "y": 7},
        {"part": "tg_band_stone_m", "x": 10, "y": 7},
        {"part": "tg_band_stone_shaded_m", "x": 11, "y": 7},
        {"part": "c08_crest_pediment_2x1", "x": 7, "y": 7},
        {"part": "tg_wall_stone1f_shaded_m", "x": 4, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 5, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 6, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 7, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 8, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 9, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 10, "y": 8},
        {"part": "tg_wall_stone1f_shaded_m", "x": 11, "y": 8},
        {"part": "tg_courtyard_wall_shadow_l_1x3", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
        {"part": "cavity_arch_2x2", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 9, "y": 8},

        # Paved recessed entrance court (x=5..10, y=10) + wrought-iron garden arch on West court bay
        {"part": "tc2_courtyard_floor_mA", "x": 5, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 6, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 7, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 8, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 9, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 10, "y": 10},
        {"part": "c08_addon_garden_arch_2x2", "x": 5, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 10, "y": 9},

        # West 5w grand N-S ashlar-coped gable wing (x=0..4, y=0..10)
        {"part": "tg_gable5_north_cap_5x2", "x": 0, "y": 0},
        {"part": "tg_gable5_slope_5x1", "x": 0, "y": 2},
        {"part": "tg_gable5_front_ashlar_5x3", "x": 0, "y": 3},
        *_span_1w(0, 6, 5, "tg_wall_plaster2f_l", ["tg_wall_plaster2f_mA"], "tg_wall_plaster2f_r"),
        {"part": "tg_win_mullion_3x2_lit", "x": 1, "y": 6},
        *_band_1w(0, 8, 5, "tg_band_stone_l", ["tg_band_stone_m"], "tg_band_stone_r"),
        *_span_1w(0, 9, 5, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "ge_win_pavilion_1f_3x2", "x": 1, "y": 9},

        # East 5w grand N-S ashlar-coped gable wing (x=11..15, y=0..10)
        {"part": "tg_gable5_north_cap_5x2", "x": 11, "y": 0},
        {"part": "tg_gable5_slope_5x1", "x": 11, "y": 2},
        {"part": "tg_gable5_front_ashlar_5x3", "x": 11, "y": 3},
        *_span_1w(11, 6, 5, "tg_wall_plaster2f_l", ["tg_wall_plaster2f_mA"], "tg_wall_plaster2f_r"),
        {"part": "tg_win_mullion_3x2_lit", "x": 12, "y": 6},
        *_band_1w(11, 8, 5, "tg_band_stone_l", ["tg_band_stone_m"], "tg_band_stone_r"),
        *_span_1w(11, 9, 5, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "ge_win_pavilion_1f_3x2", "x": 12, "y": 9},
    ]
    buildings.append({
        "id": "c08_hshape_twin_gable_manor",
        "name": "H자 쌍박공 귀족 대장원",
        "enName": "H-Plan Twin-Gable Noble Manor",
        "description": "전후방으로 돌출된 5칸 쌍둥이 대형 석재 박공 날개동과 연철 장미아치 중정 현관을 품은 H자 평면 귀족 장원.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _base_noble_tags("H자장원", "쌍박공", "중정", "정원아치", "대장원", "h-plan", "twin-gable", "garden-arch"),
        "width": 16,
        "height": 11,
        "stamps": st_09,
        "doorEvents": [
            {
                "x": 7, "y": 8, "w": 2, "h": 2,
                "cavityPart": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -------------------------------------------------------------------------
    # 10. `c08_ushape_front_gable_villa` — U자 전방돌출 쌍박공 저택 (12x11 = 132 -> large)
    # -------------------------------------------------------------------------
    st_10: list[dict[str, Any]] = [
        # Continuous 12w E-W slate & ashlar main hall (x=0..11, y=0..8, plain mA behind gable valleys!)
        {"part": "sl_roof_hip_l", "x": 0, "y": 1},
        {"part": "sl_roof_hip_mA", "x": 2, "y": 1},
        {"part": "sl_roof_hip_mA", "x": 3, "y": 1},
        {"part": "sl_roof_hip_mA", "x": 4, "y": 1},
        {"part": "sl_roof_hip_mB", "x": 5, "y": 1},
        {"part": "sl_roof_hip_mB", "x": 6, "y": 1},
        {"part": "sl_roof_hip_mA", "x": 7, "y": 1},
        {"part": "sl_roof_hip_mA", "x": 8, "y": 1},
        {"part": "sl_roof_hip_mA", "x": 9, "y": 1},
        {"part": "sl_roof_hip_r", "x": 10, "y": 1},
        {"part": "c08_chimney_noble_pair_2x2", "x": 2, "y": 0},
        {"part": "c08_chimney_noble_pair_2x2", "x": 8, "y": 0},
        *_span_1w(0, 4, 12, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_band_1w(0, 6, 12, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_span_1w(0, 7, 12, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),

        # Recessed U-courtyard 3/4 shadow + French balcony + gilded crest + double oak doors (x=5..6)
        {"part": "tg_u_flank_shadow_l_1x5", "x": 5, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 5, "y": 4},
        {"part": "c08_crest_pediment_2x1", "x": 5, "y": 6},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},

        # Paved courtyard & outer garden flanks with manicured topiary urns
        {"part": "tc2_courtyard_floor_mA", "x": 5, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 6, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 5, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 10},
        {"part": "tc2_courtyard_floor_mA", "x": 0, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 0, "y": 10},
        {"part": "tc2_courtyard_floor_mB", "x": 11, "y": 9},
        {"part": "tc2_courtyard_floor_mA", "x": 11, "y": 10},
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 11, "y": 9},

        # Forward-projecting (+2 tiles south to y=10) West 4w Noble Slate Cross-Gable Wing (x=1..4, y=2..10)
        {"macro": "gable_wing", "x": 1, "y": 2, "valley": "sl_gable_valley_4w", "slope": "sl_gable_slope_4w", "slopeRows": 0, "front": "sl_gable_front_4w"},
        *_span_1w(1, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c08_win_french_balcony_2w", "x": 2, "y": 6},
        *_band_1w(1, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_span_1w(1, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "sl_win_ashlar_lit_2w", "x": 2, "y": 9},

        # Forward-projecting (+2 tiles south to y=10) East 4w Noble Slate Cross-Gable Wing (x=7..10, y=2..10)
        {"macro": "gable_wing", "x": 7, "y": 2, "valley": "sl_gable_valley_4w", "slope": "sl_gable_slope_4w", "slopeRows": 0, "front": "sl_gable_front_4w"},
        *_span_1w(7, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c08_win_french_balcony_2w", "x": 8, "y": 6},
        *_band_1w(7, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_span_1w(7, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 9},
    ]
    buildings.append({
        "id": "c08_ushape_front_gable_villa",
        "name": "U자 전방돌출 쌍박공 귀족 별장",
        "enName": "U-Plan Projecting Twin-Gable Villa",
        "description": "12칸 슬레이트 본관 앞으로 쌍둥이 석조 박공 날개가 돌출해 U자 중정을 이루며 가문 문장과 토피어리 화분이 어우러진 별장.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _base_noble_tags("U자별장", "전방돌출", "쌍박공", "가문문장", "토피어리", "u-plan", "projecting-gables", "noble-villa"),
        "width": 12,
        "height": 11,
        "stamps": st_10,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavityPart": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            }
        ],
    })

    return buildings


def main() -> None:
    saved_parts = author_c08_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    # Ensure marble portico cavity is also checked as a door_cavity in local strict checks
    if "rm_cavity_marble_2x2" in lib.part_roles:
        lib.part_roles["rm_cavity_marble_2x2"] = "door_cavity"

    buildings = build_10_noble_estates()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )

    expected_tiers = {
        "c08_lords_grand_estate": "xlarge",
        "c08_twin_pavilion_manor": "xlarge",
        "c08_marble_townhouse": "medium",
        "c08_marble_courtyard_villa": "xlarge",
        "c08_turret_noble_house": "large",
        "c08_terrace_merchant_manor": "large",
        "c08_lshape_stone_terrace": "large",
        "c08_tiered_hip_pavilion": "large",
        "c08_hshape_twin_gable_manor": "xlarge",
        "c08_ushape_front_gable_villa": "large",
    }
    for b in pack_doc["buildings"]:
        exp = expected_tiers[b["id"]]
        assert b["tier"] == exp, f"{b['id']}: tier={b['tier']} != expected {exp}"

    print(
        json.dumps(
            {
                "status": "ok",
                "packSlug": pack_doc["packSlug"],
                "newPartsCount": len(saved_parts),
                "typesCount": pack_doc["typesCount"],
                "unique2LayerTiles": pack_doc["unique2LayerTiles"],
                "pvErrors": pack_doc["pvErrors"],
                "overlapErrors": pack_doc["overlapErrors"],
                "tiers": {b["id"]: b["tier"] for b in pack_doc["buildings"]},
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
