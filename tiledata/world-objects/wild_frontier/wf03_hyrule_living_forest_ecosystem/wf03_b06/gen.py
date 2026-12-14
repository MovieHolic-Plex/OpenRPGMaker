#!/usr/bin/env python3
"""wf03_b06 — Wild Frontier Hyrule Living Forest Ecosystem (3 tree sprites, 48x64).

Derek Yu v3.1 + OPRN v5 craft mode:
- Multi-lobed 3D clay canopies built from stepped 2-5px keyaki leaf/needle tufts.
- Zero MaterialCanvas.blob(), zero radial rings, zero #000000, zero 1px noise.
- Selective outlining: sunlit top-left crowns stay open; dark 0..1 reserved for
  bottom-right overhangs, inter-lobe crevices, bark notches, and 2px foot_shadow.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b06/pieces"
)


def draw_tuft(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    top_t: int,
    bot_t: int | None = None,
    *,
    crest_dx: int = 0,
) -> None:
    """Paint one chunky 3-5px stepped keyaki leaf/moss tuft (2-row lit crest + shaded belly)."""
    bt = max(0, top_t - 1) if bot_t is None else bot_t
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        trim_l = 1 if (dy in (0, h - 1) and w >= 4) else 0
        trim_r = 1 if (dy in (0, h - 1) and w >= 4) else 0
        if dy == 0 and crest_dx < 0 and w >= 5:
            trim_r = 2
        elif dy == 0 and crest_dx > 0 and w >= 5:
            trim_l = 2
        tone = top_t if dy < max(1, (h + 1) // 2) else bt
        for dx in range(trim_l, max(trim_l + 2, w - trim_r)):
            c.P(x0 + dx, y0 + dy, mat, tone)


def apply_selective_foliage_edge(
    c: MaterialCanvas,
    foliage_mats: set[str],
    *,
    crown_cx: int,
    crown_cy: int,
) -> None:
    """Derek Yu sel-out: open sunlit top-left crown; crisp dark tucked bottom-right."""
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] not in foliage_mats:
                continue
            mat, tone = cell
            up = y == 0 or snap[y - 1][x] is None
            dn = y == c.h - 1 or snap[y + 1][x] is None
            lf = x == 0 or snap[y][x - 1] is None
            rt = x == c.w - 1 or snap[y][x + 1] is None
            if not (up or dn or lf or rt):
                continue
            sunlit_tl = (x <= crown_cx + 3 and y <= crown_cy + 1) and (up or lf) and not dn
            if sunlit_tl:
                if tone < 3:
                    c.P(x, y, mat, 3)
            elif dn and rt:
                c.P(x, y, mat, 0)
            elif dn or (rt and y >= crown_cy - 3):
                c.P(x, y, mat, min(tone, 1))
            elif rt:
                c.P(x, y, mat, min(tone, 2))


def sculpt_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat_main: str,
    mat_cool: str,
    tones: tuple[int, int, int, int, int],
    tufts: list[tuple[int, int, int, int]],
    cast_crease: bool = True,
) -> None:
    """Sculpt one 3D clay foliage lobe from stepped 3-5px keyaki leaf tufts."""
    t0, t1, t2, t3, t4 = tones
    if cast_crease:
        for dx, dy, tw, th in tufts:
            if dy >= ry // 4:
                px0, py0 = cx + dx - tw // 2, cy + dy + th // 2
                for sy in range(2):
                    for sx in range(tw):
                        g = c.get(px0 + sx, py0 + sy)
                        if g is not None and g[0] in (mat_main, mat_cool, "moss"):
                            c.P(px0 + sx, py0 + sy, mat_cool, 0 if sy == 0 else min(g[1], 1))

    for gy in range(-ry + 2, ry - 1, 2):
        span = max(3, int(rx * (1.0 - 0.52 * (gy / max(1, ry)) ** 2)))
        for gx in range(-span + 2, span - 1, 3):
            ls = (-gx / max(1.0, rx)) * 0.55 + (-gy / max(1.0, ry)) * 0.75
            if ls > 0.32:
                draw_tuft(c, cx + gx, cy + gy, 4, 3, mat_main, t3, t2)
            elif ls > -0.18:
                draw_tuft(c, cx + gx, cy + gy, 4, 3, mat_main, t2, t1)
            else:
                ct = min(c.ramp_len(mat_cool) - 2, max(1, t1))
                draw_tuft(c, cx + gx, cy + gy, 4, 3, mat_cool, ct, max(0, t0))

    for dx, dy, tw, th in sorted(tufts, key=lambda item: (item[1], item[0])):
        ls = (-dx / max(1.0, rx)) * 0.58 + (-dy / max(1.0, ry)) * 0.78
        if ls >= 0.56:
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_main, t4, t3, crest_dx=-1)
        elif ls >= 0.16:
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_main, t3, t2, crest_dx=-1)
        elif ls >= -0.22:
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_main, t2, t1, crest_dx=0)
        elif ls >= -0.58:
            ct_hi = min(c.ramp_len(mat_cool) - 2, max(1, t1 + 1))
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_cool, ct_hi, max(1, t0 + 1), crest_dx=1)
        else:
            draw_tuft(c, cx + dx, cy + dy, tw, th, mat_cool, max(1, t0 + 1), t0, crest_dx=1)


def draw_mossy_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, moss_left: bool = True) -> None:
    """Chunky 3/4 boulder with 40% lit top plane, front bevel, shaded face, and moss cushion."""
    top_h = max(3, int(round(h * 0.42)))
    for dy in range(top_h):
        ins = 2 if dy == 0 else (1 if dy == 1 else 0)
        for dx in range(ins, w - ins):
            t = 5 if (dx < w * 0.55 and dy > 0) else (3 if dx == w - ins - 1 else 4)
            c.P(x + dx, y + dy, "stone", t)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), "stone", 5)
    for dy in range(top_h, h):
        ins = 1 if dy == h - 1 else 0
        for dx in range(ins, w - ins):
            t = 3 if (dx < w * 0.42 and dy < top_h + 2) else (2 if dx < w * 0.72 else 1)
            c.P(x + dx, y + dy, "stone", min(t, 1) if dy == h - 1 else t)
    if h >= 6:
        c.VL(x + max(2, int(w * 0.52)), y + top_h, max(2, h - top_h - 1), "stone", 1)
    mx = x + 3 if moss_left else x + w // 2
    draw_tuft(c, mx, y + 1, max(4, w // 2), 3, "moss", 4, 3, crest_dx=-1)


def build_tabantha_fir(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-tabantha-fir: 3/4 conical highland fir with blue-green needle tiers & mossy rocks."""
    c = MaterialCanvas(48, 64, ramps)
    draw_mossy_boulder(c, 28, 52, 11, 7, moss_left=False)
    draw_mossy_boulder(c, 9, 51, 10, 8, moss_left=True)

    for y in range(44, 59):
        fl = max(0, (y - 51) // 2)
        x0, x1 = 21 - fl, 27 + fl
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1.0, x1 - x0)
            m, t = ("wood", 4) if rel < 0.30 else (("wood", 3) if rel < 0.62 else ("darkwood", 2 if rel < 0.85 else 1))
            c.P(x, y, m, t)
    c.R(24, 49, 2, 8, "darkwood", 1)
    for step in range(5):
        c.R(18 - step, 55 + step // 2, 3, 2, "wood", 4 if step < 3 else 3)
        c.R(27 + step, 55 + step // 2, 3, 2, "wood", 2)
        c.HL(27 + step, 57 + step // 2, 3, "darkwood", 1)
    draw_mossy_boulder(c, 13, 54, 10, 7, moss_left=True)
    draw_tuft(c, 27, 59, 5, 2, "moss", 3, 2)
    c.foot_shadow(9, 58, 30, h=2, mat="ink", t=0)
    c.foot_shadow(12, 60, 23, h=2, mat="ink", t=0)

    tiers = [
        (24, 38, 52, 18, 7),
        (24, 30, 43, 15, 6),
        (24, 22, 35, 13, 5),
        (24, 15, 27, 10, 5),
        (24, 9, 20, 8, 4),
        (24, 3, 13, 5, 3),
    ]
    for idx, (cx, y_top, y_bot, hw, nb) in enumerate(tiers):
        th = y_bot - y_top
        if idx > 0:
            for sx in range(cx - hw + 1, cx + hw):
                dn = (sx - cx) / max(1.0, hw)
                drop = int(round(2.4 * (1.0 - dn * dn)))
                for sy in range(y_bot - 1 + drop, y_bot + 2 + drop):
                    g = c.get(sx, sy)
                    if g is not None and g[0] in ("midori", "teal"):
                        c.P(sx, sy, "midori", 0 if sy == y_bot - 1 + drop else 1)

        for y in range(y_top, y_bot):
            tp = (y - y_top) / max(1.0, th - 1)
            chw = max(2, int(round(2 + (hw - 2) * (tp ** 0.85))))
            for x in range(cx - chw, cx + chw + 1):
                nx = (x - cx) / max(1.0, chw)
                py = y + int(round(2.2 * (1.0 - nx * nx) * tp))
                lit = -nx * 0.68 + (0.38 - tp * 0.52)
                if lit > 0.42:
                    c.P(x, py, "midori", 5)
                elif lit > 0.14:
                    c.P(x, py, "midori", 4)
                elif lit > -0.18:
                    use_teal = (x // 3 + idx) % 2 == 0
                    c.P(x, py, "teal" if use_teal else "midori", 2 if use_teal else 3)
                elif lit > -0.48:
                    c.P(x, py, "midori", 2)
                else:
                    c.P(x, py, "midori", 1)

        for b in range(nb):
            u = -1.0 + 2.0 * b / max(1, nb - 1) if nb > 1 else 0.0
            bx = cx + int(round(u * (hw - 2.5)))
            by = y_bot - 2 + int(round(2.3 * (1.0 - u * u)))
            fw = 4 if hw >= 10 else 3
            if u < -0.25:
                draw_tuft(c, bx, by - 2, fw, 4, "midori", 6 if idx >= 2 else 5, 4, crest_dx=-1)
                c.R(bx - 1, by, 2, 2, "teal", 3)
            elif u < 0.22:
                draw_tuft(c, bx, by - 2, fw + 1, 4, "midori", 5, 3)
                c.R(bx - 1, by, 3, 2, "teal", 2)
                c.HL(bx - 1, by + 2, 2, "midori", 1)
            elif u < 0.62:
                draw_tuft(c, bx, by - 2, fw, 4, "teal", 2, 1, crest_dx=1)
                c.R(bx - 1, by, 2, 2, "midori", 1)
            else:
                draw_tuft(c, bx, by - 2, fw, 4, "midori", 2, 1, crest_dx=1)
                c.R(bx - 1, by, 2, 2, "midori", 0)
            if b < nb - 1:
                nx_mid = bx + max(2, int(round((hw - 2.5) / max(1, nb - 1))))
                c.R(nx_mid, by - 1, 2, 2, "midori", 0 if u >= 0 else 1)

        if hw >= 8:
            draw_tuft(c, cx - hw // 2 + 1, y_top + th // 2, 4, 3, "midori", 6, 5, crest_dx=-1)
            draw_tuft(c, cx - hw // 4, y_top + th // 2 + 1, 4, 3, "teal", 4, 3, crest_dx=-1)

    c.R(23, 2, 2, 3, "midori", 6)
    c.R(25, 3, 2, 3, "midori", 3)
    c.R(22, 5, 3, 3, "midori", 6)
    c.R(25, 6, 2, 3, "teal", 2)
    apply_selective_foliage_edge(c, {"midori", "teal"}, crown_cx=23, crown_cy=24)
    return c


def build_hyrule_beech(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-hyrule-beech: 3/4 sunlit meadow beech with 6 green lobes & pale-wood trunk."""
    c = MaterialCanvas(48, 64, ramps)
    for y in range(34, 58):
        fl = 0 if y < 50 else (y - 49) // 2
        sw = -1 if 41 <= y <= 48 else 0
        x0, x1 = 20 - fl + sw, 27 + fl + (1 if y >= 53 else 0)
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1.0, x1 - x0)
            if y <= 36:
                m, t = "cedar", 2 if rel < 0.45 else 1
            elif rel < 0.22:
                m, t = "cedar", 5
            elif rel < 0.50:
                m, t = "cedar", 4
            elif rel < 0.74:
                m, t = "stone", 3
            else:
                m, t = "cedar", 2 if rel < 0.90 else 1
            c.P(x, y, m, t)
    c.R(22, 43, 2, 3, "stone", 4)
    c.R(25, 47, 2, 4, "cedar", 2)
    c.R(21, 51, 2, 4, "cedar", 6)

    c.R(15, 56, 5, 2, "cedar", 5)
    c.R(14, 58, 5, 2, "cedar", 3)
    c.HL(14, 59, 4, "cedar", 1)
    c.R(21, 56, 4, 4, "cedar", 4)
    c.VL(21, 56, 4, "cedar", 5)
    c.VL(24, 57, 3, "cedar", 2)
    c.HL(21, 60, 4, "cedar", 1)
    c.R(27, 56, 5, 2, "cedar", 3)
    c.R(28, 58, 5, 2, "cedar", 1)
    draw_tuft(c, 18, 59, 4, 2, "foliage", 4, 2)
    draw_tuft(c, 27, 59, 4, 2, "moss", 3, 2)
    c.foot_shadow(13, 59, 22, h=2, mat="ink", t=0)
    c.foot_shadow(15, 61, 18, h=1, mat="ink", t=0)

    for k in range(6):
        c.R(19 - k, 36 - k // 2, 3, 2, "cedar", 2)
        c.R(26 + k, 36 - k // 2, 3, 2, "cedar", 1)

    ring9 = [(-6, -3, 4, 3), (-1, -4, 5, 3), (4, -3, 4, 3), (-7, 0, 4, 3), (-2, 0, 5, 4), (4, 0, 5, 3), (-5, 3, 4, 3), (0, 4, 5, 3), (5, 3, 4, 3)]
    sculpt_lobe(c, 13, 29, 9, 7, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 4, 5), tufts=ring9, cast_crease=False)
    sculpt_lobe(c, 35, 30, 9, 7, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 3, 4), tufts=ring9)
    draw_tuft(c, 24, 34, 9, 4, "green", 1, 0)
    sculpt_lobe(c, 33, 19, 10, 8, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 4, 5), tufts=ring9)
    sculpt_lobe(c, 14, 18, 10, 8, mat_main="foliage", mat_cool="green", tones=(1, 2, 3, 5, 6), tufts=ring9)
    sculpt_lobe(c, 23, 10, 10, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 4, 5, 6), tufts=[
        (-5, -3, 4, 3), (0, -4, 5, 3), (4, -3, 4, 3), (-6, 0, 5, 3), (-1, 0, 5, 3), (4, 0, 5, 3), (-4, 2, 4, 3), (1, 2, 5, 3),
    ])
    sculpt_lobe(c, 24, 24, 9, 7, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 5, 6), tufts=ring9)
    apply_selective_foliage_edge(c, {"foliage", "green"}, crown_cx=23, crown_cy=20)
    return c


def draw_birch_trunk(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    *,
    is_front: bool,
    notches: list[tuple[int, int, int]],
) -> None:
    """Sculpt a leaning cream-white birch trunk with cylindrical 3/4 light & dark bark notches."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(1, abs(y1 - y0))
        for s in range(steps + 1):
            t = s / steps
            yc = int(round(y0 + (y1 - y0) * t))
            xc = int(round(x0 + (x1 - x0) * t))
            wc = max(3, int(round(w0 + (w1 - w0) * t)))
            lx = xc - wc // 2
            for dx in range(wc):
                rel = dx / max(1.0, wc - 1)
                if yc <= 31:
                    m, tn = ("cream", 3) if rel < 0.45 else ("cream", 1)
                elif is_front:
                    m, tn = ("white", 6) if rel < 0.28 else (("cream", 5) if rel < 0.58 else (("cream", 3) if rel < 0.82 else ("cream", 1)))
                else:
                    m, tn = ("cream", 4) if rel < 0.32 else (("cream", 3) if rel < 0.68 else ("cream", 1))
                c.P(lx + dx, yc, m, tn)
    bx, by, bw = pts[-1]
    c.R(bx - bw // 2, by - 2, bw, 3, "darkwood", 2 if is_front else 1)
    c.R(bx - bw // 2 + 1, by - 3, max(2, bw - 2), 2, "wood", 2)
    for nx, ny, nw in notches:
        c.HL(nx, ny, nw, "darkwood", 1)
        c.HL(nx, ny + 1, max(2, nw - 1), "wood", 2)


def build_twin_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-twin-birch: Two leaning Y-staggered cream-white birch trunks & spring-green crown."""
    c = MaterialCanvas(48, 64, ramps)
    # Back-right trunk (planted at Y=57, leaning right up to X=32, Y=26)
    draw_birch_trunk(
        c,
        [(32, 26, 3), (30, 35, 4), (27, 46, 4), (25, 54, 5), (26, 57, 6)],
        is_front=False,
        notches=[(29, 34, 2), (27, 40, 3), (25, 46, 2), (24, 51, 3)],
    )
    # Front-left trunk (staggered 3px lower at Y=60, rising from shared mossy root mound & leaning left)
    draw_birch_trunk(
        c,
        [(14, 24, 4), (16, 33, 5), (18, 44, 5), (20, 55, 6), (20, 60, 8)],
        is_front=True,
        notches=[(14, 31, 2), (15, 37, 3), (17, 43, 3), (18, 49, 3), (18, 54, 3)],
    )
    # Moss & spring grass tufts around Y-staggered twin root collar
    draw_tuft(c, 28, 57, 5, 2, "moss", 3, 2)
    draw_tuft(c, 23, 59, 5, 2, "foliage", 4, 2)
    draw_tuft(c, 16, 60, 5, 2, "moss", 4, 3)
    c.foot_shadow(23, 57, 10, h=2, mat="ink", t=0)
    c.foot_shadow(14, 60, 14, h=2, mat="ink", t=0)

    b_tufts = [
        (-5, -3, 4, 3), (0, -4, 5, 3), (4, -2, 4, 3),
        (-6, 0, 4, 3), (-1, 0, 5, 3), (4, 0, 4, 3),
        (-4, 3, 4, 3), (1, 3, 5, 3),
    ]
    # Back-center & right-back birch crown lobes
    sculpt_lobe(c, 24, 17, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 3, 4), tufts=b_tufts, cast_crease=False)
    sculpt_lobe(c, 24, 24, 7, 5, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 3, 4), tufts=b_tufts[:6], cast_crease=False)
    sculpt_lobe(c, 35, 26, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 2, 4, 5), tufts=b_tufts)
    sculpt_lobe(c, 34, 17, 9, 6, mat_main="foliage", mat_cool="green", tones=(1, 2, 3, 5, 6), tufts=b_tufts)
    sculpt_lobe(c, 29, 10, 8, 5, mat_main="moss", mat_cool="foliage", tones=(1, 2, 3, 4, 5), tufts=b_tufts)
    # Front-left birch crown lobes overlapping in 3/4 depth
    sculpt_lobe(c, 13, 24, 8, 6, mat_main="foliage", mat_cool="green", tones=(0, 1, 3, 5, 6), tufts=b_tufts)
    sculpt_lobe(c, 14, 14, 9, 6, mat_main="foliage", mat_cool="foliage", tones=(1, 2, 4, 5, 6), tufts=b_tufts)
    sculpt_lobe(c, 20, 7, 8, 5, mat_main="moss", mat_cool="foliage", tones=(2, 3, 4, 5, 5), tufts=b_tufts)
    # Sun-kissed spring chartreuse top-left leaf crests
    draw_tuft(c, 17, 5, 4, 3, "foliage", 6, 5, crest_dx=-1)
    draw_tuft(c, 10, 12, 4, 3, "foliage", 6, 5, crest_dx=-1)
    draw_tuft(c, 27, 8, 4, 2, "foliage", 6, 5, crest_dx=-1)

    apply_selective_foliage_edge(c, {"foliage", "moss", "green"}, crown_cx=21, crown_cy=18)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "wf-w03-tree-tabantha-fir.png": build_tabantha_fir,
        "wf-w03-tree-hyrule-beech.png": build_hyrule_beech,
        "wf-w03-tree-twin-birch.png": build_twin_birch,
    }
    for filename, builder in targets.items():
        builder(ramps).save(OUT_DIR / filename)


if __name__ == "__main__":
    main()
