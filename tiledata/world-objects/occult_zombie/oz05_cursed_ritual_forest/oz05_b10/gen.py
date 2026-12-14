#!/usr/bin/env python3
"""Generator for occult_zombie oz05_b10 micro-batch (1 sprite: oz-w05-grove-dead-bamboo).

Derek Yu v3.1 + OPRN v5 mode:
- Locked palette: occult-zombie.json (zero #000000)
- Multi-lobed 3D clay clusters, 3-5px chunky culms & creeping vines, true 3/4 hollow snapped tops
- Selective outlining (open sunlit top-left crowns, shaded bottom-right crevices, 2px grounded foot_shadow)
- Contiguous 3-8px value clusters, zero 1px salt-and-pepper noise
"""
from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/occult-zombie.json"
)
PIECES_DIR = Path(__file__).resolve().parent / "pieces"


def draw_organic_lobe_group(
    c: MaterialCanvas,
    clumps: list[tuple[float, float, float]],
    mat: str,
    *,
    base: int = 2,
    seed: int = 0,
    max_tone: int | None = None,
    min_tone: int = 0,
    crevice_mat: str | None = None,
) -> None:
    """Sculpt overlapping 3D clay lobes with open sunlit top-left edges and bottom-right sel-out."""
    n = c.ramp_len(mat)
    hi_cap = (n - 1) if max_tone is None else min(n - 1, max_tone)
    lo_cap = max(0, min_tone)
    c.blob(clumps, mat, base=base, s=seed, rim=None, light=(-0.65, -0.76))

    pts: set[tuple[int, int]] = set()
    cx_mean = sum(x for x, _, _ in clumps) / len(clumps)
    cy_mean = sum(y for _, y, _ in clumps) / len(clumps)
    for cx, cy, r in clumps:
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                dx = (x + 0.5 - cx) / max(r, 0.01)
                dy = (y + 0.5 - cy) / max(r, 0.01)
                if dx * dx + dy * dy <= 1.0 and 0 <= x < c.w and 0 <= y < c.h:
                    pts.add((x, y))
                    g = c.get(x, y)
                    if g and g[0] == mat:
                        c.P(x, y, mat, max(lo_cap, min(hi_cap, g[1])))

    # Selective bottom-right overhang shadow only (never wrap sunlit top-left crowns)
    for (x, y) in pts:
        dn_out = (x, y + 1) not in pts
        rt_out = (x + 1, y) not in pts
        up_out = (x, y - 1) not in pts
        lf_out = (x - 1, y) not in pts
        if dn_out and not up_out:
            if crevice_mat is not None and x >= cx_mean - 2:
                c.P(x, y, crevice_mat, 0)
            else:
                c.P(x, y, mat, lo_cap)
        elif rt_out and not lf_out and y >= cy_mean - 1:
            c.P(x, y, mat, min(hi_cap, lo_cap + 1))


def draw_ivy_spray(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    mat: str,
    *,
    base: int = 2,
    max_t: int = 4,
    seed: int = 0,
    droop_dir: int = 1,
) -> None:
    """Sculpt a non-spherical cascading dark creeping ivy cluster (5-6 irregular lobes + trailing leaf tips)."""
    clumps = [
        (cx - 2.6, cy - 0.8, 2.7),
        (cx + 0.4, cy - 1.6, 2.9),
        (cx + 2.8, cy - 0.3, 2.6),
        (cx - 1.2, cy + 1.5, 2.8),
        (cx + 1.8, cy + 1.7, 2.5),
        (cx + droop_dir * 2.4, cy + 3.0, 2.0),
    ]
    draw_organic_lobe_group(
        c,
        clumps,
        mat,
        base=base,
        seed=seed,
        max_tone=max_t,
        min_tone=0,
        crevice_mat="ink",
    )
    # Chunky 2px trailing pointed ivy leaf tips hanging below to break round contours
    tx = cx + droop_dir * 2
    c.R(tx, cy + 4, 2, 2, mat, max(1, base))
    c.P(tx + 1, cy + 5, mat, 0)
    c.R(cx - droop_dir * 2, cy + 3, 2, 2, mat, max(1, base - 1))


def draw_dry_bamboo_leaf_tuft(
    c: MaterialCanvas,
    ox: int,
    oy: int,
    mat: str,
    *,
    direction: int = -1,
) -> None:
    """Draw drooping 2-3px chunky lance-shaped dead dry bamboo leaf blades (never round cotton puffs)."""
    # Branchlet twig (2px thick)
    c.HL(min(ox, ox + direction * 4), oy, 5, "cedar", 4)
    c.HL(min(ox, ox + direction * 4), oy + 1, 5, "cedar", 2)

    # Three overlapping drooping lance-leaf clusters (each 2-3px wide, 5-7px long)
    blades = [
        (ox + direction * 2, oy, direction * 3, 6, 5, 3),
        (ox + direction * 4, oy - 1, direction * 4, 6, 4, 2),
        (ox + direction * 1, oy + 1, direction * 1, 7, 4, 2),
    ]
    for bx, by, dx_end, h_len, t_lit, t_shd in blades:
        for step in range(h_len):
            frac = step / float(max(1, h_len - 1))
            px = int(round(bx + dx_end * frac))
            py = by + step
            w = 3 if 1 <= step <= h_len - 3 else 2
            c.P(px, py, mat, t_lit if step < h_len - 1 else t_lit - 1)
            c.P(px + 1, py, mat, t_lit - 1 if step < 3 else t_shd)
            if w == 3:
                c.P(px + 2, py, mat, max(1, t_shd - 1))


def draw_bamboo_culm(
    c: MaterialCanvas,
    x_base: float,
    y_base: int,
    y_top: int,
    width: int,
    mat: str,
    *,
    lean_px: float = 0.0,
    lit_boost: int = 0,
    node_step: int = 7,
    node_offset: int = 3,
    snapped_hollow: bool = True,
    jagged_side: int = 1,
) -> None:
    """Draw a 3-5px thick 3/4 cylindrical dry bamboo stalk with chunky nodes and hollow 3/4 broken top."""
    n = c.ramp_len(mat)
    h = max(3, y_base - y_top)
    t_shd = max(0, min(n - 1, 1 + lit_boost))
    t_core = max(0, min(n - 1, 2 + lit_boost))
    t_mid = max(0, min(n - 1, 3 + lit_boost))
    t_lit = max(0, min(n - 1, 4 + lit_boost))
    t_hi = max(0, min(n - 1, 5 + lit_boost))

    for dy in range(h + 1):
        y = y_base - dy
        frac = dy / float(max(1, h))
        x0 = int(round(x_base + lean_px * frac))
        is_node_ridge = ((dy + node_offset) % node_step == 0) and (2 < dy < h - 2)
        is_node_crease = ((dy + node_offset) % node_step == node_step - 1) and (2 < dy < h - 2)

        if is_node_ridge:
            c.P(x0, y, mat, t_hi)
            for dx in range(1, width - 1):
                c.P(x0 + dx, y, mat, t_lit if dx <= width // 2 else t_mid)
            c.P(x0 + width - 1, y, mat, max(0, t_core - 1))
        elif is_node_crease:
            c.P(x0, y, mat, t_mid)
            for dx in range(1, width - 1):
                c.P(x0 + dx, y, mat, max(0, t_shd))
            c.P(x0 + width - 1, y, mat, max(0, t_shd - 1))
        else:
            for dx in range(width):
                if dx == 0:
                    tone = t_lit if dy > 2 else t_mid
                elif dx == 1 and width >= 4:
                    tone = t_hi if (dy % node_step in (1, 2) and lit_boost >= 0) else t_lit
                elif dx == width - 1:
                    tone = max(0, t_shd - (1 if lit_boost <= 0 else 0))
                elif dx == width - 2 and width >= 4:
                    tone = t_core
                else:
                    tone = t_mid
                c.P(x0 + dx, y, mat, tone)

    # 3/4 Broken / snapped hollow bamboo top plane
    x_top = int(round(x_base + lean_px))
    if snapped_hollow and width >= 4:
        for dx in range(width):
            c.P(x_top + dx, y_top - 1, mat, t_hi if dx < width - 1 else t_mid)
        for dx in range(width):
            if 1 <= dx <= width - 2:
                c.P(x_top + dx, y_top, "darkwood", 1)
            else:
                c.P(x_top + dx, y_top, mat, t_hi if dx == 0 else t_core)
        for dx in range(width):
            c.P(x_top + dx, y_top + 1, mat, t_hi if dx <= width // 2 else t_mid)
        sx = x_top if jagged_side <= 0 else x_top + width - 2
        c.P(sx, y_top - 2, mat, t_hi if jagged_side <= 0 else t_lit)
        c.P(sx + 1, y_top - 2, mat, t_lit if jagged_side <= 0 else t_core)
        c.P(sx, y_top - 3, mat, t_hi if jagged_side <= 0 else t_mid)
    else:
        c.P(x_top, y_top - 1, mat, t_hi)
        c.P(x_top + 1, y_top - 1, "darkwood", 1)
        if width >= 3:
            c.P(x_top + 2, y_top, mat, t_core)


def draw_fallen_culm(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    mat: str,
    *,
    lit_boost: int = 0,
) -> None:
    """Draw a 3-4px chunky fallen broken bamboo segment with 3/4 hollow end cap."""
    n = c.ramp_len(mat)
    t_hi = min(n - 1, 5 + lit_boost)
    t_lit = min(n - 1, 4 + lit_boost)
    t_mid = min(n - 1, 3 + lit_boost)
    t_shd = max(0, 1 + lit_boost)

    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for k in range(steps + 1):
        px = int(round(x0 + (x1 - x0) * k / steps))
        py = int(round(y0 + (y1 - y0) * k / steps))
        is_node = (k % 6 == 3)
        c.P(px, py - 1, mat, t_hi if is_node else t_lit)
        c.P(px, py, mat, t_lit if is_node else t_mid)
        c.P(px, py + 1, mat, t_shd)
        if k % 6 == 2:
            c.P(px, py, mat, t_shd)

    c.R(x1, y1 - 1, 2, 3, mat, t_lit)
    c.P(x1 + 1, y1, "darkwood", 0)
    c.P(x1 + 1, y1 + 1, mat, t_shd)


def draw_creeping_vine(
    c: MaterialCanvas,
    waypoints: list[tuple[int, int]],
    mat: str,
    *,
    lit_t: int = 3,
    mid_t: int = 2,
    shd_t: int = 0,
) -> None:
    """Draw a chunky 2-3px creeping dark ivy vine rope spiraling up dead bamboo stalks."""
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * k / steps))
            py = int(round(y0 + (y1 - y0) * k / steps))
            c.P(px, py, mat, lit_t)
            c.P(px + 1, py, mat, mid_t)
            c.P(px + 1, py + 1, mat, shd_t)


def generate_dead_bamboo_grove(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-grove-dead-bamboo (64x48): 말라죽은 잿빛 대나무 수풀."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Deep shadowed occult thicket interior backdrop mass (creates grove depth & squint-test core)
    draw_organic_lobe_group(
        c,
        [
            (17, 34, 7.5),
            (27, 31, 8.8),
            (37, 32, 8.5),
            (47, 35, 7.2),
            (23, 24, 6.5),
            (36, 25, 6.8),
        ],
        "foliage",
        base=1,
        seed=11,
        max_tone=2,
        min_tone=0,
        crevice_mat="ink",
    )

    # 2. Grounded 3/4 root & dry earth mound across the base (y=35..44, x=6..58)
    draw_organic_lobe_group(
        c,
        [
            (11, 40, 4.8),
            (19, 39, 5.8),
            (29, 40, 6.2),
            (39, 39, 5.8),
            (48, 40, 5.4),
            (54, 41, 4.0),
        ],
        "soil",
        base=2,
        seed=23,
        max_tone=4,
        min_tone=0,
        crevice_mat="darkwood",
    )
    for rx, ry, rw in ((9, 41, 6), (22, 41, 7), (35, 42, 6), (47, 41, 6)):
        c.HL(rx, ry, rw, "cedar", 4)
        c.HL(rx + 1, ry + 1, rw, "cedar", 2)
        c.HL(rx + 1, ry + 2, rw - 1, "darkwood", 1)

    # 3. Back-row shaded dead ashy bamboo culms (depth layer)
    draw_bamboo_culm(c, 13, 39, 12, 3, "straw", lean_px=-2.0, lit_boost=-1, node_step=6, node_offset=2, snapped_hollow=False)
    draw_bamboo_culm(c, 22, 38, 8, 3, "straw", lean_px=-1.0, lit_boost=-1, node_step=7, node_offset=4, snapped_hollow=False)
    draw_bamboo_culm(c, 34, 38, 9, 4, "straw", lean_px=1.0, lit_boost=-1, node_step=7, node_offset=1, snapped_hollow=True, jagged_side=1)
    draw_bamboo_culm(c, 44, 39, 11, 3, "straw", lean_px=2.0, lit_boost=-1, node_step=6, node_offset=3, snapped_hollow=False)
    draw_bamboo_culm(c, 51, 40, 17, 3, "yellow", lean_px=2.5, lit_boost=-1, node_step=6, node_offset=0, snapped_hollow=False)

    # 4. Mid-layer dark creeping ivy foliage weaving between back and front stalks
    draw_ivy_spray(c, 22, 29, "midori", base=2, max_t=3, seed=41, droop_dir=-1)
    draw_ivy_spray(c, 40, 29, "foliage", base=1, max_t=3, seed=47, droop_dir=1)

    # 5. Hero foreground & mid-ground pale-straw & ashy dry broken bamboo stalks (4-5px chunky!)
    draw_bamboo_culm(c, 9, 41, 19, 4, "yellow", lean_px=-1.5, lit_boost=0, node_step=7, node_offset=2, snapped_hollow=True, jagged_side=0)
    draw_bamboo_culm(c, 17, 42, 6, 5, "straw", lean_px=-1.0, lit_boost=0, node_step=8, node_offset=3, snapped_hollow=True, jagged_side=0)
    draw_bamboo_culm(c, 24, 43, 24, 5, "yellow", lean_px=0.0, lit_boost=0, node_step=7, node_offset=1, snapped_hollow=True, jagged_side=1)
    draw_bamboo_culm(c, 29, 42, 5, 5, "straw", lean_px=1.0, lit_boost=0, node_step=8, node_offset=5, snapped_hollow=True, jagged_side=0)
    # Diagonally snapped broken upper culm leaning across mid-right stalks
    draw_fallen_culm(c, 33, 17, 45, 24, "yellow", lit_boost=0)
    draw_bamboo_culm(c, 39, 42, 11, 4, "yellow", lean_px=1.5, lit_boost=0, node_step=7, node_offset=2, snapped_hollow=True, jagged_side=1)
    draw_bamboo_culm(c, 46, 42, 15, 5, "straw", lean_px=2.0, lit_boost=0, node_step=7, node_offset=4, snapped_hollow=True, jagged_side=1)
    draw_bamboo_culm(c, 53, 42, 28, 4, "straw", lean_px=1.0, lit_boost=0, node_step=6, node_offset=1, snapped_hollow=True, jagged_side=0)

    # 6. Drooping lance-shaped withered pale-straw bamboo leaf tufts on side branches
    draw_dry_bamboo_leaf_tuft(c, 15, 14, "yellow", direction=-1)
    draw_dry_bamboo_leaf_tuft(c, 43, 16, "yellow", direction=1)
    draw_dry_bamboo_leaf_tuft(c, 29, 11, "straw", direction=-1)

    # 7. Dark creeping ivy vines & cascading multi-lobed 3D leaf masses climbing the dead stalks
    draw_creeping_vine(c, [(10, 39), (16, 33), (20, 27), (17, 20), (19, 14)], "foliage", lit_t=3, mid_t=2, shd_t=0)
    draw_creeping_vine(c, [(27, 40), (31, 32), (29, 24), (32, 17)], "foliage", lit_t=3, mid_t=2, shd_t=0)
    draw_creeping_vine(c, [(42, 40), (47, 33), (49, 25), (47, 19)], "foliage", lit_t=3, mid_t=2, shd_t=0)

    # 7 distinct overlapping cascading dark creeping ivy clusters (rich dark tones 0..4 for strong contrast)
    draw_ivy_spray(c, 12, 36, "midori", base=2, max_t=4, seed=71, droop_dir=-1)
    draw_ivy_spray(c, 19, 26, "foliage", base=2, max_t=4, seed=79, droop_dir=-1)
    draw_ivy_spray(c, 29, 36, "foliage", base=1, max_t=3, seed=83, droop_dir=1)
    draw_ivy_spray(c, 31, 22, "midori", base=2, max_t=4, seed=89, droop_dir=1)
    draw_ivy_spray(c, 37, 37, "midori", base=2, max_t=3, seed=97, droop_dir=1)
    draw_ivy_spray(c, 46, 28, "foliage", base=2, max_t=4, seed=103, droop_dir=1)
    draw_ivy_spray(c, 50, 38, "foliage", base=1, max_t=3, seed=109, droop_dir=1)

    # 8. Fallen snapped pale-straw bamboo culm segments resting across the base mound
    draw_fallen_culm(c, 18, 42, 30, 44, "straw", lit_boost=0)
    draw_fallen_culm(c, 38, 43, 48, 41, "yellow", lit_boost=0)

    # 9. Grounded 2px opaque contact shadow underneath the mound base
    c.foot_shadow(7, 44, 50, h=2, mat="ink", t=0)
    c.foot_shadow(10, 45, 44, h=2, mat="ink", t=0)

    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    target = PIECES_DIR / "oz-w05-grove-dead-bamboo.png"
    canvas = generate_dead_bamboo_grove(ramps)
    canvas.save(target)
    print(f"Generated {target}")


if __name__ == "__main__":
    main()
