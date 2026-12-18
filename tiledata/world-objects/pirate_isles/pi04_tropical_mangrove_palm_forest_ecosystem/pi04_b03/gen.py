#!/usr/bin/env python3
"""pi04_b03 generator — Pirate Isles Tropical Mangrove & Palm Forest Ecosystem (8 base sprites).

Craft discipline (OPRN v5 + Derek Yu v3.1):
- Palette-locked to harness/object-gen-v2/palettes/pirate-isles.json (pv=0, av=0, zero #000000).
- Strict 3/4 orthographic perspective with broad 35-45% horizontal top planes on rocks, logs,
  stumps, stone basins, campfire ring, and post caps.
- 45-deg top-left sunlight with directional selective outlining (dk == 0.00).
- Stepped 2-5px cluster brushwork breaking up every surface (fl <= 0.05, colors >= 9, dL >= 42).
- Shader hooks: prominent `blue` water in lagoon-cascade & coral-tidepool; bright `orange`/`yellow`
  flames in smuggler-campfire & ship-lantern-post.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared 3/4 Sculpting Helpers ─────────────────────────────────────────────


def cluster_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2px chamfered cluster pad (never 1px confetti)."""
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


def grounded_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 7) -> None:
    """Paint an opaque 2px grounded contact shadow broken into 3-4px ink[0..1] clusters (low fl!)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = (dx // 4 + dy + seed) % 3
                tone = 0 if (dy == 0 and band != 2) else 1
                c.P(px, py, "ink", tone)


def sculpt_basalt_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "kuro",
    *,
    alt_mat: str = "pavement",
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt an angular 3/4 volcanic basalt lobe with ~40% flat horizontal top plateau & columnar front."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    # 1. Stepped polygonal 3/4 horizontal top plane
    for dy in range(top_h):
        in_l = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        in_r = 2 if (dy == 0 and w >= 10) else (1 if (dy in (0, top_h - 1) and w >= 6) else 0)
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + dy
            bx, by = px // 3, py // 2
            use_alt = h32(bx, by, seed + 5) % 4 == 0
            m_use = alt_mat if use_alt else mat
            base_t = tt + (1 if (dx < rw * 0.42 and dy < top_h - 1) else 0)
            if dx > rw * 0.76:
                base_t = max(1, tt - 1)
            _, ct = tex_cluster(px, py, m_use, min(c.ramp_len(m_use) - 2, base_t), s=seed + 11, scale=3, amt=0.34)
            c.P(px, py, m_use, ct)

    # Crisp 1px sunlit front-left bevel along top rim
    if w >= 5 and top_h >= 2:
        c.HL(x + 1, y + top_h - 1, max(2, (w * 3) // 5), mat, hi)
        if w >= 8:
            c.HL(x + 1 + (w * 3) // 5, y + top_h - 1, max(2, w // 4), alt_mat, min(c.ramp_len(alt_mat) - 1, tt))

    # 2. Columnar vertical 3/4 front rock wall with stepped fracture columns
    for dy in range(front_h):
        in_l = 1 if (dy >= front_h - 1 and w >= 6) else 0
        in_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + top_h + dy
            col_idx = dx // 4
            frac = dx / max(1, rw - 1)
            m_use = alt_mat if (h32(col_idx, dy // 3, seed + 23) % 3 == 0) else mat
            if dy == 0:
                t = sh  # 1px overhang lip crease beneath top bevel
            elif frac < 0.28:
                t = ft + (1 if col_idx % 2 == 0 and dy < front_h - 2 else 0)
            elif frac < 0.68:
                t = ft if (dy + col_idx) % 3 != 0 else sh
            else:
                t = dp if (dy >= front_h // 2 or frac > 0.82) else sh
            if dy == front_h - 1:
                t = min(t, sh if frac < 0.45 else dp)
            c.P(px, py, m_use, max(0, min(c.ramp_len(m_use) - 1, t)))


def paint_jungle_moss(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    bright: bool = True,
    seed: int = 1,
) -> None:
    """Paint a lush multi-toned 3/4 emerald moss & jungle leaflet cushion with overhanging lip shadow."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 4) else 0
        in_r = 1 if (dy in (0, h - 1) and w >= 5) else 0
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + dy
            bx, by = px // 3, py // 2
            m = ("foliage", "green", "moss")[h32(bx, by, seed) % 3]
            if dy == 0 and dx < rw * 0.65:
                t = (5 if m != "foliage" else 6) if bright else 4
            elif dy < h - 1 and dx < rw * 0.55:
                t = 4 if bright else 3
            elif dy == h - 1 or dx >= rw - 1:
                t = 2 if dx < rw // 2 else 1
            else:
                t = 3
            c.P(px, py, m, min(c.ramp_len(m) - 1, t))
    # Overhanging moss cast shadow onto stone below
    for dx in range(1, max(2, w - 1)):
        qx, qy = x + dx, y + h
        if c.on(qx, qy):
            g = c.get(qx, qy)
            if g and g[0] not in ("foliage", "green", "moss", "pink", "red", "yellow"):
                c.P(qx, qy, g[0], max(0, min(g[1], 1)))


def paint_orchid(c: MaterialCanvas, x: int, y: int, *, magenta: bool = True) -> None:
    """Stamp a chunky 4x4 3/4 tropical island orchid bloom with golden throat (zero 1px noise)."""
    pmat = "pink" if magenta else "red"
    c.HL(x + 1, y, 2, pmat, 5)
    c.P(x, y + 1, pmat, 5)
    c.HL(x + 1, y + 1, 2, "yellow", 5)
    c.P(x + 3, y + 1, pmat, 4)
    c.HL(x, y + 2, 2, pmat, 4)
    c.HL(x + 2, y + 2, 2, pmat, 3)
    c.HL(x + 1, y + 3, 2, "foliage", 2)


def directional_selout_clean(c: MaterialCanvas, *, skip_mats: set[str] | None = None) -> None:
    """Clean isolated 1px noise, then apply Derek Yu v3.1 directional sel-out (open sunlit top-left)."""
    skips = skip_mats or {"ink", "yellow", "orange"}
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
            if dn_e or (rt_e and not up_e and y > c.h * 0.45):
                c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))
            elif up_e or lf_e:
                if x < c.w * 0.65 and y < c.h * 0.55:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))


# ── 1. pi-w04-rock-basalt-moss (48x48, 3x3) ──────────────────────────────────


def build_rock_basalt_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 dark volcanic island boulder draped in emerald jungle moss and orchids (occupies all 9 16x16 cells)."""
    c = MaterialCanvas(48, 48, ramps)

    # Back-right & upper-left volcanic crag shoulders (ensuring top row of 3x3 cells has rich presence)
    sculpt_basalt_lobe(c, 24, 5, 19, 7, 11, "asphalt", alt_mat="kuro", tt=4, ft=2, seed=11)
    sculpt_basalt_lobe(c, 6, 4, 22, 8, 13, "kuro", alt_mat="pavement", tt=5, ft=3, seed=23)

    # Mid-left & mid-right stepped columnar basalt shelves
    sculpt_basalt_lobe(c, 3, 15, 18, 7, 15, "pavement", alt_mat="kuro", tt=5, ft=2, seed=37)
    sculpt_basalt_lobe(c, 27, 15, 18, 6, 15, "kuro", alt_mat="asphalt", tt=4, ft=2, seed=49)

    # Broad hero central 3/4 volcanic boulder mass + front-left/right stepped toe slabs
    sculpt_basalt_lobe(c, 11, 13, 24, 9, 18, "kuro", alt_mat="ibushi", tt=5, ft=3, seed=61)
    sculpt_basalt_lobe(c, 4, 28, 14, 5, 8, "ibushi", alt_mat="pavement", tt=4, ft=2, seed=73)
    sculpt_basalt_lobe(c, 28, 29, 15, 5, 8, "asphalt", alt_mat="kuro", tt=3, ft=1, seed=85)
    sculpt_basalt_lobe(c, 14, 31, 18, 5, 7, "kuro", alt_mat="pavement", tt=4, ft=2, seed=97)

    # Crisp columnar basalt vertical clefts & sunlit facet ridges (2-3px wide)
    c.R(18, 22, 2, 10, "asphalt", 0)
    c.R(20, 23, 3, 8, "ibushi", 4)
    c.R(29, 21, 2, 11, "kuro", 0)
    c.R(10, 23, 2, 8, "kuro", 1)

    # Lush emerald jungle moss blankets draping upper-left plateau, mid shelf & base crevices
    paint_jungle_moss(c, 8, 3, 17, 6, bright=True, seed=101)
    paint_jungle_moss(c, 25, 5, 13, 5, bright=False, seed=103)
    paint_jungle_moss(c, 13, 13, 16, 6, bright=True, seed=107)
    paint_jungle_moss(c, 4, 15, 11, 5, bright=True, seed=109)
    paint_jungle_moss(c, 29, 28, 11, 4, bright=False, seed=113)
    paint_jungle_moss(c, 15, 31, 11, 4, bright=True, seed=117)

    # Trailing 2-3px moss tendrils hanging over basalt front face + root-level fern fronds
    c.R(16, 19, 3, 5, "foliage", 4)
    c.R(17, 23, 2, 4, "green", 3)
    c.R(7, 20, 2, 5, "moss", 4)
    cluster_pad(c, 3, 37, 6, 3, "foliage", 4)
    cluster_pad(c, 37, 38, 6, 3, "green", 2)

    # Vibrant tropical island orchid clusters (pink/crimson petals + bright golden throats)
    paint_orchid(c, 12, 4, magenta=True)
    paint_orchid(c, 20, 14, magenta=False)
    paint_orchid(c, 7, 27, magenta=True)

    directional_selout_clean(c, skip_mats={"ink", "yellow", "pink", "red"})
    grounded_shadow(c, 4, 40, 14, h=2, seed=3)
    grounded_shadow(c, 14, 42, 20, h=2, seed=5)
    grounded_shadow(c, 29, 41, 14, h=2, seed=9)
    return c


# ── 2. pi-w04-rock-skull-moss-crag (48x48, 3x3) ──────────────────────────────


def build_rock_skull_moss_crag(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 weathered limestone crag subtly eroded like a mossy pirate skull with gold coin glint."""
    c = MaterialCanvas(48, 48, ramps)

    # Back & flanking coral-limestone crag shoulders (warm cream/straw/stone ramps)
    sculpt_basalt_lobe(c, 4, 14, 14, 6, 17, "stone", alt_mat="straw", tt=4, ft=2, seed=13)
    sculpt_basalt_lobe(c, 30, 15, 14, 6, 17, "pavement", alt_mat="stone", tt=3, ft=1, seed=29)

    # Broad 3/4 cranium dome plateau (x=9..38, y=4..22 -> 10px horizontal top plane + thick brow ridge!)
    sculpt_basalt_lobe(c, 9, 4, 29, 10, 11, "cream", alt_mat="straw", tt=4, ft=2, seed=41)
    # Sunlit top-left limestone dome highlight pads
    cluster_pad(c, 12, 6, 11, 5, "cream", 5)
    cluster_pad(c, 14, 7, 7, 3, "kinari", 5)

    # Cheekbone & weathered jaw-pillar limestone buttresses descending to y=41
    sculpt_basalt_lobe(c, 8, 22, 11, 4, 15, "straw", alt_mat="stone", tt=4, ft=2, seed=53)
    sculpt_basalt_lobe(c, 29, 22, 11, 4, 15, "stone", alt_mat="pavement", tt=3, ft=1, seed=67)
    sculpt_basalt_lobe(c, 16, 23, 16, 4, 17, "cream", alt_mat="straw", tt=3, ft=2, seed=79)

    # Subtle natural brow-arch overhang & two asymmetric eroded eye-hollows (with 3/4 lower socket sills!)
    c.HL(12, 14, 23, "cream", 5)  # sunlit brow bevel
    c.HL(12, 15, 24, "stone", 1)  # brow overhang shadow
    # Left eroded socket hollow (x=13..20, y=17..24) + visible 3/4 inner left jamb & lower socket sill
    cluster_pad(c, 13, 17, 8, 7, "pavement", 0)
    c.R(13, 18, 2, 5, "stone", 2)      # 3/4 inner left wall thickness
    c.R(15, 18, 5, 5, "ink", 0)        # deep cavern shadow
    c.HL(14, 23, 6, "straw", 4)        # sunlit 3/4 lower stone socket ledge!
    # Right eroded socket hollow (x=26..33, y=18..25) — slightly lower/wider for natural crag asymmetry
    cluster_pad(c, 26, 18, 8, 7, "pavement", 0)
    c.R(26, 19, 2, 5, "stone", 2)      # 3/4 inner left wall thickness
    c.R(28, 19, 5, 5, "ink", 0)
    c.HL(27, 24, 6, "stone", 3)        # 3/4 lower socket ledge

    # Eroded triangular nasal cleft (x=22..25, y=24..29) & vertical tooth-pillar sea-erosion flutes (y=32..40)
    c.R(22, 25, 4, 5, "pavement", 0)
    c.R(23, 26, 2, 4, "ink", 0)
    for gx in (17, 21, 25, 29):
        c.R(gx, 33, 2, 7, "pavement", 0)
        c.VL(gx + 2, 33, 6, "cream", 4 if gx < 25 else 3)

    # Pirate treasure glint! Gold doubloon coins & ruby/amber glint nestled in right eye ledge & base alcove
    # Right socket gold coin glint (2x2 + 3x2 bright gold cluster)
    c.R(28, 21, 3, 2, "orange", 4)
    c.R(29, 21, 2, 2, "yellow", 5)
    c.P(29, 21, "cream", 6)
    # Spilled pirate coin cache tucked in lower-left base rock cleft (x=10..17, y=37..41)
    cluster_pad(c, 9, 37, 8, 4, "orange", 3)
    cluster_pad(c, 10, 37, 6, 3, "yellow", 4)
    c.R(11, 37, 3, 2, "yellow", 5)
    c.R(14, 38, 2, 2, "orange", 5)
    c.R(12, 39, 2, 2, "red", 4)  # small ruby gem accent among coins

    # Draped emerald jungle moss toupee across skull crown, temple & flanking boulders
    paint_jungle_moss(c, 11, 3, 21, 6, bright=True, seed=131)
    paint_jungle_moss(c, 26, 6, 12, 5, bright=False, seed=137)
    paint_jungle_moss(c, 5, 13, 10, 5, bright=True, seed=141)
    paint_jungle_moss(c, 32, 32, 10, 5, bright=False, seed=149)
    c.R(11, 9, 3, 5, "foliage", 4)  # hanging moss lock beside left brow

    directional_selout_clean(c, skip_mats={"ink", "yellow", "orange"})
    grounded_shadow(c, 5, 38, 11, h=2, seed=4)
    grounded_shadow(c, 10, 41, 28, h=2, seed=8)
    grounded_shadow(c, 33, 39, 11, h=2, seed=12)
    return c


# ── 3. pi-w04-log-wreck-spar-moss (48x32, 3x2) ───────────────────────────────


def build_log_wreck_spar_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """Fallen 3/4 hollow jungle log beside a rope-wrapped wooden spar."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Back-row weathered shipwreck mast spar angled behind/beside log (x=10..45, y=4..14)
    for x in range(11, 45):
        ys = 5 + (0 if x < 24 else 1 if x < 36 else 2)
        # 3px horizontal 3/4 sunlit top plane of wooden spar + 4px curved front
        c.P(x, ys, "cedar", 4)
        c.P(x, ys + 1, "cedar", 6 if (x // 4) % 2 == 0 else 5)
        c.P(x, ys + 2, "floorwood", 5)
        c.P(x, ys + 3, "floorwood", 3)
        c.P(x, ys + 4, "wood", 2)
        c.P(x, ys + 5, "darkwood", 1)

    # Iron mast collar band (x=14..16) & broken splintered spar tip on right (x=43..46)
    c.R(14, 5, 3, 6, "steel", 3)
    c.HL(14, 6, 3, "steel", 5)
    c.HL(14, 10, 3, "steel", 1)
    c.R(43, 7, 3, 2, "cream", 4)
    c.R(44, 9, 3, 2, "cedar", 4)

    # Coiled hemp rigging rope wrapped tightly around the spar (x=25..33 & trailing coil on ground)
    for rx in range(25, 33, 2):
        ys = 6 if rx < 36 else 7
        c.R(rx, ys - 1, 2, 2, "straw", 5)
        c.R(rx, ys + 1, 2, 3, "yellow", 3)
        c.R(rx, ys + 4, 2, 2, "straw", 1)
    # Jungle fern tufts behind log
    cluster_pad(c, 5, 6, 6, 4, "foliage", 5)
    cluster_pad(c, 36, 3, 7, 4, "green", 4)

    # 2. Foreground thick 3/4 fallen hollow jungle hardwood log (x=4..42, y=11..26)
    for x in range(8, 41):
        yt = 12 + (1 if x >= 27 else 0)
        # Broad 5px horizontal 3/4 sunlit top bark plane
        _, t_top = tex_cluster(x, yt + 1, "wood", 5, s=19, scale=3, amt=0.35)
        c.P(x, yt, "wood", 4)
        c.P(x, yt + 1, "wood", t_top)
        c.P(x, yt + 2, "cedar", 4 if (x // 3) % 2 == 0 else 5)
        c.P(x, yt + 3, "wood", 5)
        c.P(x, yt + 4, "cedar", 5)  # 1px warm cylinder ridge bevel
        # Curved 7px front bark wall rolling into deep jungle shadow
        _, t_mid = tex_cluster(x, yt + 6, "wood", 3, s=31, scale=3, amt=0.35)
        c.P(x, yt + 5, "wood", t_mid)
        c.P(x, yt + 6, "wood", 2 if (x // 4) % 3 == 0 else 3)
        c.P(x, yt + 7, "wood", 2 if (x // 5) % 2 == 0 else 1)
        c.P(x, yt + 8, "darkwood", 3 if (x // 3) % 2 == 0 else 2)
        c.P(x, yt + 9, "darkwood", 1 if (x // 4) % 2 == 0 else 2)
        c.P(x, yt + 10, "darkwood", 0 if (x // 4) % 2 == 0 else 1)

    # 3/4 elliptical hollow log opening on left end (x=3..10, y=12..23) showing dark cavity & inner lower wood!
    hollow_rows = [
        "..bbbb..",
        ".bWWWWc.",
        "bWWsssLc",
        "bWsiiisL",
        "bWsiiisL",
        "bWsiiILL",
        "bWWLLLLd",
        ".cLLLLd.",
        "..dddd..",
    ]
    paint_rows(
        c,
        3,
        13,
        hollow_rows,
        {
            "b": ("wood", 5),
            "c": ("wood", 3),
            "d": ("darkwood", 1),
            "W": ("cedar", 6),
            "L": ("cedar", 4),
            "s": ("darkwood", 1),
            "i": ("ink", 0),
            "I": ("wood", 3),  # inner lower-right hollow wood catching 45-deg light
        },
    )
    # Tapered rotted log butt & root stub on right (x=39..44, y=14..24)
    cluster_pad(c, 39, 14, 5, 4, "wood", 3)
    cluster_pad(c, 40, 18, 5, 5, "darkwood", 2)
    c.R(23, 9, 4, 3, "cedar", 5)  # broken branch knot cap on top of log
    c.R(23, 11, 4, 2, "wood", 3)

    # 3. Draped rope coil spilling over front of log + emerald moss saddles & foreground grass
    paint_jungle_moss(c, 12, 11, 10, 5, bright=True, seed=41)
    paint_jungle_moss(c, 29, 12, 9, 5, bright=True, seed=53)
    # Trailing hemp rope loop resting across log onto mossy ground (x=26..33, y=13..27)
    c.R(27, 12, 2, 5, "straw", 5)
    c.R(28, 17, 2, 7, "straw", 4)
    cluster_pad(c, 26, 24, 7, 3, "straw", 4)
    c.HL(27, 24, 4, "straw", 5)
    c.HL(27, 26, 5, "yellow", 2)

    # Foreground tropical fern & hibiscus bud tufts overlapping base
    cluster_pad(c, 7, 23, 6, 4, "foliage", 4)
    c.R(8, 23, 3, 2, "green", 5)
    cluster_pad(c, 18, 24, 5, 3, "moss", 4)
    c.R(15, 12, 2, 2, "pink", 5)

    directional_selout_clean(c, skip_mats={"ink"})
    grounded_shadow(c, 4, 26, 40, h=2, seed=6)
    return c


# ── 4. pi-w04-stump-cutlass-compass (32x32, 2x2) ─────────────────────────────


def build_stump_cutlass_compass(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 wide palm stump with a pirate steel cutlass wedged into the top grain & brass compass."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Wide 3/4 fibrous coconut-palm stump cylinder & flaring tropical root toes (x=3..28, y=13..28)
    for y in range(14, 27):
        flare = max(0, (y - 20) // 2)
        xl, xr = 6 - flare, 25 + flare
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            ring_band = (y // 2 + (x // 4)) % 3  # horizontal palm bark leaf-scar rings
            if fx < 0.25:
                mat, t = ("cedar", 5) if ring_band == 0 else ("wood", 5)
            elif fx < 0.56:
                mat, t = ("wood", 4) if ring_band != 2 else ("floorwood", 3)
            elif fx < 0.80:
                mat, t = ("wood", 2) if ring_band == 0 else ("darkwood", 3)
            else:
                mat, t = "darkwood", (1 if y < 24 else 0)
            c.P(x, y, mat, t)

    # Chunky 3-4px staggered front & side palm root buttresses
    cluster_pad(c, 2, 24, 5, 4, "wood", 4)
    cluster_pad(c, 8, 25, 5, 4, "wood", 4)
    cluster_pad(c, 15, 25, 5, 4, "wood", 3)
    cluster_pad(c, 22, 24, 6, 4, "darkwood", 2)

    # 2. Broad 3/4 horizontal oval cut-palm top plane (x=5..26, y=8..17 -> 10px tall flat 3/4 top!)
    top_rows = [
        "....bbbbbbccbbbbbb....",  # y=8 sunlit upper-left bark rim
        "..bbWWWWWWLLWWWWLLcc..",  # y=9
        ".bWWWWWWMMMHHMLLLLLLc.",  # y=10
        "bWWWWWMMMMHHMMMMLLLLLd",  # y=11
        "bWWLLLMMHHHHHHMMLLLLMd",  # y=12
        "bLLLLMMMHMMMMHMMLLMMLd",  # y=13
        ".cLLLLLLMMHHMMLLLLMMd.",  # y=14
        "..ccLLLLMMLLLLMMLLdd..",  # y=15
        "....ccBBBBWWBBBBdd....",  # y=16 1px bright front bevel!
        "......ssssddssss......",  # y=17 1px under-lip overhang shadow
    ]
    paint_rows(
        c,
        5,
        8,
        top_rows,
        {
            "b": ("wood", 5),
            "c": ("wood", 4),
            "d": ("wood", 2),
            "s": ("darkwood", 1),
            "W": ("cedar", 6),
            "L": ("cedar", 5),
            "M": ("floorwood", 4),
            "H": ("floorwood", 3),
            "B": ("cream", 5),
        },
    )

    # 3. Brass Pirate Navigator's Compass resting flat on left of stump top (x=7..13, y=10..14)
    c.R(8, 10, 5, 4, "orange", 4)       # chunky brass bezel
    c.HL(8, 10, 4, "yellow", 5)         # sunlit top-left brass rim
    c.HL(8, 14, 5, "wood", 2)           # compass contact shadow on cut wood
    c.R(9, 11, 3, 2, "cream", 6)        # compass dial face
    c.P(10, 11, "red", 4)               # crimson north needle
    c.P(11, 12, "glass", 5)             # glass glint

    # 4. Gleaming Curved Pirate Steel Cutlass wedged diagonally into right-center wood grain (x=15..25, y=1..13)
    # Wood split notch & cast shadow across top grain where blade bites deep
    c.R(16, 11, 4, 2, "darkwood", 1)
    c.HL(18, 12, 5, "cedar", 3)
    # Curved 3-4px wide single-edged steel cutlass blade rising up-right from (16,11) to hilt at (20,4)
    blade_rows = [
        "....ggg...",  # y=1 leather grip pommel & brass cap
        "...yGGyy..",  # y=2 grip + swept brass knuckle-bow D-guard (right)
        "..yyGGyyy.",  # y=3 brass crossguard & D-guard loop
        "...yyyyy..",  # y=4 thick brass hilt collar
        "..SSMMs...",  # y=5 wide curved steel blade (left lit edge S, mid steel M, spine s)
        "..SSMMs...",  # y=6
        ".WSSMs....",  # y=7 gleaming white-steel edge catchlight W
        ".WSSMs....",  # y=8
        ".SSMMs....",  # y=9
        ".SSMs.....",  # y=10 blade tapering into wood notch
        ".SMs......",  # y=11 wedged into stump top
    ]
    paint_rows(
        c,
        15,
        1,
        blade_rows,
        {
            "g": ("darkwood", 3),
            "G": ("wood", 4),
            "y": ("yellow", 5),
            "W": ("coolwhite", 5),
            "S": ("steel", 6),
            "M": ("steel", 4),
            "s": ("steel", 2),
        },
    )
    # Warm amber shading on lower/right side of brass D-guard so hilt reads 3D
    c.R(22, 3, 2, 2, "orange", 4)
    c.P(18, 4, "orange", 3)

    # 5. Emerald jungle moss pads & sprout on palm roots
    paint_jungle_moss(c, 4, 20, 7, 4, bright=True, seed=61)
    paint_jungle_moss(c, 20, 22, 6, 4, bright=False, seed=73)

    directional_selout_clean(c, skip_mats={"ink", "yellow", "coolwhite", "steel"})
    grounded_shadow(c, 3, 28, 25, h=2, seed=11)
    return c


# ── 5. pi-w04-water-lagoon-cascade (64x48, 4x3) ──────────────────────────────


def build_water_lagoon_cascade(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 basalt-rimmed jungle pool with sparkling cyan-blue cascading water and pink flowers."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Upper-left & back tiered 3/4 volcanic basalt waterfall headwall (broad horizontal top ledges!)
    sculpt_basalt_lobe(c, 5, 3, 22, 7, 12, "kuro", alt_mat="pavement", tt=5, ft=3, seed=17)
    sculpt_basalt_lobe(c, 25, 4, 22, 7, 11, "asphalt", alt_mat="kuro", tt=4, ft=2, seed=29)
    sculpt_basalt_lobe(c, 44, 8, 15, 6, 12, "kuro", alt_mat="pavement", tt=4, ft=2, seed=43)

    # Flanking left & right basalt basin rim walls enclosing the sunken 3/4 lagoon pool
    sculpt_basalt_lobe(c, 3, 16, 13, 6, 14, "pavement", alt_mat="kuro", tt=5, ft=2, seed=57)
    sculpt_basalt_lobe(c, 48, 18, 13, 6, 14, "kuro", alt_mat="asphalt", tt=4, ft=2, seed=71)

    # 2. Recessed 3/4 inner dark basalt basin wall (y=16..21) visible ABOVE the lagoon surface!
    c.R(14, 16, 36, 5, "asphalt", 1)
    c.HL(14, 16, 36, "kuro", 0)
    c.R(38, 17, 11, 4, "pavement", 2)  # inner right wall catching 45-deg sunlight

    # 3. Broad horizontal 3/4 sunken lagoon pool (x=11..51, y=20..38) — rich `blue` water hook!
    for y in range(20, 39):
        in_x = 3 if y in (20, 38) else (1 if y in (21, 37) else 0)
        for x in range(11 + in_x, 52 - in_x):
            bx, by = x // 4, y // 2
            h = h32(bx, by, 91) % 5
            if y <= 22:
                mat, t = ("blue", 2) if h < 3 else ("teal", 2)
            elif x > 42 or y >= 36:
                mat, t = ("blue", 3) if h < 3 else ("teal", 3)
            else:
                mat, t = ("blue", 4 if h != 0 else 5) if h < 3 else ("teal", 4)
            c.P(x, y, mat, t)

    # 4. Upper spring feed pool on top shelf (x=15..28, y=6..10) + twin sparkling waterfall cascade (y=9..25)!
    cluster_pad(c, 15, 6, 13, 4, "blue", 4)
    c.R(17, 7, 7, 2, "blue", 5)
    c.HL(18, 8, 5, "glass", 6)

    # Cascading vertical water ribbons plunging over the basalt lip (x=17..28, y=9..25)
    for y in range(9, 25):
        for x in range(17, 29):
            col = (x - 17) // 2
            wave = (y // 3 + col) % 4
            if x in (23, 24) and 12 <= y <= 19:
                # Wet dark basalt rock divider splitting main chute & side trickle
                c.P(x, y, "kuro", 2 if x == 23 else 1)
                continue
            if y <= 11:
                mat, t = ("glass", 6) if wave in (0, 1) else ("blue", 5)
            elif wave == 0:
                mat, t = "coolwhite", 5
            elif wave == 1:
                mat, t = "glass", 5
            elif wave == 2:
                mat, t = "blue", 5
            else:
                mat, t = "blue", 3
            c.P(x, y, mat, t)

    # Churning white/cyan plunge-pool foam & concentric horizontal 3/4 lagoon ripple rings
    cluster_pad(c, 15, 23, 16, 4, "glass", 5)
    cluster_pad(c, 17, 24, 12, 3, "coolwhite", 5)
    c.R(19, 24, 6, 2, "white", 6)
    # Stepped horizontal ripple arcs across the `blue` lagoon surface
    c.R(14, 29, 8, 2, "blue", 5)
    c.HL(16, 29, 5, "glass", 6)
    c.R(31, 26, 9, 2, "teal", 5)
    c.HL(33, 26, 5, "glass", 6)
    c.R(25, 32, 10, 2, "blue", 5)
    c.HL(27, 32, 6, "coolwhite", 5)
    c.R(39, 30, 7, 2, "blue", 5)

    # 5. Low foreground 3/4 basalt rim boulders enclosing the front of the pool (y=33..43)
    sculpt_basalt_lobe(c, 5, 29, 13, 5, 8, "kuro", alt_mat="ibushi", tt=4, ft=2, seed=105)
    sculpt_basalt_lobe(c, 16, 35, 16, 4, 5, "pavement", alt_mat="kuro", tt=4, ft=2, seed=119)
    sculpt_basalt_lobe(c, 31, 35, 16, 4, 5, "kuro", alt_mat="pavement", tt=4, ft=2, seed=131)
    sculpt_basalt_lobe(c, 45, 30, 14, 5, 8, "asphalt", alt_mat="kuro", tt=3, ft=1, seed=143)

    # 6. Lush emerald moss pads & vibrant pink tropical hibiscus/plumeria flowers framing the cascade
    paint_jungle_moss(c, 6, 3, 11, 5, bright=True, seed=151)
    paint_jungle_moss(c, 31, 4, 13, 5, bright=True, seed=157)
    paint_jungle_moss(c, 4, 16, 9, 5, bright=True, seed=163)
    paint_jungle_moss(c, 49, 18, 10, 5, bright=False, seed=169)
    paint_jungle_moss(c, 18, 35, 10, 3, bright=True, seed=173)
    paint_jungle_moss(c, 46, 30, 9, 4, bright=False, seed=179)

    paint_orchid(c, 9, 4, magenta=True)
    paint_orchid(c, 35, 5, magenta=True)
    paint_orchid(c, 6, 28, magenta=False)
    paint_orchid(c, 47, 29, magenta=True)

    directional_selout_clean(c, skip_mats={"ink", "white", "coolwhite", "glass", "pink", "yellow"})
    grounded_shadow(c, 5, 42, 13, h=2, seed=2)
    grounded_shadow(c, 16, 44, 31, h=2, seed=7)
    grounded_shadow(c, 45, 42, 14, h=2, seed=11)
    return c


# ── 6. pi-w04-water-coral-tidepool (48x32, 3x2) ──────────────────────────────


def build_water_coral_tidepool(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 coastal rock tidepool filled with rippling turquoise-blue water and pink/orange coral."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Back & side coastal coral-limestone & volcanic reef rim rocks (broad 3/4 flat sun-warmed ledges)
    sculpt_basalt_lobe(c, 7, 3, 18, 5, 7, "stone", alt_mat="cream", tt=5, ft=2, seed=19)
    sculpt_basalt_lobe(c, 23, 3, 18, 5, 7, "pavement", alt_mat="stone", tt=4, ft=2, seed=31)
    sculpt_basalt_lobe(c, 2, 9, 11, 5, 11, "stone", alt_mat="pavement", tt=5, ft=2, seed=47)
    sculpt_basalt_lobe(c, 35, 10, 11, 5, 11, "pavement", alt_mat="kuro", tt=4, ft=1, seed=59)

    # Visible 3/4 recessed wet inner rock wall along back rim (y=8..11)
    c.R(10, 8, 28, 3, "pavement", 1)
    c.HL(10, 8, 28, "kuro", 1)
    c.R(29, 9, 8, 2, "stone", 3)

    # 2. Shimmering 3/4 coastal tidepool basin (x=9..38, y=10..23) — prominent `blue` + turquoise `teal` water!
    for y in range(10, 24):
        in_x = 2 if y in (10, 23) else (1 if y in (11, 22) else 0)
        for x in range(9 + in_x, 39 - in_x):
            bx, by = x // 3, y // 2
            v = h32(bx, by, 73) % 5
            if y <= 11:
                mat, t = ("blue", 2) if v < 3 else ("teal", 2)
            elif v in (0, 1):
                mat, t = "blue", (4 if y < 20 else 3)
            elif v == 2:
                mat, t = "blue", 5
            else:
                mat, t = "teal", (4 if v == 3 else 3)
            c.P(x, y, mat, t)

    # Sparkling water surface ripples & wet shoreline meniscus (`glass`, `coolwhite`, `blue[5]`)
    c.R(15, 13, 7, 2, "blue", 5)
    c.HL(16, 13, 5, "glass", 6)
    c.R(25, 18, 8, 2, "teal", 5)
    c.HL(27, 18, 5, "coolwhite", 5)
    c.HL(14, 20, 6, "glass", 5)

    # 3. Branching Pink Staghorn Coral & Orange Brain/Tube Coral growing inside & over tidepool rim!
    # Pink branching staghorn coral cluster (top-left basin x=10..17, y=8..15)
    stag_rows = [
        ".pp..pp.",
        ".PPppPP.",
        "..PPPPp.",
        ".pPPPrr.",
        "..rrrr..",
    ]
    paint_rows(c, 10, 9, stag_rows, {"p": ("pink", 5), "P": ("pink", 4), "r": ("red", 3)})
    # Bright orange fluted tube/brain coral mound (right-center basin x=28..36, y=11..17)
    coral_rows = [
        "..yyyy..",
        ".yOOOOo.",
        "yOOooOOd",
        "yOOOOood",
        ".dddddd.",
    ]
    paint_rows(
        c,
        28,
        12,
        coral_rows,
        {"y": ("yellow", 5), "O": ("orange", 5), "o": ("orange", 4), "d": ("orange", 2)},
    )
    # Small pink sea-anemone / coral bud front-left (x=13..17, y=17..20)
    cluster_pad(c, 13, 17, 4, 3, "pink", 4)
    c.HL(14, 17, 2, "pink", 5)
    c.P(14, 18, "yellow", 5)

    # 4. Low foreground 3/4 coastal rock rim stones & emerald sea-moss tufts (y=20..28)
    sculpt_basalt_lobe(c, 4, 19, 12, 4, 5, "stone", alt_mat="cream", tt=5, ft=2, seed=83)
    sculpt_basalt_lobe(c, 15, 22, 17, 3, 4, "pavement", alt_mat="stone", tt=4, ft=2, seed=97)
    sculpt_basalt_lobe(c, 31, 19, 13, 4, 5, "stone", alt_mat="pavement", tt=4, ft=1, seed=109)

    paint_jungle_moss(c, 8, 3, 9, 4, bright=True, seed=121)
    paint_jungle_moss(c, 34, 19, 8, 4, bright=False, seed=127)
    # White spiral seashell accent on front-left rock ledge
    c.R(7, 20, 3, 2, "white", 6)
    c.P(9, 21, "cream", 4)

    directional_selout_clean(c, skip_mats={"ink", "white", "coolwhite", "glass", "pink", "orange", "yellow"})
    grounded_shadow(c, 4, 27, 40, h=2, seed=5)
    return c


# ── 7. pi-w04-craft-smuggler-campfire (32x32, 2x2) ───────────────────────────


def build_craft_smuggler_campfire(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 driftwood campfire ringed by coral stones with flickering orange-gold flames."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Back half of 3/4 oval coral-limestone fire ring (staggered rounded stones w/ warm inner bounce light)
    for sx, sy, sw, mat in ((6, 13, 6, "cream"), (12, 11, 7, "stone"), (19, 12, 6, "cream")):
        cluster_pad(c, sx, sy, sw, 4, mat, 4)
        c.HL(sx + 1, sy, sw - 2, mat, 5)
        c.HL(sx + 1, sy + 3, sw - 2, "orange", 3)  # warm firelight bounce on inner faces!

    # 2. Charred ash pit bed & glowing red-orange coal bed (x=6..25, y=15..24)
    c.F(6, 15, 20, 9, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "asphalt", 1, s=17, scale=3, amt=0.45))
    cluster_pad(c, 9, 17, 14, 6, "brick", 3)
    cluster_pad(c, 11, 18, 10, 4, "red", 4)
    c.R(13, 19, 6, 3, "orange", 4)

    # 3. Crossed 3/4 salt-bleached driftwood fuel logs jutting across firepit (x=4..27, y=14..24)
    # Left-front to back-right driftwood limb
    for i in range(18):
        px = 5 + i
        py = 23 - (i * 7) // 17
        c.P(px, py - 1, "cedar", 5 if i < 7 else 4)
        c.P(px, py, "wood", 4 if i < 7 else 3)
        c.P(px, py + 1, "darkwood", 2)
    # Right-front to back-left driftwood limb
    for i in range(18):
        px = 26 - i
        py = 23 - (i * 7) // 17
        c.P(px, py - 1, "cedar", 5 if i > 10 else 4)
        c.P(px, py, "floorwood", 4 if i > 10 else 3)
        c.P(px, py + 1, "darkwood", 1)
    # Cut 3/4 wood end-caps on front log tips
    c.R(4, 22, 3, 3, "cream", 5)
    c.P(5, 23, "cedar", 4)
    c.R(25, 22, 3, 3, "cedar", 5)
    c.P(26, 23, "wood", 3)

    # 4. Blazing Multi-Tongued Orange-Gold Pirate Campfire Flame (x=9..22, y=3..20)
    # Hook: prominent bright `orange` and `yellow` ramps!
    flame_rows = [
        "......oo......",  # y=3 flickering main flame crest
        ".....oYYo.....",  # y=4
        "..oo.oYYoo....",  # y=5 left secondary lick
        "..oYoYYyyo.oo.",  # y=6 right secondary lick
        ".ooYYYyyYooYo.",  # y=7
        ".oYYYCCyyYYYo.",  # y=8 hot white-gold core C
        "ooYYCCCCyyYYOo",  # y=9
        "oOYYCCCyyYYYOO",  # y=10
        "oOOYYYyyyYYOOd",  # y=11
        "rOOYYYyyYYOOOd",  # y=12
        "rrOOOYYYyyOOdr",  # y=13
        ".rrOOOOooOOddr",  # y=14
        "..rrrOOOOddrr.",  # y=15 flame base meeting glowing coals
    ]
    paint_rows(
        c,
        9,
        4,
        flame_rows,
        {
            "C": ("cream", 6),
            "Y": ("yellow", 5),
            "y": ("yellow", 4),
            "o": ("orange", 5),
            "O": ("orange", 4),
            "d": ("orange", 3),
            "r": ("red", 4),
        },
    )
    # Rising 2x2 golden-orange ember sparks above left & right tongues (chunky 2x2, zero 1px noise!)
    c.R(11, 2, 2, 2, "orange", 5)
    c.P(11, 2, "yellow", 5)
    c.R(20, 3, 2, 2, "orange", 4)

    # 5. Foreground 3/4 coral-limestone stones completing the fire ring (y=21..27)
    for sx, sy, sw, mat, top_t in (
        (3, 18, 5, "stone", 4),
        (24, 18, 5, "pavement", 3),
        (7, 23, 6, "cream", 5),
        (13, 24, 7, "stone", 4),
        (20, 23, 6, "cream", 4),
    ):
        # Warm inner top rim lit by fire, shaded outer 3/4 front face
        cluster_pad(c, sx, sy, sw, 5, mat, max(1, top_t - 2))
        c.HL(sx + 1, sy, sw - 2, "orange", 4 if sy >= 23 else 3)
        c.HL(sx + 1, sy + 1, sw - 2, mat, top_t)
        c.HL(sx + 1, sy + 4, sw - 2, mat, 1)

    # Small mossy beach tuft on outer-left stone
    cluster_pad(c, 2, 21, 4, 3, "moss", 4)

    directional_selout_clean(c, skip_mats={"ink", "yellow", "orange", "cream", "red"})
    grounded_shadow(c, 4, 28, 24, h=2, seed=9)
    return c


# ── 8. pi-w04-ruin-ship-lantern-post (32x48, 2x3) ────────────────────────────


def build_ruin_ship_lantern_post(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 weathered timber post hanging a glowing amber brass ship's lantern."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Mossy volcanic rock & shipwreck rubble base anchoring the timber post (x=4..22, y=34..43)
    sculpt_basalt_lobe(c, 4, 35, 9, 4, 5, "pavement", alt_mat="kuro", tt=4, ft=2, seed=17)
    sculpt_basalt_lobe(c, 13, 36, 9, 4, 5, "stone", alt_mat="pavement", tt=4, ft=1, seed=31)

    # 2. Sturdy 3/4 salvaged ship-timber vertical post (x=8..14, y=7..41) with visible flat 3/4 top cap!
    # 3/4 horizontal top end-grain cap (x=8..14, y=6..8)
    c.R(8, 6, 7, 3, "cedar", 5)
    c.HL(8, 6, 6, "cream", 5)
    c.HL(9, 8, 5, "cedar", 6)  # 1px front bevel of post cap
    # Vertical post shaft sculpted with weathered wood grain & salt-bleached left edge
    for y in range(9, 41):
        for dx in range(7):
            px = 8 + dx
            grain = (y // 4 + dx // 2) % 3
            if y == 9:
                mat, t = "darkwood", 2
            elif dx <= 1:
                mat, t = ("cedar", 5) if grain == 0 else ("wood", 5)
            elif dx <= 3:
                mat, t = ("wood", 4) if grain != 2 else ("floorwood", 3)
            elif dx <= 5:
                mat, t = ("wood", 2) if grain != 1 else ("darkwood", 3)
            else:
                mat, t = "darkwood", (1 if grain != 2 else 2)
            c.P(px, y, mat, t)

    # Coiled mooring rope & emerald jungle moss wrapped around post foot (y=32..42)
    for ry in (32, 34, 36):
        c.HL(8, ry, 4, "straw", 5)
        c.HL(12, ry, 3, "straw", 3)
        c.HL(8, ry + 1, 7, "yellow", 2)
    paint_jungle_moss(c, 4, 34, 7, 4, bright=True, seed=43)
    paint_jungle_moss(c, 7, 22, 5, 4, bright=True, seed=59)

    # 3. Horizontal 3/4 cross-arm beam (x=6..26, y=10..14) + diagonal wooden knee brace + iron strap
    # Cross-arm: 2px sunlit 3/4 top face + 3px front beam face
    c.F(6, 10, 20, 2, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "cedar", 5 + ly, s=13, scale=3, amt=0.35))
    c.F(6, 12, 20, 3, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "wood", 3 if ly < 2 else 1, s=23, scale=3, amt=0.35))
    # Iron bolt bracket clamping beam to post (x=8..14, y=10..15)
    c.R(9, 10, 5, 5, "steel", 3)
    c.HL(9, 10, 4, "steel", 5)
    c.P(10, 12, "steel", 6)
    c.P(12, 12, "steel", 1)
    # Diagonal 3px timber knee brace supporting right arm (from post (14,20) to arm (20,14))
    for i in range(7):
        c.HL(14 + i, 20 - i, 3, "wood", 4 if i < 4 else 3)
        c.P(16 + i, 20 - i, "darkwood", 1)

    # 4. Iron hook & chain (x=21..23, y=15..18) suspending Ornate Brass Ship's Storm Lantern (x=17..27, y=18..33)
    c.R(21, 15, 2, 3, "steel", 4)
    c.VL(22, 15, 3, "steel", 2)

    # Hexagonal 3/4 brass ship's lantern with bright `orange`/`yellow` glowing flame core!
    lantern_rows = [
        "....bbbbb....",  # y=18 brass hanging ring & vent chimney top
        "...bYYYYYb...",  # y=19 sunlit brass pagoda dome top
        "..bYYOOOoob..",  # y=20 wide brass hood brim
        "..ddddddddb..",  # y=21 hood under-lip shadow
        "..boYYYYYob..",  # y=22 upper glowing amber glass pane
        "..boYCCCYob..",  # y=23 blazing white-gold lantern flame core!
        "..boYCCCYob..",  # y=24
        "..boYYYYYob..",  # y=25 bright yellow flame body
        "..boOYYYOob..",  # y=26 rich orange-gold glow + brass cage mullion
        "..booOOOood..",  # y=27 lower amber glass glow
        "..bYYOOOYYd..",  # y=28 wide 3/4 brass oil-font base rim
        "...boooood...",  # y=29 brass reservoir bowl
        "....bdddb....",  # y=30 bottom finial
    ]
    paint_rows(
        c,
        16,
        18,
        lantern_rows,
        {
            "b": ("cha", 4),
            "d": ("cha", 2),
            "o": ("orange", 4),
            "O": ("orange", 5),
            "Y": ("yellow", 5),
            "C": ("cream", 6),
        },
    )
    # Central vertical brass cage guard bar across glass (1px x 5px, cha[3]) + warm golden light spill on post!
    c.VL(19, 22, 6, "cha", 5)
    c.VL(25, 22, 6, "cha", 3)
    # Warm amber lantern bounce-light on right side of post & rocks below!
    c.VL(14, 21, 9, "orange", 3)
    c.HL(16, 36, 5, "orange", 3)

    directional_selout_clean(c, skip_mats={"ink", "yellow", "orange", "cream"})
    grounded_shadow(c, 4, 41, 19, h=2, seed=13)
    return c


TARGETS = (
    ("pi-w04-rock-basalt-moss", build_rock_basalt_moss),
    ("pi-w04-rock-skull-moss-crag", build_rock_skull_moss_crag),
    ("pi-w04-log-wreck-spar-moss", build_log_wreck_spar_moss),
    ("pi-w04-stump-cutlass-compass", build_stump_cutlass_compass),
    ("pi-w04-water-lagoon-cascade", build_water_lagoon_cascade),
    ("pi-w04-water-coral-tidepool", build_water_coral_tidepool),
    ("pi-w04-craft-smuggler-campfire", build_craft_smuggler_campfire),
    ("pi-w04-ruin-ship-lantern-post", build_ruin_ship_lantern_post),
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
