#!/usr/bin/env python3
"""beodeul_city forest ecosystem micro-batch bd_eco_b30 (4 fungi sprites).

1-shot OPRN v5 + Derek Yu v3.1 craft mode:
- Locked 24-color oak ecosystem palette (pv=0, av=0, #000000=0).
- Hand-sculpted 3/4 multi-lobed volumes & stepped 2-5px tufts (zero blob() radial rings).
- Selective outlining (sunlit top-left crowns free of dark borders; darkest tones reserved
  for bottom-right overhangs, inter-lobe crevices, and grounded contact shadows).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/bd_eco_b30/pieces"
)


def paint_moss_tuft(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, contact: bool = True) -> None:
    """Sculpt a stepped 2-4px Keyaki-style 3/4 moss tuft lit from 45-deg top-left (no outline ring)."""
    # Stepped organic silhouette rows (wider middle, notched upper lobes)
    for dy in range(h):
        inset_l = 1 if dy in (0, h - 1) else 0
        inset_r = 2 if dy == 0 else (1 if dy == h - 1 else 0)
        for dx in range(inset_l, max(inset_l + 1, w - inset_r)):
            px, py = x + dx, y + dy
            # 3-4 distinct contiguous stepped tone zones (45-deg top-left light)
            if dy <= 1 and dx < max(3, w // 2):
                tone = 5 if (dx >= 1 and dy == 0 and w >= 5) else 4
            elif dy < h - 1 and dx < w - 2:
                tone = 4 if (dx + dy < (w + h) // 2 - 1) else 3
            elif dy == h - 1 and dx >= w // 2:
                tone = 1
            else:
                tone = 2
            c.P(px, py, "moss", tone)
    # Extra 2x2 bright leaf notch on top-left crest
    if w >= 5 and h >= 3:
        c.R(x + 1, y, 2, 2, "moss", 5)
        c.R(x + w - 3, y + h - 2, 2, 2, "moss", 1)
    if contact:
        # Subtle 1px lower-right contact shadow on transparent pixels only
        for dx in range(max(1, w // 3), w):
            px, py = x + dx, y + h
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                c.P(px, py, "moss", 0)


def paint_chanterelle(
    c: MaterialCanvas,
    cx: int,
    ty: int,
    cw: int,
    ch: int,
    sh: int,
    *,
    crevice_top: bool = False,
) -> None:
    """Sculpt one 3/4 wavy golden trumpet chanterelle (concave top plane + decurrent fluted stalk)."""
    x0 = cx - cw // 2
    if crevice_top:
        # Deep inter-lobe shadow pocket on already-painted background behind sunlit rim
        for dx in range(1, cw - 1):
            if c.on(x0 + dx, ty - 1):
                c.P(x0 + dx, ty - 1, "bark", 0)

    # 1) Wavy 3/4 funnel cap top plane (35-45% top surface with central funnel dip)
    for dy in range(ch):
        # Wavy trumpet width: wide fluted rim at dy=1..ch-2, notched top & bottom
        in_l = 2 if dy == 0 else (1 if dy == ch - 1 else 0)
        in_r = 2 if dy == 0 else (1 if dy == ch - 1 else 0)
        for dx in range(in_l, cw - in_r):
            px, py = x0 + dx, ty + dy
            # Concave inner trumpet depression
            in_hollow = (1 <= dy <= max(1, ch - 3)) and (cw // 2 - 1 <= dx <= cw // 2 + 1) and cw >= 7
            if in_hollow:
                c.P(px, py, "fungi", 1)
            elif dy <= 1 and dx <= cw // 2:
                # Sunlit top-left ruffled lobe (zero dark outline!)
                c.P(px, py, "fungi", 3)
            elif dy < ch - 1 and dx < cw - 2:
                c.P(px, py, "fungi", 2)
            elif dx >= cw - 2 and dy >= ch // 2:
                # Shaded lower-right overhang lip
                c.P(px, py, "fungi", 0)
            else:
                c.P(px, py, "fungi", 1)

    # Accentuate wavy 2px sunlit lobes on upper-left & mid-front rim
    if cw >= 8:
        c.R(x0 + 1, ty + 1, 3, 2, "fungi", 3)
        c.R(x0 + 3, ty + ch - 2, 2, 1, "fungi", 3)
        # Fluted gill notches under front rim
        c.P(x0 + cw - 3, ty + ch - 1, "fungi", 0)

    # 2) Tapered decurrent fluted stalk (3-5px chunky width)
    sw_top = max(3, cw // 2 + (1 if cw >= 9 else 0))
    sx0 = cx - sw_top // 2
    for sy in range(sh):
        taper = 1 if (sy >= sh - 2 and sw_top >= 4) else 0
        w_row = max(2, sw_top - taper)
        rx0 = sx0 + (taper // 2)
        for dx in range(w_row):
            px, py = rx0 + dx, ty + ch + sy
            if sy == 0 and dx >= w_row // 2:
                # Under-cap gill crease
                c.P(px, py, "fungi", 0)
            elif dx == 0:
                c.P(px, py, "fungi", 3 if sy >= 1 else 2)
            elif dx < w_row - 1:
                # Decurrent gill ridge step
                c.P(px, py, "fungi", 2 if (dx == 1 and w_row >= 4) else 1)
            else:
                c.P(px, py, "fungi", 0)

    # Subtle 1-2px lower-right contact shadow for walkable decal blending
    by = ty + ch + sh
    for dx in range(0, 3):
        px = cx + dx
        if 0 <= px < c.w and 0 <= by < c.h and not c.on(px, by):
            c.P(px, by, "moss", 0)


def gen_chanterelle() -> None:
    """bd-eco-fungi-chanterelle (32x32, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, PaletteRamps.from_json(PALETTE_PATH))

    # Back moss cushions & tiny fallen oak bark chip
    paint_moss_tuft(c, 4, 6, 8, 5, contact=False)
    paint_moss_tuft(c, 17, 5, 9, 5, contact=False)
    c.R(13, 8, 3, 2, "bark", 2)
    c.R(14, 9, 2, 1, "bark", 1)

    # Back tier chanterelles (higher Y)
    paint_chanterelle(c, 10, 4, 10, 5, 5, crevice_top=False)
    paint_chanterelle(c, 22, 6, 9, 5, 4, crevice_top=False)

    # Mid moss tufts weaving through colony
    paint_moss_tuft(c, 2, 17, 8, 5, contact=True)
    paint_moss_tuft(c, 22, 19, 8, 5, contact=True)

    # Mid tier chanterelles overlapping lower in 3/4 depth
    paint_chanterelle(c, 6, 12, 8, 4, 4, crevice_top=True)
    paint_chanterelle(c, 16, 12, 11, 6, 5, crevice_top=True)
    paint_chanterelle(c, 25, 14, 7, 4, 4, crevice_top=True)

    # Foreground moss cushions & young foreground chanterelle sprouts
    paint_moss_tuft(c, 6, 24, 9, 4, contact=True)
    paint_moss_tuft(c, 16, 24, 9, 4, contact=True)
    paint_chanterelle(c, 10, 20, 7, 4, 3, crevice_top=True)
    paint_chanterelle(c, 21, 21, 6, 3, 3, crevice_top=True)

    # Chunky fallen twig accent at bottom-left
    c.R(3, 24, 3, 2, "bark", 2)
    c.R(4, 25, 3, 1, "bark", 0)

    c.save(OUT_DIR / "bd-eco-fungi-chanterelle.png")


def gen_bolete_pair() -> None:
    """bd-eco-fungi-bolete-pair (16x16, formClass=B, decal=False)."""
    c = MaterialCanvas(16, 16, PaletteRamps.from_json(PALETTE_PATH))

    # ── 1) Stout King Bolete (back-left, x=1..11, y=1..13) ──
    # Plump bun-shaped 3/4 cap (w=11, h=6, y=1..6) — sunlit top-left has ZERO dark outline
    cap_rows = [
        (3, 8),   # y=1: x=3..8
        (2, 10),  # y=2: x=2..10
        (1, 11),  # y=3: x=1..11
        (1, 11),  # y=4: x=1..11
        (1, 11),  # y=5: x=1..11
        (2, 10),  # y=6: x=2..10 (pore/overhang rim)
    ]
    for dy, (x_start, x_end) in enumerate(cap_rows):
        py = 1 + dy
        for px in range(x_start, x_end + 1):
            if dy <= 1 and px <= 6:
                # Sunlit golden-amber crown plane
                c.P(px, py, "fungi", 2)
            elif dy <= 3 and px <= 8:
                # Broad tawny-brown 3/4 top plane
                c.P(px, py, "bark", 3)
            elif dy <= 4 and px <= 5:
                # Warm copper-chestnut front-left slope
                c.P(px, py, "fungi", 1)
            elif dy <= 4 and px <= 9:
                c.P(px, py, "bark", 2)
            elif dy == 5 and 3 <= px <= 6:
                # Creamy yellow bolete sponge-pore peek under front-left lip!
                c.P(px, py, "fungi", 3 if px <= 4 else 2)
            elif px >= 10 or dy == 5:
                c.P(px, py, "bark", 1)
            else:
                c.P(px, py, "bark", 2)
    # Deep lower-right overhang corner
    c.R(9, 5, 3, 1, "bark", 1)
    c.R(8, 6, 3, 1, "bark", 0)

    # Bulbous stout cream-parchment stalk (x=3..8, y=7..12)
    for py in range(7, 13):
        x_l = 3 if py >= 8 else 4
        x_r = 8
        for px in range(x_l, x_r + 1):
            if py == 7:
                # Under-cap lip shadow
                c.P(px, py, "stone", 2 if px <= 5 else 1)
            elif px <= x_l + 1:
                c.P(px, py, "fungi" if px == x_l and py <= 10 else "stone", 3 if px == x_l and py <= 10 else 4)
            elif px <= 6:
                c.P(px, py, "stone", 2)
            else:
                c.P(px, py, "bark", 1 if px == 7 else 0)

    # Small mossy cushion tucked at lower-left base (x=1..4, y=11..13)
    c.R(1, 11, 2, 2, "moss", 4)
    c.P(2, 11, "moss", 5)
    c.R(2, 12, 3, 2, "moss", 3)
    c.R(3, 13, 2, 1, "moss", 1)

    # ── 2) Plump Companion Bolete (front-right, overlapping lower! x=8..14, y=6..13) ──
    # Crisp dark inter-lobe separation pocket behind front-right bolete
    c.VL(7, 7, 6, "bark", 0)
    c.P(8, 6, "bark", 0)

    sm_cap = [
        (9, 13),  # y=6
        (8, 14),  # y=7
        (8, 14),  # y=8
        (8, 14),  # y=9
    ]
    for dy, (xs, xe) in enumerate(sm_cap):
        py = 6 + dy
        for px in range(xs, xe + 1):
            if dy <= 1 and px <= 11:
                c.P(px, py, "fungi", 2 if (dy == 0 or px <= 10) else 1)
            elif dy <= 2 and px <= 12:
                c.P(px, py, "bark", 3 if dy == 1 else 2)
            elif dy == 3 and 9 <= px <= 11:
                # Front pore rim
                c.P(px, py, "stone", 4)
            else:
                c.P(px, py, "bark", 1 if dy < 3 else 0)

    # Stout little front-right stalk (x=9..13, y=10..13)
    for py in range(10, 14):
        for px in range(9, 14):
            if py == 13 and px in (9, 13):
                continue
            if px <= 10:
                c.P(px, py, "fungi" if px == 9 and py <= 11 else "stone", 3 if px == 9 and py <= 11 else 4)
            elif px == 11:
                c.P(px, py, "stone", 2)
            else:
                c.P(px, py, "bark", 1 if px == 12 else 0)

    # ── 3) Opaque 2px Grounded Contact Shadow (decal=False) ──
    c.foot_shadow(2, 13, 7, h=2, mat="moss", t=0)
    c.foot_shadow(8, 13, 6, h=2, mat="bark", t=0)

    c.save(OUT_DIR / "bd-eco-fungi-bolete-pair.png")


def paint_violet_mushroom(
    c: MaterialCanvas,
    cx: int,
    ty: int,
    cw: int,
    ch: int,
    sh: int,
    *,
    dew: bool = False,
    crevice: bool = False,
) -> None:
    """Sculpt a chunky 3/4 amethyst-violet forest mushroom (periwinkle-lit dome + club stalk)."""
    x0 = cx - cw // 2
    cap_coords: list[tuple[int, int]] = []

    # 1) Plump rounded-conical 3/4 violet cap (no dark outline on sunlit top-left!)
    for dy in range(ch):
        if dy == 0:
            in_s = 2
        elif dy in (1, ch - 1):
            in_s = 1
        else:
            in_s = 0
        for dx in range(in_s, cw - in_s):
            px, py = x0 + dx, ty + dy
            cap_coords.append((px, py))
            if dy <= 1 and dx <= cw // 2:
                c.P(px, py, "water", 2)
            elif dy <= ch - 2 and dx <= cw // 2:
                c.P(px, py, "bloom", 2)
            elif dy == ch - 1 and dx >= cw // 2:
                c.P(px, py, "bloom", 0)
            elif dx == cw - in_s - 1 and dy >= 2:
                c.P(px, py, "bloom", 0)
            else:
                c.P(px, py, "bloom", 1)

    if dew and cw >= 8:
        c.R(x0 + 2, ty + 1, 2, 1, "bloom", 3)

    # Contoured 1px inter-lobe shadow ONLY on already-opaque background pixels hugging top/left edge
    if crevice:
        cap_set = set(cap_coords)
        for px, py in cap_coords:
            if (px, py - 1) not in cap_set and c.on(px, py - 1):
                c.P(px, py - 1, "bloom", 0)
            if (px - 1, py) not in cap_set and c.on(px - 1, py):
                c.P(px - 1, py, "bloom", 0)

    # 2) Chunky 3-4px pale lavender-cream club stalk
    sw = 4 if cw >= 9 else 3
    sx0 = cx - sw // 2
    for sy in range(sh):
        for dx in range(sw):
            px, py = sx0 + dx, ty + ch + sy
            if sy == 0:
                c.P(px, py, "bloom", 2 if dx == 0 else (1 if dx < sw - 1 else 0))
            elif dx == 0:
                c.P(px, py, "stone", 4)
            elif dx < sw - 1:
                c.P(px, py, "bloom", 2)
            else:
                c.P(px, py, "bloom", 1)


def gen_violet_cluster() -> None:
    """bd-eco-fungi-violet-cluster (32x16, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 16, PaletteRamps.from_json(PALETTE_PATH))

    # Continuous back moss bed so no interior transparency pinholes form behind stalks
    c.R(9, 5, 15, 4, "moss", 1)
    paint_moss_tuft(c, 2, 8, 9, 5, contact=False)
    paint_moss_tuft(c, 9, 7, 13, 6, contact=False)
    paint_moss_tuft(c, 21, 8, 9, 5, contact=False)

    # Back & hero tall amethyst mushrooms (staggered Y-depth)
    paint_violet_mushroom(c, 21, 2, 9, 5, 5, dew=False, crevice=False)
    paint_violet_mushroom(c, 13, 1, 10, 5, 6, dew=True, crevice=True)

    # Mid-left & mid-right mushrooms overlapping lower
    paint_violet_mushroom(c, 7, 5, 8, 4, 4, dew=False, crevice=True)
    paint_violet_mushroom(c, 26, 6, 6, 4, 3, dew=False, crevice=True)

    # Foreground-center young button violet mushroom overlapping stalks in front
    paint_violet_mushroom(c, 17, 7, 7, 4, 3, dew=True, crevice=True)

    # Foreground stepped moss cushions cradling the stalks
    paint_moss_tuft(c, 9, 10, 6, 4, contact=False)
    paint_moss_tuft(c, 20, 10, 6, 4, contact=False)
    c.F(3, 9, 4, 3, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "moss", 3, s=17, scale=2, amt=0.35))

    # Opaque 2px grounded contact shadow across cluster footprint (decal=False)
    c.foot_shadow(3, 13, 26, h=2, mat="moss", t=0)
    c.foot_shadow(9, 14, 15, h=1, mat="moss", t=0)

    c.save(OUT_DIR / "bd-eco-fungi-violet-cluster.png")


def paint_puffball(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    pore: bool = True,
    crevice: bool = False,
) -> None:
    """Sculpt a chunky 3/4 cream-parchment puffball (flattened-dome top plane + pinched base)."""
    body_coords: list[tuple[int, int]] = []
    for dy in range(h):
        if dy == 0 or dy == h - 1:
            in_s = 1 if w <= 6 else 2
        elif dy == 1 or dy == h - 2:
            in_s = 1
        else:
            in_s = 0
        for dx in range(in_s, max(in_s + 1, w - in_s)):
            px, py = x + dx, y + dy
            body_coords.append((px, py))
            if dy <= max(1, h // 3) and dx <= w // 2:
                c.P(px, py, "fungi", 3)
            elif dy <= (h * 2) // 3 - 1 and dx < w - 2:
                c.P(px, py, "stone", 4)
            elif dy == h - 1 and dx >= w // 2:
                c.P(px, py, "stone", 0)
            elif dx >= w - 2 and dy >= h // 2:
                c.P(px, py, "stone", 1)
            else:
                c.P(px, py, "stone", 2)

    if crevice:
        bset = set(body_coords)
        for px, py in body_coords:
            if (px, py - 1) not in bset and c.on(px, py - 1):
                c.P(px, py - 1, "stone", 1)
            if (px - 1, py) not in bset and c.on(px - 1, py):
                c.P(px - 1, py, "stone", 1)

    if w >= 7 and h >= 7:
        c.R(x + 2, y + 1, 3, 2, "fungi", 3)
        c.R(x + 2, y + 3, 2, 2, "stone", 4)
        if pore:
            c.P(x + w // 2, y + 2, "bark", 2)
            c.P(x + w // 2 + 1, y + 2, "bark", 3)
        else:
            c.R(x + w // 2, y + 2, 2, 1, "stone", 2)

    for dx in range(w // 2, w - 1):
        px, py = x + dx, y + h
        if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
            c.P(px, py, "moss", 0)


def gen_puffball_patch() -> None:
    """bd-eco-fungi-puffball-patch (32x16, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 16, PaletteRamps.from_json(PALETTE_PATH))

    # Low back moss tufts on walkable grass
    paint_moss_tuft(c, 4, 3, 6, 4, contact=False)
    paint_moss_tuft(c, 16, 3, 5, 4, contact=False)

    # Back tier puffballs (y=1..9)
    paint_puffball(c, 8, 1, 9, 8, pore=True, crevice=False)
    paint_puffball(c, 19, 2, 8, 7, pore=False, crevice=False)

    # Mid-left & mid-right puffballs staggered lower (y=5..12)
    paint_puffball(c, 3, 5, 7, 7, pore=False, crevice=True)
    paint_puffball(c, 23, 6, 7, 6, pore=False, crevice=True)

    # Foreground low moss tufts & foreground puffballs overlapping lower (y=6..14)
    paint_moss_tuft(c, 2, 11, 6, 3, contact=True)
    paint_moss_tuft(c, 21, 11, 6, 3, contact=True)
    paint_puffball(c, 13, 6, 9, 8, pore=True, crevice=True)
    paint_puffball(c, 8, 9, 6, 5, pore=False, crevice=True)

    c.save(OUT_DIR / "bd-eco-fungi-puffball-patch.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "bd-eco-fungi-chanterelle.png": gen_chanterelle,
        "bd-eco-fungi-bolete-pair.png": gen_bolete_pair,
        "bd-eco-fungi-violet-cluster.png": gen_violet_cluster,
        "bd-eco-fungi-puffball-patch.png": gen_puffball_patch,
    }
    for _, builder in targets.items():
        builder()
    print(f"Generated {len(targets)} sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
