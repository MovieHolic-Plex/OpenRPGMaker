#!/usr/bin/env python3
"""mu05_b07 generator — Murim Wuxia Living Forest Ecosystem (5 sprites, OPRN v5 + Derek Yu v3.1).

Targets:
  - mu-w05-water-lotus-pond (64x48, 4x3, formClass=B): 3/4 natural stone-rimmed pool w/ rippling azure water, lotus pads & lotus
  - mu-w05-ruin-stone-lantern (32x48, 2x3, formClass=B): 3/4 carved granite Jianghu trail lantern w/ warm flickering amber flame
  - mu-w05-ruin-martial-stele (32x48, 2x3, formClass=B): 3/4 weathered upright stone tablet engraved w/ vermilion seal strokes & moss
  - mu-w05-craft-incense-brazier (32x32, 2x2, formClass=B): 3/4 tripod dark-iron ritual brazier w/ glowing orange embers on stone plinth
  - mu-w05-fungi-glow-elixir (32x32, 2x2, formClass=A): 3/4 glowing cyan-and-teal spirit mushrooms beside mossy slate pebbles
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "mu-w05-water-lotus-pond",
    "mu-w05-ruin-stone-lantern",
    "mu-w05-ruin-martial-stele",
    "mu-w05-craft-incense-brazier",
    "mu-w05-fungi-glow-elixir",
)


def paint_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1, bright: bool = True) -> None:
    """Sculpt a stepped multi-tone 3/4 emerald moss cushion with top-left catchlight & overhang crease."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == 0 and w >= 5) else (1 if dy == h - 1 and w >= 6 else 0)
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + dy
            fx = dx / max(1, rw - 1)
            if dy == h - 1 and fx > 0.28:
                c.P(px, py, "foliage", 1)
            elif dy == 0 and fx < 0.58 and bright:
                c.P(px, py, "moss", 5 if fx < 0.32 else 4)
            elif fx > 0.78 and dy >= 1:
                c.P(px, py, "foliage", 2)
            else:
                mat = "moss" if ((px // 3 + py // 2 + seed) % 3 != 0) else "foliage"
                base = 4 if (mat == "moss" and fx < 0.55) else 3
                _, t = tex_cluster(px, py, mat, base, s=seed, scale=3, amt=0.28)
                c.P(px, py, mat, t)


def rock_lobe_34(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    top_mat: str = "stone",
    front_mat: str = "kawara",
    top_t: int = 5,
    front_t: int = 3,
    seed: int = 7,
) -> None:
    """Sculpt a 3/4 faceted Jianghu boulder lobe with clear horizontal top plane, 1px bevel, and striated cliff face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (90, 90, 100)]})
    tmp.poly(top_pts, lambda x, y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_top[x] = min(y, col_top.get(x, y))
                col_bot[x] = max(y, col_bot.get(x, y))

    fn_max = c.ramp_len(front_mat) - 1
    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        rag = ((x // 4 + seed) % 3) - 1
        fh = max(2, front_h + rag - (1 if nx > 0.80 else 0))
        base_ft = front_t + (1 if nx < 0.30 else 0 if nx < 0.68 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            if dy == 1:
                t = max(1, base_ft - 1)
            elif dy == fh:
                t = max(0, base_ft - 2)
            else:
                _, ct = tex_cluster(x, py, front_mat, base_ft, s=seed + 23, scale=3, amt=0.34)
                t = ct
            c.P(x, py, front_mat, max(0, min(fn_max, t)))

    tn_max = c.ramp_len(top_mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.84:
            t = min(tn_max, top_t + 1)
        elif y == col_top[x] and nx > 0.42:
            t = max(2, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, top_mat, top_t, s=seed + 11, scale=3, amt=0.32)
            t = ct - (1 if nx > 0.74 else 0)
        c.P(x, y, top_mat, max(2, min(tn_max, t)))


def grounded_shadow(c: MaterialCanvas, spans: list[tuple[int, int, int]]) -> None:
    """Paint an organic 2-tone 2px grounded contact shadow (avoids large flat single-color bars)."""
    for x0, y0, w in spans:
        for dy in range(2):
            ins = 1 if (dy == 1 and w >= 5) else 0
            for dx in range(ins, max(ins, w - ins)):
                px, py = x0 + dx, y0 + dy
                if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                    edge = dx < ins + 2 or dx >= w - ins - 2 or dy == 1
                    mat, tone = ("pavement", 0) if (edge and (dx // 3 + dy) % 2 == 0) else ("ink", 1 if edge else 0)
                    c.P(px, py, mat, tone)


def cleanup_and_selout(c: MaterialCanvas, *, keep_mats: set[str] | None = None) -> None:
    """Merge isolated 1px orphan confetti, then apply Derek Yu v3.1 45-deg directional sel-out."""
    protected = {
        "ink", "red", "pink", "orange", "yellow", "cream", "white", "coolwhite", "blue", "teal", "glass"
    } | (keep_mats or set())
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in protected:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "midori", "teal"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] in ("ink", "pavement"):
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in ("cream", "white", "coolwhite", "pink", "red", "orange", "yellow", "teal", "blue", "glass") and up_e:
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e and y > c.h * 0.45):
                    c.P(x, y, mat, min(tone, 1))
                elif up_e and x < c.w * 0.68:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


def stamp_lotus_pad(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, notch_dir: int = 1) -> None:
    """Paint a flat 3/4 elliptical floating jade lotus leaf pad with signature V-notch & dark water rim."""
    for dy in range(-ry, ry + 2):
        for dx in range(-rx, rx + 1):
            # V-notch slice on one side so it reads unmistakably as a lotus pad!
            if notch_dir > 0 and dx >= 1 and abs(dy) <= (dx // 2):
                continue
            if notch_dir < 0 and dx <= -1 and abs(dy) <= ((-dx) // 2):
                continue
            if dy == ry + 1:
                # 1px dark submerged rim shadow on water
                if (dx / max(1.0, float(rx))) ** 2 + ((dy - 1) / max(1.0, float(ry))) ** 2 <= 1.0:
                    c.P(cx + dx, cy + dy, "blue", 1)
                continue
            d2 = (dx / max(1.0, float(rx))) ** 2 + (dy / max(1.0, float(ry))) ** 2
            if d2 > 1.02:
                continue
            if d2 >= 0.74:
                c.P(cx + dx, cy + dy, "green" if (dy <= 0 and dx <= 0) else "foliage", 5 if dy < 0 else 2)
            elif dx <= 0 and dy <= 0:
                c.P(cx + dx, cy + dy, "green", 4)
            else:
                c.P(cx + dx, cy + dy, "foliage", 3)
    # Central pale vein hub
    c.R(cx - 1, cy, 2, 1, "moss", 5)


def stamp_white_lotus(c: MaterialCanvas, cx: int, cy: int, *, full: bool = True) -> None:
    """Paint a sacred Jiangnan pink-tipped white lotus blossom (백련, 白蓮) in 3/4 perspective."""
    if not full:
        # Unopened pink-white lotus bud
        c.R(cx - 1, cy - 2, 3, 3, "pink", 4)
        c.R(cx - 1, cy - 2, 2, 2, "white", 6)
        c.P(cx, cy - 3, "pink", 5)
        c.HL(cx - 1, cy + 1, 3, "foliage", 2)
        return
    # Outer rose-pink base petal ring + luminous white inner petals + golden stamen heart
    c.R(cx - 3, cy, 7, 2, "pink", 4)
    c.R(cx - 4, cy - 1, 9, 2, "cream", 5)
    c.R(cx - 3, cy - 2, 7, 3, "white", 6)
    c.P(cx - 4, cy - 1, "pink", 5)
    c.P(cx + 4, cy - 1, "pink", 3)
    c.P(cx, cy - 3, "pink", 5)
    c.P(cx - 2, cy - 2, "white", 6)
    c.R(cx - 1, cy - 1, 2, 2, "orange", 5)  # golden sacred lotus receptacle!
    c.HL(cx - 2, cy + 2, 5, "foliage", 1)


def build_lotus_pond(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-water-lotus-pond (64x48): 3/4 natural stone-rimmed forest pool w/ rippling azure water, lotus pads & white lotus."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Rear & lateral 3/4 mossy boulder bank rimming the natural forest pool
    rock_lobe_34(
        c,
        [(8, 5), (25, 4), (31, 9), (26, 13), (7, 12)],
        9,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=11,
    )
    rock_lobe_34(
        c,
        [(28, 5), (46, 5), (53, 9), (47, 14), (29, 12)],
        9,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=5,
        front_t=2,
        seed=17,
    )
    rock_lobe_34(
        c,
        [(3, 13), (12, 12), (14, 21), (9, 26), (2, 20)],
        11,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=23,
    )
    rock_lobe_34(
        c,
        [(49, 12), (59, 13), (61, 22), (55, 27), (48, 21)],
        11,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=29,
    )

    # Wet recessed inner stone bank wall above waterline (true 3/4 basin depth!)
    c.poly([(10, 12), (52, 13), (53, 19), (9, 19)], lambda x, y: ("rooftile", 1 if y >= 16 else 2))
    c.HL(12, 12, 38, "stone", 5)

    # 2. Rippling azure water surface across the 3/4 pool (clustered `blue` tones 1..5 + `glass`/`teal`!)
    water_pts = [(9, 16), (31, 15), (53, 17), (56, 26), (50, 35), (32, 37), (13, 35), (7, 26)]

    def shade_pond_water(x: int, y: int) -> tuple[str, int]:
        band = ((x // 5) + (y // 3)) % 4
        if y <= 18:
            return ("blue", 1 if band == 2 else 2)
        if x >= 47 or y >= 34:
            return ("blue", 2 if band != 0 else 3)
        if 16 <= x <= 38 and 20 <= y <= 30:
            return ("blue" if band != 1 else "teal", 4 if band in (0, 1) else 3)
        return ("blue", 3 if band != 3 else 4)

    c.poly(water_pts, shade_pond_water)

    # Crisp 2-6px azure & sky-blue water ripple arcs (`blue` 4..5 + `glass` 5..6)
    for rx, ry, rw, mat, tone in (
        (15, 18, 8, "blue", 5),
        (33, 18, 9, "glass", 5),
        (19, 23, 7, "glass", 6),
        (38, 25, 7, "blue", 5),
        (25, 31, 9, "blue", 5),
        (27, 31, 5, "glass", 6),
        (13, 29, 6, "blue", 4),
    ):
        c.HL(rx, ry, rw, mat, tone)
        c.HL(rx + 1, ry + 1, max(2, rw - 2), "blue", 4)

    # 3. Four floating 3/4 round jade lotus pads + two sacred pink-white lotus blossoms & one bud
    stamp_lotus_pad(c, 20, 22, 6, 3, notch_dir=1)
    stamp_lotus_pad(c, 42, 22, 5, 3, notch_dir=-1)
    stamp_lotus_pad(c, 32, 27, 7, 3, notch_dir=1)
    stamp_lotus_pad(c, 17, 30, 5, 2, notch_dir=-1)

    stamp_white_lotus(c, 27, 23, full=True)
    stamp_white_lotus(c, 40, 27, full=True)
    stamp_white_lotus(c, 15, 24, full=False)

    # 4. Foreground low 3/4 mossy shoreline boulders & flat wet stepping stone (y=28..42)
    rock_lobe_34(
        c,
        [(3, 27), (13, 28), (15, 34), (10, 38), (2, 33)],
        6,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=37,
    )
    rock_lobe_34(
        c,
        [(13, 34), (31, 35), (33, 39), (28, 41), (12, 39)],
        4,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=43,
    )
    rock_lobe_34(
        c,
        [(32, 34), (48, 33), (51, 38), (45, 41), (31, 39)],
        4,
        top_mat="kawara",
        front_mat="rooftile",
        top_t=5,
        front_t=2,
        seed=47,
    )
    rock_lobe_34(
        c,
        [(48, 27), (59, 28), (61, 33), (55, 37), (47, 34)],
        6,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=53,
    )

    # 5. Emerald moss cushions & waterside reed tufts around the rocky shore
    paint_moss_cushion(c, 10, 5, 13, 4, seed=61, bright=True)
    paint_moss_cushion(c, 36, 5, 11, 4, seed=62, bright=True)
    paint_moss_cushion(c, 4, 15, 8, 5, seed=63, bright=True)
    paint_moss_cushion(c, 51, 15, 8, 4, seed=64, bright=False)
    paint_moss_cushion(c, 15, 35, 11, 4, seed=65, bright=True)
    paint_moss_cushion(c, 38, 34, 9, 4, seed=66, bright=False)

    # Waterside jade reed cluster on back-left bank
    for bx, by, bh, t in ((7, 7, 7, 5), (9, 5, 8, 5), (11, 8, 6, 4)):
        c.R(bx, by, 2, bh, "green" if bx < 10 else "foliage", t)

    cleanup_and_selout(c)
    grounded_shadow(c, [(3, 40, 11), (13, 43, 37), (50, 40, 10)])
    return c


def build_stone_lantern(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-ruin-stone-lantern (32x48): 3/4 carved granite Jianghu trail lantern w/ warm flickering amber flame."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Wide 3/4 carved granite base plinth (하대석, x=5..26, y=34..43 — clear 4px 3/4 horizontal top terrace!)
    c.box3(5, 36, 22, 4, 4, "stone", tt=5, ft=3, seed=11)
    c.R(5, 36, 2, 1, None)
    c.R(25, 36, 2, 1, None)
    # Lotus-carved pedestal collar sitting on plinth (x=8..23, y=32..36)
    c.box3(8, 32, 16, 3, 2, "kawara", tt=5, ft=3, seed=17)

    # 2. Sturdy 3/4 octagonal granite column shaft (간주석, x=11..20, y=24..33)
    for py in range(24, 33):
        for px in range(11, 21):
            fx = (px - 11) / 9.0
            t = 5 if fx < 0.25 else (4 if fx < 0.55 else (2 if fx < 0.80 else 1))
            if py == 24:
                t = max(1, t - 2)  # deep cast shadow under middle platform!
            c.P(px, py, "stone" if fx < 0.6 else "kawara", t)

    # 3. Carved 3/4 middle lotus platform ledge (중대석, x=6..25, y=20..24 — crisp 3px horizontal top shelf!)
    c.box3(6, 20, 20, 3, 2, "stone", tt=5, ft=3, seed=23)
    c.HL(7, 22, 17, "stone", 6)     # sunlit front bevel
    # Warm amber bounce-light cast onto the horizontal stone sill directly below the firebox window!
    c.R(12, 20, 8, 2, "cha", 6)
    c.HL(13, 21, 6, "orange", 4)

    # 4. Carved granite firebox chamber (화사석, x=8..23, y=12..20) with stone pillars & glowing lattice window!
    c.R(8, 12, 16, 8, "kawara", 2)
    # Left lit stone corner pillar (x=8..10), right shaded corner pillar (x=21..23), rear right 3/4 side wall
    c.R(8, 12, 3, 8, "stone", 5)
    c.VL(10, 12, 8, "stone", 3)
    c.R(20, 12, 2, 8, "kawara", 3)
    c.R(22, 12, 2, 8, "ibushi", 1)

    # Glowing lattice firebox window (x=11..19, y=13..19): bright orange/yellow flickering flame core!
    c.R(11, 13, 9, 7, "orange", 1)       # warm dark red-amber interior recess
    c.R(12, 14, 7, 6, "orange", 3)       # glowing outer amber aura
    c.R(13, 14, 5, 5, "orange", 4)       # bright flickering orange flame body
    c.R(14, 15, 3, 4, "orange", 5)       # golden-yellow flame tongue (#f6cc7c)
    c.R(14, 16, 2, 2, "yellow", 5)       # white-hot flame core (#eaeae5 — orange+yellow animation hook!)
    # Delicate stone lattice corner mullions framing the flame (without blocking the 3x4 glowing core)
    c.P(11, 13, "stone", 2)
    c.P(19, 13, "stone", 1)
    c.HL(11, 12, 10, "kawara", 1)        # eave soffit shadow above firebox

    # 5. Sweeping 3/4 Wuxia upturned pagoda stone roof (옥개석, x=3..28, y=5..12 — unmistakable 3/4 sloped top plane!)
    roof_rows = [
        (11, 10),  # y=5 upper roof ridge plateau
        (9, 14),   # y=6
        (7, 18),   # y=7 broad 3/4 sloped roof plane
        (5, 22),   # y=8
        (3, 26),   # y=9 wide flaring pagoda eaves
        (2, 28),   # y=10 upturned eave tips!
        (4, 24),   # y=11 front eave thickness fascia
    ]
    for idx, (rx, rw) in enumerate(roof_rows):
        py = 5 + idx
        for dx in range(rw):
            px = rx + dx
            fx = dx / max(1, rw - 1)
            rib = (dx // 3) % 2
            if idx == 6:
                c.P(px, py, "kawara", 2 if fx < 0.55 else 1)
            elif idx == 5:
                # Bright sunlit front eave bevel + upturned pagoda horn tips at left/right corners!
                c.P(px, py, "stone" if fx < 0.72 else "kawara", 6 if fx < 0.58 else 4)
            else:
                base = 5 if fx < 0.42 else (4 if fx < 0.74 else 3)
                c.P(px, py, "stone" if (fx < 0.65 and rib == 0) else "kawara", base)
    # Upturned Wuxia pagoda corner horns at y=8..9 (x=2..3 and x=28..29)
    c.R(2, 8, 2, 2, "stone", 6)
    c.R(28, 8, 2, 2, "kawara", 4)

    # Top carved lotus-bud finial jewel (보주, x=13..18, y=1..5)
    c.R(13, 4, 6, 2, "kawara", 4)
    c.R(14, 2, 4, 2, "stone", 5)
    c.R(15, 1, 2, 2, "stone", 6)

    # 6. Lush temple moss cushions draping the left roof slope & base plinth + fallen crimson plum petal
    paint_moss_cushion(c, 5, 6, 9, 4, seed=31, bright=True)
    paint_moss_cushion(c, 5, 35, 8, 4, seed=32, bright=True)
    paint_moss_cushion(c, 19, 37, 7, 4, seed=33, bright=False)
    c.R(14, 38, 3, 2, "pink", 5)
    c.P(16, 39, "red", 4)

    cleanup_and_selout(c)
    grounded_shadow(c, [(5, 44, 22)])
    return c


def build_martial_stele(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-ruin-martial-stele (32x48): 3/4 weathered upright stone tablet engraved w/ vermilion seal strokes & moss."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Heavy 3/4 carved granite pedestal plinth (비좌, x=3..28, y=34..43 — clear 5px horizontal 3/4 top terrace!)
    c.box3(3, 34, 26, 5, 5, "stone", tt=5, ft=3, seed=41)
    c.R(3, 34, 2, 1, None)
    c.R(27, 34, 2, 1, None)
    # Recessed socket shadow collar where upright monolith meets horizontal pedestal top
    c.R(7, 35, 18, 2, "kawara", 1)

    # 2. Upright weathered 3/4 granite stele monolith (x=7..24, y=4..35)
    # Clear 3/4 perspective: arched bevelled top cap (y=4..8), broad front tablet face (x=7..20), 4px shaded right thickness plane (x=21..24)!
    for py in range(5, 36):
        in_top = 3 if py == 5 else (2 if py == 6 else (1 if py == 7 else 0))
        x0, x1 = 7 + in_top, 24 - in_top
        for px in range(x0, x1 + 1):
            if py <= 8:
                # Rounded 3/4 horizontal top crown bevel of the stele!
                t = 6 if (py >= 7 and px < 19) else (5 if px < 20 else 3)
                c.P(px, py, "stone" if px < 20 else "kawara", t)
            elif px >= 21:
                # 3/4 right side thickness plane of the thick stone monolith!
                _, ct = tex_cluster(px, py, "ibushi", 2 if px < 23 else 1, s=53, scale=3, amt=0.30)
                c.P(px, py, "ibushi", ct)
            elif px == 7:
                # Sunlit 1px left chamfer edge
                c.P(px, py, "stone", 5 if py < 28 else 4)
            else:
                # Broad weathered front tablet face (stone/kawara cluster grain)
                mat = "stone" if ((px // 4 + py // 4) % 3 != 0) else "kawara"
                _, ct = tex_cluster(px, py, mat, 4 if py < 26 else 3, s=59, scale=3, amt=0.30)
                c.P(px, py, mat, ct)

    # Recessed inner calligraphy border frame on front face (x=9..19, y=10..33)
    c.VL(9, 10, 23, "kawara", 2)
    c.VL(19, 10, 23, "stone", 5)
    c.HL(9, 10, 11, "kawara", 2)

    # 3. Bold engraved vermilion Wuxia martial-scripture seal strokes (주칠 비급 각자 — chunky 2-3px strokes + 1px lit bevel!)
    # Right column (major martial sect seal characters) & left column (sword-formula glyphs)
    glyph_blocks = [
        # Right column (x=15..17)
        (15, 12, 3, 2, "red", 4),
        (16, 14, 2, 3, "red", 3),
        (15, 18, 3, 2, "brick", 4),
        (15, 20, 2, 3, "red", 3),
        (15, 25, 3, 2, "red", 4),
        (16, 27, 2, 3, "brick", 3),
        # Left column (x=11..13)
        (11, 13, 3, 2, "red", 4),
        (11, 15, 2, 3, "red", 3),
        (11, 20, 3, 2, "red", 4),
        (12, 22, 2, 2, "brick", 4),
        # Vermilion master seal stamp at lower-left (x=11..13, y=27..30)
        (11, 27, 3, 4, "red", 4),
    ]
    for gx, gy, gw, gh, gmat, gt in glyph_blocks:
        c.R(gx, gy, gw, gh, gmat, gt)
        c.HL(gx, gy + gh, gw, "stone", 5)  # chiseled bottom catchlight inside each engraved character!
    c.P(12, 28, "pink", 5)  # seal stamp inner stroke accent

    # Ancient diagonal sword-slash crack cutting across the stele face (from x=8,y=23 to x=22,y=26)
    for dx in range(14):
        cx_p, cy_p = 8 + dx, 23 + (dx // 4)
        c.P(cx_p, cy_p, "ibushi", 0)
        c.P(cx_p, cy_p + 1, "stone", 5 if cx_p < 20 else 3)

    # 4. Thick emerald moss cap & hanging forest vine draping the upper-left crown and base plinth
    paint_moss_cushion(c, 6, 4, 12, 6, seed=71, bright=True)
    c.R(7, 10, 3, 5, "foliage", 3)
    c.R(7, 10, 2, 3, "moss", 4)
    paint_moss_cushion(c, 3, 34, 9, 5, seed=72, bright=True)
    paint_moss_cushion(c, 20, 37, 8, 5, seed=73, bright=False)

    cleanup_and_selout(c)
    grounded_shadow(c, [(3, 44, 26)])
    return c


def build_incense_brazier(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-craft-incense-brazier (32x32): 3/4 tripod dark-iron ritual brazier w/ glowing orange embers on stone plinth."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Carved 3/4 blue-grey granite plinth slab at base (x=3..28, y=20..27 — wide horizontal 3/4 stone top!)
    c.box3(3, 20, 26, 5, 3, "stone", tt=5, ft=3, seed=81)
    c.R(3, 20, 2, 1, None)
    c.R(27, 20, 2, 1, None)
    paint_moss_cushion(c, 3, 21, 7, 4, seed=83, bright=True)
    paint_moss_cushion(c, 23, 22, 6, 4, seed=84, bright=False)

    # Cast shadow + warm ember bounce glow on the horizontal stone plinth directly under the tripod bowl
    c.R(9, 21, 14, 3, "kawara", 1)
    c.HL(13, 21, 6, "cha", 5)

    # 2. Three sturdy curved dark-iron beast-paw tripod legs (삼족 정, front-left, front-right, and center-front/rear)
    # Left tripod leg (x=7..10, y=17..23)
    c.R(7, 17, 3, 6, "steel", 3)
    c.VL(7, 17, 6, "steel", 5)
    c.R(6, 22, 4, 2, "cha", 5)  # bronze paw foot
    # Right tripod leg (x=22..25, y=17..23)
    c.R(22, 17, 3, 6, "kuro", 2)
    c.VL(24, 17, 6, "kuro", 0)
    c.R(22, 22, 4, 2, "cha", 3)
    # Center-front tripod leg (x=14..17, y=19..25)
    c.R(14, 19, 4, 6, "steel", 3)
    c.VL(14, 19, 6, "steel", 4)
    c.VL(17, 19, 6, "kuro", 1)
    c.R(14, 24, 4, 2, "cha", 4)

    # 3. Twin upright ritual bronze/iron cauldron loop handles ("ears" 좌우 쌍이, y=6..13)
    # Left handle ear (x=4..7, y=6..13)
    c.R(4, 6, 4, 7, "cha", 5)
    c.R(4, 6, 2, 2, "cha", 6)
    c.R(6, 8, 2, 3, "kuro", 1)
    # Right handle ear (x=24..27, y=6..13)
    c.R(24, 6, 4, 7, "cha", 3)
    c.R(24, 8, 2, 3, "kuro", 0)

    # 4. Squat rounded 3/4 dark-iron & bronze ritual cauldron belly (x=6..25, y=9..20)
    for py in range(10, 20):
        in_x = 2 if py == 19 else (1 if py in (10, 18) else 0)
        x0, x1 = 6 + in_x, 25 - in_x
        for px in range(x0, x1 + 1):
            fx = (px - x0) / max(1, x1 - x0)
            relief = (py in (14, 15)) and ((px // 2) % 2 == 0)
            if relief:
                # Archaic Wuxia bronze cloud-thunder relief band around cauldron waist!
                c.P(px, py, "cha", 5 if fx < 0.48 else 3)
            elif fx < 0.24:
                c.P(px, py, "steel", 5 if py < 16 else 4)
            elif fx < 0.56:
                c.P(px, py, "steel" if (px + py) % 3 else "ibushi", 3)
            elif fx < 0.80:
                c.P(px, py, "kuro", 2)
            else:
                c.P(px, py, "kuro", 1 if py < 17 else 0)

    # 5. Wide 3/4 elliptical open brazier mouth (x=7..24, y=7..13) filled with glowing orange/yellow embers!
    for py in range(7, 14):
        for px in range(7, 25):
            dx, dy = (px - 15.5) / 8.8, (py - 10.0) / 3.2
            d2 = dx * dx + dy * dy
            if d2 > 1.05:
                continue
            if d2 >= 0.72:
                # Thick bevelled bronze-iron cauldron lip
                c.P(px, py, "cha" if (dy > 0 and dx < 0.5) else "steel", 6 if (dy > 0 and dx < 0.3) else (4 if dx < 0 else 2))
            else:
                # Dark incense ash bed + glowing burning red-orange-yellow coal embers!
                if d2 < 0.16:
                    c.P(px, py, "yellow", 5)  # white-hot spark core (#eaeae5)
                elif d2 < 0.36:
                    c.P(px, py, "orange", 5 if dx <= 0.1 else 4)  # bright amber-gold embers (#f6cc7c / #e8a448)
                elif d2 < 0.56:
                    c.P(px, py, "orange" if (px + py) % 2 == 0 else "red", 3)
                else:
                    c.P(px, py, "asphalt", 1)

    # Extra glowing ember flame tongue & fragrant pale incense smoke curl rising from center (y=2..8)
    c.R(14, 7, 4, 2, "orange", 5)
    c.R(15, 6, 2, 2, "orange", 4)
    c.R(13, 3, 2, 3, "coolwhite", 4)
    c.R(15, 1, 2, 3, "cream", 5)

    cleanup_and_selout(c)
    grounded_shadow(c, [(3, 28, 26)])
    return c


def paint_spirit_cap(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    stalk_h: int,
    lean: int = 0,
    use_blue_crown: bool = True,
) -> None:
    """Sculpt a 3/4 scalloped bioluminescent teal-and-blue Wuxia spirit mushroom (야광 영초)."""
    # Luminous curved cyan-glass stalk with glowing gill under-light
    for dy in range(stalk_h):
        py = cy + ry + dy
        sx = cx + (lean * dy) // max(1, stalk_h) - 1
        sw = 3 if rx >= 5 else 2
        c.P(sx, py, "glass", 6 if dy < stalk_h - 1 else 5)
        c.P(sx + 1, py, "teal", 4 if dy > 0 else 5)
        if sw == 3:
            c.P(sx + 2, py, "blue", 3 if dy > 0 else 2)

    # 3/4 domed & scalloped bioluminescent cap using vivid `teal` (2..5) AND `blue` (2..5) + `glass` (6)!
    for dy in range(-ry, ry + 2):
        if dy == ry + 1:
            # Scalloped front skirt lobes + glowing cyan gill slit
            for ox in range(-rx + 1, rx - 1, 3):
                c.R(cx + ox, cy + ry, 2, 2, "teal" if ox <= 0 else "blue", 4 if ox <= 0 else 3)
            continue
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span < 1:
            continue
        for dx in range(-span, span + 1):
            px, py = cx + dx, cy + dy
            fx = (dx + span) / max(1, 2 * span)
            if dy == ry:
                c.P(px, py, "teal" if fx < 0.5 else "blue", 3 if fx < 0.5 else 2)
            elif dy <= -ry + 1 and fx < 0.65:
                c.P(px, py, "teal", 5)
            elif fx < 0.45 and dy <= 0:
                c.P(px, py, "teal" if not use_blue_crown else "glass", 5 if not use_blue_crown else 6)
            elif fx < 0.72:
                c.P(px, py, "blue" if use_blue_crown else "teal", 5 if dy < 0 else 4)
            else:
                c.P(px, py, "blue", 3 if dy <= 0 else 2)

    # Bioluminescent spirit spots (>=2x2 luminous clusters, zero 1px dots!)
    c.R(cx - max(1, rx // 2), cy - max(1, ry // 2), 2, 2, "coolwhite", 5)
    if rx >= 5:
        c.R(cx + 1, cy - 1, 2, 2, "teal", 5)
        c.R(cx - 1, cy, 2, 2, "blue", 5)


def build_fungi_glow_elixir(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-fungi-glow-elixir (32x32): 3/4 glowing cyan-and-teal spirit mushrooms beside mossy slate pebbles."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Night-shaded mossy forest bed & faceted 3/4 dark blue-slate pebbles bathed in cyan bounce-light
    rock_lobe_34(
        c,
        [(18, 19), (27, 18), (30, 22), (26, 25), (17, 24)],
        4,
        top_mat="kawara",
        front_mat="rooftile",
        top_t=4,
        front_t=2,
        seed=91,
    )
    rock_lobe_34(
        c,
        [(3, 21), (11, 20), (13, 23), (9, 25), (2, 24)],
        4,
        top_mat="rooftile",
        front_mat="kawara",
        top_t=4,
        front_t=1,
        seed=97,
    )
    paint_moss_cushion(c, 5, 22, 21, 6, seed=101, bright=False)
    # Contiguous bioluminescent teal & blue bounce-light pools on the moss & pebble tops!
    c.R(9, 23, 8, 3, "teal", 3)
    c.R(11, 24, 4, 2, "teal", 4)
    c.R(19, 19, 6, 2, "blue", 4)
    c.R(17, 24, 6, 3, "blue", 3)

    # Glowing jade-cyan spirit-herb blades (영초) framing the mushrooms
    for x0, y0, x1, y1, mat, t in (
        (10, 24, 4, 15, "teal", 4),
        (11, 24, 5, 16, "foliage", 3),
        (22, 23, 28, 14, "teal", 4),
        (23, 23, 29, 15, "blue", 3),
    ):
        c.line(x0, y0, x1, y1, mat, t)

    # 2. Three staggered 3/4 glowing cyan-teal-blue spirit elixir mushrooms (back-to-front!)
    # Medium right-center blue-crowned spirit mushroom
    paint_spirit_cap(c, 21, 12, 5, 3, stalk_h=8, lean=-1, use_blue_crown=True)
    # Hero tall left-center teal-and-blue glowing elixir canopy
    c.shift_rect(16, 10, 3, 4, -1)
    paint_spirit_cap(c, 12, 8, 6, 4, stalk_h=11, lean=1, use_blue_crown=False)
    # Young front-center glowing blue-teal sprout mushroom
    paint_spirit_cap(c, 16, 18, 4, 2, stalk_h=6, lean=0, use_blue_crown=True)

    cleanup_and_selout(c)
    grounded_shadow(c, [(3, 28, 26)])
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "mu-w05-water-lotus-pond": build_lotus_pond,
        "mu-w05-ruin-stone-lantern": build_stone_lantern,
        "mu-w05-ruin-martial-stele": build_martial_stele,
        "mu-w05-craft-incense-brazier": build_incense_brazier,
        "mu-w05-fungi-glow-elixir": build_fungi_glow_elixir,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
