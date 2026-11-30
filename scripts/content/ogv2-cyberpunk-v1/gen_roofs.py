#!/usr/bin/env python3
"""Track 2: 7 TRUE 3/4 Cyberpunk Rooftop Deck Sheets & Neon Atrium Barrel Vault.

Outputs into tiledata/cyberpunk-ogv2-v1/modular/:
  1. cp-v1-roof-tar-gravel.png (96x48)
  2. cp-v1-roof-solar-grid.png (96x48)
  3. cp-v1-roof-kowloon-tin.png (96x48)
  4. cp-v1-roof-corp-helideck.png (96x48)
  5. cp-v1-roof-copper-cooling.png (96x48)
  6. cp-v1-roof-cyber-mansard.png (96x48)
  7. cp-v1-roof-atrium-vault.png (48x48)
"""
from __future__ import annotations

from dataclasses import dataclass
import sys
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import Canvas, R, RGBA, TRANSPARENT, hash2d, save_png  # noqa: E402

STEMS = (
    "cp-v1-roof-tar-gravel",
    "cp-v1-roof-solar-grid",
    "cp-v1-roof-kowloon-tin",
    "cp-v1-roof-corp-helideck",
    "cp-v1-roof-copper-cooling",
    "cp-v1-roof-cyber-mansard",
    "cp-v1-roof-atrium-vault",
)


@dataclass(frozen=True)
class ParapetTheme:
    stem: str
    kind: str  # tar | solar | tin | helideck | copper | mansard
    seed: int
    # [0]=outline, [1]=inner_shadow, [2]=inner_wall, [3]=mid, [4]=coping_mid, [5]=coping_hi
    parapet: tuple[RGBA, RGBA, RGBA, RGBA, RGBA, RGBA]
    accent_hi: RGBA
    accent_lo: RGBA


def _themes() -> list[ParapetTheme]:
    return [
        ParapetTheme(
            stem="cp-v1-roof-tar-gravel",
            kind="tar",
            seed=101,
            parapet=(
                R("kuro", 0),
                R("pavement", 1),
                R("pavement", 2),
                R("pavement", 3),
                R("concrete", 4),
                R("concrete", 5),
            ),
            accent_hi=R("yellow", 5),
            accent_lo=R("steel", 3),
        ),
        ParapetTheme(
            stem="cp-v1-roof-solar-grid",
            kind="solar",
            seed=202,
            parapet=(
                R("kuro", 0),
                R("kuro", 2),
                R("steel", 2),
                R("steel", 3),
                R("steel", 4),
                R("steel", 5),
            ),
            accent_hi=R("glass", 5),
            accent_lo=R("teal", 3),
        ),
        ParapetTheme(
            stem="cp-v1-roof-kowloon-tin",
            kind="tin",
            seed=303,
            parapet=(
                R("darkwood", 0),
                R("stone", 1),
                R("cha", 2),
                R("stone", 3),
                R("stone", 4),
                R("stone", 5),
            ),
            accent_hi=R("orange", 4),
            accent_lo=R("cha", 3),
        ),
        ParapetTheme(
            stem="cp-v1-roof-corp-helideck",
            kind="helideck",
            seed=404,
            parapet=(
                R("kuro", 0),
                R("kuro", 1),
                R("kawara", 2),
                R("kawara", 3),
                R("kawara", 4),
                R("kawara", 5),
            ),
            accent_hi=R("orange", 5),
            accent_lo=R("teal", 4),
        ),
        ParapetTheme(
            stem="cp-v1-roof-copper-cooling",
            kind="copper",
            seed=505,
            parapet=(
                R("kuro", 0),
                R("kuro", 1),
                R("steel", 2),
                R("steel", 3),
                R("steel", 4),
                R("steel", 5),
            ),
            accent_hi=R("teal", 4),
            accent_lo=R("rooftile", 4),
        ),
        ParapetTheme(
            stem="cp-v1-roof-cyber-mansard",
            kind="mansard",
            seed=606,
            parapet=(
                R("kuro", 0),
                R("kawara", 1),
                R("kawara", 2),
                R("kawara", 3),
                R("kawara", 5),
                R("kawara", 6),
            ),
            accent_hi=R("glass", 5),
            accent_lo=R("teal", 4),
        ),
    ]


def deck_pixel(x: int, y: int, th: ParapetTheme) -> RGBA:
    """16x16-periodic 3/4 recessed rooftop slab texture."""
    tx = x % 16
    ty = y % 16
    gh = hash2d(tx, ty, th.seed)

    if th.kind == "tar":
        # Rolled bitumen tar seams every 8px + speckled mineral gravel + micro roof drain
        if ty in (0, 8):
            return R("asphalt", 1) if tx % 4 != 0 else R("kuro", 1)
        if tx in (7, 8) and ty in (4, 5):
            return R("kuro", 0) if (tx + ty) % 2 == 0 else R("steel", 2)
        v = gh % 9
        if v == 0:
            return R("asphalt", 4)
        if v in (1, 2):
            return R("tarmac", 3)
        if v in (3, 4):
            return R("asphalt", 3)
        if v in (5, 6):
            return R("asphalt", 2)
        return R("kuro", 2)

    if th.kind == "solar":
        # Grated steel catwalk aisles at tx in (0, 7, 8, 15) or ty in (0, 7, 8, 15);
        # Angled 3/4 dark-blue photovoltaic collector panels inside 6x6 quadrants!
        in_px = tx in (1, 2, 3, 4, 5, 6) or tx in (9, 10, 11, 12, 13, 14)
        in_py = ty in (1, 2, 3, 4, 5, 6) or ty in (9, 10, 11, 12, 13, 14)
        if not (in_px and in_py):
            if (tx in (0, 8) and ty % 2 == 0) or (ty in (0, 8) and tx % 2 == 0):
                return R("steel", 2)
            return R("asphalt", 2) if gh % 2 == 0 else R("kuro", 2)
        lx = (tx - 1) if tx < 8 else (tx - 9)
        ly = (ty - 1) if ty < 8 else (ty - 9)
        if ly == 0:
            # Top sunlit aluminum frame of angled 3/4 solar panel
            return R("steel", 5) if lx < 4 else R("steel", 4)
        if ly == 5:
            # Front lower frame + cast shadow onto catwalk
            return R("kuro", 0)
        if lx in (0, 5):
            return R("steel", 3) if lx == 0 else R("kuro", 2)
        # Photovoltaic silicon cells with crisp specular glint & silver busbar at lx==2
        if lx == 2:
            return R("glass", 4) if ly in (1, 2) else R("blue", 3)
        if ly == 1:
            return R("glass", 5) if lx == 1 else R("blue", 4)
        if ly in (2, 3):
            return R("blue", 3) if (lx + ly) % 2 == 0 else R("navy", 3)
        return R("navy", 2)

    if th.kind == "tin":
        # Weathered corrugated Kowloon zinc/tin sheets + rusted seams + bolted tarp patch
        in_tarp = (2 <= tx <= 7) and (9 <= ty <= 14)
        if in_tarp:
            if tx in (2, 7) or ty in (9, 14):
                return R("kuro", 1) if (tx == 7 or ty == 14) else R("teal", 3)
            return R("teal", 2) if (tx + ty) % 3 != 0 else R("glass", 2)
        if ty == 7:
            # Overlapping corrugated sheet lap seam with rivets
            return R("darkwood", 1) if tx % 3 != 0 else R("cha", 4)
        rib = (tx % 3)
        rust = (hash2d(tx // 3, ty // 4, th.seed + 17) % 5) == 0
        if rust:
            return R("cha", 4 if rib == 0 else (3 if rib == 1 else 2))
        if rib == 0:
            return R("ibushi", 5) if gh % 3 != 0 else R("kawara", 5)
        if rib == 1:
            return R("ibushi", 3) if gh % 2 == 0 else R("kawara", 3)
        return R("ibushi", 2)

    if th.kind == "helideck":
        # Sleek dark polymer composite deck plates with subtle chamfered grid & perimeter tie-downs
        if tx == 0 or ty == 0:
            return R("kuro", 1)
        if tx in (7, 8) and ty == 8:
            return R("kuro", 3)
        if (tx + ty) % 7 == 0 and gh % 3 == 0:
            return R("tarmac", 3)
        return R("asphalt", 2) if gh % 3 != 0 else R("asphalt", 1)

    if th.kind == "copper":
        # Industrial recessed steel grating + parallel copper/bronze heat-exchanger pipes & teal coolant channels
        if ty in (3, 4, 11, 12):
            # Horizontal copper heat-exchanger pipe pair
            top_half = ty in (3, 11)
            clamp = (tx % 8) in (0, 7)
            if clamp:
                return R("steel", 4 if top_half else 2)
            return R("rooftile", 5 if top_half else 3) if tx % 4 != 2 else R("orange", 4 if top_half else 2)
        if ty in (7, 15):
            # Recessed glowing teal coolant manifold slit
            return R("kuro", 1) if tx % 8 == 0 else (R("teal", 4) if tx % 2 == 0 else R("teal", 2))
        # Dark perforated steel deck grating
        if (tx % 2 == 0) and (ty % 2 == 0):
            return R("kuro", 1)
        return R("steel", 2) if gh % 3 == 0 else R("asphalt", 2)

    # mansard: armored dark-titanium composite rooftop deck plates
    if tx == 0 or ty == 0:
        return R("kuro", 1)
    if tx == 8 and ty == 8:
        return R("teal", 3)
    return R("kawara", 3) if (tx < 12 and ty < 12 and gh % 4 == 0) else R("asphalt", 2 if gh % 3 != 0 else 3)


def _stamp_helipad_markings(c: Canvas, cx: int, cy: int, rx: int = 13, ry: int = 10) -> None:
    """Paint a crisp foreshortened 3/4 yellow/orange octagonal helipad ring + 'H' centered at (cx, cy)."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = abs(x - cx) / max(1.0, float(rx))
            dy = abs(y - cy) / max(1.0, float(ry))
            oct_d = max(dx, dy, (dx + dy) * 0.73)
            if 0.84 <= oct_d <= 1.0:
                dash = ((x + y) % 4) != 0
                if dash:
                    c.set(x, y, R("yellow", 5) if y < cy else R("orange", 4))
    # Centered crisp 'H' (width 8px: cx-4..cx+3, height 9px: cy-4..cy+4)
    for y in range(cy - 4, cy + 5):
        for lx in (cx - 4, cx - 3, cx + 2, cx + 3):
            c.set(lx, y, R("yellow", 5) if y <= cy else R("orange", 4))
    for x in range(cx - 2, cx + 2):
        c.set(x, cy, R("yellow", 5))
        c.set(x, cy + 1, R("orange", 4))


def _draw_north_parapet(c: Canvas, x0: int, x1: int, th: ParapetTheme, left_cap: bool, right_cap: bool) -> None:
    """Draws 3/4 north parapet wall + recessed interior shadow across y=2..9 (y=0..1 sky transparent!)."""
    p = th.parapet
    for x in range(x0, x1 + 1):
        in_l = left_cap and (x - x0 < 2)
        in_r = right_cap and (x1 - x < 2)
        joint = (x % 8 == 0)

        if not (in_l or in_r):
            c.set(x, 2, p[0])
            c.set(x, 3, p[4] if joint else p[5])
        if in_l or in_r:
            c.set(x, 4, p[0])
            c.set(x, 5, p[5] if in_l else p[4])
            c.set(x, 6, p[3])
        else:
            c.set(x, 4, p[3] if joint else p[4])
            c.set(x, 5, p[1] if joint else p[3])
            # y=6..8: South-facing interior face of the north parapet wall!
            beacon = (th.kind == "helideck") and (x % 16 == 8)
            c.set(x, 6, th.accent_lo if beacon else p[2])
            c.set(x, 7, th.accent_hi if beacon else p[1])
        c.set(x, 8, p[1])
        # y=9: Crisp 1px cast shadow on the recessed rooftop slab!
        c.set(x, 9, p[0])

    if left_cap:
        c.set(x0 + 2, 2, p[0])
        c.set(x0 + 3, 2, p[0])
        c.set(x0 + 2, 3, p[5])
        c.set(x0 + 3, 3, p[5])
    if right_cap:
        c.set(x1 - 3, 2, p[0])
        c.set(x1 - 2, 2, p[0])
        c.set(x1 - 3, 3, p[5])
        c.set(x1 - 2, 3, p[4])


def _draw_side_parapets(c: Canvas, th: ParapetTheme, y_bot: int = 41) -> None:
    """Draws 3/4 West parapet (x=0..4) and East parapet (x=43..47) with coping & inner shadow."""
    p = th.parapet
    for y in range(4, y_bot + 1):
        joint = (y % 8 == 0)
        # Left parapet: outline x=0, 3/4 top coping x=1..2, inner wall x=3, deck shadow x=4
        c.set(0, y, p[0])
        c.set(1, y, p[4] if joint else p[5])
        c.set(2, y, p[3] if joint else p[4])
        c.set(3, y, p[2])
        if y >= 9:
            c.set(4, y, p[0] if y % 2 == 0 else p[1])

        # Right parapet: inner shaded wall x=43, 3/4 top coping x=44..45, outer bevel x=46, outline x=47
        if y >= 9:
            c.set(43, y, p[1])
        c.set(44, y, p[4] if not joint else p[3])
        c.set(45, y, p[3] if not joint else p[2])
        c.set(46, y, p[1])
        c.set(47, y, p[0])


def _draw_south_cornice(c: Canvas, x0: int, x1: int, th: ParapetTheme, left_end: bool, right_end: bool) -> None:
    """Draws south parapet coping + overhanging architectural cornice (or cyber-mansard skirt!)."""
    p = th.parapet
    if th.kind == "mansard":
        # Steep angled dark-titanium armored mansard front skirt (y=34..47) with glowing cyan vent slits!
        for y in range(34, 48):
            for x in range(x0, x1 + 1):
                if (left_end and x == x0) or (right_end and x == x1):
                    c.set(x, y, p[0])
                    continue
                bx = x % 16
                rib = bx in (0, 15)
                in_vent = (38 <= y <= 41) and (4 <= bx <= 11)
                if y == 34:
                    c.set(x, y, p[5] if bx % 8 != 0 else p[4])
                elif y == 35:
                    c.set(x, y, p[3])
                elif y == 45:
                    c.set(x, y, p[4])
                elif y == 46:
                    c.set(x, y, p[2])
                elif y == 47:
                    c.set(x, y, p[0])
                elif rib:
                    c.set(x, y, p[4] if bx == 0 else p[1])
                elif in_vent:
                    if y in (38, 41) or bx in (4, 11):
                        c.set(x, y, p[0])
                    else:
                        c.set(x, y, R("glass", 5) if y == 39 else R("teal", 4))
                else:
                    c.set(x, y, p[3] if y < 39 else p[2])
        return

    for x in range(x0, x1 + 1):
        bx = x % 16
        joint = (bx % 8 == 0)
        sconce = bx in (5, 10)
        # y=40: Inner rooftop drainage gutter before south parapet curb
        c.set(x, 40, p[0] if bx in (3, 12) else p[1])
        # y=41..43: True 3/4 sunlit top coping of the south parapet wall!
        c.set(x, 41, p[4] if joint else p[5])
        c.set(x, 42, p[3] if joint else p[4])
        c.set(x, 43, p[2])
        # y=44: Crisp drip-edge shadow under coping
        c.set(x, 44, p[0])
        # y=45..46: Overhanging architectural fascia with subtle neon/floodlight accents
        if th.kind in ("solar", "copper"):
            c.set(x, 45, th.accent_hi if (bx in (2, 3, 4, 11, 12, 13)) else p[3])
            c.set(x, 46, p[2])
        elif th.kind == "helideck":
            c.set(x, 45, th.accent_hi if bx in (3, 4, 11, 12) else p[3])
            c.set(x, 46, p[1])
        else:
            c.set(x, 45, th.accent_hi if sconce else p[4])
            c.set(x, 46, th.accent_lo if sconce else p[2])
        c.set(x, 47, p[0])

    if left_end:
        for y in range(40, 48):
            c.set(x0, y, p[0])
    if right_end:
        for y in range(40, 48):
            c.set(x1, y, p[0])


def _draw_front_crown_and_joins(c: Canvas, th: ParapetTheme) -> None:
    """Populate cols 3..5 (x=48..95, y=0..47):
      - rows 0..1 (y=0..31): Raised Penthouse / Stepped Cyber Parapet Crown (y=0..3 transparent sky at corners; y=4..31 100% opaque!)
      - row 2 (y=32..47): Seamless 3/4 L/T/U Recessed Rooftop Wing-Join Tiles (left inner turn, pure continuous deck, right inner turn)!
    """
    p = th.parapet
    # 1. Fill base background of cols 3..5, rows 0..1 (x=48..95, y=4..31) with continuous north parapet + deck
    for y in range(4, 32):
        for x in range(48, 96):
            c.set(x, y, deck_pixel(x, y, th))
    _draw_north_parapet(c, 48, 95, th, left_cap=False, right_cap=False)

    # Raised orthogonal stepped penthouse / billboard parapet crown across x=54..89, y=2..31
    for y in range(2, 32):
        for x in range(54, 90):
            in_step_shoulder = (y < 6) and (x < 58 or x >= 86)
            if in_step_shoulder:
                continue
            xl = 58 if y < 6 else 54
            xr = 85 if y < 6 else 89
            if x in (xl, xr) or y in (2, 6 if x in (54, 55, 56, 57, 86, 87, 88, 89) else -1):
                c.set(x, y, p[0])
            elif y in (3, 4) or (y == 7 and (x < 58 or x >= 86)):
                c.set(x, y, p[5] if x < 72 else p[4])
            elif y == 5 or y == 29:
                c.set(x, y, p[4] if y == 29 else p[2])
            elif y == 30:
                c.set(x, y, p[2])
            elif y == 31:
                c.set(x, y, p[0])
            elif 13 <= y <= 20 and 60 <= x <= 83:
                # Compact 8px-tall recessed cyber louver / neon status band inside crown
                if y in (13, 20) or x in (60, 83):
                    c.set(x, y, p[0])
                elif y in (15, 18):
                    c.set(x, y, th.accent_hi if (x % 4 != 0) else th.accent_lo)
                else:
                    c.set(x, y, R("kuro", 1))
            else:
                seam = (x % 8 == 0) or (y % 6 == 0)
                c.set(x, y, p[2] if seam else (p[4] if x < 72 else p[3]))

    # 2. Row 2 (x=48..95, y=32..47): L/T/U Continuous Recessed Deck Wing-Join Tiles!
    #    Col 4 (x=64..79, y=32..47): Pure 16x16 continuous recessed rooftop deck (NO broken inner parapet!)
    for y in range(32, 48):
        for x in range(48, 96):
            c.set(x, y, deck_pixel(x, y, th))

    # Col 3 (x=48..63, y=32..47): Left inner-corner parapet turn (south parapet at x=48..51 turns south into wing's west parapet!)
    _draw_south_cornice(c, 48, 51, th, left_end=False, right_end=False)
    for y in range(40, 48):
        c.set(48, y, p[0] if y == 47 else p[4])
        c.set(49, y, p[0] if y == 47 else p[4])
        c.set(50, y, p[3])
        c.set(51, y, p[2])
        c.set(52, y, p[0])

    # Col 5 (x=80..95, y=32..47): Right inner-corner parapet turn (south parapet at x=92..95 turns south into wing's east parapet!)
    _draw_south_cornice(c, 92, 95, th, left_end=False, right_end=False)
    for y in range(40, 48):
        c.set(91, y, p[1])
        c.set(92, y, p[4])
        c.set(93, y, p[3])
        c.set(94, y, p[1])
        c.set(95, y, p[0] if y == 47 else p[1])


def generate_rooftop_sheet(th: ParapetTheme) -> Canvas:
    c = Canvas(96, 48, TRANSPARENT)
    for y in range(8, 42):
        for x in range(0, 48):
            c.set(x, y, deck_pixel(x, y, th))

    if th.kind == "helideck":
        _stamp_helipad_markings(c, 24, 24, rx=13, ry=9)

    _draw_north_parapet(c, 0, 47, th, left_cap=True, right_cap=True)
    _draw_side_parapets(c, th, y_bot=35 if th.kind == "mansard" else 41)
    _draw_south_cornice(c, 0, 47, th, left_end=True, right_end=True)
    _draw_front_crown_and_joins(c, th)
    return c


def generate_atrium_vault() -> Canvas:
    """Generates cp-v1-roof-atrium-vault.png (48x48 = 3x3 tiles), 8px rib phase."""
    c = Canvas(48, 48, TRANSPARENT)
    ir0, ir1, ir2, ir3 = R("kuro", 0), R("kuro", 1), R("steel", 2), R("steel", 4)
    gl1, gl2, gl3, gl4, gl5, gl6 = (R("glass", i) for i in range(1, 7))
    tl3, tl4, tl5 = R("teal", 3), R("teal", 4), R("teal", 5)
    pk3, pk4 = R("pink", 3), R("pink", 4)
    cw4, cw5 = R("coolwhite", 4), R("coolwhite", 5)

    # 1. y=0..2: Sleek cyber-steel ridge finials & neon beacon nodes (y=0..1 sky gaps; y=3..47 100% opaque!)
    for x in range(2, 46):
        m = x % 8
        c.set(x, 2, ir0 if m in (0, 7) else ir2)
        if m in (3, 4):
            c.set(x, 0, gl6 if m == 3 else pk4)
            c.set(x, 1, tl4 if m == 3 else ir1)
        elif m in (2, 5):
            c.set(x, 1, ir3 if m == 2 else ir0)
    for fx in (3, 44):
        c.set(fx, 0, cw5)
        c.set(fx, 1, ir3)

    # 2. y=3..5: Illuminated dark-steel & cyan ridge skylight spine (100% opaque across x=0..47)
    for x in range(48):
        if x in (0, 47):
            for y in (3, 4, 5):
                c.set(x, y, ir0)
            continue
        rib = (x % 8 in (0, 7))
        c.set(x, 3, ir2 if rib else ir3)
        c.set(x, 4, ir2 if rib else (gl5 if x % 8 in (2, 3, 4) else tl4))
        c.set(x, 5, ir0 if rib else ir1)

    purlin_rows = {9, 16, 24, 32, 37, 41}
    for y in range(6, 43):
        is_purlin = y in purlin_rows
        is_under = (y - 1) in purlin_rows or (y == 6)
        for x in range(48):
            if x in (0, 47):
                c.set(x, y, ir0)
                continue
            if x in (1, 2, 3):
                led = (y % 8 == 4) and (x == 2)
                c.set(x, y, gl5 if led else (ir3 if x == 1 else (ir2 if x == 2 else ir0)))
                continue
            if x in (44, 45, 46):
                led = (y % 8 == 4) and (x == 45)
                c.set(x, y, pk4 if led else (ir0 if x == 44 else (ir2 if x == 45 else ir1)))
                continue

            bx = x % 8
            if bx == 0:
                c.set(x, y, ir3 if is_purlin or y < 14 else ir2)
                continue
            if bx == 7:
                c.set(x, y, ir1 if is_purlin else ir0)
                continue
            if is_purlin:
                c.set(x, y, cw4 if (y <= 16 and bx in (2, 3)) else (ir3 if bx in (2, 3, 4) else ir1))
                continue

            ux = (x - 16) % 16
            sweep = (ux + (y % 16)) % 16
            if is_under or bx == 1:
                c.set(x, y, gl2 if y < 20 else gl1)
            elif y < 16:
                if sweep in (4, 5):
                    c.set(x, y, cw5 if sweep == 5 else gl6)
                elif sweep == 11:
                    c.set(x, y, pk4 if y < 12 else pk3)
                else:
                    c.set(x, y, gl5 if y < 11 else tl4)
            elif y < 32:
                if sweep in (5, 6):
                    c.set(x, y, cw4 if sweep == 5 else gl6)
                elif sweep == 12:
                    c.set(x, y, pk3)
                elif (ux + y) % 5 == 0:
                    c.set(x, y, tl3)
                else:
                    c.set(x, y, tl4 if (y % 8) < 4 else gl4)
            else:
                if sweep == 6 and y < 40:
                    c.set(x, y, gl5)
                elif y >= 39:
                    c.set(x, y, gl1 if bx >= 4 else gl2)
                else:
                    c.set(x, y, tl3 if (bx in (2, 3) and y < 36) else (gl3 if y < 37 else gl2))

    # 3. y=43..47: Dark-steel & neon-cyan gutter cornice
    for x in range(48):
        if x in (0, 47):
            for y in range(43, 48):
                c.set(x, y, ir0)
            continue
        boss = (x % 8 in (0, 7))
        c.set(x, 43, ir3 if (x % 8 in (1, 2, 3)) else ir2)
        c.set(x, 44, ir2 if boss else tl5)
        c.set(x, 45, ir3 if boss else ir1)
        c.set(x, 46, ir1)
        c.set(x, 47, ir0)

    return c


def _verify_roof_invariants(im: Image.Image, stem: str, is_vault: bool) -> None:
    px = im.load()
    assert px is not None
    if is_vault:
        assert im.size == (48, 48), f"{stem}: bad size {im.size}"
        for y in range(3, 48):
            for x in range(48):
                assert px[x, y][3] == 255, f"{stem}: transparent pixel at ({x},{y})"
        return

    assert im.size == (96, 48), f"{stem}: bad size {im.size}"
    for y in (0, 1):
        for x in range(48):
            assert px[x, y][3] == 0, f"{stem}: expected sky at ({x},{y})"
    for y in range(4, 48):
        for x in range(96):
            assert px[x, y][3] == 255, f"{stem}: expected opaque at ({x},{y})"


def main() -> None:
    produced: list[str] = []
    for th in _themes():
        cv = generate_rooftop_sheet(th)
        _verify_roof_invariants(cv.im, th.stem, is_vault=False)
        out = save_png(cv.im, f"{th.stem}.png")
        produced.append(th.stem)
        print(f"OK {out.name}: {cv.im.width}x{cv.im.height}")

    vault = generate_atrium_vault()
    _verify_roof_invariants(vault.im, "cp-v1-roof-atrium-vault", is_vault=True)
    out_v = save_png(vault.im, "cp-v1-roof-atrium-vault.png")
    produced.append("cp-v1-roof-atrium-vault")
    print(f"OK {out_v.name}: {vault.im.width}x{vault.im.height}")
    assert tuple(produced) == STEMS


if __name__ == "__main__":
    main()
