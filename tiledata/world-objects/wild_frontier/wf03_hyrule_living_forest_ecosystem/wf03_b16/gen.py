#!/usr/bin/env python3
"""wf03_b16 generator — wild_frontier living forest ecosystem (OPRN v5 + Derek Yu v3.1).

Target:
  - wf-w03-elder-korok-hollow (96x96 px = 6x6 tiles, formClass=A, decal=False):
    Monumental 3/4 ancient hollow forest patriarch with mossy root stairs,
    warm glowing interior alcove, and sprawling multi-lobed keyaki crown.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b16/pieces"
)


def paint_disc(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, mat: str, t: int) -> None:
    """Chunky integer pixel disc helper for >=2-5px thick boughs, roots, and tuft stamps."""
    for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.05:
                c.P(x, y, mat, t)


def paint_root_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str = "cedar",
    body_mat: str = "wood",
    dark_mat: str = "darkwood",
    moss_top: bool = False,
    seed: int = 1,
) -> None:
    """Sculpt a chunky 3/4 gnarled root or bough (4-9px thick) with 45-deg top-left lighting."""
    samples: list[tuple[float, float, float]] = []
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.6))
        for k in range(steps + 1):
            u = k / steps
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u))

    for x, y, r in samples:
        paint_disc(c, x + 0.5, y + 0.8, r, r * 0.88, dark_mat, 1)
    for idx, (x, y, r) in enumerate(samples):
        bt = 3 if (idx // 4 + seed) % 3 != 0 else 2
        paint_disc(c, x, y, max(1.3, r - 0.5), max(1.2, r * 0.78), body_mat, bt)
    for idx, (x, y, r) in enumerate(samples):
        if r >= 1.8:
            lt = 4 if (idx // 5 + seed) % 2 == 0 else 3
            paint_disc(c, x - r * 0.28, y - r * 0.30, max(1.1, r * 0.52), max(1.0, r * 0.44), lit_mat, lt)
            if moss_top and (idx // 5 + seed) % 3 != 2:
                mt = 4 if (idx // 6) % 2 == 0 else 3
                paint_disc(c, x - r * 0.22, y - r * 0.38, max(1.1, r * 0.45), max(1.0, r * 0.35), "moss", mt)


def stamp_leaf_tuft(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    *,
    mat: str,
    hi_t: int,
    mid_t: int,
    lo_t: int,
    variant: int = 0,
    sunlit_edge: bool = False,
) -> None:
    """Stamp a crisp stepped Keyaki leaf-fan cluster (5-7px wide x 3-4px tall)."""
    hw, hh = max(2, w // 2), max(1, h // 2)
    na, nb = (variant % 3) - 1, ((variant // 3) % 3) - 1
    for dy in range(-hh, hh + 1):
        if dy == -hh:
            sl, sr = max(1, hw - 1 + (1 if na < 0 else 0)), max(1, hw - 1 + (1 if nb > 0 else 0))
        elif dy == hh:
            sl, sr = max(1, hw - 1), max(1, hw - (0 if na >= 0 else 1))
        else:
            sl, sr = hw, hw
        for dx in range(-sl, sr + 1):
            if w >= 6 and dy == -hh and dx == na:
                continue
            bias = (-dx * 0.55) + (-dy * 0.95)
            t = hi_t if bias >= 0.85 else (mid_t if bias >= -0.45 else lo_t)
            if sunlit_edge and t < 3:
                t = 3
            c.P(cx + dx, cy + dy, mat, t)


def sculpt_canopy_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    tone_bias: int = 0,
    sun_crest: bool = True,
    seed: int = 10,
) -> None:
    """Sculpt one 3D overlapping canopy mass from stepped Keyaki leaf-tuft shingles.

    Zero smooth radial blob() rings; crisp inter-lobe dark bottom-right undercuts;
    selective outlining (sunlit top-left crests never wrapped in dark 0..1 rings).
    """
    def lobe_half_w(ty: int) -> int:
        ny = (ty - cy) / max(1.0, float(ry))
        if abs(ny) >= 1.0:
            return 0
        scallop = ((h32(int((ny + 1.2) * 4.2), seed, 31) % 3) - 1) * 1.2
        return max(0, int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny)) + scallop)))

    # 1. Connected stepped core & bottom-right inter-lobe shadow undercut (prevents sky pinholes)
    for y in range(cy - ry + 2, cy + ry):
        hw = max(0, lobe_half_w(y) - 2)
        if hw < 2:
            continue
        ny = (y - cy) / max(1.0, float(ry))
        for x in range(cx - hw, cx + hw + 1):
            nx = (x - cx) / max(1.0, float(rx))
            lit = (-nx * 0.58) + (-ny * 0.82)
            ct = 3 if lit > 0.2 else (2 if lit > -0.25 else 1)
            c.P(x, y, "foliage", max(0, ct + tone_bias))
            # Shaded bottom-right overhang tuck separating this lobe from behind/below
            if ny > 0.32 or (nx > 0.45 and ny > -0.1):
                c.P(x + 1, y + 2, "foliage", 0 if ny > 0.55 else 1)

    # 2. Overlapping Keyaki leaf-tuft shingle rows (bottom-to-top so sunlit upper tufts overhang)
    rows = list(range(cy + ry - 2, cy - ry + 1, -3))
    for r_idx, ty in enumerate(rows):
        ny = (ty - cy) / max(1.0, float(ry))
        bh = lobe_half_w(ty)
        if bh < 3:
            continue
        stagger = (r_idx % 2) * 2
        for tx in range(cx - bh + 1 + stagger, cx + bh, 3):
            nx = (tx - cx) / max(1.0, float(rx))
            jx = (h32(tx, ty, seed + 41) % 3) - 1
            jy = (h32(tx, ty, seed + 53) % 2)
            # Clamp jitter inside lobe bounds so zero tufts detach as floating islands
            px = max(cx - bh + 1, min(cx + bh - 1, tx + jx))
            py = ty + jy
            lit = (-nx * 0.60) + (-ny * 0.82)
            top_left_rim = (ny < -0.22 and nx < 0.35) or (nx < -0.42 and ny < 0.22)

            if lit > 0.56 and sun_crest:
                if (h32(tx // 4, ty // 3, seed + 71) % 5) == 0:
                    mat, hi_t, mid_t, lo_t = "moss", 5, 4, 3
                else:
                    mat, hi_t, mid_t, lo_t = "foliage", 6, 5, 4
            elif lit > 0.16:
                mat = "foliage"
                hi_t, mid_t, lo_t = min(6, 5 + tone_bias), max(3, 4 + tone_bias), max(2, 3 + tone_bias)
            elif lit > -0.26:
                mat = "foliage"
                hi_t, mid_t, lo_t = max(2, 4 + tone_bias), max(2, 3 + tone_bias), max(1, 2 + tone_bias)
            else:
                mat = "foliage"
                hi_t, mid_t, lo_t = max(1, 3 + tone_bias), max(1, 2 + tone_bias), max(0, 1 + tone_bias)

            tw = 7 if (h32(tx, ty, seed + 97) % 3 == 0) else 5
            stamp_leaf_tuft(
                c,
                px,
                py,
                tw,
                4 if tw == 7 else 3,
                mat=mat,
                hi_t=hi_t,
                mid_t=mid_t,
                lo_t=lo_t,
                variant=h32(tx, ty, seed + 109),
                sunlit_edge=top_left_rim and sun_crest,
            )


def paint_mossy_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 7) -> None:
    """Chunky 3/4 forest boulder with ~42% top plane, moss cap, 1px bevel, and shaded front."""
    top_h = max(3, int(round(h * 0.42)))
    front_h = max(3, h - top_h)
    for dy in range(front_h):
        inset = 1 if dy == front_h - 1 else 0
        for dx in range(inset, w - inset):
            _, t = tex_cluster(x + dx, y + top_h + dy, "stone", 2 if dx < w * 0.65 else 1, s=seed, scale=3)
            c.P(x + dx, y + top_h + dy, "stone", max(1, min(4, t - (1 if dy == 0 else 0))))
    for dy in range(top_h):
        inset = 1 if dy == 0 else 0
        for dx in range(inset, w - inset):
            _, t = tex_cluster(x + dx, y + dy, "stone", 4, s=seed + 5, scale=3)
            if dy == top_h - 1 and inset < dx < w - 1:
                t = 5
            c.P(x + dx, y + dy, "stone", max(3, min(5, t)))
    mw = max(4, int(w * 0.68))
    for dy in range(max(2, top_h - 1)):
        for dx in range(1, mw):
            if not (dy == 0 and dx in (1, mw - 1)):
                c.P(x + dx, y + dy, "moss", 4 if (dx + dy < mw // 2 + 1) else 3)


def paint_shelf_fungus(c: MaterialCanvas, cx: int, cy: int, rx: int, *, mat: str = "orange") -> None:
    """Chunky 3/4 bracket mushroom with clear top cap plane and dark gill underside."""
    for dx in range(-rx, rx + 1):
        c.P(cx + dx, cy + 2, "wood", 1)
        if abs(dx) <= rx - 1:
            c.P(cx + dx, cy + 1, mat, 2)
    for dy in (-1, 0):
        span = rx - (1 if dy == -1 else 0)
        for dx in range(-span, span + 1):
            c.P(cx + dx, cy + dy, mat, 5 if (dx <= 0 and dy == -1) else (4 if dx < span else 3))


def paint_cap_mushroom(c: MaterialCanvas, sx: int, sy: int, *, cap_mat: str = "red", big: bool = True) -> None:
    """Forest floor toadstool with >=2px thick lit/shaded stalk and 3/4 domed cap."""
    sh, rx = (3, 3) if big else (2, 2)
    for dy in range(sh):
        c.P(sx, sy - dy, "cream", 5)
        c.P(sx + 1, sy - dy, "cream", 3)
    cy = sy - sh
    for dx in range(-rx + 1, rx + 1):
        c.P(sx + dx, cy, cap_mat, 2)
        c.P(sx + dx, cy - 1, cap_mat, 4 if dx <= 0 else 3)
    for dx in range(-rx + 2, rx):
        c.P(sx + dx, cy - 2, cap_mat, 5 if dx <= 0 else 4)
    if big:
        c.P(sx - 1, cy - 2, "cream", 6)
        c.P(sx + 1, cy - 1, "cream", 5)


def build_elder_korok_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(96, 96, ramps)

    # ── 1. Heavy Gnarled Upper Boughs (Y = 30..50, visible in canopy gaps) ─
    paint_root_limb(c, [(38, 47, 5.8), (24, 41, 4.8), (13, 35, 3.5)], moss_top=True, seed=11)
    paint_root_limb(c, [(56, 48, 5.8), (70, 42, 4.8), (82, 36, 3.5)], seed=19)
    paint_root_limb(c, [(46, 44, 6.2), (43, 30, 4.6)], seed=23)

    # ── 2. Monumental Gnarled Trunk Body (X = 21..75, Y = 40..85) ─────────
    for y in range(40, 85):
        v = (y - 40) / 44.0
        left_x = int(round(27 - 5.5 * (v ** 1.25) + 1.1 * math.sin(y * 0.22)))
        right_x = int(round(67 + 7.0 * (v ** 1.35) + 1.3 * math.cos(y * 0.19)))
        for x in range(left_x, right_x + 1):
            if x > 62 and y < 44:
                continue
            u = (x - left_x) / max(1.0, float(right_x - left_x))
            warp = x + int(round((v - 0.3) * (u - 0.45) * 14))
            ridge_id, in_seam = warp // 4, (warp % 4) == 3
            pvar = (h32(ridge_id, y // 6, 37) % 3) - 1

            if u < 0.10:
                mat, t = ("cedar", 4) if y < 68 else ("wood", 3)
            elif u < 0.36:
                mat = "cedar" if not in_seam else "wood"
                t = (4 + max(0, pvar)) if not in_seam else 2
            elif u < 0.68:
                mat, t = "wood", (3 + pvar) if not in_seam else 1
            elif u < 0.88:
                mat = "wood" if not in_seam else "darkwood"
                t = (2 + min(0, pvar)) if not in_seam else 1
            else:
                mat, t = "darkwood", 1
            if y < 46:
                t = max(1, t - 1)
            c.P(x, y, mat, max(1, t))
            # Clamped moss patches strictly ON sunlit left trunk bark (zero floating pixels)
            if 47 <= y <= 63 and 0.04 <= u <= 0.19 and (y // 4 + ridge_id) % 2 == 0:
                c.P(x, y, "moss", 4 if u < 0.12 else 3)

    # ── 3. True 3/4 Staggered Hollow Alcove & Warm Sanctuary Glow ─────────
    def arch_bounds(y: int) -> tuple[int, int] | None:
        if y < 49 or y > 81:
            return None
        if y < 58:
            t = (58 - y) / 9.0
            sh = int(round(12.5 * (t ** 1.55)))
            lx, rx = 34 + int(round(sh * 0.82)), 59 - sh
        else:
            lx, rx = 34 - (1 if y > 68 else 0), 59 + (1 if y > 70 else 0)
        return (lx, rx) if rx - lx >= 4 else None

    for y in range(49, 82):
        b = arch_bounds(y)
        if b is None:
            continue
        lx, rx = b
        top_b = arch_bounds(y - 3)
        for x in range(lx, rx + 1):
            is_soffit = top_b is None or x < top_b[0] or x > top_b[1]
            is_left_wall = (x - lx) < 5 and y >= 54
            if is_soffit:
                st = 3 if (y >= 52 and 40 <= x <= 53) else 2
                c.P(x, y, "floorwood" if st == 3 else "darkwood", st)
            elif is_left_wall:
                dl = x - lx
                lt = 4 if (dl >= 3 and 60 <= y <= 75) else (3 if dl >= 1 else 2)
                c.P(x, y, "floorwood" if lt >= 3 else "wood", lt)
            elif y >= 72:
                # 3/4 horizontal sanctuary floor plane with warm lantern pool
                dg = abs(x - 49) * 0.7 + abs(y - 74) * 1.3
                if dg < 5.0:
                    c.P(x, y, "yellow", 4 if dg < 2.6 else 3)
                elif dg < 9.2:
                    c.P(x, y, "floorwood", 5 if y < 76 else 4)
                else:
                    c.P(x, y, "floorwood", 4 if x < 54 else 3)
            else:
                # Vertical heartwood plank ribs lit warmly from the lantern (zero checkerboard!)
                plank, seam = (x - 36) // 4, ((x - 36) % 4) == 3
                hearth_d = abs(x - 50) * 0.85 + abs(y - 64) * 0.95
                if hearth_d < 5.2:
                    c.P(x, y, "orange", 4 if not seam else 3)
                elif hearth_d < 9.0:
                    c.P(x, y, "floorwood", (4 if plank % 2 == 0 else 3) if not seam else 2)
                elif hearth_d < 13.0:
                    c.P(x, y, "wood", 3 if not seam else 2)
                else:
                    c.P(x, y, "darkwood", 3 if not seam else 2)

    # Knotted ancient bark arch brow framing the 3/4 staggered opening
    paint_root_limb(
        c,
        [(29, 77, 3.6), (31, 61, 3.8), (37, 50, 4.0), (47, 47, 4.2), (57, 51, 4.2), (62, 64, 4.0), (62, 82, 4.2)],
        moss_top=True,
        seed=41,
    )
    for y in range(74, 81):
        for x in range(36, 58):
            if y == 74 and 43 <= x <= 53:
                c.P(x, y, "orange", 3)
            elif y >= 75:
                _, ft = tex_cluster(x, y, "floorwood", 4 if x < 53 else 3, s=61, scale=3)
                c.P(x, y, "floorwood", max(3, min(5, ft)))

    # ── 4. Interior Sanctuary Shrine: 3/4 Altar, Amber Lantern & Korok Totem
    c.box3(46, 68, 9, 3, 4, "cedar", tt=4, ft=2, seed=14)
    c.R(48, 63, 5, 5, "orange", 4)
    c.R(49, 62, 3, 6, "yellow", 4)
    c.R(49, 64, 3, 3, "yellow", 5)
    c.R(50, 64, 2, 2, "cream", 6)
    c.R(48, 67, 5, 2, "wood", 3)
    c.HL(49, 61, 3, "wood", 4)
    # Little Korok leaf-spirit wooden totem beside the altar
    c.R(41, 69, 3, 6, "cedar", 4)
    c.VL(43, 69, 6, "wood", 2)
    c.R(40, 66, 5, 3, "foliage", 4)
    c.R(40, 65, 2, 2, "moss", 5)
    c.R(43, 65, 2, 2, "foliage", 5)
    c.P(41, 67, "darkwood", 1)
    c.P(43, 67, "darkwood", 1)

    # ── 5. Splayed Buttress Roots, 3/4 Boulders & Mossy Root Stairs ───────
    paint_mossy_boulder(c, 9, 75, 13, 10, seed=12)
    paint_root_limb(c, [(25, 67, 4.5), (19, 73, 4.0), (12, 76, 3.2), (7, 81, 2.4)], moss_top=True, seed=52)
    paint_mossy_boulder(c, 77, 77, 12, 9, seed=29)
    paint_root_limb(c, [(69, 64, 5.2), (76, 72, 4.6), (83, 77, 3.6), (89, 82, 2.5)], moss_top=True, seed=63)
    paint_root_limb(c, [(64, 70, 5.4), (69, 79, 4.8), (75, 86, 3.8), (81, 89, 2.6)], moss_top=True, seed=74)

    stair_specs = [
        (36, 77, 19, 4, 2, True),
        (33, 81, 19, 4, 2, True),
        (30, 85, 18, 4, 2, False),
        (27, 89, 17, 3, 2, False),
    ]
    for idx, (sx, sy, sw, top_d, front_h, warm) in enumerate(stair_specs):
        for dy in range(top_d):
            for dx in range(sw):
                if (dy in (0, top_d - 1)) and (dx in (0, sw - 1)):
                    continue
                if (dx < 5) or (dx > sw - 6) or ((dx // 3 + idx) % 3 == 0 and not warm):
                    mt = 5 if (dy == top_d - 1 and dx < sw - 3) else (4 if dx < sw // 2 else 3)
                    c.P(sx + dx, sy + dy, "moss", mt)
                else:
                    mat = "floorwood" if (warm and 4 <= dx <= sw - 5) else "cedar"
                    _, wt = tex_cluster(sx + dx, sy + dy, mat, 5 if dy == top_d - 1 else 4, s=80 + idx, scale=3)
                    c.P(sx + dx, sy + dy, mat, max(3, min(5, wt)))
        for rdy in range(front_h):
            for dx in range(1, sw - 1):
                c.P(sx + dx, sy + top_d + rdy, "wood" if (dx // 4 + idx) % 2 == 0 else "flagstone", 1 if rdy == 0 else 2)

    paint_root_limb(c, [(28, 72, 4.4), (25, 80, 4.0), (22, 87, 3.4), (18, 91, 2.5)], moss_top=True, seed=88)
    paint_root_limb(c, [(59, 76, 4.6), (55, 83, 4.2), (50, 89, 3.5), (46, 92, 2.6)], moss_top=True, seed=95)

    # ── 6. Shelf Bracket Fungi & Forest Toadstools ────────────────────────
    paint_shelf_fungus(c, 70, 58, 4, mat="orange")
    paint_shelf_fungus(c, 73, 63, 3, mat="yellow")
    paint_shelf_fungus(c, 68, 67, 3, mat="orange")
    paint_shelf_fungus(c, 24, 65, 3, mat="orange")
    paint_cap_mushroom(c, 55, 90, cap_mat="red", big=True)
    paint_cap_mushroom(c, 59, 91, cap_mat="orange", big=False)
    paint_cap_mushroom(c, 16, 86, cap_mat="red", big=False)

    # ── 7. Sprawling Multi-Lobed Keyaki Crown (8 Overlapping 3D Masses) ───
    sculpt_canopy_lobe(c, 70, 25, 20, 12, tone_bias=-1, sun_crest=False, seed=101)
    sculpt_canopy_lobe(c, 78, 36, 14, 9, tone_bias=-1, sun_crest=False, seed=113)
    sculpt_canopy_lobe(c, 17, 34, 13, 9, tone_bias=0, sun_crest=True, seed=127)
    sculpt_canopy_lobe(c, 25, 20, 17, 11, tone_bias=0, sun_crest=True, seed=139)
    sculpt_canopy_lobe(c, 62, 16, 16, 11, tone_bias=0, sun_crest=True, seed=151)
    sculpt_canopy_lobe(c, 57, 30, 16, 10, tone_bias=0, sun_crest=True, seed=163)
    sculpt_canopy_lobe(c, 32, 29, 16, 10, tone_bias=0, sun_crest=True, seed=179)
    sculpt_canopy_lobe(c, 43, 14, 19, 11, tone_bias=0, sun_crest=True, seed=197)

    # Chunky 2-3px hanging mossy lianas draping from lower boughs
    for vx, vy, vh in ((13, 41, 9), (26, 39, 8), (67, 39, 9), (83, 43, 7)):
        for dy in range(vh):
            sw = 1 if dy >= vh - 3 else 0
            c.P(vx + sw, vy + dy, "moss", 4 if dy < vh // 2 else 3)
            c.P(vx + 1 + sw, vy + dy, "foliage", 2 if dy < vh - 2 else 1)
            if dy < 3:
                c.P(vx - 1 + sw, vy + dy, "foliage", 3)

    # ── 8. Grounded 2px Opaque Contact Shadow (`foot_shadow` under base) ──
    for sx, sy, sw in ((7, 83, 17), (17, 90, 12), (26, 93, 25), (51, 91, 12), (71, 88, 17), (79, 85, 11)):
        c.foot_shadow(sx, sy, sw, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    target = OUT_DIR / "wf-w03-elder-korok-hollow.png"
    canvas = build_elder_korok_hollow(ramps)
    canvas.save(target)
    print(f"Generated {target} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
