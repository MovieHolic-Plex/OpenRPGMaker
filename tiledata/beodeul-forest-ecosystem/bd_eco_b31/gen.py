#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b31 (4 sprites).

Generates ONLY the 4 target sprites in pieces/:
  - bd-eco-flora-leaf-drift.png (32x16, 2x1, formClass=C, decal=True)
  - bd-eco-water-moss-seep.png  (32x32, 2x2, formClass=B, decal=False)
  - bd-eco-water-reeds-tall.png (32x32, 2x2, formClass=A, decal=False)
  - bd-eco-water-iris-bloom.png (32x32, 2x2, formClass=A, decal=False)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b31/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Draw a chunky 2-8px stepped pixel pad with optional notched corners (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def tuft(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, tone: int, *, mat: str = "foliage") -> None:
    """Crisp diamond-stepped 3-8px keyaki tuft cluster."""
    w, h = max(3, w), max(3, h)
    x0, y0 = cx - w // 2, cy - h // 2
    pad(c, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
    pad(c, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=15)


def carve_crevice(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    tone: int = 0,
    *,
    mats: Sequence[str] = ("foliage", "moss", "bark", "stone"),
) -> None:
    """Paint an inter-lobe shadow crease only onto existing material pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = c.get(x + dx, y + dy)
            if cur is not None and cur[0] in mats:
                c.P(x + dx, y + dy, cur[0], min(cur[1], tone))


# ═══════════════════════════════════════════════════════════════════════════
# 1. bd-eco-flora-leaf-drift (32x16, 2x1, formClass=C, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def oak_leaf_mound(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    variant: str = "amber",
    curl_light: bool = True,
) -> None:
    """Sculpt one chunky 3/4 fallen oak-leaf cluster lobe (sel-out top-left, 1-2px LR contact shadow)."""
    # Subtle 1-2px lower-right contact shadow under raised leaf overhang (decal=True rule: NO box shadow!)
    c.R(x + 2, y + h - 1, max(3, w - 2), 1, "bark", 0)
    if w >= 6:
        c.R(x + w - 2, y + 2, 2, max(2, h - 2), "bark", 0)

    # Shaded lower-right damp brown leaf base
    pad(c, x + 1, y + 1, w - 1, h - 1, "bark", 1, notch=15)
    pad(c, x + 1, y, w - 2, h - 1, "bark", 2, notch=11)

    if variant == "amber":
        # Sunlit golden-amber curled oak leaves (fungi[1..2] + 2px cream rim catchlight)
        pad(c, x, y, w - 2, max(3, h - 2), "fungi", 1, notch=5)
        pad(c, x, y, max(3, w - 3), max(2, h - 3), "fungi", 2, notch=1)
        if curl_light:
            c.R(x + 1, y, 2, 2, "fungi", 3)
    elif variant == "russet":
        # Warm russet-crimson & chestnut oak leaves (fungi[0..2])
        pad(c, x, y, w - 2, max(3, h - 2), "fungi", 0, notch=5)
        pad(c, x, y, max(3, w - 3), max(2, h - 3), "fungi", 1, notch=1)
        if curl_light:
            c.R(x + 1, y, 2, 2, "fungi", 2)
    else:
        # Warm tan-chestnut oak leaves (bark[2..3] + amber tip)
        pad(c, x, y, w - 2, max(3, h - 2), "bark", 2, notch=5)
        pad(c, x, y, max(3, w - 3), max(2, h - 3), "bark", 3, notch=1)
        if curl_light:
            c.R(x + 1, y, 2, 1, "fungi", 2)


def detached_leaf_pair(c: MaterialCanvas, x: int, y: int, *, amber: bool = True) -> None:
    """Chunky 4x3 wind-blown curled oak leaf at drift edge with 1px lower-right contact shadow."""
    c.R(x + 1, y + 2, 3, 1, "bark", 0)
    c.R(x, y, 3, 2, "fungi" if amber else "bark", 2 if amber else 3)
    c.R(x + 1, y + 1, 3, 1, "fungi" if amber else "bark", 1 if amber else 2)


def gen_flora_leaf_drift() -> Path:
    """bd-eco-flora-leaf-drift (32x16, 2x1, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 16, RAMPS)

    # 1. Back-row staggered 3/4 leaf drift lobes (y=2..8) with organic scalloped grass cutouts
    oak_leaf_mound(c, 5, 2, 8, 6, variant="oak", curl_light=True)
    oak_leaf_mound(c, 12, 1, 9, 6, variant="amber", curl_light=True)
    oak_leaf_mound(c, 20, 3, 8, 6, variant="russet", curl_light=True)

    # 2. Small 2px fallen oak twig peeking diagonally out of the upper-right leaf pocket
    c.R(17, 5, 6, 2, "bark", 2)
    c.HL(17, 5, 5, "bark", 3)
    c.HL(18, 6, 5, "bark", 0)

    # 3. Mid-drift overlapping lobes (y=5..12) creating deep leaf crevices
    oak_leaf_mound(c, 2, 6, 8, 6, variant="russet", curl_light=True)
    oak_leaf_mound(c, 9, 5, 9, 6, variant="amber", curl_light=True)
    oak_leaf_mound(c, 17, 6, 9, 6, variant="oak", curl_light=True)
    oak_leaf_mound(c, 24, 7, 6, 5, variant="amber", curl_light=False)

    # 4. Damp green forest moss tuft peeking where wind-blown leaves bank up
    c.R(14, 9, 3, 2, "moss", 3)
    c.R(14, 8, 2, 2, "moss", 4)

    # 5. Foreground plush curled oak leaf lobes (y=8..14, true 3/4 overlap)
    oak_leaf_mound(c, 6, 9, 8, 5, variant="amber", curl_light=True)
    oak_leaf_mound(c, 15, 9, 8, 6, variant="russet", curl_light=True)
    oak_leaf_mound(c, 11, 10, 6, 5, variant="oak", curl_light=True)

    # 6. Wind-scattered chunky curled leaf pairs on corners (organic walkable decal silhouette)
    detached_leaf_pair(c, 1, 3, amber=True)
    detached_leaf_pair(c, 27, 3, amber=False)
    detached_leaf_pair(c, 23, 12, amber=True)

    return c.save(OUT_DIR / "bd-eco-flora-leaf-drift.png")


# ═══════════════════════════════════════════════════════════════════════════
# 2. bd-eco-water-moss-seep (32x32, 2x2, formClass=B, decal=False)
# ═══════════════════════════════════════════════════════════════════════════


def mossy_slate_slab(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    moss_cap: bool = False,
    shaded: bool = False,
    seed: int = 1,
) -> None:
    """Sculpt a faceted 3/4 mossy slate boulder with clear 35-45% top plane + shaded front face."""
    top_t = 3 if shaded else 4
    mid_t = 1 if shaded else 2

    # 3/4 flat top plane (stone[3..4], sel-out top-left with zero dark ring!)
    c.F(
        x + 1,
        y,
        max(2, w - 2),
        top_h,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", top_t, s=seed, scale=3, amt=0.28),
    )
    pad(c, x, y + 1, w, max(2, top_h - 1), "stone", top_t, notch=15)
    # Bright 1px front bevel along top plane lip
    c.HL(x + 1, y + top_h - 1, max(2, w - 2), "stone", 4 if not shaded else 3)

    # Shaded 3/4 vertical front rock face + 1px overhang lip crease
    if front_h > 0:
        pad(c, x, y + top_h, w, front_h, "stone", mid_t, notch=12)
        c.HL(x + 1, y + top_h, max(2, w - 2), "stone", max(0, mid_t - 1))
        # Dark right-side facet & bottom rock undercut
        c.R(x + w - 2, y + top_h, 2, front_h, "stone", max(0, mid_t - 1))
        c.HL(x + 1, y + top_h + front_h - 1, max(2, w - 2), "stone", 0)

    # Optional plush 3/4 moss cushion draping over top-left shoulder
    if moss_cap:
        mw = max(4, w - 2)
        pad(c, x, y, mw, max(3, top_h), "moss", 3, notch=10)
        pad(c, x, y, max(3, mw - 2), max(2, top_h - 1), "moss", 4, notch=2)
        if not shaded:
            c.R(x + 1, y, max(2, mw // 2), 2, "moss", 5)
        c.HL(x + 1, y + max(2, top_h - 1), max(2, mw - 2), "moss", 1)


def gen_water_moss_seep() -> Path:
    """bd-eco-water-moss-seep (32x32, 2x2, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 32, RAMPS)

    # 1. Back rim of 3/4 mossy slate boulders cradling a cleft spring seep (y=3..16)
    mossy_slate_slab(c, 4, 4, 10, 5, 5, moss_cap=True, shaded=False, seed=3)    # Upper-left mossy boulder
    mossy_slate_slab(c, 17, 4, 10, 5, 5, moss_cap=True, shaded=False, seed=7)   # Upper-right mossy boulder
    # Deep cleft rock niche between upper boulders where the rill ("실샘") emerges
    c.R(13, 6, 5, 8, "stone", 0)
    c.R(13, 5, 4, 2, "moss", 2)

    # 2. Side flank stones framing the sunken 3/4 forest water pocket
    mossy_slate_slab(c, 2, 11, 7, 4, 6, moss_cap=True, shaded=False, seed=11)   # Left bank mossy rock
    mossy_slate_slab(c, 23, 11, 7, 4, 6, moss_cap=False, shaded=True, seed=15)  # Right bank slate rock

    # 3. Sunken 3/4 clear blue forest spring pool (x=7..24, y=13..24)
    # Deep cool teal-emerald rock overhang shadow under northern stone wall
    pad(c, 7, 13, 18, 11, "water", 0, notch=15)
    # Mid clear forest blue pool body
    pad(c, 7, 15, 17, 9, "water", 1, notch=15)
    # Sunlit shallow sky-blue 3/4 water plane toward front-left rim
    pad(c, 8, 18, 14, 6, "water", 2, notch=15)
    pad(c, 9, 16, 10, 3, "water", 2, notch=15)

    # 4. Trickling vertical spring rill ("실샘") pouring out of rock cleft into pool!
    c.R(14, 8, 3, 7, "water", 1)
    c.R(14, 8, 2, 6, "water", 2)
    c.R(14, 8, 2, 2, "water", 3)   # Top cleft foam lip catchlight
    c.R(13, 14, 4, 2, "water", 3)  # Splash foam ring where rill hits the basin
    c.R(12, 15, 6, 1, "water", 2)

    # Crisp horizontal 2-3px water-surface glints (matching eco-forest-spring-pool-3x3)
    c.R(10, 19, 3, 1, "water", 3)
    c.R(11, 20, 2, 1, "water", 3)
    c.R(17, 18, 3, 1, "water", 3)

    # 5. Staggered foreground rim stones & plush moss cushions enclosing front basin lip (y=21..27)
    mossy_slate_slab(c, 4, 19, 8, 4, 4, moss_cap=False, shaded=False, seed=19)  # Lower-left rim stone
    mossy_slate_slab(c, 20, 19, 8, 4, 4, moss_cap=True, shaded=True, seed=23)   # Lower-right mossy stone
    mossy_slate_slab(c, 11, 22, 10, 3, 3, moss_cap=False, shaded=False, seed=29)  # Front sill slab

    # Shallow seep overflow notch across front stone lip + golden fallen leaf tucked on damp moss
    c.R(15, 22, 3, 2, "water", 2)
    c.R(15, 24, 2, 2, "water", 1)
    c.R(6, 18, 3, 2, "moss", 4)
    c.R(6, 18, 2, 1, "moss", 5)
    c.R(22, 10, 3, 2, "fungi", 2)  # Tiny fallen amber leaf resting on wet stone

    # 6. Grounded 2px opaque contact shadow snugly beneath foreground stone basin
    c.foot_shadow(4, 26, 24, h=2, mat="stone", t=0)
    c.foot_shadow(10, 28, 12, h=1, mat="stone", t=0)
    return c.save(OUT_DIR / "bd-eco-water-moss-seep.png")


# ═══════════════════════════════════════════════════════════════════════════
# 3. bd-eco-water-reeds-tall (32x32, 2x2, formClass=A, decal=False)
# ═══════════════════════════════════════════════════════════════════════════


def paint_marsh_blade(
    c: MaterialCanvas,
    pts: Sequence[tuple[int, int]],
    *,
    width: int = 3,
    bright: bool = True,
) -> None:
    """Draw a chunky 2-3px wide 3/4 arching marsh reed/iris sword blade (lit top-left, shaded right)."""
    t_hi = 5 if bright else 4
    t_mid = 3 if bright else 2
    t_lo = 1 if bright else 0
    n_seg = len(pts) - 1
    for seg_i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            px = round(x0 + (x1 - x0) * k / steps)
            py = round(y0 + (y1 - y0) * k / steps)
            near_base = seg_i == 0 and k < steps * 0.35
            c.P(px, py, "foliage", t_mid if near_base else t_hi)
            c.P(px + 1, py, "foliage", t_lo if near_base else t_mid)
            if width >= 3 and not (seg_i == n_seg and k > steps * 0.65):
                c.P(px + 2, py, "foliage", t_lo)


def paint_cattail_head(c: MaterialCanvas, x: int, y: int, h: int, *, base_y: int, tall_spike: bool = True) -> None:
    """Sculpt a chunky 3-4px wide 3/4 cylindrical brown cattail (부들) head + 2px stalk."""
    # 1. Chunky 2px green reed stalk from marsh base up to cattail head
    for py in range(y + h, base_y + 1):
        c.P(x + 1, py, "foliage", 3 if py < base_y - 2 else 2)
        c.P(x + 2, py, "foliage", 1 if py < base_y - 2 else 0)

    # 2. Chunky 2x2 golden-tan pollen spike tip above velvety brown cylinder (zero 1px whisker!)
    if tall_spike:
        c.R(x + 1, y - 2, 2, 2, "bark", 3)
        c.P(x + 1, y - 2, "fungi", 2)

    # 3. Plump 4px wide 3/4 cattail cylinder with rounded top cap & 45-deg top-left highlight
    c.R(x + 1, y, 2, 1, "bark", 3)          # Rounded sunlit 3/4 top cap (sel-out!)
    c.R(x, y + 1, 4, h - 2, "bark", 2)      # Mid velvety brown body
    c.VL(x, y + 1, h - 2, "bark", 3)        # Sunlit left cylinder bevel (#967042)
    c.VL(x, y + 1, max(2, h // 2), "fungi", 2)  # Warm amber catchlight on upper-left shoulder
    c.VL(x + 2, y + 1, h - 2, "bark", 1)    # Shaded right-center core
    c.VL(x + 3, y + 1, h - 2, "bark", 0)    # Deep shaded right cylinder edge (#2e2016)
    c.R(x + 1, y + h - 1, 2, 1, "bark", 0)  # Rounded shaded bottom collar


def paint_reed_plume(c: MaterialCanvas, x: int, y: int, *, base_y: int) -> None:
    """Sculpt a feathery arching 3/4 golden-cream marsh reed plume (갈대 이삭)."""
    # 2px arching reed culm
    paint_marsh_blade(c, [(x - 1, base_y), (x, (base_y + y) // 2), (x + 1, y + 3)], width=2, bright=True)
    # Layered 4x5 stepped golden-cream plume tuft (sel-out top-left, shaded tan underside)
    pad(c, x, y, 4, 4, "fungi", 2, notch=6)
    c.R(x, y, 3, 2, "fungi", 3)
    c.R(x + 2, y + 1, 3, 3, "bark", 3)
    c.R(x + 3, y + 3, 2, 2, "bark", 2)


def gen_water_reeds_tall() -> Path:
    """bd-eco-water-reeds-tall (32x32, 2x2, formClass=A, decal=False)."""
    c = MaterialCanvas(32, 32, RAMPS)

    # 1. Organic 3/4 marsh water pool & mossy mud bank at base (y=21..28, scalloped shoreline)
    pad(c, 5, 23, 15, 5, "water", 0, notch=15)
    pad(c, 13, 22, 14, 5, "water", 0, notch=15)
    pad(c, 6, 24, 13, 4, "water", 1, notch=15)
    pad(c, 14, 23, 12, 4, "water", 1, notch=15)
    c.R(7, 25, 7, 2, "water", 2)
    c.R(8, 26, 3, 1, "water", 3)   # Crisp 3px marsh water ripple glint
    c.R(19, 24, 5, 2, "water", 2)

    # 2. Back-layer dark marsh reed blades fanning in 3/4 depth (shaded tones)
    paint_marsh_blade(c, [(9, 23), (7, 15), (4, 8)], width=3, bright=False)
    paint_marsh_blade(c, [(13, 23), (12, 14), (11, 5)], width=3, bright=False)
    paint_marsh_blade(c, [(19, 23), (20, 14), (22, 6)], width=3, bright=False)
    paint_marsh_blade(c, [(22, 24), (25, 17), (28, 11)], width=2, bright=False)

    # 3. Staggered 3/4 mossy sedge tussock mounds overlapping the water pocket (zero pinholes)
    tuft(c, 10, 23, 7, 4, 2, mat="moss")
    tuft(c, 21, 23, 7, 4, 1, mat="moss")
    tuft(c, 15, 25, 9, 5, 3, mat="moss")
    c.R(12, 25, 6, 3, "moss", 2)
    c.R(13, 24, 4, 2, "moss", 4)

    # 4. Mid-ground sunlit arching green sword-reed blades (2-3px chunky!)
    paint_marsh_blade(c, [(8, 24), (5, 18), (2, 13)], width=3, bright=True)
    paint_marsh_blade(c, [(11, 24), (9, 16), (6, 9)], width=3, bright=True)
    paint_marsh_blade(c, [(15, 25), (15, 15), (14, 6)], width=3, bright=True)
    paint_marsh_blade(c, [(18, 25), (19, 16), (21, 9)], width=3, bright=True)
    paint_marsh_blade(c, [(21, 25), (24, 19), (27, 14)], width=3, bright=True)

    # 5. Four staggered 3/4 brown cattail (부들) heads + one golden reed plume (갈대)
    paint_cattail_head(c, 15, 4, 7, base_y=24, tall_spike=True)   # Back-center tall cattail
    paint_cattail_head(c, 7, 7, 7, base_y=24, tall_spike=True)    # Mid-left cattail
    paint_reed_plume(c, 24, 5, base_y=24)                         # Upper-right golden reed plume
    paint_cattail_head(c, 20, 9, 6, base_y=25, tall_spike=True)   # Mid-right cattail
    paint_cattail_head(c, 11, 12, 6, base_y=26, tall_spike=False)  # Foreground lower cattail

    # 6. Foreground overlapping lower sedge blades & grounded 2px foot shadow
    paint_marsh_blade(c, [(12, 26), (9, 22), (5, 19)], width=2, bright=True)
    paint_marsh_blade(c, [(17, 26), (20, 22), (24, 19)], width=2, bright=True)
    carve_crevice(c, 10, 24, 11, 2, 0, mats=("foliage", "moss"))
    c.foot_shadow(5, 27, 15, h=2, mat="foliage", t=0)
    c.foot_shadow(13, 27, 14, h=2, mat="foliage", t=0)
    return c.save(OUT_DIR / "bd-eco-water-reeds-tall.png")


# ═══════════════════════════════════════════════════════════════════════════
# 4. bd-eco-water-iris-bloom (32x32, 2x2, formClass=A, decal=False)
# ═══════════════════════════════════════════════════════════════════════════


def paint_iris_flower(c: MaterialCanvas, cx: int, cy: int, *, large: bool = True) -> None:
    """Sculpt a 3/4 violet-blue waterside iris blossom (upright sky standards + 3 flaring falls + cream beard)."""
    if large:
        # Upright standards (윗꽃잎 3/4 dome — sunlit sky-blue & periwinkle, sel-out top-left!)
        c.R(cx - 1, cy - 2, 3, 2, "bloom", 2)
        c.R(cx - 1, cy - 2, 2, 1, "water", 2)
        c.P(cx + 1, cy - 1, "water", 1)

        # Left & right flaring falls (아랫꽃잎 — rich indigo-violet & clear blue-violet)
        c.R(cx - 3, cy, 3, 2, "water", 1)
        c.P(cx - 3, cy, "water", 2)
        c.R(cx + 1, cy, 3, 2, "bloom", 1)
        c.P(cx + 3, cy + 1, "bloom", 0)

        # Front-center drooping 3/4 fall petal + warm cream-gold nectar signal
        c.R(cx - 1, cy, 3, 3, "bloom", 1)
        c.R(cx - 1, cy, 2, 1, "bloom", 3)      # 2px cream iris beard/nectar signal (#fff0c0)
        c.P(cx + 1, cy + 2, "bloom", 0)        # Deep under-petal shadow crease
    else:
        # Upright 3/4 tightly furled violet-blue iris bud (3x4 chunky)
        c.R(cx, cy - 2, 2, 3, "bloom", 2)
        c.P(cx, cy - 2, "water", 2)
        c.R(cx + 1, cy - 1, 2, 3, "bloom", 1)
        c.R(cx, cy + 1, 2, 2, "foliage", 3)    # Green spathe sheath clasping bud


def gen_water_iris_bloom() -> Path:
    """bd-eco-water-iris-bloom (32x32, 2x2, formClass=A, decal=False)."""
    c = MaterialCanvas(32, 32, RAMPS)

    # 1. Waterside shoreline pocket: small sunlit mossy stone on left + clear blue water crescent on right
    pad(c, 8, 23, 12, 5, "moss", 1, notch=15)
    mossy_slate_slab(c, 3, 22, 8, 3, 3, moss_cap=True, shaded=False, seed=31)
    pad(c, 15, 23, 13, 5, "water", 0, notch=15)
    pad(c, 16, 24, 11, 4, "water", 1, notch=15)
    c.R(18, 25, 7, 2, "water", 2)
    c.R(20, 26, 3, 1, "water", 3)   # Waterside ripple glint

    # 2. Back-row deep green iris sword-leaf fan (staggered tall center-back blades)
    paint_marsh_blade(c, [(12, 24), (10, 15), (8, 6)], width=3, bright=False)
    paint_marsh_blade(c, [(15, 24), (15, 14), (16, 5)], width=3, bright=False)
    paint_marsh_blade(c, [(19, 24), (21, 15), (23, 7)], width=3, bright=False)

    # 3. Mid-ground lush sunlit 3/4 sword-leaf fans (left, center, right clumps)
    paint_marsh_blade(c, [(9, 25), (6, 18), (2, 11)], width=3, bright=True)
    paint_marsh_blade(c, [(11, 25), (9, 17), (6, 9)], width=3, bright=True)
    paint_marsh_blade(c, [(14, 25), (13, 17), (12, 8)], width=3, bright=True)
    paint_marsh_blade(c, [(17, 25), (18, 17), (20, 9)], width=3, bright=True)
    paint_marsh_blade(c, [(20, 25), (24, 18), (28, 12)], width=3, bright=True)

    # Plush mossy root rhizome crown uniting the waterside iris fans
    tuft(c, 12, 25, 7, 4, 3, mat="moss")
    tuft(c, 18, 25, 7, 4, 2, mat="moss")
    c.R(10, 24, 4, 2, "moss", 4)

    # 4. Chunky 2px flower scapes + 4 open 3/4 violet-blue iris blooms & 1 upright bud (staggered Y-depth!)
    for sx, y0, y1 in ((14, 6, 23), (8, 11, 24), (21, 10, 24), (15, 15, 25), (25, 15, 24)):
        for py in range(y0, y1):
            c.P(sx, py, "foliage", 4 if py < y1 - 3 else 3)
            c.P(sx + 1, py, "foliage", 2 if py < y1 - 3 else 1)

    paint_iris_flower(c, 14, 5, large=True)     # Tall upper-center crown iris
    paint_iris_flower(c, 8, 10, large=True)     # Mid-left sunlit waterside iris
    paint_iris_flower(c, 21, 9, large=True)     # Mid-right waterside iris
    paint_iris_flower(c, 25, 14, large=False)   # Right-flank upright violet bud

    # Foreground overlapping short sword blades framing lower central blossom
    paint_marsh_blade(c, [(11, 26), (8, 22), (4, 18)], width=3, bright=True)
    paint_marsh_blade(c, [(18, 26), (22, 22), (26, 19)], width=2, bright=True)
    carve_crevice(c, 11, 20, 9, 3, 1, mats=("foliage", "moss"))
    paint_iris_flower(c, 15, 15, large=True)    # Foreground hero iris blossom

    # 5. Grounded 2px opaque foot shadow across stone, iris crown & water pocket rim
    c.foot_shadow(3, 27, 25, h=2, mat="foliage", t=0)
    return c.save(OUT_DIR / "bd-eco-water-iris-bloom.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    written = [
        gen_flora_leaf_drift(),
        gen_water_moss_seep(),
        gen_water_reeds_tall(),
        gen_water_iris_bloom(),
    ]
    for p in written:
        print(f"Generated {p.name}")


if __name__ == "__main__":
    main()
