#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se04_b04.

World: sengoku_edo / Category: se04_ninja_port_festival / Batch: se04_b04
Title: 사무라이 저택 정원·고급 소품·계절 장식 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT / "src", OBJGEN_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
RGBA = tuple[int, int, int, int]


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_organic_pine_cluster(
    c: Canvas,
    lobes: list[tuple[int, int, int, int]],
    shade_ramp: list[RGBA],
    accent_ramp: list[RGBA],
    clip_box: tuple[int, int, int, int] | None = None,
) -> None:
    """Paint irregular multi-lobed organic pine/foliage puffs with needle tufts and top-left lighting.

    lobes: list of (cx, cy, rx, ry) overlapping irregular sub-puffs.
    shade_ramp: [deep_outline, dark_pocket, mid_dark, mid, lit, bright_tip]
    """
    pts: dict[tuple[int, int], tuple[int, int]] = {}
    for idx, (lx, ly, rx, ry) in enumerate(lobes):
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                x, y = lx + dx, ly + dy
                if clip_box is not None:
                    if not (clip_box[0] <= x <= clip_box[2] and clip_box[1] <= y <= clip_box[3]):
                        continue
                # Asymmetric jagged pine-needle boundary modulation
                ang_hash = ((dx * 7 + dy * 13 + idx * 5) % 5) - 2
                dist = (dx * dx) / max(1.0, (rx + 0.35) ** 2) + (dy * dy) / max(1.0, (ry + 0.35) ** 2)
                if dist <= 1.0 + 0.12 * ang_hash:
                    pts[(x, y)] = (lx, ly)
        # Irregular radiating pine needle tips around upper-left / side fans
        for ndx, ndy in ((-rx - 1, 0), (-rx, -1), (rx + 1, 0), (0, -ry - 1), (-rx + 1, -ry)):
            nx, ny = lx + ndx, ly + ndy
            if clip_box is None or (clip_box[0] <= nx <= clip_box[2] and clip_box[1] <= ny <= clip_box[3]):
                pts[(nx, ny)] = (lx, ly)

    for (x, y), (lx, ly) in pts.items():
        has_up = (x, y - 1) in pts
        has_dn = (x, y + 1) in pts
        has_lf = (x - 1, y) in pts
        has_rt = (x + 1, y) in pts
        rel_light = (lx - x) + (ly - y) * 1.4
        tex = (x * 3 + y * 5) % 4

        if not has_dn and has_up:
            col = shade_ramp[0]
        elif not has_rt and y > ly:
            col = shade_ramp[1]
        elif not has_up and x <= lx + 1:
            col = shade_ramp[5] if tex == 0 else shade_ramp[4]
        elif not has_lf and y <= ly:
            col = shade_ramp[4] if tex != 3 else accent_ramp[4]
        elif rel_light >= 1.8:
            col = shade_ramp[5] if tex == 1 else (accent_ramp[4] if tex == 2 else shade_ramp[4])
        elif rel_light >= 0.2:
            col = shade_ramp[3] if tex != 0 else accent_ramp[3]
        elif rel_light >= -1.4:
            col = shade_ramp[2] if tex != 2 else accent_ramp[2]
        else:
            col = shade_ramp[1] if tex != 0 else shade_ramp[0]
        c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. se-w04-man-koi (2x4 = 32x64, Class A)
# 잉어 깃발(고이노보리) 펄럭이는 단오 장대
# Tall bamboo pole flying vibrant crimson, indigo, and gold cloth carp streamers.
# ---------------------------------------------------------------------------
def make_man_koi() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    stn = R["stone"]
    flg = R["flagstone"]
    ced = R["cedar"]
    wod = R["wood"]
    mid = R["midori"]
    grn = R["green"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    tel = R["teal"]
    red = R["red"]
    mapl = R["maple"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stone flagpole base
    c.rect(2, 60, 14, 62, asp[0])
    c.hline(3, 13, 63, asp[1])

    # --- 1) Carved Granite Flagpole Pedestal & Timber Collar (x=2..13, y=51..61) ---
    c.rect(2, 52, 13, 61, stn[0])
    # 3/4 Top chiselled granite plane (y=52..55)
    c.rect(3, 53, 12, 55, stn[4])
    c.hline(3, 11, 53, stn[6])
    c.vline(3, 53, 55, stn[5])
    # Front granite block face (y=56..60)
    c.rect(3, 56, 12, 60, stn[2])
    c.hline(3, 12, 56, stn[5])
    c.vline(3, 56, 60, stn[3])
    c.px(5, 58, flg[3])
    c.px(9, 59, stn[1])

    # Timber pole socket & braided hemp lashing (x=5..10, y=48..54)
    c.rect(5, 48, 10, 54, wod[1])
    c.rect(6, 49, 9, 53, ced[3])
    c.vline(6, 49, 53, ced[5])
    c.hline(5, 10, 50, cha[6])
    c.hline(5, 10, 52, cha[5])

    # --- 2) Tall Segmented Bamboo Pole & Golden Yaguruma Arrow-Wheel Finial (x=6..8, y=1..50) ---
    for y in range(6, 50):
        is_node = (y % 7 == 0)
        if is_node:
            c.px(6, y, yel[5])
            c.px(7, y, grn[4])
            c.px(8, y, mid[2])
        else:
            c.px(6, y, mid[6] if y < 30 else grn[4])
            c.px(7, y, grn[3])
            c.px(8, y, mid[1])

    # Golden Kaiten-dama ball & spoked Yaguruma wind-wheel at apex (x=4..10, y=1..6)
    c.rect(6, 1, 8, 2, org[5])
    c.px(6, 1, yel[5])
    # Spoked arrow wheel (y=3..6, x=4..10)
    c.frame(4, 3, 10, 6, org[4])
    c.hline(5, 9, 3, yel[5])
    c.vline(7, 3, 6, cha[7])
    c.px(5, 4, cha[6])
    c.px(9, 5, cha[5])

    # Fine white halyard rigging cord along right edge of pole
    for y in range(7, 48, 2):
        c.px(9, y, crm[5])

    # --- 3) Top 5-Color Fukinagashi Windsock Streamer (x=9..28, y=7..13) ---
    # Golden mouth ring & bridle cords
    c.px(9, 9, crm[5])
    c.px(9, 11, crm[4])
    c.vline(10, 8, 12, cha[7])
    c.vline(11, 8, 12, org[4])
    ribbon_cols = [
        (red[3], red[4]),
        (blu[3], blu[4]),
        (org[4], yel[5]),
        (whi[5], whi[6]),
        (grn[3], grn[4]),
    ]
    for r_idx, (c_base, c_hi) in enumerate(ribbon_cols):
        base_y = 8 + r_idx
        max_rx = 28 - (r_idx % 2) * 2
        for x in range(12, max_rx + 1):
            wave = int(round(0.8 * math.sin((x - 12) * 0.55 + r_idx * 0.5)))
            yy = base_y + wave
            c.px(x, yy, c_hi if (x + r_idx) % 3 == 0 else c_base)

    # Helper to paint a billowing cloth Koinobori carp streamer
    def draw_carp(
        y_mid: int,
        x_end: int,
        half_h: int,
        dark_c: RGBA,
        body_c: RGBA,
        lit_c: RGBA,
        belly_c: RGBA,
        scale_hi: RGBA,
        fin_c: RGBA,
    ) -> None:
        # Bridle cords from pole (x=9..10) to golden mouth hoop (x=11)
        c.px(9, y_mid - 1, crm[5])
        c.px(9, y_mid + 1, crm[4])
        c.px(10, y_mid - 2, crm[5])
        c.px(10, y_mid + 2, crm[4])
        c.vline(11, y_mid - half_h + 1, y_mid + half_h - 1, cha[7])
        c.px(11, y_mid - half_h + 1, yel[5])
        c.vline(12, y_mid - half_h + 1, y_mid + half_h - 1, org[3])

        body_len = max(1, x_end - 12)
        for x in range(13, x_end + 1):
            t = (x - 13) / body_len
            wave = int(round(1.1 * math.sin(t * math.pi * 2.0)))
            cy = y_mid + wave
            # Taper toward caudal peduncle then flare at forked tail
            if x >= x_end - 2:
                hh = half_h
            elif t > 0.68:
                hh = max(2, half_h - 2)
            elif t > 0.42:
                hh = max(2, half_h - 1)
            else:
                hh = half_h

            top_y = cy - hh
            bot_y = cy + hh

            # Forked tail notch at the trailing 2 columns
            for y in range(top_y, bot_y + 1):
                if x == x_end and abs(y - cy) <= 1:
                    continue
                if x == x_end - 1 and y == cy:
                    continue

                if y == top_y:
                    col = lit_c if x < x_end - 2 else fin_c
                elif y == bot_y:
                    col = dark_c
                elif x >= x_end - 2:
                    col = fin_c if (x + y) % 2 == 0 else body_c
                elif y == top_y + 1:
                    col = lit_c
                elif y == bot_y - 1:
                    col = belly_c
                else:
                    # Crescent golden/contrasting carp scale arcs along mid-flank
                    is_scale = (x >= 17 and ((x - 17) % 3 == 0) and ((y - top_y) % 2 == 0))
                    col = scale_hi if is_scale else body_c
                c.px(x, y, col)

            # Fluttering dorsal fin ridge along upper mid-back
            if 17 <= x <= 17 + max(3, body_len // 3):
                c.px(x, top_y - 1, fin_c if x % 2 == 0 else scale_hi)
            # Lower pectoral/ventral fin tuft
            if 16 <= x <= 18:
                c.px(x, bot_y + 1, fin_c)

        # Crisp large circular Koinobori carp eye (x=14..15, around y_mid-1..y_mid)
        c.rect(14, y_mid - 1, 15, y_mid, whi[6])
        c.px(15, y_mid, kur[0])
        c.px(13, y_mid - 2, yel[5])
        # Gill arc behind eye
        c.vline(16, y_mid - half_h + 2, y_mid + half_h - 2, scale_hi)

    # --- 4) Three Tiered Carp Streamers: Black/Indigo Magoi, Crimson Higoi, Cobalt Kogoi ---
    # Father carp (Magoi): deep kuro-indigo with gleaming gold scales (x=9..30, y=16..26)
    draw_carp(
        y_mid=20,
        x_end=30,
        half_h=4,
        dark_c=kur[0],
        body_c=kur[2],
        lit_c=nav[3],
        belly_c=kur[4],
        scale_hi=cha[7],
        fin_c=org[4],
    )

    # Mother carp (Higoi): vibrant crimson-vermilion with golden-cream scales (x=9..28, y=28..38)
    draw_carp(
        y_mid=32,
        x_end=28,
        half_h=4,
        dark_c=mapl[1],
        body_c=red[2],
        lit_c=red[4],
        belly_c=org[4],
        scale_hi=yel[5],
        fin_c=org[5],
    )

    # Young carp (Kogoi): bright Edo cobalt-teal with white-gold shimmer (x=9..24, y=40..48)
    draw_carp(
        y_mid=43,
        x_end=24,
        half_h=3,
        dark_c=blu[1],
        body_c=blu[3],
        lit_c=tel[4],
        belly_c=blu[5],
        scale_hi=whi[6],
        fin_c=cha[7],
    )

    return c


# ---------------------------------------------------------------------------
# 2. se-w04-man-kado (3x3 = 48x48, Class A)
# 새해 현관 대나무·소나무 장식 카도마쓰 한 쌍
# Festive New Year pair of cut-bamboo and pine-bough kadomatsu entrance arrangements.
# ---------------------------------------------------------------------------
def make_man_kado() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    whi = R["white"]
    crm = R["cream"]
    wod = R["wood"]
    asp = R["asphalt"]

    def draw_single_kadomatsu(cx: int, mirror: bool) -> None:
        # Ground contact shadow beneath circular straw-wrapped barrel base
        c.rect(cx - 9, 43, cx + 9, 45, asp[0])
        c.hline(cx - 7, cx + 7, 46, asp[1])

        # --- 1) Stone/Lacquer Plinth & Woven Straw Komo Barrel Base (y=29..44) ---
        # Low dark stone plinth disk (y=42..44)
        c.rect(cx - 8, 42, cx + 8, 44, stn[1])
        c.hline(cx - 7, cx + 7, 42, stn[4])
        c.hline(cx - 8, cx + 8, 44, kur[0])

        # Cylindrical woven straw komo mat wrap (x=cx-7..cx+7, y=29..42)
        for y in range(29, 43):
            for x in range(cx - 7, cx + 8):
                dx = x - cx
                if abs(dx) == 7 and y in (29, 42):
                    continue
                if abs(dx) == 7:
                    col = cha[2] if dx > 0 else cha[4]
                elif dx <= -3:
                    col = yel[5] if (x + y) % 2 == 0 else cha[7]
                elif dx <= 2:
                    col = cha[6] if (y % 2 == 0) else yel[3]
                else:
                    col = cha[5] if (x + y) % 2 == 0 else cha[3]
                c.px(x, y, col)

        # Scalloped upper straw fringe collar at y=29
        for x in range(cx - 6, cx + 7):
            c.px(x, 29, yel[5] if x % 2 == 0 else cha[6])

        # Three ceremonial black-dyed palm-rope horizontal bindings (nawa, y=32, 36, 40)
        # "7-5-3" festive binding rhythm with red-and-white mizuhiki plum-blossom knot on front
        for ry in (32, 36, 40):
            c.hline(cx - 7, cx + 7, ry, kur[1])
            c.px(cx - 5, ry, kur[3])
            c.px(cx - 3, ry, kur[3])
            c.px(cx + 6, ry, kur[0])

        # Auspicious red-and-white mizuhiki ume-musubi knot & gold tassel on front center (y=34..38)
        knot_x = cx + (1 if not mirror else -1)
        c.px(knot_x - 1, 35, red[4])
        c.px(knot_x + 1, 35, whi[6])
        c.px(knot_x, 35, org[5])
        c.px(knot_x - 1, 36, red[3])
        c.px(knot_x + 1, 36, crm[5])
        c.px(knot_x, 37, cha[7])
        c.px(knot_x, 38, org[4])

        # --- 2) Organic Irregular Multi-Lobed Pine Boughs (Matsu) Erupting Around Rim (y=15..30) ---
        s = -1 if mirror else 1
        lobes = [
            (cx - 6 * s, 25, 4, 3),
            (cx + 6 * s, 25, 4, 3),
            (cx - 4 * s, 21, 4, 3),
            (cx + 5 * s, 21, 3, 3),
            (cx - 8 * s, 27, 3, 2),
            (cx + 8 * s, 27, 3, 2),
            (cx, 24, 5, 4),
            (cx - 2 * s, 18, 3, 3),
            (cx + 3 * s, 19, 3, 2),
        ]
        pine_ramp = [fol[0], fol[1], fol[2], grn[3], fol[5], grn[5]]
        acc_ramp = [mid[1], mid[2], mos[3], mid[4], grn[4], fol[6]]
        draw_organic_pine_cluster(c, lobes, pine_ramp, acc_ramp, clip_box=(cx - 10, 14, cx + 10, 30))

        # --- 3) Tall Triplet Diagonally-Cut Smiling Bamboo Culms (Sogi-take, y=3..24) ---
        # Center tallest culm + two flanking culms facing inward/forward
        stalks = [
            # (sx0, width, y_top, y_bot)
            (cx - 5 if not mirror else cx + 2, 4, 8, 23),   # outer medium stalk
            (cx + 2 if not mirror else cx - 5, 4, 10, 24),  # inner lower stalk
            (cx - 2, 5, 3, 22),                             # center tallest stalk
        ]
        for sx0, sw, yt, yb in stalks:
            cut_h = sw + 1
            # Cylindrical green bamboo culm below diagonal bevel cut
            for y in range(yt + 2, yb + 1):
                is_node = ((y - yb) % 6 == 0 and y > yt + cut_h)
                for dx in range(sw):
                    x = sx0 + dx
                    if dx == 0:
                        bcol = yel[4] if is_node else grn[4]
                    elif dx == 1:
                        bcol = grn[5] if is_node else mid[6]
                    elif dx == sw - 1:
                        bcol = fol[1]
                    else:
                        bcol = grn[3] if not is_node else mid[5]
                    c.px(x, y, bcol)

            # Crisp 3/4 diagonal bevel cut ("warai-take" smiling bamboo oval opening facing viewer!)
            for dy in range(cut_h + 1):
                y = yt + dy
                # Oval narrows at top tip & bottom lip, full width across middle
                margin = 1 if dy in (0, cut_h) else 0
                for dx in range(margin, sw - margin):
                    x = sx0 + dx
                    is_rim = (dy == 0 or dy == cut_h or dx == margin or dx == sw - 1 - margin)
                    if is_rim:
                        c.px(x, y, yel[5] if dx <= sw // 2 else crm[4])
                    else:
                        # Dark hollow bamboo interior chamber with Bamboo septum smile arc
                        c.px(x, y, wod[1] if dy < cut_h - 1 else cha[6])

        # --- 4) Festive Red & White Plum Blossoms (Ume) & Ornamental Habotan Rosette ---
        # Habotan (ornamental New Year cabbage rosette) nestled at front-center rim (y=26..29)
        c.ellipse(cx, 27.5, 2.6, 1.8, pnk[3])
        c.px(cx - 1, 27, whi[6])
        c.px(cx, 27, pnk[5])
        c.px(cx + 1, 28, red[3])
        # Red & white Ume plum blossoms & golden straw ears tucked into pine boughs
        ume_spots = [
            (cx - 6 * s, 23, red[4], whi[6]),
            (cx + 5 * s, 24, whi[6], red[4]),
            (cx - 3 * s, 19, pnk[5], red[3]),
            (cx + 6 * s, 20, red[4], yel[5]),
        ]
        for ux, uy, c_main, c_dot in ume_spots:
            c.px(ux, uy, c_main)
            c.px(ux + 1, uy, c_dot)
            c.px(ux, uy + 1, c_dot)
        # Golden-red Nanten (heavenly bamboo) berry clusters at lower sides
        for bx, by in ((cx - 7 * s, 27), (cx - 6 * s, 28), (cx + 7 * s, 27)):
            c.px(bx, by, red[3])
        # Diagonal golden稻穂 / fan accent twig at outer shoulder
        c.px(cx - 8 * s, 18, cha[7])
        c.px(cx - 7 * s, 19, yel[5])

    # Pair of Kadomatsu flanking mansion entrance (left cx=12, right cx=35)
    draw_single_kadomatsu(12, mirror=False)
    draw_single_kadomatsu(35, mirror=True)

    return c


# ---------------------------------------------------------------------------
# 3. se-w04-man-tana (3x4 = 48x64, Class B)
# 오색 소원 종이 매단 칠석 대나무(다나바타)
# Graceful potted bamboo branch fluttering with colorful paper tanzaku wish strips.
# ---------------------------------------------------------------------------
def make_man_tana() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    til = R["tile"]
    nav = R["navy"]
    blu = R["blue"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    stn = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    tel = R["teal"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath ceramic planter pot
    c.rect(14, 59, 33, 61, asp[0])
    c.hline(16, 31, 62, asp[1])

    # --- 1) Glazed Indigo-Celadon Samurai Courtyard Planter Pot (x=15..32, y=46..60) ---
    # 3/4 Top oval ceramic rim & mossy river-pebble soil bed (y=46..50)
    c.rect(15, 47, 32, 50, nav[0])
    c.px(15, 47, None)
    c.px(32, 47, None)
    c.rect(16, 47, 31, 49, til[5])
    c.hline(17, 29, 47, til[6])
    # Moss & white river pebbles inside pot mouth (x=17..30, y=48..49)
    for x in range(17, 31):
        c.px(x, 48, mos[3] if x % 2 == 0 else mos[2])
        c.px(x, 49, stn[5] if x % 3 == 0 else mos[1])

    # Tapered glazed porcelain body with golden crest & brass rim band (y=50..60)
    for y in range(50, 60):
        inset = 0 if y < 53 else (1 if y < 57 else 2)
        x0, x1 = 15 + inset, 32 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = nav[0]
            elif y == 50:
                col = cha[6] if x < 26 else cha[4]
            elif x <= x0 + 3:
                col = til[5] if y < 56 else til[4]
            elif x <= x0 + 8:
                col = til[3]
            else:
                col = til[2] if x < x1 - 2 else til[1]
            c.px(x, y, col)
    # Golden wave/cloud motif painted across glazed pot belly (y=53..55)
    for gx, gy, gc in ((21, 54, cha[7]), (22, 53, yel[5]), (23, 54, cha[7]), (24, 55, org[4]), (25, 54, cha[6])):
        c.px(gx, gy, gc)
    # Carved dark stand feet at y=59..60
    c.rect(17, 59, 20, 60, kur[1])
    c.rect(27, 59, 30, 60, kur[0])

    # --- 2) Graceful Arching Main Bamboo Culm & Sweeping Side Branches (y=3..48) ---
    def culm_x(y: int) -> int:
        # Gentle natural S-curve from pot center (23, 48) arching up to tip (24, 4)
        return int(round(23.2 - 1.8 * math.sin((48 - y) / 44.0 * math.pi * 1.15)))

    for y in range(4, 49):
        cx = culm_x(y)
        is_node = (y % 6 == 0)
        if y >= 26:
            c.px(cx - 1, y, yel[5] if is_node else grn[4])
            c.px(cx, y, mid[6] if is_node else grn[3])
            c.px(cx + 1, y, fol[1])
        else:
            c.px(cx, y, yel[5] if is_node else grn[4])
            c.px(cx + 1, y, grn[2] if not is_node else mid[5])

    # Sweeping fine bamboo branches arching outward left & right
    branches = [
        # (start_y, points_list)
        [(22, 39), (19, 37), (15, 36), (11, 36), (8, 37)],
        [(23, 35), (27, 33), (32, 32), (37, 32), (41, 34)],
        [(21, 27), (17, 25), (12, 24), (8, 24), (5, 26)],
        [(22, 23), (27, 21), (33, 19), (38, 19), (43, 21)],
        [(22, 15), (17, 13), (12, 12), (8, 13)],
        [(23, 12), (28, 10), (34, 9), (39, 11)],
        [(23, 7), (21, 5), (18, 4)],
        [(24, 6), (27, 4), (30, 4)],
    ]
    for pts in branches:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0, x1, y1, grn[3] if y0 < 25 else mid[4])

    # --- 3) Organic Irregular Multi-Lobed Bamboo Foliage Clusters (Sasa-ba) ---
    leaf_lobes = [
        # Upper crown clusters
        (18, 5, 3, 2), (22, 4, 3, 2), (28, 5, 3, 2), (31, 6, 2, 2),
        # Upper-left & upper-right boughs
        (9, 13, 3, 2), (13, 11, 3, 2), (17, 13, 2, 2),
        (33, 9, 3, 2), (38, 10, 3, 2), (29, 10, 2, 2),
        # Mid-left & mid-right boughs
        (6, 25, 3, 2), (11, 23, 4, 2), (16, 24, 3, 2),
        (32, 19, 4, 2), (37, 18, 3, 2), (42, 20, 3, 2),
        # Lower-left & lower-right boughs
        (9, 36, 3, 2), (14, 35, 3, 2), (18, 37, 2, 2),
        (31, 31, 3, 2), (36, 31, 4, 2), (40, 33, 3, 2),
    ]
    bamboo_ramp = [fol[0], fol[1], grn[2], grn[3], grn[4], grn[5]]
    bamboo_acc = [mid[1], mid[2], mid[4], fol[4], mid[6], yel[4]]
    draw_organic_pine_cluster(c, leaf_lobes, bamboo_ramp, bamboo_acc, clip_box=(2, 1, 45, 43))

    # Redraw slender sunlit bamboo culm highlights so trunk stays readable through leaves
    for y in range(8, 48):
        cx = culm_x(y)
        c.px(cx, y, yel[4] if y % 6 == 0 else grn[4])

    # --- 4) Five-Color Fluttering Tanzaku Wish Strips & Origami Streamers (Goshiki) ---
    # Traditional 5-elements Tanabata colors: crimson/pink, gold/yellow, cobalt/blue, pure white, teal-green
    def draw_tanzaku(tx: int, ty_knot: int, length: int, hi_c: RGBA, mid_c: RGBA, sh_c: RGBA, sway: int) -> None:
        # Silk hanging thread from bamboo branch
        c.px(tx, ty_knot, whi[5])
        c.px(tx, ty_knot + 1, crm[4])
        y0 = ty_knot + 2
        for dy in range(length):
            y = y0 + dy
            shift = sway if dy >= length // 2 else 0
            x_left = tx - 1 + shift
            c.px(x_left, y, hi_c if dy < length - 1 else mid_c)
            # Tiny vertical ink calligraphy brush strokes down center of wish paper
            if 1 <= dy <= length - 2 and dy % 2 == 1:
                c.px(x_left + 1, y, ink[1])
            else:
                c.px(x_left + 1, y, mid_c)
            c.px(x_left + 2, y, sh_c)

    tanzaku_specs = [
        # Upper tier
        (11, 13, 7, pnk[5], pnk[3], pnk[2], -1),
        (17, 13, 6, yel[5], org[4], cha[5], 0),
        (30, 10, 7, whi[6], crm[5], crm[3], 1),
        (38, 11, 7, blu[5], blu[3], blu[2], 1),
        # Middle tier
        (7, 25, 7, red[5], red[3], red[1], -1),
        (14, 24, 8, tel[5], tel[3], tel[2], 0),
        (27, 21, 7, pnk[5], red[3], red[2], 0),
        (34, 19, 8, yel[5], yel[3], cha[5], 1),
        (42, 21, 7, whi[6], whi[4], crm[3], 1),
        # Lower tier
        (10, 36, 7, blu[5], blu[3], nav[2], -1),
        (17, 37, 6, yel[5], org[4], org[3], 0),
        (31, 32, 7, red[5], red[3], mapl[2], 0),
        (39, 33, 7, tel[5], tel[3], grn[2], 1),
    ]
    for spec in tanzaku_specs:
        draw_tanzaku(*spec)

    # Festive Kusudama / Fukinagashi diamond paper lantern ornament hanging at (20, 26..34) & (36, 22..29)
    for kx, ky, top_c, rib_c in ((19, 27, red[4], pnk[5]), (36, 35, org[5], whi[6])):
        c.px(kx, ky - 1, whi[5])
        c.rect(kx - 1, ky, kx + 1, ky + 2, top_c)
        c.px(kx, ky, yel[5])
        for ry in range(ky + 3, ky + 7):
            c.px(kx - 1, ry, rib_c if ry % 2 == 0 else whi[6])
            c.px(kx + 1, ry, top_c if ry % 2 == 1 else yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. se-w04-man-moon (3x2 = 48x32, Class A)
# 달맞이 억새·경단 올린 툇마루 쓰키미 상
# Low wooden veranda stand holding a pyramid of white moon-viewing dumplings and pampas grass.
# ---------------------------------------------------------------------------
def make_man_moon() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    tel = R["teal"]
    grn = R["green"]
    mid = R["midori"]
    blu = R["blue"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath veranda Tsukimi table
    c.rect(4, 28, 43, 29, asp[0])
    c.hline(6, 41, 30, asp[1])

    # --- 1) Low Polished Cypress & Dark-Lacquer Veranda Offering Stand (x=4..43, y=15..29) ---
    c.rect(4, 15, 43, 23, kur[0])
    # 3/4 Top wooden table plane (x=5..42, y=16..21)
    c.rect(5, 16, 42, 21, fwd[3])
    c.hline(5, 40, 16, fwd[5])
    c.vline(5, 16, 21, fwd[4])
    # Subtle woodplank grain lines & crimson silk runner cloth in center
    for gx in range(7, 41, 5):
        c.hline(gx, min(41, gx + 2), 18, fwd[4])
    c.hline(5, 42, 21, ced[5])

    # Crimson & gold brocade altar mat under the Sanbo dumpling tray (x=13..29, y=17..21)
    c.rect(13, 17, 29, 21, red[2])
    c.frame(13, 17, 29, 21, cha[6])
    # Front drape flap of brocade cloth hanging over front apron (x=16..26, y=22..24)
    c.rect(16, 22, 26, 24, red[2])
    c.hline(16, 26, 24, cha[6])
    c.px(21, 23, yel[5])

    # Front carved apron & sturdy bracket legs (y=22..29)
    c.hline(5, 42, 22, dwd[3])
    c.hline(5, 42, 23, kur[1])
    # Left & right sculpted panel legs (x=5..10 and x=37..42, y=23..29)
    for lx0 in (5, 37):
        c.rect(lx0, 23, lx0 + 5, 28, kur[0])
        c.rect(lx0 + 1, 23, lx0 + 4, 28, dwd[2] if lx0 == 5 else dwd[1])
        c.px(lx0 + 1, 28, cha[6])
        c.px(lx0 + 4, 28, cha[5])
        # Traditional ceremonial cutout window in leg panel
        c.rect(lx0 + 2, 25, lx0 + 3, 26, asp[0])
    # Open veranda clearance under center of table (x=11..36, y=25..28)

    # --- 2) Unpainted Hinoki Sanbo Tray & Pyramid of 15 White Tsukimi-Dango (x=15..27, y=5..19) ---
    # Sanbo square hollow pedestal neck (x=18..24, y=14..19)
    c.rect(18, 14, 24, 19, ced[2])
    c.rect(19, 14, 23, 18, ced[5])
    # Traditional heart/bell ceremonial cutout (kurigata) on front of Sanbo stand
    c.rect(20, 16, 22, 17, ced[1])
    c.px(21, 15, ced[1])
    # Flared Sanbo top tray rim (x=15..27, y=11..14)
    c.rect(15, 11, 27, 14, ced[2])
    c.rect(16, 11, 26, 13, ced[6])
    c.hline(16, 26, 13, ced[4])
    # Crisp white kaishi folded ceremonial paper lining the tray (plump corners peeking out)
    c.px(15, 12, whi[6])
    c.px(27, 12, crm[5])

    # 3D Pyramid of plump white Tsukimi-dango rice dumplings (3 tiers: base row 4, mid row 3, top 2, apex 1)
    def draw_dango(dx: int, dy: int) -> None:
        # 3x3 plump glowing white mochi sphere with top-left moonlit sheen & warm cream lower-right shade
        c.rect(dx, dy, dx + 2, dy + 2, whi[5])
        c.px(dx, dy, whi[6])
        c.px(dx + 1, dy, whi[6])
        c.px(dx, dy + 1, whi[6])
        c.px(dx + 2, dy + 1, crm[4])
        c.px(dx + 1, dy + 2, crm[4])
        c.px(dx + 2, dy + 2, crm[2])

    # Back-to-front painter's order for crisp overlapping dumpling pyramid
    for bx in (16, 19, 22, 24):
        draw_dango(bx, 9)
    for bx in (17, 20, 23):
        draw_dango(bx, 10)
    for mx in (18, 21, 23):
        draw_dango(mx, 7)
    for mx in (19, 22):
        draw_dango(mx, 8)
    draw_dango(20, 5)  # Crowning apex moon-dumpling!

    # --- 3) Autumn Harvest Persimmon (Kaki), Chestnuts & Moonlit Sake Cup on Left (x=6..14, y=13..20) ---
    # Vermilion lacquer dish (x=6..12, y=16..19)
    c.rect(6, 17, 12, 19, mapl[1])
    c.hline(7, 11, 17, red[3])
    # Plump orange autumn persimmon (x=7..9, y=14..17) with green calyx leaf
    c.rect(7, 15, 9, 17, org[3])
    c.px(7, 15, org[5])
    c.px(8, 15, org[4])
    c.px(8, 14, grn[3])
    # Two glossy roasted chestnuts (x=10..11, y=16..17)
    c.px(10, 16, cha[4])
    c.px(11, 16, cha[3])
    c.px(10, 17, cha[6])
    # Small white porcelain sake cup & flask on table behind/beside dish (x=11..13, y=13..16)
    c.rect(12, 13, 13, 16, whi[5])
    c.px(12, 13, whi[6])
    c.px(13, 13, yel[5])  # golden full-moon reflection in sake cup!

    # --- 4) Oribe-Glazed Vase & Arching Golden Susuki Pampas Grass Plumes on Right (x=31..44, y=1..20) ---
    # Tall slender Oribe green-and-dark ceramic flower vase resting on right end of stand (x=33..38, y=11..20)
    c.rect(34, 11, 37, 13, tel[1])
    c.hline(34, 36, 11, tel[4])
    c.rect(33, 13, 38, 19, tel[1])
    c.rect(34, 13, 36, 18, tel[3])
    c.vline(34, 13, 17, tel[5])
    c.hline(34, 37, 19, kur[1])
    c.px(36, 16, cha[6])  # drip-glaze kiln accent

    # Slender arching green Susuki grass stems & blades rising from vase throat (x=35..36, y=11)
    blade_arcs = [
        [(35, 11), (33, 9), (31, 8), (29, 9)],
        [(37, 11), (39, 9), (41, 9), (43, 11)],
        [(35, 10), (34, 7), (32, 4)],
        [(36, 10), (37, 6), (39, 3)],
        [(36, 10), (38, 8), (41, 6)],
    ]
    for pts in blade_arcs:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], grn[3] if i == 0 else mid[4])

    # Organic feathery golden-silver Susuki pampas plumes arching left and right (y=1..9)
    plume_clusters = [
        # Left-arching golden plume (x=28..34, y=2..6)
        [(33, 5), (32, 4), (31, 3), (30, 3), (29, 4), (28, 5), (31, 4), (30, 2), (32, 3)],
        # Center-tall plume (x=35..38, y=1..5)
        [(36, 5), (36, 4), (36, 3), (35, 2), (36, 1), (37, 2), (37, 3), (35, 3)],
        # Upper-right arching plume (x=38..44, y=2..6)
        [(38, 5), (39, 4), (40, 3), (41, 2), (42, 3), (43, 4), (44, 5), (41, 3), (42, 4)],
        # Lower-right feathery plume (x=40..45, y=6..9)
        [(40, 7), (41, 6), (42, 6), (43, 7), (44, 8), (42, 7)],
    ]
    for p_idx, p_pts in enumerate(plume_clusters):
        for idx, (px_x, px_y) in enumerate(p_pts):
            if idx % 3 == 0:
                pcol = yel[5]
            elif idx % 3 == 1:
                pcol = crm[6] if p_idx % 2 == 0 else cha[7]
            else:
                pcol = cha[6]
            c.px(px_x, px_y, pcol)

    # Autumn wildflower accents tucked at vase rim: Kikyō blue bellflower & Hagi pink bush-clover
    c.px(33, 10, blu[4])
    c.px(34, 9, blu[5])
    c.px(38, 10, pnk[4])
    c.px(39, 11, pnk[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w04-man-bell (2x2 = 32x32, Class A)
# 저택 현관 청동 징·나무 방문 알림대
# Polished bronze visitor gong suspended in a lacquered samurai entryway frame.
# ---------------------------------------------------------------------------
def make_man_bell() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    red = R["red"]
    mapl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow under splayed stand feet
    c.rect(4, 28, 11, 29, asp[0])
    c.rect(20, 28, 27, 29, asp[0])
    c.hline(10, 21, 29, asp[1])

    # --- 1) Lacquered Samurai Entryway Gong Frame (Torii-inspired Dora-dai, x=3..28, y=3..29) ---
    # Twin splayed 3/4 shoe feet (x=4..10 and x=21..27, y=25..28)
    for fx0 in (4, 21):
        c.rect(fx0, 25, fx0 + 6, 28, kur[0])
        c.hline(fx0 + 1, fx0 + 5, 25, kur[4] if fx0 == 4 else kur[3])
        c.hline(fx0 + 1, fx0 + 5, 26, kur[2])
        c.px(fx0 + 1, 27, cha[6])
        c.px(fx0 + 5, 27, cha[5])

    # Lower horizontal threshold tie-beam (x=8..23, y=25..26)
    c.hline(8, 23, 25, kur[3])
    c.hline(8, 23, 26, kur[1])
    c.rect(14, 25, 17, 26, cha[6])  # center brass fitting

    # Twin upright lacquered pillars (x=6..8 and x=23..25, y=6..26)
    for px0, lit in ((6, True), (23, False)):
        c.rect(px0, 6, px0 + 2, 26, kur[0])
        c.vline(px0 + 1, 6, 25, kur[3] if lit else kur[2])
        c.vline(px0, 6, 25, kur[4] if lit else kur[1])
        # Brass collar bands mid-pillar & top neck
        c.hline(px0, px0 + 2, 10, cha[6] if lit else cha[5])
        c.hline(px0, px0 + 2, 22, cha[6] if lit else cha[5])

    # Secondary crimson-lacquered nuki crossbeam beneath top rail (x=5..26, y=8..9)
    c.hline(5, 26, 8, red[3])
    c.hline(5, 26, 9, mapl[1])
    # Central golden clan mon plaque between top beam and nuki (x=14..17, y=6..9)
    c.rect(14, 6, 17, 9, org[4])
    c.px(15, 7, yel[5])
    c.px(16, 8, cha[7])

    # Overhanging curved 3/4 Kasagi top crossbeam with upturned ends & golden end-caps (x=2..29, y=3..6)
    c.px(2, 3, cha[7])
    c.px(3, 3, kur[4])
    c.px(28, 3, kur[2])
    c.px(29, 3, cha[6])
    c.rect(3, 4, 28, 6, kur[0])
    c.hline(3, 27, 4, kur[4])      # 3/4 top beam sunlit bevel
    c.hline(4, 27, 5, kur[2])
    c.px(3, 5, cha[7])             # left brass end-cap
    c.px(28, 5, cha[6])            # right brass end-cap

    # --- 2) Braided Crimson Silk Suspension Cords & Brass Hooks (y=9..12) ---
    for hx in (12, 19):
        c.px(hx, 9, cha[7])
        c.px(hx, 10, red[4])
        c.px(hx + (1 if hx == 12 else -1), 11, red[3])

    # --- 3) Polished Hammered Bronze Visitor Gong (Dora, cx=15.5, cy=16.8, radius=6.2) ---
    cx_g, cy_g = 15.5, 16.8
    for y in range(10, 24):
        for x in range(9, 23):
            dx = x - cx_g
            dy = y - cy_g
            r = math.hypot(dx, dy)
            if r <= 6.3:
                # Outer dark bronze silhouette rim
                if r >= 5.35:
                    col = cha[5] if (dx + dy) < -2.0 else (cha[1] if (dx + dy) > 2.0 else cha[2])
                # Raised hammered bevel lip (4.3 <= r < 5.35)
                elif r >= 4.25:
                    if dx + dy < -2.5:
                        col = yel[5]
                    elif dx + dy < 0.5:
                        col = cha[7]
                    else:
                        col = cha[3]
                # Recessed concentric ring groove (3.4 <= r < 4.25)
                elif r >= 3.4:
                    col = cha[3] if (dx + dy) < 0 else cha[2]
                # Main mirror-polished bronze face (1.85 < r < 3.4)
                elif r > 1.85:
                    # Diagonal metallic sheen band across bronze disk
                    diag = dx * 0.8 + dy
                    if -2.2 <= diag <= -0.6:
                        col = cha[7]
                    elif diag < -2.2:
                        col = cha[6]
                    elif diag <= 1.4:
                        col = org[4] if (x + y) % 2 == 0 else cha[5]
                    else:
                        col = cha[4]
                # Central raised striking boss (Tsukiza, r <= 1.85)
                else:
                    if dx <= 0 and dy <= 0:
                        col = yel[5]
                    elif dx + dy <= 0.8:
                        col = org[5]
                    else:
                        col = org[3]
                c.px(x, y, col)

    # --- 4) Suspended Wooden Striker Mallet (Shumoku) Hanging on Right Pillar (x=25..28, y=11..21) ---
    c.px(25, 11, cha[6])           # small brass hook on right pillar outer edge
    c.px(26, 12, red[3])           # crimson hanging loop
    c.vline(26, 13, 18, ced[5])    # turned hinoki mallet shaft
    c.vline(27, 13, 18, ced[3])
    # Padded crimson-and-buckskin striking head at bottom (x=25..28, y=18..20)
    c.rect(25, 18, 28, 20, red[2])
    c.px(25, 18, crm[5])
    c.px(26, 18, red[4])
    c.px(26, 19, red[3])

    return c


# ---------------------------------------------------------------------------
# 6. se-w04-man-umbr (2x2 = 32x32, Class A)
# 손님용 기름종이 우산 꽂힌 도자기 우산통
# Tall blue-and-white porcelain hall jar holding folded red and indigo paper umbrellas.
# ---------------------------------------------------------------------------
def make_man_umbr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    ink = R["ink"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    ced = R["cedar"]
    asp = R["asphalt"]

    # Ground contact shadow beneath porcelain umbrella jar
    c.rect(8, 28, 23, 29, asp[0])
    c.hline(10, 21, 30, asp[1])

    # --- 1) Tall Blue-and-White Sometsuke Porcelain Hall Jar (x=8..23, y=12..29) ---
    # Porcelain body profile per scanline (baluster/cylindrical Edo umbrella stand)
    for y in range(13, 29):
        if y in (13, 14):
            x0, x1 = 9, 22
        elif y in (27, 28):
            x0, x1 = 9, 22
        else:
            x0, x1 = 8, 23

        for x in range(x0, x1 + 1):
            if x == x0:
                col = blu[1]
            elif x == x1:
                col = nav[0]
            elif y == 28:
                col = blu[2] if x < 17 else nav[1]
            elif x <= x0 + 2:
                col = cwh[4]
            elif x <= x0 + 5:
                col = whi[6]
            elif x <= x0 + 9:
                col = cwh[5] if y < 23 else cwh[4]
            elif x <= x1 - 3:
                col = cwh[3]
            else:
                col = cwh[1]
            c.px(x, y, col)

    # Cobalt-blue underglaze Sometsuke rim bands & traditional landscape/pine-wave painting
    # Upper cobalt fretwork collar (y=16..17) & lower double ring (y=26..27)
    for x in range(9, 23):
        if x % 2 == 1:
            c.px(x, 16, blu[3] if x < 17 else blu[2])
        c.px(x, 26, blu[3] if x < 17 else blu[2])
    # Hand-painted cobalt-blue scrolling pine/wave & crane motif on white porcelain belly (y=18..24)
    cobalt_pixels = [
        (11, 20, blu[3]), (12, 19, blu[4]), (13, 19, blu[3]), (14, 20, blu[3]),
        (12, 21, blu[2]), (13, 22, blu[3]), (14, 22, blu[4]), (15, 21, blu[3]),
        (16, 19, blu[3]), (17, 18, blu[2]), (18, 19, blu[2]), (19, 20, blu[2]),
        (17, 22, blu[2]), (18, 23, blu[1]), (19, 22, blu[2]), (20, 21, nav[2]),
        (11, 23, blu[3]), (12, 24, blu[2]), (15, 24, blu[3]), (16, 23, blu[2]),
    ]
    for bx, by, bc in cobalt_pixels:
        c.px(bx, by, bc)
    # Crisp porcelain glossy specular highlight streak on left-front shoulder
    c.vline(11, 17, 22, whi[6])

    # 3/4 Open circular porcelain mouth rim & dark interior throat (x=9..22, y=11..15)
    c.ellipse(15.5, 13.0, 6.6, 2.2, blu[3])
    c.ellipse(15.5, 13.0, 5.6, 1.5, whi[6])
    c.ellipse(15.5, 13.2, 4.6, 1.1, ink[0])

    # --- 2) Three Folded Oiled-Paper Guest Umbrellas (Bangasa & Janome-gasa, y=1..14) ---
    # (A) Center-back tall Indigo Janome-gasa umbrella (x=13..17, y=1..13)
    c.px(15, 1, cha[7])              # bamboo ferrule tip
    c.vline(15, 2, 3, kur[1])        # black waterproof rokuro cap
    for y in range(4, 14):
        c.px(13, y, nav[3])
        c.px(14, y, blu[3] if y not in (7, 8) else whi[6])
        c.px(15, y, nav[2] if y not in (7, 8) else crm[5])
        c.px(16, y, nav[1] if y not in (7, 8) else crm[3])
        c.px(17, y, nav[0])
    # Ties & bamboo handle neck peeking above rim
    c.hline(14, 16, 9, whi[6])

    # (B) Left tilted Crimson-Vermilion Janome-gasa umbrella with curved rattan handle (x=6..13, y=3..14)
    # Curved bamboo/rattan handle protruding up-left? Wait: umbrellas sit tip-down OR handle-up!
    # In Edo umbrella jars, folded bangasa are placed tip-down (handle at top so guests grab the handle!)
    # OR tip-up to drain rain; let's show classic bamboo straight handles with rattan grips at top of two
    # and folded pleated oiled-paper canopy skirts below!
    # Left crimson Janome-gasa: rattan-wrapped bamboo handle at top-left (x=7..9, y=3..6), pleated red canopy (x=8..13, y=6..14)
    c.px(7, 3, cha[7])
    c.px(8, 3, yel[5])
    c.px(8, 4, ced[5])
    c.px(9, 5, ced[4])
    for dy, y in enumerate(range(6, 15)):
        sx = 8 + dy // 3
        c.px(sx, y, red[4] if y not in (9, 10) else whi[6])
        c.px(sx + 1, y, red[3] if y not in (9, 10) else whi[5])
        c.px(sx + 2, y, red[2] if y not in (9, 10) else crm[4])
        c.px(sx + 3, y, mapl[1])

    # (C) Right tilted Amber-Gold Oiled Bangasa with clan mark (x=17..24, y=3..14)
    c.px(23, 3, yel[5])
    c.px(22, 4, cha[6])
    c.px(22, 5, ced[4])
    for dy, y in enumerate(range(6, 15)):
        sx = 20 - dy // 3
        c.px(sx - 1, y, yel[5])
        c.px(sx, y, org[5] if y != 10 else kur[1])
        c.px(sx + 1, y, org[4] if y != 10 else kur[0])
        c.px(sx + 2, y, cha[4])

    # Redraw front porcelain mouth lip (y=14..15) overlapping the bottom of inserted umbrellas!
    for x in range(10, 22):
        c.px(x, 14, whi[6] if x < 17 else cwh[4])
        c.px(x, 15, blu[3] if x < 17 else blu[2])

    return c


# ---------------------------------------------------------------------------
# 7. se-w04-man-scr (3x3 = 48x48, Class A)
# 금박 가문 문장 입구 대형 츠이타테(단폭 병풍)
# Single-panel dark-lacquered entryway standing screen painted with golden autumn maple.
# ---------------------------------------------------------------------------
def make_man_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    nav = R["navy"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    asp = R["asphalt"]

    # Ground contact shadow under wide transverse entryway screen feet
    c.rect(5, 43, 15, 45, asp[0])
    c.rect(32, 43, 42, 45, asp[0])
    c.hline(14, 33, 43, asp[1])

    # --- 1) Rear Shoe-Foot Extensions (3/4 depth behind screen panel, y=38..41) ---
    for fx0 in (7, 34):
        c.rect(fx0, 37, fx0 + 6, 40, kur[0])
        c.hline(fx0 + 1, fx0 + 5, 38, kur[2])

    # --- 2) Heavy Glossy Black-Urushi Single-Panel Standing Frame (x=5..42, y=5..40) ---
    c.rect(5, 5, 42, 40, kur[0])
    # 3/4 Top thick urushi frame bevel (y=5..7)
    c.hline(6, 41, 5, kur[2])
    c.hline(6, 39, 6, kur[4])
    c.hline(6, 41, 7, kur[1])
    # Left & right sturdy vertical stiles (x=5..8 and x=39..42)
    c.vline(6, 6, 39, kur[4])
    c.vline(7, 7, 39, kur[2])
    c.vline(40, 7, 39, kur[2])
    c.vline(41, 6, 39, kur[1])
    # Lower heavy carved frame sill (y=36..40)
    c.hline(8, 39, 36, kur[4])
    c.rect(8, 37, 39, 39, kur[1])
    # Gold karakusa maki-e scrollwork & central clasp on lower sill
    c.rect(22, 37, 25, 39, org[4])
    c.px(23, 37, yel[5])
    c.px(24, 38, cha[7])
    for sx in (13, 16, 19, 28, 31, 34):
        c.px(sx, 38, cha[6] if sx < 24 else cha[5])

    # Engraved golden brass corner kanagu fittings on all four corners of outer frame
    for gx, gy in ((6, 6), (39, 6), (6, 37), (39, 37)):
        c.rect(gx, gy, gx + 2, gy + 1, cha[6])
        c.px(gx, gy, yel[5])
        c.px(gx + 1, gy + 1, org[4])

    # --- 3) Indigo-Gold Silk Brocade Matting & Hammered Kinpaku Gold-Leaf Field (x=9..38, y=8..35) ---
    c.rect(9, 8, 38, 35, nav[1])
    for bx in range(10, 38, 3):
        c.px(bx, 9, cha[6])
        c.px(bx, 34, cha[5])
    for by in range(10, 34, 3):
        c.px(9, by, cha[6])
        c.px(38, by, cha[5])

    # Hammered Kinpaku square gold-foil field (x=11..36, y=10..33)
    for y in range(10, 34):
        for x in range(11, 37):
            is_foil_seam = ((x - 11) % 6 == 0 or (y - 10) % 6 == 0)
            if is_foil_seam:
                col = cha[6] if (x + y) < 46 else cha[5]
            elif (x + y) < 34 and (x * 3 + y) % 4 == 0:
                col = yel[5]
            elif (x + y) < 48:
                col = cha[7]
            else:
                col = yel[4] if (x + y) % 3 == 0 else org[4]
            c.px(x, y, col)

    # Embossed pale-gold Suyari-gasumi mist bands drifting across upper-right & lower-right
    for y, x0, x1 in ((12, 23, 35), (13, 25, 36), (29, 24, 36), (30, 22, 35)):
        for x in range(x0, x1 + 1):
            c.px(x, y, yel[5] if (x + y) % 2 == 0 else crm[5])

    # --- 4) Bold Daimyo Family Mon Crest Emblazoned on Upper-Right Gold Field (cx=30.5, cy=16.5) ---
    # Crisp black-urushi & gold circular three-leaf clan crest (Maru-ni-mitsuba-aoi inspired)
    c.ellipse(30.5, 16.5, 3.6, 3.6, kur[1])
    c.ellipse(30.5, 16.5, 2.5, 2.5, yel[5])
    for mx, my in ((30, 15), (31, 15), (29, 17), (32, 17), (30, 17), (31, 17)):
        c.px(mx, my, kur[1])
    c.px(30, 16, cha[7])
    c.px(31, 16, yel[5])

    # --- 5) Gnarled Maple Trunk & Organic Multi-Lobed Scarlet Autumn Momiji Canopy ---
    # Gnarled dark-bark maple trunk emerging from lower-left (x=12..16, y=22..33) arching toward center
    trunk_pts = [
        (12, 33, dwd[1]), (13, 33, wod[3]), (14, 33, wod[4]), (15, 33, dwd[2]),
        (13, 32, dwd[1]), (14, 32, wod[4]), (15, 32, dwd[2]),
        (13, 31, dwd[2]), (14, 31, wod[3]),
        (14, 30, dwd[1]), (15, 30, wod[4]),
        (14, 29, dwd[2]), (15, 29, wod[3]), (16, 29, dwd[1]),
        (15, 28, dwd[1]), (16, 28, wod[4]),
        (15, 27, dwd[2]), (16, 27, wod[3]),
        (16, 26, dwd[1]), (17, 26, wod[4]), (18, 25, wod[3]), (19, 25, dwd[2]),
        (20, 24, wod[3]), (21, 24, dwd[2]), (22, 23, wod[3]), (23, 23, dwd[1]),
        # Left upper branch
        (15, 25, wod[3]), (14, 23, dwd[2]), (13, 21, wod[3]),
        # Center-upper branch
        (18, 23, dwd[2]), (19, 21, wod[3]), (21, 19, dwd[2]),
    ]
    for tx, ty, tc in trunk_pts:
        c.px(tx, ty, tc)

    # Organic irregular clustered multi-lobed scarlet & vermilion autumn maple puffs (clipped strictly inside gold field)
    maple_lobes = [
        (14, 18, 3, 2),
        (18, 16, 4, 2),
        (22, 18, 3, 2),
        (15, 22, 3, 2),
        (21, 22, 4, 2),
        (25, 22, 3, 2),
        (19, 14, 3, 2),
    ]
    maple_ramp = [mapl[1], mapl[2], mapl[3], red[3], mapl[4], org[5]]
    maple_acc = [red[1], red[2], aka[4], org[4], aka[6], yel[5]]
    draw_organic_pine_cluster(c, maple_lobes, maple_ramp, maple_acc, clip_box=(11, 10, 27, 32))

    # Re-expose lower trunk strokes beneath canopy & scatter drifting scarlet maple leaves
    for tx, ty, tc in trunk_pts[:18]:
        c.px(tx, ty, tc)
    for lx, ly, lc in ((27, 25, red[3]), (29, 27, org[4]), (25, 28, mapl[3]), (33, 24, red[4])):
        c.px(lx, ly, lc)
    # Red Kano artist seal stamp in bottom-right corner of gold field
    c.px(35, 31, red[3])
    c.px(35, 32, mapl[2])

    # --- 6) Projecting Front Sculpted Urushi Shoe-Feet with Golden Scroll Mounts (y=38..45) ---
    for fx0 in (6, 33):
        c.rect(fx0, 39, fx0 + 8, 44, kur[0])
        # 3/4 Top sculpted foot deck
        c.hline(fx0 + 1, fx0 + 7, 39, kur[4])
        c.hline(fx0 + 1, fx0 + 7, 40, kur[3])
        # Front vertical face of shoe foot with golden scroll mount & cutout arch
        c.rect(fx0 + 1, 41, fx0 + 7, 43, kur[1])
        c.rect(fx0 + 1, 41, fx0 + 2, 43, cha[6])
        c.px(fx0 + 1, 41, yel[5])
        c.rect(fx0 + 6, 41, fx0 + 7, 43, cha[5])
        c.rect(fx0 + 3, 43, fx0 + 5, 44, asp[0])

    return c


# ---------------------------------------------------------------------------
# 8. se-w04-man-chst (4x2 = 64x32, Class A)
# 혼수품 보관 금장식 흑칠 나가모치(긴 궤짝)
# Long glossy black-lacquered dowry chest fitted with ornate brass cloud clasps.
# ---------------------------------------------------------------------------
def make_man_chst() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    asp = R["asphalt"]

    # Ground contact shadow beneath long dowry chest
    c.rect(5, 28, 58, 29, asp[0])
    c.hline(7, 56, 30, asp[1])

    # --- 1) Forged Gilded Pole-Carrying Brackets (Kanagu) on Left & Right Ends (x=2..6, x=57..61, y=14..20) ---
    # Heavy rectangular U-loop brackets that receive the samurai dowry bearer pole (ombo)
    c.rect(2, 15, 5, 19, cha[4])
    c.hline(2, 5, 15, yel[5])
    c.rect(3, 16, 4, 18, kur[0])
    c.rect(58, 15, 61, 19, cha[3])
    c.hline(58, 61, 15, cha[6])
    c.rect(59, 16, 60, 18, kur[0])

    # --- 2) Main Long Black-Lacquered Nagamochi Chest Body (x=6..57, y=15..28) ---
    c.rect(6, 15, 57, 27, kur[0])
    c.rect(7, 16, 56, 26, kur[1])
    # Subtle urushi gloss reflection along upper front body below lid shadow
    c.hline(7, 56, 16, kur[0])      # lid overhang cast shadow
    c.hline(8, 42, 17, kur[2])

    # Bracketed low feet at corners & center-span (y=26..28), leaving recessed shadow arches between feet
    for fx0, fx1 in ((6, 13), (28, 35), (50, 57)):
        c.rect(fx0, 26, fx1, 28, kur[0])
        c.hline(fx0 + 1, fx1 - 1, 27, cha[6] if fx0 < 40 else cha[5])
    for gx0, gx1 in ((14, 27), (36, 49)):
        c.hline(gx0, gx1, 27, asp[0])

    # --- 3) Overhanging Chamfered Glossy Black-Urushi Lid (Kabuse-buta, x=5..58, y=5..15) ---
    c.rect(5, 5, 58, 15, kur[0])
    c.px(5, 5, None)
    c.px(58, 5, None)
    # 3/4 Top plane of chest lid (x=6..57, y=6..12)
    for y in range(6, 13):
        for x in range(6, 58):
            # Mirror-like diagonal urushi specular highlight across top-left & center-left
            diag = x + y * 2
            if y == 6 and x < 50:
                col = kur[3]
            elif 22 <= diag <= 32 or 44 <= diag <= 48:
                col = kur[3] if y < 10 else kur[2]
            else:
                col = kur[2] if x < 44 else kur[1]
            c.px(x, y, col)
    c.vline(6, 6, 12, kur[4])
    # Crisp front arris & overhanging lid apron (y=13..15)
    c.hline(6, 57, 13, kur[5])
    c.hline(6, 57, 14, kur[2])
    c.hline(6, 57, 15, kur[0])

    # --- 4) Ornate Gold Maki-e Bridal Mon Crests, Karakusa Vines & Cloud Clasps ---
    # Three golden maki-e circular clan crests across the 3/4 top lid plane (cx=16, 31.5, 47, cy=9)
    for mcx in (16, 31, 47):
        c.rect(mcx - 1, 8, mcx + 2, 10, org[4])
        c.px(mcx, 8, yel[5])
        c.px(mcx + 1, 9, cha[7])
        c.px(mcx, 10, cha[6])
        # Fine golden karakusa vine tendrils flanking each lid crest
        c.px(mcx - 4, 9, cha[5])
        c.px(mcx - 3, 10, cha[6])
        c.px(mcx + 4, 8, cha[6])
        c.px(mcx + 5, 9, cha[5])

    # Four engraved golden brass cloud-strap clasps wrapping over lid front & body straps
    for sx in (7, 21, 41, 54):
        # Strap on top lid edge + overhanging cloud clasp on front lip
        c.rect(sx, 6, sx + 2, 7, cha[6])
        c.rect(sx, 12, sx + 2, 15, org[4])
        c.px(sx, 13, yel[5])
        c.px(sx + 1, 14, cha[7])
        # Lower matching brass corner/base strap on chest front (y=23..26)
        c.rect(sx, 24, sx + 2, 26, cha[6] if sx < 45 else cha[5])
        c.px(sx, 24, cha[7])

    # Central sculpted golden cloud lockplate (Maekanagu, x=28..35, y=14..22)
    c.rect(28, 14, 35, 21, org[4])
    c.px(28, 14, None)
    c.px(35, 14, None)
    c.rect(28, 14, 35, 15, cha[7])
    c.rect(29, 15, 34, 20, cha[7])
    c.px(29, 15, yel[5])
    c.px(30, 15, yel[5])
    c.rect(31, 17, 32, 19, kur[1])  # keyhole escutcheon

    # Ceremonial crimson-and-gold silk bridal Agemaki knot & tassels hanging from lockplate (x=29..34, y=20..25)
    c.hline(30, 33, 20, red[4])
    c.px(29, 21, red[4])
    c.px(34, 21, red[3])
    c.hline(30, 33, 21, org[5])
    c.vline(30, 22, 25, red[4])
    c.vline(33, 22, 25, red[3])
    c.px(30, 25, cha[7])
    c.px(33, 25, cha[6])

    # Twin golden maki-e family crests & vine arabesques on front left & right chest panels
    for fcx in (14, 48):
        c.rect(fcx - 1, 19, fcx + 2, 22, org[4])
        c.px(fcx, 19, yel[5])
        c.px(fcx + 1, 20, cha[7])
        c.px(fcx, 21, cha[7])
        c.px(fcx - 3, 21, cha[5])
        c.px(fcx + 4, 20, cha[5])

    return c


# ---------------------------------------------------------------------------
# 9. se-w04-man-lamp (2x3 = 32x48, Class A)
# 저택 마당 지붕 달린 목재 대형 정원등
# Crafted cypress courtyard pedestal lantern with curved tiled cap and warm glow.
# ---------------------------------------------------------------------------
def make_man_lamp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ibu = R["ibushi"]
    kaw = R["kawara"]
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    stn = R["stone"]
    mos = R["moss"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath granite foundation plinth
    c.rect(5, 44, 26, 45, asp[0])
    c.hline(7, 24, 46, asp[1])

    # --- 1) Carved Granite Plinth & Crossed Cypress Pedestal Base (x=6..25, y=36..44) ---
    # Granite foundation stone (x=6..25, y=41..44)
    c.rect(6, 41, 25, 44, stn[0])
    c.rect(7, 41, 24, 42, stn[5])
    c.hline(7, 22, 41, stn[6])
    c.rect(7, 43, 24, 43, stn[3])
    # Tiny garden moss accent at stone corner
    c.px(7, 43, mos[3])
    c.px(8, 43, mos[2])

    # Crossed hinoki cypress timber base shoes & mortised collar (x=8..23, y=36..41)
    c.rect(8, 38, 23, 41, dwd[1])
    c.rect(9, 38, 22, 39, ced[5])
    c.rect(9, 40, 22, 40, ced[3])
    c.rect(11, 36, 20, 38, ced[2])
    c.hline(12, 19, 36, ced[5])
    c.hline(12, 19, 37, cha[5])     # copper-brass weather collar

    # --- 2) Square Hinoki Cypress Post & Hijiki Corbel Brackets (x=10..21, y=22..36) ---
    for y in range(25, 36):
        c.px(13, y, dwd[1])
        c.px(14, y, ced[6])         # sunlit left timber face
        c.px(15, y, ced[5])
        c.px(16, y, ced[4])
        c.px(17, y, ced[2])         # shaded right timber face
        c.px(18, y, dwd[1])
    # Brass reinforcement band mid-pillar
    c.hline(14, 17, 30, cha[6])

    # Stepped cypress corbel brackets (hijiki) & lantern deck platform (x=8..23, y=21..25)
    c.rect(11, 24, 20, 25, dwd[1])
    c.hline(12, 19, 24, ced[4])
    c.rect(8, 21, 23, 23, dwd[1])
    c.hline(9, 22, 21, org[5])      # warm lantern light spilling onto upper deck surface!
    c.hline(9, 22, 22, ced[5])

    # --- 3) Glowing Washi-and-Kumiko Cypress Firebox (Hibukuro, x=9..22, y=12..21) ---
    c.rect(9, 12, 22, 21, dwd[1])
    # Warm glowing paper core inside firebox (x=11..20, y=13..20)
    for y in range(13, 21):
        for x in range(11, 21):
            dist = abs(x - 15.5) + abs(y - 16.5) * 0.9
            if dist <= 2.3:
                col = whi[6] if dist <= 1.1 else yel[5]
            elif dist <= 4.0:
                col = org[5]
            else:
                col = org[4] if x < 17 else org[3]
            c.px(x, y, col)

    # Corner cypress posts & fine wooden Kumiko geometric lattice muntins
    c.vline(10, 13, 20, ced[5])
    c.vline(21, 13, 20, ced[3])
    # Central vertical & horizontal delicate lattice bars + inner diamond window frame
    c.vline(13, 13, 20, wod[3])
    c.vline(18, 13, 20, wod[2])
    c.hline(11, 20, 16, wod[3])
    c.hline(11, 20, 19, wod[2])

    # --- 4) Curved Smoked-Tile Hipped Roof Cap (Ibushi-Kawara, x=3..28, y=2..13) ---
    # Bronze/stone Hōju sacred jewel finial at apex (x=14..17, y=2..4)
    c.hline(15, 16, 2, yel[5])
    c.rect(14, 3, 17, 4, cha[6])
    c.px(14, 3, cha[7])
    c.hline(13, 18, 4, ibu[6])

    # Curved 4-hipped kawara roof slope expanding from y=5 (x=11..20) to wide flaring eaves y=11 (x=3..28)
    roof_spans = [
        (5, 11, 20),
        (6, 10, 21),
        (7, 9, 22),
        (8, 7, 24),
        (9, 5, 26),
        (10, 4, 27),
        (11, 3, 28),
    ]
    for y, rx0, rx1 in roof_spans:
        mid_x = 15.5
        for x in range(rx0, rx1 + 1):
            if x == rx0 or x == rx1:
                col = kur[0]
            # Diagonal hip-ridge tiles (kudarimune) sweeping from apex to outer eave corners
            elif abs((x - rx0) - 1) <= 0 and y >= 7:
                col = ibu[6]
            elif abs((rx1 - x) - 1) <= 0 and y >= 7:
                col = ibu[4]
            else:
                # Fluted vertical kawara tile ribs (sunlit left slope, shaded right slope)
                is_rib = (x % 2 == 0)
                if x < mid_x - 1:
                    col = ibu[6] if is_rib else ibu[4]
                elif x <= mid_x + 1:
                    col = ibu[5] if is_rib else kaw[3]
                else:
                    col = ibu[3] if is_rib else kaw[1]
            c.px(x, y, col)

    # Ornate round eave-end tiles (nokimaru-gawara) & upturned corner tips along y=12
    c.px(3, 10, ibu[6])             # upturned left eave horn
    c.px(28, 10, ibu[4])            # upturned right eave horn
    c.hline(4, 27, 12, kur[0])
    for ex in range(5, 27, 2):
        c.px(ex, 12, ibu[6] if ex < 16 else ibu[4])
    # Warm golden under-eave glow reflected on cypress lintel at y=13
    c.hline(8, 23, 13, cha[5])

    return c


# ---------------------------------------------------------------------------
# 10. se-w04-man-tile (3x2 = 48x32, Class C, decal=true)
# 저택 정원 검은 자갈·화강암 경계석(바닥)
# Walkable raked dark-slate courtyard gravel bordered cleanly by pale granite edging.
# ---------------------------------------------------------------------------
def make_man_tile() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    whi = R["white"]
    kur = R["kuro"]
    asp = R["asphalt"]
    pav = R["pavement"]
    mos = R["moss"]

    # --- 1) Outer Pale Chiselled Granite Edging Curbs (x=1..46, y=1..30) ---
    # Walkable flat Class-C decal footprint with chamfered outer corners
    c.rect(1, 1, 46, 30, stn[1])
    for cx, cy in ((1, 1), (46, 1), (1, 30), (46, 30)):
        c.px(cx, cy, None)

    def granite_tex(x: int, y: int) -> RGBA:
        h = (x * 7 + y * 13) % 11
        if h == 0:
            return whi[4]
        if h in (1, 2):
            return stn[6]
        if h in (3, 4):
            return stn[4]
        return stn[5]

    # Top granite curb row (y=2..5) & Bottom granite curb row (y=26..29)
    for y in list(range(2, 6)) + list(range(26, 30)):
        for x in range(2, 46):
            if y in (2, 26):
                col = whi[5] if x < 38 else stn[6]
            elif y in (5, 29):
                col = stn[3]
            else:
                col = granite_tex(x, y)
            c.px(x, y, col)

    # Left granite curb column (x=2..5) & Right granite curb column (x=42..45)
    for y in range(6, 26):
        for x in list(range(2, 6)) + list(range(42, 46)):
            if x in (2, 42):
                col = stn[6]
            elif x in (5, 45):
                col = stn[3]
            else:
                col = granite_tex(x, y)
            c.px(x, y, col)

    # Clean cut-ashlar mortar joints dividing the granite border blocks
    for jx in (12, 24, 35):
        c.vline(jx, 1, 5, stn[2])
        c.vline(jx + 1, 2, 5, whi[5])
        c.vline(jx, 26, 30, stn[2])
        c.vline(jx + 1, 26, 29, whi[5])
    for jy in (11, 20):
        c.hline(1, 5, jy, stn[2])
        c.hline(2, 5, jy + 1, whi[5])
        c.hline(42, 46, jy, stn[2])
        c.hline(42, 45, jy + 1, whi[5])

    # Crisp dark inner curb frame around recessed gravel bed (x=6..41, y=6..25)
    c.frame(5, 5, 42, 26, stn[2])

    # --- 2) Raked Dark-Slate Nachi-guro Courtyard Gravel Bed (x=6..41, y=6..25) ---
    # Two flush river stepping/accent stones embedded inside the raked wave gravel
    stone1 = (15.5, 14.5, 4.2, 2.8)
    stone2 = (32.5, 17.5, 3.6, 2.4)

    for y in range(6, 26):
        for x in range(6, 42):
            # Distance to embedded river accent stones for concentric karesansui raked ripples
            d1 = math.hypot((x - stone1[0]) / 1.25, y - stone1[1])
            d2 = math.hypot((x - stone2[0]) / 1.25, y - stone2[1])

            if d1 <= 4.8:
                phase = int(round(d1 * 1.6)) % 3
            elif d2 <= 4.3:
                phase = int(round(d2 * 1.6)) % 3
            else:
                # Gently undulating horizontal samon raked gravel waves
                wave_y = y + 0.65 * math.sin((x - 6) * 0.28)
                phase = int(round(wave_y)) % 3

            pebble = (x * 5 + y * 3) % 5
            if y == 6 or x == 6:
                # Subtle 1px recessed curb drop-shadow onto gravel
                col = kur[0] if (x + y) % 2 == 0 else asp[0]
            elif phase == 0:
                # Sunlit raked gravel ridge crest
                col = kur[4] if pebble in (0, 2) else (pav[2] if pebble == 1 else kur[3])
            elif phase == 1:
                # Mid-slope dark slate pebbles
                col = kur[2] if pebble != 0 else asp[2]
            else:
                # Deep raked furrow trough
                col = kur[1] if pebble != 3 else asp[1]
            c.px(x, y, col)

    # Paint the two smooth flush dark-gray river stones & delicate moss collars
    for scx, scy, srx, sry in (stone1, stone2):
        for y in range(int(scy - sry - 1), int(scy + sry + 2)):
            for x in range(int(scx - srx - 1), int(scx + srx + 2)):
                nd = ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2
                if nd <= 1.0:
                    if nd >= 0.72:
                        col = flg[1] if (x + y > scx + scy) else flg[4]
                    elif (x - scx) + (y - scy) < -0.8:
                        col = flg[5]
                    else:
                        col = flg[3] if (x + y) % 2 == 0 else flg[2]
                    c.px(x, y, col)
        # Tiny velvety garden moss cushion hugging the shaded edge of each stone
        c.px(int(scx - srx) + 1, int(scy + sry), mos[3])
        c.px(int(scx - srx) + 2, int(scy + sry), mos[2])

    # Tiny moss tufts tucked into granite curb mortar corners
    for mx, my, mc in ((6, 25, mos[3]), (7, 25, mos[2]), (41, 7, mos[2]), (12, 5, mos[3])):
        c.px(mx, my, mc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w04-man-koi", 2, 4, "Class A", make_man_koi),
    ("se-w04-man-kado", 3, 3, "Class A", make_man_kado),
    ("se-w04-man-tana", 3, 4, "Class B", make_man_tana),
    ("se-w04-man-moon", 3, 2, "Class A", make_man_moon),
    ("se-w04-man-bell", 2, 2, "Class A", make_man_bell),
    ("se-w04-man-umbr", 2, 2, "Class A", make_man_umbr),
    ("se-w04-man-scr", 3, 3, "Class A", make_man_scr),
    ("se-w04-man-chst", 4, 2, "Class A", make_man_chst),
    ("se-w04-man-lamp", 2, 3, "Class A", make_man_lamp),
    ("se-w04-man-tile", 3, 2, "Class C (decal)", make_man_tile),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se04_ninja_port_festival - Batch se04_b04 Samurai Estate Garden & Seasonal Decor (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
