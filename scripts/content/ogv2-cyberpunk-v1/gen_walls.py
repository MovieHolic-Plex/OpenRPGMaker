#!/usr/bin/env python3
"""Track 1: 7 Modular Cyberpunk Exterior Walls, Cable Fascia Band & Rooftop Tech Parapet.

Outputs into tiledata/cyberpunk-ogv2-v1/modular/:
  1. cp-v1-wall-brutalist-concrete.png (64x48)
  2. cp-v1-wall-megacorp-curtainwall.png (64x48)
  3. cp-v1-wall-kowloon-shanty.png (64x48)
  4. cp-v1-wall-dark-polymer.png (64x48)
  5. cp-v1-wall-neon-atrium.png (64x32)
  6. cp-v1-band-cable-fascia.png (48x16)
  7. cp-v1-parapet-tech-rail.png (48x16)
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import Canvas, R, RGBA, darken_px, hash2d, save_png, sculpt_calm_concrete_canvas  # noqa: E402

STEM_BRUTALIST = "cp-v1-wall-brutalist-concrete"
STEM_CURTAINWALL = "cp-v1-wall-megacorp-curtainwall"
STEM_KOWLOON = "cp-v1-wall-kowloon-shanty"
STEM_POLYMER = "cp-v1-wall-dark-polymer"
STEM_ATRIUM = "cp-v1-wall-neon-atrium"
STEM_CABLE_BAND = "cp-v1-band-cable-fascia"
STEM_PARAPET = "cp-v1-parapet-tech-rail"


def _apply_top_eave_shadow(c: Canvas, w: int = 64) -> None:
    """Apply 4px cast under-cornice/parapet shadow across y=0..3."""
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(w):
            if x in (0, w - 1):
                c.set(x, y, R("kuro", 0))
            else:
                c.set(x, y, darken_px(c.get(x, y), steps))


# ---------------------------------------------------------------------------
# 1. cp-v1-wall-brutalist-concrete.png (64x48)
# ---------------------------------------------------------------------------
def build_brutalist_concrete() -> Image.Image:
    c = Canvas(64, 48, R("concrete", 3))

    # 16px-periodic architectural board-formed precast concrete panels (y=0..39)
    for y in range(40):
        ty = y % 16
        panel_row = ty // 8  # 0 or 1 (8px-tall precast concrete slabs)
        ly = ty % 8
        shift = 0 if panel_row == 0 else 8

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx + shift) % 16
            gh = hash2d(tx + col * 5, ty, 101)

            if ly == 7 or u == 15:
                # Recessed concrete expansion seam
                if ly == 7 and u == 15:
                    col_px = R("pavement", 1)
                elif ly == 7:
                    col_px = R("pavement", 2) if gh % 4 != 0 else R("concrete", 1)
                else:
                    col_px = R("pavement", 2) if ly > 0 else R("concrete", 2)
            elif ly == 0:
                # Top sunlit chamfer of concrete slab
                col_px = R("concrete", 5) if (u < 12 and gh % 4 != 0) else R("concrete", 4)
            else:
                # Subtle horizontal board-form grain + tie-rod form holes at u in (3, 12), ly == 3
                if ly == 3 and u in (3, 12):
                    col_px = R("pavement", 1)
                elif ly == 4 and u in (3, 12):
                    col_px = R("concrete", 5)
                elif ly in (2, 5) and (gh % 5 == 0):
                    col_px = R("concrete", 4)
                elif gh % 6 == 0:
                    col_px = R("pavement", 3)
                else:
                    col_px = R("concrete", 3) if ly < 5 else R("pavement", 3)

            if y in (38, 39) and gh % 2 == 0:
                col_px = darken_px(col_px, 1)
            c.set(x, y, col_px)

    # Dark structural steel & concrete corner columns on col 0 (x=0..3) and col 3 (x=60..63)
    for y in range(40):
        bolt = (y % 8) in (2, 6)
        c.set(0, y, R("kuro", 0))
        c.set(1, y, R("steel", 4) if bolt else R("steel", 3))
        c.set(2, y, R("steel", 2) if not bolt else R("steel", 3))
        c.set(3, y, R("kuro", 2))
        c.set(4, y, darken_px(c.get(4, y), 1))

        c.set(59, y, darken_px(c.get(59, y), 1))
        c.set(60, y, R("steel", 3) if bolt else R("steel", 2))
        c.set(61, y, R("steel", 2) if bolt else R("steel", 1))
        c.set(62, y, R("kuro", 1))
        c.set(63, y, R("kuro", 0))

    # Col 2 (x=37..42): Projecting concrete-and-steel I-beam pilaster
    for y in range(40):
        ty = y % 16
        bolt = ty in (3, 11)
        c.set(37, y, darken_px(c.get(37, y), 1))
        if ty in (7, 15):
            c.set(38, y, R("concrete", 3))
            c.set(39, y, R("steel", 2))
            c.set(40, y, R("kuro", 2))
            c.set(41, y, R("kuro", 1))
        else:
            c.set(38, y, R("concrete", 5) if ty in (0, 8) else R("concrete", 4))
            c.set(39, y, R("steel", 4) if bolt else R("steel", 3))
            c.set(40, y, R("steel", 2))
            c.set(41, y, R("kuro", 1))
        c.set(42, y, darken_px(c.get(42, y), 2))

    _apply_top_eave_shadow(c)

    # Row 2 (y=40..47): 8px heavy concrete & steel-trimmed curb plinth
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("pavement", 3))
        else:
            c.set(x, 40, R("concrete", 5) if tx % 8 in (0, 1, 2, 3) else R("concrete", 4))

    for y in range(41, 47):
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            gh = hash2d(tx, y, 139)
            if y == 41:
                c.set(x, y, R("pavement", 1) if tx != 7 else R("kuro", 1))
            elif y == 46:
                c.set(x, y, R("kuro", 1) if tx % 8 != 3 else R("pavement", 1))
            elif tx in (7, 15):
                c.set(x, y, R("pavement", 1))
            elif y == 44 and tx in (3, 11):
                # Street-level drainage weep slot
                c.set(x, y, R("kuro", 1))
            else:
                base = 3 if y in (42, 43) else 2
                c.set(x, y, R("pavement", base) if gh % 3 != 0 else R("asphalt", min(4, base + 1)))

    # Pilaster plinth projection (x=37..42, y=40..46)
    for x in range(37, 43):
        c.set(x, 40, R("concrete", 5) if x < 40 else R("pavement", 3))
    for y in range(41, 47):
        c.set(38, y, R("pavement", 4) if y in (42, 43) else R("pavement", 3))
        c.set(39, y, R("steel", 3) if y < 45 else R("steel", 2))
        c.set(40, y, R("steel", 2) if y < 45 else R("kuro", 2))
        c.set(41, y, R("kuro", 1))
        c.set(42, y, R("kuro", 0))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 2. cp-v1-wall-megacorp-curtainwall.png (64x48)
#    Dark navy/teal structural glass & brushed steel mullions — NO white X lines!
# ---------------------------------------------------------------------------
def build_megacorp_curtainwall() -> Image.Image:
    c = Canvas(64, 48, R("glass", 1))

    for y in range(40):
        ty = y % 16
        for x in range(64):
            tx = x % 16
            sub_x = tx % 8  # 0..6 glass unit, 7 brushed steel vertical mullion
            gh = hash2d(tx, ty, 211)

            if ty == 0:
                # Brushed aluminum/steel horizontal floor spandrel cap
                col_px = R("steel", 4) if sub_x in (1, 2, 3) else R("steel", 3)
            elif ty in (1, 2):
                # Dark insulated spandrel band between storeys
                if ty == 1 and sub_x in (2, 3, 4):
                    col_px = R("kawara", 2)
                else:
                    col_px = R("kuro", 1) if ty == 1 else R("kuro", 2)
            elif ty == 15:
                # Sill transom bar
                col_px = R("kuro", 1)
            elif sub_x == 7:
                # Crisp vertical structural steel mullion
                col_px = R("steel", 4) if ty in (0, 8) else R("steel", 2)
            elif sub_x == 0:
                # Recessed mullion shadow edge inside glass unit
                col_px = R("glass", 0) if ty < 10 else R("navy", 0)
            else:
                # Structural tinted dark navy/teal glass with horizontal atmospheric reflection bands (ZERO diagonals!)
                if ty in (3, 4):
                    col_px = R("navy", 1) if gh % 3 != 0 else R("glass", 1)
                elif ty in (5, 6):
                    # Subtle horizontal sky/neon reflection band across curtainwall
                    col_px = R("glass", 3) if (ty == 5 and sub_x in (1, 2, 3, 4)) else R("glass", 2)
                elif ty in (7, 8, 9):
                    col_px = R("teal", 1) if (ty == 8 and sub_x in (2, 3)) else R("glass", 1)
                elif ty in (10, 11):
                    # Subtle faint interior floor-horizon glow in select bays
                    lit_bay = ((x // 8) + (y // 16)) % 3 == 0
                    if lit_bay and ty == 10 and sub_x in (2, 3, 4):
                        col_px = R("teal", 2)
                    else:
                        col_px = R("tile", 1) if gh % 2 == 0 else R("glass", 1)
                else:
                    col_px = R("glass", 0) if ty >= 13 else R("navy", 1)

            c.set(x, y, col_px)

    # Heavy brushed-steel skyscraper corner columns on col 0 (x=0..3) & col 3 (x=60..63)
    for y in range(40):
        seam = (y % 8) == 0
        c.set(0, y, R("kuro", 0))
        c.set(1, y, R("steel", 3) if seam else R("steel", 5))
        c.set(2, y, R("steel", 2) if seam else R("steel", 4))
        c.set(3, y, R("kuro", 2))

        c.set(60, y, R("steel", 2) if seam else R("steel", 4))
        c.set(61, y, R("steel", 1) if seam else R("steel", 3))
        c.set(62, y, R("kuro", 1))
        c.set(63, y, R("kuro", 0))

    # Col 2 (x=38..41): Structural brushed-steel box column mullion
    for y in range(40):
        seam = (y % 8) == 0
        c.set(37, y, R("kuro", 1))
        c.set(38, y, R("steel", 3) if seam else R("steel", 5))
        c.set(39, y, R("steel", 2) if seam else R("steel", 4))
        c.set(40, y, R("steel", 1) if seam else R("steel", 2))
        c.set(41, y, R("kuro", 1))
        c.set(42, y, R("glass", 0))

    _apply_top_eave_shadow(c)

    # Row 2 (y=40..47): 8px dark brushed-steel & granite armored lobby plinth
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        else:
            c.set(x, 40, R("steel", 5) if tx % 8 in (0, 1, 2, 3) else R("steel", 4))

    for y in range(41, 47):
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            if y == 41:
                c.set(x, y, R("kuro", 1))
            elif tx % 8 == 7:
                c.set(x, y, R("kuro", 1))
            elif y == 42:
                c.set(x, y, R("kawara", 3) if tx % 8 < 5 else R("kawara", 2))
            elif y in (43, 44):
                c.set(x, y, R("kuro", 3) if (y == 43 and tx % 8 in (1, 2)) else R("kuro", 2))
            else:
                c.set(x, y, R("kuro", 1))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 3. cp-v1-wall-kowloon-shanty.png (64x48)
#    Weathered dark brick/concrete & patched corrugated metal panels + stone curb
# ---------------------------------------------------------------------------
def build_kowloon_shanty() -> Image.Image:
    c = Canvas(64, 48, R("pavement", 2))

    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8
            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 9, course, 307)
            gh = hash2d(tx, ty, 313)

            # Corrugated metal repair patches on select 16px-periodic zones (tx in 9..14, ty in 5..12)
            in_tin_patch = (9 <= tx <= 14) and (5 <= ty <= 12) and (col in (1, 2))
            if in_tin_patch:
                if ty in (5, 12) or tx in (9, 14):
                    col_px = R("kuro", 1) if (ty == 12 or tx == 14) else R("steel", 3)
                else:
                    rib = (tx % 2 == 0)
                    rust = (gh % 5 == 0)
                    if rust:
                        col_px = R("cha", 4 if rib else 2)
                    else:
                        col_px = R("ibushi", 4 if rib else 2)
                c.set(x, y, col_px)
                continue

            # Weathered dark Kowloon brick & stained concrete plaster mix
            stucco_zone = ((ty < 6 and tx < 8) or (ty >= 12 and tx >= 6))
            if stucco_zone and cy != 3:
                # Stained damp concrete render patch
                col_px = R("stone", 3) if gh % 3 == 0 else (R("pavement", 3) if cy == 0 else R("pavement", 2))
            elif cy == 3 or bx == 7:
                col_px = R("ink", 1) if (cy == 3 and bx == 7) else R("stone", 1)
            else:
                pick = bhash % 6
                if pick in (0, 1):
                    col_px = R("cha", 4 if cy == 0 else (3 if bx < 5 else 2))
                elif pick in (2, 3):
                    col_px = R("brick", 4 if cy == 0 else (3 if gh % 3 != 0 else 2))
                else:
                    col_px = R("aka", 3 if cy == 0 else 2)

            if y >= 36 and gh % 3 == 0:
                col_px = darken_px(col_px, 1)
            c.set(x, y, col_px)

    # Rusted iron & concrete corner piers on col 0 (x=0..3) & col 3 (x=60..63)
    for y in range(40):
        clamp = (y % 8) == 3
        c.set(0, y, R("darkwood", 0))
        c.set(1, y, R("cha", 4) if clamp else R("stone", 4))
        c.set(2, y, R("cha", 3) if clamp else R("stone", 3))
        c.set(3, y, R("darkwood", 2))

        c.set(60, y, R("cha", 3) if clamp else R("stone", 3))
        c.set(61, y, R("cha", 2) if clamp else R("stone", 2))
        c.set(62, y, R("darkwood", 1))
        c.set(63, y, R("darkwood", 0))

    # Col 2 (x=38..41): Vertical rusted conduit standpipe & concrete pier
    for y in range(40):
        clamp = (y % 8) in (2, 3)
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(38, y, R("steel", 4) if clamp else R("cha", 4))
        c.set(39, y, R("steel", 3) if clamp else R("ibushi", 3))
        c.set(40, y, R("kuro", 2) if clamp else R("cha", 2))
        c.set(41, y, R("darkwood", 1))
        c.set(42, y, darken_px(c.get(42, y), 2))

    _apply_top_eave_shadow(c)

    # Row 2 (y=40..47): Weathered stone & damp concrete street curb plinth
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("darkwood", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("flagstone", 2))
        else:
            c.set(x, 40, R("stone", 4) if tx % 8 < 4 else R("flagstone", 3))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 0 if pcourse == 0 else 4
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("darkwood", 0))
                continue
            tx = x % 16
            bx = ((tx - pshift) % 16) % 8
            gh = hash2d(tx, y, 353)
            if y == 41 or (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("flagstone", 0) if bx == 7 else R("stone", 1))
            else:
                if gh % 6 == 0 and y >= 43:
                    c.set(x, y, R("moss", 1))
                elif pcy == 0:
                    c.set(x, y, R("flagstone", 3) if bx < 4 else R("stone", 3))
                else:
                    c.set(x, y, R("flagstone", 2) if gh % 2 == 0 else R("stone", 2))

    for x in range(64):
        c.set(x, 47, R("darkwood", 0) if x % 2 == 0 else R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 4. cp-v1-wall-dark-polymer.png (64x48)
#    Sleek matte charcoal/ink composite panels with subtle cyan/amber tech seam trim
# ---------------------------------------------------------------------------
def build_dark_polymer() -> Image.Image:
    c = Canvas(64, 48, R("asphalt", 2))

    for y in range(40):
        ty = y % 16
        prow = ty // 8
        ly = ty % 8
        shift = 0 if prow == 0 else 4

        for x in range(64):
            tx = x % 16
            u = (tx + shift) % 16
            bx = u % 8
            gh = hash2d(tx, ty, 409)

            if ly == 7:
                # Horizontal composite tech groove with subtle micro-cyan/amber node
                if bx == 3 and prow == 0:
                    col_px = R("teal", 3)
                elif bx == 3 and prow == 1:
                    col_px = R("orange", 3)
                else:
                    col_px = R("kuro", 0) if bx in (0, 7) else R("kuro", 1)
            elif bx == 7:
                col_px = R("kuro", 1)
            elif ly == 0:
                col_px = R("asphalt", 4) if bx in (1, 2, 3, 4) else R("asphalt", 3)
            elif bx == 0:
                col_px = R("asphalt", 3)
            else:
                if ly in (1, 2):
                    col_px = R("asphalt", 3) if gh % 3 != 0 else R("tarmac", 3)
                elif ly in (3, 4):
                    col_px = R("asphalt", 2) if gh % 4 != 0 else R("kuro", 2)
                else:
                    col_px = R("asphalt", 1) if bx >= 5 else R("asphalt", 2)

            c.set(x, y, col_px)

    # Dark titanium corner columns on col 0 (x=0..3) & col 3 (x=60..63) with cyan slit accents
    for y in range(40):
        ty = y % 16
        led = ty == 8
        c.set(0, y, R("kuro", 0))
        c.set(1, y, R("kawara", 4) if not led else R("glass", 5))
        c.set(2, y, R("kawara", 3) if not led else R("teal", 3))
        c.set(3, y, R("kuro", 1))

        c.set(60, y, R("kawara", 3) if not led else R("teal", 3))
        c.set(61, y, R("kawara", 2) if not led else R("glass", 4))
        c.set(62, y, R("kuro", 1))
        c.set(63, y, R("kuro", 0))

    # Col 2 (x=38..41): Armored composite spine column
    for y in range(40):
        ty = y % 16
        led = ty in (4, 12)
        c.set(37, y, R("kuro", 0))
        c.set(38, y, R("kawara", 4))
        c.set(39, y, R("teal", 4) if led else R("kawara", 3))
        c.set(40, y, R("kuro", 2))
        c.set(41, y, R("kuro", 0))
        c.set(42, y, R("asphalt", 1))

    _apply_top_eave_shadow(c)

    # Row 2 (y=40..47): Sleek armored polymer & cyan-trimmed base curb
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        else:
            c.set(x, 40, R("kawara", 4) if tx % 8 in (1, 2, 3, 4) else R("kuro", 3))

    for y in range(41, 47):
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            if y == 41:
                c.set(x, y, R("teal", 2) if tx % 8 in (2, 3) else R("kuro", 1))
            elif tx % 8 == 7:
                c.set(x, y, R("kuro", 0))
            elif y in (42, 43):
                c.set(x, y, R("asphalt", 3) if y == 42 else R("asphalt", 2))
            else:
                c.set(x, y, R("asphalt", 1) if y == 44 else R("kuro", 1))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5. cp-v1-wall-neon-atrium.png (64x32, 4x2 illuminated cyber-mall glass arcade wall, 8px mullion phase)
# ---------------------------------------------------------------------------
def build_neon_atrium() -> Image.Image:
    c = Canvas(64, 32, R("glass", 2))

    # y=0..1: Dark steel eave rail with cyan rivet accents
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 0, R("kuro", 0))
            c.set(x, 1, R("kuro", 0))
        else:
            c.set(x, 0, R("steel", 3) if tx % 8 in (2, 3) else R("kuro", 1))
            c.set(x, 1, R("teal", 4) if tx % 8 == 3 else R("kuro", 2))

    # y=2..22: Luminous cyber-arcade glass panes + interior neon glow + 8px steel muntins
    for y in range(2, 23):
        for x in range(64):
            tx = x % 16
            sub_x = tx % 8  # 0 & 7 are 2px vertical steel mullions (exact phase match with atrium-vault!)
            gh = hash2d(tx, y, 509)

            if y in (2, 3):
                # Warm magenta/pink upper interior neon valence glow behind transom glass
                gcol = R("pink", 4 if sub_x in (2, 3, 4) else 3) if y == 3 else R("kuro", 1)
            elif y < 8:
                gcol = R("glass", 4) if gh % 3 != 0 else R("teal", 3)
            elif y < 14:
                gcol = R("teal", 4) if (sub_x in (2, 3, 4) and gh % 2 == 0) else R("glass", 3)
            elif y < 19:
                # Interior cyber-mall holo kiosk silhouettes in warm amber/magenta/cyan
                if tx in (3, 4) and 15 <= y <= 18:
                    gcol = R("pink", 4 if y == 15 else 3)
                elif tx in (11, 12) and 14 <= y <= 18:
                    gcol = R("glass", 5 if y == 14 else 4)
                else:
                    gcol = R("glass", 2) if gh % 2 == 0 else R("teal", 2)
            else:
                gcol = R("navy", 2) if gh % 2 == 0 else R("glass", 1)

            # Crisp specular reflection streak
            diag = (tx + y) % 16
            if diag == 5 and 4 <= y <= 20:
                gcol = R("coolwhite", 5) if y < 12 else R("glass", 6)
            elif diag == 6 and 4 <= y <= 19:
                gcol = R("glass", 5)

            # Horizontal steel transom bars at y=10 and y=17
            if y == 10:
                gcol = R("steel", 4) if sub_x in (2, 3) else R("kuro", 2)
            elif y == 17:
                gcol = R("steel", 3) if sub_x in (2, 3) else R("kuro", 1)
            elif y == 22:
                gcol = R("kuro", 1)

            # Vertical 8px-periodic steel mullions at sub_x in (0, 7)
            if sub_x in (0, 7):
                if y in (6, 10, 17):
                    gcol = R("steel", 4 if sub_x == 0 else 3)
                else:
                    gcol = R("steel", 3) if sub_x == 0 else R("kuro", 1)

            c.set(x, y, gcol)

    # Outer steel corner stanchions on col 0 (x=0..3) and col 3 (x=60..63)
    for y in range(0, 23):
        led = y in (5, 13)
        c.set(0, y, R("kuro", 0))
        c.set(1, y, R("glass", 5) if led else R("steel", 4))
        c.set(2, y, R("teal", 4) if led else R("steel", 2))
        c.set(3, y, R("kuro", 1))

        c.set(60, y, R("steel", 3))
        c.set(61, y, R("teal", 4) if led else R("steel", 2))
        c.set(62, y, R("kuro", 1))
        c.set(63, y, R("kuro", 0))

    # Col 2 (x=38..41, y=2..22): Cyber-steel arcade column
    for y in range(2, 23):
        c.set(38, y, R("steel", 4) if y % 4 != 0 else R("glass", 5))
        c.set(39, y, R("steel", 3))
        c.set(40, y, R("kuro", 2))
        c.set(41, y, R("kuro", 0))

    # y=23: Brushed steel sill ledge
    for x in range(64):
        if x in (0, 63):
            c.set(x, 23, R("kuro", 0))
        else:
            c.set(x, 23, R("steel", 5) if (x % 8 in (1, 2, 3, 4)) else R("steel", 3))

    # y=24..30: Dark polymer & neon-cyan trimmed dwarf spandrel wall
    for y in range(24, 31):
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 8
            if y == 24:
                c.set(x, y, R("kuro", 1))
            elif y == 25 and tx in (2, 3, 4, 5):
                c.set(x, y, R("teal", 4) if tx in (3, 4) else R("glass", 4))
            elif tx == 7:
                c.set(x, y, R("kuro", 1))
            elif y in (26, 27, 28):
                c.set(x, y, R("asphalt", 3) if y == 26 else R("asphalt", 2))
            else:
                c.set(x, y, R("kuro", 1))

    for x in range(64):
        c.set(x, 31, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 6. cp-v1-band-cable-fascia.png (48x16, 3x1 heavy cable bundle & neon conduit belt)
# ---------------------------------------------------------------------------
def build_cable_fascia() -> Image.Image:
    c = Canvas(48, 16, R("kuro", 1))

    # y=0..2: Heavy brushed-steel top floor-ledge
    for x in range(48):
        if x in (0, 47):
            for y in range(3):
                c.set(x, y, R("kuro", 0))
        else:
            c.set(x, 0, R("steel", 5) if (x % 8 in (1, 2, 3, 4)) else R("steel", 4))
            c.set(x, 1, R("steel", 3))
            c.set(x, 2, R("kuro", 1))

    # y=3..10: Trunk power cables + steel C-clamps every 8px + cyan/amber fiber tracer
    for y in range(3, 11):
        for x in range(48):
            if x in (0, 47):
                c.set(x, y, R("kuro", 0))
                continue
            if x in (1, 46):
                c.set(x, y, R("steel", 3 if x == 1 else 2))
                continue
            bx = x % 8
            if bx in (2, 3):
                # Vertical steel cable-clamp bracket
                if y in (3, 10):
                    col_px = R("kuro", 2)
                elif y == 6:
                    col_px = R("orange", 4) if bx == 2 else R("orange", 3)
                else:
                    col_px = R("steel", 5 if bx == 2 else 3)
            else:
                # Horizontal armored cables + glowing cyan fiber conduit at y=6
                if y == 3:
                    col_px = R("kuro", 0)
                elif y == 4:
                    col_px = R("asphalt", 4) if bx in (4, 5, 6) else R("asphalt", 3)
                elif y == 5:
                    col_px = R("kuro", 2)
                elif y == 6:
                    col_px = R("glass", 5) if bx in (5, 6) else R("teal", 4)
                elif y == 7:
                    col_px = R("kuro", 0)
                elif y == 8:
                    col_px = R("tarmac", 4) if bx in (4, 5) else R("asphalt", 3)
                elif y == 9:
                    col_px = R("kuro", 2)
                else:
                    col_px = R("kuro", 0)
            c.set(x, y, col_px)

    # y=11..12: Lower steel cornice rail
    for x in range(48):
        if x in (0, 47):
            c.set(x, 11, R("kuro", 0))
            c.set(x, 12, R("kuro", 0))
        else:
            c.set(x, 11, R("steel", 4) if (x % 8 in (2, 3)) else R("steel", 3))
            c.set(x, 12, R("kuro", 2))

    # y=13..15: 3px deep overhang cast shadow onto lower storey
    for y in range(13, 16):
        for x in range(48):
            if x in (0, 47):
                c.set(x, y, R("kuro", 0))
            elif y == 13:
                c.set(x, y, R("kuro", 0))
            elif y == 14:
                c.set(x, y, R("ink", 0) if (x % 4 < 2) else R("kuro", 1))
            else:
                c.set(x, y, R("kuro", 1) if (x % 2 == 0) else R("asphalt", 1))

    return c.im


# ---------------------------------------------------------------------------
# 7. cp-v1-parapet-tech-rail.png (48x16, 3x1 concrete-and-steel rooftop safety parapet)
#    y=0..9: 3/4 top coping + armored parapet face with hazard/cyan trim
#    y=10..15: overhanging cornice + soffit brackets (works standalone & in parapet_keep!)
# ---------------------------------------------------------------------------
def build_parapet_tech_rail() -> Image.Image:
    c = Canvas(48, 16, R("concrete", 3))

    for x in range(48):
        if x in (0, 47):
            for y in range(16):
                c.set(x, y, R("kuro", 0))
            continue

        bx = x % 8
        post = bx in (0, 7) or x in (1, 2, 45, 46)

        # y=0..3: True 3/4 sunlit concrete/steel flat top coping of parapet
        c.set(x, 0, R("kuro", 0))
        c.set(x, 1, R("steel", 5) if post else R("concrete", 5))
        c.set(x, 2, R("steel", 4) if post else R("concrete", 4))
        c.set(x, 3, R("kuro", 2) if post else R("pavement", 2))

        # y=4..9: Recessed parapet face with cyan optical strip (y=5) & yellow/dark hazard ticks (y=7..8)
        for y in range(4, 10):
            if post:
                c.set(x, y, R("steel", 3 if (x % 8 == 0 or x == 1) else 2))
            elif y == 4:
                c.set(x, y, R("kuro", 1))
            elif y == 5:
                c.set(x, y, R("glass", 5) if bx in (2, 3, 4) else R("teal", 3))
            elif y == 6:
                c.set(x, y, R("asphalt", 2))
            elif y in (7, 8):
                diag_haz = ((x + (0 if y == 7 else 1)) % 4) < 2
                c.set(x, y, R("yellow", 4) if diag_haz else R("kuro", 1))
            else:
                c.set(x, y, R("kuro", 1))

        # y=10..15: Overhanging concrete/steel cornice + corbel brackets
        corbel = bx in (2, 3)
        c.set(x, 10, R("concrete", 5) if bx < 5 else R("concrete", 4))
        c.set(x, 11, R("pavement", 3))
        c.set(x, 12, R("steel", 3) if corbel else R("kuro", 1))
        c.set(x, 13, R("steel", 2) if corbel else R("pavement", 1))
        c.set(x, 14, R("kuro", 1))
        c.set(x, 15, R("kuro", 0))

    return c.im


def _assert_opaque(im: Image.Image, stem: str, expected_sz: tuple[int, int]) -> None:
    if im.size != expected_sz:
        raise RuntimeError(f"{stem}: expected {expected_sz}, got {im.size}")
    px = im.load()
    assert px is not None
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a != 255:
                raise RuntimeError(f"{stem}: alpha={a} at ({x},{y})")
            if (r, g, b) == (0, 0, 0):
                raise RuntimeError(f"{stem}: pure black at ({x},{y})")


def main() -> None:
    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        (STEM_BRUTALIST, (64, 48), build_brutalist_concrete()),
        (STEM_CURTAINWALL, (64, 48), build_megacorp_curtainwall()),
        (STEM_KOWLOON, (64, 48), build_kowloon_shanty()),
        (STEM_POLYMER, (64, 48), build_dark_polymer()),
        (STEM_ATRIUM, (64, 32), build_neon_atrium()),
        (STEM_CABLE_BAND, (48, 16), build_cable_fascia()),
        (STEM_PARAPET, (48, 16), build_parapet_tech_rail()),
    ]
    for stem, sz, im in specs:
        _assert_opaque(im, stem, sz)
        out = save_png(im, f"{stem}.png")
        print(f"OK {out.name}: {im.width}x{im.height}")


if __name__ == "__main__":
    main()
