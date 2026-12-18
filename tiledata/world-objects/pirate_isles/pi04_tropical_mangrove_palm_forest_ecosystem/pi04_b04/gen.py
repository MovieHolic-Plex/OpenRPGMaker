#!/usr/bin/env python3
"""pi04_b04 generator — Pirate Isles Tropical Mangrove & Palm Forest Ecosystem (8 base sprites).

Covers:
  1. pi-w04-fungi-biolum-coral      (32x32, formClass=A, decal=False) — bright `teal`/`blue` glow
  2. pi-w04-fauna-firefly-taro      (32x32, formClass=A, decal=False) — bright `yellow` fireflies
  3. pi-w04-craft-wild-honey-hollow (32x32, formClass=B, decal=False) — bright `yellow` honey
  4. pi-w04-flora-hibiscus-petal-mat (32x32, formClass=C, decal=True) — >=35% transparent, 0 foot_shadow
  5. pi-w04-flora-palm-coconut-mat  (32x32, formClass=C, decal=True)  — >=35% transparent, 0 foot_shadow
  6. pi-w04-water-lagoon-puddle     (32x32, formClass=C, decal=True)  — `blue` water, >=35% transparent, 0 foot_shadow
  7. pi-w04-flora-basalt-stepstones (32x32, formClass=C, decal=True)  — >=35% transparent, 0 foot_shadow
  8. pi-w04-flora-jungle-clover-mat (32x32, formClass=C, decal=True)  — >=35% transparent, 0 foot_shadow
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Helpers ─────────────────────────────────────────────────


def cluster_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2px chamfered cluster block (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_rows(c: MaterialCanvas, x0: int, y0: int, rows: list[str], legend: dict[str, tuple[str, int]]) -> None:
    """Stamp explicit character-mapped pixel cluster rows onto MaterialCanvas."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                mat, tone = legend[ch]
                c.P(x0 + dx, y0 + dy, mat, tone)


def paint_spans(c: MaterialCanvas, x0: int, y0: int, spans: list[tuple[int, int]], mat: str, tone: int) -> None:
    """Paint horizontal scanline spans [(dx0, dx1), ...] starting at (x0, y0)."""
    for dy, (sx0, sx1) in enumerate(spans):
        if sx1 >= sx0:
            c.HL(x0 + sx0, y0 + dy, sx1 - sx0 + 1, mat, tone)


def grounded_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 5) -> None:
    """Paint an opaque 2px grounded contact shadow in 3-4px ink[0..1] clusters (NEVER used on decals)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = (dx // 4 + dy + seed) % 3
                c.P(px, py, "ink", 0 if (dy == 0 and band != 2) else 1)


def clean_and_selout(c: MaterialCanvas, *, is_decal: bool = False, skip_mats: set[str] | None = None) -> None:
    """Clean isolated 1px noise and apply Derek Yu v3.1 directional sel-out."""
    skips = skip_mats or {"ink", "yellow", "orange", "coolwhite", "white"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in skips:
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
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skips:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if is_decal:
                if mat in ("blue", "teal", "glass", "white", "coolwhite", "pink", "red", "yellow", "orange"):
                    continue
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1))
            else:
                if dn_e or (rt_e and not up_e and y > c.h * 0.50):
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))


# ── 1. pi-w04-fungi-biolum-coral (32x32, decal=False) ────────────────────────


def build_fungi_biolum_coral(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 glowing cyan-and-teal tropical bioluminescent fungi on mossy volcanic rock."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Squat 3/4 dark volcanic basalt rock base (x=3..28, y=16..28) with horizontal 3/4 top shelf
    for y in range(16, 28):
        in_x = 3 if y in (16, 27) else (1 if y in (17, 26) else 0)
        for x in range(3 + in_x, 29 - in_x):
            bx, by = x // 3, y // 2
            v = h32(bx, by, 17) % 4
            if y <= 20:
                # 3/4 horizontal top rock shelf bathed in teal/blue bioluminescent bounce light!
                mat = "teal" if v == 0 else ("blue" if v == 1 else "kuro")
                t = 3 if mat in ("teal", "blue") else (4 if x < 18 else 3)
            elif y == 21:
                mat, t = "pavement", (4 if x < 17 else 2)
            else:
                mat = "asphalt" if v == 0 else "kuro"
                t = 2 if (x < 14 and y < 26) else (1 if x < 22 else 0)
            c.P(x, y, mat, t)

    # Mossy jungle cushions on rock shoulders catching cyan-teal glow
    cluster_pad(c, 4, 17, 7, 4, "foliage", 3)
    c.R(5, 17, 4, 2, "teal", 4)
    cluster_pad(c, 20, 18, 7, 4, "moss", 3)
    c.R(21, 18, 4, 2, "teal", 3)
    cluster_pad(c, 11, 22, 8, 3, "blue", 3)
    c.R(13, 22, 4, 2, "teal", 4)

    # 2. Branching deep-sea coral-fungi tendrils behind main glowing caps (`blue` & `teal` hook!)
    for tx, ty, th, m_hi, m_sh in ((8, 9, 8, "teal", "blue"), (22, 8, 10, "blue", "teal")):
        c.R(tx, ty, 2, th, m_hi, 4)
        c.VL(tx + 2, ty + 1, th - 1, m_sh, 3)
        c.R(tx - 2, ty + 2, 3, 2, m_hi, 5)
        c.R(tx + 1, ty, 3, 2, "glass", 6)

    # 3. Helper for 3/4 scalloped coral-cup glowing mushroom (luminous stalk + ruffled 3/4 cup cap)
    def paint_coral_shroom(cx: int, sy0: int, sy1: int, sw: int, cy: int, rx: int, ry: int, primary: str) -> None:
        sec = "blue" if primary == "teal" else "teal"
        # Luminous translucent stalk
        for py in range(sy0, sy1 + 1):
            for dx in range(sw):
                px = cx - sw // 2 + dx
                t = 6 if dx == 0 else (5 if dx < sw - 1 else 3)
                c.P(px, py, "glass" if dx < sw - 1 else sec, min(c.ramp_len("glass" if dx < sw - 1 else sec) - 1, t))
        # Ruffled 3/4 coral-mushroom dome + glowing concave cup top plane
        for dy in range(-ry, ry + 1):
            in_w = 2 if abs(dy) == ry else (1 if abs(dy) == ry - 1 else 0)
            w = max(4, rx * 2 - in_w * 2)
            x0 = cx - w // 2
            for i in range(w):
                fx = i / max(1, w - 1)
                if dy == -ry or (dy == -ry + 1 and fx < 0.65):
                    m, t = primary, 5
                elif dy <= 0 and 0.22 <= fx <= 0.72:
                    m, t = ("coolwhite", 5) if (dy == -1 and 0.32 <= fx <= 0.58) else ("glass", 6)
                elif dy == ry:
                    m, t = sec, (3 if fx < 0.45 else 2)
                elif fx > 0.75:
                    m, t = sec, 3
                else:
                    m, t = primary, (5 if fx < 0.38 else 4)
                c.P(x0 + i, cy + dy, m, t)
        # Glowing under-cap gills
        c.HL(cx - rx + 2, cy + ry + 1, max(3, rx * 2 - 4), "blue", 4)

    # Back-right medium blue-cyan coral shroom
    paint_coral_shroom(20, 13, 20, 3, 11, 5, 3, "blue")
    # Hero center-left tall teal-cyan coral shroom
    paint_coral_shroom(13, 9, 21, 4, 7, 6, 3, "teal")
    # Front-left & front-right smaller glowing coral sprouts
    paint_coral_shroom(7, 17, 22, 3, 16, 4, 2, "blue")
    paint_coral_shroom(24, 17, 22, 3, 16, 4, 2, "teal")

    # Floating 2x2 glowing cyan spore clusters
    c.R(5, 6, 2, 2, "teal", 5)
    c.P(5, 6, "coolwhite", 5)
    c.R(25, 5, 2, 2, "blue", 5)
    c.P(25, 5, "glass", 6)

    clean_and_selout(c, is_decal=False, skip_mats={"ink", "teal", "blue", "glass", "coolwhite"})
    grounded_shadow(c, 4, 28, 24, h=2, seed=4)
    return c


# ── 2. pi-w04-fauna-firefly-taro (32x32, decal=False) ────────────────────────


def paint_taro_leaf(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    notch_side: str = "top",
    bright: bool = True,
    gold_kiss: bool = False,
    seed: int = 1,
) -> None:
    """Sculpt a broad 3/4 tropical heart-shaped taro (elephant-ear) leaf with cleft & pale vein."""
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        # Taper toward leaf tip (bottom/side) and broad lobed top
        taper = 1.0 - max(0.0, ny - 0.15) * 0.65 if notch_side == "top" else (1.0 - abs(ny) * 0.45)
        hw = max(2, int(round(rx * taper)))
        if abs(dy) == ry:
            hw = max(2, hw - 2)
        for dx in range(-hw, hw + 1):
            # Heart-shaped basal V-notch on taro leaf
            if notch_side == "top" and dy <= -ry + 1 and abs(dx) <= 1:
                continue
            if notch_side == "left" and dx <= -hw + 1 and abs(dy) <= 1:
                continue
            px, py = cx + dx, cy + dy
            bx, by = px // 3, py // 2
            m = "foliage" if (h32(bx, by, seed) % 2 == 0) else "green"
            lit = (-dx / max(1.0, rx)) * 0.5 + (-ny) * 0.7
            if dy == ry or (dx == hw and dy > 0):
                m, t = "foliage", 1
            elif lit > 0.30:
                t = (5 if m == "green" else 6) if bright else 4
            elif lit > -0.15:
                t = 4 if bright else 3
            else:
                t = 2
            c.P(px, py, m, min(c.ramp_len(m) - 1, t))

    # Pale emerald/moss midrib vein + warm golden firefly bounce highlight!
    c.R(cx - 1, cy - 1, 3, 2, "moss", 5 if bright else 4)
    if gold_kiss:
        c.R(cx - 2, cy - 2, 3, 2, "yellow", 4)
        c.P(cx - 1, cy - 2, "yellow", 5)


def build_fauna_firefly_taro(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 broad tropical taro leaves twinkling with hovering golden jungle fireflies."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp mossy volcanic stones & jungle soil clump at base (x=5..26, y=21..28)
    cluster_pad(c, 6, 22, 20, 6, "soil", 2)
    cluster_pad(c, 5, 23, 8, 5, "pavement", 3)
    c.HL(6, 23, 5, "stone", 4)
    cluster_pad(c, 19, 23, 8, 5, "kuro", 3)
    cluster_pad(c, 11, 24, 10, 4, "moss", 3)

    # 2. Thick fleshy 3/4 taro petioles (stalks) radiating from crown center (15, 24)
    for x0, y0, x1, y1 in ((15, 23, 9, 13), (16, 23, 22, 13), (15, 24, 7, 19), (17, 24, 24, 19), (15, 22, 15, 9)):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            px = round(x0 + (x1 - x0) * s / steps)
            py = round(y0 + (y1 - y0) * s / steps)
            c.P(px, py, "green", 4)
            c.P(px + 1, py, "foliage", 2)

    # 3. Five lush overlapping 3/4 broad tropical taro leaves (back-to-front!)
    paint_taro_leaf(c, 16, 8, 6, 4, notch_side="top", bright=True, gold_kiss=True, seed=11)
    paint_taro_leaf(c, 8, 12, 6, 4, notch_side="top", bright=True, gold_kiss=True, seed=23)
    paint_taro_leaf(c, 23, 13, 6, 4, notch_side="left", bright=False, gold_kiss=True, seed=37)
    paint_taro_leaf(c, 9, 20, 6, 4, notch_side="top", bright=True, gold_kiss=False, seed=49)
    paint_taro_leaf(c, 21, 20, 6, 4, notch_side="left", bright=True, gold_kiss=True, seed=61)

    # 4. Five Twinkling Hovering Golden Jungle Fireflies (bright `yellow` hook + warm amber aura!)
    fireflies = [
        (5, 4, True),    # upper-left hovering firefly
        (24, 5, True),   # upper-right hovering firefly
        (15, 13, True),  # central firefly glowing above taro cleft
        (3, 15, False),  # far-left hovering firefly
        (26, 17, False), # lower-right hovering firefly
    ]
    for fx, fy, lg in fireflies:
        if lg:
            c.R(fx, fy, 3, 3, "orange", 4)
            c.R(fx, fy, 2, 2, "yellow", 5)
            c.P(fx, fy, "cream", 6)
            c.P(fx + 2, fy + 1, "yellow", 4)
        else:
            c.R(fx, fy, 3, 2, "yellow", 4)
            c.R(fx, fy, 2, 2, "yellow", 5)
            c.P(fx + 2, fy + 1, "orange", 4)

    clean_and_selout(c, is_decal=False, skip_mats={"ink", "yellow", "orange", "cream"})
    grounded_shadow(c, 5, 28, 22, h=2, seed=8)
    return c


# ── 3. pi-w04-craft-wild-honey-hollow (32x32, decal=False) ───────────────────


def build_craft_wild_honey_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 mossy hollow stump brimming with golden honeycomb and orbiting bees."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Sturdy 3/4 rotted tropical hardwood stump & flared roots (x=3..28, y=12..28)
    for y in range(13, 27):
        flare = max(0, (y - 20) // 2)
        xl, xr = 6 - flare, 25 + flare
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            plate = (x // 3 + y // 4) % 3
            if fx < 0.24:
                mat, t = ("cedar", 5) if plate == 0 else ("wood", 5)
            elif fx < 0.55:
                mat, t = ("wood", 4) if plate != 2 else ("wood", 3)
            elif fx < 0.80:
                mat, t = ("wood", 2) if plate == 0 else ("darkwood", 3)
            else:
                mat, t = "darkwood", (1 if y < 24 else 0)
            c.P(x, y, mat, t)

    # Staggered front root toes & lush emerald moss pads
    cluster_pad(c, 2, 24, 5, 4, "wood", 4)
    cluster_pad(c, 10, 25, 5, 4, "wood", 3)
    cluster_pad(c, 23, 24, 6, 4, "darkwood", 2)
    cluster_pad(c, 4, 18, 6, 5, "moss", 4)
    c.R(5, 18, 4, 2, "foliage", 5)
    cluster_pad(c, 21, 21, 6, 4, "foliage", 3)
    c.R(6, 22, 2, 2, "pink", 5)  # tiny tropical bloom on mossy root

    # 2. 3/4 Hollow Stump Crown + Recessed Inner Wooden Back Wall (x=5..26, y=6..16)
    rim_rows = [
        "....bbbb..bbbbbb......",  # y=6 jagged sunlit back wood rim
        "..bbWWWWbbWWWWWWcc....",  # y=7
        ".bWWWssssssssssLLLc...",  # y=8 inner back wood wall shadow
        "bWWssiiiiiiiiIIssLLd..",  # y=9 visible 3/4 inner hollow wall!
        "bWWsddddddddddddsLLd..",  # y=10
        "bWWsdHHHHHHHHHHdsLLd..",  # y=11 golden honeycomb bed
        "bLLsdHHHHHHHHHHdsLLd..",  # y=12
        ".cLLdHHHHHHHHHHdLLd...",  # y=13
        "..cLLLLLLLLLLLLLLdd...",  # y=14 front wood lip
        "....ccBBBBBBBBdd......",  # y=15 1px front bevel
    ]
    paint_rows(
        c,
        5,
        6,
        rim_rows,
        {
            "b": ("wood", 5),
            "c": ("wood", 4),
            "d": ("darkwood", 2),
            "W": ("cedar", 5),
            "L": ("cedar", 4),
            "B": ("cedar", 6),
            "s": ("darkwood", 1),
            "i": ("wood", 2),
            "I": ("wood", 4),
            "H": ("orange", 4),
        },
    )

    # 3. Tiered 3/4 Golden Honeycomb Slabs & Thick Dripping Honey (`yellow` + `orange` hook!)
    # Sculpt 3 plump overlapping golden honeycomb combs rising out of the hollow (x=9..22, y=6..15)
    comb_rows = [
        "...YYYY..yyyy...",  # y=7 twin honeycomb crowns jutting out of hollow!
        "..YCYoYYyYYoYy..",  # y=8 hexagonal cell dimples ('o') + cream wax sheen ('C')
        ".YYYYYoYYYYoYYo.",  # y=9
        ".YYoYYYYYoYYYYo.",  # y=10
        ".YYYYoYYYYYoYYd.",  # y=11
        "..YYYYYYYYYYYdd.",  # y=12
        "...oYYYYYYYYoo..",  # y=13 brimming golden honey pool at front rim
    ]
    paint_rows(
        c,
        8,
        7,
        comb_rows,
        {
            "C": ("cream", 6),
            "Y": ("yellow", 5),
            "y": ("yellow", 4),
            "o": ("orange", 4),
            "d": ("orange", 3),
        },
    )
    # Thick glossy golden honey drips spilling over the front wooden rim (x=12..19, y=14..21)!
    c.R(12, 14, 3, 5, "yellow", 5)
    c.P(12, 14, "cream", 6)
    c.R(13, 18, 2, 3, "orange", 4)
    c.R(17, 14, 3, 4, "orange", 5)
    c.R(17, 14, 2, 2, "yellow", 5)

    # 4. Three Orbiting Striped Jungle Honeybees (chunky 3x2 bodies + 2x1 bright wings, zero 1px dots!)
    for bx, by in ((4, 5), (24, 4), (25, 12)):
        c.HL(bx + 1, by, 2, "coolwhite", 5)   # 2px translucent bee wing
        c.P(bx, by + 1, "yellow", 5)          # bright yellow head/thorax
        c.P(bx + 1, by + 1, "darkwood", 1)    # dark bee stripe
        c.P(bx + 2, by + 1, "yellow", 5)      # bright yellow abdomen
        c.P(bx + 1, by + 2, "orange", 4)      # warm belly

    clean_and_selout(c, is_decal=False, skip_mats={"ink", "yellow", "orange", "cream", "coolwhite"})
    grounded_shadow(c, 3, 28, 26, h=2, seed=7)
    return c


# ── 4. pi-w04-flora-hibiscus-petal-mat (32x32, decal=True) ───────────────────


def paint_hibiscus_bloom_34(c: MaterialCanvas, x: int, y: int, *, crimson: bool = True) -> None:
    """Sculpt a 7x6 3/4 fallen tropical hibiscus blossom with 5 ruffled petals & golden stamen."""
    m = "red" if crimson else "pink"
    rows = [
        "..PP.pp..",
        ".PPPPppp.",
        "PPPYCyppp",
        "PPPyyyppd",
        ".pppdddd.",
    ]
    paint_rows(
        c,
        x,
        y,
        rows,
        {
            "P": (m, 5),
            "p": (m, 4),
            "d": (m, 2),
            "Y": ("yellow", 5),
            "y": ("orange", 4),
            "C": ("cream", 6),
        },
    )


def build_flora_hibiscus_petal_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 ground decal of red, pink, and yellow tropical petals (>=35% transparent, 0 foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Scattered emerald hibiscus leaf beds anchoring 3 organic petal drifts across all 4 quadrants
    leaf_clusters = [
        (4, 5, 9, 5, "foliage", 4),
        (18, 4, 9, 5, "green", 4),
        (10, 12, 11, 6, "foliage", 3),
        (3, 19, 9, 6, "moss", 4),
        (18, 19, 10, 6, "green", 3),
    ]
    for lx, ly, lw, lh, lmat, lt in leaf_clusters:
        cluster_pad(c, lx, ly, lw, lh, lmat, lt)
        c.HL(lx + 1, ly, max(2, lw - 3), lmat, min(c.ramp_len(lmat) - 1, lt + 1))
        c.HL(lx + 1, ly + lh - 1, max(2, lw - 2), "foliage", 2)

    # 2. Three whole 3/4 tropical hibiscus blossoms (crimson & coral-pink)
    paint_hibiscus_bloom_34(c, 5, 6, crimson=True)
    paint_hibiscus_bloom_34(c, 19, 18, crimson=False)
    paint_hibiscus_bloom_34(c, 11, 13, crimson=True)

    # 3. Drifted 3-4px tropical red, pink, golden-yellow & plumeria-cream petal clusters
    petals = [
        (19, 5, 4, 3, "pink", 5, "pink", 3),
        (23, 7, 4, 3, "yellow", 5, "orange", 4),
        (14, 7, 3, 2, "cream", 6, "yellow", 4),
        (4, 20, 5, 3, "pink", 5, "red", 3),
        (8, 22, 4, 3, "yellow", 5, "orange", 4),
        (22, 13, 4, 3, "red", 5, "red", 3),
        (13, 22, 4, 3, "cream", 6, "yellow", 5),
        (5, 14, 4, 2, "orange", 5, "red", 4),
    ]
    for px, py, pw, ph, m1, t1, m2, t2 in petals:
        cluster_pad(c, px, py, pw, ph, m2, t2)
        c.R(px, py, max(2, pw - 1), max(1, ph - 1), m1, t1)

    clean_and_selout(c, is_decal=True)
    return c


# ── 5. pi-w04-flora-palm-coconut-mat (32x32, decal=True) ─────────────────────


def paint_fallen_palm_frond(
    c: MaterialCanvas,
    spine: list[tuple[int, int]],
    *,
    fresh: bool = True,
) -> None:
    """Sculpt a 3/4 feather-ribbed fallen coconut palm frond with rachis spine & angled 2-4px pinnae."""
    m_hi = "green" if fresh else "moss"
    m_lo = "foliage"
    for idx, (sx, sy) in enumerate(spine):
        # 2px woody/golden palm rachis spine
        c.P(sx, sy, "straw", 5 if idx < len(spine) // 2 else 4)
        c.P(sx, sy + 1, "straw", 3)
        if idx % 2 == 0 and 1 <= idx <= len(spine) - 2:
            # Upper-left sunlit feather leaflet & lower-right shaded feather leaflet (chunky 2-3px wide!)
            c.R(sx - 1, sy - 3, 3, 3, m_hi, 5 if fresh else 4)
            c.P(sx + 1, sy - 2, m_lo, 4)
            c.R(sx, sy + 2, 3, 3, m_lo, 3 if fresh else 2)
            c.P(sx, sy + 2, m_hi, 4)


def build_flora_palm_coconut_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 fallen green palm fronds and split coconut shells ground decal (>=35% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Underlying sun-bronzed older fallen palm frond sweeping top-right to bottom-left
    spine_back = [(26 - i, 6 + (i * 15) // 20) for i in range(21)]
    paint_fallen_palm_frond(c, spine_back, fresh=False)

    # 2. Fresh vibrant emerald fallen palm frond arching top-left to mid-right
    spine_front = [(4 + i, 8 + (i * 10) // 21) for i in range(22)]
    paint_fallen_palm_frond(c, spine_front, fresh=True)

    # 3. Whole 3/4 brown fibrous coconut resting in upper-right quadrant (x=19..26, y=5..11)
    coco_whole = [
        "..bbbb..",
        ".bWWWWc.",
        "bWWMMMLd",
        "bWMMMMdd",
        ".cddddD.",
    ]
    paint_rows(
        c,
        19,
        5,
        coco_whole,
        {
            "b": ("cedar", 5),
            "W": ("cedar", 6),
            "M": ("wood", 4),
            "L": ("wood", 3),
            "c": ("wood", 2),
            "d": ("darkwood", 2),
            "D": ("darkwood", 1),
        },
    )

    # 4. Two 3/4 Split Coconut Half-Shells showing bright white inner coconut meat & hollow bowl!
    # Larger upturned split coconut half in bottom-right (x=17..26, y=19..26)
    split_a = [
        "..wwwwww..",  # y=19 bright creamy-white coconut meat rim (3/4 top ellipse!)
        ".wWWssWWc.",  # y=20 hollow inner shell bowl 'ss'
        "wWWsiisWWd",  # y=21
        "bWWWWWWWWd",  # y=22 thick white coconut flesh front rim
        "bMMMMMMMMd",  # y=23 fibrous brown outer shell wall
        ".dddddddd.",  # y=24 shaded shell base (wood/darkwood, ZERO ink!)
    ]
    paint_rows(
        c,
        17,
        20,
        split_a,
        {
            "w": ("cream", 5),
            "W": ("white", 6),
            "s": ("cream", 3),
            "i": ("cedar", 3),
            "c": ("cedar", 4),
            "b": ("wood", 5),
            "M": ("wood", 3),
            "d": ("darkwood", 2),
        },
    )
    # Companion tilted split coconut piece in lower-left quadrant (x=6..13, y=20..25)
    split_b = [
        ".bbbbb..",
        "bWWWWWc.",
        "bWsssWd.",
        ".bMMMd..",
        "..ddd...",
    ]
    paint_rows(
        c,
        6,
        20,
        split_b,
        {
            "b": ("wood", 4),
            "c": ("wood", 3),
            "W": ("white", 6),
            "s": ("cream", 4),
            "M": ("wood", 3),
            "d": ("darkwood", 2),
        },
    )

    clean_and_selout(c, is_decal=True)
    return c


# ── 6. pi-w04-water-lagoon-puddle (32x32, decal=True) ────────────────────────


def build_water_lagoon_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 turquoise puddle decal edged with white coral shells (`blue` water hook, >=35% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp coral-sand & mossy rim hugging a natural 2-lobed lagoon puddle across all 4 quadrants
    rim_spans = [
        (8, 17), (6, 20), (5, 24), (4, 26), (4, 27), (3, 27),
        (3, 28), (3, 28), (4, 28), (4, 27), (5, 27), (5, 26),
        (4, 26), (4, 25), (5, 24), (6, 23), (7, 21), (9, 18),
    ]
    for dy, (x0, x1) in enumerate(rim_spans):
        py = 6 + dy
        for px in range(x0, x1 + 1):
            bx, by = px // 3, py // 2
            m = "stone" if (h32(bx, by, 13) % 2 == 0) else "straw"
            t = 4 if (py < 13 and px < 18) else (3 if py < 20 else 2)
            c.P(px, py, m, t)

    # 2. Sparkling Horizontal 3/4 Lagoon Puddle Interior — prominent `blue` + turquoise `teal` water!
    water_spans = [
        (9, 16), (7, 19), (6, 23), (5, 25), (5, 26),
        (5, 26), (5, 26), (6, 26), (6, 25), (7, 25),
        (6, 24), (6, 23), (7, 22), (8, 20),
    ]
    for dy, (x0, x1) in enumerate(water_spans):
        py = 8 + dy
        for px in range(x0, x1 + 1):
            bx, by = px // 3, py // 2
            v = h32(bx, by, 37) % 5
            if dy == 0:
                # Subtle wet inner bank rim shadow
                mat, t = ("blue", 2) if v < 3 else ("teal", 2)
            elif v in (0, 1):
                mat, t = "blue", (4 if dy < 10 else 3)
            elif v == 2:
                mat, t = "blue", 5
            else:
                mat, t = "teal", (4 if v == 3 else 5)
            c.P(px, py, mat, t)

    # Crisp horizontal sky reflection streaks (`glass[6]` & `coolwhite[5]`, 2-5px clusters)
    c.R(9, 11, 6, 2, "blue", 5)
    c.HL(10, 11, 4, "glass", 6)
    c.HL(11, 12, 3, "coolwhite", 5)
    c.R(17, 15, 6, 2, "teal", 5)
    c.HL(18, 15, 4, "glass", 6)
    c.HL(11, 18, 5, "blue", 5)

    # 3. Lush sea-moss tufts & bright white/pink coral shells edging the puddle shoreline!
    cluster_pad(c, 4, 7, 5, 3, "moss", 4)
    c.HL(5, 7, 3, "foliage", 5)
    cluster_pad(c, 22, 19, 5, 3, "foliage", 3)

    # White spiral conch shell on top-right rim (x=21..25, y=6..8)
    c.R(21, 6, 4, 2, "white", 6)
    c.HL(22, 8, 3, "cream", 4)
    c.P(24, 7, "pink", 4)
    # Scallop & pink coral shell pair on front-left rim (x=5..10, y=20..23)
    c.R(5, 20, 4, 2, "white", 6)
    c.HL(5, 22, 4, "cream", 4)
    c.R(9, 21, 3, 2, "pink", 5)
    c.P(10, 22, "pink", 3)

    clean_and_selout(c, is_decal=True)
    return c


# ── 7. pi-w04-flora-basalt-stepstones (32x32, decal=True) ────────────────────


def paint_flat_basalt_slab(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    *,
    mat: str = "kuro",
    seed: int = 1,
) -> None:
    """Sculpt a flat walkable 3/4 volcanic basalt stepping stone (broad top slab + 2px low rim, NO ink shadow)."""
    # Mossy jungle fringe hugging the stepping stone perimeter
    cluster_pad(c, x - 1, y, w + 2, top_h + 3, "foliage", 2)
    c.HL(x, y, max(2, w // 2), "moss", 4)

    # Broad horizontal sunlit 3/4 stone top slab with 2-3px volcanic mineral grain clusters
    alt = "ibushi" if mat == "kuro" else "stone"
    for dy in range(top_h):
        in_x = 1 if (dy in (0, top_h - 1) and w >= 6) else 0
        rw = max(3, w - in_x * 2)
        for dx in range(rw):
            px, py = x + in_x + dx, y + dy
            bx, by = (px + seed) // 3, py // 2
            m_use = alt if (h32(bx, by, seed + 5) % 3 == 0) else mat
            base_t = 5 if (dx < rw * 0.45 and dy < top_h - 1) else (4 if dx < rw * 0.78 else 3)
            _, ct = tex_cluster(px, py, m_use, base_t, s=seed, scale=2, amt=0.45)
            c.P(px, py, m_use, ct)
    # 1px sunlit front bevel + 2px low walkable stone edge thickness
    for dx in range(max(2, w - 2)):
        m_bev = alt if (dx // 3) % 2 == 1 else ("stone" if mat == "pavement" else mat)
        c.P(x + 1 + dx, y + top_h - 1, m_bev, 5 if dx < (w - 2) * 0.65 else 4)
        c.P(x + 1 + dx, y + top_h, mat, 2 if (dx // 4) % 2 == 0 else 1)
    c.HL(x + 2, y + top_h + 1, max(2, w - 4), "asphalt", 1)


def build_flora_basalt_stepstones(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 flat dark basalt stepping stones rimmed with lush moss (>=35% transparent, 0 foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    # 4 staggered flat walkable basalt flagstones + 2 smaller companion stones winding across all 4 quadrants
    paint_flat_basalt_slab(c, 4, 4, 11, 5, mat="kuro", seed=11)
    paint_flat_basalt_slab(c, 18, 6, 10, 4, mat="pavement", seed=23)
    paint_flat_basalt_slab(c, 14, 14, 12, 5, mat="kuro", seed=37)
    paint_flat_basalt_slab(c, 4, 19, 11, 5, mat="pavement", seed=51)

    # Lush emerald moss & mini-fern tufts bridging the stepping-stone joints
    for mx, my, mw, mh, m_hi in (
        (13, 7, 5, 3, "moss"),
        (7, 11, 6, 3, "green"),
        (22, 12, 5, 3, "moss"),
        (13, 21, 6, 4, "foliage"),
        (20, 22, 6, 3, "moss"),
    ):
        cluster_pad(c, mx, my, mw, mh, m_hi, 4)
        c.HL(mx + 1, my, max(2, mw - 2), m_hi, 5)
        c.HL(mx + 1, my + mh - 1, max(2, mw - 2), "foliage", 2)

    # Tiny fallen tropical coral-pink & amber petals on moss joints (chunky 2x2)
    c.R(14, 8, 2, 2, "pink", 5)
    c.R(15, 22, 2, 2, "orange", 5)

    clean_and_selout(c, is_decal=True)
    return c


# ── 8. pi-w04-flora-jungle-clover-mat (32x32, decal=True) ────────────────────


def paint_mini_fern_rosette(c: MaterialCanvas, cx: int, cy: int, *, bright: bool = True) -> None:
    """Stamp a crisp 7x5 3/4 radiating jungle mini-fern & clover rosette."""
    hi = 5 if bright else 4
    c.HL(cx - 3, cy - 1, 3, "green", hi)
    c.HL(cx + 1, cy - 1, 3, "moss", hi)
    c.HL(cx - 2, cy - 2, 2, "foliage", 6 if bright else 5)
    c.HL(cx + 1, cy - 2, 2, "green", hi)
    c.HL(cx - 3, cy, 7, "foliage", 4)
    c.HL(cx - 2, cy + 1, 5, "foliage", 3)
    c.HL(cx - 1, cy + 2, 3, "foliage", 1)
    c.P(cx, cy - 1, "lawn", 5)


def build_flora_jungle_clover_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 vibrant emerald moss and mini-fern carpet decal (>=35% transparent, 0 foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Five organic overlapping emerald moss groundcover cushions across all 4 quadrants
    pads = [
        (4, 5, [(2, 8), (1, 10), (0, 11), (0, 11), (1, 10), (2, 8)], "foliage", 3),
        (17, 4, [(2, 8), (1, 9), (0, 10), (0, 10), (1, 9), (2, 7)], "lawn", 2),
        (10, 11, [(2, 10), (0, 11), (0, 12), (0, 12), (1, 11), (2, 9)], "foliage", 2),
        (3, 18, [(2, 9), (1, 11), (0, 11), (0, 11), (1, 10), (3, 8)], "green", 2),
        (16, 18, [(2, 9), (0, 11), (0, 12), (1, 11), (2, 10), (3, 8)], "foliage", 2),
    ]
    for lx, ly, spans, m, t in pads:
        paint_spans(c, lx, ly, spans, m, t)
        s0, s1 = spans[0]
        c.HL(lx + s0, ly, s1 - s0 + 1, "moss", 4)
        b0, b1 = spans[-1]
        c.HL(lx + b0, ly + len(spans) - 1, b1 - b0 + 1, "foliage", 1)

    # 2. Radiating 3/4 mini-fern rosettes & emerald trefoil clover tufts
    for rx, ry, br in ((9, 8, True), (22, 7, True), (16, 14, True), (8, 21, True), (22, 21, False)):
        paint_mini_fern_rosette(c, rx, ry, bright=br)

    # Velvety jade/teal moss highlights & tiny cream-yellow jungle dew buds (2x2 clusters)
    cluster_pad(c, 12, 12, 4, 3, "teal", 4)
    cluster_pad(c, 6, 19, 4, 3, "moss", 5)
    c.R(11, 7, 2, 2, "cream", 6)
    c.P(12, 7, "yellow", 5)
    c.R(19, 19, 2, 2, "yellow", 5)
    c.P(19, 19, "cream", 6)

    clean_and_selout(c, is_decal=True)
    return c


TARGETS = (
    ("pi-w04-fungi-biolum-coral", build_fungi_biolum_coral),
    ("pi-w04-fauna-firefly-taro", build_fauna_firefly_taro),
    ("pi-w04-craft-wild-honey-hollow", build_craft_wild_honey_hollow),
    ("pi-w04-flora-hibiscus-petal-mat", build_flora_hibiscus_petal_mat),
    ("pi-w04-flora-palm-coconut-mat", build_flora_palm_coconut_mat),
    ("pi-w04-water-lagoon-puddle", build_water_lagoon_puddle),
    ("pi-w04-flora-basalt-stepstones", build_flora_basalt_stepstones),
    ("pi-w04-flora-jungle-clover-mat", build_flora_jungle_clover_mat),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in TARGETS:
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
