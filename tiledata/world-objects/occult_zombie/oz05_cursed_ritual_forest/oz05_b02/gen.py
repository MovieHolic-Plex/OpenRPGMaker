"""OPRN v5 + Derek Yu v3.1 generator for occult_zombie oz05_b02 (1 sprite)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, rnd

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/occult-zombie.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def _sculpt_leaf_lobe(
    c: MaterialCanvas,
    clumps: list[tuple[float, float, float]],
    *,
    cx0: float,
    cy0: float,
    rx0: float,
    ry0: float,
    base_tone: int,
    seed: int,
    sunlit_crown: bool = False,
) -> set[tuple[int, int]]:
    """Sculpt a leafy multi-tuft 3D zelkova lobe with scalloped cluster silhouette & sel-out."""
    mask: set[tuple[int, int]] = set()
    for px0, py0, rad in clumps:
        r_pad = int(math.ceil(rad + 1))
        for dy in range(-r_pad, r_pad + 1):
            for dx in range(-r_pad, r_pad + 1):
                x, y = int(round(px0)) + dx, int(round(py0)) + dy
                if 0 <= x < c.w and 0 <= y < c.h:
                    dd = ((x + 0.5 - px0) ** 2 + (y + 0.5 - py0) ** 2) / max(0.5, rad * rad)
                    if dd <= 1.0:
                        mask.add((x, y))

    # Notched 1-2px inter-lobe crevice shadow cast onto lower/back foliage lobes
    for x, y in mask:
        ny_rel = (y + 0.5 - cy0) / max(1.0, ry0)
        if ny_rel < 0.15:
            continue
        crevice_d = 2 if ((x // 3 + seed) % 2 == 0) else 1
        for oy in range(1, crevice_d + 1):
            ty = y + oy
            if (x, ty) not in mask and c.on(x, ty):
                prev = c.get(x, ty)
                if prev is not None and prev[0] == "foliage":
                    c.P(x, ty, "foliage", 0 if oy == 1 else min(prev[1], 1))

    # 3D directional lighting from 45-deg top-left over 3x2 leaf-pad clusters (zero 1px noise)
    lx_dir, ly_dir = -0.64, -0.77
    for x, y in mask:
        nx = (x + 0.5 - cx0) / max(1.0, rx0)
        ny = (y + 0.5 - cy0) / max(1.0, ry0)
        r2 = min(1.1, nx * nx + ny * ny)
        nz = math.sqrt(max(0.0, 1.05 - min(1.05, r2)))
        gx = (x + ((y // 2) % 2)) // 3
        gy = y // 2
        pad_shift = (rnd(gx, gy, seed) - 0.48) * 0.52
        lit = (nx * lx_dir + ny * ly_dir) * 0.80 + nz * 0.44 + pad_shift

        if lit > 0.74:
            t = base_tone + 2
        elif lit > 0.34:
            t = base_tone + 1
        elif lit > -0.06:
            t = base_tone
        elif lit > -0.44:
            t = base_tone - 1
        else:
            t = base_tone - 2

        t = max(0, min(6 if sunlit_crown else 5, t))
        c.P(x, y, "foliage", t)

    # Intentional 3-5px leaf-pad crown highlights on sunlit upper-left domes
    if sunlit_crown:
        hx = int(round(cx0 - rx0 * 0.30))
        hy = int(round(cy0 - ry0 * 0.34))
        for ox, oy, pw, ph, tone in (
            (-2, -1, 4, 2, 6),
            (2, -2, 3, 2, 5),
            (-4, 1, 3, 2, 5),
            (0, 1, 3, 2, 5),
        ):
            for dy in range(ph):
                for dx in range(pw):
                    px, py = hx + ox + dx, hy + oy + dy
                    if (px, py) in mask:
                        c.P(px, py, "foliage", tone)

    # Selective outlining (sel-out): open sunlit top-left crowns, shaded dark bottom-right overhangs
    for x, y in mask:
        up_out = (x, y - 1) not in mask
        dn_out = (x, y + 1) not in mask
        lf_out = (x - 1, y) not in mask
        rt_out = (x + 1, y) not in mask
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        nx = (x + 0.5 - cx0) / max(1.0, rx0)
        ny = (y + 0.5 - cy0) / max(1.0, ry0)
        cur = c.get(x, y)
        if cur is None:
            continue
        if dn_out and ny > 0.22:
            c.P(x, y, "foliage", 0 if nx > -0.10 else 1)
        elif rt_out and nx > 0.25 and ny > -0.20:
            c.P(x, y, "foliage", 1)
        elif up_out and nx < 0.28:
            c.P(x, y, "foliage", max(3 if sunlit_crown else 2, cur[1]))
        elif lf_out and ny < 0.22:
            c.P(x, y, "foliage", max(2, cur[1]))
        else:
            c.P(x, y, "foliage", min(cur[1], 2))

    return mask


def _draw_thick_limb(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r0: float,
    r1: float,
    *,
    shaded_top: int = -1,
) -> None:
    """Draw a chunky >=3px 3/4 wooden bough or root with top-left lit plane and dark underside."""
    steps = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)) * 2)))
    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for k in range(steps + 1):
        u = k / steps
        cx = x0 + (x1 - x0) * u
        cy = y0 + (y1 - y0) * u
        r = r0 + (r1 - r0) * u
        ir = int(math.ceil(r + 1))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if dx * dx + dy * dy <= r * r:
                    px, py = int(round(cx + dx)), int(round(cy + dy))
                    if 0 <= px < c.w and 0 <= py < c.h:
                        nrm_x = dx / max(0.8, r)
                        nrm_y = dy / max(0.8, r)
                        prev = pts.get((px, py))
                        if prev is None or (nrm_x + nrm_y) < (prev[0] + prev[1]):
                            pts[(px, py)] = (nrm_x, nrm_y)

    for (px, py), (nx, ny) in pts.items():
        if py <= shaded_top:
            c.P(px, py, "darkwood", 1 if (nx + ny) > 0.1 else 2)
            continue
        val = -(nx * 0.65 + ny * 0.75)
        if val > 0.36:
            c.P(px, py, "wood", 5)
        elif val > 0.0:
            c.P(px, py, "wood", 4)
        elif val > -0.35:
            c.P(px, py, "wood", 2)
        else:
            c.P(px, py, "darkwood", 1)


def _draw_stone_34(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, mossy: bool = False) -> None:
    """Chunky 3/4 offering stone with clear 35-45% top plane, lit bevel, and shaded front."""
    for dy in range(top_h):
        inset = 1 if (dy == 0 and w >= 5) else 0
        for dx in range(inset, w - inset):
            px, py = x + dx, y + dy
            t = 5 if (dx < w * 0.55 and dy > 0) else 4
            if dy == 0:
                t = 3
            c.P(px, py, "stone", t)
    if mossy and w >= 5 and top_h >= 2:
        c.R(x + 1, y + 1, max(2, w // 2), max(1, top_h - 1), "moss", 3)
        c.P(x + 1, y + 1, "moss", 4)
    for dy in range(front_h):
        py = y + top_h + dy
        inset = 1 if (dy == front_h - 1 and w >= 6) else 0
        for dx in range(inset, w - inset):
            px = x + dx
            t = 2 if dx < w // 2 else 1
            if dy == front_h - 1 or dx == w - inset - 1:
                t = 0
            c.P(px, py, "stone", t)


def build_fivecolor_zelkova() -> MaterialCanvas:
    """oz-w05-tree-fivecolor-zelkova (64x64): 오색천 묶인 성황당 느티나무."""
    c = MaterialCanvas(64, 64, RAMPS)

    # ── 1. Thick Ancient Zelkova Trunk, Spreading Boughs & 3/4 Root Buttresses ──
    # Spreading primary boughs reaching out toward outer foliage billows
    _draw_thick_limb(c, 27, 40, 14, 33, 3.0, 1.9, shaded_top=33)
    _draw_thick_limb(c, 36, 40, 48, 34, 3.0, 1.9, shaded_top=34)
    _draw_thick_limb(c, 31, 39, 31, 28, 3.8, 2.5, shaded_top=35)

    # Core grooved trunk (x=24..39, y=35..58) — solid grounded base with 3 vertical bark plates
    for y in range(35, 59):
        t_prog = max(0.0, (y - 46) / 12.0)
        half_w = 7.2 + t_prog * 3.0
        cx = 31.5 + math.sin(y * 0.24) * 0.35
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            rel = (x - cx) / max(1.0, half_w)
            if y < 38 + (1 if rel > 0.1 else 0):
                c.P(x, y, "darkwood", 1 if rel > 0.0 else 2)
                continue
            if x == x0:
                c.P(x, y, "wood", 2)
            elif x == x1 or y == 58:
                c.P(x, y, "darkwood", 0)
            elif rel < -0.42:
                c.P(x, y, "wood", 5 if ((y // 4) % 3 != 0) else 4)
            elif -0.42 <= rel < -0.24:
                c.P(x, y, "wood", 2 if y % 5 != 0 else 1)
            elif -0.24 <= rel < 0.22:
                c.P(x, y, "wood", 4 if rel < 0.0 else 3)
            elif 0.22 <= rel < 0.38:
                c.P(x, y, "darkwood", 1)
            else:
                c.P(x, y, "wood", 2 if rel < 0.68 else 1)

    # Chunky 3/4 root buttresses gripping the earth
    _draw_thick_limb(c, 25, 53, 17, 58, 2.7, 1.8)
    _draw_thick_limb(c, 28, 54, 23, 59, 2.9, 1.9)
    _draw_thick_limb(c, 33, 55, 31, 59, 2.5, 1.8)
    _draw_thick_limb(c, 35, 54, 39, 59, 2.8, 1.9)
    _draw_thick_limb(c, 38, 53, 45, 58, 2.7, 1.8)

    # Dark hollow knot crevice below the ribbons (x=29..31, y=53..57)
    c.R(29, 53, 3, 4, "darkwood", 0)
    c.VL(28, 53, 4, "wood", 4)
    c.HL(29, 52, 3, "darkwood", 1)

    # ── 2. Seonangdang Offering Stone Cairn (돌무더기) & Mossy Root Stone ──
    _draw_stone_34(c, 9, 54, 9, 3, 3, mossy=True)
    _draw_stone_34(c, 10, 50, 7, 3, 2, mossy=False)
    _draw_stone_34(c, 12, 47, 4, 2, 2, mossy=False)
    _draw_stone_34(c, 45, 55, 7, 3, 2, mossy=True)

    # ── 3. Multi-Lobed 3D Dark-Emerald Zelkova Canopy (8 scalloped overlapping lobes) ──
    # Deep interior bridge mass so zero pinholes appear between upper/mid lobes
    _sculpt_leaf_lobe(
        c,
        [(31, 22, 12.0), (22, 24, 9.0), (40, 24, 9.0), (31, 30, 10.5)],
        cx0=31.0,
        cy0=24.0,
        rx0=18.0,
        ry0=10.0,
        base_tone=1,
        seed=90,
        sunlit_crown=False,
    )

    # Lower shadow skirt lobes (left, right, center-under)
    _sculpt_leaf_lobe(
        c,
        [(8, 30, 5.2), (13, 29, 6.2), (18, 31, 5.8), (11, 32, 4.6), (5, 29, 3.8)],
        cx0=12.5,
        cy0=30.0,
        rx0=10.0,
        ry0=6.2,
        base_tone=2,
        seed=101,
        sunlit_crown=False,
    )
    _sculpt_leaf_lobe(
        c,
        [(45, 31, 5.8), (51, 30, 6.2), (56, 31, 4.8), (49, 33, 4.8), (58, 29, 3.6)],
        cx0=51.0,
        cy0=30.8,
        rx0=10.0,
        ry0=6.2,
        base_tone=1,
        seed=102,
        sunlit_crown=False,
    )
    _sculpt_leaf_lobe(
        c,
        [(24, 32, 6.0), (31, 32, 6.6), (38, 32, 6.0), (28, 34, 4.5), (35, 34, 4.5)],
        cx0=31.5,
        cy0=32.2,
        rx0=13.5,
        ry0=5.8,
        base_tone=1,
        seed=103,
        sunlit_crown=False,
    )

    # Mid-tier broad spreading zelkova billows (left sunlit, right mid-shaded, center-right)
    _sculpt_leaf_lobe(
        c,
        [(9, 21, 5.6), (14, 18, 6.5), (19, 19, 6.2), (13, 23, 6.0), (6, 23, 4.2), (16, 15, 4.6)],
        cx0=13.5,
        cy0=20.0,
        rx0=10.5,
        ry0=7.5,
        base_tone=4,
        seed=201,
        sunlit_crown=True,
    )
    _sculpt_leaf_lobe(
        c,
        [(44, 19, 6.4), (50, 20, 6.4), (55, 22, 5.2), (48, 24, 6.0), (57, 24, 4.0), (47, 16, 4.6)],
        cx0=49.5,
        cy0=21.0,
        rx0=10.5,
        ry0=7.5,
        base_tone=3,
        seed=202,
        sunlit_crown=False,
    )
    _sculpt_leaf_lobe(
        c,
        [(35, 25, 6.2), (41, 25, 6.0), (45, 27, 4.8), (38, 28, 5.2), (39, 21, 5.4)],
        cx0=39.0,
        cy0=25.2,
        rx0=9.5,
        ry0=6.8,
        base_tone=3,
        seed=203,
        sunlit_crown=False,
    )

    # Forward sunlit center-left lobe & scalloped top crown apex
    _sculpt_leaf_lobe(
        c,
        [(19, 24, 5.6), (24, 22, 6.6), (29, 24, 6.0), (23, 26, 5.4), (27, 27, 4.6), (21, 19, 5.0)],
        cx0=24.2,
        cy0=23.5,
        rx0=9.8,
        ry0=6.8,
        base_tone=4,
        seed=301,
        sunlit_crown=True,
    )
    _sculpt_leaf_lobe(
        c,
        [
            (23, 13, 5.8),
            (28, 10, 6.4),
            (34, 10, 6.2),
            (39, 13, 5.6),
            (27, 15, 6.0),
            (34, 15, 6.0),
            (31, 7, 5.0),
            (25, 8, 4.2),
            (37, 9, 4.2),
        ],
        cx0=31.0,
        cy0=11.8,
        rx0=13.0,
        ry0=7.8,
        base_tone=4,
        seed=302,
        sunlit_crown=True,
    )

    # ── 4. Faded Five-Color Ritual Cloth Ribbons (오색천) Around Thick Trunk & Boughs ──
    # Horizontal wrapped cloth sash across trunk (x=24..39, y=41..45) with 3/4 cylindrical curve
    for x in range(24, 40):
        lit_side = x < 31
        mid_side = 31 <= x < 36
        cy_off = 1 if 27 <= x <= 36 else 0
        c.P(x, 41 + cy_off, "cream", 5 if lit_side else (3 if mid_side else 1))
        c.P(x, 42 + cy_off, "red", 4 if lit_side else (3 if mid_side else 1))
        c.P(x, 43 + cy_off, "yellow", 4 if lit_side else (3 if mid_side else 1))
        c.P(x, 44 + cy_off, "blue", 4 if lit_side else (2 if mid_side else 0))

    # Five chunky (2-3px wide) hanging ritual cloth strips draping from knots
    # 1) Far-left faded white/hemp strip
    for dy, (tl, tr) in enumerate(((5, 3), (5, 3), (4, 2), (4, 2), (4, 2), (3, 1))):
        sx = 23 - (1 if dy >= 4 else 0)
        c.P(sx, 44 + dy, "cream", tl)
        c.P(sx + 1, 44 + dy, "cream", tr)

    # 2) Left-center faded crimson-red strip + knot
    c.R(26, 43, 3, 2, "red", 4)
    c.P(28, 44, "red", 2)
    for dy in range(8):
        sy = 45 + dy
        sx = 26 - (1 if dy >= 5 else 0)
        c.P(sx, sy, "red", 4 if dy < 5 else 3)
        c.P(sx + 1, sy, "red", 3 if dy < 6 else 2)
        if dy < 6:
            c.P(sx + 2, sy, "red", 1)

    # 3) Center faded ochre-yellow strip + knot
    c.R(30, 44, 3, 2, "yellow", 4)
    c.P(30, 44, "yellow", 5)
    for dy in range(7):
        sy = 46 + dy
        c.P(30, sy, "yellow", 4 if dy < 4 else 3)
        c.P(31, sy, "yellow", 3 if dy < 5 else 2)
        if dy < 5:
            c.P(32, sy, "yellow", 1)

    # 4) Right-center faded indigo-blue strip + knot
    c.R(34, 44, 3, 2, "blue", 3)
    c.P(34, 44, "blue", 4)
    for dy in range(8):
        sy = 46 + dy
        sx = 34 + (1 if dy >= 5 else 0)
        c.P(sx, sy, "blue", 3 if dy < 5 else 2)
        c.P(sx + 1, sy, "blue", 2 if dy < 6 else 1)
        if dy < 5:
            c.P(sx + 2, sy, "blue", 0)

    # 5) Far-right faded celadon/jade-green strip
    for dy in range(6):
        sy = 44 + dy
        sx = 38 + (1 if dy >= 3 else 0)
        c.P(sx, sy, "teal", 3 if dy < 4 else 2)
        c.P(sx + 1, sy, "teal", 1)

    # Exposed lower bough knots + hanging wish strips tied directly onto boughs
    c.R(16, 35, 3, 2, "wood", 3)
    c.P(16, 35, "red", 4)
    for dy in range(6):
        c.P(16, 36 + dy, "red", 4 if dy < 3 else 3)
        c.P(17, 36 + dy, "red", 2)

    c.R(45, 36, 3, 2, "darkwood", 2)
    c.P(46, 36, "cream", 4)
    for dy in range(5):
        c.P(46, 37 + dy, "cream", 4 if dy < 3 else 3)
        c.P(47, 37 + dy, "cream", 2)

    # ── 5. Grounded 2px Opaque Contact Shadow Under Stones & Root Flare ──
    c.foot_shadow(9, 60, 10, h=2, mat="ink", t=0)
    c.foot_shadow(18, 59, 28, h=2, mat="ink", t=0)
    c.foot_shadow(22, 60, 19, h=2, mat="ink", t=0)
    c.foot_shadow(44, 60, 8, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "oz-w05-tree-fivecolor-zelkova.png"
    build_fivecolor_zelkova().save(target)
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
