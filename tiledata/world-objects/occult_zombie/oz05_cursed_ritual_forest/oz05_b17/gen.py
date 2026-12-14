"""OPRN v5 + Derek Yu v3.1 generator for occult_zombie oz05_b17 (4 sprites)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)

TARGETS = (
    "oz-w05-rock-moss-cairn",
    "oz-w05-water-bog-stones",
    "oz-w05-ruin-forest-shrine",
    "oz-w05-ruin-tilted-stele",
)


def paint_stone_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    front_h: int,
    mat: str,
    *,
    top_base: int = 5,
    front_base: int = 2,
    seed: int = 1,
    flat_cut: float = 0.85,
) -> None:
    """Sculpt a 3/4 boulder/cobble with a clear 35-45% sunlit top plane, bevel, and shaded front."""
    pts_top: set[tuple[int, int]] = set()
    pts_all: set[tuple[int, int]] = set()
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + front_h + 1))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x + 0.5 - cx) / max(rx, 0.5)
            wob = 0.07 * math.sin((x + seed) * 0.7) + 0.05 * math.cos((y + seed) * 0.6)
            if abs(nx) > 1.02 + wob:
                continue
            rad = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
            bot_curve = cy + front_h + ry * rad * flat_cut
            top_curve = cy - ry * rad
            if top_curve <= y + 0.5 <= bot_curve:
                pts_all.add((x, y))
                _, ct = tex_cluster(x, y, mat, front_base, s=seed + 13, scale=3, amt=0.30)
                t = ct + (1 if nx < -0.35 else -1 if nx > 0.35 else 0)
                if y + 1.4 >= bot_curve:
                    t = min(t, max(0, front_base - 1))
                c.P(x, y, mat, t)

    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))):
        for x in range(x0, x1 + 1):
            nx = (x + 0.5 - cx) / max(rx, 0.5)
            ny = (y + 0.5 - cy) / max(ry, 0.5)
            if (nx * nx) * 0.92 + (ny * ny) * 1.05 + 0.06 * math.sin(x * 0.8 + seed) <= 1.0:
                pts_top.add((x, y))
                pts_all.add((x, y))
                _, ct = tex_cluster(x, y, mat, top_base, s=seed + 5, scale=3, amt=0.28)
                t = ct + (1 if nx + ny < -0.45 else -1 if (nx > 0.48 and ny > 0.25) else 0)
                c.P(x, y, mat, t)

    for (x, y) in sorted(pts_top):
        if (x, y + 1) not in pts_top and (x, y + 1) in pts_all:
            nx = (x + 0.5 - cx) / max(rx, 0.5)
            c.P(x, y, mat, top_base + 1 if nx < 0.35 else top_base)
            c.P(x, y + 1, mat, max(1, front_base - 1))

    for (x, y) in pts_all:
        edge_tl = (x - 1, y) not in pts_all or (x, y - 1) not in pts_all
        edge_br = (x + 1, y) not in pts_all or (x, y + 1) not in pts_all
        nx = (x + 0.5 - cx) / max(rx, 0.5)
        ny = (y + 0.5 - cy) / max(ry + front_h * 0.5, 0.5)
        if edge_br and (nx > 0.15 or ny > 0.25):
            c.P(x, y, mat, 0 if (nx > 0.45 and ny > 0.45) else 1)
        elif edge_tl and (x, y) in pts_top:
            c.P(x, y, mat, max(2, top_base - 1))


def paint_moss_clumps(
    c: MaterialCanvas,
    clumps: list[tuple[float, float, float]],
    *,
    mat: str = "moss",
    base: int = 3,
) -> None:
    """Chunky multi-lobed 3D moss cushions with clean contiguous steps & zero 1px pinholes."""
    n = c.ramp_len(mat)
    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for cx, cy, r in clumps:
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                dx = (x + 0.5 - cx) / max(r, 0.5)
                dy = (y + 0.5 - cy) / max(r, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    pts[(x, y)] = (dx, dy)
    for (x, y), (dx, dy) in pts.items():
        lit = -0.65 * dx - 0.75 * dy
        dt = 1 if lit > 0.22 else 0 if lit > -0.28 else -1
        if (x + 1, y) not in pts or (x, y + 1) not in pts:
            if dx + dy > 0.25:
                dt = -2
        c.P(x, y, mat, max(1, min(n - 1, base + dt)))


def paint_red_mushroom(c: MaterialCanvas, cx: int, by: int, cap_w: int, stalk_h: int) -> None:
    """Chunky (>=2-3px) 3/4 forest toadstool with lit/shaded stalk and spotted cap."""
    sw = 2 if cap_w <= 5 else 3
    sx = cx - sw // 2
    for dy in range(stalk_h):
        py = by - dy
        c.P(sx, py, "kinari", 4)
        c.P(sx + 1, py, "kinari", 3 if sw == 2 else 4)
        if sw == 3:
            c.P(sx + 2, py, "kinari", 1)
    cy = by - stalk_h
    rx = cap_w / 2.0
    for dy in range(-3, 2):
        for dx in range(-int(rx) - 1, int(rx) + 2):
            nx, ny = dx / max(rx, 1.0), (dy + 0.8) / 2.4
            if nx * nx + ny * ny <= 1.05:
                t = (1 if nx > 0 else 2) if dy == 1 else (4 if nx + ny < -0.25 else 2 if nx > 0.35 else 3)
                c.P(cx + dx, cy + dy, "red", t)
    c.R(cx - max(1, cap_w // 4), cy - 1, 2, 1, "cream", 5)


def build_rock_moss_cairn() -> MaterialCanvas:
    """oz-w05-rock-moss-cairn (32x32): Stacked 3/4 mossy river-stone prayer pile + white cloth strip."""
    c = MaterialCanvas(32, 32, RAMPS)
    paint_stone_lobe(c, 10.0, 21.5, 6.2, 3.0, 5, "pavement", top_base=4, front_base=2, seed=11)
    paint_stone_lobe(c, 21.5, 21.5, 6.0, 2.9, 5, "stone", top_base=4, front_base=2, seed=19)
    paint_stone_lobe(c, 15.8, 23.0, 6.5, 3.1, 5, "ibushi", top_base=5, front_base=3, seed=23)
    c.R(13, 21, 2, 3, "pavement", 0)
    c.R(19, 21, 2, 3, "stone", 0)

    paint_moss_clumps(c, [(8.5, 20.5, 2.6), (11.2, 21.5, 2.3), (22.5, 20.5, 2.4)], mat="moss", base=3)

    paint_stone_lobe(c, 12.8, 16.2, 5.4, 2.6, 4, "stone", top_base=5, front_base=3, seed=37)
    paint_stone_lobe(c, 19.2, 16.8, 4.8, 2.4, 4, "pavement", top_base=4, front_base=2, seed=41)
    c.HL(11, 20, 10, "ibushi", 1)

    paint_stone_lobe(c, 15.8, 11.8, 5.2, 2.5, 4, "ibushi", top_base=5, front_base=3, seed=53)
    c.HL(12, 15, 8, "stone", 1)
    paint_moss_clumps(c, [(11.5, 13.0, 2.3), (13.8, 13.8, 2.0), (19.8, 14.5, 1.9)], mat="foliage", base=3)

    cloth_rows = [
        (16, 9, (4, 5, 5, 3)),
        (17, 10, (4, 5, 5, 3)),
        (17, 11, (3, 5, 5, 4, 2)),
        (18, 12, (4, 5, 5, 2)),
        (18, 13, (4, 5, 4, 2)),
        (19, 14, (3, 5, 5, 2)),
        (19, 15, (3, 5, 4, 1)),
        (20, 16, (4, 5, 4, 2)),
        (20, 17, (3, 5, 4, 1)),
        (20, 18, (4, 5, 2)),
        (21, 19, (3, 4, 2)),
        (21, 20, (4, 2)),
    ]
    for rx, ry, tones in cloth_rows:
        if c.on(rx - 1, ry + 1):
            c.shift(rx - 1, ry + 1, -1)
        if c.on(rx + len(tones), ry + 1):
            c.P(rx + len(tones), ry + 1, "stone", 1)
        for i, t in enumerate(tones):
            c.P(rx + i, ry, "coolwhite", t)
    c.R(15, 10, 2, 3, "coolwhite", 4)
    c.VL(15, 10, 3, "coolwhite", 5)

    paint_stone_lobe(c, 15.6, 7.2, 3.9, 2.1, 3, "stone", top_base=5, front_base=3, seed=71)
    c.HL(14, 10, 5, "coolwhite", 1)
    c.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    return c


def build_water_bog_stones() -> MaterialCanvas:
    """oz-w05-water-bog-stones (32x32, decal=True): Walkable 3/4 flat dark mossy stones in bog water."""
    c = MaterialCanvas(32, 32, RAMPS)

    def bog_slab(cx: float, cy: float, rx: float, ry: float, mat: str, top_t: int, seed: int) -> None:
        for y in range(int(cy - ry - 2), int(cy + ry + 5)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                nx = (x + 0.5 - cx) / (rx + 1.8)
                ny = (y + 0.5 - (cy + 1.2)) / (ry + 2.2)
                d = nx * nx + ny * ny
                if d <= 1.0:
                    if 0.74 <= d <= 0.98 and (nx + ny < -0.25 or ny > 0.62):
                        c.P(x, y, "teal", 2 if nx < 0 else 1)
                    else:
                        c.P(x, y, "foliage", 0 if ny > 0.1 else 1)

        pts_top: set[tuple[int, int]] = set()
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                nx, ny_top = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                wob = 0.08 * math.sin((x + seed) * 0.8) + 0.06 * math.cos((y - seed) * 0.9)
                if nx * nx + ny_top * ny_top <= 1.0 + wob:
                    pts_top.add((x, y))

        for (x, y) in sorted(pts_top):
            for dh in (1, 2):
                if (x, y + dh) not in pts_top:
                    nx = (x + 0.5 - cx) / rx
                    c.P(x, y + dh, mat, 2 if (dh == 1 and nx < -0.1) else 1 if dh == 1 else 0)

        for (x, y) in pts_top:
            nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            _, ct = tex_cluster(x, y, mat, top_t, s=seed + 17, scale=3, amt=0.30)
            if (x - 1, y) not in pts_top or (x, y - 1) not in pts_top:
                t = max(2, top_t)
            elif (x, y + 1) not in pts_top:
                t = top_t + 1 if nx < 0.35 else top_t
            elif (x + 1, y) not in pts_top:
                t = max(1, top_t - 1)
            else:
                t = ct + (1 if (nx + ny < -0.55) else 0)
            c.P(x, y, mat, t)

    bog_slab(9.5, 8.5, 6.2, 3.6, "pavement", 3, 12)
    bog_slab(21.5, 15.0, 6.8, 4.0, "ibushi", 4, 27)
    bog_slab(11.0, 22.8, 6.6, 3.8, "flagstone", 3, 43)
    bog_slab(23.5, 25.0, 3.3, 2.1, "pavement", 3, 58)

    paint_moss_clumps(
        c,
        [(5.5, 7.8, 2.2), (13.5, 10.2, 2.0), (25.5, 13.5, 2.2), (16.5, 16.8, 2.0), (6.5, 22.0, 2.2), (15.5, 24.5, 2.0)],
        mat="moss",
        base=3,
    )
    c.HL(5, 13, 4, "teal", 2)
    c.HL(18, 20, 4, "teal", 2)
    c.HL(8, 28, 4, "teal", 2)
    return c


def build_ruin_forest_shrine() -> MaterialCanvas:
    """oz-w05-ruin-forest-shrine (32x48): Weathered 3/4 miniature stone shrine + tiled gable + offerings."""
    c = MaterialCanvas(32, 48, RAMPS)

    # 1) Tiered granite pedestal (y=33..44) with 4px 3/4 altar shelf
    c.box3(4, 33, 24, 4, 8, "pavement", tt=5, ft=2, seed=14)
    c.VL(11, 37, 7, "pavement", 1)
    c.VL(20, 37, 7, "pavement", 1)
    c.HL(5, 40, 22, "pavement", 1)
    c.HL(6, 41, 5, "pavement", 3)
    c.HL(13, 38, 6, "pavement", 3)

    # 2) Shrine stone chamber body (y=19..34)
    c.box3(6, 19, 20, 3, 13, "stone", tt=4, ft=3, seed=29)
    c.F(6, 21, 4, 12, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", 4 if lx < 2 else 3, s=33, scale=3))
    c.F(22, 21, 4, 12, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", 2 if lx > 1 else 3, s=39, scale=3))

    # 3) Deep dark hollow niche + weathered Sanshin spirit stone & ritual stub
    c.R(11, 22, 10, 10, "ink", 0)
    c.HL(11, 22, 10, "kuro", 0)
    c.VL(11, 22, 10, "kuro", 1)
    c.VL(20, 22, 10, "stone", 3)
    c.HL(11, 32, 10, "stone", 4)
    c.R(14, 25, 4, 6, "kinari", 2)
    c.R(14, 25, 2, 5, "kinari", 3)
    c.R(15, 24, 2, 2, "kinari", 4)
    c.R(18, 28, 2, 3, "red", 3)
    c.R(18, 27, 2, 1, "yellow", 5)

    # 4) Weathered tiled gable roof cap (기와 맞배/팔작 소형 지붕) showing broad 3/4 roof slope
    c.HL(6, 19, 20, "kuro", 0)
    c.HL(6, 20, 20, "stone", 1)
    for ry in range(7, 17):
        prog = (ry - 7) / 9.0
        half_w = int(round(9 + prog * 5))
        lx, rx = 16 - half_w, 16 + half_w
        for x in range(lx, rx):
            rib = (x - lx) % 3
            base_t = 5 if x < 16 else 4
            t = base_t + (1 if rib == 0 else 0 if rib == 1 else -2)
            if ry == 16:
                t = min(7, t + 1)
            c.P(x, ry, "kawara", max(1, min(7, t)))

    # Gable ridge beam (용마루) + upturned end finials
    c.R(7, 5, 18, 1, "kawara", 6)
    c.R(6, 6, 20, 1, "kawara", 5)
    c.R(6, 7, 20, 1, "kawara", 2)
    c.R(5, 5, 2, 2, "kawara", 6)
    c.R(25, 5, 2, 2, "kawara", 4)

    # Eave fascia + round su-maksae tile end studs (y=17..18)
    c.R(2, 18, 28, 1, "kawara", 1)
    for sx in range(3, 28, 3):
        stud_t = 5 if sx < 18 else 4
        c.R(sx, 17, 2, 2, "kawara", stud_t)
        c.P(sx + 1, 18, "kawara", max(2, stud_t - 2))

    # 5) Mossy offerings on 3/4 front stone altar shelf
    c.R(9, 31, 4, 2, "white", 6)
    c.P(12, 32, "white", 4)
    c.R(8, 33, 6, 2, "cream", 4)
    c.HL(8, 34, 6, "cream", 2)
    c.R(19, 32, 3, 3, "cha", 4)
    c.VL(19, 32, 3, "cha", 6)
    c.R(22, 33, 2, 2, "red", 4)

    # 6) Clean multi-lobed moss cushions & plinth toadstool
    paint_moss_clumps(c, [(7.5, 9.5, 3.1), (11.2, 11.2, 2.8), (6.0, 13.5, 2.6), (23.5, 14.2, 2.2)], mat="moss", base=3)
    paint_moss_clumps(c, [(5.8, 35.5, 2.6), (7.5, 39.5, 2.8), (25.2, 38.5, 2.5), (23.0, 41.0, 2.3)], mat="foliage", base=3)
    paint_red_mushroom(c, 26, 43, 4, 2)
    c.foot_shadow(5, 45, 22, h=2, mat="ink", t=0)
    return c


def build_ruin_tilted_stele() -> MaterialCanvas:
    """oz-w05-ruin-tilted-stele (32x32): Tilted 3/4 weathered granite gravestone + moss/vines + red mushrooms."""
    c = MaterialCanvas(32, 32, RAMPS)

    paint_stone_lobe(c, 14.5, 23.8, 9.2, 2.8, 4, "pavement", top_base=4, front_base=2, seed=61)
    c.R(11, 24, 2, 3, "pavement", 0)

    # Tilted 3/4 granite stele leaning ~4px right from base (y=23) to crown (y=6)
    for y in range(6, 24):
        tilt = int(round((23 - y) * 0.24))
        lx = 7 + tilt
        for dx in range(3):
            _, ct = tex_cluster(lx + dx, y, "stone", 5, s=73, scale=3, amt=0.24)
            c.P(lx + dx, y, "stone", min(6, ct + (1 if dx == 2 else 0)))
        fx0, fw = lx + 3, (10 if y > 8 else 9)
        for dx in range(fw):
            if y <= 8 and dx >= fw - (9 - y):
                continue
            px = fx0 + dx
            _, ct = tex_cluster(px, y, "stone", 3, s=89, scale=3, amt=0.32)
            t = 1 if dx == fw - 1 else (ct - 1 if dx >= fw - 2 else ct)
            c.P(px, y, "stone", max(1, t))

    # Slanted 3/4 thick top bevel plane (tilted slightly down toward right)
    for i in range(10):
        ry = 4 + (1 if i >= 6 else 0)
        for dy in range(3):
            _, ct = tex_cluster(11 + i, ry + dy, "stone", 6 if dy == 2 else 5, s=97, scale=3, amt=0.22)
            c.P(11 + i, ry + dy, "stone", min(6, ct))
    c.HL(14, 7, 4, "stone", 2)
    c.HL(17, 8, 4, "stone", 2)

    # Eroded 2px-wide vertical carved inscription column
    for y in range(10, 21):
        if y in (13, 17):
            continue
        gx = 7 + int(round((23 - y) * 0.24)) + 7
        c.P(gx, y, "stone", 1)
        c.P(gx + 1, y, "stone", 2)
    c.HL(9, 23, 12, "pavement", 0)

    # Chunky 2-3px creeping vine + lush moss covering half of stele
    for k in range(12):
        vx, vy = 8 + k, 22 - int(round(k * 0.85))
        c.P(vx, vy - 1, "foliage", 4)
        c.P(vx, vy, "foliage", 2)
        c.P(vx + 1, vy, "foliage", 1)

    paint_moss_clumps(
        c,
        [(12.2, 5.8, 2.5), (14.8, 6.8, 2.1), (9.0, 18.5, 3.0), (12.2, 20.5, 3.1), (7.2, 23.0, 2.7), (15.0, 22.8, 2.4)],
        mat="moss",
        base=3,
    )

    paint_red_mushroom(c, 22, 26, 6, 3)
    paint_red_mushroom(c, 26, 27, 4, 2)
    paint_red_mushroom(c, 19, 27, 4, 2)
    c.foot_shadow(5, 28, 23, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "oz-w05-rock-moss-cairn": build_rock_moss_cairn,
        "oz-w05-water-bog-stones": build_water_bog_stones,
        "oz-w05-ruin-forest-shrine": build_ruin_forest_shrine,
        "oz-w05-ruin-tilted-stele": build_ruin_tilted_stele,
    }
    for item_id in TARGETS:
        canvas = builders[item_id]()
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
