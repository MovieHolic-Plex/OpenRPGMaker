#!/usr/bin/env python3
"""Modern Objects 2000 — Batch c13_b04 (거리 쓰레기통·분리수거·의류수거함 10종)
Blank-slate 1-Pass pixel-art generator locked 100% to fable-city.json.
Enforces Form-Class A/C 3/4 orthographic physical depth, binary alpha, and zero #000000.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette ramp {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette(PALETTE_PATH)
T = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), T)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def spx(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        """Write contact-shadow pixel only on currently transparent pixels."""
        if 0 <= x < self.w and 0 <= y < self.h:
            if self.px_access[x, y][3] == 0:
                self.px_access[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, c)

    def srect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.spx(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)


# ---------------------------------------------------------------------------
# 1. mo2k-c13-street-trash-duo (2x2 -> 32x32, Class A)
# 가로변 일반·재활용 2구 쓰레기통
# ---------------------------------------------------------------------------
def gen_street_trash_duo() -> Image.Image:
    c = Canvas(32, 32)
    kuro, st, gr, orng, gl, wh, asph = (
        R["kuro"],
        R["steel"],
        R["green"],
        R["orange"],
        R["glass"],
        R["white"],
        R["asphalt"],
    )

    # Arched / crowned 3/4 rain hood top (y=2..8, 7px deep Class A top)
    c.hline(5, 25, 2, kuro[1])
    c.rect(4, 3, 26, 7, st[4])
    c.vline(3, 3, 8, kuro[1])
    c.vline(27, 3, 8, kuro[0])
    # Charcoal side arch structural ribs on top
    c.vline(4, 3, 7, kuro[3])
    c.vline(26, 3, 7, kuro[2])
    # Top-left sunlit brushed steel deck & subtle right falloff
    c.rect(5, 3, 16, 4, st[5])
    c.hline(7, 13, 4, st[6])
    c.rect(20, 4, 25, 7, st[3])
    c.vline(15, 3, 7, st[2])  # center hood seam
    # 1px overhanging front drip lip (y=8)
    c.hline(4, 18, 8, st[6])
    c.hline(19, 26, 8, st[4])
    # 2px under-hood eave shadow (y=9..10)
    c.rect(3, 9, 27, 10, kuro[0])
    c.vline(3, 9, 28, kuro[1])
    c.vline(27, 9, 28, kuro[0])

    # Recessed drop chute zone (y=11..14)
    c.rect(4, 11, 26, 14, R["ink"][0])
    c.vline(4, 10, 14, kuro[2])
    c.vline(15, 10, 28, kuro[1])  # center structural divider
    c.vline(26, 10, 14, kuro[1])

    # Left general waste throat peek (discarded coffee cup & crumpled paper)
    c.rect(7, 13, 9, 14, wh[5])
    c.hline(7, 9, 14, R["cedar"][4])
    c.px(11, 14, wh[4])

    # Right cup/bottle recycling throat plate with twin circular cup-drop ports
    c.rect(16, 11, 25, 14, kuro[2])
    # Cup port 1 (x=17..19, y=12..13) with plastic cup rim peeking
    c.rect(17, 12, 19, 13, gr[3])
    c.px(18, 12, gl[6])
    c.px(18, 13, R["ink"][0])
    # Cup port 2 (x=21..23, y=12..13)
    c.rect(21, 12, 23, 13, gr[4])
    c.px(22, 12, R["ink"][0])
    c.px(22, 13, R["ink"][0])

    # Mid stainless waist rail (y=15)
    c.hline(4, 14, 15, st[5])
    c.hline(16, 26, 15, st[4])

    # Lower dual-compartment body (y=16..27, strictly vertical walls)
    # Left compartment: General Trash (x=4..14)
    c.rect(4, 16, 14, 27, st[4])
    c.vline(4, 16, 27, kuro[2])
    c.vline(5, 16, 27, st[5])
    c.vline(13, 16, 27, st[3])
    c.vline(14, 16, 27, kuro[2])
    # Orange category header band
    c.rect(6, 17, 12, 18, orng[3])
    c.hline(6, 10, 17, orng[4])
    # Crisp dark trash-bin emblem & silver latch
    c.rect(7, 20, 11, 25, wh[5])
    c.hline(8, 10, 21, kuro[1])
    c.rect(8, 22, 10, 24, kuro[2])
    c.vline(13, 20, 22, st[6])

    # Right compartment: Cup & Bottle Recycling (x=16..26)
    c.rect(16, 16, 26, 27, st[3])
    c.vline(16, 16, 27, st[4])
    c.vline(25, 16, 27, st[2])
    c.vline(26, 16, 27, kuro[1])
    # Eco-green category header band
    c.rect(17, 17, 24, 18, gr[3])
    c.hline(17, 21, 17, gr[4])
    # Green recycling loop icon (x=17..20, y=20..24)
    c.rect(17, 20, 20, 24, wh[5])
    c.px(18, 21, gr[3])
    c.px(19, 21, gr[4])
    c.px(18, 23, gr[2])
    c.px(19, 22, gr[3])
    # Vertical transparent cup-stack tube sight window (x=22..24, y=20..26)
    c.rect(22, 20, 24, 26, gl[1])
    c.hline(22, 24, 22, wh[6])
    c.hline(22, 24, 23, orng[4])
    c.hline(22, 24, 24, wh[5])
    c.hline(22, 24, 25, gl[5])

    # Recessed charcoal plinth base (y=28..29)
    c.hline(3, 27, 28, kuro[1])
    c.hline(4, 26, 29, kuro[0])
    c.hline(5, 12, 28, kuro[2])

    # Bottom-right opaque contact shadow
    c.srect(5, 30, 29, 30, asph[0])
    c.srect(27, 29, 29, 29, asph[0])
    c.srect(28, 20, 29, 28, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# 2. mo2k-c13-clothes-donate-bn (2x3 -> 32x48, Class A)
# 골목길 초록 의류수거함
# ---------------------------------------------------------------------------
def gen_clothes_donate_bn() -> Image.Image:
    c = Canvas(32, 48)
    gr, mid, st, wh, cw, yl, rd, kuro, asph = (
        R["green"],
        R["midori"],
        R["steel"],
        R["white"],
        R["coolwhite"],
        R["yellow"],
        R["red"],
        R["kuro"],
        R["asphalt"],
    )

    # 3/4 Forest-green sheet-metal roof (y=4..11, 8px deep Class A top)
    c.hline(5, 25, 4, gr[0])
    c.rect(4, 5, 26, 10, gr[2])
    c.vline(4, 5, 10, gr[1])
    c.vline(26, 5, 10, gr[0])
    # Sunlit top-left roof zone + standing-seam ribs
    c.rect(5, 5, 18, 8, gr[3])
    c.hline(6, 14, 5, gr[4])
    c.vline(5, 5, 9, gr[4])
    c.vline(11, 5, 10, gr[4])
    c.vline(12, 5, 10, gr[1])
    c.vline(19, 5, 10, gr[3])
    c.vline(20, 5, 10, gr[1])
    # 1px overhanging front roof drip lip (y=11, x=3..27)
    c.px(3, 11, gr[0])
    c.hline(4, 18, 11, gr[4])
    c.hline(19, 26, 11, gr[3])
    c.px(27, 11, gr[0])

    # Main vertical cabinet body (x=4..26, y=12..43, strictly vertical walls)
    c.rect(4, 12, 26, 43, gr[2])
    c.vline(4, 12, 43, gr[0])
    c.vline(5, 14, 42, gr[3])
    c.rect(22, 14, 25, 42, gr[1])
    c.vline(26, 12, 43, gr[0])

    # 2px under-eave shadow (y=12..13)
    c.hline(4, 26, 12, gr[0])
    c.hline(5, 25, 13, gr[1])

    # Upper pull-down hopper chute frame (x=6..24, y=14..23)
    c.box(6, 14, 24, 23, gr[0], kuro[0])
    # Dark throat gap at top (y=15), tilted hopper door (y=16..22)
    c.rect(7, 16, 23, 22, gr[2])
    c.rect(7, 16, 17, 20, gr[3])
    c.hline(7, 22, 16, gr[4])  # top bevel of tilted chute flap
    # Chrome horizontal pull-bar handle (x=10..20, y=17)
    c.px(10, 17, st[2])
    c.hline(11, 19, 17, st[6])
    c.px(20, 17, st[3])
    c.hline(10, 20, 18, gr[1])  # handle shadow
    # Small municipal notice badges on chute flap (y=20..21)
    c.rect(8, 20, 15, 21, wh[5])
    c.hline(9, 14, 20, gr[2])
    c.rect(18, 20, 21, 21, rd[3])
    c.hline(19, 20, 20, wh[6])
    # Chute sill highlight
    c.hline(6, 23, 24, gr[3])

    # Lower front door panel (x=6..24, y=25..41)
    c.box(6, 25, 24, 41, gr[1])
    c.vline(24, 25, 41, gr[0])
    # Left door hinges
    c.rect(5, 27, 6, 28, st[3])
    c.rect(5, 38, 6, 39, st[3])
    # Right padlock hasp & brass padlock
    c.rect(22, 32, 24, 33, st[5])
    c.rect(23, 34, 24, 35, yl[4])
    c.px(23, 33, st[3])

    # Crisp white stencil T-Shirt icon centered in door (x=10..19, y=27..34)
    c.rect(12, 27, 17, 34, wh[6])
    c.rect(10, 28, 11, 30, wh[6])  # left sleeve
    c.rect(18, 28, 19, 30, cw[4])  # right sleeve
    c.hline(14, 15, 27, gr[2])     # crew-neck collar cutout
    c.hline(14, 15, 28, cw[4])
    # Small eco-heart motif on shirt chest
    c.px(14, 30, gr[3])
    c.px(16, 30, gr[3])
    c.hline(14, 16, 31, gr[4])
    c.px(15, 32, gr[3])

    # Korean '의류수거' crisp 4-syllable pixel stencil (y=36..37) + separated yellow notice strip (y=39)
    for bx in (9, 12, 15, 18):
        c.rect(bx, 36, bx + 1, 37, wh[6])
    c.hline(10, 19, 39, yl[4])
    c.px(13, 39, gr[1])
    c.px(16, 39, gr[1])

    # Subtle lower alley rain-splash / rust patina (y=42..43)
    c.hline(5, 25, 42, mid[2])
    c.hline(4, 26, 43, gr[0])
    c.px(7, 42, R["cha"][2])
    c.px(21, 42, R["moss"][1])
    c.px(23, 42, R["cha"][2])

    # Short welded steel corner legs (y=44..45)
    c.rect(5, 44, 7, 45, kuro[1])
    c.vline(5, 44, 45, st[2])
    c.rect(23, 44, 25, 45, kuro[0])
    c.vline(23, 44, 45, kuro[2])

    # Ground contact shadow
    c.srect(6, 45, 29, 46, asph[0])
    c.srect(8, 44, 22, 44, asph[0])
    c.srect(27, 26, 28, 45, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# 3. mo2k-c13-apt-recycle-row (4x2 -> 64x32, Class C)
# 아파트 분리수거장 4색 마대 거치대
# ---------------------------------------------------------------------------
def gen_apt_recycle_row() -> Image.Image:
    c = Canvas(64, 32)
    st, cr, kn, wh, cw, bl, tl, yl, orng, rd, gr, gl, cd, kuro, asph = (
        R["steel"],
        R["cream"],
        R["kinari"],
        R["white"],
        R["coolwhite"],
        R["blue"],
        R["teal"],
        R["yellow"],
        R["orange"],
        R["red"],
        R["green"],
        R["glass"],
        R["cedar"],
        R["kuro"],
        R["asphalt"],
    )

    # Bay definitions: (x_left, x_right, color_ramp, label_pattern)
    bays = [
        (5, 15, bl, "paper"),    # 종이 (Blue)
        (19, 29, tl, "pet"),     # 페트·플라스틱 (Teal)
        (33, 43, yl, "vinyl"),   # 비닐 (Mustard/Canary Yellow)
        (47, 57, rd, "cans"),    # 캔·병 (Crimson Red)
    ]

    # Back tubular sign rail & back legs (Class C depth offset: back legs darker & end higher at y=26!)
    back_posts = [4, 17, 31, 45, 58]
    c.hline(4, 58, 4, st[2])
    c.hline(4, 58, 24, st[1])  # rear low stretcher bar
    for px_x in back_posts:
        c.vline(px_x, 3, 25, st[2])
        c.px(px_x, 26, kuro[0])  # back rubber foot cap at y=26

    # 4 Color-coded Korean sorting plaques above back rail (y=2..5) + mounting stems (y=6)
    for x0, x1, ramp, _ in bays:
        c.box(x0 + 1, 2, x1 - 1, 5, ramp[0], ramp[3])
        c.hline(x0 + 2, x1 - 2, 3, wh[6])
        c.px(x0 + 4, 3, ramp[2])
        c.px(x0 + 7, 3, ramp[2])
        c.hline(x0 + 3, x1 - 3, 4, cw[4])
        c.px(x0 + 2, 6, st[3])
        c.px(x1 - 2, 6, st[2])

    # Back upper hoop pipe (y=7)
    c.hline(3, 60, 7, st[1])
    c.hline(4, 59, 8, st[3])

    # Draw each brimming woven PP sorting sack (y=8..27) BEFORE front pipe rails & front legs
    for idx, (x0, x1, ramp, kind) in enumerate(bays):
        # Dark interior mouth of sack inside 3/4 hoop (y=8..11)
        c.rect(x0, 8, x1, 12, cr[0])
        c.hline(x0, x1, 8, ramp[1])

        # Brimming sorted recyclables peeking out in 3/4 depth (y=7..11)
        if kind == "paper":
            # Corrugated folded cardboard flaps & stacked white newspapers
            c.rect(x0 + 1, 7, x0 + 5, 11, cd[4])
            c.vline(x0 + 1, 7, 11, cd[2])
            c.hline(x0 + 2, x0 + 4, 7, cd[5])
            c.rect(x0 + 5, 8, x0 + 9, 11, wh[6])
            c.hline(x0 + 6, x0 + 8, 9, cw[2])
            c.hline(x0 + 6, x0 + 9, 10, wh[5])
        elif kind == "pet":
            # Translucent crushed PET bottles & tiny colored caps
            c.rect(x0 + 1, 8, x0 + 4, 11, gl[5])
            c.px(x0 + 2, 7, bl[4])  # blue bottle cap
            c.px(x0 + 2, 9, gl[6])
            c.rect(x0 + 5, 7, x0 + 7, 11, gl[4])
            c.px(x0 + 6, 7, rd[3])  # red cap
            c.px(x0 + 5, 8, gl[6])
            c.rect(x0 + 8, 8, x0 + 9, 11, gl[5])
            c.px(x0 + 8, 8, gr[4])
        elif kind == "vinyl":
            # Colorful crinkled snack wrappers & plastic film puffs
            c.rect(x0 + 1, 8, x0 + 4, 11, wh[6])
            c.rect(x0 + 3, 7, x0 + 6, 10, R["pink"][4])
            c.px(x0 + 4, 8, wh[6])
            c.rect(x0 + 6, 8, x0 + 9, 11, yl[4])
            c.px(x0 + 8, 7, orng[4])
            c.px(x0 + 7, 9, wh[5])
        else:
            # Silver aluminum cans, red cola can, emerald glass bottle necks
            c.rect(x0 + 1, 8, x0 + 3, 11, st[5])
            c.px(x0 + 2, 8, st[6])
            c.rect(x0 + 4, 8, x0 + 6, 11, rd[3])
            c.px(x0 + 5, 8, st[5])
            c.rect(x0 + 7, 7, x0 + 9, 11, R["foliage"][4])
            c.px(x0 + 8, 7, R["foliage"][6])

        # Hanging cylindrical woven PP sack body (y=13..27)
        for y in range(13, 28):
            # Subtle plump belly bulge at y=17..23, gathered bottom seam at y=27
            lx = x0 if y < 27 else x0 + 1
            rx = x1 if y < 27 else x1 - 1
            for x in range(lx, rx + 1):
                rel = x - lx
                w_span = max(1, rx - lx)
                if x == lx:
                    col = cr[0]
                elif x == rx:
                    col = cr[0]
                elif rel <= 2:
                    col = cr[5] if (x + y) % 2 == 0 else cr[4]
                elif rel <= w_span - 3:
                    col = cr[4] if (x + y) % 3 != 0 else cr[3]
                else:
                    col = cr[2] if rel < w_span - 1 else cr[1]
                c.px(x, y, col)

        # Colored upper cuff wrapped over the hoop (y=13..14)
        c.hline(x0, x1, 13, ramp[3])
        c.hline(x0 + 1, x1 - 1, 14, ramp[2])
        c.px(x0, 13, ramp[1])
        c.px(x1, 13, ramp[0])

        # Bold color-coded category belly band & white icon patch (y=18..22)
        c.rect(x0 + 1, 18, x1 - 1, 22, ramp[3])
        c.vline(x0 + 1, 18, 22, ramp[4])
        c.vline(x1 - 1, 18, 22, ramp[1])
        c.hline(x0 + 1, x1 - 1, 22, ramp[1])
        # Crisp white category emblem in center of band
        cx = (x0 + x1) // 2
        c.rect(cx - 1, 19, cx + 1, 21, wh[6])
        c.px(cx, 20, ramp[3])

        # Diagonal sack tension crease & bottom stitched hem (y=24..27)
        c.px(x0 + 3, 24, kn[1])
        c.px(x0 + 4, 25, kn[1])
        c.px(x1 - 3, 25, cr[1])
        c.hline(x0 + 1, x1 - 1, 27, cr[0])

    # Front 3/4 hoop rail (y=11..12) & side hoop connectors
    c.hline(2, 61, 11, st[5])
    c.hline(2, 61, 12, st[1])
    front_posts = [2, 16, 30, 44, 59]
    for idx, fx in enumerate(front_posts):
        # Diagonal 3/4 hoop side bar from back (y=7) to front (y=12)
        c.px(fx + 1, 8, st[4])
        c.px(fx + 1, 9, st[5])
        c.px(fx, 10, st[5])
        # Front vertical tubular pipe leg stepping down to y=29!
        c.vline(fx, 11, 28, st[5])
        c.vline(fx + 1, 11, 28, st[2])
        if idx in (0, 4):
            c.vline(fx, 11, 28, st[3])
            c.vline(fx + 1, 11, 28, st[5] if idx == 0 else st[1])
        # Black rubber foot cap at y=29
        c.hline(fx, fx + 1, 29, kuro[1])

    # Ground contact shadow under sacks & front/back legs
    c.srect(3, 29, 62, 30, asph[0])
    for x0, x1, _, _ in bays:
        c.srect(x0 + 1, 28, x1, 28, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# 4. mo2k-c13-dumpster-green (3x2 -> 48x32, Class A)
# 뒷골목 대형 철제 폐기물 덤프스터
# ---------------------------------------------------------------------------
def gen_dumpster_green() -> Image.Image:
    c = Canvas(48, 32)
    mid, fol, kuro, st, yl, wh, bl, gl, cd, cha, asph = (
        R["midori"],
        R["foliage"],
        R["kuro"],
        R["steel"],
        R["yellow"],
        R["white"],
        R["blue"],
        R["glass"],
        R["cedar"],
        R["cha"],
        R["asphalt"],
    )

    # Side fork-lift sleeves (x=1..2 and x=36..37, y=16..19)
    c.box(1, 16, 2, 19, mid[0], mid[3])
    c.px(1, 17, mid[4])
    c.box(36, 16, 37, 19, mid[0], mid[1])

    # Class A 3/4 twin ribbed black HDPE hinged lids (y=3..10, 8px deep, crisp against dark asphalt!)
    c.hline(4, 34, 3, kuro[1])  # rear hinge bar
    for hx in (6, 15, 22, 31):
        c.hline(hx, hx + 1, 3, kuro[4])  # hinge knuckles

    # Left lid (x=4..18, y=4..9)
    c.rect(4, 4, 18, 9, kuro[3])
    c.vline(4, 4, 9, kuro[0])
    c.vline(5, 4, 9, kuro[4])
    c.rect(5, 4, 13, 6, kuro[4])
    for rx in (8, 12, 16):  # 3 raised molded lid ribs in 3/4 perspective
        c.vline(rx, 4, 9, kuro[5])
        c.vline(rx + 1, 4, 9, kuro[2])

    # Center split between twin lids (x=19)
    c.vline(19, 3, 10, kuro[0])

    # Right lid (x=20..34, y=4..9) — slightly propped 1px at front showing rubbish peek
    c.rect(20, 4, 34, 8, kuro[3])
    c.vline(34, 4, 9, kuro[0])
    for rx in (23, 27, 31):
        c.vline(rx, 4, 8, kuro[4])
        c.vline(rx + 1, 4, 8, kuro[2])
    c.hline(20, 33, 9, kuro[4])
    # Front lid lip (y=10) + tiny peek of sky-blue trash bag & cardboard under right lid
    c.hline(3, 18, 10, kuro[5])
    c.px(3, 10, kuro[0])
    c.hline(20, 26, 10, kuro[4])
    c.hline(27, 30, 10, bl[4])
    c.hline(31, 33, 10, cd[4])
    c.px(34, 10, kuro[0])

    # Heavy steel top rim rail & 2px eave shadow (y=11..12)
    c.hline(3, 35, 11, mid[0])
    c.hline(4, 24, 11, mid[4])
    c.hline(25, 34, 11, mid[2])
    c.hline(3, 35, 12, mid[0])

    # Industrial weathered dark-green steel front wall (x=3..35, y=13..27)
    c.rect(3, 13, 35, 27, mid[3])
    c.vline(3, 11, 27, mid[0])
    c.vline(4, 13, 26, mid[4])  # left corner post highlight
    c.rect(28, 13, 34, 26, mid[2])
    c.vline(34, 13, 26, mid[1])
    c.vline(35, 11, 27, mid[0])
    c.hline(3, 35, 27, mid[0])

    # 2 horizontal stamped corrugation reinforcement ribs (y=16..17, y=22..23)
    for ry in (16, 22):
        c.hline(5, 27, ry, mid[5])
        c.hline(28, 33, ry, mid[3])
        c.hline(5, 33, ry + 1, mid[1])

    # Korean industrial waste warning decal & serial stencil (x=7..16, y=18..20)
    c.rect(7, 18, 10, 20, yl[4])
    c.px(8, 19, kuro[1])
    c.px(9, 19, orng_c := R["orange"][3])
    c.hline(12, 16, 19, wh[5])
    c.hline(12, 15, 20, mid[4])

    # Subtle weathered rust & alley grime flecks
    c.px(6, 25, cha[2])
    c.px(7, 26, cha[3])
    c.px(25, 25, cha[2])
    c.px(32, 26, cha[1])

    # 4 heavy industrial caster wheels underneath (y=28..29)
    for wx in (5, 12, 25, 31):
        c.hline(wx, wx + 1, 28, st[3])
        c.hline(wx, wx + 1, 29, kuro[1])

    # Tied alley garbage bags leaning beside right corner (x=36..46, y=15..29)
    # Rear cream-white 20L Korean district trash bag (x=36..42, y=15..27)
    cw = R["coolwhite"]
    c.px(38, 15, wh[6])
    c.px(40, 15, cw[4])
    c.hline(38, 40, 16, cw[2])
    c.rect(36, 17, 42, 27, cw[4])
    c.rect(37, 17, 39, 22, wh[6])
    c.vline(39, 20, 24, R["green"][3])
    c.vline(42, 18, 27, cw[1])

    # Foreground plump sky-blue 50L Korean municipal trash bag (x=38..46, y=18..29)
    c.px(41, 18, gl[5])
    c.px(43, 18, bl[4])
    c.hline(41, 43, 19, bl[3])  # cinched knot
    c.rect(39, 20, 45, 28, bl[4])
    c.vline(38, 22, 27, bl[3])
    c.vline(46, 22, 28, bl[1])
    c.hline(39, 45, 29, bl[1])
    # Sunlit bag belly & white municipal print band
    c.rect(39, 20, 42, 24, bl[5])
    c.px(40, 21, gl[6])
    c.vline(42, 22, 26, wh[5])
    c.px(42, 24, bl[2])
    c.rect(44, 23, 45, 28, bl[2])

    # Bottom-right contact shadow
    c.srect(4, 29, 47, 30, asph[0])
    c.srect(46, 26, 47, 28, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# 5. mo2k-c13-wheelie-bin-trio (3x2 -> 48x32, Class A)
# 바퀴달린 대형 쓰레기통 3색 세트 (초록·파랑·노랑)
# ---------------------------------------------------------------------------
def gen_wheelie_bin_trio() -> Image.Image:
    c = Canvas(48, 32)
    gr, bl, yl, orng, wh, cw, st, kuro, asph = (
        R["green"],
        R["blue"],
        R["yellow"],
        R["orange"],
        R["white"],
        R["coolwhite"],
        R["steel"],
        R["kuro"],
        R["asphalt"],
    )

    bins = [
        (2, gr, "recycle"),   # Forest green (x=2..15)
        (17, bl, "plastic"),  # Royal blue (x=17..30)
        (32, yl, "cans"),     # Mustard yellow (x=32..45)
    ]

    for bx, ramp, kind in bins:
        c0 = orng[0] if kind == "cans" else ramp[0]
        c1 = orng[2] if kind == "cans" else ramp[1]
        c2 = ramp[2]
        c3 = ramp[3]
        c4 = ramp[4]

        # Rear handle bar & hinge knuckles (y=4, total Class A 3/4 lid y=4..10 = 7px!)
        c.hline(bx + 2, bx + 11, 4, c0)
        c.hline(bx + 3, bx + 4, 4, c3)
        c.hline(bx + 9, bx + 10, 4, c2)

        # 3/4 flat-crowned rectangular lid top (y=5..9, bx+1..bx+12)
        c.rect(bx + 1, 5, bx + 12, 9, c3)
        c.vline(bx + 1, 5, 9, c0)
        c.vline(bx + 12, 5, 9, c0)
        c.rect(bx + 2, 5, bx + 8, 7, c4)
        # Molded lid center inset ridge
        c.hline(bx + 4, bx + 9, 6, c2)
        c.hline(bx + 4, bx + 9, 8, c4)
        c.rect(bx + 9, 6, bx + 11, 9, c2)

        # Overhanging front lid lip & bin flange collar (y=10..11, full 14px bx..bx+13)
        c.px(bx, 10, c0)
        c.hline(bx + 1, bx + 9, 10, c4)
        c.hline(bx + 10, bx + 12, 10, c3)
        c.px(bx + 13, 10, c0)

        c.px(bx, 11, c0)
        c.hline(bx + 1, bx + 8, 11, c3)
        c.hline(bx + 9, bx + 12, 11, c1)
        c.px(bx + 13, 11, c0)

        # 1px under-collar eave shadow (y=12)
        c.hline(bx + 1, bx + 12, 12, c0)

        # Strictly vertical bin body (bx+1..bx+12, y=13..27 — zero trapezoid!)
        c.rect(bx + 1, 13, bx + 12, 27, c2)
        c.vline(bx + 1, 13, 27, c0)
        c.rect(bx + 2, 13, bx + 3, 26, c3)
        c.vline(bx + 2, 13, 20, c4)
        c.rect(bx + 10, 13, bx + 11, 26, c1)
        c.vline(bx + 12, 13, 27, c0)
        c.hline(bx + 1, bx + 12, 27, c0)

        # Crisp white category sticker plaque on chest (bx+4..bx+9, y=15..20)
        c.rect(bx + 4, 15, bx + 9, 20, wh[6])
        c.vline(bx + 9, 15, 20, cw[3])
        if kind == "recycle":
            c.hline(bx + 6, bx + 7, 16, gr[3])
            c.px(bx + 5, 18, gr[4])
            c.px(bx + 8, 18, gr[2])
            c.hline(bx + 6, bx + 7, 19, gr[3])
        elif kind == "plastic":
            c.px(bx + 6, 16, orng[3])
            c.rect(bx + 6, 17, bx + 7, 19, bl[3])
        else:
            c.rect(bx + 6, 16, bx + 7, 19, orng[3])
            c.px(bx + 6, 17, yl[5])

        # Vertical molded strengthening ribs on lower front (y=22..26)
        for rx in (bx + 4, bx + 7, bx + 9):
            c.vline(rx, 22, 26, c3 if rx < bx + 9 else c2)
            c.vline(rx + 1, 22, 26, c1)

        # Side rubber wheels & steel axle hub (bx and bx+13, y=25..29)
        c.rect(bx, 25, bx + 1, 29, kuro[1])
        c.px(bx, 27, st[4])
        c.rect(bx + 12, 25, bx + 13, 29, kuro[0])
        c.px(bx + 13, 27, st[3])
        # Recessed lower axle skirt (y=28)
        c.hline(bx + 2, bx + 11, 28, kuro[1])

        # Per-bin contact shadow
        c.srect(bx + 1, 29, bx + 14, 30, asph[0])

    return c.im


# ---------------------------------------------------------------------------
# 6. mo2k-c13-foodwaste-rfid (2x3 -> 32x48, Class A)
# 아파트 음식물쓰레기 RFID 종량기
# ---------------------------------------------------------------------------
def gen_foodwaste_rfid() -> Image.Image:
    c = Canvas(32, 48)
    cw, wh, orng, bl, gr, gl, st, yl, kuro, asph = (
        R["coolwhite"],
        R["white"],
        R["orange"],
        R["blue"],
        R["green"],
        R["glass"],
        R["steel"],
        R["yellow"],
        R["kuro"],
        R["asphalt"],
    )

    # Raised rear smart RFID reader & weighing display console (y=4..9, x=5..26)
    c.hline(6, 25, 4, cw[0])
    c.hline(6, 20, 5, wh[6])
    c.hline(21, 25, 5, cw[4])
    c.rect(5, 5, 26, 9, cw[3])
    c.vline(5, 5, 43, cw[0])
    c.vline(26, 5, 43, cw[0])

    # Dark tempered-glass display & RFID card tap bezel (x=7..24, y=6..9)
    c.rect(7, 6, 24, 9, kuro[0])
    # Left glowing digital weight LCD (1.25 kg)
    c.rect(8, 7, 14, 8, gr[0])
    c.px(9, 7, gr[5])
    c.px(9, 8, gr[4])
    c.px(11, 7, gr[5])
    c.px(12, 8, gr[5])
    c.px(13, 7, gl[5])
    # Status LEDs
    c.px(16, 7, gr[5])
    c.px(16, 8, yl[4])
    # Right blue RFID resident card tap pad
    c.rect(18, 6, 23, 8, bl[3])
    c.hline(19, 22, 7, bl[5])
    c.px(20, 7, wh[6])

    # Class A 3/4 Orange motorized food-waste hopper lid (y=10..15, 6px deep; total top y=4..15 = 12px!)
    c.rect(6, 10, 25, 15, orng[3])
    c.vline(5, 10, 16, orng[0])
    c.vline(26, 10, 16, orng[0])
    # Sunlit top-left orange plane
    c.rect(6, 10, 18, 13, orng[4])
    c.hline(7, 15, 10, orng[5])
    c.rect(21, 11, 25, 15, orng[2])
    # Recessed inner hopper lid seal & chrome handle bar
    c.box(8, 11, 23, 14, orng[2])
    c.hline(12, 19, 13, st[6])
    c.hline(12, 19, 14, orng[1])
    # 1px crisp front orange lid lip (y=16)
    c.hline(6, 19, 16, orng[5])
    c.hline(20, 25, 16, orng[3])

    # 2px under-lid eave shadow (y=17..18)
    c.hline(6, 25, 17, kuro[1])
    c.hline(6, 25, 18, cw[1])

    # Clean powder-coated white steel cabinet body (x=5..26, y=19..42, strictly vertical walls)
    c.rect(6, 19, 25, 42, cw[5])
    c.vline(6, 19, 42, wh[6])
    c.rect(21, 19, 25, 42, cw[3])
    c.vline(25, 19, 42, cw[2])

    # Upper vibrant orange Korean municipal accent band (y=19..23)
    c.rect(6, 19, 25, 23, orng[3])
    c.vline(6, 19, 23, orng[4])
    c.rect(21, 19, 25, 23, orng[2])
    # White eco-bowl emblem & crisp Korean pixel label ('음식물 RFID')
    c.rect(8, 20, 11, 22, wh[6])
    c.px(9, 20, gr[4])
    c.px(10, 20, gr[3])
    for lx in (13, 16, 19, 22):
        c.rect(lx, 20, lx + 1, 21, wh[6])
    c.hline(13, 22, 22, orng[5])

    # Front collection-bin service door (x=7..24, y=25..41)
    c.box(7, 25, 24, 41, cw[2])
    c.vline(8, 26, 40, wh[6])
    # Chrome key latch on right
    c.rect(22, 32, 23, 33, st[5])
    c.px(22, 33, kuro[1])

    # 3-step Korean user guide decal card (x=9..20, y=27..32)
    c.box(9, 27, 20, 32, cw[3], wh[6])
    c.rect(10, 28, 12, 30, bl[4])    # Step 1: Tap card
    c.rect(14, 28, 16, 30, orng[4])  # Step 2: Open & dump
    c.rect(18, 28, 19, 30, gr[4])    # Step 3: Auto weigh
    c.hline(10, 19, 31, cw[2])

    # Deodorizer louver vents on lower door (y=36..39)
    for vy in (36, 38):
        c.hline(11, 19, vy, cw[1])
        c.hline(11, 19, vy + 1, wh[6])

    # Recessed dark plinth, stainless foot-pedal opener, & load-cell feet (y=42..45)
    c.rect(5, 42, 26, 43, kuro[1])
    c.rect(6, 44, 8, 45, kuro[1])
    c.px(6, 44, st[3])
    c.rect(23, 44, 25, 45, kuro[0])
    # Center stainless foot pedal (x=11..20, y=43..44)
    c.hline(11, 20, 43, st[6])
    c.hline(11, 20, 44, st[2])
    c.hline(14, 17, 43, yl[4])

    # Ground contact shadow
    c.srect(7, 45, 29, 46, asph[0])
    c.srect(9, 44, 22, 44, asph[0])
    c.srect(27, 24, 28, 45, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# 7. mo2k-c13-battery-drop-box (2x2 -> 32x32, Class A)
# 폐건전지·폐형광등 전용 수거함
# ---------------------------------------------------------------------------
def gen_battery_drop_box() -> Image.Image:
    c = Canvas(32, 32)
    gr, yl, orng, cw, wh, gl, tl, st, kuro, asph = (
        R["green"],
        R["yellow"],
        R["orange"],
        R["coolwhite"],
        R["white"],
        R["glass"],
        R["teal"],
        R["steel"],
        R["kuro"],
        R["asphalt"],
    )

    # Class A 3/4 Eco-green steel roof (y=3..8, 6px deep!)
    c.hline(4, 26, 3, gr[0])
    c.rect(3, 4, 27, 8, gr[3])
    c.vline(3, 4, 9, gr[0])
    c.vline(27, 4, 9, gr[0])
    c.rect(4, 4, 15, 6, gr[4])
    c.rect(21, 5, 26, 8, gr[2])
    c.vline(14, 4, 8, gr[1])  # roof module seam
    # Top circular rubber grommet port for long fluorescent tubes (x=18..22, y=5..7)
    c.rect(18, 5, 22, 7, kuro[1])
    c.px(20, 5, wh[6])  # fluorescent tube tip inserted in top port
    c.px(20, 6, tl[4])
    # 1px overhanging front roof drip lip (y=9)
    c.hline(4, 17, 9, gr[4])
    c.hline(18, 26, 9, gr[3])
    # 1px under-roof eave shadow (y=10)
    c.hline(3, 27, 10, gr[0])

    # Main vertical cabinet frame (x=3..27, y=11..28)
    c.vline(3, 10, 28, gr[0])
    c.vline(14, 10, 28, gr[0])
    c.vline(27, 10, 28, gr[0])
    c.hline(3, 27, 28, kuro[1])

    # Left Module: Yellow Spent Battery Box ('폐건전지', x=4..13, y=11..27)
    c.rect(4, 11, 13, 27, yl[3])
    c.vline(4, 11, 27, yl[4])
    c.hline(4, 12, 11, yl[5])
    c.vline(13, 11, 27, yl[2])
    # Horizontal battery drop slot (x=6..11, y=12..13)
    c.rect(6, 12, 11, 13, kuro[0])
    c.hline(6, 11, 14, st[5])
    # Crisp white label plaque with AA battery icon (x=5..12, y=16..25)
    c.rect(5, 16, 12, 25, wh[6])
    c.vline(12, 16, 25, cw[3])
    # AA Battery icon (copper top + charcoal base + '+' terminal)
    c.hline(8, 9, 17, st[4])     # '+' positive terminal nub
    c.rect(7, 18, 10, 19, orng[3])
    c.px(8, 18, orng[4])
    c.rect(7, 20, 10, 24, kuro[1])
    c.vline(7, 20, 24, kuro[3])
    c.px(8, 22, yl[4])           # lightning spark dot

    # Right Module: Eco-Green & White Fluorescent Lamp Box ('폐형광등', x=15..26, y=11..27)
    c.rect(15, 11, 26, 14, gr[2])
    c.vline(15, 11, 27, gr[3])
    c.vline(26, 11, 27, gr[1])
    # Compact bulb drop opening on upper header
    c.rect(18, 12, 20, 13, kuro[0])
    c.px(17, 12, yl[4])
    c.hline(22, 24, 12, wh[6])
    # Lower protective window cabinet showing upright fluorescent tubes inside (y=15..27)
    c.rect(16, 15, 25, 27, cw[4])
    c.vline(25, 15, 27, cw[2])
    # Dark polycarbonate sight window (x=17..24, y=16..25)
    c.box(17, 16, 24, 25, st[2], gl[0])
    # 3 crisp white linear fluorescent tubes standing inside!
    for tx in (18, 20, 22):
        c.px(tx, 17, st[4])       # metal pin cap
        c.vline(tx, 18, 23, wh[6] if tx < 22 else cw[5])
        c.px(tx, 24, tl[4])       # lower phosphor collar

    # Short corner feet (y=29) & opaque contact shadow
    c.hline(4, 6, 29, kuro[1])
    c.hline(24, 26, 29, kuro[0])
    c.srect(5, 29, 29, 30, asph[0])
    c.srect(28, 19, 29, 28, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# 8. mo2k-c13-trash-bag-pile (2x2 -> 32x32, Class C)
# 골목 종량제봉투 & 재활용 박스더미
# ---------------------------------------------------------------------------
def gen_trash_bag_pile() -> Image.Image:
    c = Canvas(32, 32)
    bl, gl, wh, cw, cd, wd, cr, fol, gr, orng, rd, asph = (
        R["blue"],
        R["glass"],
        R["white"],
        R["coolwhite"],
        R["cedar"],
        R["wood"],
        R["cream"],
        R["foliage"],
        R["green"],
        R["orange"],
        R["red"],
        R["asphalt"],
    )

    # 1) Back-Left: Blue plastic beverage/milk crate (x=2..13, y=8..20)
    # 5px 3/4 open crate top rim (y=8..12)
    c.box(2, 8, 13, 12, bl[1], bl[0])
    c.hline(3, 12, 8, bl[4])
    c.vline(2, 8, 12, bl[3])
    c.hline(3, 12, 12, bl[4])
    # Empty green soju bottles & white milk carton peeking inside crate
    c.rect(4, 9, 5, 11, fol[4])
    c.px(4, 9, fol[6])
    c.rect(7, 9, 8, 11, fol[3])
    c.px(7, 9, fol[5])
    c.rect(9, 9, 11, 11, wh[5])
    c.px(10, 9, rd[3])
    # Perforated crate front wall (y=13..20)
    c.rect(2, 13, 13, 20, bl[2])
    c.vline(2, 13, 20, bl[1])
    c.vline(3, 13, 19, bl[3])
    for gx in (5, 7, 9, 11):
        c.vline(gx, 15, 18, bl[0])

    # 2) Back-Right: Tied stack of flattened corrugated cardboard boxes (x=14..28, y=6..19)
    # 6px 3/4 top cardboard face (y=6..11)
    c.box(14, 6, 27, 11, wd[1], cd[4])
    c.rect(15, 7, 22, 9, cd[5])
    c.hline(17, 25, 8, cr[4])  # packing tape strip
    # Layered folded corrugated box edges (y=12..18)
    for idx, sy in enumerate(range(12, 19)):
        slab_col = cd[3] if idx % 2 == 0 else wd[3]
        c.hline(14, 28, sy, slab_col)
        c.px(14, sy, wd[1])
        c.px(28, sy, wd[0])
    # White plastic raffia twine tied crosswise around cardboard bundle!
    c.vline(21, 6, 18, wh[6])
    c.hline(14, 27, 9, wh[5])
    c.hline(15, 27, 15, cw[4])

    # 3) Front-Left: Plump 50L Sky-Blue Korean Municipal Volume-Rate Trash Bag (x=4..16, y=12..29)
    # Bunny-ear tied knot (y=12..14)
    c.hline(7, 8, 12, gl[6])
    c.hline(12, 13, 12, bl[4])
    c.hline(8, 12, 13, gl[5])
    c.hline(8, 12, 14, bl[2])  # cinched neck tie
    # Rounded voluminous bag body (y=15..29)
    for y in range(15, 30):
        lx = 5 if y in (15, 29) else 4
        rx = 15 if y in (15, 29) else 16
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 29:
                col = bl[1]
            elif x <= lx + 3 and y <= 22:
                col = gl[5] if (x + y) % 2 == 0 else bl[5]
            elif x >= rx - 2 or y >= 27:
                col = bl[2]
            else:
                col = bl[4]
            c.px(x, y, col)
    c.rect(6, 16, 8, 19, gl[6])  # crisp top-left plastic sheen
    # Iconic vertical white & dark-blue Korean '종량제' printed band (x=9..11, y=18..26)
    c.rect(9, 18, 11, 26, wh[5])
    for ty in (19, 21, 23, 25):
        c.hline(9, 10, ty, bl[2])

    # 4) Front-Center/Right: Plump 20L Cream-White District Trash Bag (x=15..25, y=14..29)
    # Bunny-ear knot (y=14..16)
    c.hline(18, 19, 14, wh[6])
    c.hline(21, 22, 14, cw[4])
    c.hline(19, 21, 15, wh[5])
    c.hline(19, 21, 16, cw[2])
    for y in range(17, 30):
        lx = 16 if y in (17, 29) else 15
        rx = 24 if y in (17, 29) else 25
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 29:
                col = cw[1] if x == lx else cw[0]
            elif x <= lx + 3 and y <= 23:
                col = wh[6]
            elif x >= rx - 2 or y >= 27:
                col = cw[3]
            else:
                col = wh[5]
            c.px(x, y, col)
    # Green & orange district print stripe on white bag
    c.rect(19, 20, 21, 24, gr[4])
    c.hline(19, 21, 21, wh[6])
    c.px(20, 22, orng[3])
    c.px(20, 23, gr[2])

    # 5) Lower-Right: Small discarded courier parcel box (x=24..29, y=21..28)
    c.box(24, 21, 29, 24, wd[1], cd[5])  # 4px 3/4 parcel top
    c.hline(25, 28, 22, cr[5])
    c.box(24, 24, 29, 28, wd[0], cd[3])  # parcel front
    c.px(27, 26, rd[3])                  # fragile sticker

    # Ground contact shadow
    c.srect(4, 29, 30, 30, asph[0])
    c.srect(29, 27, 30, 28, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# 9. mo2k-c13-smoking-ashtray (1x2 -> 16x32, Class C)
# 흡연구역 스텐 재떨이 기둥 & 안내판
# ---------------------------------------------------------------------------
def gen_smoking_ashtray() -> Image.Image:
    c = Canvas(16, 32)
    st, bl, wh, cw, orng, kuro, asph = (
        R["steel"],
        R["blue"],
        R["white"],
        R["coolwhite"],
        R["orange"],
        R["kuro"],
        R["asphalt"],
    )

    # Top Blue '흡연구역' Smoking-Zone Plaque (x=3..12, y=2..8)
    c.box(3, 2, 12, 8, st[1], bl[2])
    c.hline(4, 10, 3, bl[4])
    c.vline(4, 3, 7, bl[3])
    # Crisp 1x lit-cigarette + smoke wisp icon inside plaque
    c.hline(5, 8, 6, wh[6])   # white cigarette body
    c.px(9, 6, orng[4])       # glowing orange ember tip
    c.px(10, 6, st[5])        # ash tip
    c.px(9, 4, cw[5])         # smoke curl 1
    c.px(10, 3, bl[5])        # smoke curl 2

    # Slim stainless neck post (x=7..8, y=9..10)
    c.vline(7, 9, 10, st[5])
    c.vline(8, 9, 10, st[1])

    # 3/4 Elliptical Stainless Snuffing Dish Cap (y=11..14, 4px elliptical cap!)
    c.hline(5, 10, 11, st[1])
    c.rect(4, 12, 11, 13, st[5])
    c.vline(4, 12, 14, st[1])
    c.vline(11, 12, 14, st[0])
    # Recessed dark perforated snuffing grid + tiny glowing ember dot
    c.rect(6, 12, 9, 13, kuro[1])
    c.px(8, 12, st[3])
    c.px(6, 13, st[3])
    c.px(7, 12, orng[4])
    # Front elliptical rim collar (y=14)
    c.hline(5, 8, 14, st[6])
    c.hline(9, 10, 14, st[3])

    # Upper side butt-disposal apertures (y=15..17)
    c.rect(4, 15, 11, 16, st[2])
    c.vline(4, 15, 27, st[1])
    c.vline(11, 15, 27, st[0])
    c.rect(5, 15, 6, 16, kuro[0])   # left aperture
    c.vline(7, 15, 16, st[5])       # center divider post
    c.vline(8, 15, 16, st[3])
    c.rect(9, 15, 10, 16, kuro[0])  # right aperture
    # Gleaming chrome trim ring (y=17)
    c.px(5, 17, st[5])
    c.hline(6, 7, 17, st[6])
    c.hline(8, 9, 17, st[4])
    c.px(10, 17, st[2])

    # Cylindrical brushed-steel vertical pillar (x=4..11, y=18..27)
    col_shade = [st[1], st[4], st[6], st[5], st[4], st[3], st[2], st[0]]
    for y in range(18, 28):
        for i, col in enumerate(col_shade):
            c.px(4 + i, y, col)

    # Blue smoking-symbol decal band around cylinder (y=20..21)
    c.hline(5, 7, 20, bl[4])
    c.hline(8, 10, 20, bl[2])
    c.hline(5, 7, 21, bl[3])
    c.hline(8, 10, 21, bl[1])
    c.hline(6, 7, 20, wh[6])
    c.px(8, 20, orng[4])

    # Ash-canister service seam at y=25
    c.hline(5, 10, 25, st[1])

    # Bolted circular steel base flange (x=3..12, y=28..29)
    c.hline(3, 12, 28, st[2])
    c.hline(4, 8, 28, st[5])
    c.px(3, 28, st[1])
    c.px(12, 28, st[0])
    c.hline(4, 11, 29, kuro[1])
    c.hline(5, 7, 29, st[2])

    # Ground contact shadow
    c.srect(5, 30, 14, 30, asph[0])
    c.srect(12, 29, 14, 29, asph[0])
    c.srect(12, 27, 13, 28, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# 10. mo2k-c13-smart-compactor (2x2 -> 32x32, Class A)
# 태양광 스마트 압축 쓰레기통
# ---------------------------------------------------------------------------
def gen_smart_compactor() -> Image.Image:
    c = Canvas(32, 32)
    nv, bl, gl, gr, st, wh, yl, kuro, asph = (
        R["navy"],
        R["blue"],
        R["glass"],
        R["green"],
        R["steel"],
        R["white"],
        R["yellow"],
        R["kuro"],
        R["asphalt"],
    )

    # Class A 3/4 Tilted Photovoltaic Solar Top (y=3..9, 7px deep!)
    c.hline(6, 25, 3, nv[0])
    c.rect(5, 4, 26, 9, st[4])
    c.vline(5, 4, 28, nv[0])
    c.vline(6, 4, 9, st[5])
    c.vline(25, 4, 9, st[3])
    c.vline(26, 4, 28, nv[0])

    # Gridded deep-blue photovoltaic solar cell array (x=7..24, y=4..8)
    c.rect(7, 4, 24, 8, bl[1])
    c.rect(7, 4, 17, 6, bl[2])
    # Diagonal sky/sun reflection across PV cells
    for sx, sy in ((8, 4), (9, 4), (8, 5), (10, 5), (9, 6), (14, 5), (15, 6), (14, 7)):
        c.px(sx, sy, bl[4])
    c.px(8, 4, gl[5])
    c.px(9, 5, gl[5])
    # Crisp solar grid busbars
    c.vline(12, 4, 8, nv[0])
    c.vline(18, 4, 8, nv[0])
    c.hline(7, 24, 6, nv[0])

    # 1px crisp front aluminum crown lip (y=10) & 1px under-crown eave shadow (y=11)
    c.hline(6, 18, 10, st[6])
    c.hline(19, 25, 10, st[4])
    c.hline(6, 25, 11, nv[0])

    # Deep navy smart chassis (x=6..25, y=12..27, strictly vertical walls)
    c.rect(6, 12, 25, 27, nv[2])
    c.vline(6, 12, 27, nv[3])
    c.rect(23, 12, 25, 27, nv[1])

    # Smart fill-level LED status bar & IoT sensor (y=12)
    c.rect(8, 12, 14, 12, kuro[0])
    c.px(9, 12, gr[5])
    c.px(10, 12, gr[5])
    c.px(11, 12, gr[4])
    c.px(13, 12, yl[4])
    c.rect(21, 12, 23, 12, gl[5])  # wireless IoT telemetry bar

    # Brushed-steel pull-down compactor mail-chute hopper (x=8..23, y=14..18)
    c.box(8, 14, 23, 18, kuro[0], st[4])
    c.hline(9, 22, 14, st[5])
    c.vline(22, 15, 17, st[3])
    # Recessed dark hand-grip pocket & silver pull bar
    c.rect(13, 15, 18, 16, kuro[1])
    c.hline(13, 18, 15, st[6])

    # Vibrant eco-green front clean-energy panel (x=8..23, y=19..26)
    c.rect(8, 19, 23, 26, gr[3])
    c.hline(8, 19, 19, gr[4])
    c.rect(19, 19, 23, 26, gr[2])
    c.vline(9, 20, 25, gr[5])  # sleek vertical eco accent stripe
    # Crisp white solar-compactor emblem in center (x=13..18, y=21..25)
    c.px(15, 21, yl[5])
    c.px(16, 21, yl[4])
    c.hline(14, 17, 22, wh[6])
    c.px(13, 23, wh[6])
    c.px(18, 23, wh[5])
    c.hline(14, 17, 24, wh[6])
    c.hline(15, 16, 25, gr[5])

    # Dark plinth & stainless foot-pedal opener bar (y=28..29)
    c.hline(5, 26, 28, kuro[1])
    c.hline(6, 25, 29, nv[0])
    c.hline(11, 20, 28, st[6])
    c.hline(11, 20, 29, st[3])
    c.hline(15, 16, 28, yl[4])

    # Ground contact shadow
    c.srect(7, 30, 28, 30, asph[0])
    c.srect(27, 29, 28, 29, asph[0])
    c.srect(27, 19, 28, 28, asph[0])
    return c.im


# ---------------------------------------------------------------------------
# Batch Manifest & QA Sheet Builder
# ---------------------------------------------------------------------------
SPECS = [
    ("mo2k-c13-street-trash-duo", 2, 2, "A", gen_street_trash_duo),
    ("mo2k-c13-clothes-donate-bn", 2, 3, "A", gen_clothes_donate_bn),
    ("mo2k-c13-apt-recycle-row", 4, 2, "C", gen_apt_recycle_row),
    ("mo2k-c13-dumpster-green", 3, 2, "A", gen_dumpster_green),
    ("mo2k-c13-wheelie-bin-trio", 3, 2, "A", gen_wheelie_bin_trio),
    ("mo2k-c13-foodwaste-rfid", 2, 3, "A", gen_foodwaste_rfid),
    ("mo2k-c13-battery-drop-box", 2, 2, "A", gen_battery_drop_box),
    ("mo2k-c13-trash-bag-pile", 2, 2, "C", gen_trash_bag_pile),
    ("mo2k-c13-smoking-ashtray", 1, 2, "C", gen_smoking_ashtray),
    ("mo2k-c13-smart-compactor", 2, 2, "A", gen_smart_compactor),
]


def verify_image(sprite_id: str, im: Image.Image, expected_size: tuple[int, int]) -> None:
    assert im.size == expected_size, f"{sprite_id}: size {im.size} != {expected_size}"
    pv = 0
    av = 0
    black = 0
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a > 0:
                if (r, g, b) == (0, 0, 0):
                    black += 1
                if (r, g, b) not in ALLOWED_RGB:
                    pv += 1
    assert pv == 0 and av == 0 and black == 0, (
        f"{sprite_id}: pv={pv}, av={av}, pure_black={black}"
    )


def build_preview_4x(items: list[tuple[str, int, int, str, Image.Image]], out_path: Path) -> None:
    cols, rows = 5, 2
    card_w, card_h = 300, 270
    pad = 16
    header_h = 36
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 10
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 10

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (26, 25, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad, 11),
        "Modern Objects 2000 - c13_b04 (Street Trash, Korean Recycling & Clothes Donation 10) [4x QA | fable-city locked]",
        fill=(228, 230, 240, 255),
    )

    for idx, (sid, tw, th, fcls, im) in enumerate(items):
        col, row = idx % cols, idx // cols
        cx = pad + col * (card_w + 10)
        cy = header_h + row * (card_h + 10)
        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(40, 39, 54, 255), outline=(74, 73, 96, 255))

        short_name = sid.replace("mo2k-c13-", "")
        draw.text((cx + 10, cy + 8), f"{idx + 1}. {short_name}", fill=(242, 244, 250, 255))
        draw.text(
            (cx + 10, cy + 23),
            f"{tw}x{th} ({im.width}x{im.height}px) Class {fcls}",
            fill=(136, 210, 176, 255),
        )

        # 1x thumbnail top-right
        tx = cx + card_w - 12 - im.width
        ty = cy + 10
        sheet.alpha_composite(im, (tx, ty))

        # 4x checkerboard + 16px tile grid stage
        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        sx = cx + (card_w - im4.width) // 2
        sy = cy + 48 + (card_h - 58 - im4.height) // 2

        chk = 16
        for gy in range(0, im4.height, chk):
            for gx in range(0, im4.width, chk):
                shade = (58, 57, 75, 255) if ((gx // chk) + (gy // chk)) % 2 == 0 else (48, 47, 63, 255)
                draw.rectangle(
                    [sx + gx, sy + gy, sx + min(gx + chk, im4.width) - 1, sy + min(gy + chk, im4.height) - 1],
                    fill=shade,
                )
        # 16px*4 = 64px tile grid lines
        for gx in range(0, im4.width + 1, 64):
            draw.line([(sx + gx, sy), (sx + gx, sy + im4.height)], fill=(86, 86, 112, 255))
        for gy in range(0, im4.height + 1, 64):
            draw.line([(sx, sy + gy), (sx + im4.width, sy + gy)], fill=(86, 86, 112, 255))

        sheet.alpha_composite(im4, (sx, sy))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for sid, tw, th, fcls, fn in SPECS:
        im = fn()
        verify_image(sid, im, (tw * 16, th * 16))
        out_file = PIECES_DIR / f"{sid}.png"
        im.save(out_file)
        rendered.append((sid, tw, th, fcls, im))
        print(f"OK  {sid}.png ({im.width}x{im.height}) Class {fcls}")

    build_preview_4x(rendered, PREVIEW_PATH)
    print(f"WROTE {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
