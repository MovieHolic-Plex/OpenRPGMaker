#!/usr/bin/env python3
"""wf03_b13 generator: wild_frontier living forest ecosystem groves (2 sprites).

Targets (Derek Yu v3.1 + OPRN v5 1-shot mode, locked fable-city.json palette):
  - wf-w03-grove-akkala-autumn  (96x64, 6x4 tiles, formClass=A, decal=False)
  - wf-w03-grove-hebra-snowpine (80x64, 5x4 tiles, formClass=A, decal=False)
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_tuft(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    t_hi: int,
    t_mid: int,
    t_lo: int,
    *,
    under_t: int | None = None,
) -> None:
    """Crisp stepped 3-6px foliage tuft cluster lit from 45-deg top-left (strict sel-out)."""
    w, h = max(3, int(w)), max(3, int(h))
    c.R(x + 1, y, max(2, w - 2), 1, mat, t_hi)
    c.R(x, y + 1, w, max(1, h - 2), mat, t_mid)
    c.R(x, y + 1, max(2, (w * 3) // 5), max(1, h // 2), mat, t_hi)
    sh_w = max(2, w // 2)
    c.R(x + w - sh_w, y + h - 2, sh_w, 1, mat, t_lo)
    c.R(x + 1, y + h - 1, max(2, w - 2), 1, mat, t_lo)
    if under_t is not None:
        uw = max(2, w - 3)
        c.R(x + w - uw - 1, y + h - 1, uw, 1, mat, under_t)


def paint_canopy_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rw: int,
    rh: int,
    *,
    mat_hi: str,
    hi_tones: tuple[int, int],
    mat_mid: str,
    mid_tones: tuple[int, int],
    mat_sh: str,
    sh_tones: tuple[int, int],
    style: str = "maple",
) -> None:
    """Sculpt a 3D multi-tuft foliage lobe from stepped horizontal bough shelves."""
    tiers = (
        (cx - rw + 4, cy - rh + 2, rw * 2 - 7, max(3, rh // 2)),
        (cx - rw + 1, cy - rh // 2 + 1, rw * 2 - 2, max(4, rh - 1)),
        (cx - rw + 3, cy + rh // 3 - 1, rw * 2 - 5, max(3, rh // 2 + 1)),
    )
    for tx, ty, tw, th in tiers:
        c.R(tx, ty, tw, th, mat_mid, mid_tones[0])
        c.R(tx + 2, ty + th - 2, max(2, tw - 2), 2, mat_sh, sh_tones[1])
        c.R(tx + max(3, tw // 3), ty + th - 1, max(2, tw - max(3, tw // 3)), 1, mat_sh, sh_tones[0])

    step_y = 3 if rh <= 8 else 4
    row_idx = 0
    for ty in range(cy - rh, cy + rh - 2, step_y):
        rel_y = (ty - cy) / float(max(1, rh))
        bulge = 1.0 - 0.55 * (rel_y * rel_y)
        if style == "maple" and row_idx % 2 == 1:
            bulge = min(1.08, bulge + 0.16)
        half_w = max(4, int(round(rw * bulge)))
        x_start = cx - half_w + ((row_idx % 2) * 2 - 1)
        x_end = cx + half_w - ((row_idx + 1) % 2)
        tuft_w = 6 if style == "maple" else 5
        tuft_h = 3 if style == "maple" else 4
        tx, col_idx = x_start, 0
        while tx + 3 <= x_end:
            w_cur = min(tuft_w, x_end - tx + 1)
            jy = ty + ((col_idx + row_idx) % 2)
            rel_x = ((tx + w_cur * 0.5) - cx) / float(max(1, rw))
            plane = -0.65 * rel_x - 0.80 * rel_y
            if plane >= 0.34:
                draw_tuft(c, tx, jy, w_cur, tuft_h, mat_hi, hi_tones[1], hi_tones[0], mid_tones[1])
            elif plane >= -0.08:
                draw_tuft(c, tx, jy, w_cur, tuft_h, mat_mid, mid_tones[1], mid_tones[0], sh_tones[1])
            else:
                draw_tuft(
                    c, tx, jy, w_cur, tuft_h, mat_sh,
                    mid_tones[0], sh_tones[1], sh_tones[0], under_t=sh_tones[0],
                )
            if rel_y < -0.25 and rel_x < 0.25:
                c.R(tx + 1, jy, max(2, w_cur - 2), 1, mat_hi, hi_tones[1])
            tx += tuft_w - 1
            col_idx += 1
        row_idx += 1


def draw_hardwood_trunk(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    y_bot: int,
    w: int,
    mat: str,
    *,
    flare: int = 3,
    lean: int = 0,
) -> None:
    """Chunky 3/4 hardwood trunk with lit left bark, shaded right bark, crevices & flaring roots."""
    h = max(2, y_bot - y_top)
    for dy in range(h):
        y = y_top + dy
        t_frac = dy / float(max(1, h - 1))
        shift_x = int(round(lean * (1.0 - t_frac)))
        extra = int(round(flare * max(0.0, (t_frac - 0.62) / 0.38)))
        x0, cur_w = cx - w // 2 - extra + shift_x, w + extra * 2
        c.R(x0, y, cur_w, 1, mat, 3)
        c.R(x0, y, max(2, cur_w // 3), 1, mat, 4)
        if dy > 2:
            c.P(x0, y, mat, 5 if dy % 5 < 3 else 4)
        sh_w = max(2, cur_w // 3)
        c.R(x0 + cur_w - sh_w, y, sh_w, 1, mat, 2)
        c.R(x0 + cur_w - 2, y, 2, 1, mat, 1)
    c.R(cx - w // 2 + lean, y_top, w, min(3, h), mat, 1)
    if h >= 10:
        c.R(cx - 1, y_top + 4, 2, 3, mat, 1)
        c.R(cx + 1, y_top + 8, 2, 3, mat, 0)
    c.R(cx - w // 2 - flare - 2, y_bot - 2, 4, 2, mat, 4)
    c.R(cx - w // 2 - flare - 2, y_bot, 4, 1, mat, 1)
    c.R(cx - 1, y_bot - 1, 3, 2, mat, 3)
    c.R(cx + w // 2 + flare - 2, y_bot - 2, 4, 2, mat, 2)
    c.R(cx + w // 2 + flare - 2, y_bot, 4, 1, mat, 0)


def draw_birch_trunk(c: MaterialCanvas, cx: int, y_top: int, y_bot: int, w: int) -> None:
    """Chalk-white 3/4 birch trunk with 2-3px dark lenticel bands & shaded stone right side."""
    h = max(2, y_bot - y_top)
    for dy in range(h):
        y = y_top + dy
        flare = 2 if dy >= h - 3 else (1 if dy >= h - 6 else 0)
        x0, cw = cx - w // 2 - (flare // 2), w + flare
        c.R(x0, y, cw, 1, "white", 5)
        c.R(x0, y, max(2, cw // 2), 1, "white", 6)
        c.R(x0 + cw - 2, y, 2, 1, "stone", 3)
        c.P(x0 + cw - 1, y, "stone", 1)
    c.R(cx - w // 2, y_top, w, 3, "stone", 2)
    c.R(cx - w // 2 - 1, y_bot - 2, w + 2, 2, "wood", 2)
    c.R(cx - w // 2 - 2, y_bot - 1, 3, 2, "wood", 3)
    c.R(cx + w // 2, y_bot - 1, 3, 2, "wood", 1)
    for ly, dx, lw in ((4, 0, 2), (8, 1, 3), (12, -1, 2), (16, 1, 2), (20, 0, 3)):
        if y_top + ly < y_bot - 3:
            c.R(cx - w // 2 + 1 + dx, y_top + ly, min(lw, w - 1), 1, "darkwood", 2)
    for k in range(5):
        c.R(cx - w // 2 - 2 - k, y_top + 4 - k // 2, 3, 2, "white", 5)
        c.R(cx - w // 2 - 2 - k, y_top + 6 - k // 2, 3, 1, "stone", 2)


def draw_crag_boulder_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    rock_mat: str = "stone",
    cap_mat: str | None = None,
    cap_tones: tuple[int, int, int] = (5, 3, 1),
    lip_mat: str | None = None,
) -> None:
    """Organic tapered craggy 3/4 boulder with 40% top plane, sloped shoulders & cap cushion."""
    top_h = max(4, (h * 2) // 5)
    split = max(4, (w * 5) // 9)
    # Tapered row-by-row craggy silhouette (avoids rectangular masonry-box look)
    for dy in range(h):
        py = y + dy
        if dy == 0:
            inset_l, inset_r = 4, 5
        elif dy == 1:
            inset_l, inset_r = 2, 3
        elif dy < top_h:
            inset_l, inset_r = 1, 2
        elif dy == h - 1:
            inset_l, inset_r = 2, 2
        else:
            inset_l, inset_r = (0 if dy > top_h + 1 else 1), (0 if dy > top_h else 1)
        rx0 = x + inset_l
        rw = max(4, w - inset_l - inset_r)
        if dy < top_h:
            c.R(rx0, py, rw, 1, rock_mat, 4)
            c.R(rx0, py, max(2, (rw * 3) // 5), 1, rock_mat, 5)
        else:
            l_w = max(2, split - inset_l)
            c.R(rx0, py, rw, 1, rock_mat, 2)
            c.R(rx0, py, min(rw, l_w), 1, rock_mat, 3)
            c.R(rx0 + rw - 3, py, min(3, rw), 1, rock_mat, 1)
            if dy == h - 1:
                c.R(rx0 + 1, py, max(2, rw - 2), 1, rock_mat, 0)
    # Crisp 3/4 bevel + under-lip shadow + faceted rock planes
    c.R(x + 2, y + top_h - 1, max(3, w - 5), 1, rock_mat, 5)
    c.R(x + 1, y + top_h, max(3, w - 3), 1, rock_mat, 1)
    c.R(x + 2, y + top_h + 2, max(3, split - 4), 2, rock_mat, 4)
    c.R(x + split + 1, y + top_h + 2, max(2, w - split - 4), 2, rock_mat, 0)

    if cap_mat is not None:
        t_hi, t_mid, t_lo = cap_tones
        sh_mat = lip_mat or cap_mat
        for dy in range(top_h + 1):
            inset_l = 4 if dy == 0 else (2 if dy in (1, top_h) else 1)
            inset_r = 5 if dy == 0 else (3 if dy == 1 else 2)
            cx0, cw = x + inset_l, max(3, w - inset_l - inset_r)
            c.R(cx0, y + dy, cw, 1, cap_mat, t_mid)
            if dy < top_h - 1:
                c.R(cx0, y + dy, max(2, (cw * 3) // 5), 1, cap_mat, t_hi)
            c.R(cx0 + cw - max(2, cw // 3), y + dy, max(2, cw // 3), 1, sh_mat, t_lo)
        # Stepped 2-4px hanging moss/snow fingers over front rock lip
        c.R(x + 3, y + top_h, 4, 2, cap_mat, t_mid)
        c.R(x + split - 1, y + top_h, 3, 2, sh_mat, t_lo)


def build_akkala_autumn(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-grove-akkala-autumn (96x64): crimson maples, golden ginkgos & white birch stand."""
    c = MaterialCanvas(96, 64, ramps)

    # Back Layer: Tall Golden Ginkgo (x=42, base y=53) & Slender White Birch (x=73, base y=54)
    draw_birch_trunk(c, cx=42, y_top=25, y_bot=53, w=5)
    draw_birch_trunk(c, cx=73, y_top=26, y_bot=54, w=5)

    # Golden ginkgo multi-lobed fan crown (3 overlapping lobes, y=2..31)
    paint_canopy_lobe(
        c, 33, 18, 13, 8, mat_hi="yellow", hi_tones=(4, 5),
        mat_mid="yellow", mid_tones=(2, 3), mat_sh="orange", sh_tones=(1, 2), style="ginkgo",
    )
    paint_canopy_lobe(
        c, 49, 17, 12, 8, mat_hi="yellow", hi_tones=(4, 5),
        mat_mid="orange", mid_tones=(3, 4), mat_sh="orange", sh_tones=(1, 2), style="ginkgo",
    )
    paint_canopy_lobe(
        c, 41, 10, 12, 8, mat_hi="yellow", hi_tones=(4, 5),
        mat_mid="yellow", mid_tones=(3, 4), mat_sh="yellow", sh_tones=(1, 2), style="ginkgo",
    )

    # Right white-birch luminous gold-amber autumn crown (2 overlapping lobes, y=7..33)
    paint_canopy_lobe(
        c, 78, 22, 13, 8, mat_hi="yellow", hi_tones=(4, 5),
        mat_mid="orange", mid_tones=(3, 4), mat_sh="orange", sh_tones=(1, 2), style="ginkgo",
    )
    paint_canopy_lobe(
        c, 71, 14, 12, 7, mat_hi="yellow", hi_tones=(4, 5),
        mat_mid="yellow", mid_tones=(3, 4), mat_sh="yellow", sh_tones=(1, 2), style="ginkgo",
    )

    # Mid-Foreground Left: Dominant Akkala Crimson Maple (x=22, base y=59)
    draw_hardwood_trunk(c, cx=22, y_top=33, y_bot=59, w=6, mat="wood", flare=4, lean=-1)
    for k in range(5):
        c.R(16 - k, 36 - k // 2, 3, 2, "wood", 4)
        c.R(16 - k, 38 - k // 2, 3, 1, "wood", 1)
        c.R(25 + k, 37 - k // 2, 3, 2, "wood", 2)

    paint_canopy_lobe(
        c, 15, 30, 13, 8, mat_hi="orange", hi_tones=(4, 5),
        mat_mid="red", mid_tones=(3, 4), mat_sh="maple", sh_tones=(1, 2), style="maple",
    )
    paint_canopy_lobe(
        c, 30, 31, 13, 8, mat_hi="red", hi_tones=(4, 5),
        mat_mid="maple", mid_tones=(3, 4), mat_sh="maple", sh_tones=(0, 1), style="maple",
    )
    paint_canopy_lobe(
        c, 22, 21, 14, 8, mat_hi="orange", hi_tones=(4, 5),
        mat_mid="red", mid_tones=(3, 4), mat_sh="maple", sh_tones=(1, 2), style="maple",
    )

    # Foreground Center-Right: Scarlet Flame Maple (x=56, base y=60)
    draw_hardwood_trunk(c, cx=56, y_top=39, y_bot=60, w=5, mat="cha", flare=3, lean=1)
    paint_canopy_lobe(
        c, 63, 35, 12, 7, mat_hi="red", hi_tones=(4, 5),
        mat_mid="maple", mid_tones=(3, 4), mat_sh="maple", sh_tones=(0, 1), style="maple",
    )
    paint_canopy_lobe(
        c, 53, 29, 13, 8, mat_hi="orange", hi_tones=(4, 5),
        mat_mid="red", mid_tones=(3, 4), mat_sh="maple", sh_tones=(1, 2), style="maple",
    )

    # Fallen 3/4 birch log (x=32..48, y=52..59) with 3/4 cut wood end-grain face & moss tuft
    c.R(34, 53, 14, 2, "white", 5)
    c.R(34, 55, 14, 2, "stone", 3)
    c.R(34, 57, 14, 2, "stone", 1)
    c.R(38, 54, 3, 1, "darkwood", 2)
    c.R(44, 55, 2, 1, "darkwood", 2)
    c.R(32, 53, 4, 5, "cream", 4)
    c.R(32, 53, 3, 3, "cream", 5)
    c.R(33, 55, 2, 2, "cedar", 3)
    c.R(32, 58, 4, 1, "wood", 1)
    c.R(40, 52, 5, 2, "moss", 4)
    c.R(41, 52, 3, 1, "moss", 5)

    # Craggy mossy 3/4 granite boulder (x=71..91, y=47..60) with fallen red/gold leaf clusters
    draw_crag_boulder_34(c, 71, 47, 20, 13, rock_mat="stone", cap_mat="moss", cap_tones=(4, 3, 1))
    c.R(76, 49, 4, 2, "red", 4)
    c.R(82, 50, 3, 2, "yellow", 4)

    for lx, ly, lmat, lt in (
        (11, 58, "red", 4), (15, 60, "orange", 4), (26, 59, "maple", 4),
        (48, 59, "yellow", 4), (61, 59, "red", 3), (67, 56, "yellow", 4),
    ):
        c.R(lx, ly, 3, 2, lmat, lt)
        c.R(lx + 1, ly + 1, 2, 1, lmat, max(1, lt - 1))

    c.foot_shadow(13, 59, 20, h=2, mat="ink", t=0)
    c.foot_shadow(32, 58, 17, h=2, mat="ink", t=0)
    c.foot_shadow(38, 53, 10, h=2, mat="ink", t=1)
    c.foot_shadow(49, 60, 16, h=2, mat="ink", t=0)
    c.foot_shadow(68, 54, 11, h=2, mat="ink", t=1)
    c.foot_shadow(72, 60, 18, h=2, mat="ink", t=0)
    return c


def paint_snow_pine(
    c: MaterialCanvas,
    cx: int,
    y_apex: int,
    y_base: int,
    max_half_w: int,
    *,
    tiers: int = 4,
    trunk_w: int = 4,
) -> None:
    """Sculpt a 3/4 alpine snow-laden pine (matches wild_frontier pine-tree-snow anchor)."""
    trunk_top = y_base - max(6, (y_base - y_apex) // 5)
    draw_hardwood_trunk(c, cx=cx, y_top=trunk_top, y_bot=y_base, w=trunk_w, mat="wood", flare=2)
    c.R(cx - trunk_w // 2 - 3, y_base - 3, trunk_w + 3, 2, "white", 5)
    c.R(cx - trunk_w // 2 - 2, y_base - 1, trunk_w + 4, 1, "coolwhite", 3)

    span_h = trunk_top + 2 - y_apex
    tier_step = max(5, span_h // tiers)

    for idx in range(tiers - 1, -1, -1):
        t_top = y_apex if idx == 0 else y_apex + idx * tier_step - 2
        t_bot = min(trunk_top + 2, y_apex + (idx + 1) * tier_step + 3)
        th = max(6, t_bot - t_top)
        hw_top = 1 if idx == 0 else max(3, int(round(max_half_w * (idx * 0.60) / tiers)))
        hw_bot = max(hw_top + 4, int(round(max_half_w * ((idx + 1.05) / tiers))))

        for dy in range(th):
            y = t_top + dy
            frac = dy / float(max(1, th - 1))
            hw = max(1, int(round(hw_top + (hw_bot - hw_top) * frac)))
            if dy >= th - 2:
                hw = max(3, hw - (dy - (th - 3)) * 2)
            x0, rw = cx - hw, hw * 2
            c.R(x0, y, rw, 1, "green", 1)
            c.R(x0, y, max(2, (rw * 2) // 5), 1, "green", 2)
            if dy < th - 2 and rw >= 4:
                c.R(x0, y, max(2, rw // 4), 1, "foliage", 3)
            if hw >= 2:
                c.R(cx + max(1, hw // 4), y, max(1, hw - max(1, hw // 4)), 1, "teal", 1)
                c.R(cx + max(1, hw // 2), y, max(1, hw - max(1, hw // 2)), 1, "teal", 0)

        for nx in range(cx - hw_bot + 2, cx + hw_bot - 3, 5):
            c.R(nx, t_bot - 2, 3, 3, "green" if nx < cx else "teal", 2 if nx < cx - 2 else (1 if nx < cx + 2 else 0))

        snow_h = max(4, (th * 3) // 5)
        for dy in range(snow_h):
            y = t_top + dy
            frac = dy / float(max(1, th - 1))
            hw = max(1, int(round(hw_top + (hw_bot - hw_top) * frac)))
            x0, rw = cx - hw, hw * 2
            c.R(x0, y, rw, 1, "coolwhite", 4)
            c.R(x0, y, max(1, (rw * 3) // 5), 1, "white", 5)
            if dy <= snow_h // 2:
                c.R(x0, y, max(1, (rw * 2) // 5), 1, "white", 6)
            if rw >= 4:
                sh_w = max(2, rw // 3)
                c.R(x0 + rw - sh_w, y, sh_w, 1, "coolwhite", 2)
            if rw >= 8:
                c.R(x0 + rw - 2, y, 2, 1, "tile", 3)

        lip_y = t_top + snow_h
        for f_i, fx in enumerate(range(cx - hw_bot + 2, cx + hw_bot - 3, 4)):
            fw, fh = (3 if f_i % 2 == 0 else 2), 2 + (f_i % 2)
            if fx + fw <= cx:
                c.R(fx, lip_y - 1, fw, fh, "white", 5)
                c.R(fx, lip_y + fh - 2, fw, 1, "coolwhite", 3)
            else:
                c.R(fx, lip_y - 1, fw, fh, "coolwhite", 3)
                c.R(fx, lip_y + fh - 2, fw, 1, "tile", 3)


def build_hebra_snowpine(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-grove-hebra-snowpine (80x64): 4 staggered 3/4 snow-laden alpine pines & frosted rocks."""
    c = MaterialCanvas(80, 64, ramps)

    # 4 staggered 3/4 alpine pines (back-center -> mid-right -> mid-left -> front-center-left)
    paint_snow_pine(c, cx=39, y_apex=2, y_base=52, max_half_w=14, tiers=4, trunk_w=4)
    paint_snow_pine(c, cx=61, y_apex=7, y_base=55, max_half_w=14, tiers=4, trunk_w=4)
    paint_snow_pine(c, cx=18, y_apex=9, y_base=57, max_half_w=14, tiers=4, trunk_w=5)
    paint_snow_pine(c, cx=35, y_apex=22, y_base=60, max_half_w=11, tiers=3, trunk_w=4)

    # Craggy frosted 3/4 alpine boulders (front-left & front-right outcrop + smaller toe rock)
    draw_crag_boulder_34(
        c, 3, 49, 15, 11, rock_mat="kawara",
        cap_mat="white", cap_tones=(6, 5, 2), lip_mat="coolwhite",
    )
    draw_crag_boulder_34(
        c, 52, 46, 22, 14, rock_mat="kawara",
        cap_mat="white", cap_tones=(6, 5, 2), lip_mat="coolwhite",
    )
    draw_crag_boulder_34(
        c, 45, 52, 11, 8, rock_mat="kawara",
        cap_mat="white", cap_tones=(6, 4, 2), lip_mat="coolwhite",
    )
    c.R(56, 55, 5, 2, "coolwhite", 3)

    c.foot_shadow(4, 60, 14, h=2, mat="kawara", t=0)
    c.foot_shadow(15, 57, 10, h=2, mat="ink", t=0)
    c.foot_shadow(29, 60, 14, h=2, mat="ink", t=0)
    c.foot_shadow(45, 60, 28, h=2, mat="ink", t=0)
    c.foot_shadow(58, 55, 11, h=2, mat="ink", t=1)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "wf-w03-grove-akkala-autumn.png": build_akkala_autumn,
        "wf-w03-grove-hebra-snowpine.png": build_hebra_snowpine,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        canvas.save(OUT_DIR / filename)
        print(f"Wrote {OUT_DIR / filename} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
