#!/usr/bin/env python3
"""Generate Group A (6 calm 48x32 indoor walls) & Group B (3 48x48 9-patch wall-top edges)."""
from __future__ import annotations

from PIL import Image
from common import Canvas, RGBA, TRANSPARENT, hash2d, hx, save_png


def _draw_ashlar_courses(
    cv: Canvas,
    courses: list[tuple[int, int, list[tuple[int, int, str]]]],
    mortar_c: RGBA,
    fams: dict[str, tuple[RGBA, RGBA, RGBA, RGBA]],
    seed: int = 1,
) -> None:
    """Render horizontally wrapping ashlar stone courses with top-left bevel & soft grain."""
    for r_idx, (y0, h, segs) in enumerate(courses):
        cv.fill_rect(0, y0, cv.w, h, mortar_c)
        bh = h - 1  # bottom 1px is horizontal mortar joint
        for s_idx, (x0, bw_full, fam_key) in enumerate(segs):
            c_hi, c_mid1, c_mid2, c_lo = fams[fam_key]
            bw = bw_full - 1  # right 1px is vertical mortar joint
            for dy in range(bh):
                yp = y0 + dy
                for dx in range(bw):
                    xp = (x0 + dx) % cv.w
                    if dy == 0 and dx < bw - 1:
                        c = c_hi if dx < (bw * 3) // 4 else c_mid1
                    elif dx == 0 and dy < bh - 1:
                        c = c_hi if dy <= 1 else c_mid1
                    elif dy == bh - 1 or dx == bw - 1:
                        c = c_lo
                    else:
                        n = hash2d(xp + s_idx * 7, yp + r_idx * 13, seed) % 11
                        if n in (0, 1):
                            c = c_mid2
                        elif n == 2 and dy == 1:
                            c = c_hi
                        else:
                            c = c_mid1
                    cv.set(xp, yp, c)


def gen_wall_castle_stone() -> Image.Image:
    """1. wall-castle-stone.png (48x32): Dressed Scottish castle limestone ashlar courses."""
    c_deep = hx("#565464")
    c_mortar = hx("#615f6e")
    c_lo = hx("#6f6a7c")
    c_mid0 = hx("#7c7786")
    c_mid1 = hx("#85808d")
    c_warm = hx("#928484")
    c_mid2 = hx("#8d8894")
    c_hi0 = hx("#969199")
    c_hi1 = hx("#aa9a94")

    cv = Canvas(48, 32, c_mortar)
    # Upper molded cornice (y=0..3)
    cv.hline(0, 47, 0, c_lo)
    cv.hline(0, 47, 1, c_hi0)
    for x in range(0, 48, 6):
        cv.set(x, 1, c_mid1)
        cv.set(x + 3, 2, c_deep)
    cv.hline(0, 47, 2, c_mid0)
    cv.hline(0, 47, 3, c_deep)

    fams = {
        "a": (c_hi0, c_mid2, c_mid1, c_mid0),
        "b": (c_hi1, c_warm, c_mid1, c_mid0),
        "c": (c_hi0, c_mid1, c_mid0, c_lo),
    }
    courses = [
        (4, 6, [(0, 14, "a"), (14, 12, "b"), (26, 11, "c"), (37, 11, "a")]),
        (10, 5, [(6, 12, "b"), (18, 13, "c"), (31, 10, "a"), (41, 13, "a")]),
        (15, 6, [(2, 13, "c"), (15, 11, "a"), (26, 13, "b"), (39, 11, "c")]),
        (21, 5, [(8, 12, "a"), (20, 12, "b"), (32, 11, "c"), (43, 13, "a")]),
    ]
    _draw_ashlar_courses(cv, courses, c_mortar, fams, seed=101)

    # Molded string-course & heavy dressed plinth baseboard (y=26..31)
    cv.hline(0, 47, 26, c_hi0)
    cv.hline(0, 47, 27, c_deep)
    plinth_fams = {
        "p1": (c_mid2, c_mid0, c_lo, c_mortar),
        "p2": (c_mid1, c_lo, c_mortar, c_deep),
    }
    _draw_ashlar_courses(
        cv,
        [(28, 4, [(4, 16, "p1"), (20, 16, "p2"), (36, 16, "p1")])],
        c_deep,
        plinth_fams,
        seed=109,
    )
    cv.hline(0, 47, 31, c_deep)
    return cv.im


def gen_wall_oak_wainscot() -> Image.Image:
    """2. wall-oak-wainscot.png (48x32): Calm cream plaster upper + dark oak recessed wainscoting lower."""
    c_oak_deep = hx("#744e3c")
    c_oak_pan0 = hx("#7a543e")
    c_oak_pan1 = hx("#7e5536")
    c_oak_rail0 = hx("#95593f")
    c_oak_rail1 = hx("#9b6f44")
    c_oak_hi = hx("#b47a4c")

    c_plaster_sh = hx("#857466")
    c_plaster_lo = hx("#a98866")
    c_plaster_mid = hx("#ab9a78")
    c_plaster_hi = hx("#b8a49e")

    cv = Canvas(48, 32, c_plaster_mid)
    # Upper timber crown cornice (y=0..3)
    cv.hline(0, 47, 0, c_oak_pan1)
    cv.hline(0, 47, 1, c_oak_rail1)
    cv.hline(0, 47, 2, c_oak_deep)
    cv.hline(0, 47, 3, c_plaster_sh)

    # Warm parchment plaster upper wall (y=4..15) — calm Beodeul horizontal trowel texture
    cv.fill_rect(0, 4, 48, 12, c_plaster_mid)
    cv.hline(0, 47, 4, c_plaster_lo)
    cv.hline(0, 47, 15, c_plaster_hi)
    # Subtle horizontal plaster trowel whispers (seamless mod 48)
    for sx, sy, slen, sc in (
        (3, 6, 5, c_plaster_hi), (19, 7, 4, c_plaster_lo), (34, 6, 6, c_plaster_hi),
        (9, 9, 4, c_plaster_lo), (26, 10, 5, c_plaster_hi), (42, 9, 4, c_plaster_lo),
        (2, 12, 4, c_plaster_lo), (15, 13, 6, c_plaster_hi), (31, 12, 4, c_plaster_lo),
        (44, 13, 5, c_plaster_hi),
    ):
        for dx in range(slen):
            cv.set((sx + dx) % 48, sy, sc)

    # Molded oak chair-rail / dado cap (y=16..18)
    cv.hline(0, 47, 16, c_oak_hi)
    cv.hline(0, 47, 17, c_oak_rail1)
    cv.hline(0, 47, 18, c_oak_deep)

    # 6 recessed dark-oak wainscot panels (8px period -> 6 panels across 48px, y=19..29)
    cv.fill_rect(0, 19, 48, 11, c_oak_rail0)
    for p_idx in range(6):
        ox = p_idx * 8
        # Vertical stile highlight on left edge of stile
        cv.vline(ox, 19, 29, c_oak_rail1)
        cv.vline(ox + 1, 19, 29, c_oak_rail0)
        # Recessed panel box: x = ox+2 .. ox+6 (5px wide), y = 20..28 (9px tall)
        cv.hline(ox + 2, ox + 6, 20, c_oak_deep)
        cv.vline(ox + 2, 20, 28, c_oak_deep)
        cv.hline(ox + 3, ox + 6, 28, c_oak_rail1)
        cv.vline(ox + 6, 21, 28, c_oak_rail1)
        for py in range(21, 28):
            for px in range(ox + 3, ox + 6):
                grain = (py + p_idx * 2 + px) % 4
                c = c_oak_pan1 if grain in (0, 1) else c_oak_pan0
                if px == ox + 4 and py in (22, 25) and (p_idx % 2 == 0):
                    c = c_oak_rail0
                cv.set(px, py, c)
        cv.vline(ox + 7, 19, 29, c_oak_pan0)

    # Oak baseboard plinth (y=30..31)
    cv.hline(0, 47, 30, c_oak_rail1)
    for x in range(0, 48, 8):
        cv.set(x + 7, 30, c_oak_pan0)
    cv.hline(0, 47, 31, c_oak_deep)
    return cv.im


def gen_wall_greenhouse_brick() -> Image.Image:
    """3. wall-greenhouse-brick.png (48x32): Misty iron conservatory glass upper + terracotta brick dado."""
    c_iron_dk = hx("#414257")
    c_iron_md = hx("#4c4a5a")
    c_iron_hi = hx("#575a6c")

    c_glass_dk = hx("#3b4263")
    c_glass_lo = hx("#51597c")
    c_glass_md = hx("#546a88")
    c_glass_hi = hx("#6a7592")
    c_glass_gl = hx("#7088a0")
    c_sill_hi = hx("#7c7d88")

    c_mortar = hx("#6b2c2b")
    c_brick_dk = hx("#893437")
    c_brick_md = hx("#a8503e")
    c_brick_wm = hx("#ac5640")
    c_brick_hi = hx("#c47452")
    c_moss = hx("#566432")

    cv = Canvas(48, 32, c_glass_lo)
    # Iron conservatory eave cornice (y=0..2)
    cv.hline(0, 47, 0, c_iron_dk)
    cv.hline(0, 47, 1, c_iron_hi)
    cv.hline(0, 47, 2, c_iron_dk)

    # 6 iron-mullioned misty glass bays (8px wide each -> 6 across 48px, y=3..15)
    for bay in range(6):
        bx = bay * 8
        # Left vertical iron mullion (x=bx)
        cv.vline(bx, 3, 15, c_iron_dk)
        cv.vline(bx + 1, 3, 15, c_iron_md)
        # Subtle curved iron spandrel bracket at top corners of pane (y=3..4)
        for py in range(3, 16):
            for px in range(bx + 2, bx + 8):
                lx = px - (bx + 2)  # 0..5
                if py == 7:
                    # Horizontal iron transom bar across conservatory glazing
                    cv.set(px, py, c_iron_dk if lx in (0, 5) else c_iron_md)
                    continue
                if py == 3 and lx in (0, 5):
                    cv.set(px, py, c_iron_dk)
                    continue
                if py in (3, 8):
                    cv.set(px, py, c_glass_dk)
                    continue
                # Calm diagonal misty glass sheen
                diag = lx + py + (bay % 2) * 2
                if diag in (10, 11):
                    c = c_glass_gl if diag == 10 else c_glass_hi
                elif diag in (15, 16):
                    c = c_glass_hi
                elif py >= 13:
                    c = c_glass_md
                else:
                    c = c_glass_lo if ((lx + py + bay) % 5 != 0) else c_glass_md
                cv.set(px, py, c)

    # Weathered stone/iron conservatory sill (y=16..17)
    cv.hline(0, 47, 16, c_sill_hi)
    for x in range(0, 48, 8):
        cv.set(x, 16, c_iron_hi)
    cv.hline(0, 47, 17, c_iron_dk)

    # Weathered terracotta/red-brown brick dado (y=18..31)
    cv.fill_rect(0, 18, 48, 14, c_mortar)
    brick_rows = [
        (18, 3, 0),
        (22, 3, 4),
        (26, 3, 2),
    ]
    for r_i, (ry, rh, x_off) in enumerate(brick_rows):
        for b_i in range(6):
            bx0 = x_off + b_i * 8
            fam = (r_i + b_i) % 3
            top_c = c_brick_hi if fam == 0 else (c_brick_wm if fam == 1 else c_brick_md)
            mid_c = c_brick_md if fam in (0, 1) else c_brick_dk
            bot_c = c_brick_dk
            for dy in range(rh):
                for dx in range(7):
                    xp = (bx0 + dx) % 48
                    if dy == 0 and dx < 6:
                        c = top_c
                    elif dy == rh - 1 or dx == 6:
                        c = bot_c
                    else:
                        c = mid_c
                    cv.set(xp, ry + dy, c)
        # Subtle damp greenhouse moss hint in mortar joint
        for mx in range(x_off + 3, 48, 16):
            if (mx + r_i) % 2 == 0:
                cv.set(mx % 48, ry + rh, c_moss)

    # Grounded brick plinth course (y=30..31)
    for x in range(48):
        cv.set(x, 30, c_brick_dk if (x % 6 != 5) else c_mortar)
        cv.set(x, 31, c_mortar if (x % 12 != 7) else c_moss)
    return cv.im


def gen_wall_shop_plaster() -> Image.Image:
    """4. wall-shop-plaster.png (48x32): Warm Hogsmeade shop cream/sage plaster + muted timber dado."""
    c_wood_dk = hx("#7e5c44")
    c_wood_lo = hx("#8d6b4f")
    c_wood_wm = hx("#9b6f44")
    c_wood_md = hx("#9c7a5a")
    c_wood_hi = hx("#a98866")
    c_rail_hi = hx("#b89a78")

    c_sage_lo = hx("#9c9a82")
    c_sage_tn = hx("#7ea67e")
    c_plaster_wm = hx("#ab9a78")
    c_plaster_md = hx("#b0aaa6")
    c_plaster_hi = hx("#bab8a0")

    cv = Canvas(48, 32, c_plaster_hi)
    # Warm timber shop cornice (y=0..3)
    cv.hline(0, 47, 0, c_wood_lo)
    cv.hline(0, 47, 1, c_wood_hi)
    cv.hline(0, 47, 2, c_wood_dk)
    cv.hline(0, 47, 3, c_sage_lo)

    # Calm sage-tinted limewash plaster upper row (y=4..15) — smooth Beodeul plaster weave
    cv.fill_rect(0, 4, 48, 12, c_plaster_hi)
    cv.hline(0, 47, 4, c_plaster_md)
    # Soft horizontal sage/cream limewash trowel strokes (seamless mod 48, zero speckle noise)
    for sx, sy, slen, sc in (
        (1, 5, 6, c_sage_lo), (14, 5, 5, c_plaster_md), (28, 5, 6, c_sage_lo), (41, 5, 5, c_plaster_md),
        (5, 7, 5, c_plaster_md), (19, 7, 4, c_sage_tn), (33, 7, 5, c_plaster_wm),
        (0, 9, 4, c_plaster_wm), (11, 9, 5, c_plaster_md), (24, 9, 4, c_sage_lo), (38, 9, 5, c_plaster_md),
        (6, 11, 4, c_sage_tn), (17, 11, 5, c_plaster_md), (30, 11, 4, c_sage_lo), (43, 11, 4, c_plaster_wm),
        (3, 13, 5, c_plaster_md), (21, 13, 6, c_plaster_md), (35, 13, 5, c_sage_lo),
    ):
        for dx in range(slen):
            cv.set((sx + dx) % 48, sy, sc)

    # Molded warm timber dado rail (y=16..18)
    cv.hline(0, 47, 16, c_rail_hi)
    cv.hline(0, 47, 17, c_wood_md)
    cv.hline(0, 47, 18, c_wood_dk)

    # Vertical tongue-and-groove shop timber wainscoting (8 boards of 6px across 48px, y=19..29)
    for b_idx in range(8):
        bx = b_idx * 6
        alt = b_idx % 2
        for y in range(19, 30):
            # Groove at bx
            cv.set(bx, y, c_wood_dk)
            # Left bevel highlight at bx+1
            cv.set(bx + 1, y, c_wood_hi if y < 29 else c_wood_md)
            for dx in range(2, 5):
                n = hash2d(bx + dx, y, 409) % 9
                if n == 0:
                    c = c_wood_wm
                elif n in (1, 2) or alt == 1:
                    c = c_wood_lo if (n == 1 and alt == 1) else c_wood_md
                else:
                    c = c_wood_hi if n == 3 else c_wood_md
                cv.set(bx + dx, y, c)
            # Right subtle shadow before groove
            cv.set(bx + 5, y, c_wood_lo)
        # Subtle brass/wooden peg dot near top & bottom of each plank
        cv.set(bx + 3, 20, c_wood_dk)
        cv.set(bx + 3, 28, c_wood_dk)

    # Timber plinth baseboard (y=30..31)
    cv.hline(0, 47, 30, c_wood_hi)
    cv.hline(0, 47, 31, c_wood_dk)
    return cv.im


def gen_wall_dungeon_slate() -> Image.Image:
    """5. wall-dungeon-slate.png (48x32): Deep blue-grey damp dressed dungeon stone + subtle moss."""
    c_deep = hx("#201e30")
    c_mortar = hx("#2a2838")
    c_moss_dk = hx("#232a1c")
    c_moss_md = hx("#3a4526")
    c_slate_dk = hx("#2a2c4a")
    c_slate_lo = hx("#3a3848")
    c_slate_md0 = hx("#3b4263")
    c_slate_md1 = hx("#414257")
    c_slate_hi0 = hx("#4c4a5a")
    c_slate_hi1 = hx("#51597c")
    c_slate_spec = hx("#546a88")

    cv = Canvas(48, 32, c_mortar)
    # Heavy dungeon corbel cornice (y=0..3)
    cv.hline(0, 47, 0, c_deep)
    cv.hline(0, 47, 1, c_slate_hi1)
    for x in range(0, 48, 8):
        cv.set(x, 1, c_slate_md1)
        cv.set(x + 4, 2, c_deep)
    cv.hline(0, 47, 2, c_slate_md0)
    cv.hline(0, 47, 3, c_deep)

    fams = {
        "a": (c_slate_hi1, c_slate_md0, c_slate_md1, c_slate_dk),
        "b": (c_slate_spec, c_slate_hi0, c_slate_md1, c_slate_lo),
        "c": (c_slate_hi0, c_slate_md1, c_slate_lo, c_slate_dk),
    }
    courses = [
        (4, 6, [(0, 16, "a"), (16, 11, "c"), (27, 11, "b"), (38, 10, "a")]),
        (10, 6, [(7, 13, "c"), (20, 14, "a"), (34, 14, "b")]),
        (16, 5, [(3, 12, "b"), (15, 13, "c"), (28, 10, "a"), (38, 13, "c")]),
        (21, 6, [(9, 14, "a"), (23, 12, "c"), (35, 13, "b"), (0, 9, "c")]),
    ]
    _draw_ashlar_courses(cv, courses, c_deep, fams, seed=505)

    # Subtle damp moss hints nestled in mortar joints (never gaudy)
    moss_pts = [
        (5, 9, c_moss_dk), (6, 9, c_moss_md),
        (26, 9, c_moss_dk),
        (19, 15, c_moss_md), (20, 15, c_moss_dk),
        (37, 20, c_moss_dk), (38, 20, c_moss_md),
        (11, 26, c_moss_md), (12, 26, c_moss_dk),
        (33, 26, c_moss_dk), (34, 26, c_moss_md),
    ]
    for mx, my, mc in moss_pts:
        cv.set(mx % 48, my, mc)

    # Damp dungeon plinth ledge (y=27..31)
    cv.hline(0, 47, 27, c_slate_hi1)
    for x in range(48):
        if x % 12 == 0:
            cv.set(x, 27, c_moss_md)
        cv.set(x, 28, c_slate_md0 if (x % 12 != 11) else c_deep)
        cv.set(x, 29, c_slate_dk if (x % 8 != 3) else c_moss_dk)
        cv.set(x, 30, c_mortar if (x % 9 != 4) else c_moss_dk)
        cv.set(x, 31, c_deep)
    return cv.im


def gen_wall_infirmary_lime() -> Image.Image:
    """6. wall-infirmary-lime.png (48x32): Pale limestone plaster upper + light dressed ashlar dado."""
    c_deep = hx("#8d8894")
    c_mortar = hx("#969199")
    c_dado_lo = hx("#a09ba1")
    c_dado_md = hx("#b0aaa6")
    c_dado_wm = hx("#b2aca8")
    c_dado_hi = hx("#c4b8ac")
    c_lime_lo = hx("#cdc8ba")
    c_lime_md = hx("#d0ccd4")
    c_lime_wm = hx("#dcd4c4")
    c_lime_hi = hx("#e6e2d0")

    cv = Canvas(48, 32, c_lime_wm)
    # Clean Hospital Wing / Astronomy limestone cornice (y=0..3)
    cv.hline(0, 47, 0, c_dado_md)
    cv.hline(0, 47, 1, c_lime_hi)
    cv.hline(0, 47, 2, c_dado_hi)
    cv.hline(0, 47, 3, c_mortar)

    # Pale calm lime plaster upper wall (y=4..16) — smooth serene plaster
    cv.fill_rect(0, 4, 48, 13, c_lime_wm)
    cv.hline(0, 47, 4, c_lime_lo)
    cv.hline(0, 47, 16, c_lime_hi)
    for sx, sy, slen, sc in (
        (2, 6, 6, c_lime_hi), (17, 6, 5, c_lime_md), (32, 6, 6, c_lime_hi),
        (8, 8, 5, c_lime_lo), (23, 9, 6, c_lime_hi), (40, 8, 5, c_lime_md),
        (4, 11, 5, c_lime_md), (19, 12, 4, c_lime_lo), (35, 11, 6, c_lime_hi),
        (11, 14, 6, c_lime_hi), (28, 14, 5, c_lime_md), (44, 14, 5, c_lime_hi),
    ):
        for dx in range(slen):
            cv.set((sx + dx) % 48, sy, sc)

    # Dressed limestone string-course rail (y=17..18)
    cv.hline(0, 47, 17, c_lime_hi)
    cv.hline(0, 47, 18, c_deep)

    # Light dressed ashlar lower dado (y=19..29)
    fams = {
        "a": (c_lime_lo, c_dado_hi, c_dado_wm, c_dado_md),
        "b": (c_lime_lo, c_dado_wm, c_dado_md, c_dado_lo),
    }
    courses = [
        (19, 5, [(0, 12, "a"), (12, 12, "b"), (24, 12, "a"), (36, 12, "b")]),
        (24, 6, [(6, 12, "b"), (18, 12, "a"), (30, 12, "b"), (42, 12, "a")]),
    ]
    _draw_ashlar_courses(cv, courses, c_mortar, fams, seed=611)

    # Clean stone plinth base (y=30..31)
    cv.hline(0, 47, 30, c_dado_hi)
    cv.hline(0, 47, 31, c_deep)
    return cv.im


def _make_9patch_edge(
    c_rim: RGBA,
    c_sh: RGBA,
    c_mid: RGBA,
    c_body: RGBA,
    c_hi: RGBA,
    c_acc: RGBA,
    mode: str,
) -> Image.Image:
    """Author exact 48x48 Beodeul 9-patch wall-top border matching `bake.py:edge_cell`.

    Geometry contract:
      - Outer 8px ring (x<8 or x>=40 or y<8 or y>=40): alpha=0
      - Center 16x16 (16<=x<32 and 16<=y<32): alpha=0
      - 8px masonry/timber ring (8..40 minus 16..32): alpha=255
        - Corner posts: (8..16,8..16), (32..40,8..16), (8..16,32..40), (32..40,32..40)
        - North band: (16..32, 8..16)
        - South band: (16..32, 32..40)
        - West band:  (8..16, 16..32)
        - East band:  (32..40, 16..32)
    """
    cv = Canvas(48, 48, TRANSPARENT)

    def draw_post(ox: int, oy: int) -> None:
        for dy in range(8):
            for dx in range(8):
                if dy == 0 or dx == 0:
                    c = c_hi if (dx < 7 and dy < 7) else c_sh
                elif dy == 7 or dx == 7:
                    c = c_rim
                elif dy == 1 or dx == 1:
                    c = c_hi if (dx + dy < 8) else c_body
                elif dy == 6 or dx == 6:
                    c = c_sh
                else:
                    # Inner 4x4 cap (dx=2..5, dy=2..5)
                    if mode == "oak" and dx in (3, 4) and dy in (3, 4):
                        c = c_rim if (dx == 3 and dy == 3) else c_acc
                    elif dx == 2 or dy == 2:
                        c = c_body
                    elif dx == 5 or dy == 5:
                        c = c_mid
                    else:
                        c = c_acc if (dx == 3 and dy == 3) else c_body
                cv.set(ox + dx, oy + dy, c)

    for px_o, py_o in ((8, 8), (32, 8), (8, 32), (32, 32)):
        draw_post(px_o, py_o)

    # North band (16..32, 8..16) & South band (16..32, 32..40)
    for x in range(16, 32):
        lx = x - 16  # 0..15 seamless period
        if mode == "oak":
            joint = lx in (0, 8)
            peg = lx in (2, 10)
            # North band
            cv.set(x, 8, c_rim)
            cv.set(x, 9, c_sh if joint else c_hi)
            cv.set(x, 10, c_sh if joint else c_body)
            cv.set(x, 11, c_sh if joint else (c_acc if peg else c_body))
            cv.set(x, 12, c_sh if joint else (c_mid if (lx in (5, 6, 13, 14)) else c_body))
            cv.set(x, 13, c_sh if joint else c_mid)
            cv.set(x, 14, c_sh)
            cv.set(x, 15, c_rim)
            # South band
            cv.set(x, 32, c_sh)
            cv.set(x, 33, c_sh if joint else c_hi)
            cv.set(x, 34, c_sh if joint else c_body)
            cv.set(x, 35, c_sh if joint else (c_acc if peg else c_mid))
            cv.set(x, 36, c_sh if joint else c_mid)
            cv.set(x, 37, c_sh if joint else c_sh)
            cv.set(x, 38, c_sh)
            cv.set(x, 39, c_rim)
        else:
            # Stone / Dungeon dressed blocks along 16px span (joints at lx=0, 6, 11)
            j_top = lx in (0, 6, 11)
            j_bot = lx in (3, 9, 14)
            # North band
            cv.set(x, 8, c_rim)
            cv.set(x, 9, c_sh if j_top else c_hi)
            cv.set(x, 10, c_sh if j_top else c_body)
            cv.set(x, 11, c_sh if j_top else c_mid)
            cv.set(x, 12, c_acc if (mode == "dungeon" and lx in (6, 14)) else c_sh)
            cv.set(x, 13, c_sh if j_bot else c_hi)
            cv.set(x, 14, c_sh if j_bot else c_mid)
            cv.set(x, 15, c_rim)
            # South band
            cv.set(x, 32, c_sh)
            cv.set(x, 33, c_sh if j_top else c_hi)
            cv.set(x, 34, c_sh if j_top else c_body)
            cv.set(x, 35, c_sh if j_top else c_mid)
            cv.set(x, 36, c_acc if (mode == "dungeon" and lx in (0, 11)) else c_sh)
            cv.set(x, 37, c_sh if j_bot else c_body)
            cv.set(x, 38, c_sh)
            cv.set(x, 39, c_rim)

    # West band (8..16, 16..32) & East band (32..40, 16..32)
    for y in range(16, 32):
        ly = y - 16  # 0..15 seamless period
        if mode == "oak":
            joint = ly in (0, 8)
            peg = ly in (2, 10)
            # West band
            cv.set(8, y, c_rim)
            cv.set(9, y, c_sh if joint else c_hi)
            cv.set(10, y, c_sh if joint else c_body)
            cv.set(11, y, c_sh if joint else (c_acc if peg else c_body))
            cv.set(12, y, c_sh if joint else (c_mid if ly in (4, 5, 12, 13) else c_body))
            cv.set(13, y, c_sh if joint else c_mid)
            cv.set(14, y, c_sh)
            cv.set(15, y, c_rim)
            # East band
            cv.set(32, y, c_sh)
            cv.set(33, y, c_sh if joint else c_hi)
            cv.set(34, y, c_sh if joint else c_body)
            cv.set(35, y, c_sh if joint else (c_acc if peg else c_mid))
            cv.set(36, y, c_sh if joint else c_mid)
            cv.set(37, y, c_sh if joint else c_sh)
            cv.set(38, y, c_sh)
            cv.set(39, y, c_rim)
        else:
            j_l = ly in (0, 6, 11)
            j_r = ly in (3, 9, 14)
            # West band
            cv.set(8, y, c_rim)
            cv.set(9, y, c_sh if j_l else c_hi)
            cv.set(10, y, c_sh if j_l else c_body)
            cv.set(11, y, c_sh if j_l else c_mid)
            cv.set(12, y, c_acc if (mode == "dungeon" and ly in (6, 14)) else c_sh)
            cv.set(13, y, c_sh if j_r else c_hi)
            cv.set(14, y, c_sh if j_r else c_mid)
            cv.set(15, y, c_rim)
            # East band
            cv.set(32, y, c_sh)
            cv.set(33, y, c_sh if j_l else c_hi)
            cv.set(34, y, c_sh if j_l else c_body)
            cv.set(35, y, c_sh if j_l else c_mid)
            cv.set(36, y, c_acc if (mode == "dungeon" and ly in (0, 11)) else c_sh)
            cv.set(37, y, c_sh if j_r else c_body)
            cv.set(38, y, c_sh)
            cv.set(39, y, c_rim)

    return cv.im


def gen_edge_stone() -> Image.Image:
    """7. edge-stone.png (48x48): Dark dressed castle stone wall-top cap (tarmac/stone dark tones)."""
    return _make_9patch_edge(
        c_rim=hx("#1a1226"),
        c_sh=hx("#2a2838"),
        c_mid=hx("#434151"),
        c_body=hx("#565464"),
        c_hi=hx("#6d6363"),
        c_acc=hx("#928484"),
        mode="stone",
    )


def gen_edge_oak() -> Image.Image:
    """8. edge-oak.png (48x48): Dark aged oak timber wall-top beam cap (darkwood/wood dark tones)."""
    return _make_9patch_edge(
        c_rim=hx("#140c14"),
        c_sh=hx("#22141c"),
        c_mid=hx("#331e22"),
        c_body=hx("#462a28"),
        c_hi=hx("#5c3a30"),
        c_acc=hx("#9b6f44"),
        mode="oak",
    )


def gen_edge_dungeon() -> Image.Image:
    """9. edge-dungeon.png (48x48): Deep slate/basalt dungeon wall-top cap (kawara/slate dark tones)."""
    return _make_9patch_edge(
        c_rim=hx("#14121f"),
        c_sh=hx("#1b1a33"),
        c_mid=hx("#2a2c4a"),
        c_body=hx("#3b4263"),
        c_hi=hx("#51597c"),
        c_acc=hx("#232a1c"),
        mode="dungeon",
    )


def build_walls_and_edges() -> list[tuple[str, tuple[int, int], str]]:
    items = [
        ("wall-castle-stone.png", (48, 32), "wall", gen_wall_castle_stone()),
        ("wall-oak-wainscot.png", (48, 32), "wall", gen_wall_oak_wainscot()),
        ("wall-greenhouse-brick.png", (48, 32), "wall", gen_wall_greenhouse_brick()),
        ("wall-shop-plaster.png", (48, 32), "wall", gen_wall_shop_plaster()),
        ("wall-dungeon-slate.png", (48, 32), "wall", gen_wall_dungeon_slate()),
        ("wall-infirmary-lime.png", (48, 32), "wall", gen_wall_infirmary_lime()),
        ("edge-stone.png", (48, 48), "edge", gen_edge_stone()),
        ("edge-oak.png", (48, 48), "edge", gen_edge_oak()),
        ("edge-dungeon.png", (48, 48), "edge", gen_edge_dungeon()),
    ]
    out: list[tuple[str, tuple[int, int], str]] = []
    for fname, sz, grp, im in items:
        save_png(im, fname)
        out.append((fname, sz, grp))
    return out
