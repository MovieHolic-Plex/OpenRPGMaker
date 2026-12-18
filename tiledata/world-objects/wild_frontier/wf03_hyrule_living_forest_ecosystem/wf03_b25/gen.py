#!/usr/bin/env python3
"""Generator for wild_frontier wf03_b25 (4 forest shrub & flora sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
- Stepped multi-lobed 3D tuft volumes (no smooth radial blob() balloons)
- Directional selective outlining (sunlit top-left crowns stay bright/mid, zero #000000)
- Contiguous 2-6px pixel clusters (zero 1px salt-and-pepper noise)
- Grounded 2px opaque foot_shadow on solid shrubs; clean edge blend on walkable decals
"""
from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/fable-city.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_tuft(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a chunky >=2px rounded/stepped leaf tuft block (never 1px isolated speckle)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def sculpt_foliage_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    hi: tuple[str, int],
    mid_hi: tuple[str, int],
    mid: tuple[str, int],
    sh: tuple[str, int],
    deep: tuple[str, int],
    crown_lit: bool = True,
    crevice_top: bool = False,
) -> None:
    """Sculpt a stepped keyaki-style 3/4 foliage lobe from overlapping 2-4px leaf tufts."""
    if crevice_top:
        paint_tuft(c, cx - rx + 1, cy - ry - 1, max(3, rx * 2 - 2), 2, deep[0], deep[1])

    tiers = [
        (-ry, -rx + 2, rx * 2 - 4, 2),
        (-ry + 1, -rx + 1, rx * 2 - 2, 3),
        (-2, -rx, rx * 2, max(2, ry)),
        (1, -rx + 1, rx * 2 - 1, max(2, ry - 1)),
        (ry - 2, -rx + 2, max(3, rx * 2 - 4), 2),
    ]
    for dy, ox, tw, th in tiers:
        if tw >= 2 and th >= 2:
            paint_tuft(c, cx + ox, cy + dy, tw, th, sh[0], sh[1])

    # Jutting 2-3px leaf-tip projections around perimeter to break smooth ovals
    paint_tuft(c, cx - rx - 1, cy - 1, 3, 3, mid[0], mid[1] if crown_lit else sh[1])
    paint_tuft(c, cx + rx - 1, cy, 3, 2, sh[0], sh[1])
    paint_tuft(c, cx - 2, cy - ry - 1, 4, 2, mid_hi[0], mid_hi[1] if crown_lit else mid[1])
    paint_tuft(c, cx - rx + 2, cy + ry - 1, 3, 2, deep[0], deep[1])
    paint_tuft(c, cx + 1, cy + ry - 1, 3, 2, deep[0], deep[1])

    # Deep bottom-right overhang & midtone 3/4 body plane
    paint_tuft(c, cx - rx + 3, cy + ry - 2, max(3, rx * 2 - 4), 2, deep[0], deep[1])
    paint_tuft(c, cx + rx - 3, cy - 1, 3, max(2, ry), deep[0], deep[1])
    paint_tuft(c, cx - rx + 1, cy - ry + 1, max(3, rx * 2 - 3), max(2, ry), mid[0], mid[1])
    paint_tuft(c, cx - rx, cy - 2, max(3, rx + 2), max(2, ry - 1), mid[0], mid[1])

    if crown_lit:
        paint_tuft(c, cx - rx + 1, cy - ry, max(3, rx + 2), max(2, ry - 1), mid_hi[0], mid_hi[1])
        paint_tuft(c, cx - rx + 3, cy - ry + 2, max(2, rx), 2, mid_hi[0], mid_hi[1])
        paint_tuft(c, cx - rx + 2, cy - ry, max(2, rx - 1), max(2, ry // 2 + 1), hi[0], hi[1])
        paint_tuft(c, cx - 1, cy - ry + 1, 3, 2, hi[0], hi[1])
    else:
        paint_tuft(c, cx - rx + 1, cy - ry + 1, max(3, rx + 1), max(2, ry - 2), mid_hi[0], mid_hi[1])


def directional_selout(
    c: MaterialCanvas,
    *,
    top_min_tone: int = 2,
    skip_mats: tuple[str, ...] = ("ink",),
) -> None:
    """Apply selective outlining: keep top-left sunlit rims open, darken only bottom-right edges."""
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cx_mid, cy_mid = c.w * 0.50, c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skip_mats:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if dn_e or (rt_e and not up_e and y >= cy_mid - 2):
                c.P(x, y, mat, min(tone, 1 if y < c.h - 4 else 0))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))
            elif up_e or lf_e:
                n = c.ramp_len(mat)
                if mat in ("white", "coolwhite") and tone >= n - 2:
                    c.P(x, y, "coolwhite", 3)
                elif tone >= n - 1 and (x > cx_mid + 2 or y > cy_mid):
                    c.P(x, y, mat, max(top_min_tone, tone - 1))


def paint_shrub_trunk(c: MaterialCanvas) -> None:
    """Paint a sturdy 6px-wide gnarled woody shrub trunk & root flare (no split-leg gap)."""
    c.R(13, 23, 6, 6, "wood", 2)
    c.R(13, 24, 2, 5, "wood", 4)
    c.VL(15, 24, 5, "darkwood", 1)
    c.R(17, 24, 2, 5, "darkwood", 1)
    c.R(11, 27, 3, 2, "wood", 3)
    c.R(18, 27, 3, 2, "darkwood", 2)


def build_bush_autumn_gold(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-bush-autumn-gold (32x32, formClass=A, decal=False): 3/4 Akkala golden-orange shrub."""
    c = MaterialCanvas(32, 32, ramps)
    paint_shrub_trunk(c)

    lobes = [
        (21, 12, 6, 5, ("orange", 4), ("orange", 3), ("orange", 2), ("maple", 2), ("maple", 0), True, False),
        (10, 12, 6, 5, ("yellow", 5), ("yellow", 4), ("orange", 3), ("orange", 1), ("orange", 0), True, False),
        (22, 20, 6, 5, ("orange", 3), ("orange", 2), ("maple", 3), ("maple", 1), ("maple", 0), False, True),
        (9, 20, 6, 5, ("yellow", 4), ("orange", 4), ("orange", 3), ("orange", 1), ("maple", 1), True, True),
        (15, 21, 7, 5, ("orange", 4), ("orange", 3), ("orange", 2), ("maple", 2), ("maple", 0), False, True),
        (20, 16, 5, 4, ("orange", 4), ("orange", 3), ("orange", 2), ("maple", 2), ("maple", 0), True, True),
        (14, 10, 6, 5, ("yellow", 5), ("yellow", 4), ("orange", 4), ("orange", 2), ("orange", 1), True, False),
    ]
    for cx, cy, rx, ry, hi, mh, mid, sh, dp, lit, cr in lobes:
        sculpt_foliage_lobe(c, cx, cy, rx, ry, hi=hi, mid_hi=mh, mid=mid, sh=sh, deep=dp, crown_lit=lit, crevice_top=cr)

    paint_tuft(c, 11, 5, 4, 2, "yellow", 5)
    paint_tuft(c, 8, 7, 3, 2, "yellow", 5)
    paint_tuft(c, 15, 14, 4, 2, "maple", 1)
    paint_tuft(c, 11, 16, 5, 3, "orange", 3)
    paint_tuft(c, 12, 16, 3, 2, "yellow", 4)

    directional_selout(c, top_min_tone=3, skip_mats=("ink",))
    c.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    c.R(5, 28, 3, 2, "orange", 3)
    c.P(5, 28, "yellow", 4)
    c.R(24, 28, 3, 2, "maple", 3)
    c.P(24, 28, "orange", 3)
    return c


def paint_snow_cap(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, drips: tuple[int, ...]) -> None:
    """Sculpt a chunky 3/4 snow cap with flat lit top plane, cool-blue lip shadow, and 2px drips."""
    paint_tuft(c, x + 1, y, max(2, w - 2), top_h, "coolwhite", 4)
    paint_tuft(c, x, y + 1, w, max(2, top_h), "coolwhite", 4)
    paint_tuft(c, x + 1, y, max(2, (w * 2) // 3), max(2, top_h - 1), "white", 6)
    for dx in drips:
        if 0 <= dx <= w - 2:
            c.R(x + dx, y + top_h, 2, 2, "coolwhite", 3)
            c.P(x + dx, y + top_h, "coolwhite", 5)
            c.P(x + dx + 1, y + top_h + 1, "coolwhite", 1)
    for dx in range(w):
        px = x + dx
        bot = y + top_h + (1 if any(d <= dx <= d + 1 for d in drips) else 0)
        if c.get(px, bot) is not None:
            c.P(px, bot, "coolwhite", 2 if dx < w // 2 else 1)
        if c.on(px, bot + 1):
            c.P(px, bot + 1, "green", 0)


def paint_berry_trefoil(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint an organic trefoil cluster of three overlapping 2x2 crimson winter berries."""
    for bx, by, hi_t in ((x, y, 5), (x + 2, y + 1, 4), (x + 1, y + 2, 3)):
        c.R(bx, by, 2, 2, "red", 2)
        c.P(bx, by, "red", hi_t)
        c.P(bx + 1, by + 1, "red", 1)


def build_bush_snow_berry(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-bush-snow-berry (32x32, formClass=A, decal=False): evergreen bush w/ chunky snow & red berries."""
    c = MaterialCanvas(32, 32, ramps)
    paint_shrub_trunk(c)

    for cx, cy, rx, ry, lit, crev in (
        (10, 12, 6, 5, True, False),
        (21, 12, 6, 5, True, False),
        (8, 20, 6, 5, True, True),
        (22, 20, 6, 5, False, True),
        (15, 21, 7, 5, False, True),
        (15, 11, 6, 5, True, False),
    ):
        sculpt_foliage_lobe(
            c, cx, cy, rx, ry,
            hi=("green", 3), mid_hi=("green", 2), mid=("midori", 2),
            sh=("green", 1), deep=("green", 0), crown_lit=lit, crevice_top=crev,
        )

    paint_tuft(c, 13, 17, 4, 2, "green", 2)
    paint_snow_cap(c, 9, 4, 12, 4, drips=(2, 6, 9))
    paint_snow_cap(c, 5, 10, 7, 3, drips=(1, 4))
    paint_snow_cap(c, 19, 9, 8, 3, drips=(2, 5))
    paint_snow_cap(c, 4, 16, 7, 3, drips=(2,))
    paint_snow_cap(c, 21, 16, 7, 3, drips=(3,))

    for bx, by in ((9, 14), (15, 13), (20, 14), (11, 20), (18, 20)):
        paint_berry_trefoil(c, bx, by)

    directional_selout(c, top_min_tone=3, skip_mats=("ink", "red"))
    c.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    c.R(5, 27, 4, 2, "coolwhite", 4)
    c.HL(5, 27, 3, "white", 6)
    c.HL(6, 29, 3, "coolwhite", 1)
    return c


def paint_silent_princess_bloom(c: MaterialCanvas, cx: int, cy: int, large: bool = True) -> None:
    """Paint a 3/4 five-petal Silent Princess lily (crisp white petals, glowing cyan cup, gold stamen)."""
    r_cup = 5 if large else 4
    paint_tuft(c, cx - r_cup, cy - r_cup, r_cup * 2 + 1, r_cup * 2 + 1, "foliage", 1)

    if large:
        # 5 connected 3/4 star petals framed inside dark foliage cushion
        c.R(cx - 4, cy - 4, 3, 3, "white", 6)
        c.R(cx + 2, cy - 4, 3, 3, "white", 6)
        c.R(cx - 5, cy - 1, 4, 3, "white", 6)
        c.HL(cx - 5, cy + 1, 3, "coolwhite", 4)
        c.R(cx + 2, cy - 1, 4, 3, "coolwhite", 5)
        c.HL(cx + 3, cy + 1, 3, "coolwhite", 3)
        c.R(cx - 1, cy + 2, 3, 4, "white", 5)
        c.HL(cx - 1, cy + 5, 3, "blue", 4)

        # Sacred glowing cyan-azure inner throat + 2x2 golden stamen
        c.R(cx - 2, cy - 2, 5, 4, "glass", 5)
        c.HL(cx - 2, cy - 2, 4, "glass", 6)
        c.R(cx - 2, cy, 5, 2, "blue", 4)
        c.R(cx - 1, cy - 1, 2, 2, "yellow", 5)
        c.P(cx, cy, "orange", 3)
    else:
        c.R(cx - 3, cy - 3, 2, 2, "white", 6)
        c.R(cx + 1, cy - 3, 3, 2, "white", 5)
        c.R(cx - 4, cy - 1, 3, 2, "white", 6)
        c.R(cx + 2, cy - 1, 3, 2, "coolwhite", 5)
        c.R(cx - 1, cy + 1, 3, 3, "coolwhite", 5)
        c.HL(cx - 1, cy + 3, 3, "blue", 4)
        c.R(cx - 1, cy - 1, 3, 3, "glass", 5)
        c.R(cx - 1, cy - 1, 2, 2, "yellow", 5)
        c.P(cx, cy, "orange", 3)


def build_flora_silent_princess(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-flora-silent-princess (32x32, formClass=C, decal=True): walkable sacred lilies on moss."""
    c = MaterialCanvas(32, 32, ramps)

    for cx, cy, rx, ry in ((14, 16, 9, 7), (10, 12, 7, 6), (20, 18, 7, 6), (14, 22, 8, 5)):
        paint_tuft(c, cx - rx, cy - ry + 1, rx * 2, ry * 2 - 1, "foliage", 1)
        paint_tuft(c, cx - rx + 1, cy - ry, rx * 2 - 2, ry * 2 - 2, "foliage", 2)
        c.F(
            cx - rx + 2, cy - ry + 1, max(2, rx * 2 - 4), max(2, ry * 2 - 3),
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, "moss", 2, s=17, scale=3, amt=0.34),
        )

    for lx, ly, lw, lh, mat, ht, st in (
        (2, 15, 6, 3, "teal", 3, 1),
        (5, 5, 6, 3, "green", 3, 1),
        (13, 5, 6, 3, "foliage", 3, 1),
        (23, 14, 6, 3, "teal", 2, 1),
        (22, 21, 6, 3, "foliage", 3, 1),
        (4, 22, 6, 3, "foliage", 3, 1),
        (12, 25, 6, 3, "moss", 3, 1),
    ):
        paint_tuft(c, lx, ly, lw, lh, mat, st)
        c.HL(lx + 1, ly, max(2, lw - 2), mat, ht)

    # Gentle cyan bioluminescent sheen on moss clusters under blooms
    paint_tuft(c, 8, 15, 4, 3, "teal", 4)
    paint_tuft(c, 17, 18, 4, 3, "teal", 3)

    c.R(11, 14, 2, 5, "teal", 3)
    c.R(20, 18, 2, 4, "teal", 2)
    paint_silent_princess_bloom(c, 11, 11, large=True)
    paint_silent_princess_bloom(c, 21, 16, large=False)
    paint_silent_princess_bloom(c, 10, 21, large=False)

    # Glowing unopened azure-white bud at upper-right
    c.R(18, 8, 3, 4, "glass", 5)
    c.R(18, 7, 2, 2, "white", 6)
    c.R(18, 11, 3, 2, "teal", 2)

    directional_selout(c, top_min_tone=3, skip_mats=("yellow", "orange"))
    return c


def paint_fern_frond(c: MaterialCanvas, x: int, y: int, w: int, h: int, dir_right: bool) -> None:
    """Paint a chunky 3/4 dark woodland fern frond with 2-3px leaflets and lit midrib."""
    paint_tuft(c, x, y, w, h, "foliage", 1)
    ox = 0 if dir_right else 1
    c.HL(x + ox, y + 1, max(2, w - 1), "green", 2)
    c.HL(x + 1, y, max(2, w - 3), "green", 3)
    c.HL(x + (1 - ox), y + h - 1, max(2, w - 1), "foliage", 0)


def paint_nightshade_bell(c: MaterialCanvas, x: int, y: int, large: bool = True) -> None:
    """Paint a 3/4 nodding azure Blue Nightshade bell-flower with glowing cyan rim & inner cavity."""
    bw = 7 if large else 6
    c.R(x + 1, y, bw - 2, 2, "blue", 4)
    c.HL(x + 1, y, max(2, bw - 4), "glass", 6)
    c.R(x, y + 2, bw, 3 if large else 2, "blue", 3)
    c.R(x, y + 2, 3 if large else 2, 2, "blue", 5)
    c.VL(x + bw - 1, y + 2, 3 if large else 2, "navy", 2)
    ry = y + (4 if large else 3)
    c.HL(x, ry, bw, "glass", 5)
    c.R(x + 1, ry + 1, bw - 2, 2, "navy", 1)
    c.R(x + bw // 2 - 1, ry + 1, 2, 1, "yellow", 5 if large else 4)


def build_flora_blue_nightshade(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-flora-blue-nightshade (32x16, formClass=C, decal=True): azure bell-flowers in dark ferns."""
    c = MaterialCanvas(32, 16, ramps)

    # Solid core fern cushion (zero interior transparent pinholes) + radiating serrated fern fronds
    paint_tuft(c, 5, 7, 22, 7, "foliage", 1)
    paint_fern_frond(c, 2, 8, 8, 4, dir_right=False)
    paint_fern_frond(c, 5, 11, 9, 4, dir_right=False)
    paint_fern_frond(c, 12, 9, 8, 5, dir_right=True)
    paint_fern_frond(c, 21, 8, 8, 4, dir_right=True)
    paint_fern_frond(c, 18, 11, 10, 4, dir_right=True)

    # Subtle azure glow reflected onto dark fern leaflets beneath bells
    c.R(7, 10, 4, 2, "teal", 3)
    c.R(15, 11, 4, 2, "teal", 2)
    c.R(22, 11, 3, 2, "teal", 2)

    # 2px-thick arching woodland stems + 3 staggered azure bells + left azure bud
    c.R(9, 2, 4, 2, "green", 3)
    c.R(11, 3, 2, 5, "foliage", 2)
    c.R(17, 2, 3, 5, "foliage", 2)
    c.VL(17, 2, 4, "green", 3)
    c.R(23, 4, 3, 4, "foliage", 2)

    paint_nightshade_bell(c, 5, 3, large=True)
    paint_nightshade_bell(c, 14, 4, large=True)
    paint_nightshade_bell(c, 22, 5, large=False)

    c.R(3, 5, 3, 3, "blue", 3)
    c.R(3, 5, 2, 2, "glass", 5)
    c.P(5, 7, "navy", 1)

    directional_selout(c, top_min_tone=2, skip_mats=("yellow", "glass"))
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "wf-w03-bush-autumn-gold.png": build_bush_autumn_gold(ramps),
        "wf-w03-bush-snow-berry.png": build_bush_snow_berry(ramps),
        "wf-w03-flora-silent-princess.png": build_flora_silent_princess(ramps),
        "wf-w03-flora-blue-nightshade.png": build_flora_blue_nightshade(ramps),
    }
    for filename, canvas in targets.items():
        print(f"Wrote {canvas.save(OUT_DIR / filename)}")


if __name__ == "__main__":
    main()
