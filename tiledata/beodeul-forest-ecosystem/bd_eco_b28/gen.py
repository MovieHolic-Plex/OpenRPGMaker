#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b28 (4 sprites).

Generates ONLY the 4 target sprites in pieces/:
  - bd-eco-bush-holly-dense.png (32x32, 2x2, formClass=A, decal=False)
  - bd-eco-bush-low-spread.png  (32x16, 2x1, formClass=B, decal=False)
  - bd-eco-bramble-thorn-sm.png (32x32, 2x2, formClass=A, decal=False)
  - bd-eco-flora-bellflower.png (32x32, 2x2, formClass=C, decal=True)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b28/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Draw a chunky 2-7px stepped pixel pad with optional notched corners (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def tuft(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, tone: int, *, mat: str = "foliage") -> None:
    """Crisp diamond-stepped 4-8px keyaki leaf tuft cluster."""
    w, h = max(3, w), max(3, h)
    x0, y0 = cx - w // 2, cy - h // 2
    pad(c, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
    pad(c, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=15)


def carve_crevice(c: MaterialCanvas, x: int, y: int, w: int, h: int, tone: int = 1) -> None:
    """Paint an inter-lobe shadow crease only onto existing foliage pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = c.get(x + dx, y + dy)
            if cur is not None and cur[0] in ("foliage", "moss"):
                c.P(x + dx, y + dy, cur[0], min(cur[1], tone))


def holly_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    gloss_crown: bool = False,
    shaded: bool = False,
) -> None:
    """Sculpt one dense, serrated dark-leaf holly lobe (tones 0..4 dominant, glossy 5 catchlight)."""
    tw = max(4, int(round(rx * 0.82)))
    th = max(3, int(round(ry * 0.80)))

    # 1. Shaded bottom-right overhang & prickly holly leaf tips (tones 0..1)
    tuft(c, cx + rx // 2, cy + ry - 1, tw, th, 0)
    tuft(c, cx + rx - 1, cy + ry // 3, tw - 1, th, 0)
    tuft(c, cx - rx // 3, cy + ry - 1, tw, th - 1, 1)
    tuft(c, cx + rx - 1, cy - ry // 4, tw - 1, th - 1, 1)

    # 2. Deep evergreen mid-body leaf shelves (tones 1..2)
    t_lo = 1 if shaded else 2
    t_hi = 2 if shaded else 3
    tuft(c, cx - rx + 2, cy + ry // 3, tw, th, t_lo)
    tuft(c, cx + rx // 3, cy + ry // 4, tw, th, t_lo)
    tuft(c, cx, cy + 1, tw + 1, th, t_lo)

    # 3. Rich woodland dark-holly upper planes (tone 3) + serrated 2px spiky projections
    tuft(c, cx - rx + 2, cy - ry // 4, tw, th, t_hi)
    tuft(c, cx, cy - 1, tw + 1, th, t_hi)
    tuft(c, cx + rx // 3, cy - ry // 2, tw - 1, th - 1, t_hi)
    # Serrated prickly holly leaf points (2x2 / 3x2 stepped spikes, zero 1px dots)
    c.R(cx - rx, cy - 1, 2, 2, "foliage", t_hi)
    c.R(cx + rx - 1, cy + 1, 2, 2, "foliage", 1 if not shaded else 0)

    # 4. Sunlit 45-deg top-left glossy crown (sel-out: opens directly to sky in tone 4/5!)
    if not shaded:
        pad(c, cx - rx // 2 - 2, cy - ry, tw - 1, max(3, th - 1), "foliage", 4, notch=10)
        pad(c, cx - rx + 1, cy - ry // 2 - 1, max(3, tw - 2), 3, "foliage", 4, notch=8)
        if gloss_crown:
            c.R(cx - rx // 2 - 1, cy - ry, 3, 2, "foliage", 5)
            c.R(cx - rx // 2 - 2, cy - ry + 1, 2, 2, "foliage", 5)

    # Internal leaf-shelf pocket crease
    carve_crevice(c, cx + 1, cy + 1, 3, 2, 0 if shaded else 1)


def keyaki_shrub_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    bright_top: bool = True,
    shaded: bool = False,
) -> None:
    """Sculpt one lush stepped 3/4 forest-shrub foliage lobe (tones 0..5, sel-out top-left)."""
    tw = max(4, int(round(rx * 0.80)))
    th = max(3, int(round(ry * 0.78)))

    # Bottom-right overhang & base shadow shelf
    tuft(c, cx + rx // 2, cy + ry - 1, tw, th, 0)
    tuft(c, cx + rx - 1, cy + ry // 3, tw - 1, th, 1)
    tuft(c, cx - rx // 3, cy + ry - 1, tw, th - 1, 1)

    # Mid-green stepped leaf tufts (tones 2..3)
    tuft(c, cx - rx + 2, cy + ry // 3, tw, th, 1 if shaded else 2)
    tuft(c, cx + rx // 3, cy, tw, th, 2 if shaded else 3)
    tuft(c, cx - 1, cy, tw + 1, th, 2 if shaded else 3)
    tuft(c, cx - rx + 2, cy - ry // 4, tw, th - 1, 2 if shaded else 3)

    # Sunlit 45-deg top-left olive & chartreuse leaf tufts (tones 4..5, open top-left edge)
    if not shaded:
        tuft(c, cx - rx // 2, cy - ry // 2, tw, th - 1, 4)
        pad(c, cx - 2, cy - ry, tw - 1, 3, "foliage", 4, notch=10)
        if bright_top:
            pad(c, cx - rx // 2 - 2, cy - ry + 1, 4, 2, "foliage", 5, notch=0)
            c.R(cx - rx // 2 - 1, cy - ry, 3, 2, "foliage", 5)

    carve_crevice(c, cx + 1, cy + 1, 3, 2, 1)


def paint_berry_cluster(c: MaterialCanvas, x: int, y: int, wide: bool = True) -> None:
    """Chunky 3x2 / 4x3 crimson holly berry cluster nestled in a dark leaf pocket."""
    # Dark leaf pocket cradle behind/underneath lower-right of berry cluster
    carve_crevice(c, x, y + 1, 4 if wide else 3, 2, 0)
    # Berry trio: sunlit warm terracotta-red top-left + deep crimson shaded lower-right
    c.R(x, y, 2, 2, "fungi", 1)
    c.P(x, y, "fungi", 2)
    c.P(x + 1, y, "fungi", 1)
    c.R(x + 1, y + 1, 2, 2, "fungi", 0)
    if wide:
        c.R(x + 2, y, 2, 2, "fungi", 0)
        c.P(x + 2, y, "fungi", 1)


def woody_cane(c: MaterialCanvas, pts: Sequence[tuple[int, int]], *, thick: int = 2) -> None:
    """Draw an arching 2-3px thick 3/4 thorny briar cane with lit top-left & shaded bottom-right."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            px = round(x0 + (x1 - x0) * k / steps)
            py = round(y0 + (y1 - y0) * k / steps)
            c.P(px, py, "bark", 3 if k < steps * 0.7 else 2)
            c.P(px + 1, py, "bark", 2)
            c.P(px, py + 1, "bark", 1)
            if thick >= 3:
                c.P(px + 1, py + 1, "bark", 0)


def paint_cream_rose(c: MaterialCanvas, x: int, y: int, large: bool = True) -> None:
    """Sculpted 3/4 wild cream briar blossom (3x3 or 4x3 cup, zero isolated 1px confetti)."""
    carve_crevice(c, x + 1, y + 2, 3, 2, 1)
    if large:
        # 4x3 five-petal wild rose cup: sunlit cream top-left petals + warm amber center
        c.R(x, y, 3, 2, "bloom", 3)
        c.R(x + 1, y - 1, 2, 1, "bloom", 3)
        c.R(x + 1, y + 1, 3, 2, "bloom", 3)
        c.R(x + 1, y + 1, 2, 1, "fungi", 2)
        c.P(x + 3, y + 2, "fungi", 2)
    else:
        # 3x3 compact cream blossom bud cluster
        c.R(x, y, 3, 2, "bloom", 3)
        c.R(x + 1, y + 1, 2, 2, "bloom", 3)
        c.R(x + 1, y + 1, 2, 1, "fungi", 2)


def gen_bush_holly_dense() -> Path:
    """bd-eco-bush-holly-dense (32x32, 2x2, formClass=A, decal=False)."""
    c = MaterialCanvas(32, 32, RAMPS)

    # Subtle 3/4 dark woody base stems under dense evergreen skirt
    c.R(11, 25, 3, 3, "bark", 1)
    c.VL(11, 25, 3, "bark", 2)
    c.VL(13, 25, 3, "bark", 0)
    c.R(18, 25, 3, 3, "bark", 0)
    c.VL(18, 25, 3, "bark", 1)

    # 7 overlapping 3D holly lobes staggered back -> mid -> front in true 3/4 depth
    holly_lobe(c, 20, 10, 6, 5, shaded=True)                 # 1. Back-right shaded shoulder
    holly_lobe(c, 12, 9, 6, 5, gloss_crown=True)             # 2. Back-left sunlit upper crown
    holly_lobe(c, 24, 17, 6, 5, shaded=True)                 # 3. Right shaded flank
    holly_lobe(c, 7, 16, 5, 5, gloss_crown=True)             # 4. Left sunlit shoulder
    carve_crevice(c, 13, 13, 7, 3, 0)                        # Deep 3/4 saddle pocket
    holly_lobe(c, 16, 13, 6, 5, gloss_crown=True)            # 5. Central projecting crown dome
    carve_crevice(c, 7, 19, 17, 2, 0)                        # Overhang crease above front skirt
    holly_lobe(c, 20, 22, 6, 5, shaded=False)                # 6. Lower-right foreground lobe
    holly_lobe(c, 11, 21, 6, 5, gloss_crown=False)           # 7. Lower-left foreground lobe

    # Extra crisp spiky 2x2 holly leaf serrations around outer silhouette & snug lower skirt
    c.R(3, 14, 2, 2, "foliage", 4)
    c.R(9, 4, 3, 2, "foliage", 4)
    c.R(15, 5, 2, 2, "foliage", 3)
    c.R(26, 20, 2, 2, "foliage", 0)
    c.R(7, 26, 7, 2, "foliage", 1)
    c.R(14, 26, 10, 2, "foliage", 0)

    # 5 chunky red holly berry clusters tucked into dark evergreen leaf pockets
    paint_berry_cluster(c, 10, 11, wide=True)
    paint_berry_cluster(c, 18, 12, wide=False)
    paint_berry_cluster(c, 7, 18, wide=True)
    paint_berry_cluster(c, 15, 19, wide=True)
    paint_berry_cluster(c, 21, 21, wide=False)

    # Grounded 2px opaque contact shadow snugly touching the foliage skirt
    c.foot_shadow(5, 27, 22, h=2, mat="foliage", t=0)
    return c.save(OUT_DIR / "bd-eco-bush-holly-dense.png")


def gen_bush_low_spread() -> Path:
    """bd-eco-bush-low-spread (32x16, 2x1, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 16, RAMPS)

    # Small low woody root-stem peek under center saddle
    c.R(15, 11, 3, 3, "bark", 1)
    c.P(15, 11, "bark", 2)
    c.VL(17, 11, 3, "bark", 0)

    # Distinct two-lobe spreading 3/4 shrub (staggered Y-depth: left mound higher, right mound lower-forward)
    # Right spreading mound (sub-lobes 1..3, sits at y=3..14)
    keyaki_shrub_lobe(c, 24, 8, 6, 4, bright_top=False, shaded=True)
    keyaki_shrub_lobe(c, 20, 7, 5, 4, bright_top=True, shaded=False)
    keyaki_shrub_lobe(c, 23, 10, 6, 4, bright_top=False, shaded=False)

    # Deep diagonal inter-lobe saddle crevice separating left primary lobe from right spreading lobe
    carve_crevice(c, 15, 5, 3, 8, 0)

    # Left primary spreading mound (sub-lobes 4..6, sits higher at y=2..13, overlaps center saddle)
    keyaki_shrub_lobe(c, 7, 8, 5, 4, bright_top=True, shaded=False)
    keyaki_shrub_lobe(c, 12, 6, 6, 4, bright_top=True, shaded=False)
    keyaki_shrub_lobe(c, 10, 9, 6, 4, bright_top=True, shaded=False)

    # Re-sharpen center V-saddle & lower skirt tufts so two-lobe silhouette reads instantly
    c.P(16, 2, None)
    c.P(17, 2, None)
    c.P(16, 3, None)
    carve_crevice(c, 15, 6, 3, 6, 0)
    c.R(3, 9, 3, 2, "foliage", 3)
    c.R(26, 10, 3, 2, "foliage", 1)

    # Grounded 2px opaque foot shadow across both lobes
    c.foot_shadow(3, 13, 14, h=2, mat="foliage", t=0)
    c.foot_shadow(17, 14, 12, h=2, mat="foliage", t=0)
    return c.save(OUT_DIR / "bd-eco-bush-low-spread.png")


def gen_bramble_thorn_sm() -> Path:
    """bd-eco-bramble-thorn-sm (32x32, 2x2, formClass=A, decal=False)."""
    c = MaterialCanvas(32, 32, RAMPS)

    # 1. Back tangled thorny briar canes & deep interior thicket shadow core
    woody_cane(c, [(8, 25), (6, 16), (9, 8), (16, 5), (23, 8)], thick=2)
    woody_cane(c, [(22, 26), (25, 18), (24, 11), (18, 8)], thick=2)
    pad(c, 9, 12, 14, 12, "foliage", 0, notch=15)

    # 2. Six ragged, arching 3/4 briar foliage clumps staggered back -> front
    keyaki_shrub_lobe(c, 12, 9, 5, 4, bright_top=True)       # Upper-left briar crown
    keyaki_shrub_lobe(c, 21, 10, 5, 4, bright_top=False, shaded=True)  # Upper-right thicket
    keyaki_shrub_lobe(c, 7, 16, 5, 4, bright_top=True)       # Mid-left arching clump
    keyaki_shrub_lobe(c, 24, 17, 5, 4, bright_top=False, shaded=True)  # Mid-right clump

    # 3. Mid-foreground crisscrossing thorny canes & 2px thorn spurs weaving over foliage!
    woody_cane(c, [(4, 22), (8, 15), (15, 13), (22, 15), (27, 21)], thick=2)
    woody_cane(c, [(12, 27), (14, 20), (19, 15), (25, 12)], thick=2)
    # Chunky 2px thorn spurs jutting off arching briar canes
    for tx, ty, hi in ((5, 13, True), (15, 4, True), (25, 9, False), (3, 20, True), (28, 19, False)):
        c.R(tx, ty, 2, 2, "bark", 3 if hi else 1)
        c.P(tx + 1, ty + 1, "bark", 1 if hi else 0)

    # 4. Foreground lower briar leaf clumps partially overlapping cane bases
    carve_crevice(c, 9, 18, 14, 3, 0)
    keyaki_shrub_lobe(c, 11, 22, 6, 4, bright_top=True)
    keyaki_shrub_lobe(c, 20, 23, 5, 4, bright_top=False)

    # 5. Five cream wild-rose (찔레꽃) blossom clusters perched along sunlit bramble arches
    paint_cream_rose(c, 9, 7, large=True)
    paint_cream_rose(c, 18, 8, large=False)
    paint_cream_rose(c, 5, 14, large=True)
    paint_cream_rose(c, 15, 16, large=True)
    paint_cream_rose(c, 22, 19, large=False)
    paint_cream_rose(c, 10, 21, large=False)

    # Grounded 2px opaque foot shadow snugly touching lower briar skirt
    c.R(7, 25, 8, 2, "foliage", 1)
    c.R(16, 26, 8, 2, "foliage", 0)
    c.foot_shadow(5, 26, 22, h=2, mat="foliage", t=0)
    return c.save(OUT_DIR / "bd-eco-bramble-thorn-sm.png")


def paint_leaf_rosette(c: MaterialCanvas, cx: int, cy: int, *, large: bool = True) -> None:
    """Walkable 3/4 basal deep-green bellflower leaf rosette (sel-out top-left, 1-2px LR contact shadow)."""
    r = 5 if large else 4
    # Subtle 1-2px lower-right contact shadow ONLY under raised lower-right leaves (decal=True rule!)
    c.R(cx + 1, cy + 2, r, 2, "foliage", 0)
    c.R(cx - 2, cy + 3, 3, 1, "foliage", 0)

    # 4 radiating foreshortened 3/4 lance-heart leaves (each 3-5px chunky)
    pad(c, cx - r, cy - 2, r, 3, "foliage", 3, notch=5)           # Upper-left sunlit leaf
    c.R(cx - r + 1, cy - 2, max(2, r - 2), 2, "foliage", 4)
    pad(c, cx + 1, cy - 2, r - 1, 3, "foliage", 2, notch=10)      # Upper-right mid leaf
    c.R(cx + 1, cy - 2, 2, 2, "foliage", 3)
    pad(c, cx - r + 1, cy + 1, r, 3, "foliage", 2, notch=4)       # Lower-left leaf
    c.R(cx - r + 2, cy + 1, 2, 2, "foliage", 3)
    pad(c, cx, cy + 1, r, 3, "foliage", 1, notch=8)               # Lower-right shaded leaf
    c.R(cx, cy + 1, 2, 2, "foliage", 2)
    # Deep green rosette center crown where flower stem emerges
    c.R(cx - 1, cy - 1, 3, 2, "foliage", 1)


def paint_nodding_bell(
    c: MaterialCanvas,
    sx: int,
    sy: int,
    bx: int,
    by: int,
    *,
    large: bool = True,
) -> None:
    """Arching 2px green flower stalk + nodding 3/4 violet-blue bellflower cup."""
    # Arching 2px stalk rising from rosette center (sx, sy) to high arch apex, then nodding down to calyx (bx, by)
    apex_y = by - 1
    for py in range(apex_y, sy + 1):
        c.P(sx, py, "foliage", 4 if py < sy - 1 else 3)
        c.P(sx + 1, py, "foliage", 2 if py < sy - 1 else 1)
    x_lo, x_hi = min(sx, bx), max(sx, bx)
    c.R(x_lo, apex_y, x_hi - x_lo + 2, 2, "foliage", 3)
    c.HL(x_lo, apex_y, x_hi - x_lo + 1, "foliage", 4)

    # 2x2 green calyx cap holding the nodding bell
    c.R(bx, by, 2, 2, "foliage", 3)
    c.P(bx + 1, by + 1, "foliage", 1)

    if large:
        # 4x4 sculpted 3/4 violet-blue bellflower: periwinkle top-left dome + indigo flared bell + cream throat
        c.R(bx, by + 1, 3, 2, "bloom", 2)       # Lit periwinkle-lavender upper bell dome (#7a92c0)
        c.R(bx, by + 1, 2, 1, "water", 2)       # Crisp 2px sky-blue top-left bell catchlight (#80b0dc)
        c.R(bx + 1, by + 2, 3, 2, "bloom", 1)   # Rich woodland violet-indigo bell body (#524cb1)
        c.R(bx - 1, by + 3, 2, 2, "bloom", 1)   # Flared lower-left bell petal lobe
        c.R(bx + 2, by + 3, 2, 2, "bloom", 1)   # Flared lower-right bell petal lobe
        c.R(bx, by + 3, 2, 1, "bloom", 2)       # Mid-bell ridge highlight
        c.R(bx, by + 4, 2, 1, "bloom", 3)       # 2px cream inner bell throat/pistil (#fff0c0)
        c.P(bx + 2, by + 4, "bloom", 0)         # Subtle 1px deep bell-mouth interior shadow
    else:
        # 3x3 nodding violet-blue side bud / smaller bellflower
        c.R(bx, by + 1, 2, 2, "bloom", 2)
        c.R(bx + 1, by + 1, 2, 2, "bloom", 1)
        c.R(bx, by + 2, 3, 2, "bloom", 1)
        c.R(bx, by + 3, 2, 1, "bloom", 3)


def gen_flora_bellflower() -> Path:
    """bd-eco-flora-bellflower (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, RAMPS)

    # 5 staggered 3/4 woodland groundcover clumps (back -> mid -> foreground, organic grass gaps, NO box shadow!)
    paint_leaf_rosette(c, 11, 10, large=True)
    paint_leaf_rosette(c, 22, 11, large=False)
    paint_leaf_rosette(c, 16, 17, large=True)
    paint_leaf_rosette(c, 8, 22, large=True)
    paint_leaf_rosette(c, 22, 24, large=True)

    # Crisp sunlit chartreuse leaf-tip accents on top-left rosettes (2x2 contiguous)
    c.R(7, 8, 2, 2, "foliage", 5)
    c.R(12, 15, 2, 2, "foliage", 5)
    c.R(4, 20, 2, 2, "foliage", 4)
    c.R(18, 22, 2, 2, "foliage", 4)

    # 7 nodding 3/4 violet-blue bellflowers staggered across upper, mid, and foreground clumps
    paint_nodding_bell(c, 11, 9, 8, 3, large=True)      # Upper-left tall nodding bell
    paint_nodding_bell(c, 12, 9, 14, 4, large=False)    # Upper-center nodding bud
    paint_nodding_bell(c, 22, 10, 24, 5, large=True)    # Upper-right nodding bell
    paint_nodding_bell(c, 16, 16, 18, 10, large=True)   # Center main nodding bell
    paint_nodding_bell(c, 8, 21, 5, 15, large=True)     # Lower-left foreground bell
    paint_nodding_bell(c, 9, 21, 11, 17, large=False)   # Lower-left secondary bud
    paint_nodding_bell(c, 22, 23, 24, 17, large=True)   # Lower-right foreground bell

    return c.save(OUT_DIR / "bd-eco-flora-bellflower.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # verify tex_cluster import stays active & lint-clean
    _ = tex_cluster
    written = [
        gen_bush_holly_dense(),
        gen_bush_low_spread(),
        gen_bramble_thorn_sm(),
        gen_flora_bellflower(),
    ]
    for p in written:
        print(f"Generated {p.name}")


if __name__ == "__main__":
    main()
