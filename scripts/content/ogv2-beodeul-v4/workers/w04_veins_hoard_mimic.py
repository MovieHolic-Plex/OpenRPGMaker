#!/usr/bin/env python3
"""Worker W04 — Pack C: Ore Veins, Treasure Hoard, elven_journey Mimic Chest & Rune Seal.

Generates 6 animated multi-frame pixel-art kits for `beodeul-ogv2-v4`:
  1. `bd-v4-vein-gold`     (2x2 = 32x32px, 12f, land)
  2. `bd-v4-vein-sapphire` (2x2 = 32x32px, 12f, land)
  3. `bd-v4-vein-ruby`     (2x2 = 32x32px, 12f, land)
  4. `bd-v4-gem-hoard`     (2x2 = 32x32px, 12f, land)
  5. `bd-v4-mimic-chest`   (1x2 = 16x32px, 12f, land, rep_frame=5)
  6. `bd-v4-rune-seal`     (2x2 = 32x32px, 12f, land)

Strictly locked 100% to `fable-city.json` (`pv=0, av=0, #000000=0px`) with
material-native dark contours and rock-steady static bases across frames.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft import (  # noqa: E402
    Canvas,
    Color,
    draw_ground_shadow,
    draw_sparkle,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# Shared Faceted Rock & Sharp Crystal Prism Helpers
# ==============================================================================


def _fill_faceted_poly(
    cv: Canvas,
    pts: list[tuple[float, float]],
    palette_tones: list[Color],
    *,
    light_dx: float = -0.68,
    light_dy: float = -0.73,
    seed: int = 11,
) -> None:
    """Fill a polygon with crisp 3/4 directional stone grain across `palette_tones`
    (ordered dark -> bright)."""
    if len(pts) < 3 or not palette_tones:
        return
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    span = max(
        3.0,
        max(abs(p[0] - cx) + abs(p[1] - cy) for p in pts),
    )
    tmp = Canvas(cv.w, cv.h)
    tmp.poly(pts, palette_tones[0])
    n_tones = len(palette_tones)
    for y in range(cv.h):
        for x in range(cv.w):
            if tmp.buf[y][x][3] == 0:
                continue
            proj = ((x - cx) * light_dx + (y - cy) * light_dy) / span
            h = hash2d(x, y, seed)
            jitter = ((h & 7) - 3) * 0.04
            norm = max(0.0, min(0.999, 0.54 + proj * 0.72 + jitter))
            idx = int(norm * n_tones)
            cv.px(x, y, palette_tones[idx])


def _outline_region(
    cv: Canvas,
    contour_color: Color,
    *,
    sunlit_contour: Color | None = None,
    cx: float = 15.5,
    cy: float = 16.5,
) -> None:
    """Apply material-native dark contour along outer boundary pixels already painted on `cv`."""
    edge_px: list[tuple[int, int, Color]] = []
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.buf[y][x][3] == 0:
                continue
            is_outer = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < cv.w and 0 <= ny < cv.h) or cv.buf[ny][nx][3] == 0:
                    is_outer = True
                    break
            if is_outer:
                if sunlit_contour is not None and (x - cx) + (y - cy) < -4.5:
                    edge_px.append((x, y, sunlit_contour))
                else:
                    edge_px.append((x, y, contour_color))
    for x, y, c in edge_px:
        cv.buf[y][x] = c


def _add_moss_base(
    cv: Canvas,
    patches: list[tuple[int, int, int]],
    *,
    seed: int = 31,
) -> None:
    """Paint clustered 3/4 creeping moss tufts `(cx, cy, radius)` at a boulder's base."""
    for idx_p, (mx, my, mr) in enumerate(patches):
        for dy in range(-mr, mr + 1):
            for dx in range(-mr - 1, mr + 2):
                x, y = mx + dx, my + dy
                if not (0 <= x < cv.w and 0 <= y < cv.h):
                    continue
                if cv.buf[y][x][3] == 0:
                    continue
                dist = (dx * 0.8) ** 2 + (dy * 1.1) ** 2
                if dist <= mr * mr + 0.6:
                    h = hash2d(x, y, seed + idx_p * 17)
                    if dy < 0 and dx <= 0:
                        c = rc("moss", 3 + (h % 2))
                    elif dy == mr:
                        c = rc("moss", 0)
                    else:
                        c = rc("moss", 1 + (h % 3))
                    cv.px(x, y, c)


def _stamp_crystal_prism(
    cv: Canvas,
    ox: int,
    oy: int,
    rows: list[str],
    cmap: dict[str, Color],
) -> None:
    """Stamp a hand-sculpted sharp hexagonal crystal prism from ASCII pixel rows."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                cv.px(ox + dx, oy + dy, cmap[ch])


# ==============================================================================
# 1. `bd-v4-vein-gold` (32x32, 12 frames, land)
# ==============================================================================


def build_vein_gold() -> None:
    """Heavy angular 3/4 craggy boulder (`stone`/`flagstone`/`ibushi`, contour `stone[0]`)
    shot through with thick stepped seams & angular nuggets of rich native gold
    (`yellow[1..5]` + `orange[4]`), with 12-frame travelling metallic sheen & sparkles."""
    base = Canvas(32, 32)

    # 1) Heavy cleaved 3/4 boulder silhouette & main planes
    _fill_faceted_poly(
        base,
        [(5, 7), (11, 4), (19, 4), (23, 9), (22, 25), (4, 26), (3, 14)],
        [rc("stone", 2), rc("flagstone", 3), rc("stone", 3), rc("stone", 4)],
        seed=101,
    )
    _fill_faceted_poly(
        base,
        [(19, 8), (26, 8), (29, 13), (29, 25), (23, 28), (17, 26)],
        [rc("ibushi", 1), rc("ibushi", 2), rc("stone", 2), rc("flagstone", 3)],
        light_dx=-0.8,
        light_dy=-0.6,
        seed=103,
    )
    _fill_faceted_poly(
        base,
        [(2, 17), (9, 14), (15, 17), (15, 28), (6, 29), (2, 25)],
        [rc("stone", 2), rc("flagstone", 2), rc("stone", 3), rc("flagstone", 4)],
        seed=107,
    )
    _fill_faceted_poly(
        base,
        [(12, 18), (21, 16), (26, 22), (24, 29), (11, 29)],
        [rc("ibushi", 1), rc("stone", 2), rc("stone", 3), rc("flagstone", 3)],
        seed=109,
    )

    # 2) Crisp sunlit 3/4 horizontal/tilted top planes
    _fill_faceted_poly(
        base,
        [(5, 8), (11, 4), (19, 4), (21, 8), (15, 11), (6, 11)],
        [rc("flagstone", 4), rc("stone", 5), rc("stone", 6)],
        seed=113,
    )
    _fill_faceted_poly(
        base,
        [(19, 9), (26, 8), (28, 12), (23, 14), (18, 12)],
        [rc("stone", 4), rc("flagstone", 4), rc("stone", 5)],
        seed=119,
    )
    _fill_faceted_poly(
        base,
        [(3, 17), (9, 14), (14, 16), (10, 19), (4, 19)],
        [rc("flagstone", 4), rc("stone", 5), rc("stone", 6)],
        seed=127,
    )
    _fill_faceted_poly(
        base,
        [(23, 14), (29, 13), (29, 25), (24, 28), (22, 21)],
        [rc("ibushi", 0), rc("ibushi", 1), rc("ibushi", 2)],
        seed=137,
    )

    # Sunlit sharp bevel ridges along top-plane lips
    base.line(6, 11, 15, 11, rc("stone", 6))
    base.line(15, 11, 21, 8, rc("stone", 5))
    base.line(4, 19, 10, 19, rc("stone", 5))
    base.line(19, 12, 23, 14, rc("stone", 5))

    # Material-native contour `stone[0]`
    _outline_region(base, rc("stone", 0), sunlit_contour=rc("stone", 1), cx=15.5, cy=17.0)

    # Natural stepped cleavage cracks across the rock mass
    base.line(15, 11, 14, 18, rc("stone", 1))
    base.line(22, 14, 21, 26, rc("ibushi", 0))
    base.line(10, 19, 11, 28, rc("stone", 1))
    base.px(14, 14, rc("stone", 0))
    base.px(11, 23, rc("stone", 0))

    # Rubble & mossy base
    for rx, ry in ((4, 28), (26, 27), (18, 29)):
        base.rect(rx, ry, rx + 2, ry + 1, rc("stone", 2))
        base.px(rx, ry, rc("stone", 4))
        base.px(rx + 2, ry + 1, rc("stone", 0))
    _add_moss_base(base, [(6, 27, 2), (13, 28, 2), (22, 27, 2), (27, 25, 1)], seed=149)
    draw_ground_shadow(base, 16.0, 27.5, 14.5, 3.6, outer=rc("pavement", 1), inner=rc("stone", 0))

    # 3) Organic stepped quartz-hosted gold seams (NOT straight X-lines — follows rock strata!)
    gold_map = {
        "k": rc("yellow", 0),   # dark gold-brown crevice pocket
        "d": rc("yellow", 1),   # deep shaded gold underside
        "m": rc("yellow", 2),   # bronze-gold shadow
        "o": rc("orange", 4),   # rich warm native gold core
        "g": rc("yellow", 3),   # mid metallic gold
        "b": rc("yellow", 4),   # bright sunlit gold plane
        "h": rc("yellow", 5),   # specular gold bevel
        "w": rc("cream", 6),    # hot metallic catchlight
    }

    # Stamp 5 angular cleaved native gold nuggets + stepped strata seams connecting them naturally
    # Seam A: Stepped upper crown seam curving down the central cleavage cliff
    seam_pixels: list[tuple[int, int, int]] = [
        # Upper crown stepped vein
        (12, 6, 4), (13, 6, 5), (13, 7, 3), (14, 7, 4), (15, 8, 5), (15, 9, 3),
        # Drops down central vertical-stepped fault
        (15, 11, 4), (15, 12, 5), (14, 12, 3), (14, 13, 4),
        # Stepped horizontal strata shelf to right shoulder
        (18, 10, 4), (19, 10, 5), (20, 11, 3),
        # Stepped fault into lower-left spur
        (11, 17, 4), (10, 17, 5), (10, 18, 3), (9, 19, 4),
        # Stepped fault into lower-right pocket
        (17, 18, 4), (17, 19, 3), (18, 20, 4),
    ]
    for sx, sy, tier in seam_pixels:
        if base.get(sx + 1, sy + 1)[3] != 0:
            base.px(sx + 1, sy + 1, rc("yellow", 0))
        base.px(sx, sy, rc("orange", 4) if tier == 3 else rc("yellow", tier))

    # Nugget 0: Angular crown nugget breaking through top-left table (`x=7..12, y=5..9`)
    _stamp_crystal_prism(
        base,
        7,
        5,
        [
            "..hhb.",
            ".hbbgk",
            ".boogd",
            "..mdk.",
        ],
        gold_map,
    )
    # Nugget 1: Upper-right stepped ridge nugget (`x=20..25, y=9..13`)
    _stamp_crystal_prism(
        base,
        20,
        9,
        [
            ".hhb..",
            "hbbogk",
            ".oomdk",
            "..dk..",
        ],
        gold_map,
    )
    # Nugget 2: Massive central cleavage pocket cluster (`x=12..18, y=13..18`)
    _stamp_crystal_prism(
        base,
        12,
        13,
        [
            ".whhb.",
            "hbboog",
            "boogmd",
            ".omddk",
            "..dkk.",
        ],
        gold_map,
    )
    # Nugget 3: Foreground left spur angular nugget (`x=5..10, y=19..23`)
    _stamp_crystal_prism(
        base,
        5,
        19,
        [
            ".hhb..",
            "hboogk",
            ".omddk",
            "..dk..",
        ],
        gold_map,
    )
    # Nugget 4: Foreground right pocket nugget (`x=18..23, y=20..24`)
    _stamp_crystal_prism(
        base,
        18,
        20,
        [
            ".hhb..",
            "hbogmk",
            ".omdk.",
            "..kk..",
        ],
        gold_map,
    )

    # Collect all metallic gold pixels for the 12-frame travelling sheen wave
    gold_palette_set = {
        rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5), rc("orange", 4), rc("cream", 6)
    }
    all_gold_px: list[tuple[int, int, Color]] = []
    for y in range(32):
        for x in range(32):
            c = base.get(x, y)
            if c in gold_palette_set:
                all_gold_px.append((x, y, c))

    spark_targets = [
        (9, 6, 2, 3),    # Crown nugget gleams brightly on f2!
        (14, 14, 4, 3),  # Central motherlode nugget
        (22, 10, 6, 2),  # Upper-right ridge nugget
        (7, 20, 8, 2),   # Foreground left nugget
        (20, 21, 10, 2), # Foreground right nugget
        (14, 14, 0, 2),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        band_pos = (f / 12.0) * 44.0 + 10.0
        for gx, gy, orig_c in all_gold_px:
            diag = gx + gy
            dist = min(abs(diag - band_pos), abs(diag + 44.0 - band_pos), abs(diag - 44.0 - band_pos))
            if dist < 1.8 and orig_c in (rc("yellow", 4), rc("yellow", 5), rc("cream", 6)):
                cv.px(gx, gy, rc("white", 6))
            elif dist < 3.2 and orig_c in (rc("yellow", 3), rc("yellow", 4), rc("orange", 4)):
                cv.px(gx, gy, rc("yellow", 5))

        for sx, sy, peak, max_str in spark_targets:
            df = min((f - peak) % 12, (peak - f) % 12)
            if df == 0:
                draw_sparkle(cv, sx, sy, max_str, core=rc("white", 6), arm=rc("yellow", 5))
            elif df == 1:
                draw_sparkle(cv, sx, sy, 1, core=rc("cream", 6), arm=rc("yellow", 4))

        frames.append(cv)

    save_png_kit("bd-v4-vein-gold", frames)


# ==============================================================================
# 2. `bd-v4-vein-sapphire` (32x32, 12 frames, land)
# ==============================================================================


def build_vein_sapphire() -> None:
    """Dark slate/granite 3/4 ore outcrop (`kawara`/`kuro`/`steel`, contour `kuro[0]`)
    embedded with sharp hexagonal faceted blue sapphires (`blue[2..5]`/`glass[5..6]`)
    and stepped silvery mithril/dimeritium veins (`coolwhite[3..5]`), 12-frame glints."""
    base = Canvas(32, 32)

    # 1) Angular dark slate & granite outcrop
    _fill_faceted_poly(
        base,
        [(4, 9), (11, 5), (20, 5), (24, 10), (23, 26), (12, 29), (3, 25)],
        [rc("kuro", 2), rc("kawara", 2), rc("kawara", 3), rc("kawara", 4)],
        seed=201,
    )
    _fill_faceted_poly(
        base,
        [(20, 10), (27, 9), (30, 15), (29, 26), (22, 28)],
        [rc("kuro", 1), rc("kuro", 2), rc("kawara", 2), rc("steel", 2)],
        seed=203,
    )
    _fill_faceted_poly(
        base,
        [(2, 19), (10, 16), (19, 18), (21, 28), (7, 29), (2, 25)],
        [rc("kuro", 2), rc("kawara", 2), rc("kawara", 3), rc("steel", 3)],
        seed=205,
    )

    # Crisp 3/4 sunlit top-left slate tables
    _fill_faceted_poly(
        base,
        [(5, 9), (11, 5), (20, 5), (22, 9), (15, 12), (6, 12)],
        [rc("kawara", 4), rc("steel", 4), rc("kawara", 5), rc("kawara", 6)],
        seed=207,
    )
    _fill_faceted_poly(
        base,
        [(21, 10), (27, 9), (29, 13), (24, 15), (20, 13)],
        [rc("kawara", 3), rc("kawara", 4), rc("steel", 4)],
        seed=209,
    )
    _fill_faceted_poly(
        base,
        [(3, 19), (10, 16), (17, 18), (12, 21), (4, 21)],
        [rc("kawara", 4), rc("steel", 4), rc("kawara", 5)],
        seed=213,
    )
    _fill_faceted_poly(
        base,
        [(24, 15), (30, 15), (29, 26), (23, 28), (22, 20)],
        [rc("kuro", 0), rc("kuro", 1), rc("kawara", 1)],
        seed=215,
    )

    base.line(6, 12, 15, 12, rc("kawara", 6))
    base.line(4, 21, 12, 21, rc("steel", 5))
    base.line(15, 12, 14, 18, rc("kuro", 1))
    base.line(20, 13, 21, 25, rc("kuro", 0))

    _outline_region(base, rc("kuro", 0), sunlit_contour=rc("kawara", 1), cx=16.0, cy=17.0)

    base.rect(4, 27, 6, 28, rc("kawara", 2))
    base.px(4, 27, rc("kawara", 4))
    base.rect(26, 27, 28, 28, rc("kuro", 2))
    draw_ground_shadow(base, 16.0, 27.6, 14.5, 3.5, outer=rc("pavement", 1), inner=rc("kuro", 0))

    # 2) Organic stepped silvery mithril / dimeritium seams (`coolwhite[3..5]`)
    mithril_vein: list[tuple[int, int, int]] = [
        # Upper slate table filigree seam
        (12, 6, 5), (13, 6, 4), (13, 7, 5), (14, 8, 4), (15, 8, 5), (16, 9, 3),
        # Stepped vertical-left branch
        (12, 10, 4), (12, 11, 5), (11, 12, 4), (11, 13, 3), (10, 14, 4),
        # Right shoulder mithril seam
        (19, 11, 4), (20, 11, 5), (20, 12, 4), (21, 13, 3),
        # Lower bench filigree
        (10, 18, 5), (11, 18, 4), (11, 19, 5), (12, 20, 3),
        (17, 19, 4), (18, 20, 5), (18, 21, 3),
    ]
    for mx, my, mt in mithril_vein:
        if base.get(mx + 1, my + 1)[3] != 0:
            base.px(mx + 1, my + 1, rc("kuro", 0))
        base.px(mx, my, rc("coolwhite", mt))

    # 3) Sharp hexagonal faceted 3/4 blue sapphire prisms (left bright `glass[6]`, right `blue[3]`)
    sap_map = {
        "k": rc("navy", 0),   # crystal tip/socket dark contour
        "n": rc("navy", 1),   # deep sapphire base shadow
        "d": rc("blue", 2),   # dark royal sapphire facet
        "b": rc("blue", 3),   # mid cobalt right facet
        "l": rc("blue", 4),   # upper-mid sapphire
        "c": rc("glass", 5),  # bright cyan-blue left facet
        "g": rc("glass", 6),  # ice-bright crystal bevel
        "w": rc("white", 6),  # sharp ridge specular
    }
    # Sapphire 0: Tall twin hexagonal prism erupting from upper-left crown (`x=6..12, y=2..10`)
    _stamp_crystal_prism(
        base,
        6,
        2,
        [
            "..k...",
            ".kwk..",
            ".gcbl.",
            "kgcbdk",
            ".gcbdn",
            ".ccbdn",
            "..bdnk",
            "..nnk.",
        ],
        sap_map,
    )
    # Sapphire 1: Tilted sharp prism on upper-right shoulder (`x=22..28, y=5..12`)
    _stamp_crystal_prism(
        base,
        22,
        5,
        [
            "...kk.",
            "..gwbk",
            ".gcbdk",
            ".ccbdk",
            ".cbdn.",
            "..nnk.",
        ],
        sap_map,
    )
    # Sapphire 2: Central vug twin crystal cluster (`x=13..20, y=10..18`)
    _stamp_crystal_prism(
        base,
        13,
        10,
        [
            "..k..k.",
            ".gwk.gb",
            ".gcbkgd",
            "kgcbcbd",
            ".ccbbdn",
            "..bddnk",
            "...nnk.",
        ],
        sap_map,
    )
    # Sapphire 3: Foreground left bench crystal shard (`x=4..10, y=15..23`)
    _stamp_crystal_prism(
        base,
        4,
        15,
        [
            "..k...",
            ".gwk..",
            ".gcbk.",
            ".ccbd.",
            "..bdnk",
            "..nnk.",
        ],
        sap_map,
    )
    # Sapphire 4: Foreground right pocket crystal shard (`x=18..24, y=19..26`)
    _stamp_crystal_prism(
        base,
        18,
        19,
        [
            "..kk..",
            ".gwbl.",
            ".gcbdk",
            ".cbdnk",
            "..nnk.",
        ],
        sap_map,
    )

    sapphire_glints = [
        (8, 4, 2),    # Crown prism peaks on f2!
        (15, 12, 5),  # Central vug
        (25, 7, 7),   # Upper-right prism
        (6, 17, 9),   # Lower-left shard
        (20, 21, 11), # Lower-right shard
        (15, 12, 0),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        wave = (f / 12.0) * 36.0 + 14.0
        for mx, my, _ in mithril_vein:
            d = mx + my
            dist = min(abs(d - wave), abs(d + 36.0 - wave), abs(d - 36.0 - wave))
            if dist < 1.8:
                cv.px(mx, my, rc("white", 6))
            elif dist < 3.5:
                cv.px(mx, my, rc("coolwhite", 5))

        for gx, gy, peak in sapphire_glints:
            df = min((f - peak) % 12, (peak - f) % 12)
            if df == 0:
                draw_sparkle(cv, gx, gy, 3 if peak in (2, 5) else 2, core=rc("white", 6), arm=rc("glass", 6))
            elif df == 1:
                draw_sparkle(cv, gx, gy, 1, core=rc("glass", 6), arm=rc("blue", 5))

        frames.append(cv)

    save_png_kit("bd-v4-vein-sapphire", frames)


# ==============================================================================
# 3. `bd-v4-vein-ruby` (32x32, 12 frames, land)
# ==============================================================================


def build_vein_ruby() -> None:
    """Warm ochre-brown & dark basalt rock outcrop (`soil`/`stone`/`ibushi`, contour `soil[0]`)
    encrusted with sharp faceted crimson rubies (`red[2..5]`/`maple[3]`) and emerald
    crystal pockets (`green[2..5]`), 12-frame alternating gem sparkles."""
    base = Canvas(32, 32)

    # 1) Warm ochre-brown & dark columnar basalt outcrop
    _fill_faceted_poly(
        base,
        [(4, 8), (11, 4), (21, 5), (27, 10), (28, 25), (19, 29), (6, 28), (3, 21)],
        [rc("soil", 1), rc("soil", 2), rc("soil", 3), rc("cha", 4)],
        seed=301,
    )
    _fill_faceted_poly(
        base,
        [(5, 8), (11, 4), (21, 5), (24, 9), (16, 12), (6, 11)],
        [rc("soil", 4), rc("cha", 5), rc("soil", 5), rc("cha", 6)],
        seed=307,
    )
    _fill_faceted_poly(
        base,
        [(3, 17), (10, 14), (15, 17), (13, 27), (5, 27), (2, 22)],
        [rc("soil", 2), rc("soil", 3), rc("soil", 4), rc("cha", 5)],
        seed=311,
    )
    _fill_faceted_poly(
        base,
        [(4, 17), (10, 14), (14, 16), (9, 19), (4, 19)],
        [rc("soil", 4), rc("soil", 5), rc("cha", 6)],
        seed=313,
    )
    _fill_faceted_poly(
        base,
        [(20, 11), (27, 10), (29, 16), (28, 26), (21, 28), (19, 19)],
        [rc("ibushi", 1), rc("soil", 1), rc("ibushi", 2), rc("stone", 2)],
        seed=317,
    )
    # Recessed dark geode hollow in center
    _fill_faceted_poly(
        base,
        [(12, 13), (19, 12), (21, 18), (18, 23), (12, 21)],
        [rc("soil", 0), rc("ibushi", 1), rc("soil", 1)],
        seed=331,
    )

    base.line(6, 11, 16, 12, rc("cha", 6))
    base.line(16, 12, 24, 9, rc("soil", 5))
    base.line(23, 12, 23, 26, rc("soil", 0))
    base.line(26, 13, 26, 25, rc("ibushi", 0))

    _outline_region(base, rc("soil", 0), sunlit_contour=rc("soil", 1), cx=15.5, cy=17.0)

    base.rect(4, 27, 6, 28, rc("soil", 3))
    base.px(4, 27, rc("soil", 5))
    base.rect(25, 27, 27, 28, rc("ibushi", 2))
    _add_moss_base(base, [(10, 27, 1), (21, 28, 1)], seed=337)
    draw_ground_shadow(base, 16.0, 27.6, 14.5, 3.5, outer=rc("pavement", 1), inner=rc("soil", 0))

    # 2) Sharp hexagonal crimson ruby crystal clusters (`red[2..5]` + `maple[1..3]` + `pink[4..5]`)
    ruby_map = {
        "k": rc("maple", 0),  # dark ruby tip/socket contour
        "m": rc("maple", 1),  # deep garnet base socket
        "s": rc("maple", 3),  # shaded crimson right facet
        "d": rc("red", 2),    # rich ruby body
        "r": rc("red", 3),    # saturated crimson mid-facet
        "b": rc("red", 4),    # sunlit bright ruby bevel
        "p": rc("pink", 4),   # crisp rose-ruby highlight
        "w": rc("pink", 5),   # sharp facet ridge glint
    }
    # Ruby 0: Sharp twin spire bursting from upper-left crown (`x=7..13, y=2..10`)
    _stamp_crystal_prism(
        base,
        7,
        2,
        [
            "..k...",
            ".kwk..",
            ".pbdk.",
            "kpbrsk",
            ".bbrsm",
            "..rsmk",
            "..mmk.",
        ],
        ruby_map,
    )
    # Ruby 1: Central geode pocket — dramatic multi-point crimson ruby cluster (`x=12..20, y=11..21`)
    _stamp_crystal_prism(
        base,
        12,
        11,
        [
            "...k....",
            "..kwk.k.",
            "..pbrkwk",
            ".kpbrpbs",
            "kwbrrbsm",
            ".pbrrdsm",
            "..rrsmmk",
            "...smmk.",
        ],
        ruby_map,
    )
    # Ruby 2: Lower-right basalt cleft ruby shard (`x=20..26, y=18..25`)
    _stamp_crystal_prism(
        base,
        20,
        18,
        [
            "...kk.",
            "..pwbk",
            ".pbrsk",
            ".brsmk",
            "..mmk.",
        ],
        ruby_map,
    )

    # 3) Sharp hexagonal emerald pockets (`green[1..5]` + `teal[4..5]`)
    emerald_map = {
        "k": rc("green", 0),  # deep emerald contour
        "n": rc("green", 1),  # dark forest socket
        "d": rc("green", 2),  # shaded emerald right facet
        "g": rc("green", 3),  # rich emerald core
        "b": rc("green", 4),  # sunlit emerald left facet
        "h": rc("green", 5),  # bright mint-emerald bevel
        "t": rc("teal", 5),   # crisp crystalline ridge
    }
    # Emerald 0: Upper-right shoulder crystal pocket (`x=20..26, y=5..12`)
    _stamp_crystal_prism(
        base,
        20,
        5,
        [
            "...kk.",
            "..htgk",
            ".hbgdk",
            ".bbgdn",
            "..gdnk",
            "...nk.",
        ],
        emerald_map,
    )
    # Emerald 1: Foreground left terrace emerald prism (`x=4..10, y=15..23`)
    _stamp_crystal_prism(
        base,
        4,
        15,
        [
            "..k...",
            ".ktk..",
            ".hbgk.",
            "khbgdk",
            ".bgdnk",
            "..dnn.",
        ],
        emerald_map,
    )
    # Emerald 2: Secondary foreground emerald pocket (`x=15..20, y=21..26`)
    _stamp_crystal_prism(
        base,
        15,
        21,
        [
            "..kk.",
            ".htgk",
            ".bgdn",
            "..nnk",
        ],
        emerald_map,
    )

    # 4) 12-frame alternating crimson & emerald sparkles
    gem_events = [
        (9, 4, 2, True),     # Crown ruby gleams on f2!
        (22, 7, 2, False),   # Upper-right emerald counter-glint on f2!
        (15, 14, 4, True),   # Central geode ruby blaze
        (6, 17, 6, False),   # Lower-left emerald blaze
        (22, 20, 8, True),   # Lower-right ruby blaze
        (17, 22, 10, False), # Foreground emerald glint
        (15, 14, 0, True),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        if f % 4 in (0, 1):
            cv.px(9, 4, rc("white", 6))
            cv.px(15, 13, rc("white", 6))
        else:
            cv.px(23, 6, rc("white", 6))
            cv.px(6, 16, rc("white", 6))

        for gx, gy, peak, is_ruby in gem_events:
            df = min((f - peak) % 12, (peak - f) % 12)
            arm_hi = rc("pink", 4) if is_ruby else rc("green", 5)
            arm_lo = rc("red", 4) if is_ruby else rc("teal", 4)
            if df == 0:
                draw_sparkle(cv, gx, gy, 3 if gy < 16 else 2, core=rc("white", 6), arm=arm_hi)
            elif df == 1:
                draw_sparkle(cv, gx, gy, 1, core=rc("white", 6), arm=arm_lo)

        frames.append(cv)

    save_png_kit("bd-v4-vein-ruby", frames)


# ==============================================================================
# 4. `bd-v4-gem-hoard` (32x32, 12 frames, land)
# ==============================================================================


def _draw_coin_disc(cv: Canvas, cx: int, cy: int, bright: bool = True) -> None:
    """Draw a miniature 3x2 3/4 gold coin with sunlit rim and dark copper-gold underside."""
    cv.px(cx, cy, rc("yellow", 5 if bright else 4))
    cv.px(cx + 1, cy, rc("yellow", 4 if bright else 3))
    cv.px(cx + 2, cy, rc("orange", 4))
    cv.px(cx, cy + 1, rc("orange", 3))
    cv.px(cx + 1, cy + 1, rc("yellow", 2))
    cv.px(cx + 2, cy + 1, rc("yellow", 1))


def _draw_coin_stack(cv: Canvas, x: int, bottom_y: int, coins: int) -> None:
    """Draw a crisp stepped 3px-wide vertical stack of gold coins."""
    for i in range(coins):
        y = bottom_y - i
        if i == coins - 1:
            cv.px(x, y, rc("yellow", 5))
            cv.px(x + 1, y, rc("yellow", 4))
            cv.px(x + 2, y, rc("yellow", 3))
        else:
            if i % 2 == 0:
                cv.px(x, y, rc("yellow", 3))
                cv.px(x + 1, y, rc("orange", 3))
                cv.px(x + 2, y, rc("yellow", 1))
            else:
                cv.px(x, y, rc("yellow", 4))
                cv.px(x + 1, y, rc("yellow", 2))
                cv.px(x + 2, y, rc("yellow", 0))


def build_gem_hoard() -> None:
    """Mound of individually textured gold coins (`yellow[1..5]`/`orange[3..4]`),
    topped with a jeweled golden crown, ornate chalice, spilled pearl necklace,
    ruby/sapphire/emerald gems, and half-buried silver platter; 6 cascading sparkles."""
    base = Canvas(32, 32)

    # 1) Coin-mound silhouette filled with deep pocket shadows (`yellow[0]`)
    mound_pts = [
        (2, 26), (4, 21), (8, 16), (13, 12), (19, 12),
        (24, 16), (28, 21), (30, 26), (27, 29), (16, 30), (5, 29),
    ]
    base.poly(mound_pts, rc("yellow", 0))

    # Organically jittered overlapping 3x2 coin clusters (no mechanical grid rows!)
    for idx_row, y in enumerate(range(13, 29)):
        t = (y - 12) / 17.0
        half_w = int(4 + t * 10.6)
        x_start = 16 - half_w
        x_end = 16 + half_w - 2
        for x in range(x_start, x_end + 1, 3):
            h = hash2d(x, y, 401 + idx_row * 7)
            if (h % 5) in (0, 1):
                continue
            cx = max(2, min(27, x + (h % 2) - 1))
            if base.get(cx + 1, y)[3] != 0:
                is_bright = (cx < 18 and y < 25) or (h % 3 == 0)
                _draw_coin_disc(base, cx, y, bright=is_bright)
                if (h & 3) == 0 and base.get(cx + 3, y)[3] != 0:
                    base.px(cx + 3, y, rc("yellow", 0))

    # Fill any remaining large dark pockets with recessed bronze-gold coins while keeping crisp 1px shadow crevices
    for y in range(14, 29):
        for x in range(3, 29):
            if base.get(x, y) == rc("yellow", 0):
                h = hash2d(x, y, 409)
                if h % 4 != 0:
                    c = rc("orange", 3) if (x + y) % 2 == 0 else rc("yellow", 2 + (h % 2))
                    base.px(x, y, c)

    _outline_region(base, rc("soil", 0), sunlit_contour=rc("yellow", 1), cx=16.0, cy=22.0)

    # Stepped foreground coin stacks & stray coins
    _draw_coin_stack(base, 4, 28, 4)
    _draw_coin_stack(base, 8, 29, 3)
    _draw_coin_stack(base, 22, 29, 4)
    _draw_coin_stack(base, 26, 27, 3)
    _draw_coin_disc(base, 2, 27, bright=True)
    _draw_coin_disc(base, 27, 28, bright=False)
    _draw_coin_disc(base, 14, 29, bright=True)

    draw_ground_shadow(base, 16.2, 28.2, 15.0, 3.4, outer=rc("pavement", 1), inner=rc("soil", 0))

    # 2) Half-buried Ornate Silver Platter (`x=4..10, y=15..22`) on left slope
    platter_pts = [(4, 19), (6, 15), (10, 15), (11, 18), (8, 21), (5, 21)]
    _fill_faceted_poly(
        base,
        platter_pts,
        [rc("steel", 2), rc("coolwhite", 2), rc("coolwhite", 4), rc("coolwhite", 5)],
        seed=419,
    )
    base.line(5, 16, 9, 15, rc("white", 6))
    base.line(4, 18, 5, 16, rc("coolwhite", 5))
    base.line(6, 17, 9, 17, rc("steel", 3))
    base.line(6, 18, 8, 19, rc("coolwhite", 3))
    base.px(4, 19, rc("steel", 1))
    _draw_coin_disc(base, 7, 20, bright=True)
    _draw_coin_disc(base, 9, 19, bright=True)

    # 3) Jeweled Golden Crown at the crest (`x=10..19, y=6..13`)
    base.rect(11, 8, 18, 12, rc("maple", 0))
    base.rect(12, 9, 17, 11, rc("maple", 2))
    base.rect(11, 11, 19, 13, rc("yellow", 3))
    base.hline(11, 18, 11, rc("yellow", 4))
    base.hline(12, 18, 13, rc("orange", 3))
    for sx, top_y, hi_idx in ((11, 8, 5), (14, 6, 5), (17, 7, 4), (19, 9, 3)):
        base.vline(sx, top_y, 11, rc("yellow", hi_idx))
        if sx < 19:
            base.vline(sx + 1, top_y + 1, 11, rc("orange", 4 if hi_idx >= 4 else 3))
        base.px(sx, top_y, rc("cream", 6) if hi_idx == 5 else rc("yellow", 4))
    base.px(10, 11, rc("yellow", 0))
    base.px(10, 12, rc("yellow", 0))
    base.px(20, 11, rc("yellow", 0))
    base.px(20, 12, rc("yellow", 0))
    # Crown jewels
    base.px(14, 11, rc("pink", 5))
    base.px(14, 12, rc("red", 4))
    base.px(12, 12, rc("glass", 6))
    base.px(17, 12, rc("green", 5))

    # 4) Ornate Tilted Golden Chalice (`x=20..26, y=10..18`) on upper-right slope
    base.hline(21, 25, 10, rc("yellow", 5))
    base.rect(21, 11, 25, 12, rc("maple", 0))
    base.px(20, 11, rc("yellow", 5))
    base.px(26, 11, rc("yellow", 2))
    base.rect(21, 13, 25, 15, rc("yellow", 3))
    base.vline(21, 12, 14, rc("yellow", 5))
    base.vline(22, 13, 14, rc("yellow", 4))
    base.vline(25, 12, 15, rc("orange", 3))
    base.px(23, 13, rc("glass", 6))
    base.px(23, 14, rc("blue", 4))
    base.hline(22, 24, 15, rc("orange", 3))
    base.px(23, 16, rc("yellow", 4))
    base.px(24, 16, rc("yellow", 1))
    base.hline(22, 25, 17, rc("yellow", 4))
    base.px(25, 17, rc("yellow", 1))

    # 5) Spilled Pearl Necklace (`x=8..18, y=18..26`)
    pearls = [
        (11, 18), (10, 19), (9, 20), (9, 22), (10, 23),
        (12, 24), (14, 25), (16, 25), (17, 24), (18, 22),
    ]
    for px_x, px_y in pearls:
        base.px(px_x, px_y + 1, rc("kinari", 1))
        base.px(px_x, px_y, rc("white", 6) if (px_x + px_y) % 2 == 0 else rc("cream", 6))

    # 6) Scattered Cut Gems (Ruby, Sapphire, Emerald, Amethyst)
    base.rect(18, 25, 20, 27, rc("red", 3))
    base.px(18, 25, rc("pink", 5))
    base.px(19, 25, rc("red", 5))
    base.px(20, 27, rc("maple", 1))

    base.rect(6, 23, 8, 25, rc("blue", 3))
    base.px(6, 23, rc("glass", 6))
    base.px(7, 23, rc("blue", 5))
    base.px(8, 25, rc("navy", 1))

    base.rect(14, 17, 16, 19, rc("green", 3))
    base.px(14, 17, rc("teal", 5))
    base.px(15, 17, rc("green", 5))
    base.px(16, 19, rc("green", 1))

    base.rect(24, 21, 26, 23, rc("pink", 2))
    base.px(24, 21, rc("pink", 5))
    base.px(25, 21, rc("pink", 4))
    base.px(26, 23, rc("ink", 1))

    # 7) 12-frame cascading 6 star sparkles + coin catchlights
    spark_targets = [
        (14, 6, 2, rc("yellow", 5)),    # 0: Crown spire tip (gleams on f2!)
        (7, 16, 4, rc("coolwhite", 5)), # 1: Silver platter rim
        (22, 11, 6, rc("yellow", 5)),   # 2: Golden chalice rim
        (7, 23, 8, rc("glass", 6)),     # 3: Front-left sapphire
        (19, 25, 10, rc("pink", 4)),    # 4: Front-right ruby
        (15, 17, 0, rc("green", 5)),    # 5: Central emerald
    ]
    coin_twinkles = [(5, 25), (12, 16), (16, 21), (23, 25), (10, 27), (27, 24)]

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        for idx_c, (cx, cy) in enumerate(coin_twinkles):
            if (f + idx_c * 2) % 6 in (0, 1):
                cv.px(cx, cy, rc("cream", 6))

        for sx, sy, peak, arm_col in spark_targets:
            df = min((f - peak) % 12, (peak - f) % 12)
            if df == 0:
                draw_sparkle(cv, sx, sy, 3 if sy <= 16 else 2, core=rc("white", 6), arm=arm_col)
            elif df == 1:
                draw_sparkle(cv, sx, sy, 1, core=rc("white", 6), arm=arm_col)

        frames.append(cv)

    save_png_kit("bd-v4-gem-hoard", frames)


# ==============================================================================
# 5. `bd-v4-mimic-chest` (16x32, 12 frames, land — MUST PASS `rep_frame=5`!)
# ==============================================================================


def _draw_mimic_base_box(cv: Canvas, top_y: int, bottom_y: int) -> None:
    """Draw the lower ornate dark-oak & gilded-brass chest box (`x=1..14, y=top_y..bottom_y`)."""
    cv.rect(1, top_y, 14, bottom_y, rc("darkwood", 0))

    for y in range(top_y + 1, bottom_y):
        plank_row = (y - (top_y + 1)) % 3
        for x in range(2, 14):
            if plank_row == 0:
                tone = rc("wood", 4 if x < 8 else 3)
            elif plank_row == 1:
                tone = rc("darkwood", 4 if x < 9 else 3)
            else:
                tone = rc("darkwood", 2)
            cv.px(x, y, tone)

    for y in range(top_y, bottom_y + 1):
        cv.px(1, y, rc("yellow", 1 if y == bottom_y else 3))
        cv.px(2, y, rc("yellow", 4 if y < bottom_y - 2 else 3))
        cv.px(13, y, rc("yellow", 3 if y < bottom_y - 2 else 2))
        cv.px(14, y, rc("yellow", 1 if y < bottom_y else 0))

    cv.hline(2, 13, bottom_y - 1, rc("orange", 3))
    cv.hline(1, 14, bottom_y, rc("yellow", 0))
    cv.px(2, bottom_y - 1, rc("yellow", 4))
    cv.px(13, bottom_y - 1, rc("yellow", 2))

    for ry in (top_y + 2, bottom_y - 2):
        if top_y + 1 <= ry < bottom_y:
            cv.px(2, ry, rc("yellow", 5))
            cv.px(13, ry, rc("yellow", 4))

    lp_bot = min(bottom_y - 1, top_y + 4)
    cv.rect(6, top_y, 9, lp_bot, rc("yellow", 3))
    cv.vline(6, top_y, lp_bot, rc("yellow", 5))
    cv.vline(9, top_y, lp_bot, rc("orange", 3))
    cv.hline(6, 9, lp_bot, rc("yellow", 1))
    if top_y + 2 <= lp_bot:
        cv.px(7, top_y + 1, rc("darkwood", 0))
        cv.px(8, top_y + 1, rc("darkwood", 0))
        cv.px(7, top_y + 2, rc("darkwood", 0))


def _draw_closed_barrel_lid(cv: Canvas, lid_top: int, seam_y: int) -> None:
    """Draw the classic curved 3/4 dark-oak & brass barrel lid (`x=1..14, y=lid_top..seam_y`)."""
    cv.hline(2, 13, lid_top, rc("darkwood", 1))
    for y in range(lid_top + 1, seam_y + 1):
        rel = y - lid_top
        for x in range(1, 15):
            if x in (1, 14):
                cv.px(x, y, rc("darkwood", 0))
                continue
            if rel == 1:
                c = rc("cedar", 4) if x < 9 else rc("wood", 4)
            elif rel == 2:
                c = rc("wood", 5) if x < 8 else rc("wood", 4)
            elif rel == 3:
                c = rc("wood", 3) if x < 9 else rc("darkwood", 4)
            elif rel == 4:
                c = rc("darkwood", 3)
            else:
                c = rc("darkwood", 2)
            cv.px(x, y, c)

    for y in range(lid_top + 1, seam_y):
        rel = y - lid_top
        b_left = rc("yellow", 5 if rel in (1, 2) else 3)
        b_right = rc("yellow", 4 if rel in (1, 2) else 2)
        cv.px(2, y, b_left)
        cv.px(1, y, rc("yellow", 2 if rel <= 2 else 1))
        cv.px(13, y, b_right)
        cv.px(14, y, rc("yellow", 1 if rel <= 2 else 0))
        cv.px(7, y, rc("yellow", 5 if rel in (1, 2) else 4))
        cv.px(8, y, rc("orange", 4 if rel in (1, 2) else 3))
    cv.hline(2, 3, lid_top, rc("yellow", 2))
    cv.hline(7, 8, lid_top, rc("yellow", 3))
    cv.hline(12, 13, lid_top, rc("yellow", 1))

    cv.hline(1, 14, seam_y, rc("darkwood", 0))
    cv.px(7, seam_y, rc("yellow", 4))
    cv.px(8, seam_y, rc("orange", 3))


def _draw_open_mimic_frame(
    cv: Canvas,
    *,
    lid_top: int,
    maw_top: int,
    box_top: int,
    box_bot: int,
    fang_len: int,
    eye_y: int | None,
    tongue_pts: list[tuple[int, int, str]],
    drool_pts: list[tuple[int, int]],
) -> None:
    """Sculpt an open elven_journey Mimic frame with swung-back curved 3/4 barrel lid, abyssal maw,
    glowing monster eyes, upper & lower jagged ivory fangs, and lashing crimson/pink tongue."""
    draw_ground_shadow(cv, 8.0, 29.0, 7.2, 2.2, outer=rc("pavement", 1), inner=rc("darkwood", 0))

    # 1) Lower chest body
    _draw_mimic_base_box(cv, box_top, box_bot)

    # 2) Swung-back curved 3/4 barrel lid (`lid_top..maw_top`, softly rounded top corners!)
    cv.hline(3, 12, lid_top, rc("darkwood", 1))
    cv.hline(7, 8, lid_top, rc("yellow", 3))
    for y in range(lid_top + 1, maw_top + 1):
        rel = y - lid_top
        x_lo = 2 if rel == 1 else 1
        x_hi = 13 if rel == 1 else 14
        for x in range(x_lo, x_hi + 1):
            if x in (x_lo, x_hi):
                cv.px(x, y, rc("darkwood", 0))
            elif rel == 1:
                cv.px(x, y, rc("cedar", 4) if x < 9 else rc("wood", 4))
            elif rel == 2:
                cv.px(x, y, rc("wood", 5 if x < 9 else 4))
            else:
                cv.px(x, y, rc("darkwood", 3))
        cv.px(2, y, rc("yellow", 5 if rel <= 2 else 4))
        cv.px(13, y, rc("yellow", 4 if rel <= 2 else 2))
        cv.px(7, y, rc("yellow", 5 if rel <= 2 else 4))
        cv.px(8, y, rc("orange", 4 if rel <= 2 else 3))

    cv.hline(2, 13, maw_top, rc("yellow", 3))
    cv.px(2, maw_top, rc("yellow", 5))
    cv.px(7, maw_top, rc("yellow", 5))
    cv.px(8, maw_top, rc("yellow", 4))
    cv.px(13, maw_top, rc("orange", 3))

    # 3) Cavernous fleshy monster maw (`y = maw_top+1 .. box_top`)
    for y in range(maw_top + 1, box_top + 1):
        cv.px(1, y, rc("darkwood", 0))
        cv.px(14, y, rc("darkwood", 0))
        cv.px(2, y, rc("maple", 2) if y in (maw_top + 1, box_top) else rc("darkwood", 1))
        cv.px(13, y, rc("maple", 1) if y in (maw_top + 1, box_top) else rc("darkwood", 0))
        for x in range(3, 13):
            if y == maw_top + 1 or y == box_top:
                cv.px(x, y, rc("red", 2) if x < 8 else rc("maple", 3))
            elif y == maw_top + 2 or y == box_top - 1:
                cv.px(x, y, rc("maple", 1))
            else:
                cv.px(x, y, rc("maple", 0) if (x + y) % 2 == 0 else rc("darkwood", 0))

    # 4) Twin sinister glowing golden monster eyes in the abyss
    if eye_y is not None and maw_top + 2 <= eye_y <= box_top - 2:
        cv.px(4, eye_y, rc("orange", 4))
        cv.px(5, eye_y, rc("yellow", 5))
        cv.px(10, eye_y, rc("yellow", 5))
        cv.px(11, eye_y, rc("orange", 4))

    # 5) Rows of jagged ivory fangs (`cream[5..6]`, `white[6]`)
    upper_fangs = [
        (3, fang_len),
        (5, max(1, fang_len - 1)),
        (7, fang_len),
        (9, max(1, fang_len - 1)),
        (11, fang_len),
        (12, max(1, fang_len - 2)),
    ]
    for fx, fl in upper_fangs:
        for dy in range(fl):
            fy = maw_top + 1 + dy
            if fy < box_top:
                c = rc("white", 6) if dy == fl - 1 else (rc("cream", 6) if dy == 0 else rc("cream", 5))
                cv.px(fx, fy, c)

    lower_fangs = [
        (4, max(1, fang_len - 1)),
        (6, fang_len),
        (8, max(1, fang_len - 1)),
        (10, fang_len),
        (12, max(1, fang_len - 1)),
    ]
    for fx, fl in lower_fangs:
        for dy in range(fl):
            fy = box_top - dy
            if fy > maw_top + 1:
                c = rc("white", 6) if dy == fl - 1 else rc("cream", 5)
                cv.px(fx, fy, c)

    # 6) Lashing crimson/pink tongue + subtle cast shadow over brass lockplate
    t_coords = {(tx, ty) for tx, ty, _ in tongue_pts}
    for tx, ty, _ in tongue_pts:
        if ty >= box_top and (tx, ty + 1) not in t_coords and cv.get(tx, ty + 1)[3] != 0:
            cv.px(tx, ty + 1, rc("darkwood", 0))

    role_map = {
        "hi": rc("pink", 4),
        "spec": rc("pink", 5),
        "mid": rc("red", 3),
        "warm": rc("red", 4),
        "sh": rc("maple", 3),
        "edge": rc("maple", 1),
    }
    for tx, ty, role in tongue_pts:
        cv.px(tx, ty, role_map[role])

    for idx_d, (dx, dy) in enumerate(drool_pts):
        cv.px(dx, dy, rc("white", 6) if idx_d == 0 else rc("coolwhite", 5))


def build_mimic_chest() -> None:
    """Classic ornate RPG/elven_journey treasure chest (`16x32`, 12 frames, `rep_frame=5`)."""
    frames: list[Canvas] = []

    # f0: Deceptively still closed chest
    f0 = Canvas(16, 32)
    draw_ground_shadow(f0, 8.0, 29.0, 7.2, 2.2, outer=rc("pavement", 1), inner=rc("darkwood", 0))
    _draw_mimic_base_box(f0, 20, 29)
    _draw_closed_barrel_lid(f0, 13, 19)
    draw_sparkle(f0, 7, 20, 1, core=rc("white", 6), arm=rc("yellow", 5))
    frames.append(f0)

    # f1: Ominous monster eye glint in cracked seam
    f1 = Canvas(16, 32)
    draw_ground_shadow(f1, 8.0, 29.0, 7.2, 2.2, outer=rc("pavement", 1), inner=rc("darkwood", 0))
    _draw_mimic_base_box(f1, 20, 29)
    _draw_closed_barrel_lid(f1, 12, 18)
    f1.hline(1, 14, 19, rc("darkwood", 0))
    f1.hline(3, 12, 19, rc("maple", 0))
    f1.px(5, 19, rc("yellow", 5))
    f1.px(10, 19, rc("yellow", 5))
    f1.px(7, 19, rc("cream", 5))
    frames.append(f1)

    # f2: Lid cracks open
    f2 = Canvas(16, 32)
    _draw_open_mimic_frame(
        f2,
        lid_top=9,
        maw_top=14,
        box_top=20,
        box_bot=29,
        fang_len=2,
        eye_y=17,
        tongue_pts=[
            (6, 18, "mid"), (7, 18, "hi"), (8, 18, "mid"),
            (7, 19, "spec"), (8, 19, "warm"), (9, 19, "sh"),
            (7, 20, "hi"), (8, 20, "mid"), (8, 21, "edge"),
        ],
        drool_pts=[(9, 21)],
    )
    frames.append(f2)

    # f3: Lid swings wide, tongue unfurls left
    f3 = Canvas(16, 32)
    _draw_open_mimic_frame(
        f3,
        lid_top=6,
        maw_top=10,
        box_top=21,
        box_bot=29,
        fang_len=3,
        eye_y=15,
        tongue_pts=[
            (7, 17, "sh"), (8, 17, "mid"), (9, 17, "sh"),
            (6, 18, "hi"), (7, 18, "mid"), (8, 18, "warm"), (9, 18, "sh"),
            (5, 19, "spec"), (6, 19, "hi"), (7, 19, "mid"), (8, 19, "sh"),
            (4, 20, "hi"), (5, 20, "warm"), (6, 20, "mid"), (7, 20, "edge"),
            (4, 21, "spec"), (5, 21, "hi"), (6, 21, "sh"),
            (4, 22, "warm"), (5, 22, "mid"), (5, 23, "edge"),
        ],
        drool_pts=[(4, 23), (3, 22)],
    )
    frames.append(f3)

    # f4: Gaping wide, tongue whips high-left
    f4 = Canvas(16, 32)
    _draw_open_mimic_frame(
        f4,
        lid_top=4,
        maw_top=8,
        box_top=21,
        box_bot=29,
        fang_len=3,
        eye_y=13,
        tongue_pts=[
            (7, 16, "sh"), (8, 16, "mid"), (9, 16, "sh"),
            (6, 17, "mid"), (7, 17, "warm"), (8, 17, "sh"),
            (4, 18, "hi"), (5, 18, "spec"), (6, 18, "mid"), (7, 18, "sh"),
            (3, 17, "spec"), (4, 17, "hi"), (5, 17, "warm"),
            (2, 16, "hi"), (3, 16, "warm"), (4, 16, "sh"),
            (2, 15, "spec"), (3, 15, "mid"),
            (5, 19, "warm"), (6, 19, "sh"), (5, 20, "edge"),
        ],
        drool_pts=[(1, 17), (3, 19)],
    )
    frames.append(f4)

    # f5 (`rep_frame=5` HERO POSE): Iconic gaping elven_journey Mimic with teeth, glowing eyes & lashing tongue!
    f5 = Canvas(16, 32)
    _draw_open_mimic_frame(
        f5,
        lid_top=4,
        maw_top=8,
        box_top=21,
        box_bot=29,
        fang_len=3,
        eye_y=13,
        tongue_pts=[
            (6, 16, "sh"), (7, 16, "mid"), (8, 16, "warm"), (9, 16, "sh"),
            (6, 17, "hi"), (7, 17, "sh"), (8, 17, "mid"), (9, 17, "warm"),
            (6, 18, "spec"), (7, 18, "hi"), (8, 18, "sh"), (9, 18, "warm"), (10, 18, "mid"),
            (7, 19, "hi"), (8, 19, "warm"), (9, 19, "sh"), (10, 19, "hi"), (11, 19, "mid"),
            (7, 20, "edge"), (8, 20, "mid"), (9, 20, "hi"), (10, 20, "spec"), (11, 20, "warm"), (12, 20, "sh"),
            (8, 21, "edge"), (9, 21, "mid"), (10, 21, "hi"), (11, 21, "spec"), (12, 21, "mid"),
            (9, 22, "sh"), (10, 22, "warm"), (11, 22, "hi"), (12, 22, "mid"), (13, 22, "edge"),
            (10, 23, "edge"), (11, 23, "warm"), (12, 23, "hi"), (13, 23, "sh"),
            (11, 24, "mid"), (12, 24, "spec"), (12, 25, "warm"), (11, 25, "edge"),
        ],
        drool_pts=[(13, 25), (13, 27), (6, 21)],
    )
    frames.append(f5)

    # f6: Tongue whips high-right
    f6 = Canvas(16, 32)
    _draw_open_mimic_frame(
        f6,
        lid_top=4,
        maw_top=8,
        box_top=21,
        box_bot=29,
        fang_len=3,
        eye_y=13,
        tongue_pts=[
            (6, 16, "sh"), (7, 16, "mid"), (8, 16, "warm"),
            (7, 17, "hi"), (8, 17, "mid"), (9, 17, "warm"), (10, 17, "sh"),
            (8, 18, "mid"), (9, 18, "hi"), (10, 18, "spec"), (11, 18, "mid"),
            (10, 17, "hi"), (11, 17, "warm"), (12, 17, "mid"),
            (11, 16, "spec"), (12, 16, "hi"), (13, 16, "sh"),
            (12, 15, "hi"), (13, 15, "warm"), (14, 14, "spec"),
            (9, 19, "sh"), (10, 19, "edge"),
        ],
        drool_pts=[(14, 16), (15, 15)],
    )
    frames.append(f6)

    # f7: Tongue coils back before snap
    f7 = Canvas(16, 32)
    _draw_open_mimic_frame(
        f7,
        lid_top=6,
        maw_top=11,
        box_top=20,
        box_bot=29,
        fang_len=3,
        eye_y=15,
        tongue_pts=[
            (6, 16, "hi"), (7, 16, "spec"), (8, 16, "warm"), (9, 16, "sh"),
            (5, 17, "hi"), (6, 17, "warm"), (7, 17, "sh"), (8, 17, "mid"), (9, 17, "edge"),
            (6, 18, "mid"), (7, 18, "hi"), (8, 18, "warm"),
            (7, 19, "spec"), (8, 19, "sh"),
        ],
        drool_pts=[(7, 21)],
    )
    frames.append(f7)

    # f8: Violent chomp shut with impact squash & sparks
    f8 = Canvas(16, 32)
    draw_ground_shadow(f8, 8.0, 29.3, 7.6, 2.3, outer=rc("pavement", 1), inner=rc("darkwood", 0))
    _draw_mimic_base_box(f8, 21, 30)
    _draw_closed_barrel_lid(f8, 14, 20)
    for fx in (3, 5, 10, 12):
        f8.px(fx, 20, rc("white", 6))
        f8.px(fx + 1, 21, rc("cream", 5))
    f8.px(8, 20, rc("pink", 4))
    f8.px(0, 19, rc("white", 6))
    f8.px(0, 21, rc("yellow", 5))
    f8.px(15, 19, rc("white", 6))
    f8.px(15, 21, rc("yellow", 5))
    frames.append(f8)

    # f9: Rebound hop upward
    f9 = Canvas(16, 32)
    draw_ground_shadow(f9, 8.0, 29.0, 6.8, 2.0, outer=rc("pavement", 1), inner=rc("darkwood", 0))
    _draw_mimic_base_box(f9, 19, 28)
    _draw_closed_barrel_lid(f9, 12, 18)
    f9.px(4, 18, rc("cream", 5))
    f9.px(11, 18, rc("cream", 5))
    frames.append(f9)

    # f10: Settles back
    f10 = Canvas(16, 32)
    draw_ground_shadow(f10, 8.0, 29.0, 7.2, 2.2, outer=rc("pavement", 1), inner=rc("darkwood", 0))
    _draw_mimic_base_box(f10, 20, 29)
    _draw_closed_barrel_lid(f10, 13, 19)
    f10.px(5, 19, rc("maple", 1))
    f10.px(10, 19, rc("maple", 1))
    frames.append(f10)

    # f11: Innocently still
    f11 = Canvas(16, 32)
    draw_ground_shadow(f11, 8.0, 29.0, 7.2, 2.2, outer=rc("pavement", 1), inner=rc("darkwood", 0))
    _draw_mimic_base_box(f11, 20, 29)
    _draw_closed_barrel_lid(f11, 13, 19)
    frames.append(f11)

    save_png_kit("bd-v4-mimic-chest", frames, rep_frame=5)


# ==============================================================================
# 6. `bd-v4-rune-seal` (32x32, 12 frames, land)
# ==============================================================================


def _draw_iron_link(cv: Canvas, cx: int, cy: int, bright: bool = True) -> None:
    """Stamp a crisp 3x2 heavy forged iron chain link (`steel[0..5]`)."""
    cv.rect(cx - 1, cy, cx + 1, cy + 1, rc("steel", 0))
    cv.px(cx - 1, cy, rc("steel", 5 if bright else 4))
    cv.px(cx, cy, rc("steel", 4 if bright else 3))
    cv.px(cx + 1, cy, rc("steel", 2))
    cv.px(cx - 1, cy + 1, rc("steel", 2))


def build_rune_seal() -> None:
    """Ancient demon-sealing boulder bound in iron chains (`steel[0..5]`) & weathered
    talisman stone slabs, mossy base, deeply carved geometric seal runes on its broad
    3/4 slanted front-top face pulsing sequentially from dormant carved stone to blazing
    `teal[4..5]` + `yellow[4..5]` across 12 frames."""
    base = Canvas(32, 32)

    # 1) Ancient cracked talisman stone plinth slabs (`x=2..29, y=23..30`)
    _fill_faceted_poly(
        base,
        [(2, 26), (8, 23), (24, 23), (30, 26), (28, 30), (4, 30)],
        [rc("flagstone", 1), rc("flagstone", 2), rc("stone", 3), rc("flagstone", 4)],
        seed=601,
    )
    base.hline(5, 26, 24, rc("stone", 4))
    base.hline(4, 27, 29, rc("stone", 1))
    base.line(11, 24, 10, 29, rc("stone", 0))
    base.line(21, 24, 22, 29, rc("stone", 0))

    # 2) Massive ancient sealing boulder with broad 3/4 slanted front-top face
    _fill_faceted_poly(
        base,
        [(5, 10), (10, 3), (21, 3), (26, 9), (27, 23), (24, 27), (8, 27), (4, 22)],
        [rc("ibushi", 1), rc("ibushi", 2), rc("stone", 2), rc("ibushi", 3)],
        seed=607,
    )
    _fill_faceted_poly(
        base,
        [(7, 8), (10, 3), (21, 3), (24, 8), (19, 10), (11, 10)],
        [rc("stone", 4), rc("ibushi", 5), rc("stone", 5), rc("stone", 6)],
        seed=613,
    )
    _fill_faceted_poly(
        base,
        [(8, 9), (12, 7), (20, 7), (23, 10), (22, 23), (19, 25), (12, 25), (9, 22)],
        [rc("ibushi", 3), rc("stone", 3), rc("ibushi", 4), rc("stone", 4)],
        seed=617,
    )
    _fill_faceted_poly(
        base,
        [(23, 10), (26, 9), (27, 23), (24, 26), (22, 22)],
        [rc("ibushi", 0), rc("ibushi", 1), rc("kuro", 2)],
        seed=619,
    )

    base.line(9, 8, 12, 7, rc("stone", 5))
    base.line(12, 7, 20, 7, rc("stone", 6))
    base.line(8, 9, 9, 22, rc("stone", 5))
    base.line(23, 10, 22, 23, rc("ibushi", 1))

    _outline_region(base, rc("ibushi", 0), sunlit_contour=rc("stone", 1), cx=16.0, cy=16.0)

    # 3) Weathered stone/parchment ward talismans pinned on left & right flanks
    base.rect(5, 15, 7, 20, rc("cream", 4))
    base.vline(5, 15, 20, rc("cream", 5))
    base.vline(7, 15, 20, rc("cream", 2))
    base.px(6, 16, rc("red", 3))
    base.px(6, 18, rc("red", 2))
    base.px(6, 19, rc("red", 3))

    base.rect(24, 15, 26, 20, rc("cream", 2))
    base.vline(24, 15, 20, rc("cream", 3))
    base.px(25, 16, rc("maple", 3))
    base.px(25, 18, rc("maple", 2))

    # 4) Heavy forged iron chains binding shoulders, upper collar & lower waist to plinth spikes
    chain_links = [
        # Upper-shoulder horizontal binding chain
        (9, 5, True), (12, 6, True), (15, 6, True), (18, 6, True), (21, 5, False),
        # Left diagonal/side chain down to iron anchor stake
        (7, 8, True), (6, 11, True), (6, 13, True), (6, 21, True), (5, 23, True),
        # Right diagonal/side chain down to iron anchor stake
        (24, 8, False), (25, 11, False), (25, 13, False), (25, 21, False), (26, 23, False),
        # Lower base binding chain across the foot of the monolith (`y=24`)
        (9, 24, True), (13, 25, True), (18, 25, False), (22, 24, False),
    ]
    for lx, ly, lb in chain_links:
        _draw_iron_link(base, lx, ly, bright=lb)

    # Iron anchor spikes driven into plinth corners
    for ax in (4, 26):
        base.rect(ax, 24, ax + 1, 27, rc("steel", 1))
        base.px(ax, 24, rc("steel", 5))
        base.px(ax, 25, rc("steel", 3))
        base.px(ax + 1, 27, rc("steel", 0))

    # Creeping forest moss around plinth
    _add_moss_base(base, [(7, 26, 2), (15, 27, 2), (21, 26, 2), (28, 27, 1), (4, 22, 1)], seed=631)
    draw_ground_shadow(base, 16.0, 28.2, 15.0, 3.2, outer=rc("pavement", 1), inner=rc("ibushi", 0))

    # 5) Deeply carved geometric seal runes on slanted face (`x=10..21, y=9..23`)
    rune_outer: list[tuple[int, int]] = [
        (14, 9), (15, 9), (16, 9), (17, 9),
        (12, 10), (19, 10),
        (11, 12), (20, 12),
        (10, 14), (10, 16), (10, 18),
        (21, 14), (21, 16), (21, 18),
        (11, 20), (20, 20),
        (12, 22), (19, 22),
        (14, 23), (15, 23), (16, 23), (17, 23),
    ]
    rune_cardinal: list[tuple[int, int]] = [
        (15, 11), (16, 11), (14, 12), (17, 12),
        (15, 21), (16, 21), (14, 20), (17, 20),
        (12, 15), (12, 17), (13, 16),
        (19, 15), (19, 17), (18, 16),
    ]
    rune_core: list[tuple[int, int]] = [
        (15, 14), (16, 14),
        (14, 15), (17, 15),
        (14, 17), (17, 17),
        (15, 18), (16, 18),
        (15, 16), (16, 16),
    ]

    # Clean dormant carved stone grooves (`ibushi[1]` without noisy horizontal striping)
    all_rune_set = set(rune_outer + rune_cardinal + rune_core)
    for rx, ry in all_rune_set:
        base.px(rx, ry, rc("ibushi", 1))
    # Subtle sunlit bottom chisel catchlights only under horizontal top/bottom bars
    for rx, ry in ((14, 10), (15, 10), (16, 10), (17, 10), (15, 19), (16, 19)):
        base.px(rx, ry, rc("stone", 5))

    # 6) 12-frame sequential arcane pulse (peaks on `f2..f3` so canonical `rep=f2` blazes with teal+gold!)
    seq_outer    = [2, 3, 4, 3, 2, 1, 1, 0, 0, 0, 1, 1]
    seq_cardinal = [1, 3, 4, 4, 3, 2, 1, 0, 0, 0, 0, 1]
    seq_core     = [1, 2, 4, 4, 4, 3, 2, 1, 0, 0, 0, 0]

    def _rune_color(level: int, is_core: bool = False) -> Color | None:
        if level <= 0:
            return None
        if level == 1:
            return rc("teal", 2)
        if level == 2:
            return rc("teal", 4)
        if level == 3:
            return rc("yellow", 4) if is_core else rc("teal", 5)
        return rc("yellow", 5) if is_core else rc("teal", 5)

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        lo, lc, lcore = seq_outer[f], seq_cardinal[f], seq_core[f]

        if lcore >= 3:
            for rx, ry in rune_core:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = rx + dx, ry + dy
                    if (nx, ny) not in all_rune_set and cv.get(nx, ny)[3] != 0:
                        cv.px(nx, ny, rc("teal", 3))

        c_out = _rune_color(lo, is_core=False)
        if c_out is not None:
            for idx_r, (rx, ry) in enumerate(rune_outer):
                chase = (idx_r + f * 2) % len(rune_outer)
                if lo >= 3 and chase < 5:
                    cv.px(rx, ry, rc("yellow", 5) if chase < 2 else rc("yellow", 4))
                else:
                    cv.px(rx, ry, c_out)

        c_card = _rune_color(lc, is_core=False)
        if c_card is not None:
            for rx, ry in rune_cardinal:
                cv.px(rx, ry, rc("yellow", 4) if (lc == 4 and (rx + ry + f) % 2 == 0) else c_card)

        c_core = _rune_color(lcore, is_core=True)
        if c_core is not None:
            for rx, ry in rune_core:
                if (rx, ry) in ((15, 16), (16, 16)) and lcore >= 3:
                    cv.px(rx, ry, rc("white", 6) if lcore == 4 else rc("yellow", 5))
                else:
                    cv.px(rx, ry, c_core)

        if f in (1, 2, 3, 4, 5):
            strength = 2 if f in (2, 3) else 1
            draw_sparkle(cv, 15, 16, strength, core=rc("white", 6), arm=rc("teal", 5))
            mote_y1 = 7 - (f - 1)
            mote_y2 = 9 - (f - 1)
            cv.px(11, mote_y1, rc("teal", 5) if f < 4 else rc("teal", 3))
            cv.px(20, mote_y2, rc("yellow", 5) if f < 4 else rc("teal", 4))

        frames.append(cv)

    save_png_kit("bd-v4-rune-seal", frames)


# ==============================================================================
# Entrypoint
# ==============================================================================


def build_all() -> None:
    build_vein_gold()
    build_vein_sapphire()
    build_vein_ruby()
    build_gem_hoard()
    build_mimic_chest()
    build_rune_seal()


if __name__ == "__main__":
    build_all()
