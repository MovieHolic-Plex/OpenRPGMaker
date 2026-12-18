#!/usr/bin/env python3
"""Generate beodeul_city forest ecosystem micro-batch bd_eco_b18 (1 sprite).

Target:
  - bd-eco-elder-split-sanctuary (80x80 px = 5x5 tiles, formClass=A, decal=False):
    Ancient 3/4 split-trunk giant cradling a tiny glowing bellflower patch inside its mossy cleft.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_JSON = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
)
PIECES_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/bd_eco_b18/pieces"
)


def paint_stepped_tuft(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    tone: int,
    *,
    hi_rows: int = 1,
    lo_bottom: bool = True,
    notch_seed: int = 0,
) -> None:
    """Paint a crisp stepped 2-5px leaf/moss shelf tuft (zero smooth ellipses or radial rings)."""
    w = max(3, int(w))
    h = max(2, int(h))
    n = mc.ramp_len(mat)
    hi_t = min(n - 1, tone + 1)
    lo_t = max(0, tone - 1)
    for dy in range(h):
        if dy == 0:
            inset_l = 1 if w >= 4 else 0
            inset_r = 2 if w >= 6 else 1
        elif dy == h - 1:
            inset_l = 1 if w >= 5 else 0
            inset_r = 1 if w >= 4 else 0
        else:
            inset_l = 0
            inset_r = 1 if (dy == 1 and w >= 7) else 0
        x0 = x + inset_l
        x1 = x + w - inset_r
        span = max(2, x1 - x0)
        for i in range(span):
            px, py = x0 + i, y + dy
            if dy < hi_rows and i < max(2, int(span * 0.72)):
                t = hi_t
            elif lo_bottom and dy == h - 1 and i >= max(1, int(span * 0.35)):
                t = lo_t
            elif i >= span - 2 and dy >= 1 and span >= 5:
                t = lo_t
            else:
                t = tone
            mc.P(px, py, mat, t)
        if dy == h - 1 and span >= 6 and (h32(x, y, notch_seed) % 2 == 0):
            mc.P(x0 + span // 2, y + dy, mat, max(0, tone - 2))


def paint_canopy_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    tone_shift: int = 0,
    seed: int = 0,
    cast_shadow: bool = True,
) -> None:
    """Sculpt a 3D multi-tuft keyaki/oak canopy mass from stepped horizontal leaf shelves."""
    temp = MaterialCanvas(mc.w, mc.h, {"foliage": [(10, 20, 15)] * 6})
    specs = [
        (-0.22, -0.78, 0.72, 4, 4, 2),
        (0.24, -0.66, 0.64, 4, 3, 1),
        (-0.56, -0.40, 0.66, 5, 4, 2),
        (-0.08, -0.36, 0.84, 5, 4, 2),
        (0.46, -0.28, 0.64, 5, 3, 1),
        (-0.66, -0.02, 0.68, 5, 3, 2),
        (-0.14, 0.02, 0.88, 5, 3, 1),
        (0.48, 0.08, 0.68, 5, 2, 1),
        (-0.48, 0.36, 0.66, 5, 2, 1),
        (0.02, 0.42, 0.80, 5, 1, 1),
        (0.44, 0.40, 0.62, 5, 1, 0),
        (-0.16, 0.68, 0.62, 4, 1, 0),
        (0.22, 0.66, 0.56, 4, 0, 0),
    ]
    for idx, (fx, fy, fw, th, bt, hi_r) in enumerate(specs):
        jit_x = int(h32(idx, seed, 11) % 3) - 1
        jit_y = int(h32(idx, seed, 23) % 2)
        tw = max(4, int(round(rx * fw)))
        tx = int(round(cx + fx * rx - tw * 0.5)) + jit_x
        ty = int(round(cy + fy * ry - th * 0.5)) + jit_y
        t_val = max(0, min(5, bt + tone_shift))
        paint_stepped_tuft(
            temp,
            tx,
            ty,
            tw,
            th,
            "foliage",
            t_val,
            hi_rows=hi_r if t_val >= 2 else 0,
            lo_bottom=True,
            notch_seed=seed + idx * 7,
        )

    if tone_shift >= 0:
        accents = [
            (cx - int(rx * 0.48), cy - int(ry * 0.56), max(4, int(rx * 0.48)), 3, 5),
            (cx - int(rx * 0.14), cy - int(ry * 0.78), max(4, int(rx * 0.45)), 3, 5),
            (cx - int(rx * 0.60), cy - int(ry * 0.16), max(4, int(rx * 0.42)), 3, 4),
            (cx - int(rx * 0.18), cy - int(ry * 0.18), max(5, int(rx * 0.48)), 3, 4),
            (cx + int(rx * 0.18), cy - int(ry * 0.44), max(4, int(rx * 0.40)), 3, 4),
        ]
        for ax, ay, aw, ah, at in accents:
            paint_stepped_tuft(temp, ax, ay, aw, ah, "foliage", min(5, at + tone_shift), hi_rows=1, lo_bottom=False)

    # Selective outlining: sunlit top-left crown stays mid/bright green (3..4); bottom-right overhangs drop to 0..1
    occ = {(x, y) for y in range(temp.h) for x in range(temp.w) if temp.on(x, y)}
    for (x, y) in occ:
        up_free = (x, y - 1) not in occ
        dn_free = (x, y + 1) not in occ
        lf_free = (x - 1, y) not in occ
        rt_free = (x + 1, y) not in occ
        if not (up_free or dn_free or lf_free or rt_free):
            continue
        cur = temp.get(x, y)
        if cur is None:
            continue
        t = cur[1]
        rel_x = (x - cx) / float(max(1, rx))
        rel_y = (y - cy) / float(max(1, ry))
        if dn_free and rel_y > 0.22:
            t = 0 if rel_x > -0.15 else min(t, 1)
        elif rt_free and rel_x > 0.35:
            t = min(t, 0 if rel_y > 0.05 else 1)
        elif (up_free or lf_free) and (rel_x < 0.25 and rel_y < 0.18):
            t = min(4, max(t, max(2, 3 + tone_shift)))
        elif lf_free and rel_y >= 0.18:
            t = min(t, max(1, 2 + tone_shift))
        temp.P(x, y, "foliage", max(0, min(5, t)))

    if cast_shadow:
        for (x, y) in occ:
            for ox, oy in ((1, 1), (2, 2), (1, 2), (2, 1), (0, 2)):
                sx, sy = x + ox, y + oy
                if (sx, sy) not in occ and mc.on(sx, sy):
                    under = mc.get(sx, sy)
                    if under is not None:
                        u_mat, u_t = under
                        if u_mat == "foliage":
                            mc.P(sx, sy, "foliage", 0 if (ox <= 1 and oy <= 2) else min(u_t, 1))
                        elif u_mat in ("bark", "wood", "moss"):
                            mc.P(sx, sy, u_mat, 0)

    for (x, y) in occ:
        g = temp.get(x, y)
        if g is not None:
            mc.P(x, y, g[0], g[1])


def paint_bark_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_left: bool = True,
    top_plane: bool = False,
    seed: int = 0,
) -> None:
    """Sculpt a chunky 3/4 gnarled bark limb/trunk/root along `(x, y, radius)` control points."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)) * 2.2)))
        for s in range(steps + 1):
            u = s / float(steps)
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = max(1.6, r0 + (r1 - r0) * u)
            w = max(3, int(round(rad * 2.0)))
            h = max(3, int(round(rad * (1.32 if top_plane else 1.05))))
            ix0 = int(round(cx - w * 0.5))
            iy0 = int(round(cy - h * 0.5))
            for dy in range(h):
                for dx in range(w):
                    px, py = ix0 + dx, iy0 + dy
                    if w >= 5 and h >= 4 and dy in (0, h - 1) and dx in (0, w - 1):
                        continue
                    fx = dx / float(max(1, w - 1))
                    fy = dy / float(max(1, h - 1))
                    # Diagonal bark furrow flow
                    grain = ((px + py // 2 + seed) // 3) % 3
                    if top_plane:
                        if fy <= 0.38:
                            t = 3 if fx < 0.62 else 2
                        elif fy <= 0.70:
                            t = 2 if fx < 0.70 else 1
                        else:
                            t = 1 if fx < 0.30 else 0
                    else:
                        if lit_left:
                            if fx <= 0.15:
                                t = 2
                            elif fx <= 0.46:
                                t = 3 if grain != 0 else 2
                            elif fx <= 0.74:
                                t = 2 if grain != 1 else 1
                            else:
                                t = 0 if fx >= 0.86 else 1
                        else:
                            if fx <= 0.24:
                                t = 2 if grain != 0 else 1
                            elif fx <= 0.60:
                                t = 1
                            else:
                                t = 0
                    mc.P(px, py, "bark", t)


def paint_stone_34(mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, seed: int = 0) -> None:
    """Paint a chunky 3/4 mossy slate rock with clear 35-45% top plane (stone ramp 0..4)."""
    for dy in range(top_h):
        inset = 1 if (dy == 0 and w >= 5) else 0
        for dx in range(inset, w - inset):
            t = 4 if (dx < int(w * 0.65) and dy < top_h - 1) else 3
            if dy == top_h - 1 and dx < w - 2:
                t = 4
            mc.P(x + dx, y + dy, "stone", t)
    for dy in range(front_h):
        py = y + top_h + dy
        inset = 1 if (dy == front_h - 1 and w >= 6) else 0
        for dx in range(inset, w - inset):
            if dy == front_h - 1:
                t = 0
            elif dx >= w - 2:
                t = 0 if dy >= front_h - 2 else 1
            elif dx <= 1:
                t = 2
            else:
                t = 2 if ((dx // 3 + dy // 2 + seed) % 2 == 0) else 1
            mc.P(x + dx, py, "stone", t)


def paint_bellflower(mc: MaterialCanvas, cx: int, cy: int, *, lean: int = 1) -> None:
    """Paint a dainty, chunky 4x4 nodding glowing bellflower cup (narrow dome -> flared glowing skirt)."""
    # 2x1 green calyx cap
    mc.R(cx, cy - 1, 2, 1, "foliage", 4)
    # Narrow 2-3px upper bell dome (periwinkle + violet shadow)
    mc.R(cx, cy, 2, 1, "bloom", 2)
    mc.P(cx + (2 if lean >= 0 else -1), cy, "bloom", 1 if lean >= 0 else 2)
    # Mid bell cup
    if lean >= 0:
        mc.R(cx - 1, cy + 1, 3, 1, "bloom", 2)
        mc.P(cx + 2, cy + 1, "bloom", 1)
        # Flared 4px glowing cream lantern mouth + 2px clapper drop
        mc.R(cx - 1, cy + 2, 4, 1, "bloom", 3)
        mc.R(cx, cy + 3, 2, 1, "bloom", 3)
    else:
        mc.R(cx - 1, cy + 1, 2, 1, "bloom", 2)
        mc.P(cx + 1, cy + 1, "bloom", 1)
        mc.R(cx - 2, cy + 2, 4, 1, "bloom", 3)
        mc.R(cx - 1, cy + 3, 2, 1, "bloom", 3)


def despeckle_canvas(mc: MaterialCanvas) -> None:
    """Eliminate any isolated 1px tone island so every pixel belongs to a >=2px contiguous cluster."""
    for _ in range(3):
        changes: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                neighbors: list[tuple[str, int]] = []
                same = 0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                    nb = mc.get(x + ox, y + oy)
                    if nb is not None:
                        neighbors.append(nb)
                        if nb == cur:
                            same += 1
                if same == 0 and neighbors:
                    best = max(set(neighbors), key=neighbors.count)
                    changes.append((x, y, best[0], best[1]))
        if not changes:
            break
        for x, y, m, t in changes:
            mc.P(x, y, m, t)


def build_elder_split_sanctuary(ramps: PaletteRamps) -> MaterialCanvas:
    """Build `bd-eco-elder-split-sanctuary` (80x80 px, 5x5 tiles)."""
    mc = MaterialCanvas(80, 80, ramps)

    # ── 1. Deep Background Crown Lobes (Unifying the Giant Cathedral Canopy) ──
    paint_canopy_lobe(mc, 39, 12, 16, 10, tone_shift=-1, seed=101, cast_shadow=False)
    paint_canopy_lobe(mc, 42, 22, 14, 9, tone_shift=-1, seed=115, cast_shadow=False)

    # ── 2. Unified Upper Elder Bole Splitting into Two Massive 3/4 Trunk Wings ──
    # Upper central trunk union before the ancient cleft splits open (y=28..45)
    paint_bark_limb(
        mc,
        [(26, 33, 7.5), (33, 37, 9.0), (39, 38, 9.2), (46, 37, 8.8), (53, 33, 7.2)],
        lit_left=True,
        seed=13,
    )
    # Reinforce solid left & right split trunk walls so no stray sky pinholes pierce the bole
    paint_bark_limb(mc, [(29, 36, 5.2), (26, 48, 5.4), (24, 60, 5.8)], lit_left=True, seed=19)
    paint_bark_limb(mc, [(49, 36, 5.0), (52, 48, 5.4), (54, 60, 5.6)], lit_left=False, seed=43)

    # Left split elder wing: curves outward-left at waist then flares into heavy base (x=15..32)
    paint_bark_limb(
        mc,
        [(20, 24, 4.4), (24, 33, 5.8), (22, 44, 7.0), (20, 55, 7.4), (22, 66, 7.8)],
        lit_left=True,
        seed=17,
    )
    # Far-left spreading lower bough
    paint_bark_limb(
        mc,
        [(20, 42, 4.2), (13, 36, 3.4), (8, 31, 2.5)],
        lit_left=True,
        seed=31,
    )

    # Right split elder wing: staggered 3-4px higher at base for true 3/4 diagonal cleft depth
    paint_bark_limb(
        mc,
        [(60, 24, 4.2), (55, 33, 5.6), (56, 44, 6.6), (57, 54, 7.0), (55, 63, 7.2)],
        lit_left=False,
        seed=41,
    )
    # Ancient broken deadwood snag on outer right flank with 3/4 lit heartwood cut plane!
    paint_bark_limb(mc, [(60, 49, 3.0), (65, 45, 2.5)], lit_left=False, seed=53)
    mc.R(63, 43, 5, 2, "wood", 3)
    mc.R(64, 45, 4, 1, "wood", 2)

    # ── 3. Carve the Organic Teardrop / V-Shaped 3/4 Cleft Hollow (`y = 35..66`) ──
    # Narrow gnarled lightning-split crack at y=35 widening gracefully into a deep mossy sanctuary cave!
    for y in range(35, 67):
        t = (y - 35) / 31.0  # 0.0 at top of split -> 1.0 at mossy sanctuary floor
        # Organic curved cleft boundaries (staggered slightly right as it descends)
        half_w = 2.0 + 11.5 * (t ** 0.78)
        center_x = 38.0 + 1.5 * math.sin(t * 2.6)
        x_left = int(round(center_x - half_w))
        x_right = int(round(center_x + half_w))

        # Left rolled callus-bark rim (shaded inner overhang)
        mc.R(x_left - 2, y, 2, 1, "bark", 1)
        mc.R(x_left, y, 2, 1, "bark", 0)

        # Deep cave hollow core (#071d1b deepest shade + subtle #2e2016 vertical inner wood ribs)
        inner_r = max(x_left + 2, x_right - 4)
        for hx in range(x_left + 2, inner_r):
            if y < 39 or hx in (x_left + 3, inner_r - 1):
                mc.P(hx, y, "bark", 0)
            else:
                mc.P(hx, y, "foliage", 0)

        # 3/4 Inner Wall of RIGHT Split Wing: faces UP-LEFT into 45-deg sunlight!
        # Shows 4-5px thick exposed heartwood thickness along the curved inner cleft wall!
        wall_w = 3 if y < 41 else 4 if y < 48 else 5
        for wx in range(inner_r, inner_r + wall_w):
            if wx == inner_r:
                mc.P(wx, y, "wood", 1 if y < 42 else 2)
            elif wx <= inner_r + wall_w - 2:
                hi = (y > 41) and (((y + wx) // 3) % 2 == 0)
                mc.P(wx, y, "wood", 3 if hi else 2)
            else:
                mc.P(wx, y, "bark", 1)

    # Flowing gnarled bark highlights on left sun-facing trunk & callus ridge
    paint_bark_limb(mc, [(18, 43, 2.2), (17, 52, 2.4), (19, 61, 2.4)], lit_left=True, seed=88)
    mc.R(23, 38, 3, 6, "bark", 3)
    mc.R(21, 46, 3, 7, "bark", 3)
    mc.R(22, 56, 3, 7, "bark", 3)

    # Moss tuft nestled right at the upper V-crotch of the split (x=35..42, y=33..36)
    paint_stepped_tuft(mc, 34, 33, 8, 3, "moss", 4, hi_rows=1, notch_seed=5)

    # ── 4. Flaring 3/4 Buttress Roots (Staggered Y-depth, 35-45% lit top planes) ──
    paint_bark_limb(mc, [(17, 62, 3.6), (11, 65, 2.8), (7, 68, 2.0)], top_plane=True, seed=61)
    paint_bark_limb(mc, [(19, 65, 4.2), (14, 70, 3.2), (10, 72, 2.2)], top_plane=True, seed=67)
    paint_bark_limb(mc, [(23, 66, 4.4), (22, 72, 3.5), (26, 74, 2.6)], top_plane=True, seed=71)

    paint_bark_limb(mc, [(60, 60, 3.6), (66, 63, 2.8), (71, 66, 2.0)], top_plane=True, seed=73)
    paint_bark_limb(mc, [(54, 63, 4.2), (56, 68, 3.2), (52, 70, 2.4)], top_plane=True, seed=79)

    # ── 5. Trunk Moss Pads & Snugly Seated Bracket Shelf Fungi ──
    paint_stepped_tuft(mc, 15, 48, 8, 4, "moss", 4, hi_rows=2, notch_seed=12)
    paint_stepped_tuft(mc, 16, 65, 8, 4, "moss", 4, hi_rows=2, notch_seed=14)
    paint_stepped_tuft(mc, 52, 62, 7, 3, "moss", 3, hi_rows=1, notch_seed=18)

    # Bracket shelf fungi seated snugly on the right trunk bark contour (x=55..62, y=52..59)
    mc.R(58, 52, 4, 1, "fungi", 3)
    mc.R(57, 53, 5, 1, "fungi", 2)
    mc.R(58, 54, 4, 1, "fungi", 0)

    mc.R(56, 56, 4, 1, "fungi", 3)
    mc.R(55, 57, 6, 1, "fungi", 2)
    mc.R(56, 58, 5, 1, "fungi", 1)
    mc.R(57, 59, 4, 1, "fungi", 0)

    # ── 6. Mossy Sanctuary Floor, 3/4 Slate Threshold Stones & Glowing Bellflower Patch ──
    paint_stepped_tuft(mc, 27, 61, 23, 5, "moss", 2, hi_rows=1, notch_seed=21)
    paint_stepped_tuft(mc, 26, 65, 25, 5, "moss", 3, hi_rows=1, notch_seed=25)
    paint_stepped_tuft(mc, 28, 68, 21, 5, "moss", 3, hi_rows=2, notch_seed=29)
    # Softly illuminated lime-gold moss pillow beneath the glowing bellflowers
    paint_stepped_tuft(mc, 31, 63, 15, 5, "moss", 4, hi_rows=3, lo_bottom=False, notch_seed=33)
    mc.R(34, 64, 9, 3, "moss", 5)
    mc.R(35, 67, 7, 2, "moss", 5)

    # Staggered 3/4 mossy slate threshold boulders framing the cleft base
    paint_stone_34(mc, 27, 70, 9, 2, 3, seed=3)   # Front-left threshold stone (y=70..74)
    paint_stone_34(mc, 46, 67, 7, 2, 3, seed=7)   # Staggered right cleft stone (y=67..71)
    mc.R(27, 69, 4, 2, "moss", 4)
    mc.R(27, 69, 3, 1, "moss", 5)

    # Chunky 2-3px basal rosette leaves & gracefully curved 2px arching bellflower stems
    mc.R(30, 62, 4, 2, "foliage", 3)
    mc.R(43, 62, 4, 2, "foliage", 3)
    # Arching Stem 1 -> Hero upper-center Bell A at (36, 51)
    for sx, sy in ((35, 62), (34, 60), (34, 58), (34, 56), (35, 54), (35, 52), (36, 50)):
        mc.R(sx, sy, 2, 2, "foliage", 3)
        mc.P(sx, sy, "foliage", 4)
    # Arching Stem 2 -> Mid-right nodding Bell B at (42, 56)
    for sx, sy in ((39, 62), (40, 60), (41, 58), (42, 55)):
        mc.R(sx, sy, 2, 2, "foliage", 3)
        mc.P(sx, sy, "foliage", 4)
    # Arching Stem 3 -> Mid-left nodding Bell C at (31, 57)
    for sx, sy in ((33, 62), (32, 60), (31, 58), (31, 56)):
        mc.R(sx, sy, 2, 2, "foliage", 3)
        mc.P(sx, sy, "foliage", 4)

    # 4 Glowing Bellflower Blossoms cradled inside the dark hollow
    paint_bellflower(mc, 36, 51, lean=1)   # Bell A: tall central lantern bell
    paint_bellflower(mc, 42, 56, lean=1)   # Bell B: nodding right bell
    paint_bellflower(mc, 31, 57, lean=-1)  # Bell C: nodding left bell
    # Bell D: lower glowing bud nestled above illuminated moss (x=37..39, y=61..63)
    mc.R(37, 60, 2, 2, "bloom", 2)
    mc.P(39, 61, "bloom", 1)
    mc.R(37, 62, 3, 2, "bloom", 3)

    # Warm fallen pollen/dew glow accents on moss (2x1 clusters, zero 1px noise)
    mc.R(32, 65, 2, 1, "fungi", 3)
    mc.R(42, 65, 2, 1, "fungi", 2)

    # ── 7. Overlapping Stepped Keyaki Canopy Masses (8 Distinct 3D Foliage Clusters) ──
    paint_canopy_lobe(mc, 65, 28, 12, 10, tone_shift=-1, seed=202, cast_shadow=True)
    paint_canopy_lobe(mc, 55, 14, 14, 10, tone_shift=0, seed=303, cast_shadow=True)
    paint_canopy_lobe(mc, 14, 26, 11, 10, tone_shift=0, seed=404, cast_shadow=True)
    paint_canopy_lobe(mc, 25, 12, 15, 10, tone_shift=0, seed=505, cast_shadow=True)
    paint_canopy_lobe(mc, 51, 25, 12, 9, tone_shift=0, seed=606, cast_shadow=True)
    paint_canopy_lobe(mc, 28, 24, 13, 9, tone_shift=0, seed=707, cast_shadow=True)
    # Lower cascading foliage drapes framing the massive gnarled boughs
    paint_canopy_lobe(mc, 16, 35, 8, 6, tone_shift=0, seed=808, cast_shadow=True)
    paint_canopy_lobe(mc, 63, 36, 8, 6, tone_shift=-1, seed=909, cast_shadow=True)

    # ── 8. Grounded 2px Opaque Contact Shadows under Staggered Roots & Threshold Stones ──
    mc.foot_shadow(7, 69, 8, h=2, mat="foliage", t=0)
    mc.foot_shadow(10, 73, 10, h=2, mat="foliage", t=0)
    mc.foot_shadow(20, 75, 17, h=2, mat="foliage", t=0)
    mc.foot_shadow(36, 73, 11, h=2, mat="foliage", t=0)
    mc.foot_shadow(46, 71, 14, h=2, mat="foliage", t=0)
    mc.foot_shadow(61, 67, 11, h=2, mat="foliage", t=0)

    # ── 9. Guarantee Zero 1px Confetti / Salt-and-Pepper Speckles ──
    despeckle_canvas(mc)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_JSON)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    out_png = PIECES_DIR / "bd-eco-elder-split-sanctuary.png"
    mc = build_elder_split_sanctuary(ramps)
    mc.save(out_png)
    print(f"Generated {out_png} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
