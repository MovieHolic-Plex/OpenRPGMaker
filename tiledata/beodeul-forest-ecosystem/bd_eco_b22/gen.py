#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b22 (4 sprites).

Produces:
  - bd-eco-log-hollow-crawl.png    (64x32 px = 4x2 tiles, formClass=B, decal=False)
  - bd-eco-log-crossed-pair.png    (64x48 px = 4x3 tiles, formClass=B, decal=False)
  - bd-eco-stump-sprouting.png     (32x32 px = 2x2 tiles, formClass=B, decal=False)
  - bd-eco-stump-mushroom-ring.png (32x32 px = 2x2 tiles, formClass=B, decal=False)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b22/pieces"


def pad(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Chunky stepped pixel pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            mc.P(x + dx, y + dy, mat, t)


def stepped_disc(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    insets: Sequence[int],
    mat: str,
    t: int,
) -> None:
    """Crisp pixel-stepped 3/4 oval/arch silhouette (no boxy rectangles, no radial rings)."""
    for dy, ins in enumerate(insets):
        span = w - 2 * ins
        if span > 0:
            mc.R(x + ins, y + dy, span, 1, mat, t)


def moss_tuft_lobe(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, mat: str = "moss", cast: bool = True) -> None:
    """Crisp stepped Keyaki-style moss/foliage sub-lobe lit 45-deg top-left (open sunlit crown)."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == 0 and w >= 4) or (dy == h - 1 and w >= 5) else 0
        for dx in range(in_l, w - in_r):
            if dx + dy <= (w + h) // 4:
                t = 5
            elif dx < (w * 3) // 5 and dy < h - 1:
                t = 4
            elif dx < w - 2 and dy < h - 1:
                t = 3
            elif dx >= w - 1 - in_r and dy >= h - 2:
                t = 1
            else:
                t = 2 if dy < h - 1 else 1
            mc.P(x + dx, y + dy, mat, t)
    if w >= 5 and h >= 4:
        mc.R(x + 1, y, 2, 2, mat, 5)
        mc.R(x, y + 1, 2, 2, mat, 5)
    if cast:
        for dx in range(2, w):
            cur = mc.get(x + dx, y + h)
            if cur is not None:
                mc.P(x + dx, y + h, cur[0], 0 if cur[0] in ("bark", "wood", "stone") else 1)


def moss_cluster(mc: MaterialCanvas, lobes: Sequence[tuple[int, int, int, int]], *, mat: str = "moss") -> None:
    """Multi-lobed overlapping 3D moss/leaf cushion with inter-lobe shadow crevices."""
    for idx, (lx, ly, lw, lh) in enumerate(lobes):
        moss_tuft_lobe(mc, lx, ly, lw, lh, mat=mat, cast=True)
        if idx > 0:
            for dx in range(1, max(2, lw - 1)):
                below = mc.get(lx + dx, ly + lh)
                if below and below[0] == mat:
                    mc.P(lx + dx, ly + lh, mat, 1)


def fern_tuft(mc: MaterialCanvas, cx: int, cy: int, *, large: bool = True) -> None:
    """Chunky 2-3px-thick multi-frond 3/4 forest fern cluster (contiguous base, lit top-left)."""
    if large:
        pad(mc, cx - 5, cy - 5, 4, 3, "foliage", 5, notch=6)
        mc.R(cx - 3, cy - 3, 3, 3, "foliage", 4)
        pad(mc, cx + 1, cy - 5, 4, 3, "foliage", 4, notch=5)
        mc.R(cx + 2, cy - 3, 3, 3, "foliage", 3)
        pad(mc, cx - 6, cy - 1, 6, 3, "foliage", 4, notch=4)
        mc.R(cx - 5, cy - 1, 3, 2, "foliage", 5)
        pad(mc, cx, cy - 1, 6, 3, "foliage", 3, notch=8)
        mc.R(cx + 2, cy + 1, 3, 2, "foliage", 2)
        mc.R(cx - 2, cy - 2, 4, 4, "foliage", 2)
        mc.R(cx - 1, cy, 2, 2, "foliage", 1)
        pad(mc, cx - 4, cy + 1, 7, 3, "foliage", 3, notch=12)
        mc.R(cx - 3, cy + 1, 3, 2, "foliage", 4)
        mc.foot_shadow(cx - 4, cy + 4, 8, h=2, mat="foliage", t=0)
    else:
        pad(mc, cx - 4, cy - 3, 4, 3, "foliage", 5, notch=6)
        pad(mc, cx, cy - 3, 4, 3, "foliage", 4, notch=5)
        mc.R(cx - 4, cy, 4, 2, "foliage", 4)
        pad(mc, cx, cy, 4, 3, "foliage", 2, notch=8)
        mc.R(cx - 1, cy - 1, 2, 2, "foliage", 1)


def slate_rock(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, moss_cap: bool = False) -> None:
    """Chunky 3/4 mossy slate boulder with 44% lit top plane, bright front bevel & shaded front."""
    top_h = max(3, int(round(h * 0.44)))
    pad(mc, x + 1, y, w - 2, top_h, "stone", 3, notch=3)
    pad(mc, x + 1, y, max(3, (w * 3) // 5), max(2, top_h - 1), "stone", 4, notch=1)
    mc.F(
        x + 2,
        y + 1,
        max(2, w - 4),
        max(2, top_h - 2),
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", 4 if lx < w // 2 else 3, s=17, scale=3),
    )
    mc.R(x + 2, y + top_h - 1, max(2, w - 4), 1, "stone", 4)
    pad(mc, x, y + top_h, w, h - top_h, "stone", 1, notch=12)
    pad(mc, x + 1, y + top_h, max(2, w // 2 - 1), max(2, h - top_h - 1), "stone", 2, notch=4)
    mc.R(x + 2, y + top_h, max(2, w - 4), 1, "stone", 1)
    pad(mc, x + w // 2 + 1, y + top_h + 1, max(2, w - w // 2 - 2), max(2, h - top_h - 1), "stone", 0, notch=8)
    mc.R(x + 2, y + h - 1, max(2, w - 4), 1, "stone", 0)
    mc.foot_shadow(x + 1, y + h, w - 2, h=2, mat="foliage", t=0)
    if moss_cap and w >= 9:
        moss_tuft_lobe(mc, x + 1, y - 1, max(5, w // 2), 4, mat="moss", cast=True)


def root_buttress(mc: MaterialCanvas, rows: Sequence[tuple[int, int, int]], *, mat: str = "bark") -> None:
    """Chunky 3-6px contiguous row-by-row 3/4 root flare (lit top-left ridge, shaded right/bottom)."""
    for idx, (rx, ry, rw) in enumerate(rows):
        for dx in range(rw):
            if dx == 0:
                t = 3 if idx < len(rows) - 1 else 2
            elif dx == 1 and rw >= 4:
                t = 3 if idx < len(rows) - 2 else 2
            elif dx < rw - 1:
                t = 2 if dx <= rw // 2 else 1
            else:
                t = 0
            mc.P(rx + dx, ry, mat, t)
        if idx == len(rows) - 1 and rw >= 3:
            mc.R(rx + 1, ry, rw - 1, 1, mat, 0)


def shelf_mushroom(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, crimson: bool = False) -> None:
    """Chunky 3/4 bracket/shelf mushroom (stepped fan cap + shaded gill underside + bark shadow)."""
    w, h = max(5, w), max(3, h)
    top_h = max(2, (h * 2) // 3)
    for dx in range(1, w):
        cur = mc.get(x + dx, y + h)
        if cur is not None and cur[0] in ("bark", "wood", "moss"):
            mc.P(x + dx, y + h, cur[0], 0)
    if not crimson:
        pad(mc, x, y, w, top_h, "fungi", 2, notch=3)
        mc.R(x + 1, y, max(2, w // 2), max(1, top_h - 1), "fungi", 3)
        mc.R(x, y + 1, 2, 1, "fungi", 3)
        mc.R(x + 1, y + top_h, w - 2, h - top_h, "fungi", 1)
        mc.R(x + w - 2, y + top_h, 2, h - top_h, "fungi", 0)
    else:
        pad(mc, x, y, w, top_h, "fungi", 1, notch=3)
        mc.R(x + 1, y, 2, 1, "fungi", 2)  # crisp 2px warm rim catchlight on crimson cap
        mc.R(x + w // 2, y, max(2, w - w // 2 - 1), top_h, "fungi", 0)
        mc.R(x + 2, y + top_h - 1, max(2, w - 3), 1, "fungi", 0)
        mc.R(x + 1, y + top_h, max(2, w - 2), h - top_h, "fungi", 0)
        mc.R(x + 2, y + h - 1, max(2, w - 3), 1, "bark", 0)


def log_end_oval(mc: MaterialCanvas, x: int, y: int, *, hollow: bool = False) -> None:
    """Rounded 9x12px 3/4 fallen trunk cross-section oval (sapwood rim + heartwood/hollow core)."""
    outer = (3, 2, 1, 0, 0, 0, 0, 0, 0, 1, 2, 3)
    inner = (2, 1, 0, 0, 0, 0, 0, 0, 1, 2)
    stepped_disc(mc, x, y, 9, outer, "bark", 1)
    stepped_disc(mc, x + 1, y + 1, 7, inner, "fungi", 2)
    mc.R(x + 2, y + 1, 3, 2, "fungi", 3)
    mc.R(x + 1, y + 3, 2, 3, "fungi", 3)
    if hollow:
        stepped_disc(mc, x + 2, y + 3, 5, (1, 0, 0, 0, 0, 0, 1), "foliage", 0)
        mc.R(x + 3, y + 8, 3, 2, "bark", 0)
    else:
        stepped_disc(mc, x + 3, y + 4, 4, (1, 0, 0, 0, 1), "wood", 2)
        mc.R(x + 4, y + 5, 2, 2, "wood", 1)


# ─────────────────────────────────────────────────────────────────────────────
# 1. bd-eco-log-hollow-crawl (64x32 px = 4x2 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def build_log_hollow_crawl(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(64, 32, ramps)
    fern_tuft(mc, 10, 10, large=False)

    # Main 3/4 fallen hollow oak barrel (x=7..55, y=6..27)
    for x in range(7, 56):
        y0 = 6 + (0 if x < 20 else (1 if x < 42 else 2))
        for dy in range(8):  # 40% sunlit 3/4 dorsal bark top plane
            plate = ((x + dy * 2) // 4) % 4
            t = (3 if (x < 46 and plate != 3) else 2) if dy <= 1 else ((3 if plate < 2 else 2) if dy <= 5 else 2)
            mc.P(x, y0 + dy, "bark", t)
        if 15 <= x <= 21 or 31 <= x <= 37:
            mc.R(x, y0 + 3, 1, 2, "bark", 1)
        if 24 <= x <= 29 or 40 <= x <= 45:
            mc.R(x, y0 + 5, 1, 2, "bark", 1)
        for dy in range(8, 20):  # curved front bark wall
            groove = ((x + dy) // 5) % 3 == 0
            t = (2 if not groove else 1) if dy <= 10 else ((1 if (not groove or x < 16) else 0) if dy <= 15 else 0)
            mc.P(x, y0 + dy, "bark", t)

    # Left root flares + rounded left hollow tunnel glimpse
    root_buttress(mc, [(7, 18, 5), (6, 19, 5), (5, 20, 5), (4, 21, 5), (3, 22, 5), (3, 23, 4)])
    root_buttress(mc, [(10, 21, 5), (9, 22, 6), (8, 23, 6), (7, 24, 6), (6, 25, 5), (6, 26, 4)])
    stepped_disc(mc, 6, 9, 6, (2, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2), "fungi", 2)
    stepped_disc(mc, 7, 11, 4, (1, 0, 0, 0, 0, 0, 0, 1), "foliage", 0)

    # Rounded arched crawl breach in central front wall (x=23..35, y=14..26)
    arch_out = (4, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0)
    arch_in = (3, 2, 1, 0, 0, 0, 0, 0, 0, 0)
    stepped_disc(mc, 23, 14, 12, arch_out, "fungi", 2)
    mc.R(26, 14, 5, 2, "fungi", 3)
    stepped_disc(mc, 25, 16, 8, arch_in, "foliage", 0)
    mc.R(26, 24, 6, 2, "bark", 0)

    # Large rounded 3/4 oblique hollow crawl tunnel mouth on front-right (x=42..57, y=9..28)
    mouth_bark = (5, 3, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 3, 5)
    mouth_sap = (4, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 3)
    mouth_cav = (3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2)
    stepped_disc(mc, 42, 9, 16, mouth_bark, "bark", 1)
    stepped_disc(mc, 43, 10, 14, mouth_sap, "fungi", 2)
    mc.R(46, 10, 6, 2, "fungi", 3)
    mc.R(44, 12, 2, 6, "fungi", 3)
    stepped_disc(mc, 45, 12, 10, mouth_cav, "foliage", 0)
    mc.R(47, 23, 6, 2, "bark", 0)

    # Grounded 2px trunk base shadow + moss cushions + shelf fungi + flanking fern tufts
    mc.foot_shadow(11, 26, 44, h=2, mat="foliage", t=0)
    moss_cluster(mc, [(15, 5, 7, 5), (20, 6, 6, 4), (12, 7, 6, 4)])
    moss_cluster(mc, [(36, 6, 7, 5), (41, 7, 6, 4)])
    shelf_mushroom(mc, 36, 17, 6, 3, crimson=False)
    shelf_mushroom(mc, 38, 20, 5, 3, crimson=True)
    fern_tuft(mc, 8, 24, large=True)
    fern_tuft(mc, 57, 24, large=True)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 2. bd-eco-log-crossed-pair (64x48 px = 4x3 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def build_log_crossed_pair(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(64, 48, ramps)

    # 1. Supporting 3/4 mossy slate boulders
    slate_rock(mc, 36, 10, 14, 11, moss_cap=True)
    slate_rock(mc, 8, 21, 14, 12, moss_cap=True)
    slate_rock(mc, 42, 30, 13, 11, moss_cap=False)

    # 2. LOWER fallen trunk (SW front-left x=6,y=36 -> NE back-right x=56,y=11)
    for x in range(6, 57):
        yc = int(round(35.0 - (x - 6) * 0.48))
        for dy in range(-5, 6):
            plate = ((x + dy * 2) // 4) % 4
            t = (3 if plate != 3 else 2) if dy <= -4 else (
                (3 if plate < 2 else 2) if dy <= -1 else ((2 if plate != 2 else 1) if dy <= 1 else (1 if dy <= 3 else 0))
            )
            mc.P(x, yc + dy, "bark", t)
    log_end_oval(mc, 4, 31, hollow=False)
    mc.foot_shadow(5, 42, 11, h=2, mat="foliage", t=0)
    root_buttress(mc, [(53, 8, 5), (55, 7, 5), (57, 7, 4)])
    root_buttress(mc, [(54, 13, 5), (56, 14, 5), (58, 15, 4)])

    # 3. Crisp cast shadow from UPPER trunk across LOWER trunk at X-crossing
    for x in range(23, 39):
        yc_lo = int(round(35.0 - (x - 6) * 0.48))
        for dy in range(-4, 4):
            cur = mc.get(x, yc_lo + dy)
            if cur is not None:
                mc.P(x, yc_lo + dy, cur[0], 0)

    # 4. UPPER fallen trunk (NW back-left x=6,y=11 -> SE front-right x=55,y=34)
    for x in range(6, 55):
        yc = int(round(11.0 + (x - 6) * 0.47))
        for dy in range(-5, 7):
            plate = ((x * 2 + dy) // 5) % 4
            t = (3 if plate != 2 else 2) if dy <= -4 else (
                (3 if plate in (0, 3) else 2) if dy <= -1 else (
                    2 if dy == 0 else ((2 if (plate == 0 and x < 44) else 1) if dy <= 2 else (1 if dy <= 4 else 0))
                )
            )
            mc.P(x, yc + dy, "bark", t)
        if 14 <= x <= 20 or 33 <= x <= 40:
            mc.R(x, yc - 2, 1, 2, "bark", 1)

    root_buttress(mc, [(4, 6, 4), (5, 7, 5), (6, 8, 5)])
    root_buttress(mc, [(3, 12, 4), (4, 13, 5), (5, 14, 5)])
    log_end_oval(mc, 50, 29, hollow=True)
    mc.foot_shadow(49, 41, 9, h=2, mat="foliage", t=0)

    # 5. Stepped Keyaki moss cushions + tiered bracket fungi + nook fern
    moss_cluster(mc, [(24, 15, 8, 5), (29, 17, 7, 5), (21, 17, 6, 4), (33, 19, 6, 4)])
    moss_cluster(mc, [(11, 7, 7, 5), (16, 9, 6, 4)])
    moss_cluster(mc, [(42, 12, 7, 4), (46, 10, 6, 4)])
    shelf_mushroom(mc, 17, 17, 6, 3, crimson=False)
    shelf_mushroom(mc, 21, 19, 5, 3, crimson=True)
    shelf_mushroom(mc, 35, 26, 7, 4, crimson=False)
    shelf_mushroom(mc, 40, 29, 6, 3, crimson=True)
    shelf_mushroom(mc, 15, 31, 6, 3, crimson=False)
    shelf_mushroom(mc, 12, 34, 5, 3, crimson=True)
    fern_tuft(mc, 29, 38, large=True)
    return mc


def _paint_stump_base(mc: MaterialCanvas, *, decaying: bool = False) -> None:
    """Rounded 32x32 3/4 old oak stump (42% elliptical cut top plane + furrowed cylinder & roots)."""
    # Furrowed cylindrical bark wall (x=6..25, y=11..26) with curved bottom & side rolloff
    for y in range(11, 27):
        for x in range(6, 26):
            if y == 11 and (x < 8 or x > 23):
                continue
            rel = (x - 6) / 19.0
            fissure = (x in (11, 12) and 16 <= y <= 23) or (x in (17, 18) and 15 <= y <= 25)
            t = (0 if x >= 17 else 1) if fissure else (
                (3 if y < 23 else 2) if rel < 0.28 else (
                    (2 if ((y // 4 + x // 3) % 3 != 0) else 1) if rel < 0.58 else (1 if rel < 0.82 else 0)
                )
            )
            mc.P(x, y, "bark", t)

    # 4 chunky splayed 3/4 root buttresses + solid root-cleft shadow + grounded contact shadows
    mc.R(7, 24, 18, 4, "bark", 0)
    root_buttress(mc, [(5, 20, 4), (4, 21, 5), (3, 22, 5), (2, 23, 5), (2, 24, 4), (2, 25, 4)])
    root_buttress(mc, [(9, 22, 5), (8, 23, 5), (7, 24, 5), (6, 25, 5), (5, 26, 5), (5, 27, 4), (5, 28, 3)])
    root_buttress(mc, [(16, 23, 5), (17, 24, 5), (17, 25, 5), (18, 26, 5), (18, 27, 4), (19, 28, 3)])
    root_buttress(mc, [(22, 20, 4), (23, 21, 5), (24, 22, 5), (25, 23, 5), (26, 24, 4), (26, 25, 4)])
    mc.foot_shadow(2, 26, 5, h=2, mat="foliage", t=0)
    mc.foot_shadow(5, 28, 22, h=2, mat="foliage", t=0)
    mc.foot_shadow(25, 26, 5, h=2, mat="foliage", t=0)

    # Rounded 3/4 elliptical cut top plane (x=6..25, y=7..15 => 9px deep = 42% top plane!)
    bark_insets = (5, 3, 1, 0, 0, 0, 1, 3, 5)
    sap_insets = (4, 2, 1, 0, 0, 1, 3)
    heart_insets = (3, 1, 0, 1, 3)
    stepped_disc(mc, 6, 7, 20, bark_insets, "bark", 2)
    mc.R(11, 7, 7, 1, "bark", 3)   # sunlit top-left bark rim (open sel-out!)
    mc.R(9, 8, 5, 1, "bark", 3)
    mc.R(22, 10, 4, 3, "bark", 1)  # shaded right bark collar

    stepped_disc(mc, 7, 8, 18, sap_insets, "fungi", 2)
    mc.R(11, 8, 7, 1, "fungi", 3)
    mc.R(9, 9, 5, 2, "fungi", 3)
    if not decaying:
        mc.R(10, 14, 11, 1, "fungi", 3)  # crisp curved front cut bevel highlight
        stepped_disc(mc, 10, 9, 12, heart_insets, "wood", 3)
        mc.R(13, 10, 6, 3, "wood", 2)
        mc.R(15, 11, 2, 3, "wood", 1)    # 2px radial weather check crack
        mc.R(16, 13, 2, 2, "bark", 0)
    else:
        stepped_disc(mc, 9, 9, 14, (3, 1, 0, 1, 3), "wood", 2)
        stepped_disc(mc, 11, 9, 10, (2, 0, 0, 1), "wood", 0)  # sunken rotted hollow
        mc.R(12, 10, 6, 2, "foliage", 0)
        mc.R(9, 10, 3, 3, "moss", 3)
        mc.R(10, 9, 2, 2, "moss", 4)


# ─────────────────────────────────────────────────────────────────────────────
# 3. bd-eco-stump-sprouting (32x32 px = 2x2 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def build_stump_sprouting(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(32, 32, ramps)

    # Back-rim young shoots behind cut top plane (staggered Y-depth)
    mc.R(9, 5, 2, 4, "wood", 3)
    moss_cluster(mc, [(3, 2, 6, 4), (7, 1, 6, 5), (2, 5, 5, 4)], mat="foliage")
    mc.R(21, 6, 2, 3, "wood", 2)
    moss_cluster(mc, [(20, 3, 6, 4), (24, 5, 5, 4)], mat="foliage")

    _paint_stump_base(mc, decaying=False)

    # Mid-left cambium sprout + front-right vigorous shoot + basal root-collar sprout
    mc.R(4, 14, 3, 2, "wood", 3)
    moss_cluster(mc, [(1, 11, 6, 4), (3, 13, 5, 4)], mat="foliage")
    mc.R(23, 18, 2, 4, "wood", 2)
    moss_cluster(mc, [(22, 14, 6, 4), (25, 16, 6, 5), (21, 17, 5, 4)], mat="foliage")
    mc.R(9, 23, 2, 3, "wood", 3)
    moss_cluster(mc, [(6, 20, 6, 4), (9, 22, 5, 4)], mat="foliage")
    moss_tuft_lobe(mc, 12, 25, 5, 3, mat="moss", cast=False)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 4. bd-eco-stump-mushroom-ring (32x32 px = 2x2 tiles)
# ─────────────────────────────────────────────────────────────────────────────
def build_stump_mushroom_ring(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(32, 32, ramps)
    _paint_stump_base(mc, decaying=True)

    # Damp moss patches on upper-left decaying shoulder & root pocket
    moss_cluster(mc, [(5, 5, 6, 4), (3, 8, 5, 3)], mat="moss")
    moss_tuft_lobe(mc, 12, 24, 6, 4, mat="moss", cast=False)

    # Staggered 3D spiral ring of golden-amber & crimson shelf mushrooms
    shelf_mushroom(mc, 21, 6, 7, 3, crimson=True)
    shelf_mushroom(mc, 24, 10, 6, 3, crimson=False)
    shelf_mushroom(mc, 2, 11, 7, 4, crimson=False)
    shelf_mushroom(mc, 3, 16, 7, 3, crimson=True)
    shelf_mushroom(mc, 7, 19, 7, 4, crimson=False)
    shelf_mushroom(mc, 13, 15, 8, 4, crimson=False)
    shelf_mushroom(mc, 21, 16, 8, 4, crimson=True)
    shelf_mushroom(mc, 19, 21, 7, 4, crimson=False)
    shelf_mushroom(mc, 23, 23, 7, 3, crimson=True)
    shelf_mushroom(mc, 4, 23, 6, 3, crimson=False)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-log-hollow-crawl.png": build_log_hollow_crawl,
        "bd-eco-log-crossed-pair.png": build_log_crossed_pair,
        "bd-eco-stump-sprouting.png": build_stump_sprouting,
        "bd-eco-stump-mushroom-ring.png": build_stump_mushroom_ring,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
